from app.database import insert_query, read_query, update_query
from app.models.report import Report, ReportAction, ReportReason, ReportStatus, ReportTarget

# Every query that returns reports selects these columns in this order (see Report.from_row).
# users is joined three times: the reporter, the reported user and the admin who resolved it
# (LEFT JOIN for the admin, because open reports have no resolved_by yet).
_SELECT = """
    SELECT r.id, r.reporter_id, reporter.username, r.target_type, r.target_id,
           r.reported_user_id, reported.username, r.reason, r.comment, r.snapshot,
           r.link, r.status, r.action, r.resolved_by, r.created_at, r.resolved_at,
           TIMESTAMPDIFF(SECOND, r.created_at, NOW()), resolver.username
    FROM reports r
    JOIN users reporter ON reporter.id = r.reporter_id
    JOIN users reported ON reported.id = r.reported_user_id
    LEFT JOIN users resolver ON resolver.id = r.resolved_by
"""


def create(reporter_id: int, target_type: ReportTarget, target_id: int, reported_user_id: int,
           reason: ReportReason, comment: str, snapshot: str, link: str) -> int:
    return insert_query(
        """INSERT INTO reports
               (reporter_id, target_type, target_id, reported_user_id, reason, comment, snapshot, link)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (reporter_id, target_type.value, target_id, reported_user_id,
         reason.value, comment, snapshot, link),
    )


def get_by_id(report_id: int) -> Report | None:
    rows = read_query(_SELECT + " WHERE r.id = ?", (report_id,))
    return Report.from_row(rows[0]) if rows else None


def list_by_status(status: ReportStatus) -> list[Report]:
    # Newest first; id breaks ties when two reports have the same second
    rows = read_query(_SELECT + " WHERE r.status = ? ORDER BY r.created_at DESC, r.id DESC",
                      (status.value,))
    return [Report.from_row(row) for row in rows]


def count_open() -> int:
    return read_query("SELECT COUNT(*) FROM reports WHERE status = 'open'")[0][0]


def has_open_report(reporter_id: int, target_type: ReportTarget, target_id: int) -> bool:
    # Used to stop the same person from reporting the same thing twice
    rows = read_query(
        """SELECT 1 FROM reports
           WHERE reporter_id = ? AND target_type = ? AND target_id = ? AND status = 'open'
           LIMIT 1""",
        (reporter_id, target_type.value, target_id),
    )
    return bool(rows)


def get_open_for_target(target_type: ReportTarget, target_id: int) -> list[Report]:
    rows = read_query(_SELECT + " WHERE r.target_type = ? AND r.target_id = ? AND r.status = 'open'",
                      (target_type.value, target_id))
    return [Report.from_row(row) for row in rows]


def resolve(report_id: int, admin_id: int, action: ReportAction) -> int:
    return update_query(
        """UPDATE reports
           SET status = 'resolved', action = ?, resolved_by = ?, resolved_at = NOW()
           WHERE id = ?""",
        (action.value, admin_id, report_id),
    )


def get_admin_ids() -> list[int]:
    # Every admin gets the "New report" notification
    rows = read_query("SELECT id FROM users WHERE role = 'admin'")
    return [admin_id for (admin_id,) in rows]