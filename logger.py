# -*- coding: mbcs -*-
import logging
import sys

def setup_logger(name, log_file=None):

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Формат логов: [Время] [Имя] [Уровень] Сообщение
    formatter = logging.Formatter(
        '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s',
        datefmt='%H:%M:%S'
    )

    # Вывод в консоль
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Вывод в файл (если указан)
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger