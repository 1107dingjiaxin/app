from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ...core.config import settings
from ...models.image import ImageMeta
from ...repositories import image_repository
from ...schemas.image import ImageCreate, ImageRead, ImageStatusUpdate
from ...services import image_storage
from ..deps import get_db

router = APIRouter()


@router.get("", response_model=List[ImageRead])
def list_images(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> List[ImageRead]:
    images = image_repository.get_images(db, skip=skip, limit=limit)
    return list(images)


@router.post("", response_model=ImageRead, status_code=status.HTTP_201_CREATED)
def register_image(
    payload: ImageCreate,
    db: Session = Depends(get_db),
) -> ImageRead:
    existing = image_repository.get_image_by_filename(db, payload.filename)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="图片已存在，请勿重复注册",
        )

    image = ImageMeta(
        filename=payload.filename,
        width=payload.width,
        height=payload.height,
        status=payload.status,
        confidence=payload.confidence,
    )
    created = image_repository.create_image(db, image)
    return created


@router.post("/upload", response_model=ImageRead, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> ImageRead:
    try:
        content = await file.read()
        _, width, height, stored_filename = image_storage.save_image_content(
            content, file.filename or "", db
        )
    except FileExistsError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="图片已存在，请勿重复上传")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))
    finally:
        await file.close()

    image = ImageMeta(
        filename=stored_filename,
        width=width,
        height=height,
        status="pending",
        confidence=None,
    )
    created = image_repository.create_image(db, image)
    return created


@router.patch("/{image_id}/status", response_model=ImageRead)
def update_image_status(
    image_id: int,
    payload: ImageStatusUpdate,
    db: Session = Depends(get_db),
) -> ImageRead:
    image = image_repository.get_image_by_id(db, image_id)
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图片不存在")

    updated = image_repository.update_image_status(
        db, image=image, status=payload.status, confidence=payload.confidence
    )
    return updated


@router.get("/{filename}/file", response_class=FileResponse)
def get_image_file(filename: str):
    """
    获取图片文件
    """
    image_path = Path(settings.images_dir) / filename
    if not image_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图片文件不存在")
    
    # 根据文件扩展名确定媒体类型
    ext = image_path.suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".bmp": "image/bmp",
    }
    media_type = media_type_map.get(ext, "image/jpeg")
    
    return FileResponse(
        path=str(image_path),
        media_type=media_type,
        filename=filename,
    )


@router.delete("/{image_id}", status_code=status.HTTP_200_OK)
def delete_image(
    image_id: int,
    db: Session = Depends(get_db),
):
    """
    删除图片及其相关标注文件
    """
    from ...services import annotation_storage
    
    image = image_repository.get_image_by_id(db, image_id)
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图片不存在")

    # 删除图片文件
    image_path = Path(settings.images_dir) / image.filename
    if image_path.exists():
        try:
            image_path.unlink()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"删除图片文件失败 {image_path}: {e}")

    # 删除标注文件
    stem = Path(image.filename).stem
    manual_annotation_path = Path(settings.manual_annotation_dir) / f"{stem}.txt"
    if manual_annotation_path.exists():
        try:
            manual_annotation_path.unlink()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"删除手工标注文件失败 {manual_annotation_path}: {e}")

    auto_annotation_path = Path(settings.auto_annotation_dir) / f"{stem}.txt"
    if auto_annotation_path.exists():
        try:
            auto_annotation_path.unlink()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"删除自动标注文件失败 {auto_annotation_path}: {e}")

    # 删除数据库记录
    image_repository.delete_image(db, image_id)

    return {"message": "图片已删除", "deleted_id": image_id}

