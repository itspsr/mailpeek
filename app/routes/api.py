import csv
from io import StringIO
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Email, Event, Link
from app.routes.shared import DB, api_admin, limiter
from app.services.tracking import emails_with_stats, iso, pixel_html, pixel_url

router = APIRouter(prefix="/api", dependencies=[Depends(api_admin)])


class EmailInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    label: str = Field(min_length=1, max_length=120)
    recipient: str = Field(min_length=3, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    subject: str = Field(min_length=1, max_length=240)


class LinkInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email_id: UUID
    destination: HttpUrl


@router.post("/emails", status_code=201)
@limiter.limit("45/minute")
def create_email(request: Request, entry: EmailInput, db: DB):
    email = Email(**entry.model_dump())
    db.add(email)
    db.commit()
    origin = request.app.state.settings.public_url
    return {"id": email.id, "pixel_html": pixel_html(origin, email.id),
            "pixel_url": pixel_url(origin, email.id)}


@router.get("/emails")
@limiter.limit("120/minute")
def list_emails(request: Request, db: DB, limit: int = Query(100, ge=1, le=250),
                offset: int = Query(0, ge=0)):
    return emails_with_stats(db, limit=limit, offset=offset)


@router.get("/emails/{email_id}")
@limiter.limit("120/minute")
def detail(request: Request, email_id: UUID, db: DB):
    rows = emails_with_stats(db, str(email_id))
    if not rows:
        raise HTTPException(404, "Email not found")
    return rows[0]


@router.post("/links", status_code=201)
@limiter.limit("45/minute")
def create_link(request: Request, entry: LinkInput, db: DB):
    if entry.destination.username or entry.destination.password:
        raise HTTPException(422, "Destination credentials are unsupported")
    if not db.get(Email, str(entry.email_id)):
        raise HTTPException(404, "Email not found")
    link = Link(email_id=str(entry.email_id), destination=str(entry.destination))
    db.add(link)
    db.commit()
    return {"id": link.id, "url": f"{request.app.state.settings.public_url}/r/{link.id}"}


def safe_csv(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


@router.get("/export.csv")
@limiter.limit("15/minute")
def export_csv(request: Request):
    def rows():
        with Session(request.app.state.engine) as db:
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(("email_id", "link_id", "event", "timestamp", "user_agent", "ip",
                             "possibly_automated"))
            yield output.getvalue()
            result = db.scalars(select(Event).order_by(Event.id).execution_options(yield_per=500))
            for event in result:
                output.seek(0)
                output.truncate()
                writer.writerow(map(safe_csv, (event.email_id, event.link_id, event.kind,
                                              iso(event.timestamp), event.user_agent, event.ip,
                                              event.possibly_automated)))
                yield output.getvalue()

    return StreamingResponse(rows(), media_type="text/csv",
                             headers={"Content-Disposition": 'attachment; filename="mailpeek.csv"'})
