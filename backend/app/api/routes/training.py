from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ...repositories import image_repository
from ...services import yolo_trainer
from ..deps import get_db

router = APIRouter()


@router.post("/run", status_code=status.HTTP_200_OK)
def run_training(db: Session = Depends(get_db)):
    manual_count = len(image_repository.get_images_by_status(db, "manual"))
    if manual_count == 0:
        raise HTTPException(status_code=400, detail="没有人工标注的图片，无法启动训练")

    try:
        weights_path = yolo_trainer.run_training(db)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"训练失败: {exc}") from exc

    return {
        "message": "训练完成",
        "weights_path": str(weights_path),
        "manual_samples": manual_count,
    }

