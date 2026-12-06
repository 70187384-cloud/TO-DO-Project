const taskForm = document.getElementById("task-form");
const taskTitleInput = document.getElementById("task-title");
const taskList = document.getElementById("task-list");
const apiLogOutput = document.getElementById("api-log-output");

const totalCount = document.getElementById("total-count");
const pendingCount = document.getElementById("pending-count");
const completedCount = document.getElementById("completed-count");

const apiCallLog = [];
const MAX_LOG_ENTRIES = 10;

let allTasks = [];
let currentFilter = "all";

document.addEventListener("DOMContentLoaded", loadTasks);

taskForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const title = taskTitleInput.value.trim();
    if (!title) return;

    await apiFetch("POST", "/api/tasks", { title });
    taskTitleInput.value = "";
    await loadTasks();
});

document.querySelectorAll(".filter-btn").forEach((button) => {
    button.addEventListener("click", () => {
        currentFilter = button.dataset.filter;

        document.querySelectorAll(".filter-btn").forEach((btn) => {
            btn.classList.remove("active");
        });

        button.classList.add("active");
        renderTasks();
    });
});

async function apiFetch(method, url, body) {
    const options = { method };

    if (body !== undefined) {
        options.headers = { "Content-Type": "application/json" };
        options.body = JSON.stringify(body);
    }

    const response = await fetch(url, options);
    await logApiCall(method, url, options, response.clone());

    return response;
}

async function logApiCall(method, url, options, response) {
    let responseBody = null;

    try {
        responseBody = await response.json();
    } catch {}

    apiCallLog.unshift({
        request: {
            method,
            url,
            body: options.body ? JSON.parse(options.body) : undefined
        },
        response: {
            status: response.status,
            body: responseBody
        }
    });

    apiCallLog.length = Math.min(apiCallLog.length, MAX_LOG_ENTRIES);

    apiLogOutput.textContent = apiCallLog
        .map(entry => JSON.stringify(entry, null, 2))
        .join("\n\n---\n\n");
}

async function loadTasks() {
    const response = await apiFetch("GET", "/api/tasks");
    if (!response.ok) {
        apiLogOutput.textContent = "Unable to load tasks.";
        return;
    }

    allTasks = await response.json();
    updateStats();
    renderTasks();
}

function updateStats() {
    const total = allTasks.length;
    const completed = allTasks.filter(task => Boolean(task.done)).length;
    const pending = total - completed;

    totalCount.textContent = total;
    completedCount.textContent = completed;
    pendingCount.textContent = pending;
}

function renderTasks() {
    taskList.innerHTML = "";

    const filteredTasks = allTasks.filter(task => {
        if (currentFilter === "pending") return !task.done;
        if (currentFilter === "completed") return Boolean(task.done);
        return true;
    });

    if (filteredTasks.length === 0) {
        const message = document.createElement("li");
        message.textContent = "No tasks found. Add a new task!";
        taskList.appendChild(message);
        return;
    }

    filteredTasks.forEach(task => {
        taskList.appendChild(renderTaskItem(task));
    });
}

function renderTaskItem(task) {
    const item = document.createElement("li");
    item.className = "task-item" + (task.done ? " done" : "");

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = Boolean(task.done);

    checkbox.addEventListener("change", async () => {
        await toggleDone(task.id, checkbox.checked);
    });

    const label = document.createElement("span");
    label.textContent = task.title;

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete";
    deleteButton.className = "delete-btn";

    deleteButton.addEventListener("click", async () => {
        await deleteTask(task.id);
    });

    item.append(checkbox, label, deleteButton);
    return item;
}

async function toggleDone(taskId, done) {
    await apiFetch("PATCH", `/api/tasks/${taskId}`, { done });
    await loadTasks();
}

async function deleteTask(taskId) {
    await apiFetch("DELETE", `/api/tasks/${taskId}`);
    await loadTasks();
}