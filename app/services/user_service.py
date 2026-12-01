from app.common.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.user import User, Role, UserUpdate
from app.repositories import user_repository

def get_user(user_id: int) -> User:
    user = user_repository.get_by_id(user_id)
    if user is None:
        raise NotFoundError("User not found")
    return user

def search_users(query: str="", limit: int=50, offset: int=0) -> list[User]:
    # Empty query -> LIKE '%%' matches everyone, so the admin panel can list all users
    return user_repository.search(query.strip(), limit, offset)

def update_profile(user: User, data: UserUpdate) -> User:
    # Only the fields that were sent are changed; the rest keep their current values
    first_name = data.first_name or user.first_name
    last_name = data.last_name or user.last_name
    email = data.email or user.email

    # Email must stay unique: someone else may already use the new one
    if email != user.email:
        existing = user_repository.get_by_email(email)
        if existing is not None and existing.id != user.id:
            raise ConflictError("Email already registered")

    user_repository.update_profile(user.id, first_name, last_name, email)
    return get_user(user.id)

def _ensure_admin(actor: User) -> None:
    # The routers already use require_admin; this is a second check in the business layer
    if not actor.is_admin:
        raise ForbiddenError("Admin access required")

def set_blocked(actor: User, user_id:int, is_blocked: bool) -> User:
    _ensure_admin(actor)
    if actor.id == user_id:
        raise BadRequestError("You can't blocked yourself")
    target = get_user(user_id)
    user_repository.set_blocked(target.id, is_blocked)
    return get_user(target.id)

def set_role(actor: User, user_id: int, role: Role) -> User:
    _ensure_admin(actor)
    if actor.id == user_id:
        # Stops an admin from demoting themselves and leaving the forum with no admins
        raise BadRequestError("You can't change your role")
    target = get_user(user_id)
    user_repository.set_role(target.id, role)
    return get_user(target.id)

