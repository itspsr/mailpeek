import base64
from datetime import UTC, datetime

import httpx
from sqlalchemy import case, func, or_, select
from user_agents import parse

from app.models import Email, Event

PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNgYAAAAAMAASsJTYQAAAAASUVORK5CYII="
)
NO_CACHE = {"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache", "Expires": "0"}


def automated(agent: str) -> bool:
    lowered = agent.lower()
    return (
        any(marker in lowered for marker in (
            "googleimageproxy", "yahooimageproxy", "yahoo mail proxy",
            "apple mail privacy protection", "appleimageproxy",
        )) or lowered.strip() == "mozilla/5.0" or parse(agent).is_bot
    )


def iso(timestamp):
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp / 1000, UTC).isoformat()


def pixel_url(origin, email_id):
    return f"{origin}/track/open/{email_id}.png"


def pixel_html(origin, email_id):
    return f'<img src="{pixel_url(origin, email_id)}" width="1" height="1" alt="">'


def emails_with_stats(db, email_id=None, limit=None, offset=0, *, search="", status=""):
    opens = case((Event.kind == "open", Event.timestamp))
    aggregates = select(
        Event.email_id,
        func.count(opens).label("opens"),
        func.count(case((Event.kind == "click", 1))).label("clicks"),
        func.min(opens).label("first"),
        func.max(opens).label("last"),
    ).group_by(Event.email_id).subquery()
    query = select(Email, aggregates).outerjoin(aggregates, Email.id == aggregates.c.email_id)
    if email_id is not None:
        query = query.where(Email.id == email_id)
    if search:
        query = query.where(or_(
            Email.label.icontains(search, autoescape=True),
            Email.recipient.icontains(search, autoescape=True),
            Email.subject.icontains(search, autoescape=True),
        ))
    if status:
        opens_count = func.coalesce(aggregates.c.opens, 0)
        clicks_count = func.coalesce(aggregates.c.clicks, 0)
        query = query.where({
            "Sent": (opens_count == 0) & (clicks_count == 0),
            "Opened": (opens_count > 0) & (clicks_count == 0),
            "Clicked": clicks_count > 0,
        }[status])
    query = query.order_by(Email.created_at.desc(), Email.id).limit(limit).offset(offset)
    return [
        {"id": email.id, "label": email.label, "recipient": email.recipient,
         "subject": email.subject, "created_at": iso(email.created_at),
         "total_opens": opened or 0, "unique_opens": int(bool(opened)),
         "clicks": clicks or 0, "first_opened": iso(first), "last_opened": iso(last),
         "status": "Clicked" if clicks else "Opened" if opened else "Sent"}
        for email, _, opened, clicks, first, last in db.execute(query)
    ]


async def notify(settings, email_id, flagged):
    payload = {"event": "open", "email_id": email_id, "possibly_automated": flagged}
    destinations = []
    if settings.webhook_url:
        destinations.append((settings.webhook_url, payload))
    if settings.telegram_token and settings.telegram_chat_id:
        destinations.append((
            f"https://api.telegram.org/bot{settings.telegram_token}/sendMessage",
            {"chat_id": settings.telegram_chat_id,
             "text": f"MailPeek open: {email_id} (possibly automated: {flagged})"},
        ))
    async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
        for url, data in destinations:
            try:
                await client.post(url, json=data)
            except httpx.HTTPError:
                # Tracking remains available even when a notification destination fails.
                continue
