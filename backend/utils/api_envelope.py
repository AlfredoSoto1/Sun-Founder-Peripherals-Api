"""Convert application results to the standard HTTP response envelope."""

from typing import TypeVar

from fastapi.responses import JSONResponse, Response

from backend.utils.api_error import AppError
from backend.utils.api_response import ApiResponse, ErrorInfo
from backend.utils.api_result import Result

T = TypeVar("T")


def send(result: Result[T, AppError]) -> ApiResponse[T] | Response:
    """Return a success envelope or an error envelope with its HTTP status."""
    if result.is_success:
        return ApiResponse(status="success", data=result.value)

    error = result.error
    payload = ApiResponse(
        status="error",
        error=ErrorInfo(code=error.status_code, message=error.message),
    )
    return JSONResponse(
        status_code=error.status_code,
        content=payload.model_dump(mode="json"),
    )
