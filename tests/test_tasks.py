"""
Автоматические тесты для To-Do List App.

Тесты покрывают 5 тест-кейсов из отчёта (TC-01 ... TC-05), а также
дополнительные проверки обращения к несуществующей задаче.
Запуск: pytest tests/ -v
"""

import os
import sys

# Добавляем корень проекта в путь, чтобы можно было импортировать main.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient

import main as app_module
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_database():
    """Перед каждым тестом очищаем таблицу tasks, чтобы тесты не влияли друг на друга."""
    conn = app_module.get_connection()
    conn.execute("DELETE FROM tasks")
    conn.commit()
    conn.close()
    yield


# ---------------------------------------------------------------------------
# TC-01. Добавление задачи с корректным названием (US-01, позитивный)
# ---------------------------------------------------------------------------
def test_tc01_create_task_with_valid_title():
    response = client.post("/tasks", json={"title": "Купить молоко"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Купить молоко"
    assert data["done"] is False

    # Задача действительно появилась в списке
    list_response = client.get("/tasks")
    titles = [task["title"] for task in list_response.json()]
    assert "Купить молоко" in titles


# ---------------------------------------------------------------------------
# TC-02. Добавление задачи с пустым названием (US-01, негативный)
# ---------------------------------------------------------------------------
def test_tc02_create_task_with_empty_title():
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422

    list_response = client.get("/tasks")
    assert list_response.json() == []


# ---------------------------------------------------------------------------
# TC-03. Отметка задачи выполненной (US-03, позитивный)
# ---------------------------------------------------------------------------
def test_tc03_mark_task_done():
    create_response = client.post("/tasks", json={"title": "Сделать отчёт"})
    task_id = create_response.json()["id"]

    update_response = client.put(f"/tasks/{task_id}", json={"done": True})
    assert update_response.status_code == 200
    assert update_response.json()["done"] is True

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.json()["done"] is True


# ---------------------------------------------------------------------------
# TC-04. Удаление задачи (US-04, позитивный)
# ---------------------------------------------------------------------------
def test_tc04_delete_task():
    create_response = client.post("/tasks", json={"title": "Временная задача"})
    task_id = create_response.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


# ---------------------------------------------------------------------------
# TC-05. Граничная длина названия задачи (200 / 201 символ)
# ---------------------------------------------------------------------------
def test_tc05_title_length_boundary_200_chars_ok():
    title_200 = "a" * 200
    response = client.post("/tasks", json={"title": title_200})
    assert response.status_code == 201


def test_tc05_title_length_boundary_201_chars_rejected():
    title_201 = "a" * 201
    response = client.post("/tasks", json={"title": title_201})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Дополнительные тесты: обращение к несуществующей задаче
# ---------------------------------------------------------------------------
def test_get_nonexistent_task_returns_404():
    response = client.get("/tasks/999999")
    assert response.status_code == 404


def test_update_nonexistent_task_returns_404():
    response = client.put("/tasks/999999", json={"done": True})
    assert response.status_code == 404


def test_delete_nonexistent_task_returns_404():
    response = client.delete("/tasks/999999")
    assert response.status_code == 404


def test_delete_same_task_twice_second_returns_404():
    create_response = client.post("/tasks", json={"title": "Задача для удаления"})
    task_id = create_response.json()["id"]

    first_delete = client.delete(f"/tasks/{task_id}")
    assert first_delete.status_code == 204

    second_delete = client.delete(f"/tasks/{task_id}")
    assert second_delete.status_code == 404


def test_get_tasks_list_empty_by_default():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []
