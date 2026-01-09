import struct
import json

def send_data(sock, data_bytes):
    """Отправляет размер данных (4 байта) + сами данные"""
    # >I означает big-endian unsigned int (4 байта)
    length = len(data_bytes)
    sock.sendall(struct.pack('>I', length))
    sock.sendall(data_bytes)

def recv_data(sock):
    """Читает размер данных, а затем вычитывает точное количество байт"""
    # Читаем 4 байта длины
    raw_len = recvall(sock, 4)
    if not raw_len:
        return None
    length = struct.unpack('>I', raw_len)[0]
    # Читаем само сообщение
    return recvall(sock, length)

def recvall(sock, n):
    """Гарантированно вычитывает n байт из сокета"""
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data

def send_json(sock, data_dict):
    json_bytes = json.dumps(data_dict).encode('utf-8')
    send_data(sock, json_bytes)

def recv_json(sock):
    json_bytes = recv_data(sock)
    if json_bytes:
        return json.loads(json_bytes.decode('utf-8'))
    return None