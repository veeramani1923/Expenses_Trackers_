from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from services import cache, expense_service


@pytest.fixture
def client(monkeypatch):
    # tests la real Redis use panna koodaadhu
    monkeypatch.setattr(cache, "get_status_cache", lambda user_id, month: None)
    monkeypatch.setattr(cache, "set_status_cache", lambda user_id, month, result: None)
    monkeypatch.setattr(cache, "clear_status_cache", lambda user_id: None)
    # real email task queue aaga koodaadhu
    monkeypatch.setattr(expense_service, "send_budget_email", MagicMock())

    # memory-la mattum irukkura test database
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