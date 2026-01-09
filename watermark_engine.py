# -*- coding: mbcs -*-
from PIL import Image, ImageDraw, ImageFont

def create_tiled_watermark(base_image, text, font, color_rgba):

    width, height = base_image.size
    
    # Создаем прозрачный слой
    txt_layer = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(txt_layer)
    
    # Вычисляем размер текста для расчета шага сетки
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    # Динамический расчет отступов
    margin_x = int(text_w * 1.5)
    margin_y = int(text_h * 2.0)
    
    # Вложенные циклы для заполнения пространства
    for y in range(0, height, margin_y):
        # Вычисление смещения для шахматного порядка
        row_index = y // margin_y
        offset = (margin_x // 2) if (row_index % 2 == 1) else 0
        
        for x in range(-offset, width, margin_x):
            draw.text((x, y), text, font=font, fill=color_rgba)
            
    # Композитинг слоев
    return Image.alpha_composite(base_image, txt_layer)