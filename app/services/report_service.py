import logging
from app.common.exceptions import BadRequestError, ConflictError, ForbiddenError
from app.models.notification import NotificationType
from app.models.report import Report, ReportCreate, ReportTarget
from app.models.user import User
from app.repositories import notification_repository, report_repository
from app.services import reply_service, topic_service, user_service

logger = logging.getLogger(__name__)

SNAPSHOT_LIMIT = 500   # same as the snapshot column in the database
PREVIEW_LIMIT = 60     # how much of the snapshot fits in a notification


def create_report(user: User, data: ReportCreate) -> Report:
    # Second check in the business layer; the routers also use require_not_blocked
    if user.is_blocked:
        raise ForbiddenError("Your account is blocked")
    comment = data.comment.strip()
    if data.reason.value == "other" and not comment:
        raise BadRequestError("Please describe the problem when you choose 'Other'")

    reported_user_id, snapshot, link = _resolve_target(user, data.target_type, data.target_id)

    if reported_user_id == user.id:
        raise BadRequestError("You can't report yourself or your own content")
    if report_repository.has_open_report(user.id, data.target_type, data.target_id):
        raise ConflictError("You already reported this")

    report_id = report_repository.create(
        reporter_id=user.id,
        target_type=data.target_type,
        target_id=data.target_id,
        reported_user_id=reported_user_id,
        reason=data.reason,
        comment=comment,
        snapshot=snapshot[:SNAPSHOT_LIMIT],
        link=link,
    )
    report = report_repository.get_by_id(report_id)
    _notify_admins(report)
    return report


def _resolve_target(user: User, target_type: ReportTarget, target_id: int) -> tuple[int, str, str]:
    """Find what is being reported. Returns (author id, text copy, link to it).
    Reuses the existing services, so a missing target gives 404 and
    a private topic the user can't see gives 403, exactly like everywhere else.
    """
    if target_type == ReportTarget.TOPIC:
        topic = topic_service.get_topic_by_id(target_id, user)
        return topic.author_id, topic.title, f"/topics/{topic.id}"

    if target_type == ReportTarget.REPLY:
        reply = reply_service.get_reply(target_id)
        topic_service.get_topic_by_id(reply.topic_id, user)   # access check on the reply's topic
        return reply.author_id, reply.content, f"/topics/{reply.topic_id}"

    reported = user_service.get_user(target_id)
    return reported.id, reported.username, ""


def _notify_admins(report: Report) -> None:
    # The report is already saved; a failing notification must never undo that
    try:
        message = f'New report: {report.reason.label} in "{_preview(report.snapshot)}"'
        for admin_id in report_repository.get_admin_ids():
            notification_repository.create(admin_id, NotificationType.REPORT, message, "/admin/reports")
    except Exception:
        logger.exception("Could not notify admins about report %s", report.id)


def _preview(text: str) -> str:
    # Shorten long text for notifications: "first 60 characters..."
    return text if len(text) <= PREVIEW_LIMIT else text[:PREVIEW_LIMIT].rstrip() + "..."