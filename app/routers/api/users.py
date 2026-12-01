from fastapi import APIRouter, Depends, Query
from app.common.auth import get_current_user, require_admin
from app.models.user import BlockUpdate, RoleUpdate, User, UserOut, UserPublic, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get("",
            response_model=list[UserOut],
            summary="Search users (admin only)",
            description="Partial match on username, email, first name or last name. Empty search lists everyone.",
)
def search_users(
        search: str = Query("", description="Text to look for"),
        limit: int = Query(50, ge=1, le=100),
        offset: int = Query(0, ge=0),
        admin: User = Depends(require_admin),
):
    users = user_service.search_users(search, limit, offset)
    return [UserOut.from_user(u) for u in users]


@router.put(
    "/me",
    response_model=UserOut,
    summary="Update my profile",
    description="Change first name, last name and email. Username can't be changed.",
)
def update_me(data: UserUpdate, user: User = Depends(get_current_user)):
    return UserOut.from_user(user_service.update_profile(user, data))


@router.get(
    "/{user_id}",
    response_model=UserPublic,
    summary="Get a user's public profile",
    description="Only id and username - no personal info",
)
def get_user(user_id: int):
    user = user_service.get_user(user_id)
    return UserPublic(id=user.id, username = user.username)


@router.put(
    "/{user_id}/block",
    response_model=UserOut,
    summary="Block or unblock a user (admin only)",
    description='Send {"is_blocked": true} to block, false to unblock. Blocked users can or cannot post topics or replies.',
)
def set_blocked(user_id: int, data: BlockUpdate, admin: User = Depends(require_admin)):
    return UserOut.from_user(user_service.set_blocked(admin, user_id, data.is_blocked))


@router.put(
    "/{user_id}/role",
    response_model=UserOut,
    summary="Promote or demote a user (admin only)",
    description='Send {"role": "admin"} to promote, {"role": "user"} to demote.',
)
def set_role(user_id: int, data: RoleUpdate, admin: User = Depends(require_admin)):
    return UserOut.from_user(user_service.set_role(admin, user_id, data.role))