from tests.conftest import auth_headers


def _create_product(client, headers, **overrides):
    payload = {
        "sku": "GLV-001",
        "name": "Nitrile gloves",
        "category": "PPE",
        "unit": "box",
        "unit_cost_cents": 1250,
        "reorder_level": 10,
        "expiry_tracked": False,
    }
    payload.update(overrides)
    response = client.post("/api/products", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def _create_warehouse(client, headers, code="NBO-1"):
    response = client.post(
        "/api/warehouses",
        json={"code": code, "name": "Nairobi Main", "location": "Nairobi, Kenya"},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def _movement(product_id, warehouse_id, movement_type, quantity, **extra):
    return {
        "product_id": product_id,
        "warehouse_id": warehouse_id,
        "movement_type": movement_type,
        "quantity": quantity,
        **extra,
    }


def _setup(client):
    headers = auth_headers(client, "admin")
    product = _create_product(client, headers)
    warehouse = _create_warehouse(client, headers)
    return headers, product["id"], warehouse["id"]


def test_duplicate_sku_is_rejected(client):
    headers = auth_headers(client, "admin")
    _create_product(client, headers)
    response = client.post(
        "/api/products",
        json={"sku": "GLV-001", "name": "Dup", "category": "PPE", "unit": "box", "unit_cost_cents": 1},
        headers=headers,
    )
    assert response.status_code == 409


def test_receipt_increases_balance(client):
    headers, product_id, warehouse_id = _setup(client)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "receipt", 100, reference="PO-1"),
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json()["quantity"] == 100

    balances = client.get(f"/api/inventory/balances?product_id={product_id}", headers=headers).json()
    assert balances[0]["quantity_on_hand"] == 100


def test_issue_beyond_stock_is_rejected_and_balance_unchanged(client):
    headers, product_id, warehouse_id = _setup(client)
    client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "receipt", 5),
        headers=headers,
    )
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "issue", 10),
        headers=headers,
    )
    assert response.status_code == 409
    assert "Insufficient stock" in response.json()["detail"]

    balances = client.get(f"/api/inventory/balances?product_id={product_id}", headers=headers).json()
    assert balances[0]["quantity_on_hand"] == 5


def test_issue_reduces_balance(client):
    headers, product_id, warehouse_id = _setup(client)
    client.post("/api/inventory/movements", json=_movement(product_id, warehouse_id, "receipt", 20), headers=headers)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "issue", 7, reference="REQ-9"),
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json()["quantity"] == -7
    balances = client.get(f"/api/inventory/balances?product_id={product_id}", headers=headers).json()
    assert balances[0]["quantity_on_hand"] == 13


def test_negative_quantity_on_receipt_is_rejected_by_schema(client):
    headers, product_id, warehouse_id = _setup(client)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "receipt", -5),
        headers=headers,
    )
    assert response.status_code == 422


def test_zero_quantity_is_rejected(client):
    headers, product_id, warehouse_id = _setup(client)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "adjustment", 0),
        headers=headers,
    )
    assert response.status_code == 422


def test_expiry_tracked_receipt_requires_expiry_date(client):
    headers = auth_headers(client, "admin")
    product = _create_product(client, headers, sku="VAC-01", expiry_tracked=True)
    warehouse = _create_warehouse(client, headers)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product["id"], warehouse["id"], "receipt", 10),
        headers=headers,
    )
    assert response.status_code == 409
    assert "expiry_date" in response.json()["detail"]


def test_movement_to_unknown_product_returns_404(client):
    headers = auth_headers(client, "admin")
    warehouse = _create_warehouse(client, headers)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(9999, warehouse["id"], "receipt", 1),
        headers=headers,
    )
    assert response.status_code == 404


def test_viewer_cannot_record_movement(client):
    headers, product_id, warehouse_id = _setup(client)
    response = client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "receipt", 1),
        headers=auth_headers(client, "viewer"),
    )
    assert response.status_code == 403


def test_movement_writes_audit_entry(client):
    headers, product_id, warehouse_id = _setup(client)
    client.post(
        "/api/inventory/movements",
        json=_movement(product_id, warehouse_id, "receipt", 3, reference="PO-7"),
        headers=headers,
    )
    logs = client.get("/api/audit-logs?limit=10", headers=headers).json()
    actions = [log["action"] for log in logs]
    assert "inventory.receipt" in actions
    receipt_log = next(log for log in logs if log["action"] == "inventory.receipt")
    assert receipt_log["details"]["reference"] == "PO-7"
    assert receipt_log["details"]["new_balance"] == 3


def test_reconciliation_is_clean_after_normal_operations(client):
    headers, product_id, warehouse_id = _setup(client)
    client.post("/api/inventory/movements", json=_movement(product_id, warehouse_id, "receipt", 50), headers=headers)
    client.post("/api/inventory/movements", json=_movement(product_id, warehouse_id, "issue", 15), headers=headers)
    client.post("/api/inventory/movements", json=_movement(product_id, warehouse_id, "adjustment", -2), headers=headers)
    response = client.get("/api/inventory/reconcile", headers=headers)
    assert response.status_code == 200
    assert response.json() == []


def test_low_stock_flags_products_at_or_below_reorder_level(client):
    headers, product_id, warehouse_id = _setup(client)  # reorder_level = 10
    client.post("/api/inventory/movements", json=_movement(product_id, warehouse_id, "receipt", 4), headers=headers)
    response = client.get("/api/inventory/low-stock", headers=headers)
    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0]["sku"] == "GLV-001"
    assert items[0]["on_hand"] == 4


def test_viewer_can_read_but_not_audit_logs(client):
    headers = auth_headers(client, "viewer")
    assert client.get("/api/inventory/low-stock", headers=headers).status_code == 200
    assert client.get("/api/audit-logs", headers=headers).status_code == 403
