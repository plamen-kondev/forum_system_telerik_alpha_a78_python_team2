from fastapi import APIRouter, Depends, Path, status

from app.common.auth import get_current_user, require_admin, require_not_blocked
from app.models.user import User
from app.models.tag import Tag, TagCreate, TagRequest, TagRequestCreate
from app.services import tag_service


router = APIRouter(prefix="/api/tags", tags=["Tags"])


@router.get("", response_model=list[Tag])
def get_all_tags():
    return tag_service.get_all_tags()


@router.post("", response_model=Tag, status_code=status.HTTP_201_CREATED)
def create_tag(
    data: TagCreate,
    user: User = Depends(require_admin),
):
    return tag_service.create_tag(data, user)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int = Path(gt=0),
    user: User = Depends(require_admin),
):
    tag_service.delete_tag(tag_id, user)
    return None


@router.post(
    "/requests",
    response_model=TagRequest,
    status_code=status.HTTP_201_CREATED,
)
def request_tag(
    data: TagRequestCreate,
    user: User = Depends(require_not_blocked),
):
    return tag_service.request_tag(data, user)


@router.get("/requests", response_model=list[TagRequest])
def get_pending_requests(
    user: User = Depends(require_admin),
):
    return tag_service.get_pending_requests(user)


@router.post("/requests/{request_id}/approve", response_model=TagRequest)
def approve_tag_request(
    request_id: int = Path(gt=0),
    user: User = Depends(require_admin),
):
    return tag_service.review_tag_request(request_id, True, user)


@router.post("/requests/{request_id}/reject", response_model=TagRequest)
def reject_tag_request(
    request_id: int = Path(gt=0),
    user: User = Depends(require_admin),
):
    return tag_service.review_tag_request(request_id, False, user)
