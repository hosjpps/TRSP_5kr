import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.room_manager import manager
from app.storage import storage


@pytest.fixture(autouse=True)
def clean_state():
    storage.clear()
    manager._rooms.clear()
    yield
    storage.clear()
    manager._rooms.clear()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def auth(user_id: int, role: str | None = None) -> dict:
    headers = {"X-User-Id": str(user_id)}
    if role is not None:
        headers["X-User-Role"] = role
    return headers
