from fastapi.testclient import TestClient

from backend import ratelimit
from backend.app import app

client = TestClient(app)


def test_eleventh_recipe_request_is_blocked(monkeypatch):
    ratelimit.reset()
    monkeypatch.setattr(ratelimit, "LIMIT", 10)
    monkeypatch.setattr("backend.app.synthesize", lambda text: b"ID3" + text.encode())
    for _ in range(10):
        response = client.post("/speak", json={"text": "Namaste"})
        assert response.status_code != 429
    blocked = client.post("/speak", json={"text": "Namaste"})
    assert blocked.status_code == 429
    assert "10 AWS requests a day for everyone" in blocked.json()["detail"]
    progress = client.get("/jobs/20261219-084600-abcdef")
    assert progress.status_code != 429
    status = client.get("/limit")
    assert status.status_code == 200
    assert status.json()["remaining"] == 0
    ratelimit.reset()
    monkeypatch.setattr(ratelimit, "LIMIT", 0)
