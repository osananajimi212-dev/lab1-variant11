from flask import Flask, flash, make_response, redirect, render_template, url_for

# модули работы с формами и полями в формах
from flask_wtf import FlaskForm, RecaptchaField
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import Length, NumberRange, Optional

from flask_bootstrap import Bootstrap

# модуль проверки и преобразование имени файла
# для устранения в имени символов типа / и т.д.
from werkzeug.utils import secure_filename
from PIL import Image, UnidentifiedImageError

import os
import hashlib
import re
import secrets
import time
from datetime import date

# подключаем наш модуль и переименовываем
# для исключения конфликта имен
import net as neuronet


app = Flask(__name__)

VERIFY_TOKEN = 'TUSUR-PROKOPENKO-20261215-FF3B2101'

# используем csrf токен, можете генерировать его сами
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'secret')

# используем капчу и полученные секретные ключи с сайта Google
app.config['RECAPTCHA_PUBLIC_KEY'] = os.environ.get(
    'RECAPTCHA_PUBLIC_KEY',
    '6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI'
)
app.config['RECAPTCHA_PRIVATE_KEY'] = os.environ.get(
    'RECAPTCHA_PRIVATE_KEY',
    '6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe'
)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# обязательно добавить для работы со стандартными шаблонами
bootstrap = Bootstrap(app)


# создаем форму для загрузки файла
class NetForm(FlaskForm):
    # поле загрузки файла
    upload1 = FileField('Первое изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Разрешены только JPG и PNG')
    ])
    upload2 = FileField('Второе изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Разрешены только JPG и PNG')
    ])

    direction = SelectField('Направление склеивания', choices=[
        ('horizontal', 'По горизонтали'),
        ('vertical', 'По вертикали')
    ])

    watermark_type = SelectField('Водяной знак', choices=[
        ('none', 'Без водяного знака'),
        ('text', 'Текст'),
        ('image', 'Маленькое изображение')
    ], default='none')
    watermark_text = StringField('Текст водяного знака', validators=[
        Optional(),
        Length(max=100)
    ])
    watermark_image = FileField('Изображение водяного знака', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Разрешены только JPG и PNG')
    ])
    watermark_position = SelectField('Положение водяного знака', choices=[
        ('bottom_right', 'Справа внизу'),
        ('bottom_left', 'Слева внизу'),
        ('top_right', 'Справа вверху'),
        ('top_left', 'Слева вверху'),
        ('center', 'По центру')
    ], default='bottom_right')
    watermark_opacity = IntegerField(
        'Прозрачность водяного знака (0–255)',
        default=128,
        validators=[Optional(), NumberRange(min=0, max=255)]
    )

    # поле формы с capture
    recaptcha = RecaptchaField()

    #кнопка submit, для пользователя отображена как send
    submit = SubmitField('Склеить')


def cleanup_results(directory, max_age_seconds=24 * 60 * 60):
    cutoff = time.time() - max_age_seconds
    for filename in os.listdir(directory):
        path = os.path.join(directory, filename)
        if filename != '.gitkeep' and os.path.isfile(path):
            if os.path.getmtime(path) < cutoff:
                os.remove(path)


def normalize_html(html):
    lines = [line.strip() for line in html.split('\n')]
    lines = [line for line in lines if line]
    lines = [re.sub(r'\s+', ' ', line) for line in lines]
    return '\n'.join(lines)


# декоратор для проверки развернутого приложения
@app.route('/verify')
def verify():
    today = date.today().isoformat()
    html = f'''<!doctype html>
<html lang="ru">
<head><meta charset="utf-8"><title>Верификация</title></head>
<body>
<h1>Верификация</h1>
<p>Token: {VERIFY_TOKEN}</p>
<p>Date: {today}</p>
</body>
</html>'''
    normalized = normalize_html(html)
    body_hash = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
    response = make_response(html)
    response.headers['X-Verify-Hash'] = body_hash
    return response


#декоратор для вывода страницы по умолчанию
@app.route('/')
def hello():
    return redirect(url_for('net'))


# функция обработки запросов на адрес 127.0.0.1:5000/net
@app.route('/net', methods=['GET', 'POST'])
def net():
    # создаем объект формы
    form = NetForm()
    images = {}

    # проверяем нажание сабмит и валидацию введенных данных
    if form.validate_on_submit():
        try:
            directory = os.path.join(app.static_folder, 'results')
            os.makedirs(directory, exist_ok=True)
            cleanup_results(directory)

            number = secrets.token_hex(6)
            name1 = 'image1_' + number + '_' + secure_filename(form.upload1.data.filename)
            name2 = 'image2_' + number + '_' + secure_filename(form.upload2.data.filename)
            path1 = os.path.join(directory, name1)
            path2 = os.path.join(directory, name2)

            # сохраняем загруженный файл
            form.upload1.data.save(path1)
            form.upload2.data.save(path2)

            with Image.open(path1) as source1:
                image1 = source1.convert('RGB')
            with Image.open(path2) as source2:
                image2 = source2.convert('RGB')

            result = neuronet.combine_images(image1, image2, form.direction.data)

            opacity = form.watermark_opacity.data
            if opacity is None:
                opacity = 128

            if form.watermark_type.data == 'text':
                result = neuronet.add_text_watermark(
                    result,
                    form.watermark_text.data or '',
                    opacity,
                    form.watermark_position.data
                )
            elif form.watermark_type.data == 'image':
                watermark_file = form.watermark_image.data
                if not watermark_file or not watermark_file.filename:
                    raise ValueError('Выберите изображение водяного знака')
                with Image.open(watermark_file.stream) as source_watermark:
                    watermark = source_watermark.convert('RGBA')
                result = neuronet.add_image_watermark(
                    result,
                    watermark,
                    opacity,
                    form.watermark_position.data
                )

            result_name = 'result_' + number + '.png'
            graph1_name = 'graph1_' + number + '.png'
            graph2_name = 'graph2_' + number + '.png'
            graph_result_name = 'graph_result_' + number + '.png'

            result.save(os.path.join(directory, result_name))
            neuronet.draw_histogram(
                image1,
                os.path.join(directory, graph1_name),
                'Первое изображение'
            )
            neuronet.draw_histogram(
                image2,
                os.path.join(directory, graph2_name),
                'Второе изображение'
            )
            neuronet.draw_histogram(
                result,
                os.path.join(directory, graph_result_name),
                'Склеенное изображение'
            )

            images = {
                'image1': url_for('static', filename='results/' + name1),
                'image2': url_for('static', filename='results/' + name2),
                'result': url_for('static', filename='results/' + result_name),
                'graph1': url_for('static', filename='results/' + graph1_name),
                'graph2': url_for('static', filename='results/' + graph2_name),
                'graph_result': url_for(
                    'static',
                    filename='results/' + graph_result_name
                )
            }
        except (UnidentifiedImageError, OSError, ValueError) as error:
            message = str(error)
            if not message:
                message = 'Не удалось обработать изображение, используйте JPG или PNG'
            flash(message)

    #передаем данные в шаблон и вызываем его
    return render_template('net.html', form=form, images=images)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
