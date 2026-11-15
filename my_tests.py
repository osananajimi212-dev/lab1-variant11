# проверяем функции склеивания и построения графиков через pytest.
# это по смыслу такие же автоматические тесты, как в дополнительной методичке.
import sys
# pathlib нужен, чтобы найти папку flaskapp независимо от текущего пути.
from pathlib import Path
# pytest используем для проверки исключений.
import pytest
# pillow создает небольшие тестовые изображения в памяти.
from PIL import Image

# добавляем папку flaskapp в путь поиска модулей python.
sys.path.insert(0, str(Path(__file__).resolve().parent / 'flaskapp'))
# импортируем две функции, которые собираемся проверить.
from net import combine_images, draw_histogram


# проверяем размер изображения при горизонтальном соединении.
def test_horizontal_size():
    # создаем две картинки разной ширины и высоты.
    a = Image.new('RGB', (10, 20), 'red')
    b = Image.new('RGB', (15, 10), 'blue')
    # общая ширина должна стать 25, высота должна остаться 20.
    assert combine_images(a, b, 'horizontal').size == (25, 20)


# проверяем размер результата при вертикальном соединении.
def test_vertical_size():
    a = Image.new('RGB', (10, 20), 'red')
    b = Image.new('RGB', (15, 10), 'blue')
    # ширина должна быть 15, а суммарная высота — 30.
    assert combine_images(a, b, 'vertical').size == (15, 30)


# проверяем, что при склейке слева остается первая картинка.
def test_horizontal_colors():
    # используем красную и синюю картинки для наглядности.
    a = Image.new('RGB', (5, 5), 'red')
    b = Image.new('RGB', (5, 5), 'blue')
    result = combine_images(a, b, 'horizontal')
    # первый пиксель берем слева, второй — справа от границы склейки.
    assert result.getpixel((1, 1)) == (255, 0, 0)
    assert result.getpixel((6, 1)) == (0, 0, 255)


# проверяем расположение картинок друг под другом.
def test_vertical_colors():
    a = Image.new('RGB', (5, 5), 'red')
    b = Image.new('RGB', (5, 5), 'blue')
    result = combine_images(a, b, 'vertical')
    # сверху должен остаться красный пиксель, снизу — синий.
    assert result.getpixel((1, 1)) == (255, 0, 0)
    assert result.getpixel((1, 6)) == (0, 0, 255)


# проверяем, что неизвестное направление приводит к ошибке.
def test_wrong_direction():
    a = Image.new('RGB', (5, 5), 'red')
    b = Image.new('RGB', (5, 5), 'blue')
    # функция должна выдать valueerror, а не делать случайную склейку.
    with pytest.raises(ValueError):
        combine_images(a, b, 'other')


# проверяем, что функция графика действительно создает png-файл.
def test_histogram(tmp_path):
    # pytest предоставляет временную папку для проверки.
    image = Image.new('RGB', (5, 5), 'green')
    filename = tmp_path / 'chart.png'
    # создаем график и проверяем, что файл появился.
    draw_histogram(image, str(filename), 'Test')
    assert filename.exists()
    # дополнительно проверяем настоящий формат сохраненной картинки.
    with Image.open(filename) as result:
        assert result.format == 'PNG'
