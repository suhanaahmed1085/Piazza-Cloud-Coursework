import pytest

from tests.helpers import comment, react

# health_post expires exactly 3600 seconds after the clock's starting time
EXPIRY_SECONDS = 3600

@pytest.mark.parametrize(
    "offset, reaction_status, comment_status, post_status",
    [
        (-1, 200, 201, "Live"),
        (0, 409, 409, "Expired"),
        (1, 409, 409, "Expired"),
    ],
    ids=["one-second-before", "exactly-at-expiry", "one-second-after"],
)
def test_expiry_boundary_for_reactions_and_comments(
    client, auth, clock, health_post, offset, reaction_status, comment_status, post_status
):
    clock.advance(seconds=EXPIRY_SECONDS + offset)

    assert react(client, auth["mary"], health_post, "like").status_code == reaction_status
    assert comment(client, auth["mary"], health_post, "hi").status_code == comment_status

    post = client.get(f"/posts/{health_post}", headers=auth["mary"]).json()
    assert post["status"] == post_status

@pytest.mark.parametrize(
    "offset, is_live",
    [(-1, True), (0, False), (1, False)],
    ids=["one-second-before", "exactly-at-expiry", "one-second-after"],
)
def test_status_filters_at_the_boundary(client, auth, clock, health_post, offset, is_live):
    clock.advance(seconds=EXPIRY_SECONDS + offset)

    live = [p["id"] for p in client.get("/posts?status=Live", headers=auth["olga"]).json()]
    expired = [p["id"] for p in client.get("/posts?status=Expired", headers=auth["olga"]).json()]

    assert (health_post in live) is is_live
    assert (health_post in expired) is (not is_live)

@pytest.mark.parametrize(
    "offset, expected_count",
    [(-1, 1), (0, 0), (1, 0)],
    ids=["one-second-before", "exactly-at-expiry", "one-second-after"],
)
def test_most_active_excludes_posts_from_the_moment_they_expire(
    client, auth, clock, health_post, offset, expected_count
):
    clock.advance(seconds=EXPIRY_SECONDS + offset)

    response = client.get("/topics/Health/most-active", headers=auth["olga"])

    assert response.status_code == 200
    assert len(response.json()) == expected_count

def test_author_reacting_to_own_expired_post_gets_409_not_403(client, auth, clock, health_post):
    clock.advance(hours=2)
    response = react(client, auth["nestor"], health_post, "like")
    assert response.status_code == 409

def test_repeated_reaction_on_expired_post_is_rejected_and_counts_stay(
    client, auth, clock, health_post
):
    react(client, auth["mary"], health_post, "like")
    clock.advance(hours=2)

    repeat = react(client, auth["mary"], health_post, "like")
    assert repeat.status_code == 409

    post = client.get(f"/posts/{health_post}", headers=auth["mary"]).json()
    assert post["likes"] == 1
