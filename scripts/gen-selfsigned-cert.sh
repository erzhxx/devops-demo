#!/usr/bin/env bash
# Генерирует самоподписанный сертификат для локальной разработки/CI.
# В настоящем продакшене сертификаты выпускает certbot (Let's Encrypt)
# и кладёт их в volume ssl_certs, который монтируется в nginx-контейнер.
set -euo pipefail

mkdir -p certs
openssl req -x509 -nodes -days 365 \
    -newkey rsa:2048 \
    -keyout certs/privkey.pem \
    -out certs/fullchain.pem \
    -subj "/CN=localhost"

echo "Самоподписанный сертификат создан в ./certs"
