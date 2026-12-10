import pytest
from datetime import datetime

from app.models.tag import Tag, TagRequestCreate, TagCreate
from app.models.user import Role
from app.common.auth import User
from app.common.exceptions import (
    AppError,
    BadRequestError,
    ForbiddenError,
    NotFoundError,
)
from app.services import tag_service
from app.repositories import tag_repository


@pytest.fixture
def regular_user():
    return User(
        id=11,
        first_name="Cool",
        last_name="P",
        email="coolp@example.com",
        username="coolp",
        password_hash="passwordhash",
        role=Role.USER,
        is_blocked=False,
        created_at=datetime.now(),
    )


@pytest.fixture
def admin_user(regular_user):
    return regular_user.model_copy(
        update={"id": 12, "role": Role.ADMIN}
    )


@pytest.fixture
def sample_tag():
    return Tag(
        id=1,
        name="robotics",
        created_at=datetime.now(),
    )


def test_request_tag_success(monkeypatch, regular_user):
    data = TagRequestCreate(name="robotics")

    monkeypatch.setattr(
        tag_repository, "tag_exists", lambda name: False
    )
    monkeypatch.setattr(
        tag_repository, "pending_request_exists", lambda name: False
    )
    monkeypatch.setattr(
        tag_repository, "create_tag_request", lambda name, user_id: 1
    )

    expected = object()

    monkeypatch.setattr(
        tag_repository,
        "get_tag_request_by_id",
        lambda request_id: expected,
    )

    result = tag_service.request_tag(data, regular_user)

    assert result == expected


def test_request_existing_tag(monkeypatch, regular_user):
    data = TagRequestCreate(name="robotics")

    monkeypatch.setattr(
        tag_repository, "tag_exists", lambda name: True
    )

    with pytest.raises(BadRequestError):
        tag_service.request_tag(data, regular_user)


def test_request_duplicate_pending_tag(monkeypatch, regular_user):
    data = TagRequestCreate(name="robotics")

    monkeypatch.setattr(
        tag_repository, "tag_exists", lambda name: False
    )
    monkeypatch.setattr(
        tag_repository, "pending_request_exists", lambda name: True
    )

    with pytest.raises(BadRequestError):
        tag_service.request_tag(data, regular_user)


def test_create_tag_as_admin(monkeypatch, admin_user, sample_tag):
    data = TagCreate(name="robotics")

    monkeypatch.setattr(
        tag_repository, "tag_exists", lambda name: False
    )
    monkeypatch.setattr(
        tag_repository, "create_tag", lambda name: 1
    )
    monkeypatch.setattr(
        tag_repository, "get_tag_by_id", lambda tag_id: sample_tag
    )

    result = tag_service.create_tag(data, admin_user)

    assert result == sample_tag


def test_create_tag_as_regular_user(regular_user):
    data = TagCreate(name="robotics")

    with pytest.raises(ForbiddenError):
        tag_service.create_tag(data, regular_user)


def test_delete_tag_as_regular_user(regular_user):
    with pytest.raises(ForbiddenError):
        tag_service.delete_tag(1, regular_user)


def test_delete_tag_not_found(monkeypatch, admin_user):
    monkeypatch.setattr(
        tag_repository, "get_tag_by_id", lambda tag_id: None
    )

    with pytest.raises(NotFoundError):
        tag_service.delete_tag(999, admin_user)


def test_get_pending_requests_as_regular_user(regular_user):
    with pytest.raises(ForbiddenError):
        tag_service.get_pending_requests(regular_user)


def test_review_request_as_regular_user(regular_user):
    with pytest.raises(ForbiddenError):
        tag_service.review_tag_request(1, True, regular_user)
        