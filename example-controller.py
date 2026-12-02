"""Expose public association reads and authorized revision management."""

from typing import Annotated, ClassVar, Literal

from fastapi import APIRouter, Body, Path, Response

from backend.dtos.dto_association import (
    AssociationDTO,
    PartialAssociationDTO,
    QueryAssociationsDTO,
)
from backend.service.service_associations import AssociationsService
from backend.utils.api_response import ApiResponse
from backend.utils.envelope import send, send_page


class AssociationsController:
    """Handle association HTTP requests through the service layer."""

    router = APIRouter()
    _service: ClassVar[AssociationsService]

    def __init__(self, service: AssociationsService) -> None:
        """Store the association service used by static route handlers.

        Args:
            service: Service that coordinates association operations.
        """
        AssociationsController._service = service

    @staticmethod
    @router.api_route(
        "/associations",
        methods=["QUERY"],
        tags=["associations"],
        response_model=ApiResponse[list[AssociationDTO]],
    )
    async def get_public_associations(
        filters: Annotated[QueryAssociationsDTO, Body()],
    ) -> ApiResponse[list[AssociationDTO]] | Response:
        """Search public associations while always excluding non-Published rows.

        Args:
            filters: Validated search, sort, and pagination filters.

        Returns:
            Matching Published associations and page metadata.
        """
        result = await AssociationsController._service.get_associations(
            filters,
            exclude_draft=True,
        )
        return send_page(result, limit=filters.limit, page_index=filters.page_index)

    @staticmethod
    @router.api_route(
        "/associations/admin",
        methods=["QUERY"],
        tags=["associations", "auth_req", "permission:associations.access"],
        response_model=ApiResponse[list[AssociationDTO]],
    )
    async def get_associations(
        filters: Annotated[QueryAssociationsDTO, Body()],
    ) -> ApiResponse[list[AssociationDTO]] | Response:
        """List association revisions for the authorized admin workspace.

        Args:
            filters: Validated status, search, sorting, and page filters.

        Returns:
            Matching associations and page metadata.
        """
        result = await AssociationsController._service.get_associations(filters)
        return send_page(result, limit=filters.limit, page_index=filters.page_index)

    @staticmethod
    @router.get(
        "/associations/{association_id}",
        tags=["associations"],
        response_model=ApiResponse[AssociationDTO],
    )
    async def get_association(
        association_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    ) -> ApiResponse[AssociationDTO] | Response:
        """Return one Published association by ID.

        Args:
            association_id: Public association identifier.

        Returns:
            The matching association or a not-found response.
        """
        return send(await AssociationsController._service.get_association(association_id))

    @staticmethod
    @router.put(
        "/associations/admin",
        tags=["associations", "auth_req", "permission:associations.access"],
        response_model=ApiResponse[int],
    )
    async def put_association(
        association: PartialAssociationDTO,
    ) -> ApiResponse[int] | Response:
        """Create a draft, create a revision, or update a draft.

        Args:
            association: Partial content with an optional draft or source ID.

        Returns:
            The saved association ID or a standard error response.
        """
        return send(await AssociationsController._service.put_association(association))

    @staticmethod
    @router.post(
        "/associations/admin/{association_id}/publish",
        tags=["associations", "auth_req", "permission:associations.access"],
        response_model=ApiResponse[int],
    )
    async def publish_association(
        association_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    ) -> ApiResponse[int] | Response:
        """Publish a Draft or Archived association and replace its predecessor.

        Args:
            association_id: Integer ID of the revision to publish.

        Returns:
            The published association ID or a not-found response.
        """
        return send(
            await AssociationsController._service.publish_association(association_id)
        )

    @staticmethod
    @router.patch(
        "/associations/admin/{association_id}/archive",
        tags=["associations", "auth_req", "permission:associations.access"],
        response_model=ApiResponse[Literal["updated"]],
    )
    async def archive_association(
        association_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    ) -> ApiResponse[Literal["updated"]] | Response:
        """Archive a Published association by integer ID.

        Args:
            association_id: Integer ID of the Published association.

        Returns:
            ``"updated"`` or a not-found response.
        """
        return send(
            await AssociationsController._service.archive_association(association_id)
        )

    @staticmethod
    @router.delete(
        "/associations/admin/{association_id}",
        tags=["associations", "auth_req", "permission:associations.access"],
        response_model=ApiResponse[Literal["deleted"]],
    )
    async def delete_association(
        association_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    ) -> ApiResponse[Literal["deleted"]] | Response:
        """Delete a Draft or Archived association by integer ID.

        Args:
            association_id: Integer ID of the revision to delete.

        Returns:
            ``"deleted"`` or a not-found response.
        """
        return send(
            await AssociationsController._service.delete_association(association_id)
        )
