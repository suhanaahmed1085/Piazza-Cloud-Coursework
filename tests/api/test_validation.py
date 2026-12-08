from datetime import datetime, timedelta, timezone

import pytest

from tests.helpers import PASSWORD, auth_header, comment, react, register

def post_payload(clock, **overrides):
    data = {
        "title": "A title",
        "body": "Some body text",
        "topics": ["Tech"],
        "expires_at": (clock.now + timedelta(hours=1)).replace(tzinfo=timezone.utc).isoformat(),
    }
    data.update(overrides)
    return data

@pytest.mark.parametrize(
    "overrides",
    [
        {"title": "   "},
        {"body": ""},
        {"topics": []},
        {"topics": ["Cooking"]},
        {"expires_at": "2099-01-01T12:00:00"},
        {"expires_at": "2000-01-01T12:00:00Z"},
        {"title": "x" * 201},
    ],
    ids=[
        "blank-title",
        "empty-body",
        "no-topics",
        "unknown-topic",
        "expiry-without-timezone",
        "expiry-in-the-past",
        "title-too-long",
    ],
)
def test_invalid_post_is_rejected_with_422(client, auth, clock, overrides):
    response = client.post(
        "/posts", headers=auth["olga"], json=post_payload(clock, **overrides)
    )
    assert response.status_code == 422

def test_expiry_with_timezone_offset_is_stored_as_utc(client, auth, clock):
    expected = (clock.now + timedelta(hours=2)).replace(tzinfo=timezone.utc)
    local = expected.astimezone(timezone(timedelta(hours=1))).isoformat()

    response = client.post(
        "/posts", headers=auth["olga"], json=post_payload(clock, expires_at=local)
    )

    assert response.status_code == 201
    stored = datetime.fromisoformat(response.json()["expires_at"])
    assert stored == expected

@pytest.mark.parametrize(
    "body",
    [
        {"email": "olga@example.com", "password": "abc"},
        {"password": PASSWORD},
    ],
    ids=["password-too-short", "missing-email"],
)
def test_invalid_registration_is_rejected_with_422(client, body):
    response = client.post("/auth/register", json=body)
    assert response.status_code == 422

def test_invalid_reaction_value_is_rejected_with_422(client, auth, tech_posts):
    response = react(client, auth["nick"], tech_posts["mary"], "love")
    assert response.status_code == 422

@pytest.mark.parametrize(
    "query",
    ["topic=Cooking", "topic=tech", "status=Dead"],
    ids=["unknown-topic", "wrong-case-topic", "unknown-status"],
)
def test_invalid_browse_filter_is_rejected_with_422(client, auth, query):
    response = client.get(f"/posts?{query}", headers=auth["olga"])
    assert response.status_code == 422

def test_missing_post_returns_404(client, auth):
    assert client.get("/posts/9999", headers=auth["olga"]).status_code == 404
    assert react(client, auth["olga"], 9999, "like").status_code == 404
    assert comment(client, auth["olga"], 9999, "hello").status_code == 404

def test_non_integer_post_id_returns_422(client, auth):
    response = client.get("/posts/abc", headers=auth["olga"])
    assert response.status_code == 422

@pytest.mark.parametrize(
    "email",
    ["notanemail", "missing-at-sign.com", "@example.com", "olga@"],
    ids=["no-at-sign", "no-at-sign-with-dot", "no-local-part", "no-domain"],
)
def test_registration_with_invalid_email_is_rejected_with_422(client, email):
    response = client.post(
        "/auth/register", json={"email": email, "password": PASSWORD}
    )
    assert response.status_code == 422
