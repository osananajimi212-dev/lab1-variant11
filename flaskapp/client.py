# импортируем requests для отправки запросов на локальный сервер
import requests


# последовательно проверяем главную страницу и форму лабораторной
for address in ('/', '/net'):
    # получаем страницу с локального flask-сервера
    response = requests.get('http://127.0.0.1:5000' + address, timeout=10)

    # выводим адрес запроса и полученный http-код
    print(address, response.status_code)

    # завершаем проверку с ошибкой, если страница не открылась
    if response.status_code != 200:
        raise SystemExit(1)
