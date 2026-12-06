"""Expose servo-driven gate operations."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.middleware.middleware_session import require_session_owner
from backend.service.service_servo import ServoService
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse


class ServoController:
    """Handle servo and gate requests through the service layer."""

    router = APIRouter(dependencies=[Depends(require_session_owner)])
    _service: ClassVar[ServoService]

    def __init__(self, service: ServoService) -> None:
        ServoController._service = service

    @staticmethod
    @router.post(
        "/gate/open",
        tags=["servo", "gate"],
        response_model=ApiResponse[dict[str, bool]],
        responses={503: {"description": "Servo hardware is not configured."}},
    )
    def open_gate() -> ApiResponse[dict[str, bool]] | Response:
        """Open the gate using its servo."""
        return send(ServoController._service.open_gate())

    @staticmethod
    @router.post(
        "/gate/close",
        tags=["servo", "gate"],
        response_model=ApiResponse[dict[str, bool]],
        responses={503: {"description": "Servo hardware is not configured."}},
    )
    def close_gate() -> ApiResponse[dict[str, bool]] | Response:
        """Close the gate using its servo."""
        return send(ServoController._service.close_gate())
