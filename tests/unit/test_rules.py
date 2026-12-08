from datetime import datetime, timedelta

import pytest

from piazza_app.models import Comment, Post, PostTopic, Reaction, User
from piazza_app.routers.posts import count_reactions, to_post_response
from piazza_app.routers.topics import pick_most_active

NOW = datetime(2030, 1, 1, 12, 0, 0)

def build_post(post_id, created_at=NOW, likes=0, dislikes=0, comments=0):
    post = Post(
        id=post_id,
        title="Title",
        body="Body",
        author_id=1,
        author=User(id=1, email="author@example.com"),
        created_at=created_at,
        expires_at=created_at + timedelta(days=1),
        topics=[PostTopic(post_id=post_id, topic="Tech")],
    )
    user_id = 100
    for _ in range(likes):
        post.reactions.append(Reaction(post_id=post_id, user_id=user_id, value="like"))
        user_id += 1
    for _ in range(dislikes):
        post.reactions.append(Reaction(post_id=post_id, user_id=user_id, value="dislike"))
        user_id += 1
    for _ in range(comments):
        post.comments.append(
            Comment(post_id=post_id, author_id=1, body="comment", created_at=created_at)
        )
    return post

def test_count_reactions_separates_likes_and_dislikes():
    assert count_reactions(build_post(1, likes=3, dislikes=2)) == (3, 2)

def test_count_reactions_with_no_reactions_is_zero():
    assert count_reactions(build_post(1)) == (0, 0)

def test_most_active_of_no_posts_is_none():
    assert pick_most_active([]) is None

def test_single_post_with_zero_reactions_is_most_active():
    post = build_post(1)
    assert pick_most_active([post]) is post

def test_post_with_more_reactions_wins():
    quiet = build_post(1, likes=1)
    busy = build_post(2, likes=3)
    assert pick_most_active([quiet, busy]) is busy

def test_dislikes_count_towards_activity():
    liked = build_post(1, likes=1)
    disliked = build_post(2, dislikes=2)
    assert pick_most_active([liked, disliked]) is disliked

def test_comments_do_not_count_towards_activity():
    commented = build_post(1, comments=5)
    reacted = build_post(2, likes=1)
    assert pick_most_active([commented, reacted]) is reacted

def test_activity_is_likes_plus_dislikes_not_the_difference():
    split = build_post(1, likes=2, dislikes=2)
    only_likes = build_post(2, likes=3)
    assert pick_most_active([split, only_likes]) is split

def test_tie_goes_to_the_newest_post():
    older = build_post(1, created_at=NOW, likes=1)
    newer = build_post(2, created_at=NOW + timedelta(minutes=1), likes=1)
    assert pick_most_active([older, newer]) is newer

def test_tie_with_equal_timestamps_goes_to_the_lowest_id():
    low = build_post(1, likes=1)
    high = build_post(2, likes=1)
    assert pick_most_active([high, low]) is low

@pytest.mark.parametrize(
    "offset, expected",
    [(-1, "Live"), (0, "Expired"), (1, "Expired")],
    ids=["one-second-before", "exactly-at-expiry", "one-second-after"],
)
def test_status_at_the_expiry_boundary(monkeypatch, offset, expected):
    post = build_post(1)
    moment = post.expires_at + timedelta(seconds=offset)
    monkeypatch.setattr("piazza_app.routers.posts.utc_now", lambda: moment)

    assert to_post_response(post).status.value == expected
