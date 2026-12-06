"""Create and expose the FastAPI application."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.controller.controller_camera import CameraController
from backend.controller.controller_buzzer import BuzzerController
from backend.controller.controller_robot import RobotController
from backend.controller.controller_servo import ServoController
from backend.controller.controller_session import SessionController
from backend.controller.controller_ultrasonic import UltrasonicController
from backend.repository.repository_camera import CameraRepository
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
    """Build the application and wire the camera feature dependencies."""
    app = FastAPI(title="Sun Founder Peripherals API", version="0.1.0")
    app.add_exception_handler(
        SessionAuthorizationError,
        handle_session_authorization_error,
    )
    app.add_exception_handler(
        StarletteHTTPException,
        handle_http_exception,
    )

    repository = CameraRepository()
    service = CameraService(repository)
    controller = CameraController(service)
    app.include_router(controller.router)

    robot_controller = RobotController(RobotService())
    app.include_router(robot_controller.router)

    ultrasonic_controller = UltrasonicController(UltrasonicService())
    app.include_router(ultrasonic_controller.router)

    buzzer_controller = BuzzerController(BuzzerService())
    app.include_router(buzzer_controller.router)

    servo_controller = ServoController(ServoService())
    app.include_router(servo_controller.router)

    session_repository = SessionRepository(Database())
    session_service = SessionService(session_repository)
    app.state.session_service = session_service
    session_controller = SessionController(session_service)
    app.include_router(session_controller.router)

    return app


app = create_app()
