from fastapi import APIRouter, Depends, Path, status
from app.common.auth import require_admin, require_not_blocked
from app.models.report import Report, ReportCreate, ReportResolve, ReportStatus
from app.models.user import User
from app.services import report_service

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.post(
    "",
    response_model=Report,
    status_code=status.HTTP_201_CREATED,
    summary="Report a topic, a reply or a user",
    description="Reason 'other' needs a comment. You can't report your own content or report the same thing twice.",
)
def create_report(data: ReportCreate, user: User = Depends(require_not_blocked)):
    return report_service.create_report(user, data)


@router.get(
    "",
    response_model=list[Report],
    summary="List reports (admin)",
    description="Open reports by default, newest first. Use ?status=resolved for the history.",
)
def list_reports(status: ReportStatus = ReportStatus.OPEN, admin: User = Depends(require_admin)):
    return report_service.list_reports(admin, status)


@router.post(
    "/{report_id}/resolve",
    response_model=Report,
    summary="Resolve a report (admin)",
    description="Actions: dismissed, deleted, locked (topics only), blocked. Closes every open report about the same thing.",
)
def resolve_report(data: ReportResolve, report_id: int = Path(gt=0), admin: User = Depends(require_admin)):
    return report_service.resolve_report(admin, report_id, data.action)