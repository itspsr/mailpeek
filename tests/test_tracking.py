import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import Settings
from app.main import create_app
from app.models import Email, Event, now
from app.services.tracking import automated


@pytest.fixture
def client(tmp_path):
    settings = Settings("safe-password", "x" * 32, database_url=f"sqlite:///{tmp_path / 'test.db'}",
                        extension_token="t" * 32)
    with TestClient(create_app(settings)) as browser:
        yield browser


def sign_in(client):
    csrf = re.search(r'name="csrf" value="([^"]+)"', client.get("/login").text)[1]
    response = client.post("/login", data={"csrf": csrf, "password": "safe-password"},
                           follow_redirects=False)
    assert response.status_code == 303
    csrf = re.search(r'name="csrf-token" content="([^"]+)"', client.get("/").text)[1]
    return {"X-CSRF-Token": csrf}


def create(client, headers):
    response = client.post("/api/emails", headers=headers, json={
        "label": "Test", "recipient": "person@example.org", "subject": "Hello",
    })
    assert response.status_code == 201
    return response.json()


def test_open_preview_dedup_and_ip(client):
    headers = sign_in(client)
    email = create(client, headers)
    path = f"/track/open/{email['id']}.png"
    pixel = client.get(path)
    assert pixel.headers["content-type"] == "image/png"
    assert "no-store" in pixel.headers["cache-control"]
    assert pixel.content.startswith(b"\x89PNG")
    assert client.get(f"/api/emails/{email['id']}").json()["total_opens"] == 0
    with Session(client.app.state.engine) as db:
        db.get(Email, email["id"]).created_at = now() - 11_000
        db.commit()
    for _ in range(2):
        assert client.get(path, headers={"User-Agent": "GoogleImageProxy"}).content == pixel.content
    stats = client.get(f"/api/emails/{email['id']}").json()
    assert (stats["total_opens"], stats["unique_opens"], stats["status"]) == (2, 1, "Opened")
    assert stats["first_opened"] <= stats["last_opened"]
    with Session(client.app.state.engine) as db:
        assert db.get(Event, 1).possibly_automated is True
        assert db.get(Event, 1).ip is None
    assert client.get("/track/open/invalid.png").content == pixel.content
    assert "GoogleImageProxy" in client.get("/api/export.csv").text
    assert client.get(f"/emails/{email['id']}").status_code == 200


@pytest.mark.parametrize("agent,expected", [
    ("GoogleImageProxy", True), ("YahooImageProxy", True),
    ("Apple Mail Privacy Protection", True), ("Mozilla/5.0", True),
    ("Mozilla/5.0 Chrome/123.0.0.0 Safari/537.36", False),
])
def test_proxy_markers(agent, expected):
    assert automated(agent) is expected


def test_redirect(client):
    headers = sign_in(client)
    email = create(client, headers)
    body = {"email_id": email["id"], "destination": "https://example.org/path?q=1"}
    link = client.post("/api/links", headers=headers, json=body)
    assert link.status_code == 201
    response = client.get(f"/r/{link.json()['id']}", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == body["destination"]
    assert client.get("/api/emails").json()[0]["clicks"] == 1
    body["destination"] = "javascript:alert(1)"
    assert client.post("/api/links", headers=headers, json=body).status_code == 422


def test_authentication_and_csrf(client):
    assert client.get("/api/emails").status_code == 401
    token = {"Authorization": "Bearer " + "t" * 32}
    assert create(client, token)["pixel_url"].endswith(".png")
    assert client.get("/api/emails", headers=token).status_code == 401
    sign_in(client)
    assert client.post("/api/emails", json={}).status_code == 403
