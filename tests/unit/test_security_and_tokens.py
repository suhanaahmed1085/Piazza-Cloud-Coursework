import os
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from piazza_app.security import hash_password, verify_password
from piazza_app.tokens import create_access_token, decode_access_token

def test_hash_is_not_the_plain_password():
    hashed = hash_password("example-test-password")
    assert hashed != "example-test-password"
    assert "example-test-password" not in hashed

def test_correct_password_verifies():
    hashed = hash_password("example-test-password")
    assert verify_password("example-test-password", hashed) is True

def test_wrong_password_does_not_verify():
    hashed = hash_password("example-test-password")
    assert verify_password("another-password", hashed) is False

def test_same_password_hashes_differently_each_time():
    assert hash_password("example-test-password") != hash_password("example-test-password")

def test_token_round_trip_returns_the_user_id():
    assert decode_access_token(create_access_token(42)) == 42

def test_token_expires_thirty_minutes_after_it_is_issued():
    token = create_access_token(1)
    payload = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=["HS256"])
    assert payload["exp"] - payload["iat"] == 30 * 60

def test_tampered_token_is_rejected():
    header, payload, signature = create_access_token(1).split(".")
    first = "A" if signature[0] != "A" else "B"
    tampered = ".".join([header, payload, first + signature[1:]])

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(tampered)

def test_token_signed_with_a_different_secret_is_rejected(monkeypatch):
    token = create_access_token(1)
    monkeypatch.setenv("JWT_SECRET", "another-secret-that-is-long-enough-1234")

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)

def test_expired_token_is_rejected():
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {"sub": "1", "iat": now - timedelta(hours=1), "exp": now - timedelta(minutes=30)},
        os.environ["JWT_SECRET"],
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)

def test_token_without_an_expiry_is_rejected():
    token = jwt.encode({"sub": "1"}, os.environ["JWT_SECRET"], algorithm="HS256")

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)

def test_creating_a_token_without_a_secret_fails(monkeypatch):
    monkeypatch.delenv("JWT_SECRET")

    with pytest.raises(RuntimeError):
        create_access_token(1)

def test_decoding_a_token_without_a_secret_fails(monkeypatch):
    token = create_access_token(1)
    monkeypatch.delenv("JWT_SECRET")

    with pytest.raises(RuntimeError):
        decode_access_token(token)
