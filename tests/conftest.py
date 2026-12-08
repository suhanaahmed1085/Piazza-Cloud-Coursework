import os
import tempfile

os.environ["JWT_SECRET"] = "test-secret-not-for-real-use"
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