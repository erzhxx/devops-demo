#!/usr/bin/env bash
# Делает дамп базы данных из контейнера db в файл на хосте.
# Использование: ./scripts/backup.sh [имя_файла]
set -euo pipefail

source .env

BACKUP_FILE="${1:-backup_$(date +%Y%m%d_%H%M%S).sql}"

echo "Делаю дамп базы ${POSTGRES_DB}..."
docker compose exec -T db pg_dump -U "${POSTGRES_USER}" "${POSTGRES_DB}" > "${BACKUP_FILE}"

echo "Готово: ${BACKUP_FILE}"
