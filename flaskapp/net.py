# подключаем pillow для создания и объединения изображений
from PIL import Image

# включаем режим сохранения графиков без открытия окон matplotlib
import matplotlib
matplotlib.use('Agg')

# подключаем pyplot для построения распределений цветов
import matplotlib.pyplot as plt


# функция принимает две картинки и направление склеивания
def combine_images(image1, image2, direction):
    # при горизонтальной склейке суммируем ширину изображений
    if direction == 'horizontal':
        width = image1.width + image2.width

        # высоту выбираем по большему изображению
        height = max(image1.height, image2.height)

        # создаем белую картинку вычисленного размера
        result = Image.new('RGB', (width, height), 'white')

        # размещаем первую картинку слева, а вторую справа
        result.paste(image1, (0, 0))
        result.paste(image2, (image1.width, 0))

    # при вертикальной склейке изображения располагаются друг под другом
    elif direction == 'vertical':
        # ширину выбираем по большему изображению
        width = max(image1.width, image2.width)

        # высота нового изображения равна сумме высот
        height = image1.height + image2.height

        # создаем белую картинку вычисленного размера
        result = Image.new('RGB', (width, height), 'white')

        # размещаем первую картинку сверху, а вторую снизу
        result.paste(image1, (0, 0))
        result.paste(image2, (0, image1.height))

    else:
        # неизвестное направление считаем ошибкой входных данных
        raise ValueError('Неверное направление склеивания')

    # возвращаем полученное изображение
    return result


# функция строит графики распределения красного, зеленого и синего каналов
def draw_histogram(image, filename, title):
    # получаем количество пикселей каждой интенсивности от 0 до 255
    histogram = image.histogram()

    # первые 256 значений относятся к красному каналу
    # следующие 256 к зеленому, а последние 256 к синему
    plt.figure()
    plt.plot(histogram[0:256], color='red', label='Красный')
    plt.plot(histogram[256:512], color='green', label='Зеленый')
    plt.plot(histogram[512:768], color='blue', label='Синий')

    # добавляем заголовок, подписи осей и обозначения цветов
    plt.title(title)
    plt.xlabel('Интенсивность цвета')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.grid()

    # сохраняем график в png и закрываем фигуру
    plt.savefig(filename)
    plt.close()
