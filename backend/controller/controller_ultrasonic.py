"""Expose ultrasonic distance readings."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.middleware.middleware_session import require_session_owner
from backend.service.service_ultrasonic import UltrasonicService
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse


class UltrasonicController:
    """Handle ultrasonic sensor requests through the service layer."""

    router = APIRouter(dependencies=[Depends(require_session_owner)])
    _service: ClassVar[UltrasonicService]

    def __init__(self, service: UltrasonicService) -> None:
        UltrasonicController._service = service

    @staticmethod
    @router.get(
        "/sensors/ultrasonic/{sensor_id}",
        tags=["ultrasonic"],
        response_model=ApiResponse[dict[str, int | float]],
        responses={
            404: {"description": "The ultrasonic sensor ID is invalid."},
            503: {"description": "Ultrasonic hardware is not configured."},
        },
    )
    def read_ultrasonic_sensor(
        sensor_id: int,
    ) -> ApiResponse[dict[str, int | float]] | Response:
        """Return one sensor's latest distance in centimeters."""
        return send(UltrasonicController._service.read_distance(sensor_id))
