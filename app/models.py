from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import BigInteger, Boolean, ForeignKey, String, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def now() -> int:
    return int(datetime.now(UTC).timestamp() * 1000)


def new_id() -> str:
    return str(uuid4())


class Base(DeclarativeBase):
    pass


class Email(Base):
    __tablename__ = "emails"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    label: Mapped[str] = mapped_column(String(120))
    recipient: Mapped[str] = mapped_column(String(254))
    subject: Mapped[str] = mapped_column(String(240))
    created_at: Mapped[int] = mapped_column(BigInteger, default=now)


class Link(Base):
    __tablename__ = "links"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    email_id: Mapped[str] = mapped_column(ForeignKey("emails.id"), index=True)
    destination: Mapped[str] = mapped_column(String(2048))


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    email_id: Mapped[str] = mapped_column(ForeignKey("emails.id"), index=True)
    link_id: Mapped[str | None] = mapped_column(ForeignKey("links.id"))
    kind: Mapped[str] = mapped_column(String(8))
    timestamp: Mapped[int] = mapped_column(BigInteger, default=now)
    user_agent: Mapped[str] = mapped_column(String(1024), default="")
    ip: Mapped[str | None] = mapped_column(String(45))
    possibly_automated: Mapped[bool] = mapped_column(Boolean(), default=False)


def database(url: str):
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = url.replace(prefix, "postgresql+psycopg://", 1)
            break
    engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def configure(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")
    return engine
