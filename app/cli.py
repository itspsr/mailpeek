import argparse
import os

import uvicorn
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models import Base, Email, Event, Link, database, now


def seed_demo(settings):
    engine = database(settings.database_url)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for index, label in enumerate(("Spring newsletter", "Project update", "Welcome email")):
            address = f"demo-{index}@example.org"
            if db.scalar(select(Email.id).where(Email.recipient == address, Email.label == label)):
                continue
            timestamp = now() - 86_400_000 * (index + 1)
            email = Email(label=label, subject=label, recipient=address, created_at=timestamp)
            db.add(email)
            db.flush()
            link = Link(email_id=email.id, destination="https://example.org/")
            db.add(link)
            db.flush()
            for number in range(index):
                db.add(Event(email_id=email.id, kind="open", timestamp=timestamp + 60_000 + number,
                             possibly_automated=bool(number), user_agent="Demo data"))
            if index == 2:
                db.add(Event(email_id=email.id, link_id=link.id, kind="click",
                             timestamp=timestamp + 120_000, user_agent="Demo data"))
        db.commit()
    engine.dispose()
    print("Demo data ready.")


def main():
    parser = argparse.ArgumentParser(prog="mailpeek")
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int)
    commands.add_parser("seed-demo")
    args = parser.parse_args()
    settings = Settings.from_env()
    if args.command == "seed-demo":
        seed_demo(settings)
    else:
        uvicorn.run("app.main:create_app", factory=True, host=args.host,
                    port=args.port or int(os.getenv("PORT", "8000")),
                    access_log=False, proxy_headers=False)
