def test_public_list_products(client, sample_product):
    r = client.get("/products")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_get_product(client, sample_product):
    r = client.get(f"/products/{sample_product['id']}")
    assert r.status_code == 200
    assert r.json()["name"] == "Футбольный мяч"


def test_get_product_404(client):
    assert client.get("/products/9999").status_code == 404


def test_create_product_requires_admin(client, buyer_headers):
    r = client.post(
        "/products", headers=buyer_headers, json={"name": "x", "price": 1.0, "stock": 1}
    )
    assert r.status_code == 403


def test_create_product_admin(client, admin_headers):
    r = client.post(
        "/products",
        headers=admin_headers,
        json={"name": "Гантели", "price": 20.0, "stock": 5},
    )
    assert r.status_code == 201
    assert r.json()["stock"] == 5


def test_update_product(client, admin_headers, sample_product):
    r = client.patch(
        f"/products/{sample_product['id']}", headers=admin_headers, json={"price": 99.9}
    )
    assert r.status_code == 200
    assert r.json()["price"] == 99.9


def test_delete_product(client, admin_headers, sample_product):
    r = client.delete(f"/products/{sample_product['id']}", headers=admin_headers)
    assert r.status_code == 204
    assert client.get(f"/products/{sample_product['id']}").status_code == 404


def test_categories_crud(client, admin_headers, sample_product):
    r = client.post("/categories", headers=admin_headers, json={"name": "Мячи"})
    assert r.status_code == 201
    cat = r.json()

    # дубликат
    assert (
        client.post(
            "/categories", headers=admin_headers, json={"name": "Мячи"}
        ).status_code
        == 400
    )

    # привязать продукт
    upd = client.patch(
        f"/products/{sample_product['id']}",
        headers=admin_headers,
        json={"category_id": cat["id"]},
    )
    assert upd.status_code == 200

    lst = client.get("/categories").json()
    assert any(c["id"] == cat["id"] for c in lst)

    # удалить категорию — продукт должен остаться без категории
    assert (
        client.delete(f"/categories/{cat['id']}", headers=admin_headers).status_code
        == 204
    )
    p = client.get(f"/products/{sample_product['id']}").json()
    assert p["category_id"] is None
