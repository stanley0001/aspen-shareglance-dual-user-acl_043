from typing import Callable, Dict

import pytest
from fastapi.testclient import TestClient

from shareglance.main import app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


def _login(client: TestClient, username: str, password: str) -> str:
    r = client.post("/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["token"]


@pytest.fixture()
def alice_token(client: TestClient) -> str:
    return _login(client, "alice", "alice123")


@pytest.fixture()
def bob_token(client: TestClient) -> str:
    return _login(client, "bob", "bob123")


@pytest.fixture()
def carol_token(client: TestClient) -> str:
    return _login(client, "carol", "carol123")


@pytest.fixture()
def auth_header() -> Callable[[str], Dict[str, str]]:
    def make(token: str) -> Dict[str, str]:
        return {"Authorization": f"Bearer {token}"}

    return make
