import sqlite3
import os

DB_FILE = 'todo.db'

def get_connection():
    return sqlite3.connect(DB_FILE)

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                task TEXT NOT NULL,
                is_completed BOOLEAN NOT NULL DEFAULT 0
            )
        ''')
        conn.commit()

def add_task(chat_id, task_text):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (chat_id, task)
            VALUES (?, ?)
        ''', (str(chat_id), task_text))
        conn.commit()

def get_tasks(chat_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, task, is_completed 
            FROM tasks 
            WHERE chat_id = ? AND is_completed = 0
            ORDER BY id ASC
        ''', (str(chat_id),))
        return cursor.fetchall()

def complete_task(chat_id, task_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE tasks 
            SET is_completed = 1 
            WHERE id = ? AND chat_id = ?
        ''', (task_id, str(chat_id)))
        conn.commit()
        return cursor.rowcount > 0

def delete_task(chat_id, task_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM tasks 
            WHERE id = ? AND chat_id = ?
        ''', (task_id, str(chat_id)))
        conn.commit()
        return cursor.rowcount > 0
