import sqlite3
from datetime import datetime


def get_connection(db_path="techflow.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path="techflow.db"):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL DEFAULT 'Média',
            status TEXT NOT NULL DEFAULT 'A Fazer',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def create_task(title, description="", priority="Média", db_path="techflow.db"):
    if not title or not title.strip():
        raise ValueError("O título da tarefa é obrigatório.")

    conn = get_connection(db_path)
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        """
        INSERT INTO tasks (title, description, priority, status, created_at)
        VALUES (?, ?, ?, 'A Fazer', ?)
        """,
        (title.strip(), description.strip(), priority, created_at),
    )
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id


def list_tasks(db_path="techflow.db"):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY
            CASE priority
                WHEN 'Alta' THEN 1
                WHEN 'Média' THEN 2
                WHEN 'Baixa' THEN 3
                ELSE 4
            END,
            id DESC
    """)
    tasks = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return tasks


def update_task_status(task_id, new_status, db_path="techflow.db"):
    valid_statuses = {"A Fazer", "Em Andamento", "Concluída"}
    if new_status not in valid_statuses:
        raise ValueError(f"Status inválido: {new_status}")

    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status = ? WHERE id = ?",
        (new_status, task_id),
    )
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def update_task(task_id, title, description, priority, db_path="techflow.db"):
    if not title or not title.strip():
        raise ValueError("O título da tarefa é obrigatório.")

    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, priority = ?
        WHERE id = ?
        """,
        (title.strip(), description.strip(), priority, task_id),
    )
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def delete_task(task_id, db_path="techflow.db"):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted
