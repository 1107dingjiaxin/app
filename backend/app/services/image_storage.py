import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from ..core.config import settings
from ..repositories import image_repository


def _sanitize_filename(filename: str) -> str:
    name = Path(filename).name
    if not name:
        return f"image_{uuid.uuid4().hex}.jpg"
    return name.replace("\\", "_").replace("/", "_")


def _ensure_image_dir() -> Path:
    image_dir = Path(settings.images_dir)
    image_dir.mkdir(parents=True, exist_ok=True)
    return image_dir


def save_image_content(content: bytes, original_filename: str, db_session):
    if not content:
        raise ValueError("上传的文件为空")

    image_dir = _ensure_image_dir()
    filename = _sanitize_filename(original_filename)
    target_path = image_dir / filename

    if target_path.exists():
        raise FileExistsError("文件已存在")

    target_path.write_bytes(content)

    try:
        with Image.open(BytesIO(content)) as img:
            width, height = img.size
    except UnidentifiedImageError as exc:
        target_path.unlink(missing_ok=True)
        raise ValueError("无法识别的图片格式") from exc

    existing = image_repository.get_image_by_filename(db_session, filename)
    if existing:
        raise FileExistsError("数据库已存在该文件记录")

    return target_path, width, height, filename

