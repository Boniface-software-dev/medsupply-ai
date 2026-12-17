from tests.conftest import PASSWORD, auth_headers, email_for


def test_login_returns_bearer_token(client):
    response = client.post(
        "/api/auth/login", data={"username": email_for("admin"), "password": PASSWORD}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_wrong_password_is_rejected_with_generic_message(client):
    response = client.post(
        "/api/auth/login", data={"username": email_for("admin"), "password": "wrong"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_unknown_email_gets_same_response_as_wrong_password(client):
    response = client.post(
        "/api/auth/login", data={"username": "nobody@medsupply.test", "password": "x"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_protected_endpoint_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_returns_current_user_with_role_from_database(client):
    response = client.get("/api/auth/me", headers=auth_headers(client, "procurement_officer"))
    assert response.status_code == 200
    assert response.json()["role"] == "procurement_officer"


def test_tampered_token_is_rejected(client):
    headers = auth_headers(client, "admin")
    tampered = headers["Authorization"][:-2] + "xx"
    response = client.get("/api/auth/me", headers={"Authorization": tampered})
    assert response.status_code == 401


def test_viewer_cannot_create_product(client):
    payload = {
        "sku": "GLV-001",
        "name": "Nitrile gloves",
        "category": "PPE",
        "unit": "box",
        "unit_cost_cents": 1250,
    }
    response = client.post("/api/products", json=payload, headers=auth_headers(client, "viewer"))
    assert response.status_code == 403
