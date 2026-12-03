"""Create and expose the FastAPI application."""

from fastapi import FastAPI

from backend.controller.controller_get_picture import GetPictureController
from backend.controller.controller_session import SessionController
from backend.repository.repository_get_picture import GetPictureRepository
from backend.repository.repository_session import SessionRepository
from backend.service.service_get_picture import GetPictureService
from backend.service.service_session import SessionService
from backend.utils.api_database import Database


def create_app() -> FastAPI:
    """Build the application and wire the picture feature dependencies."""
    app = FastAPI(title="Sun Founder Peripherals API", version="0.1.0")

    repository = GetPictureRepository()
    service = GetPictureService(repository)
    controller = GetPictureController(service)
    app.include_router(controller.router)

    session_repository = SessionRepository(Database())
    session_service = SessionService(session_repository)
    session_controller = SessionController(session_service)
    app.include_router(session_controller.router)

    return app


app = create_app()
