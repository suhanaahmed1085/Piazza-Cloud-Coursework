from datetime import datetime, timezone

import pytest

from tests.helpers import comment, make_post, react

def test_repeating_the_same_reaction_does_not_increase_the_count(client, auth, tech_posts):
    first = react(client, auth["nick"], tech_posts["mary"], "like")
    second = react(client, auth["nick"], tech_posts["mary"], "like")

    assert first.json()["likes"] == 1
    assert second.status_code == 200
    assert second.json()["likes"] == 1
    assert second.json()["dislikes"] == 0

def test_switching_reaction_replaces_the_previous_one(client, auth, tech_posts):
    react(client, auth["nick"], tech_posts["mary"], "like")

    switched = react(client, auth["nick"], tech_posts["mary"], "dislike")
    assert switched.json()["likes"] == 0
    assert switched.json()["dislikes"] == 1

    back = react(client, auth["nick"], tech_posts["mary"], "like")
    assert back.json()["likes"] == 1
    assert back.json()["dislikes"] == 0

@pytest.mark.parametrize("text", ["", "   "], ids=["empty", "whitespace-only"])
def test_blank_comment_is_rejected_and_not_stored(client, auth, tech_posts, text):
    response = comment(client, auth["nick"], tech_posts["mary"], text)
    assert response.status_code == 422

    post = client.get(f"/posts/{tech_posts['mary']}", headers=auth["nick"]).json()
    assert post["comments"] == []

def test_author_can_comment_on_own_post(client, auth, tech_posts):
    response = comment(client, auth["mary"], tech_posts["mary"], "Replying to myself")
    assert response.status_code == 201

def test_user_can_add_multiple_comments_in_order(client, auth, tech_posts):
    comment(client, auth["nick"], tech_posts["mary"], "first")
    comment(client, auth["nick"], tech_posts["mary"], "second")

    post = client.get(f"/posts/{tech_posts['mary']}", headers=auth["nick"]).json()
    assert [c["body"] for c in post["comments"]] == ["first", "second"]

def test_comment_records_author_content_and_timestamp(client, auth, clock, tech_posts):
    response = comment(client, auth["nick"], tech_posts["mary"], "Nice post")

    body = response.json()
    assert body["body"] == "Nice post"
    assert body["author_email"] == "nick@example.com"
    stored = datetime.fromisoformat(body["created_at"])
    assert stored == clock.now.replace(tzinfo=timezone.utc)

def test_multi_topic_post_appears_under_each_topic_once(client, auth, clock):
    created = make_post(client, auth["olga"], clock, topics=["Tech", "Health"])
    post_id = created.json()["id"]

    def ids(query):
        return [p["id"] for p in client.get(query, headers=auth["olga"]).json()]

    assert ids("/posts?topic=Tech") == [post_id]
    assert ids("/posts?topic=Health") == [post_id]
    assert ids("/posts?topic=Sport") == []
    assert ids("/posts").count(post_id) == 1

def test_duplicate_topics_are_collapsed(client, auth, clock):
    response = make_post(client, auth["olga"], clock, topics=["Tech", "Tech"])
    assert response.status_code == 201
    assert response.json()["topics"] == ["Tech"]
