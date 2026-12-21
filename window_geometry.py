"""
window_geometry.py — Tự lưu & khôi phục VỊ TRÍ + KÍCH THƯỚC của mọi cửa sổ
Tkinter trong Dashboard (cửa sổ chính + mọi popup), theo TỪNG MÁY.

Lưu vào data/window_geometry.json (cùng chỗ với dashboard_settings.json,
accounts.json...) - file này KHÔNG nên đồng bộ/copy giữa các máy, vì mỗi
máy có độ phân giải màn hình khác nhau, nên bố cục "vừa mắt" của máy này
chưa chắc hợp với máy kia. Cứ để mỗi máy tự ghi đè theo cách người dùng
kéo/co giãn cửa sổ của MÁY ĐÓ.

CÁCH DÙNG cho 1 cửa sổ (root hoặc Toplevel) MỚI:

    import window_geometry as wg

    win = tk.Toplevel(self.root)
    wg.restore_geometry(win, "ten_rieng_cua_cua_so", default="640x480")
    win.title("...")
    ... (dựng các widget con như cũ) ...
    wg.autosave(win, "ten_rieng_cua_cua_so")

- `restore_geometry` nên gọi NGAY sau khi tạo Toplevel, TRƯỚC khi dựng
  widget con (đỡ giật/nhấp nháy) - thay cho dòng `win.geometry("WxH")`
  cũ. `default` là kích thước cũ (dùng khi CHƯA có gì được lưu, vd lần
  đầu mở trên 1 máy mới).
- `autosave` gọi 1 lần sau đó (thứ tự không quan trọng) - tự bắt MỌI cách
  đóng cửa sổ (bấm nút "Đóng" gọi win.destroy(), hay bấm nút X góc trên)
  và lưu lại vị trí/kích thước LÚC ĐÓNG, không cần sửa gì thêm ở nút
  Đóng/handler đã có sẵn.

Mỗi LOẠI cửa sổ dùng 1 `name` CỐ ĐỊNH trong file JSON. Các cửa sổ cùng loại
chỉ khác tiêu đề (vd '👤 Chọn TK' của từng giả lập, gán Giả Lập ↔ Tài Khoản của
từng lịch) phải dùng CHUNG 1 `name` - KHÔNG ghép tên giả lập/tên lịch vào `name`.
`LEGACY_PREFIXES` khai các khoá kiểu cũ (tạo theo tiêu đề) để lấy lại kích thước
đã lưu và dọn khỏi file.

Ngoài ra `restore_geometry` còn: đưa cửa sổ về trong màn hình nếu vị trí đã lưu
nằm ngoài (vd rút màn hình phụ), đặt giữa cửa sổ cha khi chưa lưu lần nào, và
phóng to lại nếu lần đóng trước đang phóng to. `single_window(name)` = decorator
cho hàm mở cửa sổ: cửa sổ đang mở thì chỉ đưa lên trước, không mở thêm bản nữa.
"""
import functools
import json
import re

import paths

GEOMETRY_PATH = paths.resolve_data_path("window_geometry.json")


# Khoá CHUNG cho các cửa sổ cùng loại.
PICK_ACCOUNTS = "pick_accounts"              # hộp '👤 Chọn TK' (mọi giả lập, mọi nơi mở)
PICK_ACTIVITIES = "pick_activities"          # hộp chọn Hoạt Động / soạn chuỗi bước (lịch, Hành Động Cuối, Nhóm, Sự Kiện)
ASSIGN_EMU_ACCOUNTS = "assign_emu_accounts"  # bảng gán Giả Lập ↔ Tài Khoản (hẹn giờ, chạy tay)

_OPEN = {}   # {name: cửa sổ đang mở gần nhất} - cho single_window()


def slug_name(prefix, title):
    """Tạo 1 `name` ổn định từ `prefix` (vd 'dialog') + `title` hiển thị
    của popup (vd 'Chọn Hành Động Để Chạy') - dùng cho các popup DÙNG
    CHUNG 1 hàm dựng giao diện nhưng hiển thị nội dung khác nhau tuỳ nơi
    gọi, để mỗi loại nội dung nhớ kích thước riêng của nó."""
    slug = re.sub(r"[^a-z0-9]+", "_", title.strip().lower()).strip("_")
    return f"{prefix}_{slug}" if slug else prefix


# {khoá mới: tiền tố các khoá cũ} - khoá cũ ghép từ tiêu đề nên mỗi giả lập/lịch 1 khoá riêng.
LEGACY_PREFIXES = {
    PICK_ACCOUNTS: (slug_name("multiselect", "Chọn Tài Khoản"),),
    PICK_ACTIVITIES: tuple(slug_name("multiselect", t) for t in
                           ("Chọn Hoạt Động", "Chọn Hành Động", "Hành Động Cuối", "Soạn")),
    ASSIGN_EMU_ACCOUNTS: ("gan_may_tk_", "run_assign_dialog"),
}


def _load_all():
    try:
        with open(GEOMETRY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


_GEO_RE = re.compile(r"^(\d+)x(\d+)([+-]-?\d+)([+-]-?\d+)$")


def _sane(geo):
    """False nếu chuỗi geometry vô lý (vd cửa sổ đang THU NHỎ trên Windows có
    toạ độ -32000, hoặc kích thước 1x1) - lưu vào sẽ làm lần mở sau hiện
    ra ngoài màn hình/không thấy đâu."""
    try:
        m = _GEO_RE.match(geo or "")
        if not m:
            return False
        w, h = int(m.group(1)), int(m.group(2))
        # Tk trả toạ độ âm dạng "+-32000" -> chuẩn hoá về "-32000" trước khi int().
        x = int(m.group(3).replace("+-", "-").replace("--", "-").lstrip("+"))
        y = int(m.group(4).replace("+-", "-").replace("--", "-").lstrip("+"))
        return w >= 100 and h >= 60 and -10000 < x < 20000 and -10000 < y < 20000
    except Exception:
        return False


def get_value(name, default=None):
    """Đọc 1 giá trị TUỲ Ý (dict/số/chuỗi) đã lưu bằng `set_value` cho `name` (vd kích thước các khung kéo giãn của
    cửa sổ chính) - cùng file với vị trí/kích thước cửa sổ, cũng theo TỪNG MÁY."""
    return _load_all().get(name, default)


def set_value(name, value):
    """Lưu 1 giá trị tuỳ ý (JSON được) cho `name`; xem `get_value`. Không bao giờ ném lỗi."""
    data = _load_all()
    data[name] = value
    try:
        paths.save_json(GEOMETRY_PATH, data, backup=False)
    except Exception:
        pass


def _save_one(name, geometry_str):
    if not _sane(geometry_str):
        return
    data = _load_all()
    # Lưu kích thước ở tỷ lệ 100% (chia lại theo "Tỷ Lệ Giao Diện"), lúc khôi phục geometry() tự nhân lại.
    try:
        import ui_scale
        geometry_str = ui_scale.unscale_geometry(geometry_str)
    except Exception:
        pass
    data[name] = geometry_str
    old = LEGACY_PREFIXES.get(name)
    if old:                                   # đã có khoá chung -> dọn các khoá cũ theo từng giả lập/lịch
        for k in [k for k in data if k.startswith(old)]:
            del data[k]
    try:
        paths.save_json(GEOMETRY_PATH, data, backup=False)
    except Exception:
        pass


def _screen_area(win):
    """(trái, trên, rộng, cao) của TOÀN BỘ các màn hình (Windows: gồm màn hình phụ)."""
    try:
        import ctypes
        m = ctypes.windll.user32.GetSystemMetrics
        x, y, w, h = m(76), m(77), m(78), m(79)      # SM_X/Y/CX/CYVIRTUALSCREEN
        if w > 0 and h > 0:
            return x, y, w, h
    except Exception:
        pass
    return 0, 0, win.winfo_screenwidth(), win.winfo_screenheight()


def _scaled(v):
    try:
        import ui_scale
        return ui_scale.S(v)
    except Exception:
        return v


def _center_on_parent(win, w, h):
    """(x, y) để cửa sổ cỡ w x h (pixel thật) nằm giữa cửa sổ cha; None nếu không có cha đang hiện."""
    parent = getattr(win, "master", None)
    if parent is None:
        return None
    top = parent.winfo_toplevel()
    if not top.winfo_viewable():
        return None
    sx, sy, sw, sh = _screen_area(win)
    x = top.winfo_rootx() + (top.winfo_width() - w) // 2
    y = top.winfo_rooty() + (top.winfo_height() - h) // 3
    x = max(sx, min(x, sx + sw - w))
    y = max(sy, min(y, sy + sh - h - 60))
    return x, y


def _fit_to_screen(win, geo):
    """Nếu vị trí trong `geo` khiến cửa sổ nằm ngoài màn hình (không còn chỗ nắm thanh tiêu đề) thì thay bằng
    vị trí giữa cửa sổ cha / giữa màn hình; ngược lại giữ nguyên chuỗi."""
    m = _GEO_RE.match(geo)
    if not m or not (m.group(3).startswith("+") and m.group(4).startswith("+")):
        return geo                                   # chỉ có kích thước, hoặc toạ độ tính từ mép phải/dưới
    w, h = int(m.group(1)), int(m.group(2))
    x, y = int(m.group(3)[1:]), int(m.group(4)[1:])
    sx, sy, sw, sh = _screen_area(win)
    sw_real = _scaled(w)
    if x + sw_real >= sx + 100 and x <= sx + sw - 100 and sy - 20 <= y <= sy + sh - 60:
        return geo
    rw, rh = min(sw_real, sw), min(_scaled(h), sh - 60)
    pos = _center_on_parent(win, rw, rh) or (max(0, (win.winfo_screenwidth() - rw) // 2),
                                             max(0, (win.winfo_screenheight() - rh) // 3))
    return f"{w}x{h}+{pos[0]}+{pos[1]}"


def center_on_parent(win):
    """Đặt 1 popup nhỏ TỰ CO theo nội dung (không lưu kích thước) vào giữa cửa sổ cha. Gọi sau khi dựng xong widget."""
    try:
        win.update_idletasks()
        pos = _center_on_parent(win, win.winfo_reqwidth(), win.winfo_reqheight())
        if pos:
            win.geometry(f"+{pos[0]}+{pos[1]}")
    except Exception:
        pass


def _zoom_when_shown(win):
    """Phóng to `win` ở lần HIỆN đầu tiên (không làm hiện sớm cửa sổ đang withdraw để dựng giao diện)."""
    done = []

    def _on_map(event):
        if event.widget is win and not done:
            done.append(True)

            def _zoom():
                try:
                    win.state("zoomed")
                except Exception:
                    pass
            win.after_idle(_zoom)

    win.bind("<Map>", _on_map, add="+")


def restore_geometry(win, name, default=None):
    """Áp lại vị trí+kích thước đã lưu cho `win` (nếu có) - dùng THAY cho
    `win.geometry("WxH")`. Chưa từng lưu -> dùng `default` (nếu có), đặt giữa cửa sổ cha."""
    data = _load_all()
    geo = data.get(name)
    if not _sane(geo):
        geo = None
        old = LEGACY_PREFIXES.get(name)
        if old:                                      # lấy lại kích thước đã lưu theo khoá kiểu cũ (mục mới nhất)
            found = [v for k, v in data.items() if k.startswith(old) and _sane(v)]
            geo = found[-1] if found else None
    try:
        if geo:
            geo = _fit_to_screen(win, geo)
        elif default:
            geo = default
            m = re.match(r"^(\d+)x(\d+)$", default)
            if m:
                pos = _center_on_parent(win, _scaled(int(m.group(1))), _scaled(int(m.group(2))))
                if pos:
                    geo = f"{default}+{pos[0]}+{pos[1]}"
    except Exception:
        geo = geo or default
    if geo:
        try:
            win.geometry(geo)
        except Exception:
            pass
    if data.get(name + "::max"):
        _zoom_when_shown(win)


def focus_existing(name):
    """Nếu cửa sổ loại `name` đang mở: hiện lại (kể cả đang thu nhỏ), đưa lên trước và trả True."""
    win = _OPEN.get(name)
    try:
        if win is None or not win.winfo_exists():
            return False
        if win.state() in ("iconic", "withdrawn"):
            win.deiconify()
        win.lift()
        win.focus_force()
        return True
    except Exception:
        return False


def single_window(name):
    """Decorator cho hàm mở cửa sổ (cửa sổ phải gọi `autosave(win, name)`): chỉ cho mở 1 bản."""
    def _wrap(fn):
        @functools.wraps(fn)
        def _open(*args, **kwargs):
            if focus_existing(name):
                return None
            return fn(*args, **kwargs)
        return _open
    return _wrap


def autosave(win, name, manage_close=True):
    """Tự lưu vị trí+kích thước của `win` mỗi khi nó bị đóng, bất kể đóng
    bằng nút X hay bằng 1 nút "Đóng"/"Huỷ" tự gọi win.destroy().

    `manage_close=True` (mặc định - dùng cho các popup CHƯA tự đặt sẵn
    handler riêng cho nút X): Tkinter tự đặt SẴN 1 handler mặc định cho
    WM_DELETE_WINDOW trỏ thẳng tới bản destroy() GỐC ngay lúc tạo cửa sổ
    (trước khi hàm này chạy) - nên chỉ ghi đè `win.destroy` thôi CHƯA đủ
    để bắt được nút X (handler mặc định đó không tra `win.destroy` lại
    mỗi lần bấm mà đã "chốt" sẵn bản gốc từ đầu) - vì vậy cần đặt lại
    handler cho WM_DELETE_WINDOW trỏ sang bản destroy MỚI (đã ghi đè).

    `manage_close=False`: dùng cho cửa sổ đã tự có handler riêng cho nút
    X (vd cửa sổ chính dashboard.py có `_on_close` riêng lo việc khác rồi
    mới gọi `self.root.destroy()`) - khi đó KHÔNG đụng tới protocol đã
    đặt, chỉ ghi đè `win.destroy`: vì handler riêng đó rồi cũng tự gọi
    `win.destroy()` (tra cứu lại thuộc tính mỗi lần gọi) nên vẫn lưu được
    bình thường mà không phá mất việc riêng của handler đó."""

    _OPEN[name] = win

    def _capture_and_destroy(_orig_destroy=win.destroy):
        try:
            state = win.state()
            if state == "zoomed":                    # giữ kích thước thường đã lưu, chỉ nhớ là đang phóng to
                set_value(name + "::max", True)
            elif state == "normal":
                _save_one(name, win.geometry())
                if get_value(name + "::max"):
                    set_value(name + "::max", False)
        except Exception:
            pass
        if _OPEN.get(name) is win:
            del _OPEN[name]
        _orig_destroy()

    win.destroy = _capture_and_destroy

    if manage_close:
        win.protocol("WM_DELETE_WINDOW", win.destroy)
