import unittest
from unittest.mock import MagicMock, patch
import io
import struct
import json
from PIL import Image

# Импортируем ваши модули
# Обратите внимание: названия файлов должны совпадать (slave.py, master.py, protocol.py)
import protocol
import slave
import master

class TestProtocol(unittest.TestCase):
    """Тестирование функций протокола и вспомогательных функций"""

    def test_hex_to_rgb(self):
        # Тест конвертации цвета
        self.assertEqual(slave.hex_to_rgb('#ff0000'), (255, 0, 0))
        self.assertEqual(slave.hex_to_rgb('00ff00'), (0, 255, 0))
        self.assertEqual(slave.hex_to_rgb('#123456'), (18, 52, 86))

    def test_pack_data(self):
        # Проверяем, правильно ли protocol.send_data упаковывает длину
        # Мы не можем отправить по сети, поэтому мокаем сокет
        mock_socket = MagicMock()
        data = b'test_payload'
        
        protocol.send_data(mock_socket, data)
        
        # Ожидаем 2 вызова sendall: 
        # 1. Заголовок (4 байта длины) -> длина 12 (0x0000000C)
        # 2. Сами данные
        expected_header = struct.pack('>I', 12)
        
        # Проверяем вызовы
        mock_socket.sendall.assert_any_call(expected_header)
        mock_socket.sendall.assert_any_call(data)

class TestSlaveProcessing(unittest.TestCase):
    """Тестирование логики Slave (обработка изображения)"""

    def create_dummy_image_bytes(self):
        # Создаем маленькое изображение в памяти для тестов
        img = Image.new('RGB', (100, 100), color='white')
        buf = io.BytesIO()
        img.save(buf, format='JPEG')
        return buf.getvalue()

    @patch('slave.recv_json')
    @patch('slave.recv_data')
    @patch('slave.send_data')
    def test_process_task(self, mock_send, mock_recv_data, mock_recv_json):
        """
        Тестируем process_task, подменяя сетевые вызовы.
        Мы проверяем, что функция принимает картинку и пытается отправить результат обратно.
        """
        # 1. Настраиваем поведение моков (имитация входящих данных)
        mock_recv_json.return_value = {
            'text': 'TEST', 
            'color': '#000000', 
            'size': 20, 
            'opacity': 100
        }
        mock_recv_data.return_value = self.create_dummy_image_bytes()
        
        # 2. Создаем фейковый сокет
        mock_conn = MagicMock()
        
        # 3. Запускаем тестируемую функцию
        slave.process_task(mock_conn, ('127.0.0.1', 12345))
        
        # 4. Проверки
        # Убедимся, что recv_json и recv_data были вызваны
        mock_recv_json.assert_called_once_with(mock_conn)
        mock_recv_data.assert_called_once_with(mock_conn)
        
        # Самое важное: убедимся, что send_data был вызван (значит картинка обработалась)
        mock_send.assert_called_once()
        
        # Получаем аргументы, с которыми был вызван send_data, чтобы проверить результат
        args, _ = mock_send.call_args
        sock_arg, data_arg = args
        
        # Проверяем, что результат — это валидная картинка
        try:
            result_img = Image.open(io.BytesIO(data_arg))
            result_img.verify() # Проверка целостности JPEG
        except Exception:
            self.fail("Slave вернул поврежденные данные вместо изображения")

class TestMasterFlask(unittest.TestCase):
    """Тестирование веб-сервера Master"""

    def setUp(self):
        # Настройка тестового клиента Flask
        master.app.testing = True
        self.client = master.app.test_client()

    def test_index_route(self):
        # Проверяем, что главная страница грузится
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    @patch('socket.socket') # Подменяем сокет, чтобы Master не искал реального Slave
    def test_watermark_flow(self, mock_socket_cls):
        """
        Тестируем полный путь: POST запрос -> Master -> (Mock Slave) -> Master -> Ответ
        """
        # 1. Настраиваем мок сокета
        mock_sock_instance = MagicMock()
        # Контекстный менеджер (with socket(...) as sock)
        mock_socket_cls.return_value.__enter__.return_value = mock_sock_instance
        
        # Имитируем, что Slave вернул обработанную картинку (просто байты)
        fake_processed_image = b'fake_image_data'
        
        # Нам нужно замокать recv_data внутри master.py
        with patch('master.recv_data', return_value=fake_processed_image):
            
            # 2. Формируем данные для отправки (файл + форма)
            data = {
                'text': 'TestWatermark',
                'color': '#ff0000',
                'image': (io.BytesIO(b'input_image_bytes'), 'test.jpg')
            }
            
            # 3. Делаем POST запрос к Flask
            response = self.client.post('/watermark', data=data, content_type='multipart/form-data')
            
            # 4. Проверки
            self.assertEqual(response.status_code, 200)
            # Проверяем, что нам вернули те самые байты, которые "вернул" Slave
            self.assertEqual(response.data, fake_processed_image)
            # Проверяем, что Master пытался подключиться к Slave
            mock_sock_instance.connect.assert_called()

if __name__ == '__main__':
    unittest.main()