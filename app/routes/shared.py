from hmac import compare_digest
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from slowapi import Limiter
from sqlalchemy.orm import Session


def client_key(request: Request):
    return request.client.host if request.client else "unknown"


limiter = Limiter(key_func=client_key)


def db_session(request: Request):
    with Session(request.app.state.engine) as session:
        yield session


DB = Annotated[Session, Depends(db_session)]


def equal(left: str, right: str):
    return compare_digest(left.encode(), right.encode())


def check_csrf(request, token):
    if not token or not equal(request.session.get("csrf", ""), token):
        raise HTTPException(403, "Invalid CSRF token")


def admin(request: Request):
    if not request.session.get("admin"):
        raise HTTPException(401, "Sign in first")


def api_admin(request: Request):
    if request.method == "POST" and request.url.path == "/api/emails":
        token = request.app.state.settings.extension_token
        if token and equal(request.headers.get("authorization", ""), f"Bearer {token}"):
            return
    admin(request)
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        check_csrf(request, request.headers.get("X-CSRF-Token", ""))
