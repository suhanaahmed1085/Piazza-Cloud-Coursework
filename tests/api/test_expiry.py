from tests.helpers import comment, make_post, react

def test_tc14_nestor_creates_health_post(client, auth, clock):
    response = make_post(
        client, auth["nestor"], clock, title="Health post", topics=["Health"], hours=1
    )
    assert response.status_code == 201
    body = response.json()
    assert body["topics"] == ["Health"]
    assert body["status"] == "Live"

def test_tc15_health_browsing_returns_the_health_post(client, auth, health_post):
    response = client.get("/posts?topic=Health", headers=auth["olga"])
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 1
    assert posts[0]["id"] == health_post
    assert posts[0]["title"] == "Health post"

def test_tc16_mary_comments_on_live_health_post(client, auth, health_post):
    response = comment(client, auth["mary"], health_post, "Mary's comment")
    assert response.status_code == 201
    assert response.json()["body"] == "Mary's comment"

def test_tc17_reaction_after_expiry_is_rejected(client, auth, clock, health_post):
    clock.advance(hours=2)
    response = react(client, auth["mary"], health_post, "like")
    assert response.status_code == 409

def test_tc18_expired_post_remains_readable_with_its_comment(client, auth, clock, health_post):
    comment(client, auth["mary"], health_post, "Mary's comment")
    clock.advance(hours=2)

    response = client.get(f"/posts/{health_post}", headers=auth["olga"])

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "Expired"
    assert len(body["comments"]) == 1
    assert body["comments"][0]["body"] == "Mary's comment"

def test_tc19_expired_sport_browsing_returns_empty_list(client, auth):
    response = client.get("/posts?topic=Sport&status=Expired", headers=auth["olga"])
    assert response.status_code == 200
    assert response.json() == []

def test_tc20_mary_is_most_active_tech_post_while_tech_posts_stay_live(
    client, auth, clock, reacted_posts, health_post
):
    clock.advance(hours=2)

    expired_health = client.get("/posts?topic=Health&status=Expired", headers=auth["olga"])
    assert [post["id"] for post in expired_health.json()] == [health_post]

    response = client.get("/topics/Tech/most-active", headers=auth["olga"])

    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 1
    assert posts[0]["id"] == reacted_posts["mary"]
    assert posts[0]["status"] == "Live"
