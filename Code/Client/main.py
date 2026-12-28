"""GUI khung: kiểm tra kết nối và kéo thả file vào danh sách. Chưa upload."""
import socket
import sys
from pathlib import Path

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QPushButton, QSpinBox, QVBoxLayout, QWidget)

from Code.Shared.config import load_config
from Code.Shared.protocol import ProtocolError, recv_message, send_message


class PingWorker(QThread):
    """Chạy tác vụ mạng ở luồng riêng để GUI không bị treo."""
    done = Signal(bool, str)

    def __init__(self, host, port, timeout):
        super().__init__()
        self.host, self.port, self.timeout = host, port, timeout

    def run(self):
        try:
            with socket.create_connection((self.host, self.port), self.timeout) as sock:
                send_message(sock, {"type": "PING"})
                if recv_message(sock)["type"] != "PONG":
                    raise ProtocolError("Server trả lời không đúng")
            self.done.emit(True, "Kết nối thành công")
        except (OSError, ProtocolError, OverflowError, UnicodeError) as exc:
            self.done.emit(False, f"Kết nối thất bại: {exc}")


class DropList(QListWidget):
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        self.dragEnterEvent(event)

    def dropEvent(self, event):
        self.add_paths(url.toLocalFile() for url in event.mimeData().urls())
        event.acceptProposedAction()

    def add_paths(self, paths):
        existing = {self.item(i).text() for i in range(self.count())}
        for path in paths:
            if path and Path(path).is_file() and path not in existing:
                self.addItem(path)
                existing.add(path)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        cfg = load_config()
        self.timeout = cfg["timeout"]
        self.worker = None
        self.setWindowTitle("UDM_10 - Upload nhiều file")
        self.resize(600, 400)

        self.host = QLineEdit(cfg["host"])
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(cfg["port"])
        self.button = QPushButton("Kiểm tra kết nối")
        self.button.clicked.connect(self.check)
        self.files = DropList()
        self.status = QLabel("Chưa kết nối")

        top = QHBoxLayout()
        for widget in (QLabel("IP"), self.host, QLabel("Port"), self.port, self.button):
            top.addWidget(widget)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(QLabel("Kéo thả file vào đây:"))
        layout.addWidget(self.files)
        layout.addWidget(self.status)

    def check(self):
        self.button.setEnabled(False)
        self.status.setText("Đang kết nối...")
        self.worker = PingWorker(self.host.text().strip(), self.port.value(), self.timeout)
        self.worker.done.connect(lambda ok, text: self.status.setText(text))
        self.worker.finished.connect(lambda: self.button.setEnabled(True))
        self.worker.start()

    def closeEvent(self, event):
        if self.worker:
            self.worker.wait()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
