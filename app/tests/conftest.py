"""Shared fixtures: an in-process API client and helpers to read result tables."""
import sys
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
DATA = Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from server import app
    return TestClient(app)


@pytest.fixture(scope="session")
def analyze(client):
    """POST a module request and return the JSON result (asserting HTTP 200)."""
    def _call(mid, **fields):
        r = client.post(f"/api/analyze/{mid}", json={"fields": {k: str(v) for k, v in fields.items()}})
        assert r.status_code == 200, f"{mid}: HTTP {r.status_code} {r.text[:300]}"
        return r.json()
    return _call
