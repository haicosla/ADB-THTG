# -*- coding: utf-8 -*-
"""
GIẢ LẬP ván Cờ Tướng (Đối Thủ Ngang Tài, 200 vòng) để so sánh chiến thuật của `xiangqi_bot.py` mà không cần giả lập Android.

Dùng ĐÚNG hàm chọn nước của bot (rank_moves / pick_move) + bảng ra quân thật (`xiangqi_schedule.py`). Luật giả lập (theo ghi chú trong Config):
  - Bàn 9 hàng x 8 cột. Đầu ván: 3 tốt ở (2,3) (2,5) (2,7), xe ta ở (6,3).
  - Mỗi vòng: xe đi (ăn quân nếu có) -> nếu có quân địch ăn được xe thì THUA (địch chắc chắn ăn khi ăn được) -> 1 quân địch NGẪU NHIÊN
    đi 1 nước hợp lệ ngẫu nhiên -> khay thả quân vào ô trống NGẪU NHIÊN nếu đồng hồ cát = 1 (theo bảng).
  - Ăn TƯỚNG: nước đi KẾ TIẾP của xe nổ sạch mọi quân cùng hàng + cột với ô đích (như mô hình trong bot).
KHÔNG phải game thật (không biết chính xác địch chọn quân/nước thế nào) nên chỉ dùng để SO SÁNH tương đối giữa các cấu hình.

Chạy:  python bots/xiangqi_sim.py --games 20 --time 0.15 --depth 3 [--set careful_after_rounds=0 --set simple_mode=false ...]
       python bots/xiangqi_sim.py --compare        (so các bộ cấu hình dựng sẵn)
"""

from __future__ import annotations

import os
import random
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bots import xiangqi_bot as X
from bots.xiangqi_schedule import Schedule

START_ENEMY = {(2, 3): "p", (2, 5): "p", (2, 7): "p"}
START_ROOK = (6, 3)


class SimGame:
    def __init__(self, seed, sched=None, total=200):
        self.rng = random.Random(seed)
        self.sched = sched or Schedule()
        self.total = total
        self.enemy = dict(START_ENEMY)
        self.rook = START_ROOK
        self.move_no = 1
        self.blast = False
        self.captured = 0
        self.blast_kills = 0
        self.kings_eaten = 0
        self.alive = True
        self.cfg = X.Config()
        self.history = []

    def board(self):
        b = dict(self.enemy)
        b[self.rook] = "X"
        return b

    def tray(self):
        return self.sched.tray_at(self.move_no)

    def timer(self):
        return self.sched.timer_at(self.move_no)

    def play(self, dst):
        """Xe đi tới dst. Trả False nếu thua trong vòng này."""
        b = self.board()
        cap = self.enemy.get(dst)
        legal = {d for d, _ in X.rook_moves(b, self.rook)}
        if dst not in legal:
            raise ValueError(f"nước không hợp lệ {self.rook}->{dst}")
        if cap is not None:
            self.captured += 1
            self.kings_eaten += cap == "k"
        self.enemy.pop(dst, None)
        self.rook = dst
        if self.blast:                       # nước NỔ: diệt mọi quân cùng hàng/cột với đích
            for q in X.blast_victims(self.board(), dst):
                self.enemy.pop(q, None)
                self.captured += 1
                self.blast_kills += 1
            self.blast = False
        if cap == "k" and self.cfg.king_blast:
            self.blast = True
        b = self.board()
        if X.is_attacked(b, self.rook, self.cfg):         # địch chắc chắn ăn xe khi ăn được
            self.alive = False
            return False
        movers = [(p, k) for p, k in self.enemy.items() if X.piece_moves(k, p, b)]
        if movers:
            p, k = self.rng.choice(movers)
            q = self.rng.choice(X.piece_moves(k, p, b))
            del self.enemy[p]
            self.enemy[q] = k
        drop = self.sched.dropped_after(self.move_no)
        if drop:
            b = self.board()
            empty = [(r, c) for r in range(X.ROWS) for c in range(X.COLS) if (r, c) not in b]
            self.rng.shuffle(empty)
            for k, cell in zip(drop, empty):
                self.enemy[cell] = k
        self.move_no += 1
        return True


def default_cfg(depth=3, beam=6, time_s=0.15):
    cfg = X.Config()
    cfg.search_depth, cfg.beam_width, cfg.search_time_s = depth, beam, time_s
    return cfg


def decide(g: SimGame, cfg, simple_base, policy=None):
    """Chọn nước như vòng chính của XiangqiBot.run (cùng cách chọn chế độ ĂN NHANH / XỬ LÝ KỸ, cùng rank_moves/pick_move)."""
    b = g.board()
    n_enemy = len(g.enemy)
    rounds = g.move_no - 1
    careful = ((cfg.careful_after_rounds > 0 and rounds + 1 >= cfg.careful_after_rounds)
               or (cfg.careful_min_pieces > 0 and n_enemy > cfg.careful_min_pieces))
    if policy is not None:
        careful = policy(g, cfg, careful)
    cfg.simple_mode = bool(simple_base and not careful)
    tray, spawn_in = g.tray(), g.timer()
    info = {}
    blast_now = bool(g.blast and cfg.king_blast)
    rk = X.rank_moves(b, g.rook, cfg, tray=tray, spawn_scale=0.3, overlay=None, info=info, blast=blast_now, spawn_in=spawn_in)
    slack = 0.0 if (spawn_in is not None and spawn_in <= 1 and tray) else (
        cfg.capture_slack if cfg.simple_mode else max(cfg.capture_slack, cfg.careful_capture_slack))
    if not blast_now:
        rk = X.king_hoard_filter(rk, b, g.rook, cfg, moves_left=g.total - g.move_no + 1)
    mv = X.pick_move(rk, info.get("depth", 1) > 1, slack, blast_now, cfg.simple_mode,
                     max_slack=X.MAX_CAPTURE_SLACK if cfg.simple_mode else max(X.MAX_CAPTURE_SLACK, cfg.careful_capture_slack))
    return mv, rk


def run_game(seed, overrides=None, depth=3, beam=6, time_s=0.15, simple_base=True, policy=None):
    g = SimGame(seed)
    cfg = default_cfg(depth, beam, time_s)
    for k, v in (overrides or {}).items():
        setattr(cfg, k, v)
    if "simple_mode" in (overrides or {}):
        simple_base = bool(cfg.simple_mode)
    g.cfg = cfg
    why = "survived"
    while g.move_no <= g.total:
        mv, rk = decide(g, cfg, simple_base, policy)
        if mv is None:
            g.alive, why = False, "no_move"
            break
        if X.is_doomed(rk):
            # bot thật DỪNG khi mọi nước đều chết (stop_on_doom); ở đây tính là thua
            g.alive, why = False, "doom"
            break
        if not g.play(mv[0]):
            why = "captured"
            break
    left = len(g.enemy)
    return dict(seed=seed, moves=g.move_no - 1, alive=g.alive, captured=g.captured, left=left, blast=g.blast_kills, kings=g.kings_eaten,
                cleared=bool(g.alive and left == 0 and g.move_no > g.total), why=why)


def summarize(name, rs):
    n = len(rs)
    surv = sum(r["alive"] and r["moves"] >= 200 for r in rs)
    print(f"{name:38s} ván={n:3d} sống đủ 200: {surv:3d} ({100 * surv / n:3.0f}%)  nước TB {sum(r['moves'] for r in rs) / n:6.1f}  "
          f"ăn TB {sum(r['captured'] for r in rs) / n:6.1f}  còn trên bàn TB {sum(r['left'] for r in rs) / n:5.1f}  "
          f"sạch bàn {sum(r['cleared'] for r in rs):2d}  nổ TB {sum(r['blast'] for r in rs) / n:4.1f} (tướng {sum(r['kings'] for r in rs) / n:3.1f})", flush=True)


def _parse_set(vals):
    out = {}
    for s in vals:
        k, v = s.split("=", 1)
        if v.lower() in ("true", "false"):
            out[k] = v.lower() == "true"
        else:
            try:
                out[k] = int(v)
            except ValueError:
                out[k] = float(v)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    games, depth, beam, time_s = 10, 3, 6, 0.15
    sets, seed0 = [], 1000
    i = 0
    while i < len(a):
        if a[i] == "--games":
            games = int(a[i + 1]); i += 2
        elif a[i] == "--depth":
            depth = int(a[i + 1]); i += 2
        elif a[i] == "--beam":
            beam = int(a[i + 1]); i += 2
        elif a[i] == "--time":
            time_s = float(a[i + 1]); i += 2
        elif a[i] == "--seed":
            seed0 = int(a[i + 1]); i += 2
        elif a[i] == "--set":
            sets.append(a[i + 1]); i += 2
        else:
            i += 1
    ov = _parse_set(sets)
    t0 = time.time()
    rs = [run_game(seed0 + s, ov, depth, beam, time_s) for s in range(games)]
    summarize("cấu hình " + (",".join(sets) or "mặc định"), rs)
    print(f"({time.time() - t0:.0f}s)")
