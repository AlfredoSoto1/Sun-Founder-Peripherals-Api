"""Create and expose the FastAPI application."""

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.controller.controller_camera import CameraController
from backend.controller.controller_buzzer import BuzzerController
from backend.controller.controller_robot import RobotController
from backend.controller.controller_servo import ServoController
from backend.controller.controller_session import SessionController
from backend.controller.controller_ultrasonic import UltrasonicController
from backend.hardware.hw_buzzer import RaspberryPiActiveBuzzer
from backend.hardware.hw_camera import RaspberryPiCamera
from backend.hardware.hw_servo import RaspberryPiGateServo
from backend.hardware.hw_ultrasonic import RaspberryPiUltrasonicSensors
from backend.repository.repository_session import SessionRepository
from backend.service.service_camera import CameraService
from backend.service.service_buzzer import BuzzerService
from backend.service.service_robot import RobotService
from backend.service.service_servo import ServoService
from backend.service.service_session import SessionService
from backend.service.service_ultrasonic import UltrasonicService
from backend.middleware.middleware_session import SessionAuthorizationError
from backend.utils.api_database import Database
from backend.utils.api_error import AppError
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse, ErrorInfo
from backend.utils.api_result import Result


_LOGGER = logging.getLogger(__name__)


async def handle_session_authorization_error(
    request: Request,
    error: SessionAuthorizationError,
) -> Response:
    """Return authorization failures in the API's standard response envelope."""
    return send(Result.fail(AppError.unauthorized(error.message)))


async def handle_http_exception(
    request: Request,
    error: StarletteHTTPException,
) -> JSONResponse:
    """Return framework HTTP errors using the standard API response envelope."""
    payload = ApiResponse(
        status="error",
        error=ErrorInfo(
            code=error.status_code,
            message=str(error.detail),
        ),
    )
    return JSONResponse(
        status_code=error.status_code,
        content=payload.model_dump(mode="json"),
        headers=error.headers,
    )


def create_app() -> FastAPI:
    """Build the application and wire its controller, service, and hardware layers."""
    camera_hardware = RaspberryPiCamera()
    ultrasonic_hardware = RaspberryPiUltrasonicSensors()
    buzzer_hardware = RaspberryPiActiveBuzzer()
    servo_hardware = RaspberryPiGateServo()
    hardware_adapters = (
        camera_hardware,
        ultrasonic_hardware,
        buzzer_hardware,
        servo_hardware,
    )
    session_repository = SessionRepository(Database())
    session_service = SessionService(session_repository)

    async def clear_idle_sessions() -> None:
        """Release the session slot even if no further requests arrive."""
        while True:
            await asyncio.sleep(1)
            try:
                await asyncio.to_thread(session_service.expire_idle)
            except Exception:
                _LOGGER.exception("Failed to expire an idle session.")

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        cleanup_task = asyncio.create_task(clear_idle_sessions())
        try:
            yield
        finally:
            cleanup_task.cancel()
            with suppress(asyncio.CancelledError):
                await cleanup_task
            for adapter in hardware_adapters:
                try:
                    adapter.close()
                except Exception:
                    _LOGGER.exception(
                        "Failed to close hardware adapter %s.",
                        type(adapter).__name__,
                    )

    app = FastAPI(
        title="Sun Founder Peripherals API",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.hardware_adapters = hardware_adapters
    app.state.session_service = session_service

    @app.middleware("http")
    async def refresh_session_after_request(request: Request, call_next) -> Response:
        """Count inactivity from the end of the last authorized API call."""
        try:
            return await call_next(request)
        finally:
            owner_ip = getattr(request.state, "session_owner_ip", None)
            if owner_ip is not None:
                try:
                    await asyncio.to_thread(session_service.refresh_activity, owner_ip)
                except Exception:
                    _LOGGER.exception("Failed to refresh session activity.")

    app.add_exception_handler(
        SessionAuthorizationError,
        handle_session_authorization_error,
    )
    app.add_exception_handler(
        StarletteHTTPException,
        handle_http_exception,
    )

    camera_service = CameraService(camera_hardware)
    camera_controller = CameraController(camera_service)
    app.include_router(camera_controller.router)

    ultrasonic_controller = UltrasonicController(
        UltrasonicService(ultrasonic_hardware)
    )
    app.include_router(ultrasonic_controller.router)

    buzzer_controller = BuzzerController(BuzzerService(buzzer_hardware))
    app.include_router(buzzer_controller.router)

    robot_controller = RobotController(RobotService())
    app.include_router(robot_controller.router)

    servo_controller = ServoController(ServoService(servo_hardware))
    app.include_router(servo_controller.router)

    session_controller = SessionController(session_service)
    app.include_router(session_controller.router)

    return app


app = create_app()
