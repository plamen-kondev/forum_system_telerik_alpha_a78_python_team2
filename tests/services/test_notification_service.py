from datetime import datetime
from unittest.mock import patch
import pytest
from app.common.exceptions import NotFoundError
from app.models.notification import Notification, NotificationSettings, NotificationType
from app.models.reply import Reply
from app.models.topic import Topic
from app.models.user import Role, User
from app.services import notification_service

REPO = "app.services.notification_service.notification_repository"
TITLE = "Pineapple on pizza is the best topping ever made"


def make_user(user_id: int, username: str) -> User:
    return User(
        id=user_id,
        first_name="Test",
        last_name="User",
        email=f"{username}@test.com",
        username=username,
        password_hash="hash",
        role=Role.USER,
        is_blocked=False,
        created_at=datetime(2026, 1, 1),
    )


NIKOL = make_user(2, "nikol_d")    # author of the topic
GEORGI = make_user(3, "georgi.p")
DESI = make_user(6, "desi.t")
TOPIC = Topic(
    id=1, author_id=2, category_id=1, title=TITLE,
    content="Sweet and salty is the best combination in food.",
    is_locked=False, is_private=False, created_at=datetime(2026, 11, 20),
)
REPLY = Reply(id=40, topic_id=1, author_id=3, content="Nice take", created_at=datetime(2026, 12, 9))


@pytest.fixture
def mock_repo():
    with patch(REPO) as repo:
        repo.get_settings.return_value = None   # defaults: both notifications on
        yield repo


def test_topic_author_gets_notified(mock_repo):
    mock_repo.get_reply_author_ids.return_value = [3]   # only the replier so far
    assert notification_service.notify_new_reply(TOPIC, REPLY, GEORGI) == 1
    mock_repo.create.assert_called_once_with(
        2, NotificationType.REPLY, f'georgi.p replied to your take "{TITLE}"', "/topics/1"
    )


def test_previous_repliers_get_notified(mock_repo):
    mock_repo.get_reply_author_ids.return_value = [6, 3]
    assert notification_service.notify_new_reply(TOPIC, REPLY, GEORGI) == 2
    mock_repo.create.assert_any_call(
        6, NotificationType.REPLY, f'georgi.p replied in "{TITLE}"', "/topics/1"
    )


def test_replier_is_never_notified(mock_repo):
    mock_repo.get_reply_author_ids.return_value = [2]   # the author replies in their own topic
    assert notification_service.notify_new_reply(TOPIC, REPLY, NIKOL) == 0
    mock_repo.create.assert_not_called()


def test_author_who_also_replied_gets_one_notification(mock_repo):
    mock_repo.get_reply_author_ids.return_value = [2, 3]   # author 2 replied before
    assert notification_service.notify_new_reply(TOPIC, REPLY, GEORGI) == 1
    assert mock_repo.create.call_args.args[0] == 2


def test_settings_turned_off_are_respected(mock_repo):
    mock_repo.get_reply_author_ids.return_value = [6, 3]
    mock_repo.get_settings.return_value = NotificationSettings(
        notify_own_topics=False, notify_joined_topics=False
    )
    assert notification_service.notify_new_reply(TOPIC, REPLY, GEORGI) == 0
    mock_repo.create.assert_not_called()


def test_get_settings_defaults_when_none_saved(mock_repo):
    assert notification_service.get_settings(NIKOL) == NotificationSettings()



def make_notification(notification_id: int, user_id: int, is_read: bool = False) -> Notification:
    return Notification(
        id=notification_id, user_id=user_id, type=NotificationType.REPLY,
        message="georgi.p replied in ...", link="/topics/1",
        is_read=is_read, created_at=datetime(2026, 12, 9),
    )


def test_mark_read_someone_elses_notification_raises_not_found(mock_repo):
    mock_repo.get_by_id.return_value = make_notification(5, user_id=3)   # belongs to Georgi
    with pytest.raises(NotFoundError):
        notification_service.mark_read(NIKOL, 5)
    mock_repo.mark_read.assert_not_called()


def test_mark_read_missing_raises_not_found(mock_repo):
    mock_repo.get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        notification_service.mark_read(NIKOL, 999)


def test_mark_read_own_notification(mock_repo):
    mock_repo.get_by_id.side_effect = [make_notification(7, user_id=2), make_notification(7, user_id=2, is_read=True)]
    result = notification_service.mark_read(NIKOL, 7)
    mock_repo.mark_read.assert_called_once_with(7)
    assert result.is_read is True


def test_get_recent_defaults_to_ten(mock_repo):
    notification_service.get_recent(NIKOL)
    mock_repo.get_recent.assert_called_once_with(NIKOL.id, 10)


def test_counts_and_mark_all_use_the_users_id(mock_repo):
    mock_repo.count_unread.return_value = 3
    assert notification_service.get_unread_count(NIKOL) == 3
    notification_service.mark_all_read(NIKOL)
    mock_repo.mark_all_read.assert_called_once_with(NIKOL.id)



def test_update_settings_saves_for_the_user(mock_repo):
    settings = NotificationSettings(notify_own_topics=True, notify_joined_topics=False)
    assert notification_service.update_settings(NIKOL, settings) == settings
    mock_repo.save_settings.assert_called_once_with(NIKOL.id, settings)



def test_notify_best_reply_success(mock_repo):
    notification_service.notify_best_reply(TOPIC, REPLY, NIKOL)

    mock_repo.create.assert_called_once_with(
        GEORGI.id,
        NotificationType.REPLY,
        f'{NIKOL.username} selected your argument as the Most Convincing Argument in "{TOPIC.title}".',
        f"/topics/{TOPIC.id}"
    )


def test_notify_best_reply_no_self_notification(mock_repo):
    own_reply = REPLY.model_copy(
        update={'author_id': NIKOL.id}
    )

    notification_service.notify_best_reply(TOPIC, own_reply, NIKOL)

    mock_repo.create.assert_not_called()
    mock_repo.get_settings.assert_not_called()


def test_notify_best_reply_settings_disabled(mock_repo):
    mock_repo.get_settings.return_value = NotificationSettings(
        notify_own_topics=True,
        notify_joined_topics=False
    )

    notification_service.notify_best_reply(TOPIC, REPLY, NIKOL)

    mock_repo.get_settings.assert_called_once_with(GEORGI.id)
    mock_repo.create.assert_not_called()