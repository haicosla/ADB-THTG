"""
sync_apply.py - Gộp phần CÀI ĐẶT LẺ nhận từ gói đồng bộ (dong_goi_dong_bo.py) vào cấu hình máy này.

Gói đồng bộ không ghi đè cả dashboard_settings.json (có đường dẫn LDPlayer riêng từng máy) mà bỏ các khoá được
chọn vào data/dong_bo_cho/<thời điểm>_<đích>.json. Lần mở app kế tiếp, apply_pending() ghi đè ĐÚNG các khoá đó
rồi xoá file chờ. Khoá không có trong gói giữ nguyên.
"""
import glob
import json
import os

import paths

PENDING_DIR = "dong_bo_cho"


def _gop_bien(cu, moi):
    """thay_the=True: lấy danh sách biến mới, giữ lại biến trong 'giu' của máy này.
    thay_the=False: chỉ thêm/cập nhật các biến trong gói (theo tên biến)."""
    nhan = {e.get("var"): e for e in moi["ds"]}
    if moi["thay_the"]:
        giu = [e for e in cu if e.get("var") in set(moi["giu"]) and e.get("var") not in nhan]
        return moi["ds"] + giu
    return [nhan.pop(e.get("var"), e) for e in cu] + list(nhan.values())


def apply_pending(target):
    """target = tên file trong data/ (dashboard_settings.json, config.json, variables.json). Không ném lỗi."""
    try:
        path = paths.resolve_data_path(target)
        pattern = os.path.join(os.path.dirname(os.path.abspath(path)), PENDING_DIR, "*_" + target)
        files = sorted(glob.glob(pattern))        # cũ trước, mới đè lên sau
        if not files:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            data = [] if target == "variables.json" else {}
        for name in files:
            with open(name, "r", encoding="utf-8") as f:
                moi = json.load(f)
            if target == "variables.json":
                data = _gop_bien(data, moi)
            else:
                data.update(moi)
        paths.save_json(path, data)
        for name in files:
            os.remove(name)
    except Exception as e:      # file hỏng -> giữ cấu hình cũ và file chờ, app vẫn mở bình thường
        print(f"Không áp dụng được cài đặt đồng bộ cho {target}: {e}")
