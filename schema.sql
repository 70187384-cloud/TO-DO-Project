-- schema.sql
-- This file defines the structure of our SQLite database.
-- It runs once (via init_db()) to create the "tasks" table.

-- Drop the table first so we can safely re-run this file during development.
DROP TABLE IF EXISTS tasks;

-- A very simple "to-do list" table.
-- Each row is one task that a user has created.
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,   -- unique ID, assigned automatically
    title TEXT NOT NULL,                    -- the text of the task
    done INTEGER NOT NULL DEFAULT 0,        -- 0 = not done, 1 = done
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
