FROM nginx:1.27-alpine

COPY nginx/nginx.conf /etc/nginx/nginx.conf
COPY frontend /usr/share/nginx/html

# Каталог под SSL-сертификаты — в проде сюда монтируется volume
# с сертификатами от certbot / вашего CA
RUN mkdir -p /etc/nginx/ssl
