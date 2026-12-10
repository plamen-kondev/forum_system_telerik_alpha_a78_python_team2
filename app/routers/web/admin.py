from urllib.parse import urlencode
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from app.common.auth import get_optional_user
from app.common.exceptions import AppError
from app.common.templates import templates
from app.models.user import Role, User
from app.models.report import ReportAction, ReportStatus
from app.services import report_service, user_service


router = APIRouter(prefix="/admin", include_in_schema=False)

def _back_to_panel(q: str = "", msg: str = "", error: str = "") -> RedirectResponse:
    # Go back to the panel, keep the search and show a message (empty values are left out of the URL)
    params = urlencode({k: v for k, v in {"q": q, "msg": msg, "error": error}.items() if v})
    return RedirectResponse(f"/admin?{params}" if params else "/admin", status_code=303)


def _run_admin_action(user: User | None, q: str, action, success: str) -> RedirectResponse:
    # Shared logic for all four buttons: check login, run the service call, report the result
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        target = action()
    except AppError as e:
        # e.g. "You can't block yourself" or "Admin access required" from user_service
        return _back_to_panel(q, error = e.message)
    return _back_to_panel(q, msg = success.format(username=target.username))

@router.get("", response_class = HTMLResponse)
def admin_panel(
        request: Request,
        q: str = "",
        msg: str = "",
        error: str = "",
        user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    if not user.is_admin:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "admin/users.html",
                                      {"user": user, "users": user_service.search_users(q), "q": q, "msg": msg, "error": error,
                                       "open_reports": report_service.count_open(user), "active_tab": "users"})

@router.post("/users/{user_id}/block")
def block_user(user_id: int, q: str = Form(""), user: User | None = Depends(get_optional_user)):
    return _run_admin_action(user, q, lambda: user_service.set_blocked(user, user_id, True), "{username} is blocked.")


@router.post("/users/{user_id}/unblock")
def unblock_user(user_id: int, q: str = Form(""), user: User | None = Depends(get_optional_user)):
    return _run_admin_action(user, q, lambda: user_service.set_blocked(user, user_id, False), "{username} is unblocked.")


@router.post("/users/{user_id}/promote")
def promote_user(user_id: int, q: str = Form(""), user: User | None = Depends(get_optional_user)):
    return _run_admin_action(user, q, lambda: user_service.set_role(user, user_id, Role.ADMIN), "{username} is now an admin.")


@router.post("/users/{user_id}/demote")
def demote_user(user_id: int, q: str = Form(""), user: User | None = Depends(get_optional_user)):
    return _run_admin_action(user, q, lambda: user_service.set_role(user, user_id, Role.USER), "{username} is now a regular user.")


# ===== Reports =====

def _back_to_reports(status: str = "open", msg: str = "", error: str = "") -> RedirectResponse:
    params = urlencode({k: v for k, v in {"status": status, "msg": msg, "error": error}.items() if v})
    return RedirectResponse(f"/admin/reports?{params}", status_code=303)


# Text for the success message after each action
_ACTION_DONE = {
    ReportAction.DISMISSED: "Report dismissed.",
    ReportAction.DELETED: "Content deleted and report closed.",
    ReportAction.LOCKED: "Topic locked and report closed.",
    ReportAction.BLOCKED: "{username} is blocked and the report is closed.",
}


@router.get("/reports", response_class=HTMLResponse)
def reports_page(
        request: Request,
        status: ReportStatus = ReportStatus.OPEN,
        msg: str = "",
        error: str = "",
        user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    if not user.is_admin:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "admin/reports.html", {
        "user": user,
        "reports": report_service.list_reports(user, status),
        "status": status.value,
        "open_reports": report_service.count_open(user),
        "allowed_actions": report_service.allowed_actions,   # the template asks which buttons to show
        "msg": msg,
        "error": error,
        "active_tab": "reports",
    })


@router.post("/reports/{report_id}/resolve")
def resolve_report(
        report_id: int,
        action: ReportAction = Form(...),
        user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    try:
        report = report_service.resolve_report(user, report_id, action)
    except AppError as e:
        # e.g. "This report is already resolved" when another admin was faster
        return _back_to_reports(error=e.message)
    return _back_to_reports(msg=_ACTION_DONE[action].format(username=report.reported_username))