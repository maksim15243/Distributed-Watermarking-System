# -*- coding: mbcs -*-
import requests
from PIL import Image, ImageDraw
import io
import os

def create_test_image(filename="test_image.jpg"):
    img = Image.new('RGB', (400, 300), color = (73, 109, 137))
    d = ImageDraw.Draw(img)
    d.text((10,10), "Original Image", fill=(255,255,0))
    img.save(filename)
    print(f"Создано тестовое изображение: {filename}")

def run_client():
    filename = "test_image.jpg"
    if not os.path.exists(filename):
        create_test_image(filename)

    url = "http://127.0.0.1:5000/watermark"
    watermark_text = "CONFIDENTIAL 2025"
    
    print(f"Отправка изображения на {url}...")
    
    with open(filename, 'rb') as f:
        files = {'image': f}
        data = {'text': watermark_text}
        
        try:
            # Отправка HTTP запроса
            response = requests.post(url, files=files, data=data)
            
            if response.status_code == 200:
                out_filename = "result.jpg"
                with open(out_filename, 'wb') as out_f:
                    out_f.write(response.content)
                
                size_bytes = len(response.content)
                print(f"Успех! Изображение сохранено как '{out_filename}'")
                print(f"Размер полученного файла: {size_bytes} байт")
            else:
                print(f"Ошибка сервера: {response.text}")
                
        except Exception as e:
            print(f"Ошибка соединения: {e}")

if __name__ == "__main__":
    run_client()