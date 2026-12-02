"""Create and expose the FastAPI application."""

from fastapi import FastAPI

from backend.controller.get_picture_controller import GetPictureController
from backend.repository.get_picture_repository import GetPictureRepository
from backend.service.get_picture_service import GetPictureService


def create_app() -> FastAPI:
    """Build the application and wire the picture feature dependencies."""
    app = FastAPI(title="Sun Founder Peripherals API", version="0.1.0")

    repository = GetPictureRepository()
    service = GetPictureService(repository)
    controller = GetPictureController(service)
    app.include_router(controller.router)

    return app


app = create_app()
