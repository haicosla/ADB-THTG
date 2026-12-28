"""
bots/ - TẤT CẢ bot auto (bước `auto_*`) + công cụ chạy riêng đi kèm bot.
Gọi từ code ngoài: `from bots.pig_bot import run_auto_pig_step`.
Chạy tay (đứng ở thư mục gốc dự án): `python -m bots.pig_bot anh.png` hoặc `python bots/pig_bot.py anh.png`.
Ảnh/log gỡ lỗi của mọi bot nằm trong bots/debug/<tên>/ (đường dẫn tương đối so với thư mục gốc, giống templates/).
"""
import os

DEBUG_ROOT = os.path.join("bots", "debug")

# ---- CỜ CHUNG "bot chụp ảnh" (ô tick ở Dashboard): tắt = MỌI bot không lưu ảnh debug khi chạy (ảnh kế hoạch/đọc bàn/crop số...). ----
# Mặc định BẬT (chạy tay `python bots/x_bot.py`, Studio...). Dashboard gọi `set_debug_images()`; biến môi trường THTG_DEBUG_IMAGES=0 để tắt
# cho tiến trình con (Studio mở từ Dashboard thừa hưởng). Chỉ ảnh DEBUG bị chặn - ảnh mẫu (templates/), log, file kết quả vẫn ghi như cũ.
_DEBUG_IMAGES = str(os.environ.get("THTG_DEBUG_IMAGES", "1")).strip().lower() not in ("0", "false", "no", "off")


def set_debug_images(on):
    """Bật/tắt lưu ảnh debug của mọi bot (thread-safe vì chỉ gán 1 bool). Đồng thời đặt biến môi trường cho tiến trình con."""
    global _DEBUG_IMAGES
    _DEBUG_IMAGES = bool(on)
    os.environ["THTG_DEBUG_IMAGES"] = "1" if _DEBUG_IMAGES else "0"


def debug_images_enabled():
    """True = bot được lưu ảnh debug (mặc định). Mỗi hàm lưu ảnh debug của bot gọi hàm này đầu tiên và bỏ qua nếu False."""
    return _DEBUG_IMAGES


def upgrade_data_dir():
    """Thư mục lưu file kết quả/CSV của bot Nâng Cấp Tối Ưu: bots/upgrade_data/ (trước đây nằm trong data/)."""
    return os.path.join("bots", "upgrade_data")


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
