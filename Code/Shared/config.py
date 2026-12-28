"""Đọc config.json; nếu chưa có thì dùng config.example.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_config() -> dict:
    path = ROOT / "config.json"
    if not path.exists():
        path = ROOT / "config.example.json"
    return json.loads(path.read_text(encoding="utf-8"))
