from tests.helpers import make_post

def test_tc04_olga_creates_tech_post_with_expiry(client, auth, clock):
    response = make_post(client, auth["olga"], clock, title="Olga post")
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Olga post"
    assert body["topics"] == ["Tech"]
    assert body["status"] == "Live"
    assert body["likes"] == 0
    assert body["dislikes"] == 0
    assert body["comments"] == []

def test_tc05_nick_creates_another_tech_post(client, auth, clock):
    response = make_post(client, auth["nick"], clock, title="Nick post")
    assert response.status_code == 201
    assert response.json()["author_email"] == "nick@example.com"

def test_tc06_mary_creates_another_tech_post(client, auth, clock):
    response = make_post(client, auth["mary"], clock, title="Mary post")
    assert response.status_code == 201
    assert response.json()["author_email"] == "mary@example.com"

def test_tc07_tech_browsing_returns_three_posts_without_reactions(client, auth, clock):
    for name in ["olga", "nick", "mary"]:
        make_post(client, auth[name], clock, title=f"{name} post")

    response = client.get("/posts?topic=Tech", headers=auth["olga"])

    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 3
    for post in posts:
        assert post["likes"] == 0
        assert post["dislikes"] == 0
        assert post["comments"] == []
