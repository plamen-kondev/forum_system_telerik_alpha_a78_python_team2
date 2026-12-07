from datetime import datetime
from unittest.mock import patch
from app.models.home import TopicPreview
from app.models.user import Role, User
from app.services import profile_service

REPO = "app.services.profile_service.profile_repository"

USER = User(
    id=7,
    first_name="Nikol",
    last_name="Dimitrova",
    email="nikol@test.com",
    username="nikol_d",
    password_hash="hash",
    role=Role.USER,
    is_blocked=False,
    created_at=datetime(2026, 1, 1),
)

PREVIEW = TopicPreview(
    id=13,
    title="Planning a Balkan road trip next summer",
    author_username="elena_v",
    category_name="Travel",
    created_at=datetime(2026, 12, 6),
    reply_count=2,
    is_private=True,
)


@patch(REPO)
def test_get_my_topics_asks_for_the_users_own_topics(mock_repo):
    mock_repo.get_topics_by_author.return_value = [PREVIEW]
    assert profile_service.get_my_topics(USER) == [PREVIEW]
    mock_repo.get_topics_by_author.assert_called_once_with(USER.id)


@patch(REPO)
def test_get_participated_topics_asks_for_the_users_replies(mock_repo):
    mock_repo.get_participated_topics.return_value = [PREVIEW]
    result = profile_service.get_participated_topics(USER)
    assert result == [PREVIEW]
    assert result[0].is_private is True
    mock_repo.get_participated_topics.assert_called_once_with(USER.id)


@patch(REPO)
def test_get_participated_topics_empty_when_no_replies(mock_repo):
    mock_repo.get_participated_topics.return_value = []
    assert profile_service.get_participated_topics(USER) == []