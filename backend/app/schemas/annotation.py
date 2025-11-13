from typing import List

from pydantic import BaseModel, Field


class AnnotationBox(BaseModel):
    class_id: int = Field(..., ge=0, description="YOLO 类别 ID")
    x_center: float = Field(..., ge=0.0, le=1.0)
    y_center: float = Field(..., ge=0.0, le=1.0)
    width: float = Field(..., ge=0.0, le=1.0)
    height: float = Field(..., ge=0.0, le=1.0)


class ManualAnnotationPayload(BaseModel):
    image_filename: str = Field(..., description="原始图片文件名")
    annotations: List[AnnotationBox] = Field(default_factory=list)

