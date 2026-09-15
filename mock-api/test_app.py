import pytest
from fastapi.testclient import TestClient
from app import app, CATALOG, statuses, order_names, usernames
from pydantic import BaseModel
from typing import List
from datetime import datetime

client = TestClient(app)


# --- Модели для валидации ответов ---

class Order(BaseModel):
    id: str
    status: str
    name: str


class User(BaseModel):
    id: str
    username: str


class Product(BaseModel):
    id: int
    name: str
    description: str
    price: float


# --- Тесты эндпоинта /order ---

def test_get_order_status_code():
    """Проверка, что эндпоинт возвращает 200 OK"""
    response = client.get("/order")
    assert response.status_code == 200


def test_get_order_structure():
    """Проверка структуры ответа: наличие всех полей"""
    response = client.get("/order")
    data = response.json()
    assert "id" in data
    assert "status" in data
    assert "name" in data


def test_get_order_types():
    """Проверка типов данных в ответе"""
    response = client.get("/order")
    data = response.json()
    assert isinstance(data["id"], str)
    assert isinstance(data["status"], str)
    assert isinstance(data["name"], str)


def test_get_order_validates_with_pydantic():
    """Проверка, что ответ валидируется моделью Order"""
    response = client.get("/order")
    data = response.json()
    order = Order(**data)  # не должно выбрасывать исключение
    assert order.id is not None
    assert order.status in statuses
    assert order.name in order_names


def test_get_order_uuid_format():
    """Проверка, что id заказа — валидный UUID"""
    import uuid
    response = client.get("/order")
    data = response.json()
    # uuid.UUID() выбросит ValueError, если строка не валидна
    uuid.UUID(data["id"])


# --- Тесты эндпоинта /user ---

def test_get_user_status_code():
    """Проверка, что эндпоинт возвращает 200 OK"""
    response = client.get("/user")
    assert response.status_code == 200


def test_get_user_structure():
    """Проверка структуры ответа: наличие всех полей"""
    response = client.get("/user")
    data = response.json()
    assert "id" in data
    assert "username" in data


def test_get_user_types():
    """Проверка типов данных в ответе"""
    response = client.get("/user")
    data = response.json()
    assert isinstance(data["id"], str)
    assert isinstance(data["username"], str)


def test_get_user_validates_with_pydantic():
    """Проверка, что ответ валидируется моделью User"""
    response = client.get("/user")
    data = response.json()
    user = User(**data)  # не должно выбрасывать исключение
    assert user.id is not None
    assert user.username in usernames


def test_get_user_uuid_format():
    """Проверка, что id пользователя — валидный UUID"""
    import uuid
    response = client.get("/user")
    data = response.json()
    uuid.UUID(data["id"])


# --- Тесты эндпоинта /catalog ---

def test_get_catalog_status_code():
    """Проверка, что эндпоинт возвращает 200 OK"""
    response = client.get("/catalog")
    assert response.status_code == 200


def test_get_catalog_is_list():
    """Проверка, что ответ — список"""
    response = client.get("/catalog")
    data = response.json()
    assert isinstance(data, list)


def test_get_catalog_length():
    """Проверка, что длина каталога соответствует CATALOG"""
    response = client.get("/catalog")
    data = response.json()
    assert len(data) == len(CATALOG)


def test_get_catalog_structure():
    """Проверка структуры каждого товара в списке"""
    response = client.get("/catalog")
    data = response.json()
    for item in data:
        assert "id" in item
        assert "name" in item
        assert "description" in item
        assert "price" in item


def test_get_catalog_types():
    """Проверка типов данных в каждом товаре"""
    response = client.get("/catalog")
    data = response.json()
    for item in data:
        assert isinstance(item["id"], int)
        assert isinstance(item["name"], str)
        assert isinstance(item["description"], str)
        assert isinstance(item["price"], (int, float))


def test_get_catalog_validates_with_pydantic():
    """Проверка, что каждый товар валидируется моделью Product"""
    response = client.get("/catalog")
    data = response.json()
    products = [Product(**item) for item in data]  # не должно выбрасывать исключение
    assert len(products) == len(CATALOG)


def test_get_catalog_ids_match_source():
    """Проверка, что id товаров соответствуют исходному CATALOG"""
    response = client.get("/catalog")
    data = response.json()
    expected_ids = {item["id"] for item in CATALOG}
    actual_ids = {item["id"] for item in data}
    assert expected_ids == actual_ids


def test_get_catalog_prices_match_source():
    """Проверка, что цены товаров соответствуют исходному CATALOG"""
    response = client.get("/catalog")
    data = response.json()
    expected_prices = {item["id"]: item["price"] for item in CATALOG}
    actual_prices = {item["id"]: item["price"] for item in data}
    assert expected_prices == actual_prices


# --- Интеграционный тест: все эндпоинты работают вместе ---

def test_all_endpoints_respond():
    """Проверка, что все три эндпоинта возвращают 200 OK"""
    endpoints = ["/order", "/user", "/catalog"]
    for endpoint in endpoints:
        response = client.get(endpoint)
        assert response.status_code == 200, f"Endpoint {endpoint} failed"
