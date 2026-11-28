from PIL import Image

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt


# склеиваем изображения по горизонтали или вертикали
def combine_images(image1, image2, direction):
    if direction == 'horizontal':
        width = image1.width + image2.width
        height = max(image1.height, image2.height)
        result = Image.new('RGB', (width, height), 'white')
        result.paste(image1, (0, 0))
        result.paste(image2, (image1.width, 0))
    elif direction == 'vertical':
        width = max(image1.width, image2.width)
        height = image1.height + image2.height
        result = Image.new('RGB', (width, height), 'white')
        result.paste(image1, (0, 0))
        result.paste(image2, (0, image1.height))
    else:
        raise ValueError('Неверное направление склеивания')

    return result


# строим график распределения цветов изображения
def draw_histogram(image, filename, title):
    histogram = image.histogram()

    plt.figure()
    plt.plot(histogram[0:256], color='red', label='Красный')
    plt.plot(histogram[256:512], color='green', label='Зеленый')
    plt.plot(histogram[512:768], color='blue', label='Синий')
    plt.title(title)
    plt.xlabel('Интенсивность цвета')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.grid()
    plt.savefig(filename)
    plt.close()
