# -*- coding: utf-8 -*-
"""
reader_lab.py - BẢN THỬ RIÊNG (không đụng vào upgrade_bot.py) để kiểm tra 2 việc:
  (A) ĐỌC SỐ VÉ / GIÁ bằng ẢNH MẪU (so khớp mẫu ký tự), không dùng OCR Tesseract (hay rụng/nhầm chữ số: 295.5k -> 2.94k, 882.2k -> 382.2k, 11.24k -> 2.4k).
  (B) MỨC TĂNG THU NHẬP: đo số '+tăng' hiện lên theo THỜI GIAN sau khi bấm 'Tăng cấp' để biết nên chụp sau bao lâu, rồi thử chụp ĐÚNG 1 LẦN ở độ trễ đã chọn xem có đọc đúng không.

CÀI: pip install opencv-python numpy      (pytesseract chỉ cần nếu muốn so với --engine tess)
ADB: máy tính có `adb` trong PATH (hoặc --adb đường_dẫn), giả lập đã bật ADB; nhiều giả lập thì thêm --serial 127.0.0.1:5555

------------------------------------------------------------------------------------------------------------------------------------
A) ĐỌC SỐ BẰNG ẢNH MẪU
 1. Chụp/cắt ảnh VÙNG SỐ (gồm cả icon vé bên trái càng tốt, ví dụ ô '142.5k' + icon vé) rồi ĐẶT TÊN FILE = giá trị thật:
        142.5k.png            11.24k.png            1760.png          3864_16.98k.png   (dấu / viết thành _ vì tên file không có /)
    Muốn bot nhận cả LOẠI VÉ: đặt tên  <loại>=<giá trị>.png , ví dụ  xanh=142.5k.png   do=961.2k.png   hong=295.5k.png   (loại vé = màu icon)
    Cùng 1 giá trị có nhiều ảnh thì thêm #2: xanh=142.5k#2.png.  Cần đủ MỌI ký tự sẽ gặp: 0-9 . k t r / +  (t,r của 'tr' triệu). Mỗi ký tự có >= 2-3 mẫu là tốt.
 2. python reader_lab.py learn  thu_muc_anh_mau            -> tạo reader_lib.pkl (báo ảnh nào tách chữ không khớp với tên file)
 3. python reader_lab.py eval   thu_muc_anh_mau            -> kiểm tra chéo (bỏ từng ảnh ra, đọc lại bằng các ảnh còn lại): cho biết ĐỌC ĐÚNG bao nhiêu %
 4. python reader_lab.py read   anh_moi.png  (hoặc thư mục) -> in số đọc được + độ tin cậy; --debug-dir dbg lưu ảnh tách ký tự để xem
 5. python reader_lab.py live --box X Y W H                 -> chụp màn hình giả lập (ADB) và đọc số trong khung X,Y,W,H (pixel màn hình)
    Đọc KHÔNG chắc (tách chữ lạ / ký tự không giống mẫu) thì trả '?' + ok=False thay vì đoán sai.

B) MỨC TĂNG THU NHẬP THEO THỜI GIAN
 0. python reader_lab.py snap --out snap.png                -> chụp màn hình, mở ảnh bằng Paint để lấy toạ độ nút 'Tăng cấp' (--tap) và khung chữ '+tăng' (--box X Y W H)
 1. python reader_lab.py gain-timeline --tap X Y --box X Y W H [--duration 4]
       bấm 1 lần rồi chụp liên tục, in BẢNG: thời điểm (giây sau bấm) -> số đọc được. Cuối bảng gợi ý: số đứng yên từ giây nào tới giây nào, nên chụp sau bao lâu.
       Mọi khung cắt lưu ở gain_out/ (đặt tên theo thời điểm) -> chọn khung số ĐỨNG YÊN, đổi tên thành giá trị thật (vd +95.2k.png) cho vào thu_muc_anh_mau để học chữ của banner.
 2. python reader_lab.py gain-verify --tap X Y --box X Y W H --delay 1.6 --trials 5 [--expect 95.2k]
       mỗi lần: bấm -> chờ --delay giây -> chụp ĐÚNG 1 LẦN -> đọc 1 lần; cuối in đúng/sai. (Mức tăng mỗi cấp của 1 hàng là CỐ ĐỊNH nên 5 lần phải ra cùng 1 số.)
       Chỉnh --delay rồi chạy lại tới khi 5/5 đúng. Nhớ: mỗi lần bấm là TỐN VÉ và lên 1 cấp thật.
Dùng chung: --lib reader_lib.pkl (mặc định), --lib gain_lib.pkl nếu muốn thư viện riêng cho chữ banner, --engine tpl|tess (tess = Tesseract, để so sánh).
"""
import argparse
import glob
import os
import pickle
import re
import subprocess
import sys
import time
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

PW, PH = 24, 32                  # kích thước mẫu chuẩn hoá của 1 ký tự
NORM_H = 64                      # dự phòng khi không đo được chữ: chuẩn hoá chiều cao ảnh về cỡ này
TEXT_H = 36                      # chiều cao chữ chuẩn (px) sau khi co giãn
T_ACCEPT = 0.60                  # khoảng cách tối đa để nhận 1 thành phần là ký tự
M_MIN = 0.06                     # chênh lệch tối thiểu giữa ký tự giống nhất và giống nhì (thấp hơn = không chắc)


# ------------------------------------------------------------------------------------------------ ảnh
def imread(path: str):
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)


def imwrite(path: str, img) -> None:
    ext = os.path.splitext(path)[1] or ".png"
    ok, buf = cv2.imencode(ext, img)
    if ok:
        buf.tofile(path)


def _bg_color(img) -> np.ndarray:
    q = (img // 16).reshape(-1, 3).astype(np.int32)
    key = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    vals, cnt = np.unique(key, return_counts=True)
    sel = key == vals[cnt.argmax()]
    return img.reshape(-1, 3)[sel].mean(0)


class Comp:
    __slots__ = ("x", "y", "w", "h", "mask")

    def __init__(self, x, y, w, h, mask):
        self.x, self.y, self.w, self.h, self.mask = int(x), int(y), int(w), int(h), mask


def _components(mask) -> List[Comp]:
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    H, W = mask.shape
    out = []
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if a < 6 or a > 0.45 * H * W:
            continue
        out.append(Comp(x, y, w, h, (lab[y:y + h, x:x + w] == i).astype(np.uint8)))
    out.sort(key=lambda c: c.x)
    return out


def _score(comps: List[Comp], H: int) -> float:
    tall = [c for c in comps if c.h >= 0.30 * H]
    if len(tall) < 2:
        return 0.1 * len(tall)
    hm = float(np.median([c.h for c in tall]))
    good = [c for c in tall if 0.6 * hm <= c.h <= 1.5 * hm]
    return len(good) - 0.3 * sum(1 for c in comps if c.h < 0.15 * H)


def _segment(img) -> Tuple[List[Comp], np.ndarray, str]:
    """Tách nền/chữ: thử 3 cách (khác màu nền, sáng, tối), chọn cách ra nhiều thành phần cao đều nhau nhất."""
    H = img.shape[0]
    cands = []
    bg = _bg_color(img)
    d = np.linalg.norm(img.astype(np.float32) - bg, axis=2)
    if d.max() >= 40:
        d8 = np.clip(d * (255.0 / max(float(d.max()), 1.0)), 0, 255).astype(np.uint8)
        t, _ = cv2.threshold(d8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        cands.append(("dist", (d8 > t).astype(np.uint8)))
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    t, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cands.append(("bright", (g > t).astype(np.uint8)))
    cands.append(("dark", (g <= t).astype(np.uint8)))
    best = None
    for name, m in cands:
        comps = _components(m)
        s = _score(comps, H)
        if best is None or s > best[0] + 1e-9:
            best = (s, name, m, comps)
    return best[3], best[2], best[1]


def _ref(comps: List[Comp]) -> Tuple[float, float]:
    mx = max(c.h for c in comps)
    big = [c for c in comps if c.h >= 0.5 * mx]
    return float(np.median([c.h for c in big])), float(np.median([c.y + c.h for c in big]))


def _split(c: Comp, n: int) -> List[Comp]:
    cols = c.mask.sum(0).astype(float)
    cuts = []
    for i in range(1, n):
        ctr = int(round(i * c.w / n))
        rad = max(1, int(0.35 * c.w / n))
        lo, hi = max(1, ctr - rad), min(c.w - 1, ctr + rad)
        if hi < lo:
            continue
        cuts.append(lo + int(np.argmin(cols[lo:hi + 1])))
    xs = [0] + cuts + [c.w]
    parts = []
    for a, b in zip(xs, xs[1:]):
        if b - a < 2:
            continue
        sub = c.mask[:, a:b]
        ys = np.where(sub.any(1))[0]
        if len(ys) == 0:
            continue
        y0, y1 = int(ys[0]), int(ys[-1]) + 1
        parts.append(Comp(c.x + a, c.y + y0, b - a, y1 - y0, sub[y0:y1].copy()))
    return parts


def _split_wide(comps: List[Comp], hm: float, thr: float = 0.95) -> Tuple[List[Comp], int]:
    """Chữ DÍNH nhau (2 chữ số liền thành 1 mảng rộng) -> cắt ở chỗ mảng mỏng nhất."""
    out, n_split = [], 0
    for c in comps:
        if c.w > thr * hm and c.h > 0.5 * hm:
            n = max(2, int(round(c.w / (0.62 * hm))))
            parts = _split(c, n)
            if len(parts) >= 2:
                out.extend(parts)
                n_split += 1
                continue
        out.append(c)
    return out, n_split


def _patch(mask) -> np.ndarray:
    h, w = mask.shape
    s = min(PW / w, PH / h)
    nw, nh = max(1, int(round(w * s))), max(1, int(round(h * s)))
    r = cv2.resize(mask.astype(np.float32), (nw, nh), interpolation=cv2.INTER_AREA)
    p = np.zeros((PH, PW), np.float32)
    y0, x0 = (PH - nh) // 2, (PW - nw) // 2
    p[y0:y0 + nh, x0:x0 + nw] = r
    p = cv2.GaussianBlur(p, (3, 3), 0.8)
    p -= p.mean()
    return p / (float(np.linalg.norm(p)) + 1e-6)


def _feat(c: Comp, hm: float, base: float) -> Tuple[float, float, float]:
    return c.h / hm, c.w / hm, (c.y + c.h - base) / hm


def _prep(img):
    """Co giãn ảnh để CHỮ cao ~TEXT_H px (không phụ thuộc lề ảnh cắt): đo chiều cao chữ ở cỡ gốc rồi quy về cỡ chuẩn."""
    h = img.shape[0]
    s = NORM_H / float(max(h, 1))
    try:
        comps, _m, _how = _segment(img)
        if len(comps) >= 2:
            s = TEXT_H / max(_ref(comps)[0], 1.0)
    except Exception:
        pass
    s = min(max(s, 0.5), 6.0)
    if abs(s - 1.0) > 0.12:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    return img


def _lab_mean(img, comps: List[Comp]) -> Optional[np.ndarray]:
    if not comps:
        return None
    x0, y0 = min(c.x for c in comps), min(c.y for c in comps)
    x1, y1 = max(c.x + c.w for c in comps), max(c.y + c.h for c in comps)
    m = np.zeros(img.shape[:2], np.uint8)
    for c in comps:
        m[c.y:c.y + c.h, c.x:c.x + c.w] |= c.mask
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    sel = m[y0:y1, x0:x1] > 0
    if sel.sum() == 0:
        return None
    return lab[y0:y1, x0:x1][sel].mean(0)


# ------------------------------------------------------------------------------------------------ thư viện mẫu
class Library:
    def __init__(self):
        self.chars: Dict[str, List[Tuple[np.ndarray, float, float, float]]] = {}
        self.icons: Dict[str, List[np.ndarray]] = {}            # loại vé -> các màu trung bình (Lab) của icon

    def add_char(self, ch, patch, feat):
        self.chars.setdefault(ch, []).append((patch, feat[0], feat[1], feat[2]))

    def add_icon(self, name, lab):
        if lab is not None:
            self.icons.setdefault(name, []).append(lab)

    def save(self, path):
        with open(path, "wb") as f:
            pickle.dump({"chars": self.chars, "icons": self.icons}, f)

    @staticmethod
    def load(path) -> "Library":
        lib = Library()
        with open(path, "rb") as f:
            d = pickle.load(f)
        lib.chars, lib.icons = d["chars"], d["icons"]
        return lib

    def match(self, c: Comp, hm: float, base: float):
        """-> (ký tự giống nhất, khoảng cách, ký tự giống nhì, khoảng cách nhì)"""
        hr, wr, bt = _feat(c, hm, base)
        if "." in self.chars and hr <= 0.45 and wr <= 0.45 and bt >= -0.25:
            return ".", 0.0, "?", 9.0                       # dấu chấm: rất nhỏ + sát đường đáy, không chữ nào giống -> nhận theo hình học (so mẫu 5x5 px dao động)
        p = _patch(c.mask)
        best: Dict[str, float] = {}
        for ch, lst in self.chars.items():
            for (tp, thr, twr, tbt) in lst:
                d = (1.0 - float(np.sum(p * tp))) + 0.7 * abs(thr - hr) + 0.5 * abs(twr - wr) + 0.5 * abs(tbt - bt)
                if ch not in best or d < best[ch]:
                    best[ch] = d
        order = sorted(best.items(), key=lambda kv: kv[1])
        if not order:
            return "?", 9.0, "?", 9.0
        b1 = order[0]
        rest = [o for o in order[1:] if (o[0] == "#") == (b1[0] == "#")]   # giống nhì tính trong cùng nhóm (chữ với chữ), mảnh icon '#' không làm chữ bị 'dễ nhầm'
        b2 = rest[0] if rest else ("?", 9.0)
        return b1[0], b1[1], b2[0], b2[1]

    def icon_type(self, lab) -> Tuple[Optional[str], float]:
        if lab is None or not self.icons:
            return None, 0.0
        res = sorted(((float(min(np.linalg.norm(lab - m) for m in ms)), n) for n, ms in self.icons.items()))
        d1 = res[0][0]
        d2 = res[1][0] if len(res) > 1 else d1 + 50.0
        return res[0][1], d2 - d1


# ------------------------------------------------------------------------------------------------ định dạng số
def parse_amount(text: str) -> Optional[float]:
    t = text.strip().lstrip("+").replace("?", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(k|tr)?", t)
    if not m:
        return None
    v = float(m.group(1))
    if m.group(2) == "k":
        v *= 1e3
    elif m.group(2) == "tr":
        v *= 1e6
    elif "." in m.group(1):
        return None                                     # số thô không có dấu chấm
    return v


def fmt_amount(v: float) -> str:
    """95200 -> '95.2k', 1890000 -> '1.89tr', 1760 -> '1760' (cùng kiểu game hiện, để gõ vào --expect)."""
    if v >= 1e6:
        return f"{v / 1e6:.4g}tr"
    if v >= 1e4:
        return f"{v / 1e3:.4g}k"
    return f"{v:.0f}"


def plausible(text: str) -> bool:
    """Game hiện 3-4 chữ số có nghĩa: 1760 | 8858 | 15.57k | 142.5k | 5.04tr | 55.74tr | 1.89tr."""
    t = text.lstrip("+")
    m = re.fullmatch(r"(\d+)(?:\.(\d+))?(k|tr)?", t)
    if not m:
        return False
    ip, fp, suf = m.group(1), m.group(2) or "", m.group(3)
    if suf is None:
        return not fp and len(ip) <= 4
    return 1 <= len(ip) <= 3 and 1 <= len(ip) + len(fp) <= 4 and (len(fp) >= 1 or len(ip) == 3 or True) and ip[0] != "0"


class Result:
    def __init__(self):
        self.text = ""
        self.value: Optional[float] = None
        self.pair: Optional[Tuple[Optional[float], Optional[float]]] = None
        self.ok = False
        self.conf = 0.0
        self.icon: Optional[str] = None
        self.reason = ""
        self.debug_img = None

    def __str__(self):
        v = "?" if self.value is None and self.pair is None else (f"{self.value:g}" if self.pair is None else f"{self.pair[0]:g} / {self.pair[1]:g}" if None not in self.pair else str(self.pair))
        ic = f" vé={self.icon}" if self.icon else ""
        return f"'{self.text}' -> {v}{ic}  tin cậy={self.conf:.2f}  {'OK' if self.ok else 'KHÔNG CHẮC: ' + self.reason}"


def read_image(lib: Library, img, want_debug: bool = False) -> Result:
    r = Result()
    img = _prep(img)
    comps, mask, how = _segment(img)
    if len(comps) < 1:
        r.reason = "không tách được ký tự nào"
        return r
    hm, base = _ref(comps)
    comps, _ns = _split_wide(comps, hm)
    hm, base = _ref(comps)
    info = []
    for c in comps:
        ch, d1, ch2, d2 = lib.match(c, hm, base)
        info.append((c, ch, d1, ch2, d2))
    first = next((i for i, t in enumerate(info) if t[2] <= T_ACCEPT and t[1] != "#"), None)
    if first is None:
        r.reason = "không ký tự nào giống mẫu"
        return r
    icon_comps = [t[0] for t in info if t[1] == "#" and t[2] <= T_ACCEPT]
    icon_comps += [t[0] for t in info[:first] if t[1] != "#"]           # thành phần lạ nằm bên trái chữ đầu tiên cũng coi là icon (loại vé chưa học)
    chars, bad, margins = [], [], []
    for (c, ch, d1, ch2, d2) in info[first:]:
        if ch == "#" and d1 <= T_ACCEPT:
            continue
        if d1 > T_ACCEPT:
            chars.append("?")
            bad.append(f"thành phần lạ ở x={c.x} (khoảng cách {d1:.2f})")
            continue
        chars.append(ch)
        margins.append(d2 - d1)
        if d2 - d1 < M_MIN:
            bad.append(f"'{ch}' dễ nhầm với '{ch2}' (chênh {d2 - d1:.2f}) ở x={c.x}")
    r.text = "".join(chars)
    r.conf = min(margins) if margins else 0.0
    if "/" in r.text:
        a, _, b = r.text.partition("/")
        r.pair = (parse_amount(a), parse_amount(b))
        okfmt = r.pair[0] is not None and r.pair[1] is not None and plausible(a) and plausible(b)
    else:
        r.value = parse_amount(r.text)
        okfmt = r.value is not None and plausible(r.text)
    if not okfmt and "?" not in r.text:
        bad.append("định dạng số không hợp lệ")
    r.ok = not bad and okfmt
    r.reason = "; ".join(bad)
    if icon_comps:
        r.icon, _gap = lib.icon_type(_lab_mean(img, icon_comps))
    if want_debug:
        dbg = img.copy()
        for (c, ch, d1, _c2, _d2) in info:
            col = (0, 160, 0) if d1 <= T_ACCEPT else (0, 0, 255)
            cv2.rectangle(dbg, (c.x, c.y), (c.x + c.w, c.y + c.h), col, 1)
            cv2.putText(dbg, ch if d1 <= T_ACCEPT else "?", (c.x, max(10, c.y - 2)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1)
        r.debug_img = dbg
    return r


# ------------------------------------------------------------------------------------------------ học từ ảnh mẫu
def parse_name(path: str) -> Tuple[Optional[str], str]:
    stem = os.path.splitext(os.path.basename(path))[0]
    stem = stem.split("#")[0]
    kind = None
    if "=" in stem:
        kind, stem = stem.split("=", 1)
    return kind, stem.replace("_", "/")


def learn_one(lib: Library, img, label: str, kind: Optional[str], name: str, log=print) -> bool:
    img = _prep(img)
    comps, _m, _how = _segment(img)
    if not comps:
        log(f"  [bỏ] {name}: không tách được ký tự")
        return False
    hm, base = _ref(comps)
    comps, _ns = _split_wide(comps, hm)
    hm, base = _ref(comps)
    n_lab = len(label)
    if len(comps) < n_lab:
        log(f"  [bỏ] {name}: tách được {len(comps)} thành phần nhưng tên file có {n_lab} ký tự ('{label}') - chữ dính nhau / cắt thiếu, cắt lại ảnh hoặc chụp lại")
        return False
    chars_c = comps[len(comps) - n_lab:]                 # n_lab thành phần BÊN PHẢI là chữ, còn lại bên trái là icon
    icon_c = comps[:len(comps) - n_lab]
    for c, ch in zip(chars_c, label):
        lib.add_char(ch, _patch(c.mask), _feat(c, hm, base))
    for c in icon_c:
        lib.add_char("#", _patch(c.mask), _feat(c, hm, base))      # mảnh của icon vé = lớp '#': đọc số sẽ loại ra chắc chắn, không nhầm thành chữ
    if kind and icon_c:
        lib.add_icon(kind, _lab_mean(img, icon_c))
    elif kind and not icon_c:
        log(f"  [lưu ý] {name}: có loại vé '{kind}' nhưng ảnh không có icon bên trái nên không học được màu vé")
    return True


def list_samples(folder: str) -> List[str]:
    fs = []
    for ext in ("png", "jpg", "jpeg", "bmp"):
        fs += glob.glob(os.path.join(folder, f"*.{ext}"))
    return sorted(fs)


def build_library(files: List[str], log=print, skip: Optional[str] = None) -> Library:
    lib = Library()
    for f in files:
        if skip is not None and f == skip:
            continue
        img = imread(f)
        if img is None:
            log(f"  [bỏ] không mở được {f}")
            continue
        kind, label = parse_name(f)
        learn_one(lib, img, label, kind, os.path.basename(f), log)
    return lib


# ------------------------------------------------------------------------------------------------ ADB
class Adb:
    def __init__(self, serial: Optional[str] = None, adb: str = "adb"):
        self.serial, self.adb = serial, adb

    def _cmd(self, *a):
        return [self.adb] + (["-s", self.serial] if self.serial else []) + list(a)

    def tap(self, x: float, y: float):
        subprocess.run(self._cmd("shell", "input", "tap", str(int(x)), str(int(y))), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)

    def shot(self):
        """Chụp màn hình dạng RAW (nhanh hơn PNG); lỗi thì lùi về PNG."""
        try:
            data = subprocess.run(self._cmd("exec-out", "screencap"), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15).stdout
            if len(data) > 16:
                w, h = int(np.frombuffer(data[:4], "<u4")[0]), int(np.frombuffer(data[4:8], "<u4")[0])
                hdr = len(data) - w * h * 4
                if 0 < w < 10000 and 0 < h < 10000 and hdr in (12, 16):
                    arr = np.frombuffer(data[hdr:], np.uint8).reshape(h, w, 4)[:, :, :3]
                    return np.ascontiguousarray(arr[:, :, ::-1])
        except Exception:
            pass
        data = subprocess.run(self._cmd("exec-out", "screencap", "-p"), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15).stdout
        return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)


def crop_box(fr, box):
    x, y, w, h = box
    return fr[max(0, y):y + h, max(0, x):x + w]


def tess_read(img) -> Tuple[str, Optional[float]]:
    try:
        import pytesseract
    except Exception:
        return "(chưa cài pytesseract)", None
    g = cv2.cvtColor(_prep(img), cv2.COLOR_BGR2GRAY)
    best = ""
    for inv in (False, True):
        gg = 255 - g if inv else g
        txt = pytesseract.image_to_string(gg, config="--psm 7 -c tessedit_char_whitelist=0123456789.ktr/+").strip().rstrip(".")
        if txt:
            best = txt
            if parse_amount(txt) is not None:
                break
    return best, parse_amount(best)


def read_any(engine: str, lib: Optional[Library], img) -> Tuple[str, Optional[float], str]:
    """-> (chuỗi, giá trị, ghi chú)"""
    if engine == "tess":
        t, v = tess_read(img)
        return t, v, ""
    r = read_image(lib, img)
    v = r.value if r.pair is None else (r.pair[1] if r.pair else None)
    return r.text, (v if r.ok else None), ("" if r.ok else "không chắc")


# ------------------------------------------------------------------------------------------------ lệnh
def need_lib(path: str) -> Library:
    if not os.path.exists(path):
        sys.exit(f"Chưa có thư viện mẫu '{path}'. Chạy trước:  python reader_lab.py learn thu_muc_anh_mau --lib {path}")
    return Library.load(path)


def cmd_learn(a):
    files = list_samples(a.folder)
    if not files:
        sys.exit(f"Không có ảnh trong {a.folder}")
    lib = build_library(files)
    chars = {k: len(v) for k, v in sorted(lib.chars.items())}
    print("Mẫu ký tự đã học:", " ".join(f"'{k}'×{v}" for k, v in chars.items()))
    missing = [c for c in "0123456789.ktr" if c not in lib.chars]
    if missing:
        print("THIẾU mẫu cho:", " ".join(f"'{c}'" for c in missing), "-> thêm ảnh chứa các ký tự này")
    few = [k for k, v in chars.items() if v < 2]
    if few:
        print("Mới có 1 mẫu (nên >= 2-3):", " ".join(f"'{c}'" for c in few))
    if lib.icons:
        print("Loại vé đã học:", ", ".join(f"{k}×{len(v)}" for k, v in lib.icons.items()))
    lib.save(a.lib)
    print("Đã lưu", a.lib)


def cmd_read(a):
    lib = need_lib(a.lib)
    paths = list_samples(a.target) if os.path.isdir(a.target) else [a.target]
    if a.debug_dir:
        os.makedirs(a.debug_dir, exist_ok=True)
    for p in paths:
        img = imread(p)
        if img is None:
            print(f"{p}: không mở được")
            continue
        r = read_image(lib, img, want_debug=bool(a.debug_dir))
        extra = ""
        if a.engine == "tess":
            extra = f"   | Tesseract: {tess_read(img)[0]!r}"
        print(f"{os.path.basename(p)}: {r}{extra}")
        if a.debug_dir and r.debug_img is not None:
            imwrite(os.path.join(a.debug_dir, os.path.splitext(os.path.basename(p))[0] + "_seg.png"), r.debug_img)


def cmd_eval(a):
    files = list_samples(a.folder)
    if len(files) < 3:
        sys.exit("Cần ít nhất vài ảnh mẫu để kiểm tra chéo")
    right = wrong = unsure = 0
    for f in files:
        kind, label = parse_name(f)
        img = imread(f)
        lib = build_library(files, log=lambda *_: None, skip=f)
        r = read_image(lib, img)
        if not r.ok:
            unsure += 1
            print(f"  ? {os.path.basename(f)}: thật '{label}' - đọc '{r.text}' KHÔNG CHẮC ({r.reason})")
        elif r.text == label:
            right += 1
        else:
            wrong += 1
            print(f"  X {os.path.basename(f)}: thật '{label}' - đọc '{r.text}' (SAI mà vẫn tin!)")
    n = len(files)
    print(f"\nKiểm tra chéo {n} ảnh: ĐÚNG {right} ({right * 100 // n}%), KHÔNG CHẮC {unsure} (bot sẽ đọc lại), SAI {wrong}")
    print("Quan trọng nhất: SAI phải = 0. 'Không chắc' chấp nhận được (bot chụp/đọc lại), nhưng thêm mẫu cho các ký tự bị báo dễ nhầm.")


def cmd_snap(a):
    fr = Adb(a.serial, a.adb).shot()
    if fr is None:
        sys.exit("Không chụp được màn hình (adb devices?)")
    imwrite(a.out, fr)
    print(f"Đã lưu {a.out}  ({fr.shape[1]}x{fr.shape[0]} px). Mở bằng Paint: toạ độ con trỏ = (x, y) pixel để điền --tap / --box")


def cmd_live(a):
    lib = need_lib(a.lib)
    fr = Adb(a.serial, a.adb).shot()
    if fr is None:
        sys.exit("Không chụp được màn hình")
    crop = crop_box(fr, a.box)
    imwrite("live_crop.png", crop)
    print(read_image(lib, crop))
    print("(khung cắt lưu ở live_crop.png - nếu đọc sai, đặt tên file = giá trị thật rồi cho vào thư mục mẫu)")


def _load_gain_lib(a) -> Optional[Library]:
    if a.engine == "tess":
        return None
    return need_lib(a.lib)


def cmd_gain_timeline(a):
    adb = Adb(a.serial, a.adb)
    lib = _load_gain_lib(a)
    os.makedirs(a.out, exist_ok=True)
    if adb.shot() is None:
        sys.exit("Không chụp được màn hình")
    adb.tap(*a.tap)
    t0 = time.perf_counter()
    frames = []
    while time.perf_counter() - t0 < a.duration:
        ts = time.perf_counter()
        fr = adb.shot()
        te = time.perf_counter()
        if fr is None:
            continue
        frames.append(((ts + te) / 2 - t0, crop_box(fr, a.box)))
    print(f"Chụp được {len(frames)} khung trong {a.duration:g}s (mỗi khung ~{a.duration / max(1, len(frames)):.2f}s) - tốc độ chụp là giới hạn độ chính xác của thời điểm\n")
    print(f"{'giây':>6}  {'đọc được':<14} {'giá trị':>12}  ghi chú")
    series = []
    for t, cr in frames:
        imwrite(os.path.join(a.out, f"t{t:05.2f}s.png"), cr)
        txt, v, note = read_any(a.engine, lib, cr)
        series.append((t, txt, v))
        print(f"{t:6.2f}  {txt or '(trống)':<14} {('%.6g' % v) if v is not None else '?':>12}  {note}")
    vals = [v for _, _, v in series if v is not None]
    if not vals:
        print("\nKhông đọc được số nào: kiểm tra --box (xem gain_out/*.png có đúng chữ '+tăng' không) và thư viện mẫu cho chữ banner.")
        return
    # số đứng yên = giá trị lớn nhất mà xuất hiện >= 2 lần liên tiếp (số chạy lên rồi dừng)
    plateau, run, best_run, best_val = None, 0, 0, None
    prev = None
    for t, _tx, v in series:
        if v is not None and v == prev:
            run += 1
        else:
            run = 1 if v is not None else 0
        if run >= 2 and (best_val is None or v >= best_val):
            best_val, best_run = v, run
        prev = v
    plateau = best_val
    if plateau is None:
        print("\nSố không đứng yên đủ 2 khung liền - tăng tốc độ chụp hoặc thử lại.")
        return
    first = next(t for t, _, v in series if v == plateau)
    last = max(t for t, _, v in series if v == plateau)
    after_gone = next((t for t, _, v in series if t > last and v is None), None)
    print(f"\nSố ĐỨNG YÊN = {fmt_amount(plateau)}: thấy từ ~{first:.2f}s tới ~{last:.2f}s sau khi bấm" + (f", banner tắt ~{after_gone:.2f}s" if after_gone else ""))
    rec = first + 0.15
    if after_gone is not None:
        rec = min(rec, (first + after_gone) / 2)
    print(f"GỢI Ý: chụp 1 lần ở ~{rec:.2f}s sau khi bấm (cửa sổ an toàn {first:.2f}s - {last:.2f}s).  Thử:  gain-verify ... --delay {rec:.2f} --expect {fmt_amount(plateau)}")
    print(f"Khung cắt lưu ở {a.out}/ : chọn khung số đứng yên, đổi tên thành +<giá trị thật> (vd +{fmt_amount(plateau)}.png) để học chữ của banner.")


def cmd_gain_verify(a):
    adb = Adb(a.serial, a.adb)
    lib = _load_gain_lib(a)
    os.makedirs(a.out, exist_ok=True)
    expect = parse_amount(a.expect) if a.expect else None
    if a.expect and expect is None:
        sys.exit(f"--expect '{a.expect}' không đọc được (vd 95.2k, 1.89tr, 1760)")
    reads = []
    for i in range(1, a.trials + 1):
        time.sleep(a.cooldown)                          # đợi banner lần trước tắt
        adb.tap(*a.tap)
        t0 = time.perf_counter()
        wait = a.delay - (time.perf_counter() - t0)
        if wait > 0:
            time.sleep(wait)
        ts = time.perf_counter()
        fr = adb.shot()                                 # ĐÚNG 1 lần chụp
        te = time.perf_counter()
        if fr is None:
            print(f"lần {i}: không chụp được")
            reads.append((None, ""))
            continue
        cr = crop_box(fr, a.box)
        txt, v, note = read_any(a.engine, lib, cr)      # ĐÚNG 1 lần đọc
        reads.append((v, txt))
        ok = "" if expect is None else ("  ĐÚNG" if v is not None and abs(v - expect) < 1e-6 else "  SAI")
        print(f"lần {i}: chụp lúc {ts - t0:.2f}-{te - t0:.2f}s -> '{txt or '(trống)'}' = {('%.6g' % v) if v is not None else '?'} {note}{ok}")
        if v is None or (expect is not None and abs(v - expect) > 1e-6):
            imwrite(os.path.join(a.out, f"verify_fail_{i}.png"), cr)
    vals = [v for v, _ in reads if v is not None]
    if expect is None and vals:
        mode = max(set(vals), key=vals.count)
        right = sum(1 for v in vals if v == mode)
        print(f"\nKhông có --expect: số gặp nhiều nhất {mode:.6g} ({right}/{a.trials} lần).")
    elif expect is not None:
        right = sum(1 for v in vals if abs(v - expect) < 1e-6)
        print(f"\nĐÚNG {right}/{a.trials}  (không đọc được {a.trials - len(vals)}, sai {len(vals) - right}).  "
              + ("ĐẠT: dùng độ trễ này." if right == a.trials else "CHƯA ĐẠT: đổi --delay (xem gain-timeline) hoặc thêm mẫu chữ banner. Khung lỗi lưu ở " + a.out + "/verify_fail_*.png"))


def main():
    ap = argparse.ArgumentParser(description="Bản thử riêng: đọc số vé bằng ảnh mẫu + đo thời điểm đọc mức tăng thu nhập")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, lib=True, adb=False):
        if lib:
            p.add_argument("--lib", default="reader_lib.pkl")
        if adb:
            p.add_argument("--serial", default=None)
            p.add_argument("--adb", default="adb")

    p = sub.add_parser("learn"); p.add_argument("folder"); common(p); p.set_defaults(f=cmd_learn)
    p = sub.add_parser("read"); p.add_argument("target"); p.add_argument("--debug-dir", default=None); p.add_argument("--engine", default="tpl", choices=["tpl", "tess"]); common(p); p.set_defaults(f=cmd_read)
    p = sub.add_parser("eval"); p.add_argument("folder"); p.set_defaults(f=cmd_eval)
    p = sub.add_parser("snap"); p.add_argument("--out", default="snap.png"); common(p, lib=False, adb=True); p.set_defaults(f=cmd_snap)
    p = sub.add_parser("live"); p.add_argument("--box", type=int, nargs=4, required=True, metavar=("X", "Y", "W", "H")); common(p, adb=True); p.set_defaults(f=cmd_live)
    for name, fn in (("gain-timeline", cmd_gain_timeline), ("gain-verify", cmd_gain_verify)):
        p = sub.add_parser(name)
        p.add_argument("--tap", type=int, nargs=2, required=True, metavar=("X", "Y"), help="toạ độ nút 'Tăng cấp' (pixel màn hình)")
        p.add_argument("--box", type=int, nargs=4, required=True, metavar=("X", "Y", "W", "H"), help="khung chữ '+tăng' của banner (pixel màn hình)")
        p.add_argument("--engine", default="tpl", choices=["tpl", "tess"])
        p.add_argument("--out", default="gain_out")
        common(p, adb=True)
        if name == "gain-timeline":
            p.add_argument("--duration", type=float, default=4.0)
        else:
            p.add_argument("--delay", type=float, required=True, help="chụp sau bao nhiêu giây kể từ khi bấm")
            p.add_argument("--trials", type=int, default=5)
            p.add_argument("--expect", default=None, help="mức tăng đúng 1 cấp (vd 95.2k); bỏ trống thì chỉ kiểm tra các lần có ra cùng 1 số không")
            p.add_argument("--cooldown", type=float, default=3.0, help="nghỉ trước mỗi lần bấm để banner cũ tắt")
        p.set_defaults(f=fn)
    a = ap.parse_args()
    if a.cmd == "eval":
        pass
    a.f(a)


if __name__ == "__main__":
    main()
