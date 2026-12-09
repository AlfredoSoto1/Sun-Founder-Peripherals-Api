"""HTTP client methods for the backend's peripheral controllers."""

from __future__ import annotations

import base64
import binascii
import json
import math
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from .errors import PeripheralsApiError
from .models import (
    BuzzerResult,
    CameraCapture,
    GateResult,
    RobotCoordinatesResult,
    RobotResetResult,
    SessionDropResult,
    SessionResult,
    UltrasonicReading,
)


class PeripheralsClient:
    """Call the session, camera, ultrasonic, buzzer, gate, and robot API routes."""

    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty HTTP or HTTPS URL.")
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")

        normalized_base_url = base_url.strip().rstrip("/")
        parsed_url = urlsplit(normalized_base_url)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise ValueError("base_url must include an http:// or https:// host.")

        self.base_url = normalized_base_url
        self.timeout = timeout

    def acquire_session(self) -> SessionResult:
        """Acquire the session for the client IP seen by the backend."""
        data = self._request("POST", "/sessions/acquire")
        return SessionResult(acquired=_require_bool(data, "acquired"))

    def drop_session(self) -> SessionDropResult:
        """Drop the session owned by the client IP seen by the backend."""
        data = self._request("DELETE", "/sessions/drop")
        return SessionDropResult(dropped=_require_bool(data, "dropped"))

    def capture_image(self) -> CameraCapture:
        """Capture the RGB buffer and its metadata from the camera."""
        data = _require_mapping(self._request("GET", "/pictures/capture"))
        shape_value = data.get("image_buffer_shape")
        if (
            not isinstance(shape_value, list)
            or len(shape_value) != 3
            or any(type(size) is not int or size <= 0 for size in shape_value)
            or shape_value[2] != 3
            or data.get("image_buffer_dtype") != "uint8"
            or data.get("image_buffer_color_format") != "RGB"
        ):
            raise _invalid_response("Camera RGB metadata is invalid.", data)

        try:
            image_buffer = _decode_base64(data.get("image_buffer_base64"))
        except (binascii.Error, ValueError, TypeError) as error:
            raise _invalid_response("Camera image data is invalid.", data) from error

        shape = (shape_value[0], shape_value[1], shape_value[2])
        expected_length = shape[0] * shape[1] * shape[2]
        if len(image_buffer) != expected_length:
            raise _invalid_response("Camera image data has an invalid size.", data)

        return CameraCapture(
            image_buffer=image_buffer,
            shape=shape,
            dtype="uint8",
            color_format="RGB",
        )

    def read_ultrasonic(self, sensor_id: int) -> UltrasonicReading:
        """Read sensor 1 or 2 and return its distance in centimeters."""
        if type(sensor_id) is not int or sensor_id not in (1, 2):
            raise ValueError("sensor_id must be 1 or 2.")
        data = _require_mapping(
            self._request("GET", f"/sensors/ultrasonic/{sensor_id}")
        )
        try:
            result_sensor_id = int(data["sensor_id"])
            distance_cm = float(data["distance_cm"])
        except (KeyError, TypeError, ValueError) as error:
            raise _invalid_response("Ultrasonic response is invalid.", data) from error
        return UltrasonicReading(
            sensor_id=result_sensor_id,
            distance_cm=distance_cm,
        )

    def set_buzzer(
        self,
        active: bool,
        duration_seconds: float | None = None,
    ) -> BuzzerResult:
        """Turn the active buzzer on or off, optionally for a duration."""
        if not isinstance(active, bool):
            raise TypeError("active must be a bool.")
        if duration_seconds is not None:
            if isinstance(duration_seconds, bool) or not isinstance(
                duration_seconds, (int, float)
            ):
                raise TypeError("duration_seconds must be a number or None.")
            if duration_seconds <= 0 or duration_seconds > 120:
                raise ValueError("duration_seconds must be greater than 0 and at most 120.")
            if not active:
                raise ValueError("duration_seconds can only be set when turning the buzzer on.")

        body: dict[str, Any] = {"active": active}
        if duration_seconds is not None:
            body["duration_seconds"] = duration_seconds
        data = self._request(
            "PUT",
            "/buzzer",
            body=body,
        )
        return BuzzerResult(active=_require_bool(data, "active"))

    def open_gate(self) -> GateResult:
        """Open the servo gate."""
        data = self._request("POST", "/gate/open")
        return GateResult(open=_require_bool(data, "open"))

    def close_gate(self) -> GateResult:
        """Close the servo gate."""
        data = self._request("POST", "/gate/close")
        return GateResult(open=_require_bool(data, "open"))

    def send_coordinates(
        self, coordinate_id: int, x: float, y: float, theta: float,
    ) -> RobotCoordinatesResult:
        """Write a robot coordinate command through the API."""
        if type(coordinate_id) is not int or coordinate_id < 0:
            raise ValueError("coordinate_id must be a non-negative integer.")
        for name, value in (("x", x), ("y", y), ("theta", theta)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name} must be a number.")
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite.")

        data = _require_mapping(self._request(
            "POST", "/robot/coordinates",
            body={"id": coordinate_id, "x": x, "y": y, "theta": theta},
        ))
        if type(data.get("id")) is not int or data["id"] < 0:
            raise _invalid_response("Robot coordinate ID is invalid.", data)
        for name in ("x", "y", "theta"):
            value = data.get(name)
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise _invalid_response("Robot coordinates are invalid.", data)
        return RobotCoordinatesResult(
            id=data["id"], x=float(data["x"]),
            y=float(data["y"]), theta=float(data["theta"]),
        )

    def reset_robot(self) -> RobotResetResult:
        """Write the server-configured reset pose through the API."""
        data = self._request("POST", "/robot/reset")
        return RobotResetResult(reset=_require_bool(data, "reset"))

    def _request(
        self,
        method: str,
        path: str,
        *,
        body: dict[str, Any] | None = None,
    ) -> Any:
        encoded_body = None
        headers = {"Accept": "application/json"}
        if body is not None:
            encoded_body = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(
            f"{self.base_url}{path}",
            data=encoded_body,
            headers=headers,
            method=method,
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                status_code = response.status
                response_bytes = response.read()
        except HTTPError as error:
            status_code = error.code
            response_bytes = error.read()
            error.close()
        except URLError as error:
            raise PeripheralsApiError(
                f"Could not reach the Peripherals API at {self.base_url}.",
            ) from error
        except OSError as error:
            raise PeripheralsApiError(
                f"Could not reach the Peripherals API at {self.base_url}.",
            ) from error

        try:
            envelope = json.loads(response_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise PeripheralsApiError(
                "The API returned an invalid JSON response.",
                status_code=status_code,
                code=status_code,
            ) from error

        if not isinstance(envelope, dict):
            raise PeripheralsApiError(
                "The API returned an invalid response envelope.",
                status_code=status_code,
                code=status_code,
                payload=envelope,
            )

        if not 200 <= status_code < 300 or envelope.get("status") != "success":
            error_info = envelope.get("error")
            if not isinstance(error_info, dict):
                error_info = {}
            message = error_info.get("message")
            if not isinstance(message, str):
                message = f"The API request failed with status {status_code}."
            code = error_info.get("code")
            if not isinstance(code, int):
                code = status_code
            raise PeripheralsApiError(
                message,
                status_code=status_code,
                code=code,
                payload=envelope,
            )

        return envelope.get("data")


def _decode_base64(value: object) -> bytes:
    if not isinstance(value, str):
        raise TypeError("Base64 image field must be a string.")
    return base64.b64decode(value, validate=True)


def _require_mapping(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PeripheralsApiError(
            "The API returned data in an unexpected format.",
            status_code=200,
            code=200,
            payload=value,
        )
    return value


def _require_bool(data: object, field: str) -> bool:
    mapping = _require_mapping(data)
    value = mapping.get(field)
    if not isinstance(value, bool):
        raise _invalid_response(f"API field {field!r} is not a boolean.", mapping)
    return value


def _invalid_response(message: str, payload: object) -> PeripheralsApiError:
    return PeripheralsApiError(
        message,
        status_code=200,
        code=200,
        payload=payload,
    )
