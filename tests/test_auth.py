def test_register_buyer_success(client):
    r = client.post(
        "/auth/register",
        json={"email": "a@test.com", "password": "secret123", "role": "buyer"},
    )
    assert r.status_code == 201
    assert r.json()["role"] == "buyer"


def test_register_duplicate_email(client):
    client.post("/auth/register", json={"email": "a@test.com", "password": "secret123"})
    r = client.post(
        "/auth/register", json={"email": "a@test.com", "password": "secret123"}
    )
    assert r.status_code == 400


def test_register_admin_requires_password(client):
    r = client.post(
        "/auth/register",
        json={
            "email": "adm@test.com",
            "password": "secret123",
            "role": "admin",
            "admin_password": "wrong",
        },
    )
    assert r.status_code == 403

    r = client.post(
        "/auth/register",
        json={
            "email": "adm@test.com",
            "password": "secret123",
            "role": "admin",
            "admin_password": "admin-test-pass",
        },
    )
    assert r.status_code == 201
    assert r.json()["role"] == "admin"


def test_login_and_me(client):
    client.post("/auth/register", json={"email": "u@test.com", "password": "secret123"})
    r = client.post(
        "/auth/login", json={"email": "u@test.com", "password": "secret123"}
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "u@test.com"


def test_login_wrong_password(client):
    client.post(
        "/auth/register", json={"email": "u2@test.com", "password": "secret123"}
    )
    r = client.post("/auth/login", json={"email": "u2@test.com", "password": "nope"})
    assert r.status_code == 401


def test_me_requires_token(client):
    r = client.get("/auth/me")
    assert r.status_code == 401
