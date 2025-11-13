from pathlib import Path
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ...repositories import image_repository
from ...schemas.annotation import ManualAnnotationPayload
from ...services import annotation_storage, export_service, yolo_inference
from ..deps import get_db

router = APIRouter()


@router.get("/manual/{filename}", response_model=List[dict])
def get_manual_annotation(filename: str):
    """
    获取已保存的手工标注
    """
    boxes = annotation_storage.load_manual_annotation(filename)
    return [box.model_dump() for box in boxes]


@router.get("/auto/{filename}", response_model=List[dict])
def get_auto_annotation(filename: str):
    """
    获取已保存的自动标注
    """
    boxes = annotation_storage.load_auto_annotation(filename)
    return [box.model_dump() for box in boxes]


@router.post("/manual", status_code=status.HTTP_200_OK)
def save_manual_annotation(
    payload: ManualAnnotationPayload,
    db: Session = Depends(get_db),
):
    image = image_repository.get_image_by_filename(db, payload.image_filename)
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图片未注册")

    saved_path = annotation_storage.save_manual_annotation(
        payload.image_filename, payload.annotations
    )
    image_repository.update_image_status(db, image=image, status="manual")

    return {
        "message": "标注已保存",
        "annotation_file": str(saved_path),
        "status": "manual",
    }


@router.post("/auto", status_code=status.HTTP_200_OK)
def auto_annotate(
    limit: int | None = Query(default=None, ge=1, description="限制处理图片数量"),
    db: Session = Depends(get_db),
):
    """
    执行自动标注
    注意：首次使用需要下载预训练模型（yolov8m.pt），可能需要一些时间
    """
    import traceback
    import logging
    
    logger = logging.getLogger(__name__)
    
    try:
        processed = yolo_inference.annotate_pending_images(db, limit=limit)
        return {
            "message": "自动标注完成",
            "processed": processed,
        }
    except RuntimeError as exc:
        # 模型加载失败等运行时错误
        error_msg = str(exc)
        logger.error(f"自动标注运行时错误: {error_msg}\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"自动标注失败: {error_msg}。提示：首次使用需要下载预训练模型，请确保网络连接正常。"
        ) from exc
    except Exception as exc:
        # 其他未知错误
        error_msg = str(exc)
        error_trace = traceback.format_exc()
        logger.error(f"自动标注未知错误: {error_msg}\n{error_trace}")
        raise HTTPException(
            status_code=500,
            detail=f"自动标注失败: {error_msg}。详细错误信息请查看后端日志。"
        ) from exc


@router.get("/auto/export", response_class=FileResponse)
def export_auto_annotations(background_tasks: BackgroundTasks):
    """
    导出自动标注结果（图片+标注文件）为zip包
    """
    try:
        zip_path = export_service.export_auto_annotations()
        background_tasks.add_task(export_service.cleanup_temp_file, zip_path)
        return FileResponse(
            path=str(zip_path),
            filename="auto_annotations.zip",
            media_type="application/zip",
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"导出失败: {exc}") from exc

