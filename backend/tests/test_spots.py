"""Tests for the /api/spots endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.db import get_db
from backend.main import app
from backend.models.spot import Spot


class FakeResult:
    """Minimal async execution result returning preset spots."""

    def __init__(self, spots: list[Spot]):
        self._spots = spots

    def scalars(self) -> "FakeResult":
        return self

    def all(self) -> list[Spot]:
        return self._spots


class FakeSession:
    """Lightweight async session yielding canned data."""

    def __init__(self, spots: list[Spot]):
        self._spots = spots

    async def execute(self, _statement) -> FakeResult:  # pragma: no cover - thin wrapper
        return FakeResult(self._spots)


def override_get_db():
    """Override that yields a fake async session."""

    spots = [
        Spot(
            id=1,
            name="テストスポット",
            category_main="テストカテゴリ",
            city="名古屋市",
            price_level=2,
        )
    ]

    fake_session = FakeSession(spots)

    async def _generator():
        yield fake_session

    return _generator()


def test_get_spots_returns_json_response():
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    response = client.get("/api/spots")

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, list)
    assert payload
    assert payload[0]["name"] == "テストスポット"

    app.dependency_overrides.pop(get_db, None)
