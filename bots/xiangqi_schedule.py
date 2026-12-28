# -*- coding: utf-8 -*-
"""
BẢNG THỨ TỰ RA QUÂN cố định của game "Cờ Tướng - Đối Thủ Ngang Tài" (chế độ Luyện Tập, 200 vòng) - dùng cho `xiangqi_bot.py`.

Nguồn: đọc từ ảnh debug (bots/debug/xiangqi/step_*.jpg) của 4 lượt chạy trên 2 giả lập. 176/200 nước được thấy ở >= 2 lượt, khay quân và
số đồng hồ cát TRÙNG 100% (không có nước nào lệch) => thứ tự ra quân giống nhau ở mọi ván.

Ý nghĩa dữ liệu
---------------
- Khay quân chờ (phía trên bàn) thả theo từng ĐỢT. Mỗi đợt hiện ra với đồng hồ cát = T, giảm 1 mỗi nước của xe; ở nước có đồng hồ = 1
  thì SAU nước đi của xe + nước đi của 1 quân địch, cả đợt được thả vào các ô trống NGẪU NHIÊN (quân khay không ăn được xe ngay).
- `BATCHES` = [(nước_thả, "loại quân")]: đợt đó thả SAU nước `nước_thả` (đồng hồ = 1 ở đúng nước đó). Loại quân dùng ký hiệu của bot:
  r=xe c=pháo n=mã p=tốt b=tượng a=sĩ k=tướng. Thứ tự chữ = thứ tự trái -> phải trong khay (chỉ nhóm loại là quan trọng, ô rơi ngẫu nhiên).
- Đợt đầu tiên (thả sau nước 1) chỉ thấy từ nước 1 nên số đồng hồ ban đầu của nó không biết; các đợt sau đều biết (= số nước từ lúc hiện tới lúc thả).
- Từ nước 190 khay TRỐNG (đợt cuối thả sau nước 189): 11 nước cuối không còn quân mới.
- Tổng 47 đợt = 118 quân: tốt 28, sĩ 28, tượng 16, pháo 15, mã 13, xe 13, tướng 5 (tướng thả sau các nước 24, 62, 105, 144, 189).
- Ô quân hiện ra, quân địch nào đi mỗi lượt vẫn NGẪU NHIÊN (bảng này không nói gì về chuyện đó).
- Trên 1 số giả lập quân pháo/mã vẽ thêm VIỀN HOA VĂN quanh đĩa (chỉ là giao diện, vẫn là pháo/mã): cần ảnh mẫu cho cả 2 kiểu (xem templates_xiangqi_generated.zip đi kèm).

Dùng trong bot: `ScheduleTracker` (đoán đang ở nước thứ mấy từ khay + đồng hồ đọc được, TỰ SỬA khay đọc nhầm), field `use_schedule` ở Config.
Chạy tự kiểm tra: python bots/xiangqi_schedule.py --selftest
"""

from __future__ import annotations

from collections import Counter

TOTAL_MOVES = 200

BATCHES = [
    (1, "pp"), (3, "pp"), (5, "pp"), (7, "pp"), (9, "a"), (12, "aa"),
    (16, "pap"), (20, "ap"), (24, "aka"), (26, "b"), (29, "pb"), (33, "ab"),
    (38, "aba"), (40, "pp"), (42, "n"), (46, "np"), (49, "ab"), (54, "nba"),
    (58, "nn"), (62, "aka"), (64, "c"), (68, "cp"), (71, "ba"), (76, "cnb"),
    (81, "cpc"), (84, "r"), (89, "rc"), (93, "nba"), (97, "cp"), (102, "rr"),
    (105, "aka"), (108, "ppp"), (113, "abba"), (120, "bncb"), (126, "nrn"), (129, "paap"),
    (136, "crc"), (141, "rr"), (144, "aka"), (147, "ppp"), (152, "abba"), (160, "bncr"),
    (166, "nrn"), (172, "pccp"), (179, "crc"), (184, "rr"), (189, "aka"),
]


class Schedule:
    """Tra cứu bảng ra quân theo SỐ NƯỚC (1 = nước đi đầu tiên của xe; game đếm 'Còn 200 vòng' ở nước 1)."""

    def __init__(self, batches=None, total_moves=TOTAL_MOVES):
        self.batches = [(int(d), str(s)) for d, s in (BATCHES if batches is None else batches)]
        self.total_moves = int(total_moves)
        self._tray = {}        # nước -> list loại quân đang chờ trong khay lúc xe chuẩn bị đi nước đó
        self._timer = {}       # nước -> số đồng hồ cát
        self._drop = {}        # nước -> list loại quân thả SAU nước đó
        prev = 0
        for d, s in self.batches:
            for m in range(prev + 1, d + 1):
                self._tray[m] = list(s)
                self._timer[m] = d - m + 1
            self._drop[d] = list(s)
            prev = d
        self.last_drop = prev

    # --- tra cứu ---
    def tray_at(self, move):
        """Khay quân chờ lúc xe đi nước `move` ([] = khay trống)."""
        return list(self._tray.get(int(move), []))

    def timer_at(self, move):
        """Số đồng hồ cát lúc xe đi nước `move`; None = khay trống (không còn đồng hồ)."""
        return self._timer.get(int(move))

    def dropped_after(self, move):
        """Các quân được thả xuống bàn SAU nước `move` ([] = không có)."""
        return list(self._drop.get(int(move), []))

    def drops_between(self, a, b):
        """Số quân sẽ thả sau các nước a..b (gồm cả hai đầu)."""
        return sum(len(s) for d, s in self.batches if a <= d <= b)

    def remaining_to_drop(self, move):
        """Các quân CHƯA thả tính từ lúc xe chuẩn bị đi nước `move` (kể cả đợt đang chờ trong khay)."""
        out = []
        for d, s in self.batches:
            if d >= move:
                out += list(s)
        return out

    def next_drop(self, move):
        """(nước_thả, [quân]) của đợt kế tiếp tính từ nước `move`, hoặc None khi hết quân."""
        for d, s in self.batches:
            if d >= move:
                return d, list(s)
        return None

    # --- khớp quan sát ---
    @staticmethod
    def _same_tray(a, b):
        return sorted(a) == sorted(b)

    def match(self, move, tray, timer):
        """Quan sát (khay đọc được, số đồng hồ) có khớp nước `move` không? None trong tham số = không đọc được (không so).
        Trả (khớp_khay, khớp_đồng_hồ) - mỗi cái True/False/None (None = không có dữ liệu để so)."""
        t_ok = None if tray is None else self._same_tray(tray, self.tray_at(move))
        want = self.timer_at(move)
        c_ok = None if timer is None else (want == timer)
        if timer is None and tray is not None and not tray and want is None:
            c_ok = True
        return t_ok, c_ok

    def candidates(self, tray, timer, lo=1, hi=None):
        """Mọi nước m trong [lo, hi] khớp CẢ khay lẫn đồng hồ (cái nào không đọc được thì bỏ qua cái đó)."""
        hi = self.total_moves if hi is None else hi
        out = []
        for m in range(max(1, lo), hi + 1):
            t_ok, c_ok = self.match(m, tray, timer)
            if t_ok is not False and c_ok is not False and (t_ok or c_ok):
                out.append(m)
        return out


class ScheduleTracker:
    """Theo dõi bot đang ở NƯỚC THỨ MẤY của ván và đối chiếu khay/đồng hồ đọc được với bảng.

    Dùng: mỗi lượt gọi `observe(tray, timer, expected_move)` với expected_move = số nước bot ĐẾM (rounds + 1 + lệch đã biết).
    Kết quả (move, status, tray_fixed, timer_fixed):
      - status 'ok'        : khay + đồng hồ khớp bảng ở expected_move.
      - status 'tray_fix'  : đồng hồ khớp nhưng khay đọc khác bảng -> khay đọc NHẦM (hoặc không đọc được): dùng khay của bảng.
      - status 'timer_fix' : đồng hồ không đọc được (hoặc nghi đọc nhầm) và khay không đối chiếu được -> tin bộ đếm nước nếu lượt trước đã khớp.
      - status 'resync'    : bot đếm lệch nước (chạy giữa chừng / có nước không tính): tìm lại nước đúng gần expected_move nhất.
      - status 'lost'      : không khớp nơi nào -> KHÔNG tin bảng (trả nguyên số đọc được); `trusted` = False.
      - status 'search'    : chưa biết đang ở nước nào (start_move=0) - gom quan sát tới khi chỉ còn 1 ứng viên.
    """

    def __init__(self, schedule=None, start_move=1, window=8):
        self.sched = schedule or Schedule()
        self.start_move = int(start_move)      # 1 = ván mới bắt đầu từ nước 1; 0 = chưa biết (tự dò khi chạy giữa ván)
        self.window = int(window)
        self.offset = self.start_move - 1 if self.start_move > 0 else None   # nước thật = số nước bot đếm + offset
        self.trusted = False
        self.move = None
        self.hist = []                          # [(khay, đồng hồ)] các quan sát gần nhất (dùng khi tự dò)
        self.lost_streak = 0

    def expected(self, bot_round):
        """Nước thật dự kiến cho lượt `bot_round` (1-based, theo bộ đếm của bot)."""
        if self.offset is None:
            return None
        return int(bot_round) + self.offset

    def observe(self, tray, timer, bot_round):
        s = self.sched
        tray = None if tray is None else list(tray)
        exp = self.expected(bot_round)
        if exp is None:                                     # chưa biết nước: tự dò theo chuỗi quan sát
            self.hist.append((tray, timer))
            del self.hist[:-60]
            cand = self._search()
            if len(cand) != 1:
                self.trusted, self.move = False, None
                return None, "search", None, None
            self.offset = cand[0] - int(bot_round)
            exp = cand[0]
            status, move = "resync", exp
        else:
            status, move = "lost", exp
            if 1 <= exp <= s.total_moves:
                t_ok, c_ok = s.match(exp, tray, timer)
                if c_ok is False:
                    # đồng hồ đọc được mà KHÁC bảng: bot đếm lệch nước? tìm nước gần nhất khớp CẢ khay lẫn đồng hồ (cần khay đọc được)
                    cand = s.candidates(tray, timer, exp - self.window, exp + self.window) if tray is not None else []
                    if cand:
                        move = min(cand, key=lambda m: abs(m - exp))
                        self.offset += move - exp
                        status = "resync"
                    elif t_ok and self.trusted:
                        status = "timer_fix"                   # khay khớp đúng bảng, chỉ số đồng hồ nghi đọc nhầm
                elif c_ok:
                    status = "ok" if t_ok is not False else "tray_fix"
                else:                                           # đồng hồ không đọc được
                    if t_ok:
                        status = "ok"
                    elif self.trusted:
                        status = "timer_fix"                   # không có gì để đối chiếu: tin bộ đếm nước nếu lượt trước đã khớp
        if status == "lost" and self.lost_streak >= 1 and tray is not None and timer is not None:
            # lệch quá cửa sổ +-window (vd. bot chạy giữa ván mà để schedule_start_move = 1): dò TOÀN BẢNG, chỉ nhận khi ứng viên DUY NHẤT
            cand = s.candidates(tray, timer)
            if len(cand) == 1 and exp is not None:
                self.offset += cand[0] - exp
                status, move = "resync", cand[0]
        self.trusted = status in ("ok", "tray_fix", "timer_fix", "resync")
        self.lost_streak = 0 if self.trusted else self.lost_streak + 1
        self.move = move if self.trusted else None
        if not self.trusted:
            return move, status, None, None
        return move, status, s.tray_at(move), s.timer_at(move)

    def _search(self):
        """Ứng viên 'nước hiện tại' khi chưa biết: nước m sao cho các quan sát liên tiếp gần nhất khớp bảng ở m-L+1..m."""
        s = self.sched
        L = len(self.hist)
        out = []
        for m in range(L, s.total_moves + 1):
            ok = True
            for i, (tr, ti) in enumerate(self.hist):
                mm = m - (L - 1 - i)
                t_ok, c_ok = s.match(mm, tr, ti)
                if t_ok is False or c_ok is False or not (t_ok or c_ok):
                    ok = False
                    break
            if ok:
                out.append(m)
        return out


def _selftest():
    s = Schedule()
    n = sum(len(x) for _, x in s.batches)
    assert len(s.batches) == 47 and n == 118, (len(s.batches), n)
    assert s.tray_at(1) == ["p", "p"] and s.timer_at(1) == 1 and s.dropped_after(1) == ["p", "p"]
    assert s.tray_at(8) == ["a"] and s.timer_at(8) == 2 and s.timer_at(9) == 1
    assert s.tray_at(21) == ["a", "k", "a"] and s.timer_at(21) == 4 and s.timer_at(24) == 1
    assert s.tray_at(190) == [] and s.timer_at(190) is None and s.dropped_after(189) == ["a", "k", "a"]
    assert [d for d, x in s.batches if "k" in x] == [24, 62, 105, 144, 189]
    cnt = Counter(k for _, x in s.batches for k in x)
    assert dict(cnt) == {"p": 28, "a": 28, "b": 16, "c": 15, "n": 13, "r": 13, "k": 5}, cnt
    # thứ tự đợt khớp với timer: đồng hồ giảm đúng 1 mỗi nước trong 1 đợt
    for m in range(2, 190):
        if s.tray_at(m) == s.tray_at(m - 1) and s.timer_at(m - 1) != 1:
            assert s.timer_at(m) == s.timer_at(m - 1) - 1, m
    # tracker: chạy từ nước 1, đọc nhầm khay vài lần
    tk = ScheduleTracker(s, start_move=1)
    for rnd in range(1, 201):
        tray, timer = s.tray_at(rnd), s.timer_at(rnd)
        if rnd in (41, 42):              # đọc khay nhầm (mã -> pháo)
            tray = ["c"]
        if rnd in (60, 61):              # không đọc được đồng hồ
            timer = None
        mv, st, t, c = tk.observe(tray, timer, rnd)
        assert tk.trusted and mv == rnd, (rnd, mv, st)
        assert t == s.tray_at(rnd) and c == s.timer_at(rnd), (rnd, t, c)
        if rnd in (41, 42):
            assert st == "tray_fix", (rnd, st)
    # bot đếm lệch 5 nước (chạy giữa ván) -> resync
    tk = ScheduleTracker(s, start_move=1)
    for rnd in range(1, 30):
        tk.observe(s.tray_at(rnd), s.timer_at(rnd), rnd)
    mv, st, _, _ = tk.observe(s.tray_at(36), s.timer_at(36), 30)     # thực ra đã là nước 36
    assert mv == 36 and st == "resync", (mv, st)
    # lệch 40 nước (ngoài cửa sổ): vài lượt 'lost' rồi dò toàn bảng khi ứng viên duy nhất (nước 24 = đợt tướng, khay aka đồng hồ 1 chỉ có ở nước 24)
    tk = ScheduleTracker(s, start_move=1)
    for rnd in range(1, 6):
        tk.observe(s.tray_at(rnd), s.timer_at(rnd), rnd)
    res = [tk.observe(s.tray_at(m), s.timer_at(m), 6 + i)[1] for i, m in enumerate(range(44, 52))]
    assert "resync" in res or tk.trusted, res
    # tự dò (start_move=0) khi chạy giữa ván: bảng có đoạn LẶP (nước 103-113 giống 142-152) nên có thể cần tới ~15 lượt mới phân biệt được
    tk = ScheduleTracker(s, start_move=0)
    got = None
    for i, m in enumerate(range(100, 125), 1):
        mv, st, _, _ = tk.observe(s.tray_at(m), s.timer_at(m), i)
        if st != "search":
            got = (i, mv)
            break
    assert got and got[1] == 100 + got[0] - 1, got
    print("xiangqi_schedule selftest OK:", len(s.batches), "đợt,", n, "quân")


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print(__doc__)
        for d, x in BATCHES:
            print(f"sau nước {d:3d}: {x}")
