from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from services import cache, expense_service


class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value, ex=None):
        self.data[key] = value

    def scan_iter(self, pattern):
        return [k for k in self.data if k.startswith(pattern.rstrip("*"))]

    def delete(self, key):
        self.data.pop(key, None)


@pytest.fixture
def client(monkeypatch):
    # Use an in-memory fake instead of the real Redis
    monkeypatch.setattr(cache, "client", FakeRedis())
    # Do not queue real email tasks
    monkeypatch.setattr(expense_service, "send_budget_email", MagicMock())

    # Test database that lives only in memory
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)

    def test_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = test_db
    yield TestClient(app)
    app.dependency_overrides.clear()