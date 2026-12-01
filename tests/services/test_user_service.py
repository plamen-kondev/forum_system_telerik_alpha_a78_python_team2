from datetime import datetime
from unittest.mock import patch
import pytest
from app.common.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.user import Role, User, UserUpdate
from app.services import user_service

REPO = "app.services.user_service.user_repository"


def make_user(id=1, username="ivan_99", email="ivan@test.com", role=Role.USER, is_blocked=False) -> User:
    return User(
        id=id,
        first_name="Ivan",
        last_name="Ivanov",
        email=email,
        username=username,
        password_hash="hash",
        role=role,
        is_blocked=is_blocked,
        created_at=datetime(2026, 1, 1),
    )


ADMIN = make_user(id=1, username="admin", email="admin@test.com", role=Role.ADMIN)
USER = make_user(id=2)


@patch(REPO)
def test_get_user_returns_user(mock_repo):
    mock_repo.get_by_id.return_value = USER
    assert user_service.get_user(2) == USER


@patch(REPO)
def test_get_user_raises_when_missing(mock_repo):
    mock_repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        user_service.get_user(99)


@patch(REPO)
def test_search_users_strips_query(mock_repo):
    mock_repo.search.return_value = [USER]
    assert user_service.search_users("  ivan  ") == [USER]
    mock_repo.search.assert_called_once_with("ivan", 50, 0)



@patch(REPO)
def test_update_profile_keeps_fields_that_were_not_sent(mock_repo):
    mock_repo.get_by_id.return_value = USER
    user_service.update_profile(USER, UserUpdate(first_name="Petar"))
    mock_repo.update_profile.assert_called_once_with(2, "Petar", "Ivanov", "ivan@test.com")


@patch(REPO)
def test_update_profile_fails_when_email_taken(mock_repo):
    mock_repo.get_by_email.return_value = make_user(id=5, email="taken@test.com")
    with pytest.raises(ConflictError):
        user_service.update_profile(USER, UserUpdate(email="taken@test.com"))
    mock_repo.update_profile.assert_not_called()



@patch(REPO)
def test_admin_can_block_user(mock_repo):
    mock_repo.get_by_id.return_value = USER
    user_service.set_blocked(ADMIN, 2, True)
    mock_repo.set_blocked.assert_called_once_with(2, True)


def test_normal_user_cannot_block():
    with pytest.raises(ForbiddenError):
        user_service.set_blocked(USER, 1, True)


def test_admin_cannot_block_themselves():
    with pytest.raises(BadRequestError):
        user_service.set_blocked(ADMIN, ADMIN.id, True)


@patch(REPO)
def test_block_missing_user_raises_not_found(mock_repo):
    mock_repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        user_service.set_blocked(ADMIN, 99, True)
    mock_repo.set_blocked.assert_not_called()



@patch(REPO)
def test_admin_can_promote_user(mock_repo):
    mock_repo.get_by_id.return_value = USER
    user_service.set_role(ADMIN, 2, Role.ADMIN)
    mock_repo.set_role.assert_called_once_with(2, Role.ADMIN)


def test_normal_user_cannot_change_roles():
    with pytest.raises(ForbiddenError):
        user_service.set_role(USER, 1, Role.USER)


def test_admin_cannot_change_own_role():
    with pytest.raises(BadRequestError):
        user_service.set_role(ADMIN, ADMIN.id, Role.USER)