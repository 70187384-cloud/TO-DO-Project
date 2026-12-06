"""
app.py
------
This is the main Flask application. It ties together:
  1. The frontend (an HTML page served at "/")
  2. A small JSON API (the "/api/tasks" routes) used by the frontend's
     JavaScript to read and change data
  3. The SQLite database (see database.py) where the data is stored

Run this app with:
    python app.py

Then open http://127.0.0.1:5000 in your browser.
"""

import os
from flask import Flask, jsonify, render_template, request

import database

app = Flask(__name__)


# -----------------------------------------------------------------------
# Frontend route
# -----------------------------------------------------------------------
@app.route("/")
def index():
    """Serve the single HTML page that makes up our frontend."""
    return render_template("index.html")


# -----------------------------------------------------------------------
# API routes
# -----------------------------------------------------------------------
# These routes return JSON instead of HTML. The frontend JavaScript
# (see static/script.js) calls these using fetch().

@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    """Return a list of all tasks as JSON."""
    tasks = database.get_all_tasks()
    return jsonify(tasks)


@app.route("/api/tasks", methods=["POST"])
def api_create_task():
    """
    Create a new task.
    Expects JSON like: { "title": "Buy milk" }
    """
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()

    if not title:
        return jsonify({"error": "A non-empty 'title' is required."}), 400

    task = database.create_task(title)
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def api_update_task(task_id):
    """
    Update an existing task.
    Expects JSON like: { "title": "New text" } and/or { "done": true }
    """
    data = request.get_json(silent=True) or {}
    task = database.update_task(
        task_id, title=data.get("title"), done=data.get("done")
    )

    if task is None:
        return jsonify({"error": f"No task with id {task_id}."}), 404

    return jsonify(task)


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    """Delete a task by id."""
    was_deleted = database.delete_task(task_id)

    if not was_deleted:
        return jsonify({"error": f"No task with id {task_id}."}), 404

    return jsonify({"message": f"Task {task_id} deleted."})


if __name__ == "__main__":
    # If the database file doesn't exist yet, create it automatically
    # so students can just run `python app.py` without extra setup steps.
    if not os.path.exists(database.DATABASE_FILE):
        database.init_db()

    # debug=True auto-reloads the server when you edit code, and shows
    # helpful error pages in the browser. Turn this off in production!
    app.run(debug=True)
