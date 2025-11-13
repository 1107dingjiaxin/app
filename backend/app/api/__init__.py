from fastapi import APIRouter

from .routes import annotations, images, training

api_router = APIRouter()
api_router.include_router(images.router, prefix="/images", tags=["images"])
api_router.include_router(annotations.router, prefix="/annotations", tags=["annotations"])
api_router.include_router(training.router, prefix="/training", tags=["training"])

__all__ = ["api_router"]

