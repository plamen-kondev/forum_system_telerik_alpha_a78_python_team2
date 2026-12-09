from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from app.common.auth import get_optional_user
from app.common.exceptions import ConflictError
from app.common.templates import templates
from app.models.user import User, UserUpdate
from app.models.notification import NotificationSettings
from app.services import notification_service, profile_service, user_service

router = APIRouter(include_in_schema=False)

# Friendly messages shown under a field when Pydantic rejects it
FIELD_HINTS = {
    "first_name": "First name must be 2 to 32 characters.",
    "last_name": "Last name must be 2 to 32 characters.",
    "email": "Enter a valid email address.",
}


def _render(
    request: Request,
    user: User,
    form: dict,
    errors: dict,
    saved: bool = False,
    notifications_saved: bool = False,
    status_code: int = 200,
):
    # One place that renders the page, used by both GET and POST
    return templates.TemplateResponse(
        request,
        "users/profile.html",
        {
            "user": user,
            "form": form,
            "errors": errors,
            "saved": saved,
            "my_topics": profile_service.get_my_topics(user),
            "participated": profile_service.get_participated_topics(user),
            "notification_settings": notification_service.get_settings(user),
            "notifications_saved": notifications_saved,
        },
        status_code=status_code,
    )


@router.get("/profile", response_class=HTMLResponse)
def profile_page(
    request: Request,
    saved: bool = False,
    notifications_saved: bool = False,
    user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    # Pre-fill the form with the current values
    form = {"first_name": user.first_name, "last_name": user.last_name, "email": user.email}
    return _render(request, user, form, {}, saved, notifications_saved)


@router.post("/profile", response_class=HTMLResponse)
def profile_submit(
    request: Request,
    first_name: str = Form(""),
    last_name: str = Form(""),
    email: str = Form(""),
    user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)
    # Keep what the user typed so they don't lose it on an error
    form = {"first_name": first_name, "last_name": last_name, "email": email}
    errors: dict[str, str] = {}
    try:
        # Same model and same rules as PUT /api/users/me
        data = UserUpdate(first_name=first_name, last_name=last_name, email=email)
        user_service.update_profile(user, data)
    except ValidationError as e:
        for err in e.errors():
            field = str(err["loc"][0])
            errors[field] = FIELD_HINTS.get(field, err["msg"])
    except ConflictError as e:
        errors["email"] = e.message     # "Email already registered"
    if errors:
        return _render(request, user, form, errors, status_code=400)
    # Post/Redirect/Get: a refresh after saving won't send the form again
    return RedirectResponse("/profile?saved=true", status_code=303)


@router.post("/profile/notifications")
def notification_settings_submit(
    # An unticked checkbox is not sent at all, so a missing field means "off"
    notify_own_topics: bool = Form(False),
    notify_joined_topics: bool = Form(False),
    user: User | None = Depends(get_optional_user),
):
    if user is None:
        return RedirectResponse("/login", status_code=303)

    notification_service.update_settings(
        user,
        NotificationSettings(notify_own_topics=notify_own_topics, notify_joined_topics=notify_joined_topics),
    )
    # The #notifications part makes the page open on that tab after the redirect
    return RedirectResponse("/profile?notifications_saved=true#notifications", status_code=303)