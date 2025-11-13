from fastapi import FastAPI

from .api import api_router
from .core.config import settings
from .core.init_db import init_db

app = FastAPI(title="YOLO Annotator Backend", version="0.1.0")

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(api_router, prefix=settings.api_v1_prefix)

@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)