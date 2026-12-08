from datetime import timedelta

import pytest
from fastapi import HTTPException

from piazza_app.models import Post, PostTopic, User
from piazza_app.routers.posts import add_comment, set_reaction
from piazza_app.schemas import CommentCreate, ReactionRequest

EXPIRY_SECONDS = 3600

def add_user(db, name):
    user = User(email=f"{name}@example.com", hashed_password="not-a-real-hash")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def add_post(db, author, clock):
    post = Post(
        title="Title",
        body="Body",
        author_id=author.id,
        created_at=clock.now,
        expires_at=clock.now + timedelta(seconds=EXPIRY_SECONDS),
        topics=[PostTopic(topic="Tech")],
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

def react(db, user, post_id, value="like"):
    return set_reaction(post_id, ReactionRequest(value=value), current_user=user, db=db)

def write_comment(db, user, post_id, text="a comment"):
    return add_comment(post_id, CommentCreate(body=text), current_user=user, db=db)

def test_first_like_is_counted(db_session, clock):
    author = add_user(db_session, "author")
    reader = add_user(db_session, "reader")
    post = add_post(db_session, author, clock)

    counts = react(db_session, reader, post.id, "like")

    assert (counts.likes, counts.dislikes) == (1, 0)

def test_repeating_the_same_reaction_does_not_increase_the_count(db_session, clock):
    author = add_user(db_session, "author")
    reader = add_user(db_session, "reader")
    post = add_post(db_session, author, clock)

    react(db_session, reader, post.id, "like")
    counts = react(db_session, reader, post.id, "like")

    assert (counts.likes, counts.dislikes) == (1, 0)

def test_switching_from_like_to_dislike_replaces_the_reaction(db_session, clock):
    author = add_user(db_session, "author")
    reader = add_user(db_session, "reader")
    post = add_post(db_session, author, clock)

    react(db_session, reader, post.id, "like")
    counts = react(db_session, reader, post.id, "dislike")

    assert (counts.likes, counts.dislikes) == (0, 1)

def test_reactions_from_different_users_add_up(db_session, clock):
    author = add_user(db_session, "author")
    first = add_user(db_session, "first")
    second = add_user(db_session, "second")
    post = add_post(db_session, author, clock)

    react(db_session, first, post.id, "like")
    counts = react(db_session, second, post.id, "like")

    assert counts.likes == 2

def test_author_cannot_react_to_own_post(db_session, clock):
    author = add_user(db_session, "author")
    post = add_post(db_session, author, clock)

    with pytest.raises(HTTPException) as error:
        react(db_session, author, post.id)

    assert error.value.status_code == 403

def test_reacting_to_a_missing_post_is_404(db_session, clock):
    reader = add_user(db_session, "reader")

    with pytest.raises(HTTPException) as error:
        react(db_session, reader, 9999)

    assert error.value.status_code == 404

def test_reaction_is_allowed_one_second_before_expiry(db_session, clock):
    author = add_user(db_session, "author")
    reader = add_user(db_session, "reader")
    post = add_post(db_session, author, clock)

    clock.advance(seconds=EXPIRY_SECONDS - 1)

    assert react(db_session, reader, post.id).likes == 1

@pytest.mark.parametrize("offset", [0, 1], ids=["exactly-at-expiry", "one-second-after"])
def test_reaction_is_rejected_at_and_after_expiry(db_session, clock, offset):
    author = add_user(db_session, "author")
    reader = add_user(db_session, "reader")
    post = add_post(db_session, author, clock)

    clock.advance(seconds=EXPIRY_SECONDS + offset)

    with pytest.raises(HTTPException) as error:
        react(db_session, reader, post.id)

    assert error.value.status_code == 409

def test_author_reacting_to_own_expired_post_gets_409_not_403(db_session, clock):
    author = add_user(db_session, "author")
    post = add_post(db_session, author, clock)

    clock.advance(seconds=EXPIRY_SECONDS)

    with pytest.raises(HTTPException) as error:
        react(db_session, author, post.id)

    assert error.value.status_code == 409

def test_comment_is_allowed_one_second_before_expiry(db_session, clock):
    author = add_user(db_session, "author")
    post = add_post(db_session, author, clock)

    clock.advance(seconds=EXPIRY_SECONDS - 1)

    assert write_comment(db_session, author, post.id, "last chance").body == "last chance"

@pytest.mark.parametrize("offset", [0, 1], ids=["exactly-at-expiry", "one-second-after"])
def test_comment_is_rejected_at_and_after_expiry(db_session, clock, offset):
    author = add_user(db_session, "author")
    post = add_post(db_session, author, clock)

    clock.advance(seconds=EXPIRY_SECONDS + offset)

    with pytest.raises(HTTPException) as error:
        write_comment(db_session, author, post.id)

    assert error.value.status_code == 409

def test_author_can_comment_on_own_live_post(db_session, clock):
    author = add_user(db_session, "author")
    post = add_post(db_session, author, clock)

    comment = write_comment(db_session, author, post.id, "my own post")

    assert comment.author_email == "author@example.com"

def test_commenting_on_a_missing_post_is_404(db_session, clock):
    reader = add_user(db_session, "reader")

    with pytest.raises(HTTPException) as error:
        write_comment(db_session, reader, 9999)

    assert error.value.status_code == 404
