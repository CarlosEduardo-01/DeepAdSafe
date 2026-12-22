from contextlib import asynccontextmanager

from fastapi import FastAPI
from .routers.detection import router as detection_router
from .services.inference import vision_model

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the model before accepting requests
    vision_model.load()
    yield

def create_app() -> FastAPI:
    app = FastAPI(
        title="DeepAdSafe API",
        description="API for detecting AI-generated images and fraudulent ads.",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Routes
    app.include_router(detection_router, prefix="/detect", tags=["Detection"])

    return app

app = create_app()
