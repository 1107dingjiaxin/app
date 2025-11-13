from pathlib import Path
from typing import Sequence

from ultralytics import YOLO  # type: ignore

from ..core.config import settings
from ..models.image import ImageMeta
from ..repositories import image_repository
from .dataset_builder import build_training_dataset


def train_from_manual_annotations(
    records: Sequence[ImageMeta],
    base_model: str | None = None,
) -> Path:
    dataset_yaml = build_training_dataset(records)

    model_name = base_model or settings.yolo_base_model
    model = YOLO(model_name)

    results = model.train(
        data=str(dataset_yaml),
        epochs=settings.training_epochs,
        imgsz=settings.training_img_size,
        batch=settings.training_batch_size,
        project=settings.training_output_dir,
        name="manual",
        exist_ok=True,
        verbose=True,
    )

    weights_dir = Path(settings.training_output_dir) / "manual" / "weights"
    best_weights = weights_dir / "best.pt"
    if not best_weights.exists():
        raise FileNotFoundError(f"未找到训练产生的 best.pt：{best_weights}")

    target_weights = Path(settings.trained_weights_path)
    target_weights.parent.mkdir(parents=True, exist_ok=True)
    target_weights.write_bytes(best_weights.read_bytes())

    return target_weights


def run_training(db_session) -> Path:
    manual_records = image_repository.get_images_by_status(db_session, "manual")
    if not manual_records:
        raise ValueError("当前没有人工标注的数据，无法启动训练")

    return train_from_manual_annotations(manual_records)

