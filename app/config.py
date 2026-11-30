import os
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from dotenv import load_dotenv


def valid_origin(value: str) -> bool:
    parsed = urlsplit(value)
    return (
        parsed.scheme in {"https", "http"} and bool(parsed.hostname)
        and not parsed.username and not parsed.password
        and not parsed.path and not parsed.query and not parsed.fragment
    )


@dataclass(frozen=True)
class Settings:
    admin_password: str
    session_secret: str = field(repr=False)
    public_url: str = "http://localhost:8000"
    database_url: str = "sqlite:///mailpeek.db"
    store_ip: bool = False
    cors_origins: tuple[str, ...] = ()
    extension_token: str = field(default="", repr=False)
    webhook_url: str = ""
    telegram_token: str = field(default="", repr=False)
    telegram_chat_id: str = ""

    @classmethod
    def from_env(cls):
        load_dotenv()
        value = cls(
            admin_password=os.getenv("ADMIN_PASSWORD", ""),
            session_secret=os.getenv("SESSION_SECRET", ""),
            public_url=(os.getenv("PUBLIC_URL") or (
                "https://" + os.environ["RAILWAY_PUBLIC_DOMAIN"]
                if os.getenv("RAILWAY_PUBLIC_DOMAIN") else "http://localhost:8000"
            )).rstrip("/"),
            database_url=os.getenv("DATABASE_URL", "sqlite:///mailpeek.db"),
            store_ip=os.getenv("STORE_IP", "").lower() == "true",
            cors_origins=tuple(
                origin.strip() for origin in os.getenv("CORS_ORIGINS", "").split(",")
                if origin.strip()
            ),
            extension_token=os.getenv("EXTENSION_TOKEN", ""),
            webhook_url=os.getenv("WEBHOOK_URL", ""),
            telegram_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", ""),
        )
        if len(value.admin_password) < 12 or len(value.session_secret) < 32:
            raise RuntimeError("Set ADMIN_PASSWORD (12+ characters) and SESSION_SECRET (32+).")
        if value.extension_token and len(value.extension_token) < 32:
            raise RuntimeError("EXTENSION_TOKEN must be at least 32 characters.")
        if not valid_origin(value.public_url):
            raise RuntimeError("PUBLIC_URL must be an HTTP(S) origin.")
        return value
