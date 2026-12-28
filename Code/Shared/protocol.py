"""Message = 4 byte độ dài (big-endian) + JSON UTF-8."""
import json
import socket
import struct

MAX_MESSAGE = 64 * 1024


class ProtocolError(Exception):
    pass


def send_message(sock: socket.socket, message: dict) -> None:
    data = json.dumps(message).encode("utf-8")
    if len(data) > MAX_MESSAGE:
        raise ProtocolError("Message quá lớn")
    sock.sendall(struct.pack("!I", len(data)) + data)


def recv_exact(sock: socket.socket, size: int) -> bytes:
    buf = bytearray()
    while len(buf) < size:
        chunk = sock.recv(size - len(buf))
        if not chunk:
            raise ConnectionError("Kết nối đã đóng")
        buf += chunk
    return bytes(buf)


def recv_message(sock: socket.socket) -> dict:
    (length,) = struct.unpack("!I", recv_exact(sock, 4))
    if not 0 < length <= MAX_MESSAGE:
        raise ProtocolError("Độ dài message không hợp lệ")
    try:
        message = json.loads(recv_exact(sock, length).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProtocolError("Message không phải JSON hợp lệ") from exc
    if not isinstance(message, dict) or not isinstance(message.get("type"), str):
        raise ProtocolError("Thiếu trường 'type'")
    return message
