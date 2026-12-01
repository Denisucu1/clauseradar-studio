"""Automated tests for LEGO Brick 1: Database models, Health check, Bcrypt & JWT Auth."""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Point tests at an isolated temporary SQLite database before importing the app
TEST_DB_PATH = Path(__file__).resolve().parent / "test_brick1.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def teardown_module():
    engine.dispose()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


def test_health_endpoint():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "ok"
        assert body["database_mode"] == "sqlite-local"


def test_register_login_and_me_flow():
    with TestClient(app) as client:
        # 1. Register a brand-new user
        reg = client.post(
            "/api/auth/register",
            json={
                "email": "Denis@Example.com",
                "full_name": "Denis Developer",
                "password": "StrongPassword123!",
            },
        )
        assert reg.status_code == 201
        data = reg.json()
        assert data["user"]["email"] == "denis@example.com"
        token = data["access_token"]
        assert len(token) > 20

        # 2. Duplicate registration must be rejected with 409 Conflict
        dup = client.post(
            "/api/auth/register",
            json={
                "email": "denis@example.com",
                "full_name": "Denis Clone",
                "password": "StrongPassword123!",
            },
        )
        assert dup.status_code == 409

        # 3. Wrong password must fail with 401 Unauthorized
        bad_login = client.post(
            "/api/auth/login",
            json={"email": "denis@example.com", "password": "WrongPassword"},
        )
        assert bad_login.status_code == 401

        # 4. Correct login returns a fresh JWT badge
        ok_login = client.post(
            "/api/auth/login",
            json={"email": "denis@example.com", "password": "StrongPassword123!"},
        )
        assert ok_login.status_code == 200

        # 5. Calling /api/auth/me with the JWT badge returns our profile
        me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["full_name"] == "Denis Developer"
