#!/usr/bin/env bash
# Восстанавливает базу данных из дампа.
# Использование: ./scripts/restore.sh backup_20260101_120000.sql
set -euo pipefail

source .env

BACKUP_FILE="${1:?Укажи файл дампа: ./scripts/restore.sh <файл>}"

echo "ВНИМАНИЕ: это перезапишет данные в базе ${POSTGRES_DB}."
read -p "Продолжить? (y/N) " confirm
if [[ "$confirm" != "y" ]]; then
    echo "Отменено."
    exit 0
fi

# Пересоздаём базу с нуля, чтобы восстановление было чистым
docker compose exec -T db psql -U "${POSTGRES_USER}" -d postgres \
    -c "DROP DATABASE IF EXISTS ${POSTGRES_DB};"
docker compose exec -T db psql -U "${POSTGRES_USER}" -d postgres \
    -c "CREATE DATABASE ${POSTGRES_DB};"

echo "Восстанавливаю из ${BACKUP_FILE}..."
docker compose exec -T db psql -U "${POSTGRES_USER}" "${POSTGRES_DB}" < "${BACKUP_FILE}"

echo "Готово."
