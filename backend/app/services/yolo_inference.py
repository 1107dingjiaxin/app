from pathlib import Path
from typing import Sequence

from ultralytics import YOLO  # type: ignore

from ..core.config import settings
from ..models.image import ImageMeta
from ..repositories import image_repository
from ..schemas.annotation import AnnotationBox
from .annotation_storage import ensure_directories


def _load_model() -> YOLO:
    """
    加载YOLO模型，优先使用训练好的权重，否则使用预训练模型
    """
    weights_path = Path(settings.trained_weights_path)
    if weights_path.exists():
        try:
            return YOLO(str(weights_path))
        except Exception as e:
            raise RuntimeError(f"加载训练权重失败 ({weights_path}): {e}") from e
    
    # 使用预训练模型（首次使用会自动下载）
    try:
        return YOLO(settings.yolo_base_model)
    except Exception as e:
        raise RuntimeError(f"加载预训练模型失败 ({settings.yolo_base_model}): {e}") from e


def _results_to_boxes(result) -> list[AnnotationBox]:
    boxes = []
    if not result or not result.boxes:
        return boxes
    xywhn = result.boxes.xywhn.cpu().tolist()
    classes = result.boxes.cls.cpu().tolist()
    scores = result.boxes.conf.cpu().tolist()
    for (x, y, w, h), cls, score in zip(xywhn, classes, scores):
        boxes.append(
            AnnotationBox(
                class_id=int(cls),
                x_center=float(x),
                y_center=float(y),
                width=float(w),
                height=float(h),
            )
        )
    return boxes


def auto_annotate_images(
    db_session,
    records: Sequence[ImageMeta],
) -> None:
    """
    对图片进行自动标注
    """
    ensure_directories()

    # 加载模型（可能首次使用需要下载，需要一些时间）
    try:
        model = _load_model()
    except Exception as e:
        raise RuntimeError(f"模型加载失败: {e}") from e

    image_dir = Path(settings.images_dir)
    auto_dir = Path(settings.auto_annotation_dir)
    auto_dir.mkdir(parents=True, exist_ok=True)

    for image in records:
        image_path = image_dir / image.filename
        if not image_path.exists():
            # 图片文件不存在，跳过
            continue

        try:
            # 执行推理
            results = model.predict(
                source=str(image_path),
                conf=settings.inference_confidence,
                iou=settings.inference_iou,
                verbose=False,
            )
            if not results:
                # 没有检测结果，跳过
                continue

            boxes = _results_to_boxes(results[0])
            if not boxes:
                # 没有检测到目标，跳过
                continue

            # 保存标注文件
            txt_lines = [
                f"{box.class_id} {box.x_center:.6f} {box.y_center:.6f} {box.width:.6f} {box.height:.6f}"
                for box in boxes
            ]
            target_path = auto_dir / f"{image_path.stem}.txt"
            target_path.write_text("\n".join(txt_lines), encoding="utf-8")

            # 更新数据库状态
            image_repository.update_image_status(
                db_session,
                image=image,
                status="auto",
                confidence=results[0].boxes.conf.mean().item() if results[0].boxes.conf.numel() > 0 else None,
            )
        except Exception as e:
            # 单个图片处理失败，记录但继续处理其他图片
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"处理图片 {image.filename} 时出错: {e}")
            # 可以选择继续或抛出异常，这里选择继续
            continue


def annotate_pending_images(db_session, limit: int | None = None) -> int:
    pending_images = image_repository.get_images_by_status(db_session, "pending", limit=limit)
    if not pending_images:
        return 0
    auto_annotate_images(db_session, pending_images)
    return len(pending_images)

