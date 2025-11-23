import random
import string
import pytest
import requests

BASE_URL = "https://qa-internship.avito.com"


def random_seller_id() -> int:
    return random.randint(111111, 999999)


def random_name(prefix: str = "Test") -> str:
    tail = "".join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"{prefix}-{tail}"


def create_item(seller_id: int = None,
                name: str = None,
                price: int = None,
                statistics: dict | None = None):
    if seller_id is None:
        seller_id = random_seller_id()
    if name is None:
        name = random_name()
    if price is None:
        price = random.randint(100, 10_000)
    if statistics is None:
        statistics = {"likes": 0, "viewCount": 0, "contacts": 0}

    payload = {
        "sellerID": seller_id,
        "name": name,
        "price": price,
        "statistics": statistics,
    }

    response = requests.post(f"{BASE_URL}/api/1/item", json=payload)
    return response, payload

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_create_item_success():
    response, payload = create_item()

    assert response.status_code == 200
    body = response.json()
    assert "id" in body
    assert "sellerId" in body
    assert "name" in body
    assert "price" in body
    assert "statistics" in body
    assert "createdAt" in body

    assert body["sellerId"] == payload["sellerID"]
    assert body["name"] == payload["name"]
    assert body["price"] == payload["price"]
    assert isinstance(body["statistics"], dict)

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_create_multiple_items_for_one_seller():
    seller_id = random_seller_id()

    resp1, payload1 = create_item(seller_id=seller_id, name=random_name("Item1"))
    resp2, payload2 = create_item(seller_id=seller_id, name=random_name("Item2"))

    assert resp1.status_code == 200
    assert resp2.status_code == 200

    body1 = resp1.json()
    body2 = resp2.json()

    assert body1["sellerId"] == seller_id
    assert body2["sellerId"] == seller_id
    assert body1["id"] != body2["id"]
    assert body1["name"] != body2["name"] or body1["price"] != body2["price"]


def test_create_item_without_name():
    seller_id = random_seller_id()
    price = random.randint(100, 10_000)
    statistics = {"likes": 0, "viewCount": 0, "contacts": 0}

    payload = {
        "sellerID": seller_id,
        "price": price,
        "statistics": statistics,
    }

    response = requests.post(f"{BASE_URL}/api/1/item", json=payload)

    assert 400 <= response.status_code < 500


def test_create_item_invalid_price_type():
    seller_id = random_seller_id()
    statistics = {"likes": 0, "viewCount": 0, "contacts": 0}

    payload = {
        "sellerID": seller_id,
        "name": random_name(),
        "price": "10000",
        "statistics": statistics,
    }

    response = requests.post(f"{BASE_URL}/api/1/item", json=payload)

    assert response.status_code == 400


def test_create_item_without_statistics():
    seller_id = random_seller_id()
    payload = {
        "sellerID": seller_id,
        "name": random_name(),
        "price": random.randint(100, 10_000),
    }

    response = requests.post(f"{BASE_URL}/api/1/item", json=payload)

    assert response.status_code in (200, 400)

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_get_item_by_id_success():
    response_create, payload = create_item()
    assert response_create.status_code == 200
    created = response_create.json()
    item_id = created["id"]

    response = requests.get(f"{BASE_URL}/api/1/item/{item_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == item_id
    assert body["sellerId"] == payload["sellerID"]
    assert body["name"] == payload["name"]
    assert body["price"] == payload["price"]

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_get_item_by_id_not_found():
    fake_id = 999_999_999_999

    response = requests.get(f"{BASE_URL}/api/1/item/{fake_id}")

    assert response.status_code == 404


def test_get_item_by_id_invalid_format():
    response = requests.get(f"{BASE_URL}/api/1/item/abc")

    assert response.status_code == 400

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_get_items_by_seller_success():
    seller_id = random_seller_id()

    create_item(seller_id=seller_id)
    create_item(seller_id=seller_id)

    response = requests.get(f"{BASE_URL}/api/1/{seller_id}/item")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) >= 2
    for item in body:
        assert item["sellerId"] == seller_id


def test_get_items_by_seller_empty_list():
    seller_id = random_seller_id()

    response = requests.get(f"{BASE_URL}/api/1/{seller_id}/item")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) == 0


def test_get_items_by_seller_only_his():
    seller_x = random_seller_id()
    seller_y = random_seller_id()

    create_item(seller_id=seller_x)
    create_item(seller_id=seller_y)

    response = requests.get(f"{BASE_URL}/api/1/{seller_x}/item")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    for item in body:
        assert item["sellerId"] == seller_x


def test_get_items_by_seller_invalid_format():
    response = requests.get(f"{BASE_URL}/api/1/abc/item")

    assert response.status_code == 400

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_get_statistics_success():
    response_create, payload = create_item()
    assert response_create.status_code == 200
    created = response_create.json()
    item_id = created["id"]

    response = requests.get(f"{BASE_URL}/api/1/statistic/{item_id}")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) >= 1
    stat = body[0]
    assert isinstance(stat.get("likes"), int)
    assert isinstance(stat.get("viewCount"), int)
    assert isinstance(stat.get("contacts"), int)

@pytest.mark.xfail(reason="Известный дефект API, описан в BUGS.md")
def test_get_statistics_not_found():
    fake_id = 999_999_999_999

    response = requests.get(f"{BASE_URL}/api/1/statistic/{fake_id}")

    assert response.status_code == 404


def test_get_statistics_invalid_id_format():
    response = requests.get(f"{BASE_URL}/api/1/statistic/abc")

    assert response.status_code == 400
