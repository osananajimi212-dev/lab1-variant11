#!/bin/sh
# запускаем gunicorn в фоне по примеру из методички
gunicorn --bind 127.0.0.1:5000 wsgi:app & APP_PID=$!

# даем серверу время на запуск
sleep 5

# выполняем клиентские запросы
python3 client.py
APP_CODE=$?

# останавливаем сервер после проверки
kill -TERM "$APP_PID"

# возвращаем код результата клиентского скрипта
exit "$APP_CODE"
