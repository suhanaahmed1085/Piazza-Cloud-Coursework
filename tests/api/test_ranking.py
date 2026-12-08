from tests.helpers import comment, make_post, react

def test_most_active_in_empty_topic_returns_empty_list(client, auth):
    response = client.get("/topics/Tech/most-active", headers=auth["olga"])
    assert response.status_code == 200
    assert response.json() == []

def test_most_active_with_only_expired_posts_returns_empty_list(client, auth, clock, health_post):
    clock.advance(hours=2)
    response = client.get("/topics/Health/most-active", headers=auth["olga"])
    assert response.status_code == 200
    assert response.json() == []

def test_live_post_with_zero_reactions_can_be_most_active(client, auth, clock):
    created = make_post(client, auth["olga"], clock).json()
    response = client.get("/topics/Tech/most-active", headers=auth["nick"])
    assert [p["id"] for p in response.json()] == [created["id"]]

def test_tie_with_equal_timestamps_goes_to_lowest_post_id(client, auth, clock):
    first = make_post(client, auth["olga"], clock).json()
    second = make_post(client, auth["nick"], clock).json()
    assert first["created_at"] == second["created_at"]

    response = client.get("/topics/Tech/most-active", headers=auth["mary"])

    assert [p["id"] for p in response.json()] == [first["id"]]

def test_tie_goes_to_the_newest_post(client, auth, clock):
    make_post(client, auth["olga"], clock)
    clock.advance(minutes=1)
    newer = make_post(client, auth["nick"], clock).json()

    response = client.get("/topics/Tech/most-active", headers=auth["mary"])

    assert [p["id"] for p in response.json()] == [newer["id"]]

def test_comments_do_not_count_towards_activity(client, auth, clock):
    commented = make_post(client, auth["olga"], clock).json()
    liked = make_post(client, auth["nick"], clock).json()
    for _ in range(3):
        comment(client, auth["nestor"], commented["id"], "a comment")
    react(client, auth["mary"], liked["id"], "like")

    response = client.get("/topics/Tech/most-active", headers=auth["mary"])

    assert [p["id"] for p in response.json()] == [liked["id"]]

def test_dislikes_count_towards_activity(client, auth, clock):
    older = make_post(client, auth["olga"], clock).json()
    clock.advance(minutes=1)
    make_post(client, auth["nick"], clock)
    react(client, auth["mary"], older["id"], "dislike")

    response = client.get("/topics/Tech/most-active", headers=auth["nestor"])

    assert [p["id"] for p in response.json()] == [older["id"]]
