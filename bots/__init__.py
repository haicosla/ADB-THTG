"""
bots/ - TẤT CẢ bot auto (bước `auto_*`) + công cụ chạy riêng đi kèm bot.
Gọi từ code ngoài: `from bots.pig_bot import run_auto_pig_step`.
Chạy tay (đứng ở thư mục gốc dự án): `python -m bots.pig_bot anh.png` hoặc `python bots/pig_bot.py anh.png`.
Ảnh/log gỡ lỗi của mọi bot nằm trong bots/debug/<tên>/ (đường dẫn tương đối so với thư mục gốc, giống templates/).
"""
import os

DEBUG_ROOT = os.path.join("bots", "debug")


def debug_path(name):
    """Thư mục debug của 1 bot: bots/debug/<name>."""
    return os.path.join(DEBUG_ROOT, name)


def migrate_old_files(root=None):
    """Chuyển thư mục debug_* và animal_defaults.json KIỂU CŨ ở thư mục gốc vào bots/ (giữ tham số đã hiệu chỉnh, vd pig_params.json).
    Đích đã có thì để nguyên bản cũ. Không bao giờ ném lỗi."""
    root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    moves = [("debug_" + n, debug_path(n)) for n in ("ads", "animal", "candy", "cells", "delivery", "fake", "merge2048", "phs",
                                                      "pig", "thtg", "upgrade", "vohau", "xiangqi")]
    moves.append(("animal_defaults.json", os.path.join("bots", "animal_defaults.json")))
    for old, new in moves:
        src, dst = os.path.join(root, old), os.path.join(root, new)
        try:
            if os.path.exists(src) and not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.rename(src, dst)
        except OSError:
            pass


migrate_old_files()
