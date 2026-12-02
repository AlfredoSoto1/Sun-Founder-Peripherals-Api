"""Create the FastAPI application and wire its dependencies.

Registers middleware and API routes and manages database connections
through the application lifespan.
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI

from backend.controller.controller_audit_logs import AuditLogsController
from backend.controller.controller_graduate import GraduateController
from backend.controller.controller_authentication import AuthenticationController
from backend.controller.controller_data_sync import DataSyncController
from backend.controller.controller_course_catalog import CourseCatalogController
from backend.controller.controller_curricula import CurriculaController
from backend.controller.controller_people import PeopleController
from backend.controller.controller_faq import FaqController
from backend.controller.controller_health import HealthController
from backend.controller.controller_media_files import MediaFilesController
from backend.controller.controller_labs import LabController
from backend.controller.controller_portal_users import PortalUsersController
from backend.controller.controller_associations import AssociationsController
from backend.controller.controller_posts import PostsController
from backend.controller.controller_roles_permissions import RolesPermissionsController
from backend.middleware.middleware_authorization import (
    register_authorization_middleware,
)
from backend.middleware.middleware_errors import register_error_handlers
from backend.repository.repository_graduate import GraduateRepository
from backend.repository.repository_authentication import AuthenticationRepository
from backend.repository.repository_authorization import AuthorizationRepository
from backend.repository.repository_data_sync import DataSyncRepository
from backend.repository.repository_course_catalog import CourseCatalogRepository
from backend.repository.repository_curricula import CurriculumRepository
from backend.repository.repository_people import PeopleRepository
from backend.repository.repository_faq import FaqRepository
from backend.repository.repository_health import HealthRepository
from backend.repository.repository_labs import LabRepository
from backend.repository.repository_portal_users import PortalUsersRepository
from backend.repository.repository_associations import AssociationsRepository
from backend.repository.repository_audit_logs import AuditLogsRepository
from backend.repository.repository_posts import PostsRepository
from backend.repository.repository_media_files import MediaFilesRepository
from backend.repository.repository_roles_permissions import RolesPermissionsRepository
from backend.service.service_graduate import GraduateService
from backend.service.service_authentication import AuthenticationService
from backend.service.service_authorization import AuthorizationService
from backend.service.service_data_sync import DataSyncService
from backend.service.service_course_catalog import CourseCatalogService
from backend.service.service_email import EmailService
from backend.repository.repository_health import HealthRepository
from backend.service.service_people import PeopleService
from backend.service.service_faq import FaqService
from backend.service.service_curricula import CurriculumService
from backend.service.service_health import HealthService
from backend.service.service_labs import LabService
from backend.service.service_portal_users import PortalUsersService
from backend.service.service_associations import AssociationsService
from backend.service.service_audit_logs import AuditLogsService
from backend.service.service_posts import PostsService
from backend.service.service_media_files import MediaFilesService
from backend.service.service_roles_permissions import RolesPermissionsService
from backend.utils.database import DatabaseConnectionProvider

EmailService._load_backend_environment()
EmailService()

API_V1_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Start pools before requests and release them at shutdown.
    This ensures that the database connection pool is available for
    asynchronous curriculum queries.
    """
    connection_provider = app.state.database_connection_provider
    data_sync_task: asyncio.Task[None] | None = None
    connection_provider.open()
    try:
        await connection_provider.open_async()
        data_sync_task = asyncio.create_task(DataSyncService._run_scheduler())
        yield
    finally:
        if data_sync_task is not None:
            data_sync_task.cancel()
            try:
                await data_sync_task
            except asyncio.CancelledError:
                pass
        try:
            await connection_provider.close_async()
        finally:
            connection_provider.close()


def create_api_router(
    api_v1_prefix: str,
    connection_provider: DatabaseConnectionProvider,
    authorization_service: AuthorizationService,
) -> APIRouter:
    """Build versioned feature routes and unversioned health routes.

    Authentication is mounted under ``/auth``. Endpoint authorization rules
    are applied by middleware configured in ``create_app``.
    """
    router = APIRouter()

    # Constructors wire dependencies for the static pipeline methods.
    curriculum_service = CurriculumService(
        CurriculumRepository(), connection_provider)
    curricula_controller = CurriculaController(curriculum_service)
    posts_service = PostsService(PostsRepository(), connection_provider)
    posts_controller = PostsController(posts_service)
    media_files_service = MediaFilesService(MediaFilesRepository(), connection_provider)
    media_files_controller = MediaFilesController(media_files_service)
    associations_service = AssociationsService(
        AssociationsRepository(), connection_provider
    )
    associations_controller = AssociationsController(associations_service)
    audit_logs_service = AuditLogsService(
        AuditLogsRepository(),
        connection_provider,
    )
    audit_logs_controller = AuditLogsController(audit_logs_service)

    roles_permissions_service = RolesPermissionsService(
        RolesPermissionsRepository(),
        connection_provider,
    )
    roles_permissions_controller = RolesPermissionsController(
        roles_permissions_service,
        authorization_service,
    )

    portal_users_service = PortalUsersService(
        PortalUsersRepository(),
        connection_provider,
    )
    portal_users_controller = PortalUsersController(portal_users_service)

    authentication_service = AuthenticationService(
        AuthenticationRepository(),
        PortalUsersRepository(),
        connection_provider,
    )
    authentication_controller = AuthenticationController(
        authentication_service)

    people_service = PeopleService(
        PeopleRepository(), connection_provider)
    people_controller = PeopleController(people_service)

    lab_service = LabService(
        LabRepository(),
        connection_provider,
    )
    lab_controller = LabController(lab_service)
    graduate_service = GraduateService(GraduateRepository(), connection_provider)
    graduate_controller = GraduateController(graduate_service)
    faq_service = FaqService(FaqRepository(), connection_provider)
    faq_controller = FaqController(faq_service)

    health_service = HealthService(HealthRepository())
    health_controller = HealthController(health_service)
    course_catalog_service = CourseCatalogService(
        CourseCatalogRepository(),
        connection_provider,
    )
    course_catalog_controller = CourseCatalogController(course_catalog_service)

    data_sync_service = DataSyncService(DataSyncRepository(), connection_provider)
    data_sync_controller = DataSyncController(data_sync_service)

    # Register versioned API routes for curricula
    api_v1_router = APIRouter(prefix=api_v1_prefix)
    api_v1_router.include_router(curricula_controller.router)
    api_v1_router.include_router(graduate_controller.router)
    api_v1_router.include_router(faq_controller.router)
    api_v1_router.include_router(posts_controller.router)
    api_v1_router.include_router(associations_controller.router)
    api_v1_router.include_router(audit_logs_controller.router)
    api_v1_router.include_router(roles_permissions_controller.router)
    api_v1_router.include_router(portal_users_controller.router)
    # The auth router provides login/logout/reset only; it does not guard routes.
    api_v1_router.include_router(
        authentication_controller.router, prefix="/auth")
    api_v1_router.include_router(course_catalog_controller.router)
    api_v1_router.include_router(media_files_controller.router)
    api_v1_router.include_router(data_sync_controller.router)
    api_v1_router.include_router(people_controller.router)
    api_v1_router.include_router(lab_controller.router)
    router.include_router(api_v1_router)

    # Register unversioned health routes
    router.include_router(health_controller.router)

    return router


def create_app(
    database_connection_provider: DatabaseConnectionProvider | None = None,
) -> FastAPI:
    """Create the API and register middleware from the middleware package.

    Add the ``auth_req`` tag to a route or router to require a valid session.
    Add ``permission:<tag>`` tags to require specific user permissions.

    Args:
        database_connection_provider: Optional shared PostgreSQL provider.

    Returns:
        The configured FastAPI application.
    """
    connection_provider = database_connection_provider or DatabaseConnectionProvider()

    app = FastAPI(
        title="ECE Health API",
        version="1.0.0",
        lifespan=lifespan,
    )
    # OpenAPI 3.2 defines QUERY operations for Swagger UI.
    app.openapi_version = "3.2.0"
    app.state.database_connection_provider = connection_provider
    authorization_service = AuthorizationService(
        AuthorizationRepository(),
        connection_provider,
    )
    register_authorization_middleware(
        app,
        authorization_service,
    )
    register_error_handlers(app)

    # Include the API router with versioned and health routes
    app.include_router(
        create_api_router(
            API_V1_PREFIX,
            connection_provider,
            authorization_service,
        )
    )

    return app


# Create the FastAPI application instance
app = create_app()
