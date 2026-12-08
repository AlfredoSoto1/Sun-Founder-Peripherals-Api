"""Expose active buzzer control."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.dtos.dto_peripherals import BuzzerStateRequest
from backend.middleware.middleware_session import require_session_owner
from backend.service.service_buzzer import BuzzerService
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse


class BuzzerController:
    """Handle active buzzer requests through the service layer."""

    router = APIRouter(dependencies=[Depends(require_session_owner)])
    _service: ClassVar[BuzzerService]

    def __init__(self, service: BuzzerService) -> None:
        BuzzerController._service = service

    @staticmethod
    @router.put(
        "/buzzer",
        tags=["buzzer"],
        response_model=ApiResponse[dict[str, bool]],
        responses={503: {"description": "Buzzer hardware is not configured."}},
    )
    def set_active_buzzer(
        state: BuzzerStateRequest,
    ) -> ApiResponse[dict[str, bool]] | Response:
        """Turn the buzzer on, optionally for a duration, or turn it off."""
        return send(
            BuzzerController._service.set_active(
                state.active, state.duration_seconds
            )
        )
