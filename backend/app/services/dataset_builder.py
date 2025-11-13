import json
import math
import shutil
from pathlib import Path
from typing import Iterable, Sequence

from ..core.config import settings
from ..models.image import ImageMeta


def _load_class_names() -> list[str]:
    classes_path = Path(settings.classes_file)
    if not classes_path.exists():
        raise FileNotFoundError(f"未找到类别配置文件: {classes_path}")

    if classes_path.suffix.lower() == ".json":
        data = json.loads(classes_path.read_text(encoding="utf-8"))
        return data.get("names", [])

    import yaml  # type: ignore

    data = yaml.safe_load(classes_path.read_text(encoding="utf-8"))
    names = data.get("names")
    if not isinstance(names, list):
        raise ValueError("classes.yaml 中的 names 必须为列表")
    return names


def _prepare_directory(directory: Path) -> None:
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True, exist_ok=True)


def _copy_dataset_split(
    images: Iterable[ImageMeta],
    image_target_dir: Path,
    label_target_dir: Path,
) -> None:
    image_source_dir = Path(settings.images_dir)
    label_source_dir = Path(settings.manual_annotation_dir)

    for record in images:
        source_image = image_source_dir / record.filename
        if not source_image.exists():
            continue

        shutil.copy2(source_image, image_target_dir / source_image.name)

        label_source = label_source_dir / f"{source_image.stem}.txt"
        if label_source.exists():
            shutil.copy2(label_source, label_target_dir / label_source.name)


def build_training_dataset(records: Sequence[ImageMeta]) -> Path:
    """
    根据人工标注的图片构建 YOLO 训练集目录结构，返回 dataset.yaml 路径。
    """
    if not records:
        raise ValueError("没有可用于训练的人工标注数据")

    class_names = _load_class_names()
    workspace = Path(settings.training_workdir)
    images_train_dir = workspace / "images" / "train"
    images_val_dir = workspace / "images" / "val"
    labels_train_dir = workspace / "labels" / "train"
    labels_val_dir = workspace / "labels" / "val"

    for directory in [
        images_train_dir,
        images_val_dir,
        labels_train_dir,
        labels_val_dir,
    ]:
        _prepare_directory(directory)

    split_index = max(1, math.ceil(len(records) * 0.8))
    train_records = records[:split_index]
    val_records = records[split_index:] or records[:1]

    _copy_dataset_split(train_records, images_train_dir, labels_train_dir)
    _copy_dataset_split(val_records, images_val_dir, labels_val_dir)

    dataset_config = {
        "path": str(workspace.resolve()),
        "train": "images/train",
        "val": "images/val",
        "names": {index: name for index, name in enumerate(class_names)},
    }

    dataset_yaml_path = workspace / "dataset.yaml"
    import yaml  # type: ignore

    dataset_yaml_path.write_text(
        yaml.safe_dump(dataset_config, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    return dataset_yaml_path

