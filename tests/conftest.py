import os
import tempfile
from tests.helpers import auth_header, login, make_post, react, register

os.environ["JWT_SECRET"] = "test-secret-not-for-real-use-0123456789"
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/import_only.db"

import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from tests.helpers import auth_header, login, register


from piazza_app.database import Base, get_db
from piazza_app.main import app

@pytest.fixture
def engine(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path}/test.db",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()

@pytest.fixture
def client(engine):
    TestSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

class FakeClock:
    def __init__(self):
        self.now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)

    def advance(self, **kwargs):
        self.now += timedelta(**kwargs)

@pytest.fixture
def clock(monkeypatch):
    fake = FakeClock()
    monkeypatch.setattr("piazza_app.routers.posts.utc_now", lambda: fake.now)
    monkeypatch.setattr("piazza_app.routers.topics.utc_now", lambda: fake.now)
    return fake


@pytest.fixture
def auth(client):
    headers = {}
    for name in ["olga", "nick", "mary", "nestor"]:
        register(client, name)
        token = login(client, name).json()["access_token"]
        headers[name] = auth_header(token)
    return headers


@pytest.fixture
def tech_posts(client, auth, clock):
    ids = {}
    for name in ["olga", "nick", "mary"]:
        response = make_post(client, auth[name], clock, title=f"{name} post", hours=24)
        ids[name] = response.json()["id"]
    return ids

@pytest.fixture
def reacted_posts(client, auth, tech_posts):
    react(client, auth["nick"], tech_posts["mary"], "like")
    react(client, auth["olga"], tech_posts["mary"], "like")
    react(client, auth["nestor"], tech_posts["nick"], "like")
    react(client, auth["nestor"], tech_posts["mary"], "dislike")
    return tech_posts


@pytest.fixture
def health_post(client, auth, clock):
    response = make_post(
        client, auth["nestor"], clock, title="Health post", topics=["Health"], hours=1
    )
    return response.json()["id"]

@pytest.fixture
def db_session(engine):
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = session_factory()
    yield session
    session.close()
