from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from piazza_app.schemas import CommentCreate, PostCreate, ReactionRequest, UserCreate


def future():
    return datetime.now(timezone.utc) + timedelta(days=1)

def valid_post(**overrides):
    data = {"title": "Title", "body": "Body", "topics": ["Tech"], "expires_at": future()}
    data.update(overrides)
    return PostCreate(**data)

def test_valid_post_is_accepted():
    post = valid_post()
    assert post.title == "Title"

@pytest.mark.parametrize(
    "overrides",
    [
        {"title": "   "},
        {"body": ""},
        {"topics": []},
        {"topics": ["Cooking"]},
        {"expires_at": datetime(2099, 1, 1)},
        {"expires_at": datetime(2000, 1, 1, tzinfo=timezone.utc)},
    ],
    ids=["blank-title", "empty-body", "no-topics", "unknown-topic", "no-timezone", "in-the-past"],
)
def test_invalid_post_is_rejected(overrides):
    with pytest.raises(ValidationError):
        valid_post(**overrides)

def test_title_and_body_are_trimmed():
    post = valid_post(title="  Hello  ", body="  World  ")
    assert post.title == "Hello"
    assert post.body == "World"

def test_duplicate_topics_are_collapsed_in_order():
    post = valid_post(topics=["Tech", "Health", "Tech"])
    assert [t.value for t in post.topics] == ["Tech", "Health"]

def test_expiry_is_normalised_to_utc():
    instant = future()
    local = instant.astimezone(timezone(timedelta(hours=5)))

    post = valid_post(expires_at=local)

    assert post.expires_at == instant
    assert post.expires_at.utcoffset() == timedelta(0)

@pytest.mark.parametrize("text", ["", "   "], ids=["empty", "whitespace-only"])
def test_blank_comment_is_rejected(text):
    with pytest.raises(ValidationError):
        CommentCreate(body=text)

def test_comment_is_trimmed():
    assert CommentCreate(body="  hello  ").body == "hello"

def test_unknown_reaction_value_is_rejected():
    with pytest.raises(ValidationError):
        ReactionRequest(value="love")

@pytest.mark.parametrize("value", ["like", "dislike"])
def test_known_reaction_values_are_accepted(value):
    assert ReactionRequest(value=value).value.value == value

def test_user_create_rejects_an_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(email="notanemail", password="abcdef")

def test_user_create_accepts_a_valid_email():
    assert UserCreate(email="olga@example.com", password="abcdef").email == "olga@example.com"
