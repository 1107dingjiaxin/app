from sqlalchemy import Column, Integer, String, Float
from .base import Base

class ImageMeta(Base):
    __tablename__ = "image_meta"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, nullable=False)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    status = Column(String, default="pending")       # pending / manual / auto / reviewed
    confidence = Column(Float, nullable=True)