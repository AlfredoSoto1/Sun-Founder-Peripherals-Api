"""Convert application results to the standard HTTP response envelope."""

from typing import TypeVar

from fastapi.responses import JSONResponse

from backend.utils.api_error import AppError
from backend.utils.api_response import ApiResponse, ErrorInfo
from backend.utils.api_result import Result

T = TypeVar("T")


def send(result: Result[T, AppError]) -> JSONResponse:
    """Return the success or error envelope as an HTTP JSON response."""
    if result.is_success:
        payload = ApiResponse(status="success", data=result.value)
        return JSONResponse(
            status_code=200,
            content=payload.model_dump(mode="json"),
        )

    error = result.error
    payload = ApiResponse(
        status="error",
        error=ErrorInfo(code=error.status_code, message=error.message),
    )
    return JSONResponse(
        status_code=error.status_code,
        content=payload.model_dump(mode="json"),
    )
