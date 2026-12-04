# -*- coding: utf-8 -*-
"""
pig_tune.py - Tự chỉnh trọng số (EvalParams, tuỳ chọn SimParams) của 1 bot phối heo bằng số liệu.

Cách hoạt động
  - Mỗi "bộ trọng số" ứng viên được cho chơi `games` ván (dùng lại play() của pig_arena, cùng bộ seed cho mọi ứng viên
    trong 1 thế hệ -> so công bằng), đo tỉ lệ ra cấp thắng (win_level, mặc định 10).
  - Điểm (để thuật toán so sánh) = 0.8*tỉ lệ thắng + 0.1*cấp cao nhất TB/cấp thắng + 0.1*tiến độ TB (ván thắng = 1, ván thua = lượt/lượt tối đa)
    -> hai thành phần sau giúp có "độ dốc" khi tỉ lệ thắng còn 0% hoặc dao động do ít ván.
  - Thuật toán: CMA-ES (tự cài bằng numpy) hoặc Random search (lấy mẫu quanh bộ tốt nhất, độ rộng giảm dần).
  - Mọi tham số được chuẩn hoá về [0,1] theo biên [lo, hi] (sửa được trong bảng).
  - Cuối cùng KIỂM CHỨNG bộ tốt nhất và bộ gốc trên các seed MỚI (val_seed0..), vì bộ "tốt nhất" thấy trong lúc tìm
    thường chỉ may mắn trên seed đã dùng. Chỉ khi bộ mới hơn bộ gốc trên tập kiểm chứng mới được chọn.

Dùng trong pig_arena.py: xem hướng dẫn vá 3 dòng (tab "Tối ưu trọng số").
"""
import copy
import hashlib
import json
import math
import multiprocessing as mp
import os
import queue
import threading
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog, ttk
except ImportError:   # máy không có tkinter: vẫn dùng được engine (run_tuning), chỉ không có tab GUI
    tk = ttk = filedialog = messagebox = simpledialog = None


class Stopped(Exception):
    pass


class StopFlag:
    def __init__(self):
        self.t = threading.Event()
        self.mp = None

    def set(self):
        self.t.set()
        if self.mp is not None:
            self.mp.set()

    def is_set(self):
        return self.t.is_set()


# ---------------------------------------------------------------------------------------------------------------------
# Không gian tham số
# ---------------------------------------------------------------------------------------------------------------------
def default_bounds(v):
    if v > 0:
        return 0.2 * v, 3.0 * v
    if v < 0:
        return 3.0 * v, 0.2 * v
    return -1.0, 1.0


def build_space(params):
    """Danh sách tham số số (không tính bool) của params['eval'] và params['sim']; eval mặc định được tối ưu, sim thì không."""
    space = []
    for sec in ("eval", "sim"):
        for k, v in params.get(sec, {}).items():
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                continue
            lo, hi = default_bounds(v)
            if isinstance(v, int):
                lo, hi = int(math.floor(lo)), int(math.ceil(hi))
                if hi <= lo:
                    hi = lo + 1
            space.append({"sec": sec, "key": k, "v0": v, "lo": float(lo), "hi": float(hi),
                          "int": isinstance(v, int), "use": sec == "eval"})
    return space


def encode0(space):
    return np.array([min(1.0, max(0.0, (it["v0"] - it["lo"]) / (it["hi"] - it["lo"]))) for it in space if it["use"]])


def decode(u, space, base):
    p = copy.deepcopy(base)
    i = 0
    for it in space:
        if not it["use"]:
            continue
        v = it["lo"] + float(min(1.0, max(0.0, u[i]))) * (it["hi"] - it["lo"])
        i += 1
        if it["int"]:
            v = int(round(v))
        p[it["sec"]][it["key"]] = v
    return p


def changed_values(u, space):
    out, i = {}, 0
    for it in space:
        if not it["use"]:
            continue
        v = it["lo"] + float(min(1.0, max(0.0, u[i]))) * (it["hi"] - it["lo"])
        out["%s.%s" % (it["sec"], it["key"])] = int(round(v)) if it["int"] else v
        i += 1
    return out


# ---------------------------------------------------------------------------------------------------------------------
# CMA-ES (tối đa hoá thông qua đưa vào f = -điểm)
# ---------------------------------------------------------------------------------------------------------------------
class CMA:
    def __init__(self, x0, sigma0, lam, rng):
        n = len(x0)
        self.n, self.rng = n, rng
        self.lam = max(4, lam)
        self.mu = self.lam // 2
        w = np.log(self.mu + 0.5) - np.log(np.arange(1, self.mu + 1))
        self.w = w / w.sum()
        self.mueff = 1.0 / np.sum(self.w ** 2)
        self.cc = (4 + self.mueff / n) / (n + 4 + 2 * self.mueff / n)
        self.cs = (self.mueff + 2) / (n + self.mueff + 5)
        self.c1 = 2 / ((n + 1.3) ** 2 + self.mueff)
        self.cmu = min(1 - self.c1, 2 * (self.mueff - 2 + 1 / self.mueff) / ((n + 2) ** 2 + self.mueff))
        self.damps = 1 + 2 * max(0.0, math.sqrt((self.mueff - 1) / (n + 1)) - 1) + self.cs
        self.chiN = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.pc, self.ps = np.zeros(n), np.zeros(n)
        self.B, self.D, self.C = np.eye(n), np.ones(n), np.eye(n)
        self.mean, self.sigma, self.gen = np.array(x0, float), float(sigma0), 0
        self.ys = None

    def ask(self):
        z = self.rng.standard_normal((self.lam, self.n))
        self.ys = (z * self.D) @ self.B.T
        return self.mean + self.sigma * self.ys

    def tell(self, f):
        n = self.n
        idx = np.argsort(f)[:self.mu]
        ysel = self.ys[idx]
        yw = self.w @ ysel
        self.mean = np.clip(self.mean + self.sigma * yw, 0.0, 1.0)
        inv_sqrt_c = self.B @ np.diag(1.0 / self.D) @ self.B.T
        self.ps = (1 - self.cs) * self.ps + math.sqrt(self.cs * (2 - self.cs) * self.mueff) * (inv_sqrt_c @ yw)
        hsig = float(np.linalg.norm(self.ps) / math.sqrt(1 - (1 - self.cs) ** (2 * (self.gen + 1))) / self.chiN < 1.4 + 2 / (n + 1))
        self.pc = (1 - self.cc) * self.pc + hsig * math.sqrt(self.cc * (2 - self.cc) * self.mueff) * yw
        rank_mu = sum(self.w[i] * np.outer(ysel[i], ysel[i]) for i in range(self.mu))
        self.C = ((1 - self.c1 - self.cmu) * self.C
                  + self.c1 * (np.outer(self.pc, self.pc) + (1 - hsig) * self.cc * (2 - self.cc) * self.C)
                  + self.cmu * rank_mu)
        self.sigma = min(0.5, self.sigma * math.exp(self.cs / self.damps * (np.linalg.norm(self.ps) / self.chiN - 1)))
        self.C = (self.C + self.C.T) / 2
        ev, self.B = np.linalg.eigh(self.C)
        self.D = np.sqrt(np.maximum(ev, 1e-20))
        self.gen += 1


# ---------------------------------------------------------------------------------------------------------------------
# Đánh giá
# ---------------------------------------------------------------------------------------------------------------------
def score_of(rs, g):
    n = max(1, len(rs))
    win = sum(1 for r in rs if r["res"] == "win")
    lv = sum(min(1.0, r["maxlv"] / float(g["win_level"])) for r in rs) / n
    prog = sum(1.0 if r["res"] == "win" else min(1.0, r["turns"] / float(g["max_turns"])) for r in rs) / n
    return 0.8 * win / n + 0.1 * lv + 0.1 * prog, win / n


def eval_batch(pool, A, path, plist, g, seeds, stop, prog, cache=None, save=None):
    """Chấm các ứng viên. Ván đã có trong cache (lần chạy trước) được dùng lại, ván mới ghi ra đĩa NGAY khi xong."""
    res = [[] for _ in plist]
    futs = {}
    for ci, p in enumerate(plist):
        ph = json.dumps(p, sort_keys=True, default=float)
        for s_ in seeds:
            k = hashlib.sha1((ph + "|%d" % s_).encode()).hexdigest()[:16]
            hit = cache.get(k) if cache is not None else None
            if hit is not None:
                res[ci].append(hit)
                prog(1, None, True)
            else:
                futs[pool.submit(A.play, (ci, path, p, g, s_, False))] = (ci, k)
    for f in as_completed(futs):
        if stop.is_set():
            raise Stopped()
        r = f.result()
        if r.get("err"):
            raise RuntimeError("Bot báo lỗi khi chơi:\n" + r["err"][-1500:])
        if r["res"] == "stop":
            raise Stopped()
        ci, k = futs[f]
        r = {kk: r[kk] for kk in ("idx", "seed", "res", "turns", "maxlv", "gain", "sec", "move_sec")}
        if cache is not None:
            cache[k] = r
        if save is not None:
            save(k, r)
        res[ci].append(r)
        prog(1)
    return res


def run_tuning(A, path, base, space, g, cfg, workers, stop, log, prog, out_dir, label="bot", fresh=False):
    """A = module pig_arena (cần A.play, A._init_worker, A.wilson). Trả dict kết quả."""
    act = [it for it in space if it["use"]]
    n = len(act)
    if n == 0:
        raise ValueError("Chưa chọn thông số nào để tối ưu.")
    algo, pop, gens, games = cfg["algo"], cfg["pop"], cfg["gens"], cfg["games"]
    vg = cfg["val_games"]
    rng = np.random.default_rng(cfg.get("rng", 12345))
    u0 = encode0(space)
    sigma0 = cfg["sigma0"]
    try:
        mt = os.path.getmtime(path)
    except OSError:
        mt = 0
    # cùng bot + cùng cài đặt (trừ số thế hệ / kiểm chứng) -> cùng "chữ ký" -> tự chạy tiếp từ ván đã lưu
    sig = hashlib.sha1(json.dumps({"path": os.path.abspath(path), "mt": mt, "base": base, "g": g,
                                   "space": [(it["sec"], it["key"], it["lo"], it["hi"], it["use"]) for it in space],
                                   "c": [cfg[k] for k in ("algo", "pop", "games", "seed0", "sigma0", "rotate")],
                                   "rng": cfg.get("rng", 12345)}, sort_keys=True, default=str).encode()).hexdigest()[:8]
    tag = "".join(c if c.isalnum() else "_" for c in label) + "_" + sig + (time.strftime("_%H%M%S") if fresh else "")
    out_path = os.path.join(out_dir, "pig_tune_%s.json" % tag)
    cache_path = os.path.join(out_dir, "pig_tune_%s.games.jsonl" % tag)
    cache = {}
    if not fresh and os.path.isfile(cache_path):
        with open(cache_path, encoding="utf-8") as f_:
            for ln in f_:
                try:
                    d_ = json.loads(ln)
                    cache[d_["k"]] = d_["r"]
                except Exception:
                    pass                       # dòng cuối bị cắt do tắt giữa chừng
        if cache:
            log("Tiếp tục: đã có %d ván lưu sẵn (%s), sẽ không chạy lại." % (len(cache), os.path.basename(cache_path)))
    cf = open(cache_path, "a", encoding="utf-8")

    def save(k, r):
        cf.write(json.dumps({"k": k, "r": r}) + "\n")
        cf.flush()

    n_cand_gen = [pop + (1 if (algo != "cma" or g_ == 0) else 0) for g_ in range(gens)]
    n_val = 3 if algo == "cma" else 2
    prog(0, sum(c * games for c in n_cand_gen) + n_val * vg)

    ctx = mp.get_context("spawn")
    ev = ctx.Event()
    stop.mp = ev
    pool = ProcessPoolExecutor(max_workers=max(1, workers), mp_context=ctx, initializer=A._init_worker, initargs=(ev,))
    hist = []
    best = {"score": -1.0, "u": u0.copy(), "win": 0.0}
    best_u = u0.copy()
    es = CMA(u0, sigma0, pop, rng) if algo == "cma" else None

    def dump(extra=None):
        d = {"bot": path, "algo": algo, "cfg": cfg, "params": [{"name": "%s.%s" % (it["sec"], it["key"]), "lo": it["lo"], "hi": it["hi"],
                                                                 "v0": it["v0"]} for it in act],
             "best_seen": {"score": best["score"], "win": best["win"], "values": changed_values(best["u"], space),
                           "params": decode(best["u"], space, base)},
             "history": hist}
        if extra:
            d.update(extra)
        try:
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1, default=float)
        except Exception:
            pass

    try:
        for gen in range(gens):
            seeds = list(range(cfg["seed0"] + (gen * games if cfg["rotate"] else 0), cfg["seed0"] + (gen * games if cfg["rotate"] else 0) + games))
            if algo == "cma":
                X = es.ask()
                cand = [np.clip(x, 0, 1) for x in X]
                if gen == 0:
                    cand.append(u0.copy())              # bộ gốc làm mốc
            else:
                sig = sigma0 * (0.15 ** (gen / max(1, gens - 1)))
                cand = [best_u.copy()]                  # bộ đang giữ: chấm lại trên cùng seed -> so công bằng
                for _ in range(pop):
                    if rng.random() < 0.25:
                        cand.append(rng.random(n))
                    else:
                        cand.append(np.clip(best_u + sig * rng.standard_normal(n), 0, 1))
            plist = [decode(u, space, base) for u in cand]
            rs = eval_batch(pool, A, path, plist, g, seeds, stop, prog, cache, save)
            sc = [score_of(r, g) for r in rs]
            scores = np.array([s[0] for s in sc])
            k = int(np.argmax(scores))
            if algo == "cma":
                es.tell(-scores[:pop])
                if gen == 0:
                    log("Gen 0: bộ gốc điểm %.3f (thắng %.0f%%)" % (sc[-1][0], 100 * sc[-1][1]))
            else:
                best_u = cand[k].copy()
                if gen == 0:
                    log("Gen 0: bộ gốc điểm %.3f (thắng %.0f%%)" % (sc[0][0], 100 * sc[0][1]))
            if scores[k] > best["score"]:
                best = {"score": float(scores[k]), "u": cand[k].copy(), "win": sc[k][1]}
            hist.append({"gen": gen, "best": float(scores[k]), "best_win": sc[k][1], "mean": float(scores.mean()),
                         "u": [float(x) for x in cand[k]], "values": changed_values(cand[k], space),
                         "sigma": float(es.sigma) if es else None})
            log("Gen %d/%d: tốt nhất %.3f (thắng %.0f%%), TB %.3f%s" % (
                gen + 1, gens, scores[k], 100 * sc[k][1], scores.mean(), (", sigma %.3f" % es.sigma) if es else ""))
            dump()

        # ---- kiểm chứng trên seed mới
        log("Kiểm chứng trên %d seed mới (%d..)..." % (vg, cfg["val_seed0"]))
        cands = [("gốc", u0.copy()), ("tốt nhất đã thấy", best["u"].copy())]
        if es is not None:
            cands.append(("trung bình CMA", np.clip(es.mean, 0, 1)))
        elif not np.allclose(best_u, best["u"]):
            cands.append(("bộ đang giữ cuối", best_u.copy()))
        uniq = []
        for lab, u in cands:
            if not any(np.allclose(u, v) for _, v in uniq):
                uniq.append((lab, u))
        vseeds = list(range(cfg["val_seed0"], cfg["val_seed0"] + vg))
        plist = [decode(u, space, base) for _, u in uniq]
        rs = eval_batch(pool, A, path, plist, g, vseeds, stop, prog, cache, save)
        rows = []
        for (lab, u), r, p in zip(uniq, rs, plist):
            s, w = score_of(r, g)
            lo, hi = A.wilson(sum(1 for x in r if x["res"] == "win"), len(r))
            rows.append({"label": lab, "score": s, "win": w, "lo": lo, "hi": hi,
                         "turns": sum(x["turns"] for x in r) / max(1, len(r)), "u": u, "params": p})
        fin = rows[0]
        for r_ in rows[1:]:
            if r_["score"] > fin["score"]:
                fin = r_
        out = {"rows": rows, "final": fin, "improved": fin is not rows[0], "out_path": out_path}
        dump({"validation": [{k: (v if k not in ("u", "params") else None) for k, v in r_.items()} for r_ in rows],
              "final": {"label": fin["label"], "values": changed_values(fin["u"], space), "params": fin["params"]}})
        return out
    except Stopped:
        dump({"stopped": True})
        raise Stopped(decode(best["u"], space, base), out_path)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
        cf.close()


# ---------------------------------------------------------------------------------------------------------------------
# Giao diện (tab trong pig_arena)
# ---------------------------------------------------------------------------------------------------------------------
class TuneTab:
    def __init__(self, app, parent, A):
        self.app, self.f, self.A = app, parent, A
        self.q = queue.Queue()
        self.space, self.base, self.idx = [], None, None
        self.stop = None
        self.running = False
        self.final = None
        self.done_n, self.total, self.t0, self.live_n = 0, 1, 0.0, 0
        self._build()
        self.f.after(200, self._poll)

    def _build(self):
        f = self.f
        bar = ttk.Frame(f)
        bar.pack(fill="x", padx=6, pady=6)
        ttk.Label(bar, text="Bot cần tối ưu (lấy từ tab So sánh):").pack(side="left")
        self.bot = ttk.Combobox(bar, state="readonly", width=34, postcommand=self._refresh_bots)
        self.bot.pack(side="left", padx=4)
        ttk.Button(bar, text="Nạp thông số của bot", command=self.load_space).pack(side="left", padx=4)
        ttk.Button(bar, text="Chọn hết nhóm Chấm điểm", command=lambda: self._bulk(True)).pack(side="left", padx=4)
        ttk.Button(bar, text="Bỏ chọn hết", command=lambda: self._bulk(False)).pack(side="left")
        mid = ttk.Frame(f)
        mid.pack(fill="both", expand=True, padx=6)
        cols = ("use", "nhom", "ten", "hien", "lo", "hi")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", height=12)
        for c, t, w in (("use", "Tối ưu", 55), ("nhom", "Nhóm", 70), ("ten", "Thông số", 200), ("hien", "Giá trị gốc", 90),
                        ("lo", "Biên dưới", 90), ("hi", "Biên trên", 90)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        sb = ttk.Scrollbar(mid, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.tree.bind("<Double-1>", self._dbl)
        ttk.Label(f, text="Bấm đúp cột 'Tối ưu' để bật/tắt; bấm đúp cột khác để sửa biên [dưới, trên]. Nhóm Vật lý mặc định TẮT "
                          "(chỉ tối ưu nếu muốn tự hiệu chỉnh vật lý - dễ bị lệch với game thật).").pack(anchor="w", padx=6)
        st = ttk.LabelFrame(f, text="Cài đặt tối ưu (số ván/thế hệ lấy cấu hình ván ở tab So sánh: khung, cấp thắng, sai số bấm, lệch vật lý...)")
        st.pack(fill="x", padx=6, pady=4)
        self.v = {}
        items = (("algo", "Thuật toán", "CMA-ES"), ("pop", "Ứng viên / thế hệ", "12"), ("gens", "Số thế hệ", "15"),
                 ("games", "Ván / ứng viên", "30"), ("seed0", "Seed bắt đầu (tìm)", "1"), ("sigma0", "Độ rộng đầu (0-1)", "0.25"),
                 ("val_games", "Ván kiểm chứng", "100"), ("val_seed0", "Seed kiểm chứng", "100000"))
        for i, (k, t, d) in enumerate(items):
            r, c = divmod(i, 4)
            ttk.Label(st, text=t).grid(row=r, column=2 * c, sticky="w", padx=4, pady=2)
            var = tk.StringVar(value=d)
            self.v[k] = var
            if k == "algo":
                ttk.Combobox(st, textvariable=var, values=["CMA-ES", "Random search"], state="readonly", width=14).grid(row=r, column=2 * c + 1, padx=4)
            else:
                ttk.Entry(st, textvariable=var, width=10).grid(row=r, column=2 * c + 1, padx=4)
        self.rotate = tk.BooleanVar(value=True)
        ttk.Checkbutton(st, text="Đổi bộ seed mỗi thế hệ (chống học vẹt seed, nhiễu hơn)", variable=self.rotate).grid(row=2, column=0, columnspan=4, sticky="w", padx=4)
        self.fresh = tk.BooleanVar(value=False)
        ttk.Checkbutton(st, text="Chạy mới từ đầu (bỏ qua ván đã lưu; mặc định: cùng cài đặt thì tự chạy tiếp)", variable=self.fresh).grid(row=3, column=0, columnspan=4, sticky="w", padx=4)
        bar2 = ttk.Frame(f)
        bar2.pack(fill="x", padx=6)
        self.btn_run = ttk.Button(bar2, text="▶ Bắt đầu tối ưu", command=self.start)
        self.btn_run.pack(side="left")
        self.btn_stop = ttk.Button(bar2, text="■ Dừng", command=self.stop_run, state="disabled")
        self.btn_stop.pack(side="left", padx=4)
        self.btn_apply = ttk.Button(bar2, text="Thêm bản đã tối ưu vào danh sách bot", command=self.apply, state="disabled")
        self.btn_apply.pack(side="left", padx=4)
        self.btn_save = ttk.Button(bar2, text="Lưu thông số (JSON)...", command=self.save, state="disabled")
        self.btn_save.pack(side="left")
        self.pb = ttk.Progressbar(bar2, length=260)
        self.pb.pack(side="left", padx=8)
        self.pl = ttk.Label(bar2, text="")
        self.pl.pack(side="left")
        self.txt = tk.Text(f, height=11, wrap="word")
        self.txt.pack(fill="both", expand=True, padx=6, pady=6)

    # ------------------------------------------------------------ bảng tham số
    def _refresh_bots(self):
        self.bot["values"] = [e["label"] for e in self.app.entries]

    def load_space(self):
        self._refresh_bots()
        i = self.bot.current()
        if i < 0 or i >= len(self.app.entries):
            messagebox.showinfo("Chưa chọn bot", "Chọn 1 bot trong danh sách (thêm bot ở tab So sánh trước).")
            return
        self.idx = i
        self.base = copy.deepcopy(self.app.entries[i]["params"])
        self.space = build_space(self.base)
        self._fill()

    def _fill(self):
        self.tree.delete(*self.tree.get_children())
        names = {"eval": "Chấm điểm", "sim": "Vật lý"}
        for i, it in enumerate(self.space):
            self.tree.insert("", "end", iid=str(i), values=(
                "✓" if it["use"] else "", names[it["sec"]], it["key"], it["v0"], "%g" % it["lo"], "%g" % it["hi"]))

    def _bulk(self, on):
        for it in self.space:
            it["use"] = (on and it["sec"] == "eval")
        self._fill()

    def _dbl(self, ev):
        iid = self.tree.identify_row(ev.y)
        if not iid:
            return
        it = self.space[int(iid)]
        if self.tree.identify_column(ev.x) == "#1":
            it["use"] = not it["use"]
        else:
            s = simpledialog.askstring("Biên tìm kiếm", "%s.%s  (gốc %s)\nNhập: dưới trên" % (it["sec"], it["key"], it["v0"]),
                                       initialvalue="%g %g" % (it["lo"], it["hi"]))
            if s is None:
                return
            try:
                lo, hi = [float(x) for x in s.replace(",", " ").split()[:2]]
                if hi <= lo:
                    raise ValueError
                it["lo"], it["hi"] = lo, hi
            except Exception:
                messagebox.showerror("Sai biên", "Cần 2 số, trên > dưới.")
        self._fill()

    # ------------------------------------------------------------ chạy
    def log(self, s):
        self.q.put(("log", s))

    def start(self):
        if self.running:
            return
        if not self.space or self.idx is None or self.idx >= len(self.app.entries):
            messagebox.showinfo("Chưa nạp", "Bấm 'Nạp thông số của bot' trước.")
            return
        try:
            g, _n, _s0, workers = self.app._game_cfg()
            cfg = {"algo": "cma" if self.v["algo"].get().startswith("CMA") else "random",
                   "pop": int(self.v["pop"].get()), "gens": int(self.v["gens"].get()), "games": int(self.v["games"].get()),
                   "seed0": int(self.v["seed0"].get()), "sigma0": float(self.v["sigma0"].get()),
                   "val_games": int(self.v["val_games"].get()), "val_seed0": int(self.v["val_seed0"].get()),
                   "rotate": bool(self.rotate.get())}
            if min(cfg["pop"], cfg["gens"], cfg["games"], cfg["val_games"]) < 1 or cfg["pop"] < 4:
                raise ValueError("Ứng viên/thế hệ >= 4; các số còn lại >= 1.")
        except Exception as ex:
            messagebox.showerror("Sai cài đặt", str(ex))
            return
        if not any(it["use"] for it in self.space):
            messagebox.showinfo("Chưa chọn", "Bật ít nhất 1 thông số để tối ưu.")
            return
        e = self.app.entries[self.idx]
        path, label = e["path"], e["label"]
        base, space = copy.deepcopy(self.base), copy.deepcopy(self.space)
        out_dir = os.path.dirname(os.path.abspath(path))
        self.stop = StopFlag()
        self.running, self.final, self.done_n, self.t0, self.live_n = True, None, 0, time.time(), 0
        self.txt.delete("1.0", "end")
        self.btn_run.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.btn_apply.configure(state="disabled")
        self.btn_save.configure(state="disabled")
        self._label = label
        self._path = path
        self.log("Tối ưu '%s' (%s): %d thông số, %d ứng viên x %d ván x %d thế hệ. Mỗi ván xong được lưu ngay vào %s - tắt giữa chừng thì chạy lại đúng cài đặt này để tiếp tục." % (
            label, "CMA-ES" if cfg["algo"] == "cma" else "Random search", sum(1 for it in space if it["use"]), cfg["pop"], cfg["games"], cfg["gens"], out_dir))

        def prog(d, total=None, cached=False):
            self.q.put(("prog", (d, total, cached)))

        def run():
            try:
                res = run_tuning(self.A, path, base, space, g, cfg, workers, self.stop, self.log, prog, out_dir, label, bool(self.fresh.get()))
                self.q.put(("done", (res, space)))
            except Stopped as ex:
                self.q.put(("stopped", ex.args))
            except Exception:
                self.q.put(("err", traceback.format_exc()))

        threading.Thread(target=run, daemon=True).start()

    def stop_run(self):
        if self.stop:
            self.stop.set()

    def _finish(self):
        self.running = False
        self.btn_run.configure(state="normal")
        self.btn_stop.configure(state="disabled")

    def _poll(self):
        try:
            while True:
                kind, d = self.q.get_nowait()
                if kind == "log":
                    self.txt.insert("end", d + "\n")
                    self.txt.see("end")
                elif kind == "prog":
                    delta, total, cached = d
                    if total is not None:
                        self.total = max(1, total)
                        self.pb.configure(maximum=self.total, value=0)
                    self.done_n += delta
                    if not cached:
                        self.live_n += delta
                    self.pb.configure(value=self.done_n)
                    el = time.time() - self.t0
                    eta = el / max(1, self.live_n) * (self.total - self.done_n) if self.live_n else 0
                    self.pl.configure(text="%d/%d ván - còn ~%d phút" % (self.done_n, self.total, eta / 60))
                elif kind == "stopped":
                    self._finish()
                    self.txt.insert("end", "Đã dừng. Mọi ván đã xong đều được lưu; bấm Bắt đầu lại với đúng cài đặt này để chạy tiếp.\n")
                    if d:
                        self.final = {"final": {"params": d[0]}, "rows": [], "improved": True, "out_path": d[1]}
                        self.txt.insert("end", "Nút 'Thêm bản đã tối ưu...' dùng bộ tốt nhất hiện tại (CHƯA kiểm chứng); chi tiết: %s\n" % d[1])
                        self.btn_apply.configure(state="normal")
                        self.btn_save.configure(state="normal")
                elif kind == "err":
                    self._finish()
                    self.txt.insert("end", "[Lỗi]\n%s\n" % d)
                elif kind == "done":
                    self._finish()
                    self._show_result(*d)
        except queue.Empty:
            pass
        self.f.after(200, self._poll)

    def _show_result(self, res, space):
        self.final, self.res_space = res, space
        t = self.txt
        t.insert("end", "\n=== KIỂM CHỨNG (seed mới) ===\n")
        for r in res["rows"]:
            t.insert("end", "%-20s thắng %.1f%% (KTC %.0f-%.0f%%), điểm %.3f, lượt TB %.0f%s\n" % (
                r["label"], 100 * r["win"], 100 * r["lo"], 100 * r["hi"], r["score"], r["turns"], "   <-- CHỌN" if r is res["final"] else ""))
        if not res["improved"]:
            t.insert("end", "\nKhông bộ nào hơn bộ gốc trên tập kiểm chứng -> giữ bộ gốc. Thử: nhiều ván/ứng viên hơn, nhiều thế hệ, biên hẹp hơn, hoặc ít thông số hơn.\n")
        else:
            t.insert("end", "\nThông số đã đổi:\n")
            for k, v in changed_values(res["final"]["u"], space).items():
                t.insert("end", "  %-32s %s\n" % (k, ("%.4g" % v) if isinstance(v, float) else v))
            t.insert("end", "Nếu KTC của bộ mới chồng nhiều lên bộ gốc thì chưa chắc hơn thật - tăng 'Ván kiểm chứng' để chắc.\n")
        t.insert("end", "Đã lưu: %s\n" % res["out_path"])
        t.see("end")
        self.btn_apply.configure(state="normal")
        self.btn_save.configure(state="normal")

    def apply(self):
        if not self.final:
            return
        self.app._add_entry(self._path, self._label + " (tối ưu)", copy.deepcopy(self.final["final"]["params"]))

    def save(self):
        if not self.final:
            return
        p = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if p:
            with open(p, "w", encoding="utf-8") as f:
                json.dump({k: v for k, v in self.final["final"]["params"].items()}, f, ensure_ascii=False, indent=1, default=float)
