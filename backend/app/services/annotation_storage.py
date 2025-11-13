from pathlib import Path
from typing import Iterable, List

from ..core.config import settings
from ..schemas.annotation import AnnotationBox


def get_manual_annotation_dir() -> Path:
    return Path(settings.manual_annotation_dir)


def ensure_directories() -> None:
    manual_dir = get_manual_annotation_dir()
    manual_dir.mkdir(parents=True, exist_ok=True)


def save_manual_annotation(image_filename: str, boxes: Iterable[AnnotationBox]) -> Path:
    ensure_directories()
    stem = Path(image_filename).stem
    target_path = get_manual_annotation_dir() / f"{stem}.txt"

    lines = []
    for box in boxes:
        line = f"{box.class_id} {box.x_center:.6f} {box.y_center:.6f} {box.width:.6f} {box.height:.6f}"
        lines.append(line)

    target_path.write_text("\n".join(lines), encoding="utf-8")
    return target_path


def load_manual_annotation(image_filename: str) -> List[AnnotationBox]:
    """
    加载已保存的手工标注
    """
    stem = Path(image_filename).stem
    annotation_path = get_manual_annotation_dir() / f"{stem}.txt"
    
    if not annotation_path.exists():
        return []
    
    boxes = []
    for line in annotation_path.read_text(encoding="utf-8").strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 5:
            boxes.append(
                AnnotationBox(
                    class_id=int(parts[0]),
                    x_center=float(parts[1]),
                    y_center=float(parts[2]),
                    width=float(parts[3]),
                    height=float(parts[4]),
                )
            )
    
    return boxes


def load_auto_annotation(image_filename: str) -> List[AnnotationBox]:
    """
    加载已保存的自动标注
    """
    stem = Path(image_filename).stem
    annotation_path = Path(settings.auto_annotation_dir) / f"{stem}.txt"
    
    if not annotation_path.exists():
        return []
    
    boxes = []
    for line in annotation_path.read_text(encoding="utf-8").strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 5:
            boxes.append(
                AnnotationBox(
                    class_id=int(parts[0]),
                    x_center=float(parts[1]),
                    y_center=float(parts[2]),
                    width=float(parts[3]),
                    height=float(parts[4]),
                )
            )
    
    return boxes

