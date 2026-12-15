def test_cart_empty(client, buyer_headers):
    r = client.get("/cart", headers=buyer_headers)
    assert r.status_code == 200
    assert r.json() == {"items": [], "total": 0.0}


def test_add_and_total(client, buyer_headers, sample_product):
    r = client.post(
        "/cart/items",
        headers=buyer_headers,
        json={"product_id": sample_product["id"], "quantity": 2},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["total"] == 100.0
    assert body["items"][0]["quantity"] == 2


def test_add_exceeds_stock(client, buyer_headers, sample_product):
    r = client.post(
        "/cart/items",
        headers=buyer_headers,
        json={"product_id": sample_product["id"], "quantity": 999},
    )
    assert r.status_code == 400


def test_add_unknown_product(client, buyer_headers):
    r = client.post(
        "/cart/items", headers=buyer_headers, json={"product_id": 9999, "quantity": 1}
    )
    assert r.status_code == 404


def test_increment_quantity(client, buyer_headers, sample_product):
    client.post(
        "/cart/items",
        headers=buyer_headers,
        json={"product_id": sample_product["id"], "quantity": 1},
    )
    r = client.post(
        "/cart/items",
        headers=buyer_headers,
        json={"product_id": sample_product["id"], "quantity": 2},
    )
    assert r.json()["items"][0]["quantity"] == 3


def test_remove_item(client, buyer_headers, sample_product):
    client.post(
        "/cart/items",
        headers=buyer_headers,
        json={"product_id": sample_product["id"], "quantity": 1},
    )
    r = client.delete(f"/cart/items/{sample_product['id']}", headers=buyer_headers)
    assert r.status_code == 200
    assert r.json()["items"] == []


def test_clear_cart(client, buyer_headers, sample_product):
    client.post(
        "/cart/items",
        headers=buyer_headers,
        json={"product_id": sample_product["id"], "quantity": 1},
    )
    assert client.delete("/cart", headers=buyer_headers).status_code == 204
    assert client.get("/cart", headers=buyer_headers).json()["items"] == []


def test_cart_requires_auth(client):
    assert client.get("/cart").status_code == 401
