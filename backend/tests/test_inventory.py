
from tests.conftest import auth_headers


def create_product(client, headers, sku):
    response = client.post(
        "/api/products",
        headers=headers,
        json={
            "sku": sku,
            "name": "Medical Examination Gloves",
            "category": "Medical Supplies",
            "unit": "box",
            "unit_cost_cents": 500,
            "reorder_level": 10,
            "expiry_tracked": False,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_warehouse(client, headers, code):
    response = client.post(
        "/api/warehouses",
        headers=headers,
        json={
            "code": code,
            "name": "Demo Warehouse",
            "location": "Nairobi",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_demo_only_sees_its_own_inventory(client):
    admin_headers = auth_headers(client, "admin")
    demo_headers = auth_headers(client, "demo")

    # Administrator creates private records.
    admin_product = create_product(client, admin_headers, "ADMIN-001")
    admin_warehouse = create_warehouse(client, admin_headers, "ADMIN-WH")

    # Demo cannot see administrator's products or warehouses.
    response = client.get("/api/products", headers=demo_headers)
    assert response.status_code == 200
    assert response.json() == []

    response = client.get("/api/warehouses", headers=demo_headers)
    assert response.status_code == 200
    assert response.json() == []

    # Demo creates its own records.
    demo_product = create_product(client, demo_headers, "DEMO-001")
    demo_warehouse = create_warehouse(client, demo_headers, "DEMO-WH")

    response = client.get("/api/products", headers=demo_headers)
    assert response.status_code == 200
    assert [p["id"] for p in response.json()] == [demo_product["id"]]

    response = client.get("/api/warehouses", headers=demo_headers)
    assert response.status_code == 200
    assert [w["id"] for w in response.json()] == [demo_warehouse["id"]]

    # Demo records a receipt into its own warehouse.
    response = client.post(
        "/api/inventory/movements",
        headers=demo_headers,
        json={
            "product_id": demo_product["id"],
            "warehouse_id": demo_warehouse["id"],
            "movement_type": "receipt",
            "quantity": 15,
            "reference": "DEMO-RECEIPT-001",
        },
    )
    assert response.status_code == 201, response.text

    response = client.get("/api/inventory/balances", headers=demo_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["quantity_on_hand"] == 15

    # Demo cannot record stock against administrator-owned records.
    response = client.post(
        "/api/inventory/movements",
        headers=demo_headers,
        json={
            "product_id": admin_product["id"],
            "warehouse_id": admin_warehouse["id"],
            "movement_type": "receipt",
            "quantity": 1,
            "reference": "UNAUTHORIZED-TEST",
        },
    )
    assert response.status_code == 404

    # Administrator can still see administrator records.
    response = client.get("/api/products", headers=admin_headers)
    assert response.status_code == 200
    assert any(p["id"] == admin_product["id"] for p in response.json())


def test_demo_cannot_access_admin_inventory_balances(client):
    admin_headers = auth_headers(client, "admin")
    demo_headers = auth_headers(client, "demo")

    admin_product = create_product(client, admin_headers, "ADMIN-002")
    admin_warehouse = create_warehouse(client, admin_headers, "ADMIN-WH2")

    # Admin receives stock.
    response = client.post(
        "/api/inventory/movements",
        headers=admin_headers,
        json={
            "product_id": admin_product["id"],
            "warehouse_id": admin_warehouse["id"],
            "movement_type": "receipt",
            "quantity": 20,
            "reference": "ADMIN-RECEIPT-001",
        },
    )
    assert response.status_code == 201, response.text

    # Demo cannot see that stock, even when querying its product ID.
    response = client.get(
        f"/api/inventory/balances?product_id={admin_product['id']}",
        headers=demo_headers,
    )
    assert response.status_code == 200
    assert response.json() == []
