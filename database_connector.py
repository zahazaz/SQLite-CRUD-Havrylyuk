"""Модуль доступу до SQLite для обліку навчальних завдань."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path


def create_connection():
    default = Path(__file__).with_name('database.db')
    path = os.environ.get('TASKS_DATABASE', str(default))
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def create_db_table():
    with closing(create_connection()) as conn, conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL CHECK (length(trim(title)) > 0),
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'new'
                CHECK (status IN ('new', 'in_progress', 'done')),
            priority TEXT NOT NULL DEFAULT 'normal'
                CHECK (priority IN ('low', 'normal', 'high')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        ''')


def insert_item(data):
    with closing(create_connection()) as conn, conn:
        cursor = conn.execute('''
        INSERT INTO tasks (title, description, status, priority)
        VALUES (?, ?, ?, ?)
        ''', (data['title'], data['description'],
              data['status'], data['priority']))
        return cursor.lastrowid


def get_all_items():
    with closing(create_connection()) as conn:
        cursor = conn.execute(
            'SELECT * FROM tasks ORDER BY id DESC'
        )
        return cursor.fetchall()


def get_item_by_id(item_id):
    with closing(create_connection()) as conn:
        return conn.execute('SELECT * FROM tasks WHERE id = ?',
                            (item_id,)).fetchone()


def update_item(item_id, new_data):
    with closing(create_connection()) as conn, conn:
        cursor = conn.execute('''
        UPDATE tasks
        SET title = ?, description = ?, status = ?, priority = ?
        WHERE id = ?
        ''', (new_data['title'], new_data['description'],
              new_data['status'], new_data['priority'], item_id))
        return cursor.rowcount == 1


def delete_item(item_id):
    with closing(create_connection()) as conn, conn:
        cursor = conn.execute('DELETE FROM tasks WHERE id = ?',
                              (item_id,))
        return cursor.rowcount == 1
