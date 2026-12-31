"""Lưu trữ và kiểm tra file upload phía Server (UDM_10) - Tuần 1.

Cách dùng trong server.py:

    session = UploadSession(name, size)   # kiểm tra + tạo file .part
    # ... gửi READY, rồi lặp:
    session.write(chunk)                  # đến khi session.remaining == 0
    saved_as = session.finish()           # đổi tên, gửi UPLOAD_OK

Mọi lỗi đều ném StorageError(code, reason) để gửi message ERROR.
Nếu mất kết nối hoặc timeout giữa chừng, gọi session.abort() để xóa .part.

Chưa làm (Tuần 2): kiểm tra SHA-256, đổi tên khi trùng, khóa đa luồng.
"""

import os
import uuid

from Code.Shared.config import ROOT, load_config

# Thư mục lưu file ở gốc repo (đã có trong .gitignore)
UPLOAD_DIR = str(ROOT / "uploads")
DEFAULT_MAX_FILE_SIZE = 524288000  # 500 MB

# Ký tự và tên mà hệ điều hành (nhất là Windows) không cho đặt
FORBIDDEN_CHARS = set('<>:"|?*')
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
RESERVED_NAMES |= {p + d for p in ("COM", "LPT") for d in "123456789¹²³"}
MAX_NAME_BYTES = 255


class StorageError(Exception):
    """Lỗi lưu trữ, mang theo mã lỗi của giao thức."""

    def __init__(self, code, reason):
        super().__init__(f"{code}: {reason}")
        self.code = code
        self.reason = reason


def _is_bad_name(name):
    """Trả về True nếu tên file không an toàn hoặc không hợp lệ."""
    if not name.strip():
        return True
    # Chống path traversal
    if "/" in name or "\\" in name or ".." in name:
        return True
    # Ký tự cấm và ký tự điều khiển (kể cả byte NUL)
    if any(c in FORBIDDEN_CHARS or ord(c) < 32 for c in name):
        return True
    # Windows tự cắt dấu chấm / khoảng trắng ở cuối tên
    if name.endswith((".", " ")):
        return True
    # Tên dành riêng, kể cả khi có đuôi (vd: con.txt)
    if name.split(".")[0].rstrip().upper() in RESERVED_NAMES:
        return True
    try:
        return len(name.encode("utf-8")) > MAX_NAME_BYTES
    except UnicodeEncodeError:  # chuỗi chứa ký tự Unicode hỏng
        return True


def validate_upload(name, size, max_file_size=None):
    """Kiểm tra name và size của UPLOAD_INIT.

    Trả về None nếu hợp lệ, ngược lại trả về tuple (code, reason).
    """
    if max_file_size is None:
        max_file_size = load_config().get("max_file_size", DEFAULT_MAX_FILE_SIZE)

    if not isinstance(name, str):
        return "BAD_REQUEST", "name phải là chuỗi"
    # bool là lớp con của int nên phải loại riêng
    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
        return "BAD_REQUEST", "size phải là số nguyên >= 0"
    if _is_bad_name(name):
        return "BAD_NAME", "Tên file không hợp lệ"
    if size > max_file_size:
        return "TOO_LARGE", f"File vượt quá {max_file_size} byte"
    return None


class UploadSession:
    """Một phiên upload: mỗi kết nối dùng một đối tượng và một file .part riêng."""

    def __init__(self, name, size, upload_dir=UPLOAD_DIR, max_file_size=None):
        error = validate_upload(name, size, max_file_size)
        if error:
            raise StorageError(*error)

        self.name = name
        self.size = size
        self.received = 0
        self.final_path = os.path.join(upload_dir, name)
        # Tên tạm ngẫu nhiên: hai kết nối không bao giờ đụng nhau
        self.part_path = os.path.join(upload_dir, uuid.uuid4().hex + ".part")
        self._file = None

        try:
            os.makedirs(upload_dir, exist_ok=True)
            self._file = open(self.part_path, "xb")
        except OSError as e:
            raise StorageError("SERVER_ERROR", "Không tạo được file tạm") from e

    @property
    def remaining(self):
        """Số byte còn thiếu; server dùng để giới hạn recv()."""
        return self.size - self.received

    def write(self, chunk):
        """Ghi nối một mảnh dữ liệu nhị phân vào file .part."""
        if self._file is None:
            raise StorageError("SERVER_ERROR", "Phiên upload đã đóng")
        if len(chunk) > self.remaining:
            self.abort()
            raise StorageError("BAD_REQUEST", "Nhận nhiều byte hơn size đã khai báo")
        try:
            self._file.write(chunk)
        except OSError as e:
            self.abort()
            raise StorageError("SERVER_ERROR", "Không ghi được file") from e
        self.received += len(chunk)

    def finish(self):
        """Đóng .part, đổi thành tên chính thức và trả về saved_as."""
        if self._file is None:
            raise StorageError("SERVER_ERROR", "Phiên upload đã đóng")
        if self.remaining:
            self.abort()
            raise StorageError("BAD_REQUEST", "Chưa nhận đủ dữ liệu")
        try:
            self._file.close()  # đóng trước khi đổi tên (bắt buộc trên Windows)
            # Giao thức cấm ghi đè. Tuần 2 sẽ thay bằng "ten (1)" có lock
            if os.path.exists(self.final_path):
                raise FileExistsError(self.final_path)
            os.rename(self.part_path, self.final_path)
        except FileExistsError as e:
            self.abort()
            raise StorageError("SERVER_ERROR", "File đã tồn tại trên Server") from e
        except OSError as e:
            self.abort()
            raise StorageError("SERVER_ERROR", "Không lưu được file") from e
        self._file = None
        return self.name

    def abort(self):
        """Hủy phiên và xóa .part. Gọi nhiều lần hoặc sau finish() đều an toàn."""
        if self._file is None:
            return
        file, self._file = self._file, None
        try:
            file.close()
        except OSError:
            pass  # đĩa đầy có thể làm close() lỗi, vẫn phải xóa .part
        try:
            os.remove(self.part_path)
        except FileNotFoundError:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        # Rời khối with mà chưa finish() thì tự dọn file tạm
        self.abort()
        return False
