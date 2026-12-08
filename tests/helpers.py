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
