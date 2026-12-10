from datetime import datetime
from unittest.mock import patch
import pytest
from app.common.exceptions import BadRequestError, ConflictError, ForbiddenError
from app.models.notification import NotificationType
from app.models.reply import Reply
from app.models.report import Report, ReportCreate, ReportReason, ReportTarget
from app.models.topic import Topic
from app.models.user import Role, User
from app.services import report_service

SERVICE = "app.services.report_service"


def make_user(user_id: int, username: str, role: Role = Role.USER, is_blocked: bool = False) -> User:
    return User(
        id=user_id, first_name="Test", last_name="User", email=f"{username}@test.com",
        username=username, password_hash="hash", role=role,
        is_blocked=is_blocked, created_at=datetime(2026, 1, 1),
    )


ADMIN = make_user(1, "admin", Role.ADMIN)
NIKOL = make_user(2, "nikol_d")      # the one who reports
TONY = make_user(7, "troll_tony")    # the one who gets reported
TOPIC = Topic(
    id=5, author_id=7, category_id=1, title="Everyone who likes cats is wrong",
    content="Dogs are better in every way, no discussion.",
    is_locked=False, is_private=False, created_at=datetime(2026, 11, 20),
)
REPLY = Reply(id=40, topic_id=5, author_id=7, content="You are all idiots", created_at=datetime(2026, 12, 9))


def make_report(**overrides) -> Report:
    # A saved report as the repository would return it
    data = dict(
        id=1, reporter_id=2, reporter_username="nikol_d", target_type=ReportTarget.TOPIC,
        target_id=5, reported_user_id=7, reported_username="troll_tony",
        reason=ReportReason.OFFENSIVE, comment="", snapshot=TOPIC.title,
        link="/topics/5", status="open", created_at=datetime(2026, 12, 10),
    )
    data.update(overrides)
    return Report(**data)


@pytest.fixture
def repo():
    # Fake report repository: no open report yet, one admin, create returns id 1
    with patch(f"{SERVICE}.report_repository") as mock:
        mock.has_open_report.return_value = False
        mock.get_admin_ids.return_value = [1]
        mock.create.return_value = 1
        mock.get_by_id.return_value = make_report()
        yield mock


@pytest.fixture
def topics():
    with patch(f"{SERVICE}.topic_service") as mock:
        mock.get_topic_by_id.return_value = TOPIC
        yield mock


@pytest.fixture
def notifications():
    with patch(f"{SERVICE}.notification_repository") as mock:
        yield mock


def test_create_report_topic_saves_snapshot_and_author(repo, topics, notifications):
    data = ReportCreate(target_type="topic", target_id=5, reason="offensive")

    report_service.create_report(NIKOL, data)

    kwargs = repo.create.call_args.kwargs
    assert kwargs["reported_user_id"] == 7
    assert kwargs["snapshot"] == TOPIC.title
    assert kwargs["link"] == "/topics/5"


def test_create_report_reply_checks_topic_access(repo, topics, notifications):
    topics.get_topic_by_id.side_effect = ForbiddenError("Access Denied")
    with patch(f"{SERVICE}.reply_service") as replies:
        replies.get_reply.return_value = REPLY
        with pytest.raises(ForbiddenError):
            report_service.create_report(NIKOL, ReportCreate(target_type="reply", target_id=40, reason="spam"))

    topics.get_topic_by_id.assert_called_once_with(5, NIKOL)
    repo.create.assert_not_called()


def test_create_report_reply_saves_reply_text(repo, topics, notifications):
    with patch(f"{SERVICE}.reply_service") as replies:
        replies.get_reply.return_value = REPLY
        report_service.create_report(NIKOL, ReportCreate(target_type="reply", target_id=40, reason="harassment"))

    kwargs = repo.create.call_args.kwargs
    assert kwargs["snapshot"] == "You are all idiots"
    assert kwargs["link"] == "/topics/5"


def test_create_report_user_target(repo, notifications):
    with patch(f"{SERVICE}.user_service") as users:
        users.get_user.return_value = TONY
        report_service.create_report(NIKOL, ReportCreate(target_type="user", target_id=7, reason="harassment"))

    kwargs = repo.create.call_args.kwargs
    assert kwargs["snapshot"] == "troll_tony"
    assert kwargs["link"] == ""


def test_create_report_own_content_raises_bad_request(repo, topics, notifications):
    with pytest.raises(BadRequestError):
        report_service.create_report(TONY, ReportCreate(target_type="topic", target_id=5, reason="spam"))
    repo.create.assert_not_called()


@pytest.mark.parametrize("comment", ["", "   "])
def test_create_report_other_without_comment_raises(repo, topics, notifications, comment):
    data = ReportCreate(target_type="topic", target_id=5, reason="other", comment=comment)
    with pytest.raises(BadRequestError):
        report_service.create_report(NIKOL, data)


def test_create_report_duplicate_raises_conflict(repo, topics, notifications):
    repo.has_open_report.return_value = True
    with pytest.raises(ConflictError):
        report_service.create_report(NIKOL, ReportCreate(target_type="topic", target_id=5, reason="spam"))
    repo.create.assert_not_called()


def test_create_report_blocked_user_raises_forbidden(repo, topics, notifications):
    blocked = make_user(9, "blocked_guy", is_blocked=True)
    with pytest.raises(ForbiddenError):
        report_service.create_report(blocked, ReportCreate(target_type="topic", target_id=5, reason="spam"))


def test_create_report_notifies_all_admins(repo, topics, notifications):
    repo.get_admin_ids.return_value = [1, 4]

    report_service.create_report(NIKOL, ReportCreate(target_type="topic", target_id=5, reason="offensive"))

    assert notifications.create.call_count == 2
    user_id, type_, message, link = notifications.create.call_args_list[0].args
    assert user_id == 1
    assert type_ == NotificationType.REPORT
    assert message == f'New report: Offensive language in "{TOPIC.title}"'
    assert link == "/admin/reports"


def test_create_report_survives_notification_failure(repo, topics, notifications):
    notifications.create.side_effect = Exception("database is down")

    report = report_service.create_report(NIKOL, ReportCreate(target_type="topic", target_id=5, reason="spam"))

    assert report.id == 1
    repo.create.assert_called_once()


def test_preview_shortens_long_text():
    assert report_service._preview("a" * 100) == "a" * 60 + "..."
    assert report_service._preview("short") == "short"