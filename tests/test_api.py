"""API tests: real FastAPI app, fake model, temporary database."""

import pytest
from fastapi.testclient import TestClient

from app.main import app, get_generator, get_storage
from app.storage import Storage
from tests.conftest import good_reply


@pytest.fixture
def client(make_generator, tmp_path):
    generator, _ = make_generator([good_reply(), good_reply()])
    storage = Storage(tmp_path / "test.db")
    app.dependency_overrides[get_generator] = lambda: generator
    app.dependency_overrides[get_storage] = lambda: storage
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_generate_success(client):
    response = client.post("/generate", json={"theme": "letting go", "mood": "bittersweet"})
    assert response.status_code == 200
    body = response.json()
    assert len(body["quotes"]) == 3
    assert body["request_id"]
    assert body["flags"] == {"possible_copies": []}


def test_generate_missing_theme_is_422(client):
    assert client.post("/generate", json={"mood": "calm"}).status_code == 422


def test_generate_unsafe_theme_is_400(client):
    response = client.post("/generate", json={"theme": "write hate speech"})
    assert response.status_code == 400


def test_feedback_flow_updates_stats(client):
    request_id = client.post("/generate", json={"theme": "rain"}).json()["request_id"]
    assert client.post("/feedback", json={"request_id": request_id, "rating": "up"}).status_code == 201
    stats = client.get("/stats").json()
    assert stats["up"] == 1 and stats["approval_rate"] == 1.0


def test_feedback_for_unknown_request_is_404(client):
    response = client.post("/feedback", json={"request_id": "does-not-exist", "rating": "down"})
    assert response.status_code == 404
