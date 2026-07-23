import os
import time
from contextlib import contextmanager

import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "apppassword")

app = FastAPI(title="Demo Backend")

# В проде CORS обычно не нужен вовсе, т.к. nginx отдаёт фронт и бэк с одного домена.
# Оставляем на случай локальной разработки без nginx.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@contextmanager
def get_conn():
    conn = psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
    )
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Создаёт таблицу и сеет данные, если их ещё нет. Вызывается при старте с ретраями,
    т.к. postgres может быть ещё не готов принимать соединения."""
    for attempt in range(10):
        try:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS users (
                            id SERIAL PRIMARY KEY,
                            name TEXT NOT NULL,
                            email TEXT NOT NULL
                        )
                        """
                    )
                    cur.execute("SELECT COUNT(*) FROM users")
                    if cur.fetchone()[0] == 0:
                        cur.execute(
                            "INSERT INTO users (name, email) VALUES "
                            "('Alice', 'alice@example.com'), "
                            "('Bob', 'bob@example.com')"
                        )
                    conn.commit()
            return
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("Could not connect to database after retries")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health():
    """Эндпоинт для Docker healthcheck и CI. Проверяет, что и сам сервис,
    и подключение к БД живы."""
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"db unavailable: {exc}")
    return {"status": "ok"}


@app.get("/api/users")
def list_users():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, email FROM users ORDER BY id")
            rows = cur.fetchall()
    return [{"id": r[0], "name": r[1], "email": r[2]} for r in rows]
