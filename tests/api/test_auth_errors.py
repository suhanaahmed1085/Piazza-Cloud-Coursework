import os
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from tests.helpers import PASSWORD, register

def make_token(user_id, expires_in, secret=None):
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "iat": now, "exp": now + expires_in}
    return jwt.encode(payload, secret or os.environ["JWT_SECRET"], algorithm="HS256")

def bearer(token):
    return {"Authorization": f"Bearer {token}"}

def test_duplicate_registration_returns_409(client):
    register(client, "olga")
    response = register(client, "olga")
    assert response.status_code == 409

def test_duplicate_registration_ignores_email_case(client):
    register(client, "olga")
    response = client.post(
        "/auth/register",
        json={"email": "OLGA@example.com", "password": PASSWORD},
    )
    assert response.status_code == 409

def test_login_with_wrong_password_returns_401(client):
    register(client, "olga")
    response = client.post(
        "/auth/login",
        json={"email": "olga@example.com", "password": "not-the-password"},
    )
    assert response.status_code == 401

def test_login_with_unknown_email_returns_401(client):
    response = client.post(
        "/auth/login",
        json={"email": "nobody@example.com", "password": PASSWORD},
    )
    assert response.status_code == 401

def test_garbage_token_is_rejected(client, auth):
    response = client.get("/posts", headers=bearer("not-a-real-token"))
    assert response.status_code == 401

def test_expired_token_is_rejected(client, auth):
    valid = client.get("/posts", headers=bearer(make_token(1, timedelta(minutes=5))))
    assert valid.status_code == 200

    expired = client.get("/posts", headers=bearer(make_token(1, timedelta(minutes=-5))))
    assert expired.status_code == 401

def test_token_signed_with_wrong_secret_is_rejected(client, auth):
    token = make_token(1, timedelta(minutes=5), secret="a-different-secret-that-is-long-enough")
    response = client.get("/posts", headers=bearer(token))
    assert response.status_code == 401

def test_token_for_user_that_does_not_exist_is_rejected(client, auth):
    response = client.get("/posts", headers=bearer(make_token(9999, timedelta(minutes=5))))
    assert response.status_code == 401

@pytest.mark.parametrize(
    "method, path",
    [
        ("GET", "/posts"),
        ("POST", "/posts"),
        ("GET", "/posts/1"),
        ("PUT", "/posts/1/reaction"),
        ("POST", "/posts/1/comments"),
        ("GET", "/topics/Tech/most-active"),
    ],
)
def test_business_endpoints_require_a_token(client, method, path):
    response = client.request(method, path)
    assert response.status_code == 401
