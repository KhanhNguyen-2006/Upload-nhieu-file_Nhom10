"""Server khung: nhận nhiều Client, trả lời PING. Chưa xử lý upload."""
import logging
import socketserver

from Code.Shared.config import ROOT, load_config
from Code.Shared.protocol import ProtocolError, recv_message, send_message

log = logging.getLogger("server")


class ClientHandler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(self.server.client_timeout)
        log.info("Kết nối từ %s:%s", *self.client_address)
        try:
            while True:
                message = recv_message(self.request)
                if message["type"] == "PING":
                    send_message(self.request, {"type": "PONG"})
                else:
                    send_message(self.request, {"type": "ERROR", "reason": "Loại message không hỗ trợ"})
        except ProtocolError as exc:
            log.warning("Dữ liệu không hợp lệ từ %s: %s", self.client_address[0], exc)
            try:
                send_message(self.request, {"type": "ERROR", "reason": str(exc)})
            except OSError:
                pass
        except OSError as exc:  # gồm timeout và mất kết nối
            log.info("Ngắt kết nối %s:%s (%s)", *self.client_address, exc)


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, client_timeout):
        self.client_timeout = client_timeout
        super().__init__(address, ClientHandler)


def main():
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(),
                  logging.FileHandler(ROOT / "logs" / "server.log", encoding="utf-8")],
    )
    cfg = load_config()
    with Server((cfg["bind_host"], cfg["port"]), cfg["timeout"]) as server:
        log.info("Server lắng nghe tại %s:%s", cfg["bind_host"], cfg["port"])
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            log.info("Server dừng")


if __name__ == "__main__":
    main()
