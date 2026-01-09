# -*- coding: mbcs -*-
import socket
import io
from flask import Flask, request, send_file, render_template
from protocol import send_json, send_data, recv_data
import config
from logger import setup_logger

app = Flask(__name__)
log = setup_logger("Master")

# Генерируем список слейвов на основе конфига
# Если SLAVE_START_PORT=9001 и SLAVE_COUNT=2, получим [9001, 9002]
SLAVES = []
for i in range(config.SLAVE_COUNT):
    SLAVES.append(('127.0.0.1', config.SLAVE_START_PORT + i))

rr_index = 0

def get_next_slave():
    global rr_index
    if not SLAVES:
        return None
    slave = SLAVES[rr_index]
    rr_index = (rr_index + 1) % len(SLAVES)
    return slave

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/watermark', methods=['POST'])
def add_watermark():
    if 'image' not in request.files or 'text' not in request.form:
        return "Нет данных", 400
    
    file = request.files['image']
    text = request.form['text']
    
    # Настройки из формы
    color = request.form.get('color', config.DEFAULT_COLOR)
    size = int(request.form.get('size', config.DEFAULT_FONT_SIZE))
    opacity = int(request.form.get('opacity', config.DEFAULT_OPACITY))

    if file.filename == '':
        return "Файл не выбран", 400

    img_bytes = file.read()
    
    slave = get_next_slave()
    if not slave:
        log.critical("Нет доступных Slave-узлов в конфигурации!")
        return "Ошибка конфигурации", 500

    slave_host, slave_port = slave
    log.info(f"Запрос от браузера. Маршрутизация -> {slave_host}:{slave_port}")
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(5) # Таймаут 5 секунд
            sock.connect((slave_host, slave_port))
            
            meta_data = {
                'text': text,
                'color': color,
                'size': size,
                'opacity': opacity
            }
            send_json(sock, meta_data)
            send_data(sock, img_bytes)
            
            processed_bytes = recv_data(sock)
            
            if not processed_bytes:
                log.error("Получен пустой ответ от Slave")
                return "Ошибка обработки", 500
            
            return send_file(
                io.BytesIO(processed_bytes),
                mimetype='image/jpeg',
                as_attachment=True,
                download_name=f'watermarked_{file.filename}'
            )

    except ConnectionRefusedError:
        log.error(f"Slave {slave_port} недоступен")
        return f"Сервис перегружен (Узел {slave_port} не отвечает)", 503
    except Exception as e:
        log.exception("Внутренняя ошибка")
        return str(e), 500

if __name__ == "__main__":
    log.info(f"Запуск веб-сервера на порту {config.MASTER_HTTP_PORT}")
    app.run(port=config.MASTER_HTTP_PORT, debug=True, use_reloader=False)