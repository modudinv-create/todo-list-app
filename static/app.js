// Простой клиент для To-Do List App.
// Общается с backend через REST API: GET/POST /tasks, PUT и DELETE /tasks/{id}.

const API_URL = "/tasks";

const form = document.getElementById("task-form");
const input = document.getElementById("task-input");
const list = document.getElementById("task-list");
const errorMessage = document.getElementById("error-message");

async function loadTasks() {
    errorMessage.textContent = "";
    try {
        const response = await fetch(API_URL);
        if (!response.ok) {
            throw new Error("Не удалось загрузить список задач");
        }
        const tasks = await response.json();
        renderTasks(tasks);
    } catch (err) {
        errorMessage.textContent = err.message;
    }
}

function renderTasks(tasks) {
    list.innerHTML = "";
    tasks.forEach((task) => {
        const li = document.createElement("li");
        li.className = "task-item" + (task.done ? " done" : "");

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = task.done;
        checkbox.addEventListener("change", () => toggleTask(task.id, checkbox.checked));

        const span = document.createElement("span");
        span.textContent = task.title;

        const deleteBtn = document.createElement("button");
        deleteBtn.textContent = "Удалить";
        deleteBtn.className = "delete-btn";
        deleteBtn.addEventListener("click", () => deleteTask(task.id));

        li.appendChild(checkbox);
        li.appendChild(span);
        li.appendChild(deleteBtn);
        list.appendChild(li);
    });
}

async function addTask(title) {
    errorMessage.textContent = "";
    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title }),
        });
        if (!response.ok) {
            throw new Error("Не удалось добавить задачу. Проверьте название.");
        }
        await loadTasks();
    } catch (err) {
        errorMessage.textContent = err.message;
    }
}

async function toggleTask(id, done) {
    try {
        const response = await fetch(`${API_URL}/${id}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ done }),
        });
        if (!response.ok) {
            throw new Error("Не удалось изменить статус задачи");
        }
        await loadTasks();
    } catch (err) {
        errorMessage.textContent = err.message;
    }
}

async function deleteTask(id) {
    try {
        const response = await fetch(`${API_URL}/${id}`, { method: "DELETE" });
        if (!response.ok) {
            throw new Error("Не удалось удалить задачу");
        }
        await loadTasks();
    } catch (err) {
        errorMessage.textContent = err.message;
    }
}

form.addEventListener("submit", (event) => {
    event.preventDefault();
    const title = input.value.trim();
    if (!title) {
        errorMessage.textContent = "Введите текст задачи";
        return;
    }
    addTask(title);
    input.value = "";
});

loadTasks();
