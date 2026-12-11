
import pytest
from unittest.mock import patch, MagicMock

from app.services import reply_vote_service


@pytest.fixture
def user():
    return MagicMock(id=1)


def mock_reply_access(mock_reply_service, mock_topic_service):
    mock_reply_service.get_reply.return_value = MagicMock(
        id=10,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.return_value = MagicMock(
        id=5,
        is_private=False,
    )


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_set_like(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
    user,
):
    mock_reply_access(mock_reply_service, mock_topic_service)
    mock_vote_repo.get_counts.return_value = (3, 1)
    mock_vote_repo.get_user_vote.return_value = True

    result = reply_vote_service.set_vote(10, True, user)

    assert result.reply_id == 10
    assert result.likes == 3
    assert result.dislikes == 1
    assert result.my_vote is True

    mock_vote_repo.set_vote.assert_called_once_with(
        user_id=1,
        reply_id=10,
        is_like=True,
    )


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_set_dislike(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
    user,
):
    mock_reply_access(mock_reply_service, mock_topic_service)
    mock_vote_repo.get_counts.return_value = (2, 2)
    mock_vote_repo.get_user_vote.return_value = False

    result = reply_vote_service.set_vote(10, False, user)

    assert result.my_vote is False
    assert result.likes == 2
    assert result.dislikes == 2


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_remove_vote(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
    user,
):
    mock_reply_access(mock_reply_service, mock_topic_service)
    mock_vote_repo.get_counts.return_value = (2, 1)
    mock_vote_repo.get_user_vote.return_value = None

    result = reply_vote_service.remove_vote(10, user)

    assert result.reply_id == 10
    assert result.my_vote is None

    mock_vote_repo.remove_vote.assert_called_once_with(
        user_id=1,
        reply_id=10,
    )


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_get_vote_summary_authenticated(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
    user,
):
    mock_reply_access(mock_reply_service, mock_topic_service)
    mock_vote_repo.get_counts.return_value = (5, 2)
    mock_vote_repo.get_user_vote.return_value = True

    result = reply_vote_service.get_vote_summary(10, user)

    assert result.likes == 5
    assert result.dislikes == 2
    assert result.my_vote is True


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_get_vote_summary_anonymous(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
):
    mock_reply_access(mock_reply_service, mock_topic_service)
    mock_vote_repo.get_counts.return_value = (4, 1)

    result = reply_vote_service.get_vote_summary(10)

    assert result.likes == 4
    assert result.dislikes == 1
    assert result.my_vote is None

    mock_vote_repo.get_user_vote.assert_not_called()


@patch("app.services.reply_vote_service.reply_service")
def test_set_vote_checks_reply_exists(mock_reply_service, user):
    from app.common.exceptions import NotFoundError

    mock_reply_service.get_reply.side_effect = NotFoundError(
        "Reply not found"
    )

    with pytest.raises(NotFoundError):
        reply_vote_service.set_vote(999, True, user)


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_set_vote_denied_for_private_topic(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
    user,
):
    from app.common.exceptions import ForbiddenError

    mock_reply_service.get_reply.return_value = MagicMock(
        id=10,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.side_effect = ForbiddenError(
        "You don't have access to this topic"
    )

    with pytest.raises(ForbiddenError):
        reply_vote_service.set_vote(10, True, user)

    mock_vote_repo.set_vote.assert_not_called()
    mock_vote_repo.get_counts.assert_not_called()


@patch("app.services.reply_vote_service.reply_vote_repository")
@patch("app.services.reply_vote_service.topic_service")
@patch("app.services.reply_vote_service.reply_service")
def test_remove_vote_denied_for_private_topic(
    mock_reply_service,
    mock_topic_service,
    mock_vote_repo,
    user,
):
    from app.common.exceptions import ForbiddenError

    mock_reply_service.get_reply.return_value = MagicMock(
        id=10,
        topic_id=5,
    )
    mock_topic_service.get_topic_by_id.side_effect = ForbiddenError(
        "You don't have access to this topic"
    )

    with pytest.raises(ForbiddenError):
        reply_vote_service.remove_vote(10, user)

    mock_vote_repo.remove_vote.assert_not_called()
    mock_vote_repo.get_counts.assert_not_called()