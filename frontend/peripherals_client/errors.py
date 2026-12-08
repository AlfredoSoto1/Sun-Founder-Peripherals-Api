"""Errors raised by the Peripherals API client."""


class PeripheralsApiError(RuntimeError):
    """An HTTP, API-envelope, network, or response-format failure."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        code: int | None = None,
        payload: object | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.payload = payload
