import io
import sys
from pathlib import Path

import pytest
from flask_wtf import RecaptchaField
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / 'flaskapp'))

from net import combine_images, draw_histogram
from some_app import NetForm, app


def test_horizontal_size():
    a = Image.new('RGB', (10, 20), 'red')
    b = Image.new('RGB', (15, 10), 'blue')
    assert combine_images(a, b, 'horizontal').size == (25, 20)


def test_vertical_size():
    a = Image.new('RGB', (10, 20), 'red')
    b = Image.new('RGB', (15, 10), 'blue')
    assert combine_images(a, b, 'vertical').size == (15, 30)


def test_horizontal_colors():
    a = Image.new('RGB', (5, 5), 'red')
    b = Image.new('RGB', (5, 5), 'blue')
    result = combine_images(a, b, 'horizontal')
    assert result.getpixel((1, 1)) == (255, 0, 0)
    assert result.getpixel((6, 1)) == (0, 0, 255)


def test_vertical_colors():
    a = Image.new('RGB', (5, 5), 'red')
    b = Image.new('RGB', (5, 5), 'blue')
    result = combine_images(a, b, 'vertical')
    assert result.getpixel((1, 1)) == (255, 0, 0)
    assert result.getpixel((1, 6)) == (0, 0, 255)


def test_wrong_direction():
    a = Image.new('RGB', (5, 5), 'red')
    b = Image.new('RGB', (5, 5), 'blue')
    with pytest.raises(ValueError):
        combine_images(a, b, 'other')


def test_histogram(tmp_path):
    image = Image.new('RGB', (5, 5), 'green')
    filename = tmp_path / 'chart.png'
    draw_histogram(image, str(filename), 'Test')
    assert filename.exists()
    with Image.open(filename) as result:
        assert result.format == 'PNG'


def test_recaptcha_field():
    with app.test_request_context():
        form = NetForm()
        assert isinstance(form.recaptcha, RecaptchaField)


def test_flask_form_processing(tmp_path, monkeypatch):
    static_directory = tmp_path / 'static'
    static_directory.mkdir()

    monkeypatch.setattr(app, 'static_folder', str(static_directory))
    monkeypatch.setitem(app.config, 'TESTING', True)
    monkeypatch.setitem(app.config, 'WTF_CSRF_ENABLED', False)

    first = io.BytesIO()
    second = io.BytesIO()
    Image.new('RGB', (8, 5), 'red').save(first, format='PNG')
    Image.new('RGB', (6, 7), 'blue').save(second, format='PNG')
    first.seek(0)
    second.seek(0)

    with app.test_client() as client:
        page = client.get('/net')
        assert b'g-recaptcha' in page.data

        response = client.post('/net', data={
            'upload1': (first, 'first.png'),
            'upload2': (second, 'second.png'),
            'direction': 'horizontal',
            'submit': 'Склеить'
        }, content_type='multipart/form-data')

    assert response.status_code == 200
    assert 'Результат склеивания'.encode('utf-8') in response.data

    results = static_directory / 'results'
    assert len(list(results.glob('result_*.png'))) == 1
    assert len(list(results.glob('graph*.png'))) == 3
