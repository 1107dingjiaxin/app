from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "YOLO Annotator Backend"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "sqlite:///backend/data/dataset_meta.db"
    dataset_root: str = "data"
    images_dir: str = "backend/data/images"
    manual_annotation_dir: str = "backend/data/annotations/manual"
    auto_annotation_dir: str = "backend/data/annotations/auto"
    classes_file: str = "configs/classes.yaml"
    yolo_base_model: str = "yolov8m.pt"
    training_epochs: int = 10
    training_batch_size: int = 8
    training_img_size: int = 640
    training_workdir: str = "backend/data/workdir"
    training_output_dir: str = "backend/data/runs"
    trained_weights_path: str = "backend/models/custom_best.pt"
    inference_confidence: float = 0.25
    inference_iou: float = 0.45

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()