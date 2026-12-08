from tests.helpers import login, register

def test_register_returns_201_and_public_details(client):
    response = register(client, "olga")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "olga@example.com"
    assert "hashed_password" not in body
    assert "password" not in body

def test_tc01_four_users_register_successfully(client):
    for name in ["olga", "nick", "mary", "nestor"]:
        response = register(client, name)
        assert response.status_code == 201

def test_tc02_four_users_log_in_and_receive_tokens(client):
    for name in ["olga", "nick", "mary", "nestor"]:
        register(client, name)
        response = login(client, name)
        assert response.status_code == 200
        body = response.json()
        assert body["token_type"] == "bearer"
        assert body["access_token"]

def test_tc03_request_without_token_is_rejected(client):
    response = client.get("/posts")
    assert response.status_code == 401