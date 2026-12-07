"""Expose the on-demand camera capture endpoint."""

from base64 import b64encode
from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.middleware.middleware_session import require_session_owner
from backend.service.service_camera import CameraService
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse
from backend.utils.api_result import Result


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
        response_model=ApiResponse[dict[str, str | list[int]]],
        responses={
            401: {"description": "The client IP does not own the session."},
            503: {"description": "Camera capture is unavailable."},
        },
        dependencies=[Depends(require_session_owner)],
    )
    def capture_image() -> Response:
        """Capture a JPEG and its RGB buffer as base64 JSON data."""
        result = CameraController._service.capture_image()
        if result.is_failure:
            return send(result)

        jpeg, image_buffer = result.value
        data: dict[str, str | list[int]] = {
            "jpeg_base64": b64encode(jpeg).decode("ascii"),
            "image_buffer_base64": b64encode(
                image_buffer.tobytes(order="C")
            ).decode("ascii"),
            "image_buffer_shape": [int(size) for size in image_buffer.shape],
            "image_buffer_dtype": str(image_buffer.dtype),
            "image_buffer_color_format": "RGB",
        }
        return send(Result.ok(data))
