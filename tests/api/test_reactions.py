from tests.helpers import comment, react

def test_tc08_nick_and_olga_like_marys_post(client, auth, tech_posts):
    first = react(client, auth["nick"], tech_posts["mary"], "like")
    assert first.status_code == 200
    assert first.json()["likes"] == 1

    second = react(client, auth["olga"], tech_posts["mary"], "like")
    assert second.status_code == 200
    assert second.json()["likes"] == 2

def test_tc09_nestor_likes_nicks_post_and_dislikes_marys(client, auth, tech_posts):
    like = react(client, auth["nestor"], tech_posts["nick"], "like")
    assert like.status_code == 200
    assert like.json()["likes"] == 1

    dislike = react(client, auth["nestor"], tech_posts["mary"], "dislike")
    assert dislike.status_code == 200
    assert dislike.json()["dislikes"] == 1

def test_tc10_counts_show_expected_totals(client, auth, reacted_posts):
    mary = client.get(f"/posts/{reacted_posts['mary']}", headers=auth["olga"]).json()
    nick = client.get(f"/posts/{reacted_posts['nick']}", headers=auth["olga"]).json()

    assert mary["likes"] == 2
    assert mary["dislikes"] == 1
    assert nick["likes"] == 1

def test_tc11_author_cannot_like_own_post(client, auth, tech_posts):
    response = react(client, auth["mary"], tech_posts["mary"], "like")
    assert response.status_code == 403

def test_tc12_nick_and_olga_each_comment_twice_on_marys_post(client, auth, tech_posts):
    for name in ["nick", "olga"]:
        for number in [1, 2]:
            response = comment(client, auth[name], tech_posts["mary"], f"{name} comment {number}")
            assert response.status_code == 201

def test_tc13_browsing_shows_correct_counts_and_comments(client, auth, reacted_posts):
    for name in ["nick", "olga"]:
        for number in [1, 2]:
            comment(client, auth[name], reacted_posts["mary"], f"{name} comment {number}")

    response = client.get("/posts?topic=Tech", headers=auth["olga"])
    assert response.status_code == 200
    posts = {post["id"]: post for post in response.json()}

    mary = posts[reacted_posts["mary"]]
    assert mary["likes"] == 2
    assert mary["dislikes"] == 1
    assert len(mary["comments"]) == 4

    nick = posts[reacted_posts["nick"]]
    assert nick["likes"] == 1
    assert nick["comments"] == []
