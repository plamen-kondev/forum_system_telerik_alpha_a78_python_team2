from urllib.parse import urlencode
from fastapi import APIRouter, Depends, Form
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from app.common.auth import get_optional_user
from app.common.exceptions import AppError
from app.models.report import ReportCreate
from app.models.user import User
from app.services import report_service

router = APIRouter(include_in_schema=False)


def _safe_back(back: str) -> str:
    # Only redirect inside our own site ("/topics/5"), never to "//evil.com" or "https://..."
    return back if back.startswith("/") and not back.startswith("//") else "/"


@router.post("/reports")
def submit_report(
    target_type: str = Form(...),
    content_id: int = Form(...),
    author_id: int = Form(...),
    reason: str = Form(""),
    comment: str = Form(""),
    back: str = Form("/"),
    user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)

    back = _safe_back(back).split("?")[0]   # drop an old ?report=... message from the URL
    # "The author" option reports the user; otherwise the topic or reply itself
    target_id = author_id if target_type == "user" else content_id

    try:
        data = ReportCreate(target_type=target_type, target_id=target_id, reason=reason, comment=comment)
        report_service.create_report(user, data)
    except ValidationError:
        return RedirectResponse(f"{back}?{urlencode({'report_error': 'Please choose a reason.'})}", status_code=303)
    except AppError as e:
        # e.g. "You already reported this" from report_service
        return RedirectResponse(f"{back}?{urlencode({'report_error': e.message})}", status_code=303)

    return RedirectResponse(f"{back}?report=sent", status_code=303)