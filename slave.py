# -*- coding: mbcs -*-
import socket
import threading
import sys
import io
from PIL import Image, ImageDraw, ImageFont
from protocol import recv_data, recv_json, send_data

def hex_to_rgb(hex_color):
    """Преобразует строку типа #ff0000 в кортеж (255, 0, 0)"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def process_task(conn, addr):
    try:
        # 1. Получаем метаданные и настройки
        meta = recv_json(conn)
        watermark_text = meta.get('text', 'SAMPLE')
        
        # Получаем настройки стиля (с дефолтными значениями)
        color_hex = meta.get('color', '#ff0000')
        font_size = int(meta.get('size', 60))
        opacity = int(meta.get('opacity', 80))
        
        # Преобразуем цвет в RGB
        r, g, b = hex_to_rgb(color_hex)
        fill_color = (r, g, b, opacity) # Цвет + Прозрачность
        
        # 2. Получаем картинку
        img_bytes = recv_data(conn)
        image = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
        width, height = image.size
        
        # Слой для рисования
        txt_layer = Image.new("RGBA", image.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(txt_layer)
        
        # Загрузка шрифта с динамическим размером
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except IOError:
            try:
                font = ImageFont.truetype("DejaVuSans.ttf", font_size)
            except:
                font = ImageFont.load_default()

        # Расчет размеров и отступов
        bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        margin_x = int(text_width * 1.2)
        margin_y = int(text_height * 1.5)
        if margin_x < 1: margin_x = 1
        if margin_y < 1: margin_y = 1
        
        # Рисование (Спам текстом)
        for y in range(0, height, margin_y):
            offset = 0
            if (y // margin_y) % 2 == 1:
                offset = margin_x // 2     
            for x in range(-offset, width, margin_x):
                # Используем динамический цвет fill_color
                draw.text((x, y), watermark_text, font=font, fill=fill_color)
        
        # Сохранение
        out_image = Image.alpha_composite(image, txt_layer)
        out_image = out_image.convert("RGB")
        
        output_buffer = io.BytesIO()
        out_image.save(output_buffer, format='JPEG', quality=95)
        
        send_data(conn, output_buffer.getvalue())
        print(f"[Slave] Обработано для {addr}. Цвет: {color_hex}, Размер: {font_size}")
        
    except Exception as e:
        print(f"[Slave] Ошибка: {e}")
    finally:
        conn.close()

def start_slave(port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', port))
    server.listen(5)
    print(f"[Slave] Готов к работе на порту {port}...")
    
    while True:
        try:
            conn, addr = server.accept()
            t = threading.Thread(target=process_task, args=(conn, addr))
            t.start()
        except KeyboardInterrupt:
            break
        except Exception:
            pass

if __name__ == "__main__":
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    else:
        # Если запустили руками без аргументов, берем из конфига
        port = config.SLAVE_START_PORT
        
    start_slave(port)