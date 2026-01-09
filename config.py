# -*- coding: mbcs -*-
"""
Модуль конфигурации распределенной системы.
Содержит глобальные константы для настройки сетевого взаимодействия.
"""

# Настройки Master-узла
MASTER_HOST = '127.0.0.1'
MASTER_HTTP_PORT = 5000

# Настройки Slave-узлов (список портов для запуска пула)
SLAVE_START_PORT = 9001
SLAVE_COUNT = 1  # Количество запускаемых узлов

# Настройки TCP протокола
HEADER_SIZE = 4      # Размер заголовка длины (4 байта)
BYTE_ORDER = 'big'   # Порядок байт (big-endian)
BUFFER_SIZE = 4096   # Размер буфера чтения

# Настройки обработки изображений по умолчанию
DEFAULT_FONT = "arial.ttf"
DEFAULT_FONT_SIZE = 60
DEFAULT_OPACITY = 80
DEFAULT_COLOR = "#FF0000"
JPEG_QUALITY = 95