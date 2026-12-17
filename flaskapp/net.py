from PIL import Image, ImageDraw, ImageFont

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


# определяем положение водяного знака на изображении
def get_watermark_position(image_size, watermark_size, position, margin=12):
    image_width, image_height = image_size
    watermark_width, watermark_height = watermark_size

    positions = {
        'top_left': (margin, margin),
        'top_right': (image_width - watermark_width - margin, margin),
        'bottom_left': (margin, image_height - watermark_height - margin),
        'bottom_right': (
            image_width - watermark_width - margin,
            image_height - watermark_height - margin
        ),
        'center': (
            (image_width - watermark_width) // 2,
            (image_height - watermark_height) // 2
        )
    }

    if position not in positions:
        raise ValueError('Неверное положение водяного знака')

    x, y = positions[position]
    return max(0, x), max(0, y)


# добавляем на изображение текстовый водяной знак
def add_text_watermark(image, text, opacity, position):
    if not text.strip():
        raise ValueError('Введите текст водяного знака')

    result = image.convert('RGBA')
    overlay = Image.new('RGBA', result.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font_size = max(18, min(result.size) // 14)

    try:
        font = ImageFont.truetype('DejaVuSans.ttf', font_size)
    except OSError:
        font = ImageFont.load_default()

    box = draw.textbbox((0, 0), text, font=font, stroke_width=1)
    text_size = (box[2] - box[0], box[3] - box[1])
    x, y = get_watermark_position(result.size, text_size, position)

    draw.text(
        (x - box[0], y - box[1]),
        text,
        font=font,
        fill=(255, 255, 255, opacity),
        stroke_width=1,
        stroke_fill=(0, 0, 0, opacity)
    )

    return Image.alpha_composite(result, overlay).convert('RGB')


# добавляем на изображение графический водяной знак
def add_image_watermark(image, watermark, opacity, position):
    result = image.convert('RGBA')
    mark = watermark.convert('RGBA')

    scale = min(
        result.width * 0.25 / mark.width,
        result.height * 0.25 / mark.height,
        1
    )
    mark_size = (
        max(1, round(mark.width * scale)),
        max(1, round(mark.height * scale))
    )
    mark = mark.resize(mark_size, Image.Resampling.LANCZOS)

    alpha = mark.getchannel('A').point(lambda value: value * opacity // 255)
    mark.putalpha(alpha)

    overlay = Image.new('RGBA', result.size, (0, 0, 0, 0))
    overlay.alpha_composite(
        mark,
        get_watermark_position(result.size, mark.size, position)
    )

    return Image.alpha_composite(result, overlay).convert('RGB')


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
