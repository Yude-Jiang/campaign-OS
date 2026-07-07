from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.health import router as health_router
from app.api.pages import router as pages_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version=settings.app_version)
    app.mount("/static", StaticFiles(directory="static"), name="static")
    app.include_router(health_router, prefix="/health", tags=["health"])
    app.include_router(pages_router, tags=["pages"])
    return app


app = create_app()
