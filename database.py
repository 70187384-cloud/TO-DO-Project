"""
database.py
------------
This module is responsible for everything related to talking to our
SQLite database. Keeping database code in its own file (instead of
mixing it into app.py) makes the project easier to read and maintain.

Key ideas for students:
- SQLite stores the whole database in a single file (tasks.db).
- We use Python's built-in `sqlite3` module - no extra install needed.
- `sqlite3.Row` lets us access columns by name (e.g. row["title"])
  instead of by position (row[1]), which is much easier to read.
"""

import sqlite3

DATABASE_FILE = "tasks.db"
SCHEMA_FILE = "schema.sql"


def get_db_connection():
    """
    Open a new connection to the SQLite database file.

    Every time we want to run a query, we open a connection, use it,
    and then close it. This is simple and works well for small apps.
    """
    connection = sqlite3.connect(DATABASE_FILE)
    # This makes rows behave like dictionaries: row["title"] instead of row[0]
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """
    Create the database tables by running schema.sql.

    This is safe to run multiple times - schema.sql starts with
    "DROP TABLE IF EXISTS" so it just resets the table each time.
    Run this once whenever you want a fresh, empty database:

        python -c "from database import init_db; init_db()"
    """
    connection = get_db_connection()
    with open(SCHEMA_FILE, "r") as f:
        connection.executescript(f.read())
    connection.commit()
    connection.close()
    print(f"Initialized the database at '{DATABASE_FILE}'.")


def get_all_tasks():
    """Return every task in the database, newest first."""
    connection = get_db_connection()
    tasks = connection.execute(
        "SELECT id, title, done, created_at FROM tasks ORDER BY id DESC"
    ).fetchall()
    connection.close()
    # Convert sqlite3.Row objects into plain dictionaries so they are
    # easy to turn into JSON for the API.
    return [dict(task) for task in tasks]


def get_task(task_id):
    """Return a single task by its id, or None if it doesn't exist."""
    connection = get_db_connection()
    task = connection.execute(
        "SELECT id, title, done, created_at FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    connection.close()
    return dict(task) if task else None


def create_task(title):
    """Insert a new task and return the newly created row."""
    connection = get_db_connection()
    cursor = connection.execute(
        "INSERT INTO tasks (title) VALUES (?)", (title,)
    )
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return get_task(new_id)


def update_task(task_id, title=None, done=None):
    """
    Update a task's title and/or done status.
    Only the fields that are provided (not None) get changed.
    Returns the updated task, or None if the id doesn't exist.
    """
    existing = get_task(task_id)
    if existing is None:
        return None

    new_title = title if title is not None else existing["title"]
    new_done = int(done) if done is not None else existing["done"]

    connection = get_db_connection()
    connection.execute(
        "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
        (new_title, new_done, task_id),
    )
    connection.commit()
    connection.close()
    return get_task(task_id)


def delete_task(task_id):
    """Delete a task by id. Returns True if a row was deleted."""
    connection = get_db_connection()
    cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    connection.commit()
    connection.close()
    return cursor.rowcount > 0
