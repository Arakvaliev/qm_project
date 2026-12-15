import os
import sys

# гарантируем, что настройки прочитают "тестовое" окружение
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("ADMIN_REGISTRATION_PASSWORD", "admin-test-pass")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture(scope="function")
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(
        bind=engine, autoflush=False, autocommit=False, future=True
    )
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------- helpers ----------
def _register(client, email, password="secret123", role="buyer", admin_password=None):  # noqa: S107
    body = {"email": email, "password": password, "role": role}
    if admin_password is not None:
        body["admin_password"] = admin_password
    return client.post("/auth/register", json=body)


def _login(client, email, password="secret123"):  # noqa: S107
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


@pytest.fixture
def admin_headers(client):
    _register(client, "admin@test.com", role="admin", admin_password="admin-test-pass")  # noqa: S106
    token = _login(client, "admin@test.com")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def buyer_headers(client):
    _register(client, "buyer@test.com")
    token = _login(client, "buyer@test.com")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_product(client, admin_headers):
    r = client.post(
        "/products",
        headers=admin_headers,
        json={
            "name": "Футбольный мяч",
            "description": "Классика",
            "price": 50.0,
            "stock": 10,
            "manufacturer": "Adidas",
        },
    )
    assert r.status_code == 201, r.text
    return r.json()
