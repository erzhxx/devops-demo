# DevOps Demo

Учебный проект: FastAPI backend + статичный HTML/JS frontend + PostgreSQL,
всё под Nginx как reverse proxy с SSL, задеплоенное через Docker Compose,
с CI-пайплайном на GitHub Actions.

## Структура

```
backend/          # FastAPI-приложение
frontend/         # статичный HTML/JS/CSS
nginx/            # reverse proxy: nginx.conf + Dockerfile (собирает и фронт, и конфиг)
scripts/          # backup/restore БД, генерация self-signed сертификата
docker-compose.yml       # для локальной разработки и CI (сборка из исходников)
docker-compose.prod.yml  # для продакшена (только готовые images из registry)
.github/workflows/docker.yml  # CI: линт, сборка, health-check
```

## 1. Инициализация git

```bash
git init
git add .
git commit -m "Initial commit"
```

## 2. Локальный запуск (dev)

```bash
cp .env.example .env
bash scripts/gen-selfsigned-cert.sh   # самоподписанный сертификат для nginx
docker compose up -d --build
```

- Фронтенд: http://localhost:8080
- Он же по HTTPS (с предупреждением браузера): https://localhost:8443
- Backend напрямую (для отладки): контейнер слушает 8000, но снаружи не публикуется —
  так и должно быть, снаружи к нему обращается только nginx.

Проверить, что всё поднялось:

```bash
docker compose ps
curl -k https://localhost:8443/api/health
```

## 3. Продакшен-деплой

Продакшен-compose НЕ собирает образы на месте — он ожидает, что они уже
собраны и запушены в registry (это делает CI). Локально образы не билдятся,
монтирования файлов с хоста нет — только `image`, `volume`, `env_file`.

```bash
cp .env.example .env   # заполнить реальными значениями
# положить настоящие SSL-сертификаты в volume ssl_certs (см. ниже)
docker compose -f docker-compose.prod.yml up -d
```

Сертификаты для прода обычно кладут через отдельный certbot-контейнер
или копируют вручную в volume `ssl_certs` (`docker cp fullchain.pem ...`).

## 4. CI/CD (GitHub Actions)

`.github/workflows/docker.yml` при каждом push/PR в `main`:

1. ставит Python и гоняет `flake8` по backend-коду;
2. собирает Docker-образы backend и nginx;
3. поднимает весь стек через `docker compose up`;
4. дожидается, пока `/api/health` не начнёт отвечать 200 OK;
5. гасит стенд.

Чтобы CI ещё и пушил образы в registry (например, GHCR), нужно добавить шаг
`docker/login-action` + `docker push` после успешных проверок — это
логичный следующий шаг, когда захочется автоматического деплоя.

## 5. Backup / Restore PostgreSQL

```bash
./scripts/backup.sh                    # создаст backup_<дата>.sql
./scripts/backup.sh my_backup.sql      # с конкретным именем

./scripts/restore.sh my_backup.sql     # восстановит базу из дампа
```

Под капотом — обычные `pg_dump` / `psql`, выполняемые внутри контейнера `db`
через `docker compose exec`.

## 6. Мониторинг и отладка

```bash
# логи конкретного сервиса (живой поток)
docker compose logs -f backend

# логи контейнера напрямую (если знаешь его имя/id)
docker logs -f <container>

# полная информация о контейнере: сеть, volumes, healthcheck-статус и т.д.
docker inspect <container>

# использование CPU/памяти/сети в реальном времени
docker stats

# процессы внутри контейнера (как ps, но для контейнера)
docker top <container>

# лента событий движка Docker: старт/стоп/health_status и т.д.
docker events

# статус healthcheck конкретно
docker inspect --format='{{json .State.Health}}' <container>
```

Полезная привычка: если сервис "unhealthy", сначала `docker compose ps`
(видно статус), потом `docker logs`, потом `docker inspect` за деталями
healthcheck.
