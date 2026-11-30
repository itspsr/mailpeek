from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import RedirectResponse, Response

from app.models import Email, Event, Link, now
from app.routes.shared import DB, limiter
from app.services.tracking import NO_CACHE, PIXEL, automated, notify

router = APIRouter()


def record(request, db, email_id, timestamp, kind, link_id=None):
    agent = request.headers.get("user-agent", "")[:1024]
    settings = request.app.state.settings
    flagged = automated(agent)
    db.add(Event(
        email_id=email_id, timestamp=timestamp, kind=kind, link_id=link_id,
        user_agent=agent, possibly_automated=flagged,
        ip=request.client.host[:45] if settings.store_ip and request.client else None,
    ))
    db.commit()
    return flagged


@router.get("/track/open/{tracking_id}.png")
@limiter.limit("180/minute", override_defaults=False)
def open_pixel(request: Request, tracking_id: str, background_tasks: BackgroundTasks, db: DB):
    try:
        email = db.get(Email, str(UUID(tracking_id)))
    except ValueError:
        email = None
    timestamp = now()
    if email and timestamp - email.created_at >= 10_000:
        flagged = record(request, db, email.id, timestamp, "open")
        settings = request.app.state.settings
        if settings.webhook_url or (settings.telegram_token and settings.telegram_chat_id):
            background_tasks.add_task(notify, settings, email.id, flagged)
    return Response(PIXEL, media_type="image/png", headers=NO_CACHE)


@router.get("/r/{link_id}")
@limiter.limit("180/minute", override_defaults=False)
def redirect(request: Request, link_id: UUID, db: DB):
    link = db.get(Link, str(link_id))
    if not link:
        raise HTTPException(404, "Link not found")
    record(request, db, link.email_id, now(), "click", link.id)
    return RedirectResponse(link.destination, status_code=302, headers=NO_CACHE)
