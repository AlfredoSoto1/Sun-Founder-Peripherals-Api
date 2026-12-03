"""Expose session acquisition to HTTP clients."""

from typing import ClassVar

from fastapi import APIRouter, Request, Response

from backend.service.service_session import SessionService
from backend.utils.api_error import AppError
from backend.utils.api_response import ApiResponse
from backend.utils.api_result import Result
from backend.utils.api_envelope import send


class SessionController:
    """Handle session HTTP requests through the service layer."""

    router = APIRouter()
    _service: ClassVar[SessionService]

    def __init__(self, service: SessionService) -> None:
        SessionController._service = service

    @staticmethod
    @router.post(
        "/sessions/acquire",
        tags=["sessions"],
        response_model=ApiResponse[dict[str, str | bool]],
    )
    def acquire_session(
        request: Request,
    ) -> ApiResponse[dict[str, str | bool]] | Response:
        """Acquire the singleton session for the requesting client's IP."""
        if request.client is None:
            return send(
                Result.fail(
                    AppError.bad_request("Client IP address is unavailable.")
                )
            )

        client_ip = request.client.host
        return send(SessionController._service.acquire(client_ip))

    @staticmethod
    @router.delete(
        "/sessions/drop",
        tags=["sessions"],
        response_model=ApiResponse[dict[str, bool]],
    )
    def drop_session(request: Request) -> ApiResponse[dict[str, bool]] | Response:
        """Drop the active session owned by the requesting client's IP."""
        if request.client is None:
            return send(
                Result.fail(
                    AppError.bad_request("Client IP address is unavailable.")
                )
            )

        return send(SessionController._service.drop(request.client.host))
