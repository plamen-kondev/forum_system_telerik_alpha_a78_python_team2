import logging
from app.common.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.notification import NotificationType
from app.models.report import Report, ReportAction, ReportCreate, ReportStatus, ReportTarget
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



# Which buttons make sense for each kind of report.
# A reply or a user can't be "locked", and a user can't be "deleted" from here.
_ALLOWED_ACTIONS = {
    ReportTarget.TOPIC: [ReportAction.DISMISSED, ReportAction.DELETED, ReportAction.LOCKED, ReportAction.BLOCKED],
    ReportTarget.REPLY: [ReportAction.DISMISSED, ReportAction.DELETED, ReportAction.BLOCKED],
    ReportTarget.USER: [ReportAction.DISMISSED, ReportAction.BLOCKED],
}


def allowed_actions(target_type: ReportTarget) -> list[ReportAction]:
    return _ALLOWED_ACTIONS[target_type]


def list_reports(admin: User, status: ReportStatus) -> list[Report]:
    _ensure_admin(admin)
    return report_repository.list_by_status(status)


def count_open(admin: User) -> int:
    _ensure_admin(admin)
    return report_repository.count_open()


def resolve_report(admin: User, report_id: int, action: ReportAction) -> Report:
    _ensure_admin(admin)

    report = report_repository.get_by_id(report_id)
    if report is None:
        raise NotFoundError("Report not found")
    if report.status == ReportStatus.RESOLVED:
        raise ConflictError("This report is already resolved")
    if action not in allowed_actions(report.target_type):
        raise BadRequestError(f"You can't use '{action.value}' on a {report.target_type.value} report")

    _apply_action(admin, report, action)

    # One decision closes every open report about the same thing,
    # so the admin doesn't have to click three times when three people reported it
    for open_report in report_repository.get_open_for_target(report.target_type, report.target_id):
        report_repository.resolve(open_report.id, admin.id, action)
        _notify_reporter(open_report)

    return report_repository.get_by_id(report_id)


def _apply_action(admin: User, report: Report, action: ReportAction) -> None:
    # Reuses the existing services, so all their rules still apply
    if action == ReportAction.DELETED:
        try:
            if report.target_type == ReportTarget.TOPIC:
                topic_service.delete_topic(report.target_id, admin)
            else:
                reply_service.delete_reply(report.target_id, admin)
        except NotFoundError:
            pass  # already deleted by the author or another admin: nothing left to delete
    elif action == ReportAction.LOCKED:
        topic_service.set_topic_locked(report.target_id, True, admin)
    elif action == ReportAction.BLOCKED:
        user_service.set_blocked(admin, report.reported_user_id, True)
    # DISMISSED: nothing to do, the report is just closed


def _notify_reporter(report: Report) -> None:
    try:
        message = f'Your report about "{_preview(report.snapshot)}" was reviewed'
        notification_repository.create(report.reporter_id, NotificationType.REPORT, message, "/")
    except Exception:
        logger.exception("Could not notify reporter of report %s", report.id)


def _ensure_admin(user: User) -> None:
    # The routers also check this; this is the second check in the business layer
    if not user.is_admin:
        raise ForbiddenError("Admin access required")