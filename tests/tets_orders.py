from datetime import datetime, timedelta


def _add_to_cart(client, headers, product_id, qty=1):
    r = client.post("/cart/items", headers=headers,
                    json={"product_id": product_id, "quantity": qty})
    assert r.status_code == 201, r.text


def test_create_order_empty_cart(client, buyer_headers):
    r = client.post("/orders", headers=buyer_headers, json={"address": "Москва, Ленина 1"})
    assert r.status_code == 400


def test_create_order_success(client, buyer_headers, sample_product):
    _add_to_cart(client, buyer_headers, sample_product["id"], 2)
    r = client.post("/orders", headers=buyer_headers, json={"address": "Москва, Ленина 1"})
    assert r.status_code == 201
    order = r.json()
    assert order["status"] == "draft"
    assert order["total"] == 100.0
    assert order["delivery_date"] is None
    assert len(order["items"]) == 1

    # корзина очищена
    assert client.get("/cart", headers=buyer_headers).json()["items"] == []

    # остатки уменьшились
    prod = client.get(f"/products/{sample_product['id']}").json()
    assert prod["stock"] == 8


def test_order_not_accessible_to_other_user(client, buyer_headers, sample_product):
    _add_to_cart(client, buyer_headers, sample_product["id"], 1)
    order = client.post("/orders", headers=buyer_headers,
                        json={"address": "addr"}).json()

    # второй покупатель
    client.post("/auth/register", json={"email": "other@test.com", "password": "secret123"})
    t2 = client.post("/auth/login", json={"email": "other@test.com",
                                          "password": "secret123"}).json()["access_token"]
    r = client.get(f"/orders/{order['id']}", headers={"Authorization": f"Bearer {t2}"})
    assert r.status_code == 403


def test_admin_confirm_order(client, buyer_headers, admin_headers, sample_product):
    _add_to_cart(client, buyer_headers, sample_product["id"], 1)
    order = client.post("/orders", headers=buyer_headers,
                        json={"address": "addr"}).json()

    delivery = (datetime.utcnow() + timedelta(days=3)).isoformat()
    r = client.post(f"/orders/{order['id']}/confirm",
                    headers=admin_headers, json={"delivery_date": delivery})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "placed"
    assert body["delivery_date"] is not None

    # повторное подтверждение — ошибка
    r2 = client.post(f"/orders/{order['id']}/confirm",
                     headers=admin_headers, json={"delivery_date": delivery})
    assert r2.status_code == 400


def test_confirm_requires_admin(client, buyer_headers, sample_product):
    _add_to_cart(client, buyer_headers, sample_product["id"], 1)
    order = client.post("/orders", headers=buyer_headers,
                        json={"address": "addr"}).json()
    r = client.post(f"/orders/{order['id']}/confirm",
                    headers=buyer_headers,
                    json={"delivery_date": datetime.utcnow().isoformat()})
    assert r.status_code == 403


def test_all_orders_admin(client, buyer_headers, admin_headers, sample_product):
    _add_to_cart(client, buyer_headers, sample_product["id"], 1)
    client.post("/orders", headers=buyer_headers, json={"address": "addr"})
    r = client.get("/orders/admin/all", headers=admin_headers)
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_all_orders_admin_only(client, buyer_headers):
    assert client.get("/orders/admin/all", headers=buyer_headers).status_code == 403