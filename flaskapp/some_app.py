# подключаем flask для создания приложения и вывода html-шаблонов
from flask import Flask, flash, render_template, url_for

# используем flask-wtf для формы и капчи как в методичке
from flask_wtf import FlaskForm, RecaptchaField
from flask_wtf.file import FileAllowed, FileField, FileRequired

# подключаем поля выбора и отправки формы
from wtforms import SelectField, SubmitField

# подключаем стандартное оформление формы bootstrap
from flask_bootstrap import Bootstrap

# используем secure_filename для безопасного сохранения имен файлов
from werkzeug.utils import secure_filename

# с помощью pillow открываем полученные изображения
from PIL import Image, UnidentifiedImageError

# os нужен для работы с папками и переменными окружения
import os

# random нужен для разных имен сохраняемых файлов
import random

# подключаем отдельный модуль для обработки изображений
import net as neuronet


# создаем приложение flask как в примере из методички
app = Flask(__name__)

# задаем секретный ключ для csrf-защиты формы
# для опубликованного сайта значение нужно указать в переменной окружения
SECRET_KEY = os.environ.get('SECRET_KEY', 'secret')
app.config['SECRET_KEY'] = SECRET_KEY

# подключаем ключи google recaptcha v2, полученные на сайте google
# секретный ключ не нужно записывать в исходный код и отправлять на github
app.config['RECAPTCHA_PUBLIC_KEY'] = os.environ.get('RECAPTCHA_PUBLIC_KEY', '')
app.config['RECAPTCHA_PRIVATE_KEY'] = os.environ.get('RECAPTCHA_PRIVATE_KEY', '')

# подключаем bootstrap для стандартного отображения формы
bootstrap = Bootstrap(app)


# создаем форму по образцу netform из основной методички
class NetForm(FlaskForm):
    # пользователь загружает первую картинку в формате jpg или png
    upload1 = FileField('Первое изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Разрешены только JPG и PNG')
    ])

    # пользователь загружает вторую картинку в таком же формате
    upload2 = FileField('Второе изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Разрешены только JPG и PNG')
    ])

    # направление склеивания выбирается из двух вариантов
    direction = SelectField('Направление склеивания', choices=[
        ('horizontal', 'По горизонтали'),
        ('vertical', 'По вертикали')
    ])

    # добавляем проверку google recaptcha v2 по примеру методички
    recaptcha = RecaptchaField()

    # кнопка отправляет форму на обработку методом post
    submit = SubmitField('Склеить')


# создаем начальную страницу по образцу hello world
@app.route('/')
def hello():
    # выводим ссылку на страницу с формой
    return '<html><body>Hello World! <a href="/net">Открыть форму</a></body></html>'


# обрабатываем запросы get и post по адресу /net
@app.route('/net', methods=['GET', 'POST'])
def net():
    # создаем объект формы для загрузки картинок
    form = NetForm()

    # сначала нет картинок для отображения
    images = {}

    # проверяем отправку формы, два файла, csrf и google recaptcha
    if form.validate_on_submit():
        try:
            # создаем папку static/results для изображений и графиков
            directory = os.path.join(app.static_folder, 'results')
            os.makedirs(directory, exist_ok=True)

            # добавляем случайный номер для различия результатов
            number = str(random.randint(100000, 999999))

            # получаем безопасные имена для двух исходных изображений
            name1 = 'image1_' + number + '_' + secure_filename(form.upload1.data.filename)
            name2 = 'image2_' + number + '_' + secure_filename(form.upload2.data.filename)

            # составляем пути для сохранения загруженных файлов
            path1 = os.path.join(directory, name1)
            path2 = os.path.join(directory, name2)

            # сохраняем изображения из отправленной формы
            form.upload1.data.save(path1)
            form.upload2.data.save(path2)

            # открываем файлы и переводим картинки в режим rgb
            image1 = Image.open(path1).convert('RGB')
            image2 = Image.open(path2).convert('RGB')

            # склеиваем изображения в выбранном пользователем направлении
            result = neuronet.combine_images(image1, image2, form.direction.data)

            # задаем имена новому изображению и трем графикам
            result_name = 'result_' + number + '.png'
            graph1_name = 'graph1_' + number + '.png'
            graph2_name = 'graph2_' + number + '.png'
            graph_result_name = 'graph_result_' + number + '.png'

            # сохраняем полученную картинку в папке static/results
            result.save(os.path.join(directory, result_name))

            # строим распределения цветов исходных картинок и результата
            neuronet.draw_histogram(image1, os.path.join(directory, graph1_name), 'Первое изображение')
            neuronet.draw_histogram(image2, os.path.join(directory, graph2_name), 'Второе изображение')
            neuronet.draw_histogram(result, os.path.join(directory, graph_result_name), 'Склеенное изображение')

            # формируем адреса для передачи результатов в html-шаблон
            images = {
                'image1': url_for('static', filename='results/' + name1),
                'image2': url_for('static', filename='results/' + name2),
                'result': url_for('static', filename='results/' + result_name),
                'graph1': url_for('static', filename='results/' + graph1_name),
                'graph2': url_for('static', filename='results/' + graph2_name),
                'graph_result': url_for('static', filename='results/' + graph_result_name)
            }

        # показываем сообщение при попытке открыть неподходящий файл
        except (UnidentifiedImageError, OSError, ValueError):
            flash('Не удалось обработать изображение, используйте JPG или PNG')

    # передаем форму и пути к картинкам в шаблон net.html
    return render_template('net.html', form=form, images=images)


# этот блок выполняется при запуске файла some_app.py
if __name__ == '__main__':
    # запускаем локальный сервер flask на порте 5000
    app.run(host='127.0.0.1', port=5000)
