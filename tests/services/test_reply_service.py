
from datetime import datetime

import pytest
from unittest.mock import patch, MagicMock

from app.repositories import reply_repository
from app.services import reply_service
from app.common.exceptions import (
    ForbiddenError,
    NotFoundError,
    BadRequestError,
)
from app.models.reply import Reply, ReplyCreate, ReplyPreview, ReplyUpdate


@pytest.fixture
def user():
    return MagicMock(id=1, is_admin=False)


@pytest.fixture
def reply():
    return MagicMock(id=10, author_id=1)



@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_get_replies(mock_topic_service, mock_repo):
    expected = [MagicMock()]
    mock_repo.get_by_topic.return_value = expected

    result = reply_service.get_replies(5)

    mock_topic_service.get_topic_by_id.assert_called_once_with(5, None)
    mock_repo.get_by_topic.assert_called_once_with(5)
    assert result == expected



@patch("app.services.reply_service.reply_repository")
def test_get_reply_not_found(mock_repo):
    mock_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        reply_service.get_reply(10)


@patch("app.services.reply_service.reply_repository")
def test_get_reply_success(mock_repo, reply):
    mock_repo.get_by_id.return_value = reply

    result = reply_service.get_reply(10)

    assert result == reply


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_create_reply_success(mock_topic_service, mock_repo, user):
    topic = MagicMock(id=5, is_locked=False)
    mock_topic_service.get_topic_by_id.return_value = topic
    mock_repo.create.return_value = 10
    expected_reply = MagicMock(id=10)
    mock_repo.get_by_id.return_value = expected_reply

    result = reply_service.create_reply(
        5,
        ReplyCreate(content="Test reply"),
        user,
    )

    assert result == expected_reply
    mock_repo.create.assert_called_once_with(
        topic_id=5,
        author_id=user.id,
        content="Test reply",
    )


@patch("app.services.reply_service.topic_service")
def test_create_reply_topic_not_found(mock_topic_service, user):
    mock_topic_service.get_topic_by_id.side_effect = NotFoundError(
        "Topic not found"
    )

    data = ReplyCreate(content="This is a test reply")

    with pytest.raises(NotFoundError):
        reply_service.create_reply(5, data, user)


@patch("app.services.reply_service.topic_service")
def test_create_reply_topic_locked(mock_topic_service, user):
    mock_topic_service.get_topic_by_id.return_value = MagicMock(
        is_locked=True
    )

    data = ReplyCreate(content="This is a test reply")

    with pytest.raises(BadRequestError):
        reply_service.create_reply(5, data, user)


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_update_reply_success(mock_topic_service, mock_repo, user, reply):
    reply.topic_id = 5
    mock_repo.get_by_id.return_value = reply
    mock_topic_service.get_topic_by_id.return_value = MagicMock(
        is_locked=False
    )
    data = ReplyUpdate(content="Updated reply")

    result = reply_service.update_reply(10, data, user)

    assert result == reply
    mock_repo.update.assert_called_once_with(10, "Updated reply")


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_update_reply_forbidden(mock_topic_service, mock_repo, user):
    mock_repo.get_by_id.return_value = MagicMock(
        author_id=99,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.return_value = MagicMock(
        is_locked=False
    )
    data = ReplyUpdate(content="Updated reply")

    with pytest.raises(ForbiddenError):
        reply_service.update_reply(10, data, user)


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_delete_reply_success(mock_topic_service, mock_repo, user, reply):
    reply.topic_id = 5
    mock_repo.get_by_id.return_value = reply
    mock_topic_service.get_topic_by_id.return_value = MagicMock()

    result = reply_service.delete_reply(10, user)

    assert result is None
    mock_topic_service.get_topic_by_id.assert_called_once_with(5, user)
    mock_repo.delete.assert_called_once_with(10)


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_delete_reply_admin(mock_topic_service, mock_repo, reply):
    reply.topic_id = 5
    mock_repo.get_by_id.return_value = reply
    mock_topic_service.get_topic_by_id.return_value = MagicMock()
    admin = MagicMock(id=99, is_admin=True)

    result = reply_service.delete_reply(10, admin)

    assert result is None
    mock_repo.delete.assert_called_once_with(10)


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_delete_reply_forbidden(mock_topic_service, mock_repo, user):
    mock_repo.get_by_id.return_value = MagicMock(
        author_id=99,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.return_value = MagicMock()

    with pytest.raises(ForbiddenError):
        reply_service.delete_reply(10, user)

    mock_repo.delete.assert_not_called()


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_delete_reply_private_topic_access_denied(
    mock_topic_service,
    mock_repo,
    user,
):
    mock_repo.get_by_id.return_value = MagicMock(
        id=10,
        author_id=user.id,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.side_effect = ForbiddenError(
        "You are not a member of this private topic"
    )

    with pytest.raises(ForbiddenError):
        reply_service.delete_reply(10, user)

    mock_topic_service.get_topic_by_id.assert_called_once_with(5, user)
    mock_repo.delete.assert_not_called()

    
def test_get_reply_previews_success(monkeypatch):

    expected = ReplyPreview(
        id=1,
        topic_id=1,
        author_id=2,
        content='Pineapple on pizza is a crime.',
        created_at=datetime.now(),
        author_username='testuser'
    )

    monkeypatch.setattr(
        reply_service.topic_service,
        'get_topic_by_id',
        lambda topic_id, user: None
    )

    monkeypatch.setattr(
        reply_repository,
        'get_previews_by_topic',
        lambda topic_id: [expected]
    )

    result = reply_service.get_reply_previews(1, None)

    assert result == [expected]


def test_get_reply_previews_access_denied(monkeypatch):

    def deny_access(topic_id, user):
        raise ForbiddenError('Access Denied')

    monkeypatch.setattr(
        reply_service.topic_service,
        'get_topic_by_id',
        deny_access
    )

    monkeypatch.setattr(
        reply_repository,
        'get_previews_by_topic',
        lambda topic_id: pytest.fail('Repository should not be called')
    )

    with pytest.raises(ForbiddenError):
        reply_service.get_reply_previews(1, None)




@patch("app.services.reply_service.notification_service")
@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_create_reply_sends_notifications(
    mock_topic_service,
    mock_reply_repo,
    mock_notification_service,
    user,
):
    topic = MagicMock(id=5, is_locked=False)
    mock_topic_service.get_topic_by_id.return_value = topic

    mock_reply_repo.create.return_value = 10
    created_reply = MagicMock(id=10)
    mock_reply_repo.get_by_id.return_value = created_reply

    reply_service.create_reply(
        5,
        ReplyCreate(content="Nice take"),
        user,
    )

    mock_notification_service.notify_new_reply.assert_called_once_with(
        topic,
        created_reply,
        user,
    )



@patch("app.services.reply_service.notification_service")
@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_create_reply_survives_notification_failure(
    mock_topic_service,
    mock_reply_repo,
    mock_notification_service,
    user,
):
    mock_topic_service.get_topic_by_id.return_value = MagicMock(
        id=5,
        is_locked=False,
    )
    mock_reply_repo.create.return_value = 10
    created_reply = MagicMock(id=10)
    mock_reply_repo.get_by_id.return_value = created_reply
    mock_notification_service.notify_new_reply.side_effect = Exception(
        "database is down"
    )

    result = reply_service.create_reply(
        5,
        ReplyCreate(content="Nice take"),
        user,
    )

    assert result == created_reply


@patch("app.services.reply_service.reply_repository")
@patch("app.services.reply_service.topic_service")
def test_update_reply_topic_locked(mock_topic_service, mock_repo, user):
    mock_repo.get_by_id.return_value = MagicMock(
        author_id=user.id,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.return_value = MagicMock(
        is_locked=True
    )
    data = ReplyUpdate(content="Updated reply")

    with pytest.raises(BadRequestError):
        reply_service.update_reply(10, data, user)

    mock_repo.update.assert_not_called()