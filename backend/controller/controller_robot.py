"""Expose robot reset and coordinate operations."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.dtos.dto_peripherals import RobotCoordinatesRequest
from backend.middleware.middleware_session import require_session_owner
from backend.service.service_robot import RobotService
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse


class RobotController:
    """Handle robot requests through the service layer."""

    router = APIRouter(dependencies=[Depends(require_session_owner)])
    _service: ClassVar[RobotService]

    def __init__(self, service: RobotService) -> None:
        RobotController._service = service

    @staticmethod
    @router.post(
        "/robot/reset",
        tags=["robot"],
        response_model=ApiResponse[dict[str, bool]],
        responses={503: {"description": "Robot hardware is not configured."}},
    )
    def reset_robot() -> ApiResponse[dict[str, bool]] | Response:
        """Stop and reset the robot."""
        return send(RobotController._service.reset_robot())

    @staticmethod
    @router.post(
        "/robot/coordinates",
        tags=["robot"],
        response_model=ApiResponse[dict[str, bool]],
        responses={503: {"description": "Robot hardware is not configured."}},
    )
    def send_robot_coordinates(
        coordinates: RobotCoordinatesRequest,
    ) -> ApiResponse[dict[str, bool]] | Response:
        """Send an x/y coordinate pair to the robot."""
        return send(
            RobotController._service.send_coordinates(
                coordinates.x,
                coordinates.y,
            )
        )
