from datetime import timedelta, timezone

PASSWORD = "example-test-password"

def register(client, name):
    return client.post(
        "/auth/register",
        json={"email": f"{name}@example.com", "password": PASSWORD},
    )

def login(client, name):
    return client.post(
        "/auth/login",
        json={"email": f"{name}@example.com", "password": PASSWORD},
    )

def auth_header(token):
    return {"Authorization": f"Bearer {token}"}

def make_post(client, headers, clock, title="A title", topics=None, hours=1):
    expires_at = (clock.now + timedelta(hours=hours)).replace(tzinfo=timezone.utc).isoformat()
    return client.post(
        "/posts",
        headers=headers,
        json={
            "title": title,
            "body": "Some body text",
            "topics": topics or ["Tech"],
            "expires_at": expires_at,
        },
    )

def react(client, headers, post_id, value):
    return client.put(
        f"/posts/{post_id}/reaction",
        headers=headers,
        json={"value": value},
    )

def comment(client, headers, post_id, body):
    return client.post(
        f"/posts/{post_id}/comments",
        headers=headers,
        json={"body": body},
    )
