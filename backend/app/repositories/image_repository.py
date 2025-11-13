from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.image import ImageMeta


def get_images(db: Session, skip: int = 0, limit: int = 100) -> Sequence[ImageMeta]:
    stmt = select(ImageMeta).offset(skip).limit(limit)
    return db.execute(stmt).scalars().all()


def get_image_by_filename(db: Session, filename: str) -> ImageMeta | None:
    stmt = select(ImageMeta).where(ImageMeta.filename == filename)
    return db.execute(stmt).scalar_one_or_none()


def get_image_by_id(db: Session, image_id: int) -> ImageMeta | None:
    return db.get(ImageMeta, image_id)


def get_images_by_status(db: Session, status: str, limit: int | None = None) -> Sequence[ImageMeta]:
    stmt = select(ImageMeta).where(ImageMeta.status == status).order_by(ImageMeta.id)
    if limit is not None:
        stmt = stmt.limit(limit)
    return db.execute(stmt).scalars().all()


def create_image(db: Session, image: ImageMeta) -> ImageMeta:
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


def update_image_status(
    db: Session,
    image: ImageMeta,
    status: str,
    confidence: float | None = None,
) -> ImageMeta:
    image.status = status
    if confidence is not None:
        image.confidence = confidence
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


def delete_image(db: Session, image_id: int) -> None:
    """
    删除图片记录
    """
    image = db.get(ImageMeta, image_id)
    if image:
        db.delete(image)
        db.commit()

