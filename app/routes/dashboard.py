from pathlib import Path
from secrets import token_urlsafe
from typing import Literal
from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Form, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select

from app.models import Event, Link
from app.routes.shared import DB, admin, check_csrf, equal, limiter
from app.services.tracking import emails_with_stats, iso, pixel_html

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).parents[1] / "templates"))
templates.env.filters["event_time"] = iso


@router.get("/login")
def login_form(request: Request):
    request.session.setdefault("csrf", token_urlsafe(32))
    return templates.TemplateResponse(request, "login.html", {})


@router.post("/login")
@limiter.limit("5/minute")
def login(request: Request, password: str = Form(max_length=512), csrf: str = Form(max_length=128)):
    check_csrf(request, csrf)
    if not equal(password, request.app.state.settings.admin_password):
        return templates.TemplateResponse(request, "login.html",
                                          {"error": "Password did not match."}, status_code=401)
    request.session.clear()
    request.session.update(admin=True, csrf=token_urlsafe(32))
    return RedirectResponse("/", status_code=303)


@router.post("/logout")
def logout(request: Request, csrf: str = Form(max_length=128)):
    check_csrf(request, csrf)
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@router.get("/")
def index(
    request: Request, db: DB, page: int = 1, q: str = Query("", max_length=254),
    status: Literal["", "Sent", "Opened", "Clicked"] = "",
):
    if not request.session.get("admin"):
        return RedirectResponse("/login", status_code=303)
    page = max(1, min(page, 100_000))
    q = q.strip()
    rows = emails_with_stats(db, limit=51, offset=(page - 1) * 50, search=q, status=status)
    filters = {key: value for key, value in {"q": q, "status": status}.items() if value}
    return templates.TemplateResponse(request, "index.html", {
        "emails": rows[:50], "q": q, "status": status,
        "previous": "/?" + urlencode({**filters, "page": page - 1}) if page > 1 else None,
        "next": "/?" + urlencode({**filters, "page": page + 1}) if len(rows) > 50 else None,
    })


@router.get("/emails/{email_id}")
def email_detail(
    request: Request, email_id: UUID, db: DB, event: Literal["", "open", "click"] = "",
):
    admin(request)
    rows = emails_with_stats(db, str(email_id))
    if not rows:
        raise HTTPException(404, "Email not found")
    settings = request.app.state.settings
    timeline = select(Event).where(Event.email_id == str(email_id))
    if event:
        timeline = timeline.where(Event.kind == event)
    events = db.scalars(timeline.order_by(Event.timestamp.desc(), Event.id.desc()).limit(250)).all()
    links = db.scalars(select(Link).where(Link.email_id == str(email_id))).all()
    return templates.TemplateResponse(request, "detail.html", {
        "email": rows[0], "events": events, "event_filter": event, "links": links, "origin": settings.public_url,
        "pixel": pixel_html(settings.public_url, email_id),
    })
