"""Expose session acquisition to HTTP clients."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Request, Response

from backend.middleware.middleware_session import (
    require_session_owner,
    require_unacquired_session,
)
from backend.service.service_session import SessionService
from backend.utils.api_response import ApiResponse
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
        response_model=ApiResponse[dict[str, bool]],
        responses={401: {"description": "The session slot is already occupied."}},
        dependencies=[Depends(require_unacquired_session)],
    )
    def acquire_session(
        request: Request,
    ) -> ApiResponse[dict[str, bool]] | Response:
        """Acquire the singleton session for the requesting client's IP."""
        client_ip = request.state.client_ip
        return send(SessionController._service.acquire(client_ip))

    @staticmethod
    @router.delete(
        "/sessions/drop",
        tags=["sessions"],
        response_model=ApiResponse[dict[str, bool]],
        responses={401: {"description": "The client IP does not own the session."}},
        dependencies=[Depends(require_session_owner)],
    )
    def drop_session(request: Request) -> ApiResponse[dict[str, bool]] | Response:
        """Drop the active session owned by the requesting client's IP."""
        return send(SessionController._service.drop(request.state.client_ip))
