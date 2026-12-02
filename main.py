"""
To-Do List App — backend на FastAPI.

Простое REST API для ведения личного списка задач:
- создание задачи (POST /tasks)
- получение списка задач (GET /tasks)
- получение одной задачи (GET /tasks/{id})
- изменение статуса задачи (PUT /tasks/{id})
- удаление задачи (DELETE /tasks/{id})

Данные хранятся в файле SQLite (tasks.db), поэтому при перезапуске
сервера список задач не пропадает.
"""

from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "tasks.db")

app = FastAPI(title="To-Do List App", version="1.0.0")

# Разрешаем запросы с любого источника — проект учебный и не содержит
# приватных данных, поэтому упрощённая настройка CORS вполне допустима.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection() -> sqlite3.Connection:
    """Открыть соединение с базой данных SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Создать таблицу tasks, если она ещё не существует."""
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done BOOLEAN NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


# Таблица создаётся при старте приложения (в том числе при запуске тестов).
init_db()


class TaskCreate(BaseModel):
    """Данные, которые нужны для создания новой задачи."""

    title: str = Field(min_length=1, max_length=200)


class TaskUpdate(BaseModel):
    """Данные для изменения статуса задачи."""

    done: bool


class Task(BaseModel):
    """Задача, которая возвращается клиенту."""

    id: int
    title: str
    done: bool


@app.get("/tasks", response_model=List[Task])
def get_tasks():
    """Вернуть список всех задач."""
    conn = get_connection()
    rows = conn.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()
    conn.close()
    return [Task(id=row["id"], title=row["title"], done=bool(row["done"])) for row in rows]


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    """Вернуть одну задачу по идентификатору."""
    conn = get_connection()
    row = conn.execute(
        "SELECT id, title, done FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return Task(id=row["id"], title=row["title"], done=bool(row["done"]))


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    """Создать новую задачу."""
    title = task.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Название задачи не может быть пустым")

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, done) VALUES (?, 0)", (title,)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return Task(id=new_id, title=title, done=False)


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, update: TaskUpdate):
    """Изменить статус задачи (выполнена / не выполнена)."""
    conn = get_connection()
    row = conn.execute("SELECT id, title FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Задача не найдена")

    conn.execute("UPDATE tasks SET done = ? WHERE id = ?", (int(update.done), task_id))
    conn.commit()
    conn.close()
    return Task(id=task_id, title=row["title"], done=update.done)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    """Удалить задачу из списка."""
    conn = get_connection()
    row = conn.execute("SELECT id FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Задача не найдена")

    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return None


# Отдаём простой фронтенд (HTML/CSS/JS) из папки static по корневому адресу "/".
app.mount("/", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static"), html=True), name="static")
