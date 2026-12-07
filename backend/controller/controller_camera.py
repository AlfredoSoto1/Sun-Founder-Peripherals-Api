"""Expose the on-demand camera capture endpoint."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.middleware.middleware_session import require_session_owner
from backend.service.service_camera import CameraService
from backend.utils.api_envelope import send


class CameraController:
    """Handle camera HTTP requests through the service layer."""

    router = APIRouter()
    _service: ClassVar[CameraService]

    def __init__(self, service: CameraService) -> None:
        CameraController._service = service

    @staticmethod
    @router.get(
        "/pictures/capture",
        tags=["camera"],
        response_class=Response,
        responses={
            200: {"content": {"image/jpeg": {}}},
            401: {"description": "The client IP does not own the session."},
            503: {"description": "Camera capture is unavailable."},
        },
        dependencies=[Depends(require_session_owner)],
    )
    def capture_image() -> Response:
        """Capture and return the current image as JPEG data."""
        result = CameraController._service.capture_image()
        if result.is_failure:
            return send(result)
        return Response(content=result.value, media_type="image/jpeg")
