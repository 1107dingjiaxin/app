from pydantic import BaseModel, Field


class ImageBase(BaseModel):
    filename: str = Field(..., description="图片文件名，相对于数据集根目录")
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)


class ImageCreate(ImageBase):
    status: str = Field(default="pending")
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)


class ImageRead(ImageBase):
    id: int
    status: str
    confidence: float | None

    class Config:
        from_attributes = True


class ImageStatusUpdate(BaseModel):
    status: str = Field(..., description="新的图片处理状态")
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)

