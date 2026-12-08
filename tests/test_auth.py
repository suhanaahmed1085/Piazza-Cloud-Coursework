from tests.helpers import register

def test_register_returns_201_and_public_details(client):
    response = register(client, "olga")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "olga@example.com"
    assert "hashed_password" not in body
    assert "password" not in body
