from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from piazza_app.database import Base, get_db
from piazza_app.main import app
from tests.helpers import auth_header, comment, login, make_post, react, register

def open_app(db_file):
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app), engine

def close_app(client, engine):
    client.close()
    app.dependency_overrides.clear()
    engine.dispose()

def test_data_survives_closing_and_reopening_the_application(tmp_path, clock):
    db_file = tmp_path / "persistence.db"

    # First run: create data
    client, engine = open_app(db_file)
    register(client, "olga")
    register(client, "nick")
    olga = auth_header(login(client, "olga").json()["access_token"])
    nick = auth_header(login(client, "nick").json()["access_token"])
    post_id = make_post(client, olga, clock, title="Survives restart").json()["id"]
    react(client, nick, post_id, "like")
    comment(client, nick, post_id, "still here")
    close_app(client, engine)

    assert db_file.exists()

    # Second run: reopen the same file with a brand-new engine and client
    client, engine = open_app(db_file)
    try:
        relogin = login(client, "olga")
        assert relogin.status_code == 200

        post = client.get(f"/posts/{post_id}", headers=auth_header(relogin.json()["access_token"])).json()
        assert post["title"] == "Survives restart"
        assert post["likes"] == 1
        assert [c["body"] for c in post["comments"]] == ["still here"]

        assert register(client, "olga").status_code == 409
        assert client.get("/posts", headers=nick).status_code == 200
    finally:
        close_app(client, engine)
