# Лабораторная работа № 1. Вариант 11

Веб-приложение склеивает две картинки по горизонтали или вертикали и строит
графики распределения цветов исходных и полученного изображений.

## Запуск

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python .\flaskapp\some_app.py
```

После запуска приложение доступно по адресу <http://127.0.0.1:5000>.

## Google reCAPTCHA

В форме используется Google reCAPTCHA v2. Для локальной проверки в коде
указаны стандартные тестовые ключи Google. Для опубликованного сайта нужно
задать свои ключи в переменных окружения:

```powershell
$env:RECAPTCHA_PUBLIC_KEY = "публичный ключ"
$env:RECAPTCHA_PRIVATE_KEY = "секретный ключ"
$env:SECRET_KEY = "случайная строка"
```

На PythonAnywhere эти переменные можно задать в WSGI-файле перед импортом
приложения. Секретный ключ reCAPTCHA нельзя добавлять в GitHub.

## Тесты

```powershell
python -m pytest -q
```
