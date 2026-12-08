from app.models.tag import Tag, TagCreate, TagRequest, TagRequestCreate
from app.repositories import tag_repository
from app.common.exceptions import (
    AppError,
    NotFoundError,
    ForbiddenError,
    BadRequestError,
)
from app.common.auth import User


def get_all_tags() -> list[Tag]:
    return tag_repository.get_all_tags()


def create_tag(data: TagCreate, user: User) -> Tag:
    if not user.is_admin:
        raise ForbiddenError("Admin access required")

    if tag_repository.tag_exists(data.name):
        raise BadRequestError("Tag already exists")

    tag_id = tag_repository.create_tag(data.name.lower())
    tag = tag_repository.get_tag_by_id(tag_id)

    if tag is None:
        raise AppError("Failed to retrieve newly created tag")

    return tag


def delete_tag(tag_id: int, user: User) -> None:
    if not user.is_admin:
        raise ForbiddenError("Admin access required")

    tag = tag_repository.get_tag_by_id(tag_id)

    if tag is None:
        raise NotFoundError("Tag not found")

    tag_repository.delete_tag(tag_id)


def request_tag(data: TagRequestCreate, user: User) -> TagRequest:
    if tag_repository.tag_exists(data.name):
        raise BadRequestError("This tag already exists")

    if tag_repository.pending_request_exists(data.name):
        raise BadRequestError("A request for this tag is already pending")

    request_id = tag_repository.create_tag_request(data.name.lower(), user.id)
    request = tag_repository.get_tag_request_by_id(request_id)

    if request is None:
        raise AppError("Failed to retrieve tag request")

    return request


def get_pending_requests(user: User) -> list[TagRequest]:
    if not user.is_admin:
        raise ForbiddenError("Admin access required")

    return tag_repository.get_pending_tag_requests()


def review_tag_request(
    request_id: int,
    approve: bool,
    user: User,
) -> TagRequest:
    if not user.is_admin:
        raise ForbiddenError("Admin access required")

    request = tag_repository.get_tag_request_by_id(request_id)

    if request is None:
        raise NotFoundError("Tag request not found")

    if request.status != "pending":
        raise BadRequestError("Tag request has already been reviewed")

    if approve:
        if tag_repository.tag_exists(request.name):
            raise BadRequestError("This tag already exists")

        tag_repository.create_tag(request.name.lower())
        status = "approved"
    else:
        status = "rejected"

    tag_repository.review_tag_request(
        request_id,
        user.id,
        status,
    )

    updated_request = tag_repository.get_tag_request_by_id(request_id)

    if updated_request is None:
        raise AppError("Failed to retrieve reviewed tag request")

    return updated_request