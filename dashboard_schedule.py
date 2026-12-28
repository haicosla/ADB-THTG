"""
dashboard_schedule.py — Hẹn Giờ Tự Động: kiểm tra định kỳ lịch nào tới giờ chạy, xếp hàng chờ theo giả lập, thực thi 1 lượt lịch (đăng xuất/đăng nhập tài khoản xoay vòng + các Hoạt Động đã chọn), và cửa sổ quản lý lịch '⏰ Hẹn Giờ' (thêm/sửa/xoá lịch, gán Giả Lập ↔ Tài Khoản).

Đây là 1 phần của class DashboardApp (xem dashboard.py), tách riêng thành
1 Mixin theo chức năng để dễ đọc/sửa - mọi tham chiếu "self." trong file
này trỏ vào cùng 1 instance DashboardApp như khi mọi hàm còn nằm chung
1 file (không đổi hành vi, chỉ tổ chức lại code).
"""

import copy
import json
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import window_geometry as wg

from adb_helper import ADBHelper
from logic_engine import LogicEngine
from window_finder import WindowFinder
import task_registry
import account_manager
import scheduler
import variables_registry
import activity_groups
import notifier
import session_report
import session_journal
from dashboard_theme import *
from dashboard_widgets import RoundedButton, DarkCheck, FlowBar, _bind_esc_close, Tooltip, ThemedToplevel
from dashboard_missed import MissedSchedulesDialog

# ================= HÀNH ĐỘNG HỆ THỐNG (chọn được ngay trong danh sách
# "🎯 Chọn Hoạt Động" của 1 lịch, XEN KẼ với các Hoạt Động (macro) bình
# thường - id dùng tiền tố "__sys__" để chắc chắn KHÔNG trùng với id thật
# của Hoạt Động (task_registry) hay Tài khoản (account_manager) nào. Xem
# _build_activity_steps() và _exec_system_action() bên dưới. =================
SYS_EMU_ON = "__sys__emu_on"
SYS_EMU_OFF = "__sys__emu_off"
SYS_LOGOUT = "__sys__logout"
SYS_LOGIN_PREFIX = "__sys__login:"  # + tai_khoan_id ngay sau dấu ":"
SYS_GROUP_LABEL = "⚙ Hành động hệ thống"


class ScheduleMixin:
    # ================= HẸN GIỜ TỰ ĐỘNG =================
    def _check_schedules(self):
        """Chạy mỗi 20s (xem __init__) - kiểm tra từng lịch trong
        schedules.json xem đã đến giờ chưa (scheduler.is_due), nếu có thì
        trigger ngay (scheduler.mark_triggered + lưu file TRƯỚC khi chạy
        xong, xem lý do trong scheduler.py)."""
        if getattr(self, "_resume_dialog_open", False):
            # đang hỏi 'chạy tiếp phiên dở' - chờ người dùng trả lời xong rồi mới xét lịch/bù lịch bỏ lỡ
            self.root.after(5000, self._check_schedules)
            return
        try:
            now = datetime.now()
            due_list = [e for e in self.schedules if scheduler.is_due(e, now)]

            # LẦN KIỂM TRA ĐẦU TIÊN sau khi mở app: tách riêng các lịch đã
            # BỎ LỠ (mốc giờ hẹn rơi vào lúc chương trình đang TẮT - sớm hơn
            # lúc mở app) ra khỏi các lịch vừa tới giờ bình thường - lịch bỏ
            # lỡ KHÔNG tự chạy nữa mà hiện bảng cho người dùng chọn chạy bù
            # hay không (xem _handle_missed_schedules). Các lần kiểm tra sau
            # (app đang mở) hành xử y như cũ.
            missed_list = []
            if not getattr(self, "_missed_startup_checked", True):
                self._missed_startup_checked = True
                start_time = getattr(self, "_app_start_time", None)
                if start_time is not None:
                    missed_list = [e for e in due_list
                                   if (scheduler.last_due_time(e, now) or now) < start_time]
                    missed_ids = {id(e) for e in missed_list}
                    due_list = [e for e in due_list if id(e) not in missed_ids]

            if due_list:
                # mốc đến hạn SỚM hơn được chạy / xếp hàng chờ trước
                due_list.sort(key=lambda e: scheduler.last_due_time(e, now) or now)
                for entry in due_list:
                    scheduler.mark_triggered(entry, now)
                scheduler.save_schedules(self.schedules)
                _done_once = []
                for entry in due_list:
                    ok = self._trigger_schedule(entry)
                    if ok is not False and scheduler.is_one_shot(entry):
                        _done_once.append(entry)
                if _done_once:
                    self._remove_one_shot_schedules(_done_once)

            if missed_list:
                self._handle_missed_schedules(missed_list, now)

            # CẢNH BÁO 1 LẦN/NGÀY cho các lịch đang TẮT ('Bật' chưa tick)
            # nhưng lẽ ra đã tới giờ chạy - nếu không có dòng này, người
            # dùng quên tick 'Bật' sẽ thấy lịch "im lặng không chạy" mà
            # KHÔNG có bất kỳ log nào giải thích vì sao (is_due trả về
            # False ngay từ bước kiểm tra 'bat', không rớt vào due_list).
            today = now.strftime("%Y-%m-%d")
            for entry in self.schedules:
                if entry.get("bat", True):
                    continue
                if not scheduler.would_be_due_if_enabled(entry, now):
                    continue
                if self._disabled_schedule_notified.get(entry.get("id")) == today:
                    continue
                self._disabled_schedule_notified[entry.get("id")] = today
                self._log("warn", f"⏰ Lịch '{entry.get('ten', '?')}' đã tới giờ hẹn nhưng đang ở trạng thái "
                                   f"TẮT ('Bật' chưa tick) nên KHÔNG tự chạy - vào '⏰ Hẹn Giờ' tick 'Bật' "
                                   f"rồi bấm 💾 nếu muốn lịch này tự chạy.")
        except Exception as e:
            self._log("error", f"Lỗi kiểm tra lịch hẹn giờ: {e}")
        finally:
            self.root.after(20000, self._check_schedules)

    # ================= HÀNH ĐỘNG HẸN GIỜ KẾ TIẾP =================
    # Dùng cho popup "Điều Khiển" (dashboard_popup_ctl.py) và thanh "⏳ Đang chạy"
    # ở Nhật Ký thời gian thực (dashboard_log.py): cho biết lịch Hẹn Giờ nào sẽ chạy
    # kế tiếp trên 1 giả lập (hoặc trên bất kỳ giả lập nào nếu emulator_index=None).
    # Chỉ tính các lịch đang BẬT và đã gán đủ Hoạt Động + Giả Lập (giống ô
    # "Lịch chạy tiếp theo" trong cửa sổ Hẹn Giờ). Có cache ngắn vì popup vẽ lại mỗi 0,4s.
    _NEXT_SCHED_TTL = 10.0

    @staticmethod
    def _fmt_countdown(delta_seconds):
        s = max(0, int(delta_seconds))
        if s < 60:
            return "sắp chạy"
        h, m = divmod(s // 60, 60)
        d, h = divmod(h, 24)
        if d:
            return f"còn {d} ngày {h}g"
        return f"còn {h}g{m:02d}p" if h else f"còn {m}p"

    def _next_schedule_for_emulator(self, emulator_index=None, now=None):
        """(mốc kế tiếp: datetime, tên lịch) sớm nhất của giả lập `emulator_index`
        (None = bất kỳ giả lập nào); None nếu không có lịch nào phù hợp."""
        now = now or datetime.now()
        key = None if emulator_index is None else str(emulator_index)
        best = None
        for e in list(getattr(self, "schedules", None) or []):
            try:
                if not e.get("bat", True) or not e.get("hoat_dong_ids"):
                    continue
                gan = e.get("gan_may_tk") or {}
                if (not gan) if key is None else (key not in gan):
                    continue
                nxt = scheduler.next_due_time(e, now)
            except Exception:
                continue
            if best is None or nxt < best[0]:
                best = (nxt, e.get("ten") or "Lịch không tên")
        return best

    def _next_schedule_text(self, emulator_index=None):
        """Chuỗi ngắn kiểu 'Ca sáng lúc 14:30 (còn 1g05p)'; '' nếu không có lịch."""
        cache = getattr(self, "_next_sched_cache", None)
        if cache is None:
            cache = self._next_sched_cache = {}
        t0 = time.monotonic()
        hit = cache.get(emulator_index)
        if hit and t0 - hit[0] < self._NEXT_SCHED_TTL:
            return hit[1]
        text = ""
        try:
            now = datetime.now()
            best = self._next_schedule_for_emulator(emulator_index, now)
            if best:
                nxt, ten = best
                fmt = "%H:%M" if nxt.date() == now.date() else "%d/%m %H:%M"
                text = f"{ten} lúc {nxt.strftime(fmt)} ({self._fmt_countdown((nxt - now).total_seconds())})"
        except Exception:
            text = ""
        cache[emulator_index] = (t0, text)
        return text

    def _remove_one_shot_schedules(self, entries, reason="đã chạy xong 1 lần"):
        """Xoá các lịch 'CHẠY 1 LẦN' (ô Lặp lại = 00:00, scheduler.is_one_shot) khỏi self.schedules +
        schedules.json. Chỉ gọi SAU khi lượt trigger đã giao việc (đã chạy hoặc đã xếp hàng chờ -
        job trong hàng chờ tự chứa đủ dữ liệu nên không cần lịch còn tồn tại)."""
        ids = {e.get("id") for e in entries if scheduler.is_one_shot(e)}
        if not ids:
            return
        names = [e.get("ten", "Lịch không tên") for e in entries if e.get("id") in ids]
        self.schedules = [e for e in self.schedules if e.get("id") not in ids]
        scheduler.save_schedules(self.schedules)
        self._next_sched_cache = {}
        self._log("info", f"🗑 Đã tự xoá lịch chạy 1 lần ({reason}): " + ", ".join(f"'{n}'" for n in names) + ".")

    # ================= ⏲ CHẠY SAU (từ 'Chọn Hành Động Để Chạy') =================
    def _open_run_later_dialog(self, parent, items, emulators, assignment, no_login, on_done):
        """Hỏi giờ rồi thêm 1 lịch 'chạy 1 lần' vào Hẹn Giờ (tự xoá sau khi tới giờ, xem _check_schedules)."""
        win = ThemedToplevel(parent)
        win.title("Chạy Sau")
        win.configure(bg=COL_PANEL)
        win.transient(parent)
        win.resizable(False, False)
        _bind_esc_close(win)

        tk.Label(win, text="⏲ Giờ chạy (HH:MM) - giờ đã qua thì hiểu là ngày mai", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 10, "bold")).pack(padx=16, pady=(14, 6))
        time_var = tk.StringVar(value=(datetime.now() + timedelta(hours=1)).strftime("%H:%M"))
        ent = ttk.Entry(win, textvariable=time_var, width=8, justify="center", font=("Segoe UI", 14))
        ent.pack()
        quick = tk.Frame(win, bg=COL_PANEL)
        quick.pack(pady=8)
        for text, mins in (("+15 phút", 15), ("+30 phút", 30), ("+1 giờ", 60), ("+2 giờ", 120), ("+4 giờ", 240)):
            RoundedButton(quick, text, bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                          padx=8, pady=4, command=lambda m=mins: time_var.set(
                              (datetime.now() + timedelta(minutes=m)).strftime("%H:%M"))).pack(side="left", padx=2)

        def _ok(_event=None):
            try:
                pairs = scheduler.parse_gio_hen_list(time_var.get())
                if len(pairs) != 1:
                    raise ValueError("Chỉ nhập 1 giờ.")
            except ValueError as ex:
                messagebox.showwarning("Giờ chưa đúng", str(ex), parent=win)
                return
            when = self._add_run_later_schedule(pairs[0], items, emulators, assignment, no_login)
            win.destroy()
            on_done()
            messagebox.showinfo("Đã hẹn giờ", f"Sẽ chạy 1 lần lúc {when.strftime('%H:%M %d/%m')}.\n"
                                              f"Xem / sửa / xoá ở '⏰ Hẹn Giờ'. Chương trình phải đang mở.")

        ent.bind("<Return>", _ok)
        bar = tk.Frame(win, bg=COL_PANEL)
        bar.pack(pady=(0, 12))
        RoundedButton(bar, "✔ Hẹn Giờ", command=_ok, bg=COL_GREEN, container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=16, pady=6).pack(side="left", padx=4)
        RoundedButton(bar, "✖ Huỷ", command=win.destroy, bg=COL_RED, container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=12, pady=6).pack(side="left", padx=4)
        ent.focus_set()

    def _add_run_later_schedule(self, hhmm, items, emulators, assignment, no_login=False):
        """Tạo lịch chạy 1 lần lúc `hhmm` = (giờ, phút) sắp tới. Trả về datetime sẽ chạy."""
        now = datetime.now()
        when = now.replace(hour=hhmm[0], minute=hhmm[1], second=0, microsecond=0)
        if when <= now:
            when += timedelta(days=1)
        names = " → ".join(n for *_x, n in items)
        name = f"⏲ Chạy sau: {names}"
        entry = {
            "id": scheduler.new_schedule_id(),
            "ten": name if len(name) <= 60 else name[:59] + "…",
            "gio_hen": when.strftime("%H:%M"),
            "interval_hours": 24,
            "chay_mot_lan": True,
            "chu_ky_xoay_tk_gio": 0,
            "hoat_dong_ids": [key if kind == "t" else activity_groups.GROUP_PREFIX + str(key)
                              for kind, key, _obj, _n in items],
            "gan_may_tk": {str(e.index): list(assignment.get(e.index) or []) for e in emulators},
            "khong_tu_login": bool(no_login),
            "bat": True,
            "moc_neo": when.strftime("%Y-%m-%d"),
        }
        self.schedules = scheduler.upsert_schedule(self.schedules, entry)
        scheduler.save_schedules(self.schedules)
        self._next_sched_cache = {}
        self._log("success", f"⏲ Đã hẹn '{entry['ten']}' chạy 1 lần lúc {when.strftime('%H:%M %d/%m')} trên "
                             + ", ".join(e.name for e in emulators) + ".")
        return when

    def _handle_missed_schedules(self, missed_entries, now):
        """Hiện bảng '⏰ Lịch Hẹn Giờ Đã Bỏ Lỡ' (dashboard_missed.py) cho các
        lịch đã tới giờ lúc chương trình đang tắt, để người dùng TICK chọn
        lịch nào chạy bù:
          - Lịch được tick: chạy bù NGAY theo đúng thứ tự trong bảng (mốc bị
            lỡ sớm nhất chạy trước; cùng mốc thì theo thứ tự trong file), mỗi
            lịch giữ nguyên thứ tự Hoạt Động đã lưu - qua _trigger_schedule
            như mọi lượt lịch khác (giả lập bận thì tự xếp hàng chờ).
          - Lịch KHÔNG tick (kể cả khi bấm 'Không chạy gì', nút X, ESC): KHÔNG
            chạy, và được ĐẶT THÀNH 'VỪA CHẠY XONG' (scheduler.mark_triggered
            như lúc thực sự vừa chạy) - nên lần chạy kế tiếp là mốc giờ hẹn
            tiếp theo, không bị hỏi/chạy bù lại.
        Chạy trong luồng giao diện, chờ người dùng chọn xong mới đi tiếp
        (các tác vụ nền đang chạy, nếu có, vẫn chạy bình thường trong lúc chờ).
        Nếu bảng lỗi không mở được thì chạy bù tất cả như hành vi cũ."""
        order = sorted(range(len(missed_entries)),
                       key=lambda i: (scheduler.last_due_time(missed_entries[i], now) or now, i))
        entries = [missed_entries[i] for i in order]

        tasks_by_id = {
            (t.get("id") or task_registry.make_task_id(t.get("file_json", ""))): t for t in self.tasks
        }
        rows = []
        for e in entries:
            act_names = []
            for tid in e.get("hoat_dong_ids", []):
                t = tasks_by_id.get(tid)
                act_names.append(t.get("ten_hien_thi") or tid if t else f"{tid} (không còn trong Danh Mục)")
            rows.append({
                "ten": e.get("ten", "Lịch không tên"),
                "missed_at": scheduler.last_due_time(e, now),
                "missed_count": scheduler.missed_count(e, now) or 1,
                "activities": act_names,
                "emulators": [f"#{k}" for k in (e.get("gan_may_tk") or {}).keys()],
            })

        self._log("warn", f"⏰ Có {len(entries)} lịch hẹn giờ đã BỎ LỠ lúc chương trình đang tắt - chờ bạn chọn "
                           f"chạy bù lịch nào ở bảng '⏰ Lịch Hẹn Giờ Đã Bỏ Lỡ'.")
        try:
            dlg = MissedSchedulesDialog(self.root, rows)
            self.root.wait_window(dlg.win)
            picked = dlg.result
            if getattr(dlg, "auto_ran", False):
                self._log("info", "⏱ Quá 60 giây không thao tác ở bảng lịch bỏ lỡ - tự CHẠY BÙ các lịch đã tick.")
        except Exception as e:
            self._log("error", f"Không mở được bảng lịch đã bỏ lỡ ({e}) - chạy bù TẤT CẢ như trước đây.")
            picked = list(range(len(entries)))
        if picked is None:
            # Cửa sổ bị đóng cùng lúc app tắt - không quyết định gì, lần mở sau sẽ hỏi lại.
            return

        picked_set = set(picked)
        decided_at = datetime.now()
        # Đánh dấu 'vừa chạy xong' TẤT CẢ (cả tick lẫn không tick) và lưu TRƯỚC
        # khi chạy - cùng lý do như _check_schedules (xem scheduler.py).
        for e in entries:
            scheduler.mark_triggered(e, decided_at)
        scheduler.save_schedules(self.schedules)

        _once_done = []
        _once_skipped = []
        for i, e in enumerate(entries):
            name = e.get("ten", "Lịch không tên")
            if i in picked_set:
                self._log("info", f"⏰ Chạy bù lịch '{name}' (đã lỡ mốc {rows[i]['missed_at'].strftime('%H:%M %d/%m')}).")
                try:
                    if self._trigger_schedule(e) is not False and scheduler.is_one_shot(e):
                        _once_done.append(e)
                except Exception as ex:
                    self._log("error", f"Lỗi khi chạy bù lịch '{name}': {ex}")
            elif scheduler.is_one_shot(e):
                # Lịch chạy 1 lần mà người dùng chọn KHÔNG chạy bù -> mốc duy nhất đã qua, xoá luôn.
                _once_skipped.append(e)
            else:
                nxt = scheduler.next_due_time(e, decided_at)
                self._log("info", f"⏭ Bỏ qua lịch '{name}' đã lỡ - đặt là 'vừa chạy xong', lần chạy kế tiếp "
                                   f"lúc {nxt.strftime('%H:%M %d/%m')}.")
        if _once_done:
            self._remove_one_shot_schedules(_once_done)
        if _once_skipped:
            self._remove_one_shot_schedules(_once_skipped, reason="bỏ qua, không chạy bù")

    def _trigger_schedule(self, entry):
        """Tới giờ 1 lịch - dựng danh sách Hoạt Động tương ứng, rồi CHẠY theo
        đúng bảng gán THỦ CÔNG 'gan_may_tk' đã soạn sẵn qua '🔗 Gán GL/TK':
        {str(emulator_index): [tai_khoan_id, ...]}. Mỗi giả lập có mặt trong
        bảng gán luôn được chạy trên 1 luồng riêng (giống cơ chế đa luồng của
        nút CHẠY thủ công):
          - Danh sách tài khoản KHÔNG rỗng: xoay vòng Đăng Xuất - Đăng Nhập -
            chạy Hoạt Động cho từng tài khoản, y hệt '👥 Xoay Vòng Tài Khoản'.
          - Danh sách tài khoản RỖNG: chạy thẳng các Hoạt Động 1 lần trên
            giả lập đó, KHÔNG đăng xuất/đăng nhập đổi tài khoản gì cả."""
        name = entry.get("ten", "Lịch không tên")
        # GIỮ NGUYÊN thứ tự đã lưu trong hoat_dong_ids (list, do người dùng
        # tự sắp xếp ⬆️⬇️ ở popup "Chọn Hoạt Động") - KHÔNG chuyển qua set()
        # nữa vì set không có thứ tự, làm mất hẳn thứ tự chạy đã chọn.
        hoat_dong_ids = list(entry.get("hoat_dong_ids", []))
        gan_may_tk = entry.get("gan_may_tk") or {}
        # Hành Động Cuối RIÊNG của lịch này (độc lập với Hành Động Cuối
        # GỘP theo giả lập, xem _apply_post_run_options_for_schedule() bên
        # dưới) - CHUA soạn (rỗng) thì lượt chạy này rơi về dùng Hành Động
        # Cuối chung của giả lập như trước đây, KHÔNG mất tính năng cũ.
        final_ids = list(entry.get("hanh_dong_cuoi_ids", []))
        # Biến cho lượt chạy này: nền = "🧩 Quản Lý Biến", biến RIÊNG của lịch
        # (entry['bien_cai_dat']) được ƯU TIÊN DÙNG TRƯỚC - xem
        # _get_schedule_preset_vars(). Chụp lại 1 lần lúc trigger (giống
        # `activities`) để lượt xếp hàng chờ giả lập cũng dùng đúng giá trị này.
        schedule_vars = self._get_schedule_preset_vars(entry)

        tasks_by_id = {
            (t.get("id") or task_registry.make_task_id(t.get("file_json", ""))): t for t in self.tasks
        }
        accounts_by_id = {a.get("id"): a for a in account_manager.load_accounts()}
        # Dựng `activities` ĐÚNG THEO thứ tự trong hoat_dong_ids (không phải
        # thứ tự chung trong Danh Mục Hoạt Động nữa) - id nào không còn tồn
        # tại (Hoạt Động đã bị xoá khỏi Danh Mục) sẽ tự bị bỏ qua. Cũng NHẬN
        # DIỆN LUÔN các "Hành động hệ thống" (Bật/Tắt giả lập, Đăng xuất,
        # Đăng nhập 1 tài khoản cụ thể) đã chọn xen kẽ - xem
        # _build_activity_steps().
        activities = self._build_activity_steps(hoat_dong_ids, tasks_by_id, accounts_by_id)
        if not activities:
            self._log("error", f"⏰ Lịch '{name}' đến giờ chạy nhưng không tìm thấy Hoạt Động/Hành động nào khớp "
                                f"(có thể đã bị xoá khỏi Danh Mục) - bỏ qua lượt này.")
            return False

        if not gan_may_tk:
            self._log("error", f"⏰ Lịch '{name}' đến giờ chạy nhưng chưa gán Giả Lập nào - bấm '🔗 Gán GL/TK' "
                                f"rồi lưu lại - bỏ qua lượt này.")
            return False

        n_tk_dong = sum(1 for v in gan_may_tk.values() if v)
        self._log("info", f"⏰ Lịch '{name}' đến giờ chạy - {len(activities)} hoạt động trên "
                           f"{len(gan_may_tk)} giả lập ({n_tk_dong} giả lập có xoay vòng tài khoản).")
        own_vars = scheduler.get_schedule_vars(entry)
        if own_vars:
            self._log("info", f"⏰ Lịch '{name}' - 🧩 biến RIÊNG của lịch (ưu tiên dùng trước): "
                               + ", ".join(f"{k}={v}" for k, v in own_vars.items()))

        for idx_str, tk_ids in gan_may_tk.items():
            try:
                idx = int(idx_str)
            except (TypeError, ValueError):
                continue
            accs_full = [accounts_by_id[tid] for tid in tk_ids if tid in accounts_by_id and accounts_by_id[tid].get("bat", True)]
            # Áp dụng 'Chu kỳ xoay tài khoản' RIÊNG của lịch này (nếu có đặt,
            # xem scheduler.resolve_rotation_accounts) - mặc định (= 0) vẫn
            # chạy HẾT accs_full như cũ; > 0 thì chỉ lấy ĐÚNG 1 tài khoản
            # đang tới lượt, và MUTATE trạng thái xoay vòng ngay trong entry
            # (lưu file bên dưới, sau khi xử lý xong TẤT CẢ giả lập của lịch
            # này).
            accs = scheduler.resolve_rotation_accounts(entry, idx_str, accs_full)
            if accs_full and accs and accs != accs_full:
                ten_tk = accs[0].get("ten_hien_thi") or accs[0].get("username") or "?"
                self._log("info", f"⏰ Lịch '{name}' - giả lập #{idx}: đang xoay tới tài khoản '{ten_tk}' "
                                   f"({len(accs_full)} tài khoản trong danh sách).")

            # Biến RIÊNG TỪNG GIẢ LẬP của lịch (🛍 Cài Đặt Shop Theo Giả Lập, khoá
            # bien_theo_gia_lap) đè lên biến chung của lịch cho ĐÚNG giả lập này.
            # Hành Động Cuối RIÊNG của giả lập này (nếu đã soạn) - không thì dùng chung của lịch.
            final_ids = scheduler.get_emulator_final_ids(entry, idx)
            emu_vars = scheduler.get_emulator_vars(entry, idx)
            run_vars = {**schedule_vars, **emu_vars} if emu_vars else schedule_vars
            if emu_vars:
                self._log("info", f"⏰ Lịch '{name}' - giả lập #{idx}: 🛍 biến RIÊNG giả lập (đè biến chung): "
                                   + ", ".join(f"{k}={v}" for k, v in emu_vars.items()))

            if self.program_paused or idx in self._busy_emulator_indexes:
                # Đang tạm dừng cả chương trình, hoặc giả lập đang bận (đang chạy tay HOẶC 1 lịch khác/lượt
                # trước của CHÍNH lịch này còn dở dang) -> XẾP HÀNG CHỜ thay
                # vì bỏ qua hẳn - sẽ tự chạy ngay khi giả lập rảnh (xem
                # _after_emulator_freed), không cần người dùng làm gì thêm.
                # Dùng chung self._emulator_job_queue với lượt CHẠY tay/Chạy
                # Ngay (xem _queue_job) - "▶ Chạy Ngay" của 1 lịch cũng đi
                # qua đúng đường này vì cũng gọi _trigger_schedule().
                queue_len = self._enqueue_job(
                    idx,
                    {"kind": "schedule", "name": name, "accs": accs, "activities": activities,
                     "final_ids": final_ids, "schedule_vars": run_vars,
                     "schedule_id": entry.get("id"), "no_login": bool(entry.get("khong_tu_login")),
                     # lịch 1 lần bị xoá ngay sau khi giao việc -> job tự mang danh sách để còn khôi phục được
                     "one_shot_ids": hoat_dong_ids if scheduler.is_one_shot(entry) else None}
                )
                why = "chương trình đang TẠM DỪNG" if self.program_paused \
                    else f"giả lập #{idx} đang bận (đang chạy tay hoặc 1 lịch khác)"
                when = "khi bấm '▶ Tiếp Tục'" if self.program_paused else "ngay khi giả lập rảnh"
                self._log("warn", f"⏰ Lịch '{name}': {why} - đã XẾP HÀNG CHỜ cho giả lập #{idx} (vị trí "
                                   f"{queue_len}), sẽ tự chạy {when}, KHÔNG bị bỏ qua.")
                continue

            self._start_schedule_worker(name, idx, accs, activities, final_ids, run_vars,
                                         schedule_id=entry.get("id"),
                                         no_login=bool(entry.get("khong_tu_login")),
                                         one_shot_ids=hoat_dong_ids if scheduler.is_one_shot(entry) else None)

        # Lưu lại NGAY nếu resolve_rotation_accounts() vừa MUTATE trạng thái
        # xoay vòng (tk_xoay_trang_thai) của lịch này ở vòng lặp trên - nếu
        # không lưu, lần trigger SAU sẽ không nhớ đã xoay tới đâu (mất trạng
        # thái khi tắt/mở lại app giữa chừng).
        scheduler.save_schedules(self.schedules)
        return True

    def _get_schedule_preset_vars(self, entry):
        """Biến áp dụng cho 1 lượt chạy của lịch `entry`: lấy giá trị ở "🧩
        Quản Lý Biến" làm nền, rồi biến RIÊNG của lịch (entry['bien_cai_dat'],
        đặt bằng nút '🧩' trên dòng lịch) GHI ĐÈ lên - tức biến cài đặt trong
        hẹn giờ được ƯU TIÊN DÙNG TRƯỚC, biến nào lịch không đặt thì dùng
        giá trị chung ở Quản Lý Biến. Đọc Quản Lý Biến lỗi -> vẫn chạy bằng
        biến riêng của lịch, không làm hỏng lượt chạy."""
        try:
            base = self._get_registry_preset_vars()
        except Exception as e:
            base = {}
            self._log("warn", f"⏰ Không đọc được 'Quản Lý Biến' ({e}) - chỉ dùng biến riêng của lịch.")
        return scheduler.merge_preset_vars(base, entry)

    def _note_schedule_actual_start(self, schedule_id):
        """Ghi lại lúc 1 giả lập của lịch THỰC SỰ bắt đầu chạy (chỉ với lịch bật '⏱ tính từ lúc
        chạy thật', xem scheduler._chain_due_time). Gọi từ _start_schedule_worker - có thể từ luồng
        nền (lượt lấy từ hàng chờ) nên việc ghi file luôn điều phối về luồng giao diện qua root.after."""
        if not schedule_id:
            return

        def _apply():
            try:
                for e in self.schedules:
                    if e.get("id") == schedule_id:
                        if e.get("tinh_tu_luc_chay"):
                            e["lan_chay_that_luc"] = datetime.now().isoformat(timespec="seconds")
                            scheduler.save_schedules(self.schedules)
                            self._next_sched_cache = {}
                        return
            except Exception:
                pass
        try:
            self.root.after(0, _apply)
        except Exception:
            pass

    def _start_schedule_worker(self, name, idx, accs, activities, final_ids=None, schedule_vars=None,
                                schedule_id=None, resume=None, no_login=False, one_shot_ids=None):
        """Đánh dấu giả lập #idx đang bận rồi chạy 1 luồng riêng cho lượt
        lịch này. Tách thành hàm riêng để dùng chung cho cả lượt chạy NGAY
        (khi đến giờ, giả lập đang rảnh) lẫn lượt LẤY TỪ HÀNG CHỜ ra chạy
        (khi giả lập vừa rảnh xong việc trước đó, xem _after_emulator_freed)."""
        self._busy_emulator_indexes.add(idx)
        self._note_schedule_actual_start(schedule_id)
        # Dọn cờ dừng/tạm dừng RIÊNG còn sót lại của đúng giả lập #idx (nếu
        # có từ lượt trước) - tránh lượt lịch MỚI bị coi là "đã bị dừng"
        # ngay từ đầu một cách oan uổng.
        self.stop_flags.pop(idx, None)
        self.pause_flags.pop(idx, None)
        self._active_schedule_count += 1
        self._refresh_run_control_buttons()
        self._update_status_label()
        threading.Thread(target=self._worker_run_schedule,
                          args=(name, idx, accs, activities, final_ids, schedule_vars, schedule_id, resume, no_login, one_shot_ids),
                          daemon=True).start()

    def _build_activity_steps(self, hoat_dong_ids, tasks_by_id, accounts_by_id, groups_by_id=None,
                               _visited_group_ids=None):
        """Chuyển `hoat_dong_ids` (danh sách id, GIỮ NGUYÊN thứ tự, CÓ THỂ
        LẶP LẠI - xem allow_duplicates ở popup '🎯 Chọn Hoạt Động') thành
        danh sách "bước chạy" thật (`activities`) cho 1 lượt lịch:
          - id khớp 1 Hoạt Động (macro) trong Danh Mục -> giữ nguyên dict
            Hoạt Động đó (như trước đây).
          - id là 1 trong các HẰNG SỐ SYS_* (xem đầu file) -> 1 "Hành động
            hệ thống" (Bật/Tắt giả lập, Đăng xuất, Đăng nhập 1 tài khoản cụ
            thể) - trả về 1 dict ĐÁNH DẤU bằng khoá "__he_thong__" (KHÔNG
            phải Hoạt Động thật, KHÔNG chạy qua LogicEngine) để
            _exec_system_action() xử lý riêng. "Đăng nhập" đính kèm sẵn
            TOÀN BỘ dict tài khoản đã chọn (khoá "tai_khoan") - nếu tài
            khoản đó đã bị xoá khỏi '👥 Quản Lý Tài Khoản' thì bỏ qua bước
            này (không tìm thấy trong accounts_by_id).
          - id có tiền tố GROUP_PREFIX ("GROUP:<id>") -> 1 THAM CHIẾU tới 1
            "Nhóm Hành Động" khác (xem activity_groups.py) - tự BUNG ĐỆ QUY
            thành đúng các bước con của Nhóm đó, TẠI VỊ TRÍ này (giữ nguyên
            thứ tự). Nhóm có thể LỒNG NHÓM khác bên trong (Nhóm A chứa Nhóm
            B) - `_visited_group_ids` chống LẶP VÔ HẠN nếu lỡ tạo vòng tự
            tham chiếu (Nhóm A chứa chính nó, hoặc A chứa B mà B lại chứa
            A) bằng cách bỏ qua (không bung nữa) Nhóm nào đã bung 1 lần
            trên CÙNG 1 nhánh đệ quy.
          - id không khớp gì cả (Hoạt Động/Tài khoản/Nhóm đã bị xoá) -> bỏ qua."""
        if groups_by_id is None:
            groups_by_id = activity_groups.groups_by_id()
        if _visited_group_ids is None:
            _visited_group_ids = frozenset()

        steps = []
        for tid in hoat_dong_ids:
            if tid == SYS_EMU_ON:
                steps.append({"__he_thong__": "bat_gia_lap", "ten_hien_thi": "🟢 [Hệ thống] Bật giả lập"})
            elif tid == SYS_EMU_OFF:
                steps.append({"__he_thong__": "tat_gia_lap", "ten_hien_thi": "🔴 [Hệ thống] Tắt giả lập"})
            elif tid == SYS_LOGOUT:
                steps.append({"__he_thong__": "dang_xuat", "ten_hien_thi": "🚪 [Hệ thống] Đăng xuất tài khoản"})
            elif tid.startswith(SYS_LOGIN_PREFIX):
                acc_id = tid[len(SYS_LOGIN_PREFIX):]
                acc = accounts_by_id.get(acc_id)
                if acc:
                    ten = acc.get("ten_hien_thi") or acc.get("username") or acc_id
                    steps.append({"__he_thong__": "dang_nhap", "tai_khoan": acc,
                                  "ten_hien_thi": f"🔑 [Hệ thống] Đăng nhập tài khoản: {ten}"})
                # acc không còn tồn tại -> lặng lẽ bỏ qua bước này, giống hệt
                # cách 1 Hoạt Động đã xoá khỏi Danh Mục bị bỏ qua.
            elif tid.startswith(activity_groups.GROUP_PREFIX):
                gid = tid[len(activity_groups.GROUP_PREFIX):]
                if gid in _visited_group_ids:
                    continue  # chống lặp vòng tự tham chiếu - xem docstring
                group = groups_by_id.get(gid)
                if group:
                    steps.extend(self._build_activity_steps(
                        group.get("hoat_dong_ids", []), tasks_by_id, accounts_by_id,
                        groups_by_id, _visited_group_ids | {gid}))
            elif tid in tasks_by_id:
                steps.append(tasks_by_id[tid])
        return steps

    def _exec_system_action(self, engine, emulator, act_entry, context_label, tag, login_entry, logout_entry,
                             event=False):
        """Thực thi 1 'Hành động hệ thống' (xem _build_activity_steps) tại
        ĐÚNG vị trí của nó trong thứ tự chạy - trả về True/False (thành
        công/thất bại) giống _exec_entry() để bên gọi log/xử lý nhất quán.

        LƯU Ý khi soạn thứ tự: sau 'Tắt giả lập', MỌI bước tiếp theo cần
        ADB (Hoạt Động thường, Đăng Xuất/Đăng Nhập) sẽ THẤT BẠI - chỉ nên
        đặt 'Tắt giả lập' làm bước CUỐI CÙNG. Sau 'Bật giả lập', engine vẫn
        dùng lại đúng adb_serial cũ (LDPlayer giữ nguyên serial theo index
        qua các lần bật/tắt) nên KHÔNG cần khởi tạo lại."""
        loai = act_entry.get("__he_thong__")
        ten = act_entry.get("ten_hien_thi", loai)
        # Đang tạm dừng -> đứng chờ (bước hệ thống không qua LogicEngine); bấm Dừng lúc chờ thì bỏ bước này.
        if self._is_pause_requested(emulator.index, event=event) and \
                self._make_stop_checker(emulator.index, event=event)():
            return False
        self._ctl_set_phase(emulator.index, str(ten))   # popup Dừng/Tạm Dừng hiện đúng bước hệ thống đang chạy

        if loai == "bat_gia_lap":
            # Dùng thông tin MỚI (find_by_index) thay vì `emulator` cũ - sau bước
            # 'Tắt giả lập' đối tượng cũ vẫn ghi running=True, dễ bị coi nhầm là
            # "đã bật sẵn" và bỏ qua việc bật lại.
            fresh = self.emu_manager.find_by_index(emulator.index)
            if fresh and self.emu_manager.is_ready(fresh):
                self._log("info", f"[{tag}] {ten}: giả lập '{emulator.name}' đã bật sẵn và sẵn sàng - bỏ qua "
                                   f"bước này.", emulator_name=emulator.name)
                return True
            # Dùng ensure_running() (thay vì tự launch()+wait_until_ready()
            # như trước) vì nó đã biết tự PHỤC HỒI giả lập đang TREO (tiến
            # trình LDPlayer vẫn "running" nhưng KHÔNG phản hồi ADB/chưa
            # boot xong) - gọi thẳng launch() lên 1 giả lập đang chạy dù
            # đang treo thường KHÔNG có tác dụng gì, phải tự TẮT HẲN rồi
            # khởi động lại mới phục hồi được (xem emulator_manager.
            # quit_and_wait_stopped/ensure_running).
            self._log("info", f"[{tag}] {ten}: đang bật giả lập '{emulator.name}'...", emulator_name=emulator.name)
            ready, auto_started = self.emu_manager.ensure_running(
                emulator.index, timeout=180,
                on_log=lambda lvl, msg: self._log(lvl, f"[{tag}] {ten}: {msg}", emulator_name=emulator.name))
            if not ready:
                return False
            self._log("success", f"[{tag}] {ten}: giả lập '{ready.name}' đã boot xong.", emulator_name=ready.name)
            # Cập nhật thông tin MỚI (hwnd/serial có thể đổi sau khi tắt rồi bật lại)
            # vào đối tượng đang dùng chung cho các bước sau.
            try:
                emulator.hwnd = ready.hwnd
                emulator.adb_serial = ready.adb_serial
                emulator.running = True
                engine.adb.device_id = ready.adb_serial
            except Exception:
                pass
            getattr(self, "_prev_sys_loai", {}).pop(emulator.index, None)
            # Vừa THẬT SỰ khởi động (kể cả 'Tắt' rồi 'Bật' lại) -> chờ boot-wait rồi
            # chạy Tự Login để vào game, bất kể bước này nằm ở đâu trong chuỗi.
            if auto_started:
                self._autologin_after_boot(engine, emulator, context_label=context_label, event=event)
            return True

        if loai == "tat_gia_lap":
            self._log("info", f"[{tag}] {ten}: đang tắt giả lập '{emulator.name}'...", emulator_name=emulator.name)
            ok, msg = self.emu_manager.quit_emulator(emulator.index)
            if not ok:
                self._log("error", f"[{tag}] {ten}: tắt giả lập thất bại - {msg}", emulator_name=emulator.name)
                return False
            # Chờ tiến trình tắt HẲN (tối đa 30s) - để bước 'Bật giả lập' liền sau
            # (tắt rồi bật lại) không thấy giả lập "còn sống" mà bỏ qua việc bật.
            stopped = self.emu_manager.wait_until_stopped(emulator.index, timeout=30)
            try:
                emulator.running = False
            except Exception:
                pass
            getattr(self, "_prev_sys_loai", {}).pop(emulator.index, None)
            self._log("success", f"[{tag}] {ten}: đã tắt giả lập '{emulator.name}'" +
                                  ("" if stopped else " (lệnh tắt đã gửi, chưa xác nhận dừng hẳn sau 30s)") +
                                  " - CÁC BƯỚC SAU (nếu có) cần ADB sẽ không chạy được.", emulator_name=emulator.name)
            return True

        if loai == "dang_xuat":
            if not logout_entry:
                self._log("error", f"[{tag}] {ten}: chưa có Hoạt Động 'account_logout' trong Danh Mục - bỏ qua "
                                    f"bước này.", emulator_name=emulator.name)
                return False
            # Chạy Tự Login TRƯỚC để chắc đang ở TRONG GAME thì 'account_logout' mới
            # bấm được nút Đăng Xuất (giống Xoay Vòng Tài Khoản/Log Nhanh).
            if not self._autologin_before_step(engine, emulator, context_label, tag, ten, event=event):
                return False
            ok = self._exec_entry(engine, emulator, logout_entry, preset_vars=None, tracked=False,
                                   context_label=context_label, event=event)
            # Ghi nhớ "bước vừa rồi là Đăng Xuất" (đặt SAU _exec_entry vì _exec_entry tự xoá cờ này).
            if not hasattr(self, "_prev_sys_loai"):
                self._prev_sys_loai = {}
            self._prev_sys_loai[emulator.index] = "dang_xuat"
            return ok

        if loai == "dang_nhap":
            if not login_entry:
                self._log("error", f"[{tag}] {ten}: chưa có Hoạt Động 'account_login' trong Danh Mục - bỏ qua "
                                    f"bước này.", emulator_name=emulator.name)
                return False
            # Ngay SAU 1 bước Đăng Xuất thì game đang ở màn hình đăng nhập - chạy Tự Login
            # xen giữa sẽ vào lại game bằng tài khoản cũ, phá luôn việc vừa đăng xuất -> bỏ qua.
            just_logged_out = getattr(self, "_prev_sys_loai", {}).get(emulator.index) == "dang_xuat"
            if just_logged_out:
                self._log("info", f"[{tag}] {ten}: ngay sau Đăng Xuất - không chạy Tự Login xen giữa.",
                           emulator_name=emulator.name)
            elif not self._autologin_before_step(engine, emulator, context_label, tag, ten, event=event):
                return False
            acc = act_entry.get("tai_khoan") or {}
            preset_vars = {"tk_user": acc.get("username", ""), "tk_pass": acc.get("password", "")}
            ok_dn = self._exec_entry(engine, emulator, login_entry, preset_vars=preset_vars, tracked=False,
                                      context_label=context_label, event=event)
            if not event:       # 🎁 Sự Kiện chạy lặp suốt ngày, không thuộc "phiên" -> không tính
                self._note_account_switch(emulator, acc)   # ⭐ xem dashboard_accounts.py::_restore_default_account
            return ok_dn

        self._log("warn", f"[{tag}] Bước hệ thống không xác định ('{loai}') - bỏ qua.", emulator_name=emulator.name)
        return False

    def _apply_post_run_options_for_schedule(self, engine, emulator, final_ids, tag):
        """Dispatcher: nếu lịch này ĐÃ soạn Hành Động Cuối RIÊNG
        (`final_ids` không rỗng, xem entry['hanh_dong_cuoi_ids'] và
        '🏁 Hành Động Cuối Của Lịch Này' ở popup sửa lịch) thì chạy ĐÚNG
        chuỗi bước đó (độc lập hẳn, KHÔNG chạy thêm Hành Động Cuối gộp
        theo giả lập nữa - tránh chạy 2 lần/đá nhau, vd lịch A muốn Tắt
        Giả Lập nhưng giả lập lại đang được gán Hành Động Cuối chung là
        Đăng Nhập TK khác). Lịch nào CHƯA soạn (rỗng) thì rơi về dùng
        Hành Động Cuối GỘP theo giả lập như trước đây (self._apply_post_run_options),
        không đổi hành vi cho các lịch cũ chưa cấu hình gì thêm."""
        if self._is_stop_requested(emulator.index):
            return
        if final_ids:
            # ⭐ Có đổi tài khoản + có TK mặc định -> Đăng Xuất/Đăng Nhập lại TK mặc định TRƯỚC Hành Động Cuối
            # (lịch không có Hành Động Cuối riêng thì _apply_post_run_options bên dưới tự làm việc này).
            self._restore_default_account(engine, emulator, tag, final_ids)
            if self._is_stop_requested(emulator.index):
                return
            self._run_post_run_steps(engine, emulator, final_ids, tag=f"{tag} 🏁 Hành Động Cuối")
        else:
            self._apply_post_run_options(engine, emulator, from_schedule=True)

    def _worker_run_schedule(self, schedule_name, emulator_index, accounts, activities, final_ids=None,
                              schedule_vars=None, schedule_id=None, resume=None, no_login=False,
                              one_shot_ids=None):
        """Chạy 1 lượt lịch hẹn giờ trên 1 giả lập (emulator_index): tự bật
        giả lập nếu đang tắt, rồi:
          - Nếu `accounts` KHÔNG rỗng: lần lượt từng tài khoản - Đăng Xuất
            (nếu có) -> Đăng Nhập -> chạy đúng các Hoạt Động của lịch này -
            giống hệt '👥 Xoay Vòng Tài Khoản' nhưng do THỜI GIAN kích hoạt
            thay vì người dùng bấm CHẠY.
          - Nếu `accounts` RỖNG (lịch không chọn Tài khoản, chỉ chọn thẳng
            Giả lập): chạy các Hoạt Động NGAY 1 lần trên giả lập này, KHÔNG
            đăng xuất/đăng nhập đổi tài khoản gì cả."""
        self._make_stop_checker(emulator_index)()   # đang tạm dừng -> đứng chờ, chưa bật giả lập
        tag = f"⏰ {schedule_name}"
        session_report.REPORT.set_label(emulator_index, f"lịch hẹn giờ {schedule_name}")
        # Sổ tiến độ (xem session_journal.py): `resume` = {"act_pos": số Hoạt Động đã xong của tài khoản đầu
        # tiên, "final_only": chỉ còn Hành Động Cuối} khi đang CHẠY TIẾP 1 lượt bị gián đoạn.
        resume = resume or {}
        _skip = int(resume.get("act_pos", 0) or 0)
        try:
            _sch = next((x for x in (getattr(self, "schedules", None) or []) if x.get("id") == schedule_id), None)
            session_journal.begin_schedule(
                emulator_index, self._emulator_name_by_index(emulator_index), schedule_id, schedule_name,
                (_sch or {}).get("hoat_dong_ids", []) or list(one_shot_ids or []), [a.get("id") for a in accounts], final_ids,
                schedule_vars, act_pos=_skip)
            if no_login or one_shot_ids:
                session_journal.progress(emulator_index, no_login=bool(no_login), one_shot=bool(one_shot_ids))
        except Exception:
            pass
        try:
            self._ctl_set_phase(emulator_index, "🟢 Đang bật giả lập")
            ready_info, _auto_started = self.emu_manager.ensure_running(
                emulator_index, timeout=120,
                on_log=lambda lvl, msg: self._log(lvl, f"[{tag}] {msg}")
            )
            if not ready_info:
                self._log("error", f"[{tag}] Không bật được giả lập #{emulator_index} - bỏ qua lượt này.")
                session_report.REPORT.add_note(emulator_index, f"#{emulator_index}", "không bật được giả lập")
                return
            emulator = ready_info
            # Vừa TỰ KHỞI ĐỘNG -> chờ thêm (ô 'Chờ boot') cho game lên hẳn; ngay sau đó
            # luồng bên dưới chạy 'auto_login' như thường lệ (trước mỗi Hoạt Động /
            # trước Đăng Xuất / trước bước hệ thống Đăng Xuất-Đăng Nhập).
            if _auto_started:
                self._wait_after_boot_for_autologin(emulator, tag)

            if not self.emu_manager.ensure_adb_connected(emulator):
                self._log("error", f"[{tag}] Không thấy giả lập '{emulator.name}' trong 'adb devices' sau khi "
                                    f"khởi động - bỏ qua lượt này.", emulator_name=emulator.name)
                session_report.REPORT.add_note(emulator.index, emulator.name, "không thấy giả lập trong adb devices")
                return

            adb = ADBHelper()
            adb.device_id = emulator.adb_serial
            adb.update_resolution()

            wf = WindowFinder(adb)
            attached = wf.attach_hwnd(emulator.hwnd) if emulator.hwnd else False
            if not attached:
                wf.find_ld_windows()
            if wf.ensure_window_visible():
                self._log("warn", f"[{tag}] Cửa sổ LDPlayer '{emulator.name}' đang bị THU NHỎ - đã tự khôi phục lại.",
                           emulator_name=emulator.name)
                time.sleep(0.5)

            engine = LogicEngine(
                adb,
                stop_checker=self._make_stop_checker(emulator.index),
                popup_notifier=lambda msg, dur=0, bg=None, fg=None, alpha=None, pos_box=None, _wf=wf: self._show_ingame_popup(_wf, msg, dur, bg, fg, alpha, pos_box),
                logger=lambda lvl, msg, _e=emulator: self._log(lvl, f"[{tag}] {msg}", emulator_name=_e.name)
            )

            # "Tự Login" (Hoạt Động id 'auto_login'):
            #   - Lịch KHÔNG chọn Tài khoản (nhánh "không có accounts" bên
            #     dưới): giữ hành vi CŨ - chạy TRƯỚC MỖI Hoạt Động, Hoạt
            #     Động nào mà lúc đó 'auto_login' thất bại sẽ bị bỏ qua
            #     RIÊNG hoạt động đó (xem _run_activities_with_autologin).
            #   - Lịch CÓ chọn Tài khoản (xoay vòng, nhánh bên dưới): CHỈ
            #     chạy ĐÚNG 1 LẦN cho mỗi tài khoản, NGAY TRƯỚC Đăng Xuất
            #     (không chạy lại trước mỗi Hoạt Động nữa) - vì phải chắc
            #     đang ở TRONG GAME thì mới bấm được nút Đăng Xuất. Thất
            #     bại KHÔNG chặn gì - vẫn Đăng Xuất/Đăng Nhập tài khoản mới
            #     rồi chạy tiếp như bình thường (chỉ log cảnh báo), xem
            #     vòng lặp xoay vòng tài khoản bên dưới.
            auto_login_entry = None
            if not no_login and getattr(self, "auto_login_var", None) and self.auto_login_var.get():
                auto_login_entry = task_registry.find_task(self.tasks, "auto_login")
                if not auto_login_entry:
                    self._log("warn", f"[{tag}] Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id "
                                       f"'auto_login' (xem '📖 Hướng Dẫn').", emulator_name=emulator.name)

            # login_entry/logout_entry: ĐƯA LÊN SỚM (trước đây chỉ tính
            # trong nhánh "CÓ chọn Tài khoản" bên dưới) vì giờ 1 bước "Đăng
            # Xuất"/"Đăng Nhập TK cụ thể" (Hành động hệ thống) có thể xuất
            # hiện NGAY TRONG `activities`, kể cả ở nhánh "chạy thẳng"
            # (không chọn Tài khoản để xoay vòng) - xem
            # _build_activity_steps()/_exec_system_action().
            login_entry = task_registry.find_task(self.tasks, "account_login")
            logout_entry = task_registry.find_task(self.tasks, "account_logout")
            has_sys_dang_nhap_xuat = any(a.get("__he_thong__") in ("dang_nhap", "dang_xuat") for a in activities)
            if not login_entry and (accounts or has_sys_dang_nhap_xuat):
                self._log("warn", f"[{tag}] Chưa có Hoạt Động 'account_login' trong Danh Mục - các bước Đăng "
                                   f"Nhập (xoay vòng hoặc Hành động hệ thống) sẽ bị bỏ qua.", emulator_name=emulator.name)

            def _run_activities_with_autologin(preset_vars_for_tasks, context_label=None):
                """CHỈ dùng cho nhánh KHÔNG chọn Tài khoản (không xoay
                vòng) - xem docstring ở khối comment phía trên."""
                _login_mode = self._auto_login_mode()
                _login_done = False
                for _pos, act_entry in enumerate(activities):
                    if self._is_stop_requested(emulator.index):
                        break
                    if _pos < _skip:
                        continue        # đã xong ở lượt trước bị gián đoạn
                    session_journal.progress(emulator.index, act_pos=_pos)
                    if act_entry.get("__he_thong__"):
                        self._exec_system_action(engine, emulator, act_entry, context_label, tag,
                                                  login_entry, logout_entry)
                        continue
                    if auto_login_entry is not None and (_login_mode == "each" or not _login_done):
                        ok_login = self._exec_entry(engine, emulator, auto_login_entry, preset_vars=None,
                                                     tracked=False, context_label=context_label)
                        if self._is_stop_requested(emulator.index):
                            break
                        if ok_login:
                            _login_done = True
                        if not ok_login:
                            act_name = act_entry.get("ten_hien_thi", act_entry.get("id"))
                            self._log("error", f"[{tag}] Tự Login thất bại (chưa vào được game) trên "
                                                f"'{emulator.name}' trước khi chạy '{act_name}' - bỏ qua RIÊNG "
                                                f"Hoạt Động này.", emulator_name=emulator.name)
                            continue
                    self._exec_entry(engine, emulator, act_entry, preset_vars=preset_vars_for_tasks,
                                      tracked=False, context_label=context_label, notify_run=True)

            def _run_activities_plain(preset_vars_for_tasks, context_label=None, skip=0):
                """Dùng cho nhánh CÓ chọn Tài khoản (xoay vòng): chạy các
                Hoạt Động, KHÔNG kiểm tra lại 'auto_login' trước mỗi Hoạt
                Động nữa (đã kiểm tra ĐÚNG 1 LẦN ngay trước khi Đăng Xuất,
                xem vòng lặp xoay vòng bên dưới)."""
                for _pos, act_entry in enumerate(activities):
                    if self._is_stop_requested(emulator.index):
                        break
                    if _pos < skip:
                        continue        # đã xong ở lượt trước bị gián đoạn
                    session_journal.progress(emulator.index, act_pos=_pos)
                    if act_entry.get("__he_thong__"):
                        self._exec_system_action(engine, emulator, act_entry, context_label, tag,
                                                  login_entry, logout_entry)
                        continue
                    self._exec_entry(engine, emulator, act_entry, preset_vars=preset_vars_for_tasks,
                                      tracked=False, context_label=context_label, notify_run=True)

            # KHÔNG có tài khoản nào (lịch chọn thẳng Giả lập, không chọn
            # Tài khoản) -> chạy các Hoạt Động NGAY trên giả lập này, dùng
            # đúng phiên đang đăng nhập sẵn, KHÔNG đăng xuất/đăng nhập đổi
            # tài khoản gì cả.
            if resume.get("final_only"):
                self._log("info", f"[{tag}] Chạy tiếp: chỉ còn Hành Động Cuối trên '{emulator.name}'.",
                           emulator_name=emulator.name)
                session_journal.progress(emulator.index, phase="final")
                self._apply_post_run_options_for_schedule(engine, emulator, final_ids, tag)
                return

            if not accounts:
                self._log("info", f"[{tag}] Chạy thẳng trên '{emulator.name}' (không chọn Tài khoản - "
                                   f"không đổi tài khoản).", emulator_name=emulator.name)
                _run_activities_with_autologin(schedule_vars or None, context_label=tag)
                if not self._is_stop_requested(emulator.index):
                    self._log("success", f"[{tag}] Hoàn thành trên '{emulator.name}'.", emulator_name=emulator.name)
                    session_journal.progress(emulator.index, phase="final")
                self._apply_post_run_options_for_schedule(engine, emulator, final_ids, tag)
                return

            tong_so_tk = len(accounts)
            for idx, acc in enumerate(accounts, start=1):
                if self._is_stop_requested(emulator.index):
                    break
                ten = acc.get("ten_hien_thi") or acc.get("username") or acc.get("id")
                # context_label: hiện NGAY trong Nhật Ký (tiền tố mỗi dòng
                # tác vụ bên dưới, vd '[⏰ Đá Gà - Tài khoản thứ 5/8 - Hân]
                # ── Bắt đầu tác vụ: ... ──') để biết NGAY đang chạy lịch
                # hẹn giờ nào, tới tài khoản thứ mấy - tên gì trong danh
                # sách xoay vòng - không cần đoán qua các dòng log khác.
                context_label = f"{tag} - Tài khoản thứ {idx}/{tong_so_tk} - {ten}"
                session_journal.progress(emulator.index, acc_pos=idx - 1, act_pos=(_skip if idx == 1 else 0))
                self._log("info", f"[{tag}] ═══ Tài khoản thứ {idx}/{tong_so_tk}: {ten} trên '{emulator.name}' ═══",
                           emulator_name=emulator.name)

                if auto_login_entry is not None:
                    ok_pre = self._exec_entry(engine, emulator, auto_login_entry, preset_vars=None,
                                               tracked=False, context_label=context_label)
                    if self._is_stop_requested(emulator.index):
                        break
                    if not ok_pre:
                        self._log("warn", f"[{tag}] Tự Login thất bại (chưa vào được game) trước khi đổi sang "
                                           f"tài khoản '{ten}' - vẫn tiếp tục Đăng Xuất/Đăng Nhập như bình "
                                           f"thường.", emulator_name=emulator.name)

                preset_vars = None
                ok_login = True
                if login_entry:
                    if logout_entry:
                        self._exec_entry(engine, emulator, logout_entry, preset_vars=None, tracked=False,
                                          context_label=context_label)
                        if self._is_stop_requested(emulator.index):
                            break
                    preset_vars = {"tk_user": acc.get("username", ""), "tk_pass": acc.get("password", "")}
                    ok_login = self._exec_entry(engine, emulator, login_entry, preset_vars=preset_vars,
                                                 tracked=False, context_label=context_label)
                    self._note_account_switch(emulator, acc)   # ⭐ có đổi tài khoản -> cuối phiên đăng nhập lại TK mặc định

                if not ok_login:
                    self._log("error", f"[{tag}] Đăng nhập thất bại cho '{ten}' - bỏ qua tài khoản này.",
                               emulator_name=emulator.name)
                    continue

                # Biến của lịch (schedule_vars) áp dụng cho các Hoạt Động; tk_user/
                # tk_pass của tài khoản đang xoay vòng LUÔN ghi đè lên cuối cùng
                # để không bị biến của lịch vô tình đè mất thông tin đăng nhập.
                activity_vars = {**(schedule_vars or {}), **(preset_vars or {})} or None
                _run_activities_plain(activity_vars, context_label=context_label, skip=(_skip if idx == 1 else 0))

                if not self._is_stop_requested(emulator.index):
                    # mark_run_by_id (KHÔNG PHẢI mark_run(load_accounts(),...))
                    # - tự load+sửa+save dưới 1 khoá, an toàn khi nhiều giả
                    # lập cùng ghi accounts.json song song (xem docstring).
                    account_manager.mark_run_by_id(acc.get("id"))
                    self._log("success", f"[{tag}] Hoàn thành tài khoản '{ten}'.", emulator_name=emulator.name)
                    session_journal.progress(emulator.index, acc_pos=idx, act_pos=0)

            if not self._is_stop_requested(emulator.index):
                session_journal.progress(emulator.index, phase="final")
            self._apply_post_run_options_for_schedule(engine, emulator, final_ids, tag)

        except Exception as e:
            self._log("error", f"[{tag}] Lỗi khi chạy trên giả lập #{emulator_index}: {e}")
        finally:
            self.root.after(0, lambda: self._on_schedule_thread_done(emulator_index, schedule_name))

    def _on_schedule_thread_done(self, emulator_index, schedule_name=None):
        session_journal.end(emulator_index)      # lượt kết thúc bình thường -> không cần "chạy tiếp"
        self._clear_account_switch(emulator_index)   # ⭐ hết phiên -> xoá cờ 'đã đổi tài khoản'
        self._busy_emulator_indexes.discard(emulator_index)
        self.stop_flags.pop(emulator_index, None)
        self.pause_flags.pop(emulator_index, None)
        self._active_schedule_count = max(0, self._active_schedule_count - 1)
        self._clear_current_task_for_index(emulator_index)
        # Ngoài tin Telegram riêng từng Hoạt Động, gửi thêm 1 tin TỔNG KẾT "Xong lịch hẹn giờ <tên>"
        # cho đúng lượt lịch này trên giả lập này; lấy riêng dòng của giả lập này nên KHÔNG lẫn vào
        # tin "xong phiên" của lần chạy tay (xem session_report.py).
        try:
            rows = session_report.REPORT.take(emulator_index)
            if schedule_name:
                notifier.notify("schedule_done",
                                session_report.format_report(rows, title=f"🏁 Xong lịch hẹn giờ {schedule_name}"),
                                key=f"schedule_done:{emulator_index}", force=True)
        except Exception:
            session_report.REPORT.discard(emulator_index)
        self._refresh_run_control_buttons()
        self._update_status_label()
        self._after_emulator_freed(emulator_index)

    def _after_emulator_freed(self, emulator_index):
        """Gọi NGAY SAU KHI 1 giả lập vừa hết bận (chạy tay xong HOẶC 1 lượt
        lịch hẹn giờ xong) - nếu có job nào đang XẾP HÀNG CHỜ cho đúng giả
        lập đó (xem _trigger_schedule), lấy job ĐẦU HÀNG ra chạy tiếp ngay,
        không cần đợi tới lần _check_schedules() kế tiếp (tối đa 20s) mới
        phát hiện lại - job trễ hơn được xử lý sớm nhất có thể."""
        # Giữ khoá hàng chờ (self._queue_lock) khi lấy job đầu hàng: hàm này có
        # thể chạy ở luồng nền trong lúc cửa sổ '⏳ Hàng Chờ' đang xoá/đổi
        # thứ tự job ở luồng giao diện (xem dashboard_queue.py).
        if self.program_paused:   # job nằm yên trong hàng chờ tới khi bấm Tiếp Tục (xem _resume_program)
            return
        with self._queue_lock:
            queue = self._emulator_job_queue.get(emulator_index)
            if not queue:
                return
            job = queue.pop(0)
            if not queue:
                self._emulator_job_queue.pop(emulator_index, None)
        self._notify_queue_changed()
        remain_note = f" (còn {len(queue)} lượt khác đang chờ giả lập này)." if queue else "."

        kind = job.get("kind")
        if kind == "schedule":
            self._log("info", f"⏰ Giả lập #{emulator_index} vừa rảnh - chạy tiếp lịch đang XẾP HÀNG CHỜ: "
                               f"'{job['name']}'" + remain_note)
            self._start_schedule_worker(job["name"], emulator_index, job["accs"], job["activities"],
                                         job.get("final_ids"), job.get("schedule_vars"),
                                         schedule_id=job.get("schedule_id"), no_login=bool(job.get("no_login")),
                                         one_shot_ids=job.get("one_shot_ids"))
            return

        # "manual_run" / "manual_accounts" - lượt CHẠY tay/Chạy Ngay/xoay
        # vòng đang xếp hàng chờ giả lập này. Lấy lại thông tin giả lập MỚI
        # NHẤT qua emu_manager (hwnd/serial có thể đổi nếu giả lập vừa được
        # khởi động lại) thay vì dùng lại info cũ có thể đã lỗi thời.
        emulator = self.emu_manager.find_by_index(emulator_index)
        if not emulator:
            self._log("error", f"Không tìm thấy thông tin giả lập #{emulator_index} để chạy lượt đang XẾP HÀNG "
                                f"CHỜ - bỏ qua lượt này (bấm 'Quét Giả Lập' rồi tự chạy lại nếu cần).")
            return

        if kind == "manual_run":
            self._log("info", f"Giả lập '{emulator.name}' vừa rảnh - chạy tiếp lượt CHẠY đang XẾP HÀNG CHỜ"
                               f" ({len(job['selected'])} tác vụ)." + remain_note, emulator_name=emulator.name)
            self._run_queued_manual_job(job, emulator)
        elif kind == "manual_accounts":
            self._log("info", f"Giả lập '{emulator.name}' vừa rảnh - chạy tiếp lượt XOAY VÒNG TÀI KHOẢN đang "
                               f"XẾP HÀNG CHỜ ({len(job['selected'])} tác vụ)." + remain_note,
                       emulator_name=emulator.name)
            self._run_queued_manual_accounts_job(job, emulator)
        elif kind == "run_group":
            self._log("info", f"Giả lập '{emulator.name}' vừa rảnh - chạy tiếp Nhóm Hành Động '{job.get('tag', '')}' "
                               f"đang XẾP HÀNG CHỜ." + remain_note, emulator_name=emulator.name)
            self._run_queued_group_job(job, emulator)
        elif kind == "quick_login":
            _acc = job.get("account") or {}
            _ten = _acc.get("ten_hien_thi") or _acc.get("username") or _acc.get("id") or "?"
            self._log("info", f"Giả lập '{emulator.name}' vừa rảnh - chạy tiếp ⚡ Log Nhanh đang XẾP HÀNG CHỜ: "
                               f"đăng nhập '{_ten}'" + remain_note, emulator_name=emulator.name)
            self._run_queued_quick_login_job(job, emulator)

    def _begin_queue_replay_session(self):
        """Chuẩn bị trạng thái phiên chạy (is_running/pause/nút bấm) khi 1
        job đang XẾP HÀNG CHỜ được lấy ra chạy - dùng chung cho cả
        'manual_run' lẫn 'manual_accounts'. KHÔNG reset self.active_threads
        (dùng += 1 ở nơi gọi) vì có thể đang có phiên khác chạy song song
        trên các giả lập rảnh khác - reset về 1 sẽ làm mất dấu các luồng đó."""
        if not self.is_running:
            self.is_running = True
            self.stop_flag = False
            self.pause_flag = False
            self._reset_pause_button()
            self.btn_run.set_state("disabled")

    def _run_queued_manual_job(self, job, emulator):
        """Chạy 1 job 'manual_run' (CHẠY tay thường, có thể kèm Tự Login)
        vừa được lấy ra khỏi hàng chờ vì giả lập vừa rảnh."""
        selected = job["selected"]
        login_entry = job.get("login_entry")
        preset_vars = job.get("preset_vars")
        self._begin_queue_replay_session()
        self.stop_flags.pop(emulator.index, None)
        self.pause_flags.pop(emulator.index, None)
        self.active_threads += 1
        for entry in selected:
            task_id = entry.get("id") or task_registry.make_task_id(entry.get("file_json", ""))
            prog = self.task_progress.setdefault(
                task_id, {"total": 0, "done": 0, "error": 0, "running": 0, "stopped": 0})
            prog["total"] += 1
        self._refresh_run_control_buttons()
        self._update_status_label()
        self._busy_emulator_indexes.add(emulator.index)
        threading.Thread(target=self._worker_run_emulator, args=(emulator, selected, login_entry, preset_vars), daemon=True).start()

    def _run_queued_group_job(self, job, emulator):
        """Chạy 1 job 'run_group' (▶ Chạy Nhóm ở '📦 Nhóm Hành Động') vừa
        được lấy ra khỏi hàng chờ vì giả lập vừa rảnh."""
        self._begin_queue_replay_session()
        self.stop_flags.pop(emulator.index, None)
        self.pause_flags.pop(emulator.index, None)
        self.active_threads += 1
        self._refresh_run_control_buttons()
        self._update_status_label()
        self._busy_emulator_indexes.add(emulator.index)
        threading.Thread(target=self._worker_run_group,
                          args=(emulator, job["group_ids"], job["tag"], job.get("resume")),
                          daemon=True).start()

    def _run_queued_manual_accounts_job(self, job, emulator):
        """Chạy 1 job 'manual_accounts' (CHẠY Xoay Vòng Tài Khoản) vừa được
        lấy ra khỏi hàng chờ vì giả lập vừa rảnh."""
        selected = job["selected"]
        account_ids = job.get("account_ids") or []
        preset_vars = job.get("preset_vars")
        self._begin_queue_replay_session()
        self.stop_flags.pop(emulator.index, None)
        self.pause_flags.pop(emulator.index, None)
        self.active_threads += 1
        for entry in selected:
            if entry.get("__group_ids__") is not None:
                continue  # Nhóm Hành Động chạy xoay vòng: không phải 1 dòng trong bảng tiến độ Hoạt Động
            task_id = entry.get("id") or task_registry.make_task_id(entry.get("file_json", ""))
            prog = self.task_progress.setdefault(
                task_id, {"total": 0, "done": 0, "error": 0, "running": 0, "stopped": 0})
            prog["total"] += 1
        self._refresh_run_control_buttons()
        self._update_status_label()
        self._busy_emulator_indexes.add(emulator.index)
        threading.Thread(target=self._worker_run_emulator_with_accounts,
                          args=(emulator, selected, account_ids, preset_vars, job.get("resume")),
                          daemon=True).start()

    def _migrate_schedules_gan_may_tk(self, entries):
        """Chuyển các lịch ĐỊNH DẠNG CŨ (2 danh sách tách rời 'tai_khoan_ids'
        + 'may_ids', tài khoản tự "nhớ" 1 giả lập cố định qua
        account_manager.emulator_index) sang định dạng MỚI 'gan_may_tk':
        dict {str(emulator_index): [tai_khoan_id, ...]} - vì bản này bỏ hẳn
        việc gán tài khoản cố định theo giả lập (xem account_manager.py),
        người dùng giờ tự chọn Giả Lập <-> Tài Khoản NGAY khi soạn lịch qua
        nút '🔗 Gán GL/TK' (xem _open_gan_may_tk_dialog).

        CỐ GẮNG migrate không mất dữ liệu: nếu accounts.json cũ VẪN CÒN field
        "emulator_index" (vd người dùng chưa mở lại '👥 Quản Lý Tài Khoản' để
        lưu đè theo định dạng mới), dùng field đó để nhóm tài khoản vào đúng
        giả lập cũ. Tài khoản không xác định được giả lập cũ (hoặc tài khoản
        cũ đã bị lưu đè mất field) được gán tạm vào giả lập ĐẦU TIÊN trong
        'may_ids' cũ của lịch đó (nếu có) - nếu vẫn không có gì để suy luận,
        lịch đó sẽ có 'gan_may_tk' rỗng và người dùng cần vào '⏰ Hẹn Giờ' bấm
        '🔗 Gán GL/TK' để gán lại thủ công (được log rõ khi lịch đó tới giờ
        chạy nhưng chưa gán gì, xem _trigger_schedule)."""
        accounts_by_id = {a.get("id"): a for a in self.accounts}
        changed = False
        for entry in entries:
            if "gan_may_tk" in entry:
                continue
            changed = True
            tai_khoan_ids = entry.pop("tai_khoan_ids", None) or []
            may_ids = entry.pop("may_ids", None) or []
            gan = {}
            leftover = []
            for tk_id in tai_khoan_ids:
                acc = accounts_by_id.get(tk_id)
                idx = acc.get("emulator_index") if acc else None
                if idx is not None:
                    gan.setdefault(str(idx), []).append(tk_id)
                else:
                    leftover.append(tk_id)
            if leftover:
                target = str(may_ids[0]) if may_ids else None
                if target is not None:
                    gan.setdefault(target, []).extend(leftover)
            for idx in may_ids:
                gan.setdefault(str(idx), gan.get(str(idx), []))
            entry["gan_may_tk"] = gan
        if changed:
            scheduler.save_schedules(entries)
        return entries

    def _open_gan_may_tk_dialog(self, parent, title, emulator_items, account_items, account_group_of,
                                 current_assignment, on_save, allow_toggle_emulator=True, intro_text="",
                                 show_assign_groups=False, copy_sources=None):
        """Popup GÁN THỦ CÔNG Giả Lập <-> Tài Khoản cho 1 lượt chạy/1 lịch hẹn
        giờ - THAY THẾ cho việc tài khoản tự "nhớ" 1 giả lập cố định (đã bỏ ở
        bản này). `emulator_items`: list (emulator_index, nhãn). `current_assignment`:
        dict {emulator_index: [tai_khoan_id, ...]} - CHỈ các giả lập có mặt
        trong dict này (khi `allow_toggle_emulator=True`) mới được coi là
        "áp dụng"; danh sách tài khoản RỖNG cho 1 giả lập nghĩa là "chạy
        thẳng trên giả lập đó, không đổi tài khoản" (vẫn hợp lệ). Khi
        `allow_toggle_emulator=False` (dùng cho nút CHẠY thủ công, nơi tập
        giả lập đã CỐ ĐỊNH sẵn theo ô tick ở màn hình chính), mọi giả lập
        trong `emulator_items` LUÔN được áp dụng, chỉ cần chọn tài khoản cho
        từng cái. `on_save(dict)` được gọi khi bấm Lưu.
        `show_assign_groups` (mặc định False = giữ nguyên hành vi cũ): True -> hiện thêm thanh 'Nhóm' (📂 Áp Dụng /
        💾 Lưu thành Nhóm / 🗑️ Xoá Nhóm) + ☑️ Chọn Tất Cả / ◻️ Bỏ Chọn / 🔄 Reset, y hệt bảng '👥 Chọn Giả Lập & Tài
        Khoản Để Chạy' sau '🔀 Chọn Hành Động Để Chạy' (dashboard_accounts.py::_open_run_assign_dialog) và DÙNG CHUNG kho
        Nhóm gán (account_manager.load/save/delete_assign_group -> run_assign_groups.json) với ⚡ Log Nhanh, 👥 Quản Lý TK.
        `copy_sources` (tuỳ chọn): list [(tên lịch, {str(emulator_index): [tai_khoan_id, ...]})] của các lịch KHÁC ->
        thêm thanh '📥 Lấy từ lịch' (chép cả giả lập + tài khoản)."""
        win = ThemedToplevel(parent)
        win.title(title)
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, wg.ASSIGN_EMU_ACCOUNTS, default="760x600")
        win.minsize(360, 320)
        wg.autosave(win, wg.ASSIGN_EMU_ACCOUNTS)
        win.transient(parent)
        win.focus_set()
        _bind_esc_close(win)

        tk.Label(win, text=title, bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(14, 2))
        if intro_text:
            tk.Label(win, text=intro_text, bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8),
                     wraplength=590, justify="left").pack(anchor="w", padx=14, pady=(0, 8))

        # ----- Hàng nút Lưu - PACK TRƯỚC vùng cuộn (side='bottom') để LUÔN
        # CHIẾM SẴN chỗ, không bị khuất mất trên cửa sổ nhỏ (xem giải thích
        # trong _open_multi_select_dialog). Nội dung bên trong (nhãn gợi ý +
        # nút Lưu) được thêm vào SAU, khi đã có đủ dữ liệu row_state. -----
        btn_bar = FlowBar(win, bg=COL_PANEL)
        btn_bar.pack(side="bottom", fill="x", padx=14, pady=10)

        # Thanh 'Nhóm' (chỉ khi show_assign_groups): dựng khung + ô chọn Nhóm ở đây (pack TRƯỚC vùng cuộn để nằm
        # trên cùng), các hàm/nút điền sau khi có row_state.
        assign_groups = {}
        group_var = tk.StringVar(value="")
        group_combo = None
        group_bar = None
        status_lbl = None
        if show_assign_groups:
            assign_groups = account_manager.load_assign_groups()    # kho Nhóm DÙNG CHUNG
            group_bar = tk.Frame(win, bg=COL_PANEL)
            group_bar.pack(side="top", fill="x", padx=14, pady=(0, 4))
            tk.Label(group_bar, text="Nhóm:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                     font=("Segoe UI", 9)).pack(side="left")
            group_combo = ttk.Combobox(group_bar, textvariable=group_var, values=sorted(assign_groups.keys()),
                                        width=24)
            group_combo.pack(side="left", padx=(4, 8))
            status_lbl = tk.Label(win, text="", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "italic"),
                                   wraplength=590, justify="left")
            status_lbl.pack(side="bottom", anchor="w", padx=14, pady=(0, 2))

        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=4)
        vbar.pack(side="right", fill="y", padx=(0, 8))

        if not emulator_items:
            tk.Label(inner, text="(Không có giả lập nào)", bg=COL_PANEL, fg=COL_TEXT_MUTED).pack(anchor="w", pady=10)

        row_state = {}  # emulator_index -> {"applied_var": BooleanVar, "accounts": [ids], "btn": RoundedButton}

        for idx, label in emulator_items:
            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=2, padx=2)

            applied_default = idx in current_assignment
            applied_var = tk.BooleanVar(value=applied_default if allow_toggle_emulator else True)
            if allow_toggle_emulator:
                DarkCheck(row, "", applied_var, bg=COL_PANEL_ALT, box_size=14).pack(side="left", padx=(6, 2), pady=6)

            tk.Label(row, text=label, bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 9),
                     anchor="w", width=26).pack(side="left", padx=4, pady=6)

            chosen_accounts = list(current_assignment.get(idx, []))
            btn = RoundedButton(row, f"👤 Chọn TK ({len(chosen_accounts)})", bg=COL_PURPLE,
                                 container_bg=COL_PANEL_ALT, font=("Segoe UI", 8, "bold"), padx=8, pady=3)
            btn.pack(side="right", padx=6, pady=4)

            def _pick(idx=idx, btn=btn, applied_var=applied_var, label=label):
                def _on_save(chosen):
                    row_state[idx]["accounts"] = list(chosen)
                    btn.set_text(f"👤 Chọn TK ({len(chosen)})")
                    if chosen and allow_toggle_emulator:
                        applied_var.set(True)
                self._open_multi_select_dialog(
                    win, f"Chọn Tài Khoản xoay vòng trên {label}",
                    account_items, list(row_state[idx]["accounts"]), _on_save, group_of=account_group_of,
                    extra_groups=account_manager.account_lists_for_entries(self.accounts), geo_key=wg.PICK_ACCOUNTS)
            btn.command = _pick

            row_state[idx] = {"applied_var": applied_var, "accounts": chosen_accounts, "btn": btn}

        name_by_id = dict(account_items)
        initial_applied = set(current_assignment.keys())

        def _set_accounts(idx, ids):
            st = row_state[idx]
            st["accounts"] = list(ids)
            st["btn"].set_text(f"👤 Chọn TK ({len(ids)})")

        def _set_all(value):
            if not allow_toggle_emulator:
                return
            for st in row_state.values():
                st["applied_var"].set(value)

        if show_assign_groups:
            def _group_names():
                return sorted(assign_groups.keys())

            def _refresh_group_values(select=None):
                group_combo.configure(values=_group_names())
                group_var.set(select if select is not None else "")

            def _apply_group():
                name = group_var.get().strip()
                mapping = assign_groups.get(name)
                if not name or mapping is None:
                    messagebox.showinfo("Chưa chọn Nhóm", "Hãy chọn (hoặc gõ đúng) tên 1 Nhóm đã lưu ở ô 'Nhóm' "
                                        "rồi bấm lại.", parent=win)
                    return
                _apply_mapping(mapping, f"Nhóm '{name}'")

            def _apply_mapping(mapping, source_text):
                if allow_toggle_emulator:
                    _set_all(False)
                for idx in row_state:
                    _set_accounts(idx, [])
                applied, miss_emu, miss_acc = 0, [], 0
                for idx_str, ids in mapping.items():
                    try:
                        idx = int(idx_str)
                    except ValueError:
                        continue
                    if idx not in row_state:
                        miss_emu.append(idx_str)
                        continue
                    good = [i for i in ids if i in name_by_id]
                    miss_acc += len(ids) - len(good)
                    _set_accounts(idx, good)
                    row_state[idx]["applied_var"].set(True)
                    applied += 1
                msg = f"Đã áp dụng {source_text}: {applied} giả lập."
                if miss_emu:
                    msg += f" Bỏ qua giả lập không còn: {', '.join(miss_emu)}."
                if miss_acc:
                    msg += f" Bỏ qua {miss_acc} tài khoản không còn tồn tại."
                status_lbl.configure(text=msg)

            def _save_group():
                name = group_var.get().strip()
                if not name:
                    messagebox.showinfo("Chưa đặt tên Nhóm", "Gõ 1 tên Nhóm mới (vd 'Nhóm 1') vào ô 'Nhóm' rồi "
                                        "bấm lại để lưu.", parent=win)
                    return
                mapping = {str(idx): list(st["accounts"]) for idx, st in row_state.items()
                           if st["applied_var"].get()}
                if not mapping:
                    messagebox.showinfo("Chưa tick giả lập nào", "Hãy tick ít nhất 1 giả lập (kèm tài khoản nếu "
                                        "cần) trước khi lưu thành Nhóm.", parent=win)
                    return
                overwrite = name in assign_groups
                assign_groups.clear()
                assign_groups.update(account_manager.save_assign_group(name, mapping))
                _refresh_group_values(select=name)
                status_lbl.configure(text=f"Đã {'ghi đè' if overwrite else 'lưu'} Nhóm '{name}' "
                                          f"({len(mapping)} giả lập).")

            def _delete_group():
                name = group_var.get().strip()
                if not name or name not in assign_groups:
                    messagebox.showinfo("Không tìm thấy Nhóm", "Hãy chọn đúng tên 1 Nhóm đã lưu ở ô 'Nhóm' rồi "
                                        "bấm lại.", parent=win)
                    return
                if not messagebox.askyesno("Xoá Nhóm", f"Xoá hẳn Nhóm '{name}' đã lưu?", parent=win):
                    return
                assign_groups.clear()
                assign_groups.update(account_manager.delete_assign_group(name))
                _refresh_group_values()
                status_lbl.configure(text=f"Đã xoá Nhóm '{name}'.")

            def _reset_selection():
                """🔄 Reset: về bộ chọn lúc mở bảng - chỉ tick các giả lập đang được gán cho lịch, bỏ hết tài khoản."""
                for idx, st in row_state.items():
                    _set_accounts(idx, [])
                    if allow_toggle_emulator:
                        st["applied_var"].set(idx in initial_applied)
                group_var.set("")
                status_lbl.configure(text="🔄 Đã reset: chỉ tick các giả lập đang gán cho lịch, chưa chọn tài "
                                          "khoản nào.")

            gb = FlowBar(group_bar, bg=COL_PANEL)
            gb.pack(side="left", fill="x", expand=True)
            for text, cmd in (("📂 Áp Dụng", _apply_group), ("💾 Lưu thành Nhóm", _save_group),
                              ("🗑️ Xoá Nhóm", _delete_group)):
                gb.add(RoundedButton(gb, text, command=cmd, bg=(COL_PURPLE if "Áp" in text else COL_GRAY_BTN),
                                     container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=5))
            if copy_sources:
                source_map = dict(copy_sources)
                source_bar = tk.Frame(win, bg=COL_PANEL)
                source_bar.pack(side="top", fill="x", padx=14, pady=(0, 4), after=group_bar)
                tk.Label(source_bar, text="Lấy từ lịch:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                         font=("Segoe UI", 9)).pack(side="left")
                source_var = tk.StringVar(value="")
                ttk.Combobox(source_bar, textvariable=source_var, values=[n for n, _m in copy_sources],
                             state="readonly", width=32).pack(side="left", padx=(4, 8))

                def _apply_source():
                    name = source_var.get()
                    if name not in source_map:
                        messagebox.showinfo("Chưa chọn lịch", "Hãy chọn 1 lịch ở ô 'Lấy từ lịch' rồi bấm lại.",
                                            parent=win)
                        return
                    _apply_mapping(source_map[name], f"danh sách của lịch '{name}'")

                RoundedButton(source_bar, "📥 Lấy", command=_apply_source, bg=COL_PURPLE, container_bg=COL_PANEL,
                              font=("Segoe UI", 8, "bold"), padx=10, pady=5).pack(side="left")

            if allow_toggle_emulator:
                btn_bar.add(RoundedButton(btn_bar, "☑️ Chọn Tất Cả", command=lambda: _set_all(True),
                                          bg=COL_GRAY_BTN, container_bg=COL_PANEL,
                                          font=("Segoe UI", 8, "bold"), padx=10, pady=6))
                btn_bar.add(RoundedButton(btn_bar, "◻️ Bỏ Chọn", command=lambda: _set_all(False),
                                          bg=COL_GRAY_BTN, container_bg=COL_PANEL,
                                          font=("Segoe UI", 8, "bold"), padx=10, pady=6))
            btn_bar.add(RoundedButton(btn_bar, "🔄 Reset", command=_reset_selection, bg=COL_ORANGE,
                                      container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=6))

        def _save():
            result = {}
            for idx, st in row_state.items():
                if st["applied_var"].get():
                    result[idx] = list(st["accounts"])
            on_save(result)
            win.destroy()

        btn_bar.add(tk.Label(btn_bar, text="💡 Trống Tài khoản = chạy thẳng, không đổi tài khoản.",
                              bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "italic")))
        btn_bar.add(RoundedButton(btn_bar, "💾 Lưu", command=_save, bg=COL_GREEN, container_bg=COL_PANEL,
                                   font=("Segoe UI", 9, "bold"), padx=12, pady=6))

    def _expand_activity_ids(self, activity_ids):
        """Bung 'GROUP:<id>' (Nhóm Hành Động, đệ quy, chống lặp vòng) thành danh
        sách id Hoạt Động phẳng - dùng để biết lịch có chứa 1 Hoạt Động cụ thể
        (vd 'cai_dat_shop') dù nó nằm trong Nhóm hay không."""
        groups = activity_groups.groups_by_id()
        out, seen = [], set()

        def _walk(ids):
            for tid in ids or []:
                if tid.startswith(activity_groups.GROUP_PREFIX):
                    gid = tid[len(activity_groups.GROUP_PREFIX):]
                    if gid in seen:
                        continue
                    seen.add(gid)
                    g = groups.get(gid)
                    if g:
                        _walk(g.get("hoat_dong_ids", []))
                else:
                    out.append(tid)
        _walk(list(activity_ids or []))
        return out

    def _open_schedule_vars_dialog(self, parent, title, current_vars, on_save, get_activity_ids=None,
                                    emulators=None, per_emu_vars=None, on_save_emu=None):
        """Hộp thoại '🧩 Biến riêng của lịch': sửa danh sách {tên biến: giá
        trị} chỉ áp dụng cho 1 lịch hẹn giờ. Khi lịch chạy, các biến này
        được ƯU TIÊN DÙNG TRƯỚC giá trị cùng tên ở '🧩 Quản Lý Biến' (xem
        _get_schedule_preset_vars). Cột bên phải hiện giá trị chung ở Quản Lý
        Biến để dễ đối chiếu. Chỉ gọi on_save(dict) khi bấm '💾 Lưu' và mọi
        dòng đều hợp lệ - đóng cửa sổ không lưu thì KHÔNG đổi gì.

        Tham số TUỲ CHỌN (không truyền = chạy như bản cũ):
          get_activity_ids : callable -> list id Hoạt Động/Hành Động Cuối đang chọn của
                             lịch; bật nút '🎯 Chỉ hiện biến của hành động đã chọn'.
          emulators/per_emu_vars/on_save_emu : bật nút '🛍 Cài Đặt Shop Theo Giả Lập'
                             (số lượng mua Shop RIÊNG từng giả lập, khoá bien_theo_gia_lap).
        Danh sách biến CUỘN được (thanh cuộn + lăn chuột), thanh nút luôn ở dưới cùng."""
        import copy
        try:
            registry = {v["var"]: v for v in variables_registry.load_variables() if v.get("var")}
        except Exception:
            registry = {}

        win = ThemedToplevel(parent)
        win.title(title)
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "schedule_vars_dialog", default="900x560")
        win.minsize(680, 380)
        win.transient(parent)
        _bind_esc_close(win)
        wg.autosave(win, "schedule_vars_dialog")

        # ---- Thanh nút DƯỚI CÙNG: pack TRƯỚC vùng cuộn để không bao giờ bị che/cắt.
        btn_bar = tk.Frame(win, bg=COL_PANEL)
        btn_bar.pack(side="bottom", fill="x", padx=10, pady=8)

        tk.Label(win, text=f"🧩 {title}", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(12, 2))
        tk.Label(
            win,
            text="Biến ở đây chỉ áp dụng cho LỊCH NÀY và được ƯU TIÊN hơn giá trị cùng tên ở 'Quản Lý Biến'. "
                 "Biến không đặt ở đây thì lịch dùng giá trị ở Quản Lý Biến. Sau khi bấm '💾 Lưu' ở đây, nhớ bấm 💾 "
                 "ở dòng lịch để ghi vào file.",
            bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=840, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 6))

        # ---- Thanh công cụ (lọc / nạp / thêm / shop) - tự xuống dòng khi cửa sổ hẹp.
        toolbar = FlowBar(win, bg=COL_PANEL, hgap=6, vgap=4)
        toolbar.pack(fill="x", padx=10, pady=(0, 4))
        info_lbl = tk.Label(win, text="", bg=COL_PANEL, fg=COL_TEAL, font=("Segoe UI", 8), anchor="w")
        info_lbl.pack(fill="x", padx=14)

        header = tk.Frame(win, bg=COL_HEADER)
        header.pack(fill="x", padx=10, pady=(4, 0))
        for text, w in (("Tên biến", 24), ("Giá trị RIÊNG của lịch", 22), ("Giá trị chung (Quản Lý Biến)", 30)):
            tk.Label(header, text=text, bg=COL_HEADER, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "bold"),
                     width=w, anchor="w").pack(side="left", padx=4, pady=6)

        # ---- Vùng CUỘN (Canvas + Scrollbar + lăn chuột).
        outer = tk.Frame(win, bg=COL_PANEL)
        outer.pack(side="top", fill="both", expand=True, padx=10, pady=4)
        canvas = tk.Canvas(outer, bg=COL_PANEL, highlightthickness=0)
        sb = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        rows_frame = tk.Frame(canvas, bg=COL_PANEL)
        body_id = canvas.create_window((0, 0), window=rows_frame, anchor="nw")
        rows_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(body_id, width=e.width))

        def _on_wheel(e):
            try:
                if e.widget.winfo_class() == "TCombobox":
                    return  # để Combobox tự xử lý, tránh vừa đổi giá trị vừa cuộn
            except Exception:
                pass
            canvas.yview_scroll(-1 if e.delta > 0 else 1, "units")
        win.bind("<MouseWheel>", _on_wheel)
        win.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        win.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        rows = []  # mỗi phần tử: {"frame", "name", "value"}
        state = {"only": False, "relevant": set()}
        emu_state = copy.deepcopy(per_emu_vars) if per_emu_vars else {}

        def _registry_hint(name):
            v = registry.get((name or "").strip())
            if not v:
                return "(chưa khai báo ở Quản Lý Biến)"
            return f"{v.get('default', 0)}  [{v.get('var_type', 'int')}]"

        def _relevant_names():
            """Biến các hành động ĐANG chọn của lịch dùng tới (quét lại mỗi lần bấm
            nút, phòng người dùng vừa đổi hành động ở popup 🎯)."""
            if not get_activity_ids:
                return set()
            try:
                return set(self._scan_variables_for_activity_ids(get_activity_ids()))
            except Exception:
                return set()

        def _repack():
            """Ẩn/hiện dòng theo bộ lọc, GIỮ đúng thứ tự gốc. Dòng chưa có tên (vừa
            bấm Thêm Biến) luôn hiện để còn gõ."""
            for rec in rows:
                rec["frame"].pack_forget()
            shown = 0
            for rec in rows:
                nm = rec["name"].get().strip()
                if state["only"] and nm and nm not in state["relevant"]:
                    continue
                rec["frame"].pack(fill="x", pady=2)
                shown += 1
            if state["only"]:
                have = {r["name"].get().strip() for r in rows}
                missing = sorted(n for n in state["relevant"] if n in registry and n not in have)
                extra = f" · {len(missing)} biến của hành động chưa có dòng (bấm 📥 để nạp)" if missing else ""
                info_lbl.config(text=f"🎯 Đang chỉ hiện biến của hành động đã chọn: {shown}/{len(rows)} dòng · "
                                     f"hành động dùng {len(state['relevant'])} biến{extra}")
            else:
                info_lbl.config(text=f"Đang hiện tất cả {len(rows)} biến.")
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.yview_moveto(0)

        def _add_row(name="", value="", scroll_to=False):
            fr = tk.Frame(rows_frame, bg=COL_PANEL_ALT)
            fr.pack(fill="x", pady=2)
            name_var = tk.StringVar(value=name)
            value_var = tk.StringVar(value="" if value is None else str(value))
            cb = ttk.Combobox(fr, textvariable=name_var, values=sorted(registry.keys()), width=24)
            cb.pack(side="left", padx=4, pady=4)
            tk.Entry(fr, textvariable=value_var, width=22, bg=COL_PANEL, fg=COL_TEXT,
                     insertbackground=COL_TEXT, relief="flat").pack(side="left", padx=4, pady=4)
            hint_lbl = tk.Label(fr, text=_registry_hint(name), bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED,
                                 font=("Segoe UI", 8), width=26, anchor="w")
            hint_lbl.pack(side="left", padx=4)
            name_var.trace_add("write", lambda *_a: hint_lbl.config(text=_registry_hint(name_var.get())))
            rec = {"frame": fr, "name": name_var, "value": value_var}
            rows.append(rec)

            def _remove(rec=rec):
                rec["frame"].destroy()
                if rec in rows:
                    rows.remove(rec)
                _repack_keep_scroll()
            RoundedButton(fr, "✖", command=_remove, bg=COL_RED, container_bg=COL_PANEL_ALT,
                          font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="right", padx=4)
            if scroll_to:
                win.update_idletasks()
                canvas.yview_moveto(1.0)

        def _repack_keep_scroll():
            y = canvas.yview()[0]
            _repack()
            canvas.yview_moveto(y)

        def _coerce(name, text):
            """Ép kiểu theo khai báo ở Quản Lý Biến (nếu có), không thì tự
            đoán: số nguyên -> số thực -> chữ. Ném ValueError nếu sai kiểu."""
            vtype = (registry.get(name) or {}).get("var_type")
            t = text.strip()
            if vtype == "int":
                return int(t)
            if vtype == "float":
                f = float(t)
                return int(f) if f.is_integer() else f
            if vtype == "text":
                return text
            try:
                return int(t)
            except ValueError:
                pass
            try:
                f = float(t)
                return int(f) if f.is_integer() else f
            except ValueError:
                return text

        def _save():
            result = {}
            for rec in rows:
                name = rec["name"].get().strip()
                text = rec["value"].get()
                if not name and not text.strip():
                    continue  # dòng trống - bỏ qua
                if not name or any(c in name for c in '{} "\t'):
                    messagebox.showerror("Tên biến không hợp lệ",
                                          f"Tên biến '{name}' không hợp lệ (không được rỗng, không chứa khoảng "
                                          f"trắng, dấu ngoặc nhọn {{ }} hoặc dấu nháy kép).", parent=win)
                    return
                if name in result:
                    messagebox.showerror("Trùng tên biến", f"Biến '{name}' bị khai báo 2 lần.", parent=win)
                    return
                try:
                    result[name] = _coerce(name, text)
                except ValueError:
                    vt = (registry.get(name) or {}).get("var_type", "số")
                    messagebox.showerror("Giá trị không hợp lệ",
                                          f"Biến '{name}' kiểu {vt} nhưng giá trị '{text}' không phải kiểu đó.",
                                          parent=win)
                    return
            on_save(result)
            if on_save_emu is not None:
                on_save_emu(copy.deepcopy(emu_state))
            win.destroy()

        def _load_from_registry():
            have = {r["name"].get().strip() for r in rows}
            if state["only"]:
                state["relevant"] = _relevant_names()
                pool = {n: v for n, v in registry.items() if n in state["relevant"]}
            else:
                pool = registry
            added = 0
            for name, v in pool.items():
                if name not in have:
                    _add_row(name, v.get("default", 0))
                    added += 1
            _repack()
            if not added:
                messagebox.showinfo("Nạp từ Quản Lý Biến",
                                     "Không có biến nào mới để nạp (đã có đủ hoặc Quản Lý Biến đang trống).",
                                     parent=win)

        def _toggle_only():
            if not get_activity_ids:
                return
            if not state["only"]:
                state["relevant"] = _relevant_names()
                if not state["relevant"]:
                    messagebox.showinfo(
                        "Lọc theo hành động",
                        "Lịch này chưa chọn Hoạt Động nào (hoặc các Hoạt Động đã chọn không dùng biến nào).\n"
                        "Bấm nút 🎯 trên dòng lịch để chọn Hoạt Động trước.", parent=win)
                    return
            state["only"] = not state["only"]
            btn_only.set_text("🎯 Chỉ hiện biến của hành động đã chọn: BẬT" if state["only"]
                              else "🎯 Chỉ hiện biến của hành động đã chọn")
            btn_only.bg_color = COL_TEAL if state["only"] else COL_ORANGE
            btn_only._redraw()
            _repack()

        def _shop_btn_text():
            n = sum(1 for v in emu_state.values() if v)
            return f"🛍 Cài Đặt Shop Theo Giả Lập ({n} GL riêng)" if n else "🛍 Cài Đặt Shop Theo Giả Lập"

        def _open_shop():
            ids = list(get_activity_ids()) if get_activity_ids else []
            has_shop = "cai_dat_shop" in self._expand_activity_ids(ids)
            if get_activity_ids and not has_shop:
                if not messagebox.askyesno(
                        "Cài Đặt Shop Theo Giả Lập",
                        "Lịch này CHƯA chọn Hoạt Động 'Cài Đặt Shop' nên số lượng đặt ở đây sẽ không được dùng "
                        "tới (trừ khi Hoạt Động khác của lịch cũng dùng các biến mua Shop).\n\nVẫn mở bảng?",
                        parent=win):
                    return
            base = {}
            for rec in rows:  # giá trị chung của lịch = biến riêng đang gõ (bỏ dòng sai/trống)
                nm = rec["name"].get().strip()
                if not nm or not rec["value"].get().strip():
                    continue
                try:
                    base[nm] = _coerce(nm, rec["value"].get())
                except ValueError:
                    continue

            def _on_shop_saved(new_map):
                emu_state.clear()
                emu_state.update(new_map)
                btn_shop.set_text(_shop_btn_text())
            self._open_shop_qty_per_emulator(win, list(emulators or []), base, emu_state, _on_shop_saved)

        toolbar.add(RoundedButton(toolbar, "➕ Thêm Biến",
                                  command=lambda: (_add_row(scroll_to=True), _repack_keep_scroll()), bg=COL_BLUE, container_bg=COL_PANEL,
                                  font=("Segoe UI", 9, "bold"), padx=10, pady=4))
        toolbar.add(RoundedButton(toolbar, "📥 Nạp Từ Quản Lý Biến", command=_load_from_registry, bg=COL_PURPLE,
                                  container_bg=COL_PANEL, font=("Segoe UI", 9, "bold"), padx=10, pady=4))
        btn_only = RoundedButton(toolbar, "🎯 Chỉ hiện biến của hành động đã chọn", command=_toggle_only,
                                  bg=COL_ORANGE, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold"),
                                  padx=10, pady=4)
        if get_activity_ids:
            toolbar.add(btn_only)
        btn_shop = RoundedButton(toolbar, _shop_btn_text(), command=_open_shop, bg=COL_GREEN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 9, "bold"), padx=10, pady=4)
        if emulators is not None and on_save_emu is not None:
            toolbar.add(btn_shop)

        for k, v in current_vars.items():
            _add_row(k, v)
        if not rows:
            _add_row()
        _repack()

        RoundedButton(btn_bar, "💾 Lưu", command=_save, bg=COL_GREEN, container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=14, pady=4).pack(side="right", padx=4)
        RoundedButton(btn_bar, "Đóng", command=win.destroy, bg="#3a4358", container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=14, pady=4).pack(side="right", padx=4)

    @wg.single_window("schedule_manager")
    def _open_schedule_manager(self):
        self.accounts = account_manager.load_accounts()
        self.schedules = self._migrate_schedules_gan_may_tk(scheduler.load_schedules())
        configured_emus = self.emu_manager.list_configured()

        # Tính TRƯỚC các danh sách dùng chung (Hoạt Động/Tài khoản/Giả lập) -
        # dời lên đầu hàm (trước đây tính SAU khi đã tạo canvas) vì thanh
        # LỌC THEO GIẢ LẬP (filter_bar, thêm bên dưới) cần emulator_items
        # ngay khi dựng header, trước cả khi vẽ danh sách lịch.
        activity_items = [
            (t.get("id") or task_registry.make_task_id(t.get("file_json", "")), t.get("ten_hien_thi", "?"))
            for t in sorted(self.tasks, key=lambda e: (e.get("muc", ""), e.get("thu_tu", 0)))
        ]
        # Nhóm tác vụ = đúng Mục đã đặt khi Đăng Ký Tác Vụ (vd Mục "A" gồm
        # các Hoạt Động "b","c","d") - dùng lại làm "group_of" để có nút chọn
        # nhanh theo Mục ngay trong popup "🎯 HĐ", đỡ phải tick tay từng cái.
        activity_group_of = {
            (t.get("id") or task_registry.make_task_id(t.get("file_json", ""))): (t.get("muc") or "")
            for t in self.tasks
        }
        # ----- "Nhóm Hành Động" (xem activity_groups.py, quản lý ở '📦 Nhóm
        # Hành Động' trên Dashboard) - CŨNG chọn được ngay trong popup "🎯
        # Chọn Hoạt Động" như 1 Hoạt Động bình thường (id có tiền tố
        # GROUP_PREFIX, tự "bung" thành đúng các bước con của Nhóm đó khi
        # chạy - xem _build_activity_steps() bên dưới), xếp riêng 1 Mục
        # "📦 Nhóm Hành Động" để không lẫn với Hoạt Động/Mục thường.
        self._activity_groups = activity_groups.load_groups()
        for g in self._activity_groups:
            gid = f"{activity_groups.GROUP_PREFIX}{g.get('id')}"
            activity_items.append((gid, f"📦 {g.get('ten', '?')}"))
            activity_group_of[gid] = "📦 Nhóm Hành Động"
        # ----- Hành động hệ thống (Bật/Tắt giả lập, Đăng Xuất, Đăng Nhập 1
        # tài khoản cụ thể) - KHÔNG còn nằm trong checklist Hoạt Động nữa
        # (trước đây mỗi tài khoản chiếm 1 dòng riêng trong checklist, dài
        # dòng khi có nhiều tài khoản) - giờ hiển thị thành 1 HÀNG NÚT BẤM
        # riêng "⚙ Thao tác hệ thống" ngay dưới hàng "Chọn nhanh theo nhóm"
        # trong popup "🎯 Chọn Hoạt Động" (xem `system_actions` truyền vào
        # _open_multi_select_dialog, và tham số cùng tên trong
        # dashboard_dialogs.py). Bấm 1 nút là THÊM NGAY 1 bước vào cuối
        # thứ tự chạy, bấm được nhiều lần thoải mái, xen kẽ Hoạt Động
        # thường - vd Bật giả lập, HĐ A, Đăng Xuất, Đăng Nhập TK X, HĐ B,
        # Tắt giả lập. Riêng "🔑 Đăng nhập tài khoản" chỉ có 1 NÚT DUY NHẤT
        # (không phải 1 nút/tài khoản) - bấm vào sẽ MỞ POPUP CON để CHỌN
        # tài khoản cần đăng nhập (_open_single_select_dialog), rồi mới
        # thêm đúng bước "Đăng nhập tài khoản: <tên>" đã chọn vào thứ tự
        # chạy - xem _sys_action_login bên dưới.
        sys_extra_labels = {
            SYS_EMU_ON: "🟢 Bật giả lập",
            SYS_EMU_OFF: "🔴 Tắt giả lập",
            SYS_LOGOUT: "🚪 Đăng xuất tài khoản",
        }
        sys_extra_labels.update({
            f"{SYS_LOGIN_PREFIX}{a.get('id')}":
                f"🔑 Đăng nhập tài khoản: {a.get('ten_hien_thi') or a.get('username') or a.get('id')}"
            for a in self.accounts
        })

        def _sys_action_login(add_fn):
            if not self.accounts:
                messagebox.showwarning(
                    "Chưa có tài khoản",
                    "Chưa có Tài Khoản nào - hãy thêm ở '👥 Quản Lý Tài Khoản' trước.", parent=win)
                return
            acc_by_id = {a.get("id"): a for a in self.accounts}
            acc_choices = [(a.get("id"), a.get("ten_hien_thi") or a.get("username") or a.get("id"))
                           for a in self.accounts]

            def _on_pick(acc_id):
                acc = acc_by_id.get(acc_id)
                if not acc:
                    return
                iid = f"{SYS_LOGIN_PREFIX}{acc_id}"
                label = f"🔑 Đăng nhập tài khoản: {acc.get('ten_hien_thi') or acc.get('username') or acc_id}"
                add_fn(iid, label)

            self._open_single_select_dialog(win, "Chọn tài khoản để Đăng Nhập", acc_choices, _on_pick)

        system_actions = [
            ("🟢 Bật giả lập", lambda add_fn: add_fn(SYS_EMU_ON, "🟢 Bật giả lập")),
            ("🔴 Tắt giả lập", lambda add_fn: add_fn(SYS_EMU_OFF, "🔴 Tắt giả lập")),
            ("🚪 Đăng xuất tài khoản", lambda add_fn: add_fn(SYS_LOGOUT, "🚪 Đăng xuất tài khoản")),
            ("🔑 Đăng nhập tài khoản", _sys_action_login),
        ]
        account_items = [
            (a.get("id"), a.get("ten_hien_thi") or a.get("username") or a.get("id"))
            for a in self.accounts
        ]
        account_group_of = {a.get("id"): (a.get("nhom") or "") for a in self.accounts}
        emulator_items = [
            (e.index, f"#{e.index} - {e.name}" + ("" if e.running else "  (đang tắt)"))
            for e in configured_emus
        ]

        # ----- Tra cứu NHANH tên hiển thị theo id - dùng để xây nội dung
        # tooltip (rê chuột xem chi tiết) cho nút 🎯/🔗 trên mỗi dòng lịch,
        # xem _gan_detail_text/_act_detail_text bên dưới. `activity_label_by_id`
        # gồm CẢ Hoạt Động thường LẪN thao tác hệ thống (sys_extra_labels) -
        # để tooltip hiện đúng tên dù lịch đã lưu chọn thao tác hệ thống nào.
        acc_label_by_id = {a.get("id"): (a.get("ten_hien_thi") or a.get("username") or a.get("id"))
                            for a in self.accounts}
        emu_label_by_idx = {str(idx): label for idx, label in emulator_items}
        activity_label_by_id = dict(activity_items)
        activity_label_by_id.update(sys_extra_labels)

        win = ThemedToplevel(self.root)
        # ẨN cửa sổ trong lúc dựng các dòng lịch, xong hết mới HIỆN 1 LẦN (xem `_show_win` ở cuối hàm)
        # - không còn cảnh cửa sổ hiện ra rồi từng dòng/nút hiện dần từ từ.
        win.withdraw()
        win.title("Hẹn Giờ Tự Động")
        win.configure(bg=COL_PANEL)
        # Rộng hơn bản cũ (1150->1400): mỗi lịch giờ gộp CHỈ 1 DÒNG (trước đây
        # 2 dòng: dòng 1 Bật/Tên/Giờ, dòng 2 nút Hoạt Động/Gán GL-TK/hành
        # động) - gộp lại cần rộng hơn theo chiều ngang để không bị dồn cục,
        # đổi lại xem được NHIỀU LỊCH hơn trong 1 màn hình (đỡ cuộn khi có
        # vài chục lịch).
        wg.restore_geometry(win, "schedule_manager", default="1400x620")
        win.minsize(900, 480)
        wg.autosave(win, "schedule_manager")
        _bind_esc_close(win)

        _shown = [False]

        def _show_win():
            # HIỆN cửa sổ đúng 1 LẦN khi đã dựng xong (gọi lại bao nhiêu lần cũng chỉ hiện 1 lần);
            # kích thước/vị trí đã lưu ở window_geometry vẫn được áp như cũ (restore_geometry ở trên).
            if _shown[0]:
                return
            _shown[0] = True
            try:
                if win.winfo_exists():
                    win.update_idletasks()
                    win.deiconify()
            except tk.TclError:
                pass
        # Lưới an toàn: nếu việc dựng bị lỗi giữa chừng (không chạy tới `_show_win()` ở cuối hàm) thì
        # ngay sau khi hàm kết thúc cửa sổ vẫn hiện ra, không bị ẩn vĩnh viễn.
        win.after(0, _show_win)

        tk.Label(win, text="⏰ Lịch Chạy Tự Động", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(14, 4))
        tk.Label(
            win,
            text="Mỗi lịch: chọn Hoạt Động áp dụng, đặt Giờ hẹn (mốc chạy trong ngày - có thể nhập NHIỀU mốc cách "
                 "nhau dấu phẩy, vd '07:00, 09:00, 14:00' để chạy cả 3 mốc đó mỗi ngày) và Lặp lại (hh:mm) - muốn "
                 "chỉ chạy ĐÚNG (các) mốc đã nhập, mỗi ngày 1 lần thì để 24:00 ở ô Lặp lại (mặc định), muốn LẶP "
                 "THÊM sau mỗi mốc thì để số giờ khác (vd 04:00 = mỗi 4 tiếng lặp lại thêm 1 lần nữa tính từ mỗi "
                 "mốc). Rồi bấm '🔗 Gán GL/TK' để chỉ định THỦ CÔNG: giả lập nào chạy, và trên mỗi giả lập đó chọn "
                 "(các) Tài khoản để xoay vòng (Đăng Xuất - Đăng Nhập - chạy Hoạt Động) - để trống Tài khoản của 1 "
                 "giả lập nghĩa là chạy thẳng Hoạt Động trên giả lập đó, KHÔNG đổi tài khoản (dùng đúng phiên đang "
                 "đăng nhập sẵn). Tự BẬT giả lập nếu đang tắt. Có thể bấm '▶ Chạy Ngay' để chạy thử ngay lập tức "
                 "mà không cần chờ tới giờ. Dashboard cần MỞ SẴN (chạy nền) để lịch tự kích hoạt - không cần tick "
                 "chọn thủ công trong danh sách tác vụ. Trong popup '🎯 Chọn Hoạt Động' còn có sẵn nhóm '⚙ Hành "
                 "động hệ thống' (Bật/Tắt giả lập, Đăng Xuất, Đăng Nhập từng tài khoản cụ thể) - xen được vào bất "
                 "kỳ vị trí nào trong thứ tự chạy, chọn lặp lại nhiều lần thoải mái (vd Bật giả lập, HĐ A, Đăng "
                 "Nhập TK X, HĐ B, Tắt giả lập). Nhớ bấm 💾 ở từng dòng sau khi sửa để lưu lại.",
            bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=1110, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 8))
        tk.Label(
            win,
            text="💡 Giờ hẹn = (các) mốc chạy trong ngày, theo đúng giờ này VĨNH VIỄN (kể cả sau khi bấm 'Chạy "
                 "Ngay' để test) - nhập nhiều mốc bằng dấu phẩy, vd '07:00, 09:00, 14:00'. Lặp lại (hh:mm) = lặp "
                 "THÊM bao lâu sau mỗi mốc - để 24:00 (mặc định) nghĩa là mỗi mốc chỉ chạy đúng 1 lần/ngày, để "
                 "04:00 nghĩa là mỗi mốc còn tự lặp lại thêm mỗi 4 tiếng, để 00:30 (mỗi 30 phút) để test nhanh. "
                 "'Đổi TK sau' (hh:mm, chỉ áp dụng khi 1 giả lập có TỪ 2 tài khoản trở lên) = để 00:00 (mặc "
                 "định) thì mỗi lượt tới giờ chạy HẾT cả danh sách tài khoản như trước; đặt vd 24:00 thì mỗi "
                 "lượt CHỈ chạy 1 tài khoản, và chỉ chuyển sang tài khoản KẾ TIẾP sau khi đã đủ 24 giờ kể từ "
                 "lần đổi gần nhất - dùng để xoay vòng tài khoản THEO NGÀY (vd ngày 1 tài khoản A, ngày 2 tài "
                 "khoản B...). 🔗/🎯 trên mỗi dòng lịch: RÊ CHUỘT vào (không cần bấm) để xem ĐÚNG giả lập/tài "
                 "khoản/Hoạt Động đã gán cho dòng đó. 🧩 trên mỗi dòng = BIẾN RIÊNG của lịch đó (vd so_luong = 5): "
                 "khi lịch chạy, biến đặt ở đây được ƯU TIÊN DÙNG TRƯỚC giá trị cùng tên ở '🧩 Quản Lý Biến', "
                 "biến nào lịch không đặt thì dùng giá trị ở Quản Lý Biến.",
            bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=1110, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        if not self.tasks:
            tk.Label(win, text="⚠ Chưa có Hoạt Động nào trong Danh Mục - hãy Tạo & Đăng Ký Hoạt Động trước.",
                     bg=COL_PANEL, fg=COL_ORANGE, wraplength=1110, justify="left").pack(anchor="w", padx=14, pady=(0, 4))
        if not self.accounts:
            tk.Label(win, text="⚠ Chưa có Tài Khoản nào - hãy thêm ở '👥 Quản Lý Tài Khoản' trước nếu muốn xoay "
                                "vòng tài khoản (không bắt buộc - có thể để trống Tài khoản của 1 giả lập để chạy "
                                "thẳng).",
                     bg=COL_PANEL, fg=COL_ORANGE, wraplength=1110, justify="left").pack(anchor="w", padx=14, pady=(0, 8))
        if not configured_emus:
            tk.Label(win, text="⚠ Không tìm thấy giả lập nào (kiểm tra đường dẫn ldconsole.exe) - chưa thể chọn "
                                "Giả lập cho lịch.",
                     bg=COL_PANEL, fg=COL_ORANGE, wraplength=1110, justify="left").pack(anchor="w", padx=14, pady=(0, 8))

        # ----- Từ đây trở xuống là thông báo lịch chạy kế tiếp, header (tiêu
        # đề cột, kéo giãn/thu hẹp + bấm để sắp xếp được) + thanh lọc, rồi
        # NGAY BÊN DƯỚI là danh sách lịch (canvas cuộn) - không còn đoạn
        # ghi chú nào chen giữa 2 phần này nữa (trước đây có 1 đoạn ghi chú
        # "💡 Giờ hẹn..." nằm GIỮA thanh lọc và danh sách, làm header/thanh
        # lọc bị TÁCH XA khỏi các dòng lịch bên dưới, khó đối chiếu cột nào
        # ứng với giá trị nào) - toàn bộ ghi chú đã gộp lên TRÊN CÙNG rồi. -----

        # ----- 📢 THÔNG BÁO LỊCH CHẠY KẾ TIẾP: tổng hợp TOÀN BỘ danh sách
        # (không phải riêng từng dòng như cột "Chạy kế tiếp") - lấy mốc SỚM
        # NHẤT trong số các lịch đang BẬT và đã gán đủ Hoạt Động + Giả Lập,
        # hiện ngay trên đầu cửa sổ để biết NGAY lịch nào/mấy giờ sắp chạy
        # mà không cần dò từng dòng. Tự cập nhật lại mỗi 30 giây (khi cửa sổ
        # còn mở) và ngay sau khi Lưu/Xoá/Thêm/Chạy Ngay 1 lịch bất kỳ. -----
        def _compute_next_overall_text():
            try:
                now = datetime.now()
                candidates = []
                for e in self.schedules:
                    if not e.get("bat", True):
                        continue
                    if not e.get("hoat_dong_ids") or not e.get("gan_may_tk"):
                        continue
                    try:
                        nxt = scheduler.next_due_time(e, now)
                    except Exception:
                        continue
                    candidates.append((nxt, e.get("ten") or "Lịch không tên"))
                if not candidates:
                    return "⏰ Lịch chạy tiếp theo: chưa có lịch nào đang BẬT và đã gán đủ Hoạt Động + Giả Lập."
                nxt, ten = min(candidates, key=lambda c: c[0])
                mins_total = max(0, int((nxt - now).total_seconds() // 60))
                hh, mm = divmod(mins_total, 60)
                con_lai = f"{hh} giờ {mm:02d} phút" if hh else f"{mm} phút"
                return f"⏰ Lịch chạy tiếp theo: '{ten}' lúc {nxt.strftime('%d/%m %H:%M')} (còn {con_lai} nữa)"
            except Exception:
                return "⏰ Lịch chạy tiếp theo: (chưa tính được)"

        next_overall_lbl = tk.Label(win, text=_compute_next_overall_text(), bg=COL_PANEL, fg=COL_TEAL,
                                     font=("Segoe UI", 9, "bold"), anchor="w", wraplength=1370, justify="left")
        next_overall_lbl.pack(anchor="w", padx=14, pady=(0, 8))

        def _refresh_next_overall(*_args):
            # Cập nhật lại NGAY nội dung dòng thông báo - gọi hàm này sau
            # mỗi lần Lưu/Xoá/Thêm/Chạy Ngay 1 lịch bất kỳ. KHÔNG tự đặt
            # lịch gọi lại (xem _next_overall_loop bên dưới cho vòng lặp
            # tự động 30s) để tránh chồng nhiều vòng lặp mỗi lần gọi tay.
            if win.winfo_exists():
                next_overall_lbl.config(text=_compute_next_overall_text())

        def _next_overall_loop():
            if not win.winfo_exists():
                return
            _refresh_next_overall()
            win.after(30000, _next_overall_loop)
        _next_overall_loop()

        # ----- Header (tiêu đề cột) giờ CÓ THỂ: (1) KÉO GIÃN/THU HẸP từng
        # cột - rê chuột vào thanh mảnh giữa 2 tiêu đề rồi kéo trái/phải;
        # (2) BẤM TRỰC TIẾP vào tên cột để SẮP XẾP cả danh sách theo đúng
        # cột đó (vd bấm "Giờ hẹn" để sắp theo giờ hẹn tăng dần, bấm lại
        # lần 2 để đảo ngược giảm dần; bấm cột "🎯 HĐ / 🔗 GL-TK" để sắp theo
        # Giả Lập đã gán). Độ rộng cột (col_width) và widget của từng dòng
        # theo cột (col_widgets, để cập nhật width khi kéo giãn) chỉ tồn tại
        # trong phiên làm việc này - đóng mở lại cửa sổ sẽ về mặc định. -----
        # Độ rộng mỗi cột tính bằng PIXEL (không còn tính theo "số ký tự" như trước: tiêu đề và Entry/Label
        # dùng font khác nhau nên cùng "số ký tự" vẫn lệch pixel -> tiêu đề không thẳng hàng với nội dung).
        # Header và MỌI dòng lịch đều dựng từ các ô (Frame) cố định đúng bằng col_width[key] px, nên luôn
        # khớp nhau; kéo thanh mảnh bên phải tiêu đề để đổi độ rộng cột (áp dụng cho cả header lẫn các dòng).
        col_specs = [
            ("bat", "Bật", 44, True),
            ("ten", "Tên lịch", 120, True),
            ("gio", "Giờ hẹn (nhiều mốc)", 150, True),
            ("interval", "Lặp lại", 64, True),
            ("xoay_tk", "Đổi TK sau", 82, True),
            ("last_run", "Chạy cuối", 100, True),
            ("next_run", "Chạy kế tiếp", 100, True),
            ("gan", "🎯 HĐ / 🔗 GL-TK (bấm: sắp theo Giả Lập)", 340, True),
            ("smart", "Tên GL/TK/HĐ đã chọn", 200, True),
        ]
        col_width = {key: w for key, _txt, w, _rs in col_specs if w is not None}
        COL_MIN_PX = 30     # độ rộng tối thiểu khi kéo thu hẹp cột
        ROW_CELL_H = 32     # chiều cao ô của mỗi dòng lịch
        HEADER_CELL_H = 30
        col_widgets = {key: [] for key, *_rest in col_specs}
        col_header_lbl = {}
        sort_state = {"key": None, "reverse": False}

        def _col_sort_key(key):
            now = datetime.now()

            def _safe_next_due(e):
                try:
                    return scheduler.next_due_time(e, now)
                except Exception:
                    return datetime.max

            def _safe_gio_sort(e):
                try:
                    return scheduler.sort_key(e)
                except Exception:
                    return 10 ** 9

            return {
                "bat": lambda e: 0 if e.get("bat", True) else 1,
                "ten": lambda e: (e.get("ten") or "").lower(),
                "gio": _safe_gio_sort,
                "interval": lambda e: 0 if scheduler.is_one_shot(e) else e.get("interval_hours", 24),
                "xoay_tk": lambda e: e.get("chu_ky_xoay_tk_gio", 0),
                "last_run": lambda e: e.get("lan_chay_luc") or "",
                "next_run": _safe_next_due,
                "gan": lambda e: min((int(i) for i in (e.get("gan_may_tk") or {}).keys()), default=9999),
                "smart": lambda e: (e.get("ten") or "").lower(),
            }.get(key, _safe_gio_sort)

        def _update_header_titles():
            for key, txt, _w, _rs in col_specs:
                lbl = col_header_lbl.get(key)
                if not lbl:
                    continue
                arrow = ""
                if sort_state["key"] == key:
                    arrow = "  ▼" if sort_state["reverse"] else "  ▲"
                lbl.config(text=txt + arrow)

        def _sort_by(key):
            if sort_state["key"] == key:
                sort_state["reverse"] = not sort_state["reverse"]
            else:
                sort_state["key"] = key
                sort_state["reverse"] = False
            # Lưu lại các thay đổi ĐANG GÕ DỞ trên từng dòng (chưa bấm 💾)
            # trước khi vẽ lại theo thứ tự mới, để KHÔNG bị mất.
            for r in list(all_rows):
                save_fn = r.get("save")
                if save_fn:
                    try:
                        save_fn(silent=True)
                    except Exception:
                        pass
            ordered = sorted(self.schedules, key=_col_sort_key(key), reverse=sort_state["reverse"])
            for r in list(all_rows):
                r["frame"].destroy()
            all_rows.clear()
            for widgets in col_widgets.values():
                widgets.clear()
            _row_index[0] = 0
            for entry in ordered:
                _add_row(entry)
            _apply_emu_filter()
            _update_header_titles()

        header = tk.Frame(win, bg=COL_HEADER)
        header.pack(fill="x", padx=10)
        for key, text, w, resizable in col_specs:
            cell = tk.Frame(header, bg=COL_HEADER, width=col_width[key], height=HEADER_CELL_H)
            cell.pack(side="left")
            cell.pack_propagate(False)       # ô giữ ĐÚNG col_width[key] px, không co/giãn theo chữ bên trong
            # Thanh mảnh (grip) bên PHẢI mỗi tiêu đề - kéo trái/phải để đổi độ rộng cột; cũng là vạch phân tách
            # giữa các cột (kể cả cột 🎯/🔗 và cột Tên GL/TK/HĐ trước đây dính liền nhau, không kéo được).
            grip = tk.Frame(cell, bg=COL_BORDER, width=4, cursor="sb_h_double_arrow")
            grip.pack(side="right", fill="y", pady=4)
            grip._drag_start = None
            lbl = tk.Label(cell, text=text, bg=COL_HEADER, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "bold"),
                           anchor="w", cursor="hand2")
            lbl.pack(side="left", fill="both", expand=True, padx=(4, 2))
            lbl.bind("<Button-1>", lambda _e, k=key: _sort_by(k))
            Tooltip(lbl, lambda t=text: f"{t}\nBấm để sắp xếp theo cột này (bấm lại để đảo chiều).\n"
                                         f"Kéo thanh mảnh bên phải tiêu đề để đổi độ rộng cột.")
            col_header_lbl[key] = lbl

            def _grip_press(e, g=grip, k=key):
                g._drag_start = (e.x_root, col_width[k])

            def _grip_drag(e, g=grip, k=key, header_cell=cell):
                if g._drag_start is None:
                    return
                start_x, start_w = g._drag_start
                new_w = max(COL_MIN_PX, start_w + int(e.x_root - start_x))
                if new_w == col_width[k]:
                    return
                col_width[k] = new_w
                header_cell.config(width=new_w)
                for widget in col_widgets[k]:        # ô của MỌI dòng lịch (col_widgets[k] chỉ chứa ô dòng)
                    try:
                        widget.config(width=new_w)
                    except Exception:
                        pass

            def _grip_release(_e, g=grip):
                g._drag_start = None

            grip.bind("<ButtonPress-1>", _grip_press)
            grip.bind("<B1-Motion>", _grip_drag)
            grip.bind("<ButtonRelease-1>", _grip_release)

        # ----- Thanh LỌC THEO GIẢ LẬP: khi có vài chục lịch (nhiều lịch
        # dùng chung 1 giả lập xoay nhiều tài khoản), lọc theo giả lập giúp
        # chỉ xem các lịch đang gán cho ĐÚNG giả lập đó, đỡ phải dò cả danh
        # sách. Lọc theo bản gán HIỆN TẠI trên màn hình (kể cả khi vừa đổi
        # qua '🔗 Gán GL/TK' mà CHƯA bấm 💾 lưu), không chỉ theo file đã lưu.
        filter_bar = tk.Frame(win, bg=COL_PANEL)
        filter_bar.pack(fill="x", padx=14, pady=(4, 6))
        tk.Label(filter_bar, text="🔎 Lọc theo Giả Lập:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        filter_values = ["Tất cả giả lập"] + [label for _idx, label in emulator_items]
        filter_var = tk.StringVar(value="Tất cả giả lập")
        filter_combo = ttk.Combobox(filter_bar, textvariable=filter_var, values=filter_values,
                                     state="readonly", width=32, font=("Segoe UI", 8))
        filter_combo.pack(side="left")
        # Lọc theo Tài Khoản (chọn theo VỊ TRÍ trong ô, tránh nhầm khi 2 tài khoản trùng tên hiển thị).
        tk.Label(filter_bar, text="👤 Tài khoản:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(12, 6))
        acc_filter_combo = ttk.Combobox(filter_bar, values=["Tất cả tài khoản"] + [str(lb) for _i, lb in account_items],
                                        state="readonly", width=28, font=("Segoe UI", 8))
        acc_filter_combo.current(0)
        acc_filter_combo.pack(side="left")
        only_on = [False]     # True = chỉ hiện lịch đang tick 'Bật'

        def _toggle_only_on():
            only_on[0] = not only_on[0]
            btn_only_on.bg_color = COL_GREEN if only_on[0] else COL_GRAY_BTN
            btn_only_on.set_text("✅ Đang chỉ hiện lịch BẬT" if only_on[0] else "🟢 Chỉ hiện lịch đang bật")
            btn_only_on._redraw()
            _apply_emu_filter()
        btn_only_on = RoundedButton(filter_bar, "🟢 Chỉ hiện lịch đang bật", command=_toggle_only_on,
                                    bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                    padx=8, pady=4)
        btn_only_on.pack(side="left", padx=(12, 0))
        filter_count_lbl = tk.Label(filter_bar, text="", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "italic"))
        filter_count_lbl.pack(side="left", padx=8)

        # ----- 📁 NHÓM LỊCH: gom nhiều lịch vào 1 nhóm (1 lịch được nằm trong nhiều nhóm, vd nhóm A = lịch b,c,d;
        # nhóm B = lịch c,d,e). Chọn nhóm ở ô bên dưới = CHỈ HIỆN các lịch của nhóm đó (kết hợp được với lọc theo
        # Giả Lập; '☑ Chọn Tất Cả/☐ Bỏ Chọn Tất Cả' ở dưới áp cho các lịch đang hiện => bật/tắt cả nhóm 1 phát).
        # Lưu ở data/schedule_groups.json (scheduler.load/save_schedule_groups); KHÔNG đổi cách lịch chạy. -----
        _valid_ids = {e.get("id") for e in self.schedules}
        sched_groups = scheduler.load_schedule_groups()
        for _g in sched_groups:
            _g["schedule_ids"] = [i for i in _g["schedule_ids"] if i in _valid_ids]
        GROUP_ALL = "Tất cả lịch"
        group_bar = tk.Frame(win, bg=COL_PANEL)
        group_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(group_bar, text="📁 Nhóm lịch:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        group_var = tk.StringVar(value=GROUP_ALL)
        group_combo = ttk.Combobox(group_bar, textvariable=group_var, state="readonly", width=32,
                                    font=("Segoe UI", 8), values=[GROUP_ALL])
        group_combo.pack(side="left", padx=(0, 6))

        def _group_label(g):
            return f"{g['ten']} ({len(g['schedule_ids'])})"

        def _current_group():
            label = group_var.get()
            for g in sched_groups:
                if _group_label(g) == label:
                    return g
            return None

        def _save_groups():
            scheduler.save_schedule_groups(sched_groups)

        def _refresh_group_combo(select_id=None):
            group_combo.configure(values=[GROUP_ALL] + [_group_label(g) for g in sched_groups])
            target = GROUP_ALL
            for g in sched_groups:
                if g["id"] == select_id:
                    target = _group_label(g)
            group_var.set(target)
            _apply_emu_filter()

        def _forget_schedule_in_groups(schedule_id):
            changed = False
            for g in sched_groups:
                if schedule_id in g["schedule_ids"]:
                    g["schedule_ids"].remove(schedule_id)
                    changed = True
            if changed:
                _save_groups()
                cur = _current_group()
                _refresh_group_combo(select_id=cur["id"] if cur else None)

        def _ask_group_name(title, initial=""):
            name = (simpledialog.askstring(title, "Tên nhóm lịch:", initialvalue=initial, parent=win) or "").strip()
            if not name:
                return None
            for g in sched_groups:
                if g["ten"].lower() == name.lower() and g["ten"] != initial:
                    messagebox.showwarning("Trùng tên", f"Đã có nhóm tên '{g['ten']}' - hãy đặt tên khác.", parent=win)
                    return None
            return name

        def _new_group():
            name = _ask_group_name("Tạo nhóm lịch")
            if not name:
                return
            g = {"id": scheduler.new_schedule_group_id(), "ten": name, "schedule_ids": []}
            sched_groups.append(g)
            _save_groups()
            _refresh_group_combo(select_id=g["id"])
            self._log("success", f"Đã tạo nhóm lịch '{name}' - bấm '🗂 Chọn Lịch' để thêm lịch vào nhóm.")

        def _rename_group():
            g = _current_group()
            if not g:
                messagebox.showinfo("Chưa chọn nhóm", "Hãy chọn 1 nhóm ở ô 'Nhóm lịch' trước.", parent=win)
                return
            name = _ask_group_name("Đổi tên nhóm lịch", initial=g["ten"])
            if not name:
                return
            g["ten"] = name
            _save_groups()
            _refresh_group_combo(select_id=g["id"])

        def _delete_group():
            g = _current_group()
            if not g:
                messagebox.showinfo("Chưa chọn nhóm", "Hãy chọn 1 nhóm ở ô 'Nhóm lịch' trước.", parent=win)
                return
            if not messagebox.askyesno("Xoá nhóm", f"Xoá nhóm '{g['ten']}'?\n(Chỉ xoá NHÓM - các lịch trong nhóm "
                                       "vẫn còn nguyên.)", parent=win):
                return
            sched_groups.remove(g)
            _save_groups()
            _refresh_group_combo()
            self._log("warn", f"Đã xoá nhóm lịch '{g['ten']}' (các lịch vẫn còn).")

        def _edit_group_members():
            g = _current_group()
            if not g:
                messagebox.showinfo("Chưa chọn nhóm", "Hãy chọn (hoặc ➕ Tạo) 1 nhóm ở ô 'Nhóm lịch' trước, rồi bấm lại "
                                    "để chọn các lịch thuộc nhóm.", parent=win)
                return
            dlg = ThemedToplevel(win)
            dlg.title(f"Chọn lịch cho nhóm: {g['ten']}")
            dlg.configure(bg=COL_PANEL)
            wg.restore_geometry(dlg, "schedule_group_members", default="520x520")
            wg.autosave(dlg, "schedule_group_members")
            dlg.transient(win)
            _bind_esc_close(dlg)
            tk.Label(dlg, text=f"📁 Tick các lịch thuộc nhóm '{g['ten']}'", bg=COL_PANEL, fg=COL_TEXT,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(12, 2))
            tk.Label(dlg, text="Một lịch có thể nằm trong NHIỀU nhóm. (Lịch vừa thêm mà chưa bấm 💾 vẫn chọn được; "
                               "tên hiển thị là tên đã lưu.)", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8),
                     wraplength=480, justify="left").pack(anchor="w", padx=12, pady=(0, 6))
            bar = FlowBar(dlg, bg=COL_PANEL)
            bar.pack(side="bottom", fill="x", padx=12, pady=10)
            cv = tk.Canvas(dlg, bg=COL_PANEL, highlightthickness=0)
            vb = ttk.Scrollbar(dlg, orient="vertical", command=cv.yview)
            body = tk.Frame(cv, bg=COL_PANEL)
            wid = cv.create_window((0, 0), window=body, anchor="nw")
            body.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
            cv.bind("<Configure>", lambda e: cv.itemconfigure(wid, width=e.width))
            cv.configure(yscrollcommand=vb.set)
            cv.pack(side="left", fill="both", expand=True, padx=(12, 0))
            vb.pack(side="right", fill="y", padx=(0, 8))
            checks = []
            for r in all_rows:
                ent = r.get("entry") or {}
                var = tk.BooleanVar(value=(r.get("id") in g["schedule_ids"]))
                DarkCheck(body, f"{ent.get('ten', '?')}  —  {ent.get('gio_hen', '')}", var, bg=COL_PANEL,
                          box_size=14).pack(anchor="w", pady=2)
                checks.append((r.get("id"), var))
            if not checks:
                tk.Label(body, text="(Chưa có lịch nào - bấm '➕ Thêm Lịch Mới' trước.)", bg=COL_PANEL,
                         fg=COL_TEXT_MUTED).pack(anchor="w")

            def _all(v):
                for _i, var in checks:
                    var.set(v)

            def _ok():
                g["schedule_ids"] = [i for i, var in checks if var.get()]
                _save_groups()
                dlg.destroy()
                _refresh_group_combo(select_id=g["id"])
            bar.add(RoundedButton(bar, "☑ Tất cả", command=lambda: _all(True), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold")))
            bar.add(RoundedButton(bar, "☐ Bỏ chọn", command=lambda: _all(False), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold")))
            bar.add(RoundedButton(bar, "💾 Lưu", command=_ok, bg=COL_GREEN, container_bg=COL_PANEL,
                                  font=("Segoe UI", 9, "bold")))
            bar.add(RoundedButton(bar, "Đóng", command=dlg.destroy, bg=COL_RED, container_bg=COL_PANEL,
                                  font=("Segoe UI", 8, "bold")))

        def _add_visible_to_group():
            g = _current_group()
            if not g:
                messagebox.showinfo("Chưa chọn nhóm", "Hãy chọn 1 nhóm ở ô 'Nhóm lịch' trước.", parent=win)
                return
            added = 0
            for r in all_rows:
                try:
                    if r["frame"].winfo_manager() != "grid":
                        continue            # dòng đang bị ẩn do lọc
                except tk.TclError:
                    continue
                if r.get("id") and r["id"] not in g["schedule_ids"]:
                    g["schedule_ids"].append(r["id"])
                    added += 1
            _save_groups()
            _refresh_group_combo(select_id=g["id"])
            self._log("success", f"Đã thêm {added} lịch đang hiện vào nhóm '{g['ten']}'.")

        for _t, _cmd, _bg in (("➕ Tạo Nhóm", _new_group, COL_GREEN), ("✏ Đổi Tên", _rename_group, COL_GRAY_BTN),
                              ("🗑 Xoá Nhóm", _delete_group, COL_RED), ("🗂 Chọn Lịch", _edit_group_members, COL_PURPLE),
                              ("📥 Thêm lịch đang hiện", _add_visible_to_group, COL_BLUE)):
            RoundedButton(group_bar, _t, command=_cmd, bg=_bg, container_bg=COL_PANEL,
                          font=("Segoe UI", 8, "bold"), padx=8, pady=4).pack(side="left", padx=2)
        group_combo.bind("<<ComboboxSelected>>", lambda e: _apply_emu_filter())
        _refresh_group_combo_initial = lambda: group_combo.configure(values=[GROUP_ALL] + [_group_label(g) for g in sched_groups])
        _refresh_group_combo_initial()

        # all_rows: mỗi phần tử {"frame", "gan"} - "gan" là CHÍNH dict
        # gan_may_tk đang hiển thị của lịch đó (cùng object với bên trong
        # _add_row, luôn được cập nhật ngay khi bấm '🔗 Gán GL/TK', kể cả
        # CHƯA bấm 💾 lưu) - lọc dựa trên object này để phản ánh đúng lựa
        # chọn đang thấy trên màn hình, không chỉ dữ liệu đã lưu file.
        all_rows = []

        def _apply_emu_filter(*_args):
            # Hiện dòng khi KHỚP TẤT CẢ bộ lọc: Giả Lập, Nhóm lịch, Tài khoản và 'chỉ lịch đang bật'.
            # Có chọn cả Giả Lập lẫn Tài khoản -> tài khoản phải được gán TRÊN ĐÚNG giả lập đó.
            acc_pos = acc_filter_combo.current()
            sel_acc = account_items[acc_pos - 1][0] if 0 < acc_pos <= len(account_items) else None
            sel = filter_var.get()
            grp = _current_group()
            allowed = set(grp["schedule_ids"]) if grp else None
            sel_idx = None
            if not sel.startswith("Tất cả"):
                for idx, label in emulator_items:
                    if label == sel:
                        sel_idx = idx
                        break
            shown = 0
            for r in all_rows:
                ok_emu = sel.startswith("Tất cả") or (sel_idx is not None and str(sel_idx) in r["gan"])
                ok_grp = allowed is None or r.get("id") in allowed
                ok_acc = sel_acc is None or any(
                    sel_acc in ids for k, ids in r["gan"].items() if sel_idx is None or k == str(sel_idx))
                ok_on = not only_on[0] or bool(r["bat_var"].get())
                if ok_emu and ok_grp and ok_acc and ok_on:
                    r["frame"].grid()
                    shown += 1
                else:
                    r["frame"].grid_remove()
            filter_count_lbl.config(text=f"Đang hiện {shown}/{len(all_rows)} lịch")
        filter_combo.bind("<<ComboboxSelected>>", _apply_emu_filter)
        acc_filter_combo.bind("<<ComboboxSelected>>", _apply_emu_filter)

        # ----- Thanh nút dưới cùng (➕ Thêm Lịch Mới) - PACK TRƯỚC vùng cuộn
        # (side='bottom') để LUÔN CHIẾM SẴN chỗ, không bị khuất trên cửa sổ
        # nhỏ (xem giải thích trong _open_multi_select_dialog). -----
        bottom_bar = FlowBar(win, bg=COL_PANEL)
        bottom_bar.pack(side="bottom", fill="x", padx=14, pady=10)

        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        # dùng grid (thay vì pack như trước) cho các dòng lịch bên trong -
        # để ẨN/HIỆN (grid_remove()/grid()) khi lọc theo giả lập mà VẪN GIỮ
        # ĐÚNG THỨ TỰ đã sắp theo giờ hẹn (pack lại từ đầu sau khi ẩn 1 dòng
        # ở giữa sẽ làm mất thứ tự, grid thì không).
        inner.columnconfigure(0, weight=1)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=4)
        vbar.pack(side="right", fill="y", padx=(0, 6))

        _row_index = [0]  # dùng list để tăng được trong nested closure (Python 2-tương-thích, khỏi cần "nonlocal")

        def _add_row(entry):
            grid_row = _row_index[0]
            _row_index[0] += 1

            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.grid(row=grid_row, column=0, sticky="ew", pady=2)

            def _mk_cell(key):
                # Mỗi cột của dòng = 1 ô Frame cố định đúng col_width[key] px (giống ô tiêu đề cùng cột) nên
                # tiêu đề và nội dung luôn thẳng hàng; nội dung bên trong được cắt gọn nếu dài hơn ô.
                c = tk.Frame(row, bg=COL_PANEL_ALT, width=col_width[key], height=ROW_CELL_H)
                c.pack(side="left")
                c.pack_propagate(False)
                col_widgets[key].append(c)
                return c

            # ----- GỘP 1 DÒNG DUY NHẤT (trước đây 2 dòng: 1 dòng Bật/Tên/
            # Giờ/Lặp lại + 1 dòng nút Hoạt Động/Gán GL-TK/hành động) - để
            # xem được nhiều lịch hơn cùng lúc khi có vài chục lịch, đỡ phải
            # cuộn nhiều. "Chạy cuối" rút gọn còn dd/mm HH:MM (bỏ giây) và
            # nhãn chế độ (mode_lbl) rút gọn còn icon để đủ chỗ trên 1 dòng.
            bat_var = tk.BooleanVar(value=bool(entry.get("bat", True)))
            DarkCheck(_mk_cell("bat"), "", bat_var, bg=COL_PANEL_ALT, box_size=14).pack(side="left", padx=(6, 2), pady=4)

            ten_var = tk.StringVar(value=entry.get("ten", ""))
            ten_entry = tk.Entry(_mk_cell("ten"), textvariable=ten_var, width=1, bg=COL_PANEL, fg=COL_TEXT,
                                  insertbackground=COL_TEXT, relief="flat")
            ten_entry.pack(side="left", fill="x", expand=True, padx=2, pady=4)

            gio_var = tk.StringVar(value=entry.get("gio_hen", "07:00"))
            gio_entry = tk.Entry(_mk_cell("gio"), textvariable=gio_var, width=1, bg=COL_PANEL, fg=COL_TEXT,
                                  insertbackground=COL_TEXT, relief="flat")
            gio_entry.pack(side="left", fill="x", expand=True, padx=2, pady=4)

            interval_var = tk.StringVar(value=scheduler.interval_text(entry))
            interval_entry = tk.Entry(_mk_cell("interval"), textvariable=interval_var, width=1, bg=COL_PANEL,
                                       fg=COL_TEXT, insertbackground=COL_TEXT, relief="flat")
            interval_entry.pack(side="left", fill="x", expand=True, padx=2, pady=4)

            # 'Chu kỳ xoay tài khoản' RIÊNG của lịch này - 00:00 (mặc định)
            # = TẮT, giữ hành vi CŨ (chạy hết cả danh sách tài khoản ngay
            # trong 1 lượt trigger). Đặt vd 24:00 = mỗi lượt trigger CHỈ
            # chạy 1 tài khoản, và chỉ CHUYỂN sang tài khoản kế tiếp sau khi
            # đã đủ 24 giờ kể từ lần đổi gần nhất (xem scheduler.resolve_
            # rotation_accounts). Chỉ áp dụng cho '⏰ Hẹn Giờ' - không áp
            # dụng cho nút '▶ Chạy Ngay' / '👥 Xoay Vòng Tài Khoản' thủ công.
            xoay_tk_var = tk.StringVar(value=scheduler.hours_to_hhmm(entry.get("chu_ky_xoay_tk_gio", 0)))
            xoay_tk_entry = tk.Entry(_mk_cell("xoay_tk"), textvariable=xoay_tk_var, width=1, bg=COL_PANEL,
                                      fg=COL_TEXT, insertbackground=COL_TEXT, relief="flat")
            xoay_tk_entry.pack(side="left", fill="x", expand=True, padx=2, pady=4)

            def _fmt_last_run(txt):
                if not txt:
                    return "chưa chạy"
                try:
                    return datetime.fromisoformat(txt).strftime("%d/%m %H:%M")
                except Exception:
                    return txt
            last_run_lbl = tk.Label(_mk_cell("last_run"), text=f"🕐{_fmt_last_run(entry.get('lan_chay_luc'))}",
                                     bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), anchor="w", width=1)
            last_run_lbl.pack(side="left", fill="x", expand=True, padx=(4, 2), pady=4)

            # 'Chạy kế tiếp' - mốc SẮP TỚI (không phải mốc đã qua như
            # last_run_lbl) - quan trọng hơn khi 1 lịch có NHIỀU mốc/ngày
            # (vd 7h-9h-14h): giúp biết NGAY mốc nào sắp chạy tiếp theo mà
            # không phải tự nhẩm tính từ chuỗi 'Giờ hẹn'. Tự cập nhật lại
            # mỗi khi bấm 💾/▶ (xem _save_row/_run_now).
            def _next_due_text():
                try:
                    nxt = scheduler.next_due_time(entry, datetime.now())
                    return f"⏭{nxt.strftime('%d/%m %H:%M')}"
                except Exception:
                    return "⏭?"
            next_run_lbl = tk.Label(_mk_cell("next_run"), text=_next_due_text(), bg=COL_PANEL_ALT,
                                     fg=COL_TEAL, font=("Segoe UI", 8), anchor="w", width=1)
            next_run_lbl.pack(side="left", fill="x", expand=True, padx=(4, 2), pady=4)

            chosen_activities = list(entry.get("hoat_dong_ids", []))
            # Hành Động Cuối RIÊNG của lịch này - độc lập hẳn với Hành Động
            # Cuối GỘP theo giả lập (xem _apply_post_run_options_for_schedule
            # ở trên) - để trống thì lượt chạy của lịch này rơi về dùng
            # Hành Động Cuối chung của giả lập như trước.
            chosen_final_ids = list(entry.get("hanh_dong_cuoi_ids", []))
            # Hành Động Cuối RIÊNG TỪNG GIẢ LẬP {str(index): [id, ...]} - giả lập nào
            # có danh sách riêng thì dùng nó, còn lại dùng chosen_final_ids (chung).
            final_theo_gia_lap = {str(k): list(v) for k, v in (entry.get("hanh_dong_cuoi_theo_gia_lap") or {}).items()
                                  if isinstance(v, list) and v}
            # Biến RIÊNG của lịch này {tên biến: giá trị} - được ƯU TIÊN DÙNG
            # TRƯỚC giá trị cùng tên ở "🧩 Quản Lý Biến" khi lịch chạy (xem
            # _get_schedule_preset_vars). Rỗng = không đặt gì riêng.
            bien_cai_dat = dict(scheduler.get_schedule_vars(entry))
            # Biến RIÊNG TỪNG GIẢ LẬP {str(index): {biến: số}} - đặt ở bảng
            # "🛍 Cài Đặt Shop Theo Giả Lập" trong hộp thoại 🧩; đè lên biến chung
            # của lịch cho đúng giả lập đó (xem scheduler.get_emulator_vars).
            bien_theo_gia_lap = {str(k): dict(v) for k, v in (entry.get("bien_theo_gia_lap") or {}).items()
                                 if isinstance(v, dict)}
            # gan_may_tk: {str(emulator_index): [tai_khoan_id, ...]} - giả lập
            # nào KHÔNG có mặt trong dict này = KHÔNG áp dụng lịch. Danh sách
            # tài khoản rỗng cho 1 giả lập = chạy thẳng (không đổi tài khoản).
            gan_may_tk = {str(k): list(v) for k, v in (entry.get("gan_may_tk") or {}).items()}
            row_record = {"frame": row, "gan": gan_may_tk, "bat_var": bat_var, "id": entry.get("id"), "entry": entry}
            all_rows.append(row_record)

            def _gan_count_text():
                # Hiện THẲNG số hiệu giả lập (vd "#3,#5") thay vì chỉ đếm
                # số lượng - nhìn là biết NGAY dòng lịch này chạy trên giả
                # lập nào mà không cần bấm mở popup. Quá 3 giả lập thì mới
                # rút gọn lại thành số lượng cho đỡ dài dòng (rê chuột xem
                # tooltip _gan_detail_text để có danh sách đầy đủ + tên tài
                # khoản xoay vòng của TỪNG giả lập).
                idx_list = list(gan_may_tk.keys())
                if not idx_list:
                    return "🔗 (chưa gán)"
                if len(idx_list) <= 3:
                    return "🔗 " + ",".join(f"#{i}" for i in idx_list)
                n_tk = sum(1 for v in gan_may_tk.values() if v)
                return f"🔗 {len(idx_list)}GL/{n_tk}TK"

            def _gan_detail_text():
                """Nội dung tooltip khi rê chuột vào nút '🔗' - liệt kê ĐÚNG
                TÊN từng giả lập đã gán + tài khoản xoay vòng trên giả lập
                đó (hoặc 'chạy thẳng' nếu để trống Tài khoản).

                Nếu lịch này có đặt "Chu kỳ xoay tài khoản" (chu_ky_xoay_tk_gio
                > 0, xem scheduler.resolve_rotation_accounts) thì mỗi lượt
                trigger CHỈ chạy ĐÚNG 1 tài khoản đang tới lượt (không chạy
                hết cả danh sách) - trạng thái NÀY (đang ở tài khoản nào +
                lần đổi gần nhất) được LƯU LẠI trong file lịch
                (tk_xoay_trang_thai), nên tắt/mở lại app KHÔNG bị mất, lần
                trigger kế tiếp vẫn nhớ để chạy tiếp đúng chỗ - không phải
                lúc nào cũng quay lại tài khoản đầu danh sách. Tooltip dưới
                đây đọc TRỰC TIẾP trạng thái đã lưu đó để hiện thêm dòng
                "→ đang chạy đến TK: <tên> (còn ...)" cho từng giả lập có
                bật xoay theo chu kỳ."""
                if not gan_may_tk:
                    return "⚠ Chưa gán Giả Lập nào - bấm '🔗 Gán GL/TK' để chọn."
                chu_ky = float(entry.get("chu_ky_xoay_tk_gio", 0) or 0)
                trang_thai_all = entry.get("tk_xoay_trang_thai") or {}
                lines = []
                for idx_str, tk_ids in gan_may_tk.items():
                    emu_lbl = emu_label_by_idx.get(idx_str, f"Giả lập #{idx_str}")
                    if not tk_ids:
                        lines.append(f"{emu_lbl}\n    → chạy thẳng (không đổi TK)")
                        continue
                    names = ", ".join(acc_label_by_id.get(t, t) for t in tk_ids)
                    lines.append(f"{emu_lbl}\n    → xoay vòng TK: {names}")
                    # chu_ky <= 0 hoặc chỉ có 1 TK -> KHÔNG áp dụng cơ chế
                    # "1 lượt = 1 TK" (chạy hết cả danh sách mỗi lượt trigger
                    # như cũ) nên không có "đang chạy đến TK nào" để hiện.
                    if chu_ky > 0 and len(tk_ids) > 1:
                        st = trang_thai_all.get(idx_str) or {}
                        idx_dang_chay = st.get("idx", 0)
                        if not isinstance(idx_dang_chay, int) or not (0 <= idx_dang_chay < len(tk_ids)):
                            idx_dang_chay = 0
                        ten_dang_chay = acc_label_by_id.get(tk_ids[idx_dang_chay], tk_ids[idx_dang_chay])
                        luc_doi_raw = st.get("luc")
                        con_lai_txt = ""
                        if luc_doi_raw:
                            try:
                                last_dt = datetime.fromisoformat(luc_doi_raw)
                                con_lai_giay = chu_ky * 3600 - (datetime.now() - last_dt).total_seconds()
                                if con_lai_giay > 0:
                                    con_lai_txt = f" (còn {scheduler.hours_to_hhmm(con_lai_giay / 3600)} nữa mới đổi)"
                                else:
                                    con_lai_txt = " (đã đủ giờ - lượt chạy TIẾP THEO sẽ đổi sang TK kế)"
                            except Exception:
                                con_lai_txt = ""
                        else:
                            con_lai_txt = " (chưa chạy lượt nào)"
                        lines.append(f"    ⏳ đang chạy đến TK: {ten_dang_chay}{con_lai_txt}")
                return "\n".join(lines)

            def _act_detail_text():
                """Nội dung tooltip khi rê chuột vào nút '🎯' - liệt kê ĐÚNG
                TÊN + THỨ TỰ các Hoạt Động/thao tác hệ thống đã chọn."""
                if not chosen_activities:
                    return "(Chưa chọn Hoạt Động nào - bấm '🎯' để chọn)"
                return "\n".join(f"{i + 1}. {activity_label_by_id.get(aid, aid)}"
                                  for i, aid in enumerate(chosen_activities))

            gan_cell = _mk_cell("gan")     # ô chứa các nút 🎯 / 🔗 / 🏁 / 🧩 + ⏱ + biểu tượng chế độ
            btn_act = RoundedButton(gan_cell, f"🎯{len(chosen_activities)}", bg=COL_BLUE,
                                     container_bg=COL_PANEL_ALT, font=("Segoe UI", 8, "bold"), padx=6, pady=3)
            btn_act.pack(side="left", padx=2, pady=(0, 0))
            Tooltip(btn_act, _act_detail_text)

            btn_gan = RoundedButton(gan_cell, _gan_count_text(), bg=COL_PURPLE,
                                     container_bg=COL_PANEL_ALT, font=("Segoe UI", 8, "bold"), padx=6, pady=3)
            btn_gan.pack(side="left", padx=2, pady=(0, 0))
            Tooltip(btn_gan, _gan_detail_text)

            def _final_detail_text():
                """Nội dung tooltip khi rê chuột vào nút '🏁' - liệt kê ĐÚNG
                TÊN + THỨ TỰ các bước Hành Động Cuối RIÊNG của lịch này
                (rỗng = đang dùng Hành Động Cuối GỘP theo giả lập)."""
                if not chosen_final_ids and not final_theo_gia_lap:
                    return "(Chưa soạn riêng - đang dùng Hành Động Cuối GỘP theo giả lập, bấm '🏁' để soạn riêng)"
                lines = []
                if chosen_final_ids:
                    lines.append("Chung (giả lập không có riêng):")
                    lines += [f"  {i + 1}. {activity_label_by_id.get(aid, aid)}" for i, aid in enumerate(chosen_final_ids)]
                for e_idx, ids in final_theo_gia_lap.items():
                    lines.append(f"Giả lập {emu_label_by_idx.get(e_idx, '#' + e_idx)} (riêng):")
                    lines += [f"  {i + 1}. {activity_label_by_id.get(aid, aid)}" for i, aid in enumerate(ids)]
                return "\n".join(lines)

            def _final_btn_text():
                base = f"🏁{len(chosen_final_ids)}" if chosen_final_ids else "🏁(chung)"
                n_emu = sum(1 for v in final_theo_gia_lap.values() if v)
                return base + (f"+{n_emu}GL" if n_emu else "")

            btn_final = RoundedButton(gan_cell, _final_btn_text(),
                                       bg=COL_GREEN if (chosen_final_ids or final_theo_gia_lap) else COL_PANEL,
                                       container_bg=COL_PANEL_ALT, font=("Segoe UI", 8, "bold"), padx=6, pady=3)
            btn_final.pack(side="left", padx=2, pady=(0, 0))
            Tooltip(btn_final, _final_detail_text)

            def _bien_detail_text():
                """Tooltip nút '🧩' - liệt kê biến RIÊNG của lịch này."""
                if not bien_cai_dat and not any(bien_theo_gia_lap.values()):
                    return ("(Chưa đặt biến riêng - lịch dùng giá trị ở 'Quản Lý Biến'. Bấm '🧩' để đặt "
                            "biến riêng cho lịch này, sẽ được ƯU TIÊN DÙNG TRƯỚC)")
                txt = "Biến riêng của lịch (ưu tiên dùng trước):\n" + \
                      "\n".join(f"• {k} = {v}" for k, v in bien_cai_dat.items())
                for e_idx, e_vars in bien_theo_gia_lap.items():
                    if e_vars:
                        txt += f"\n🛍 Giả lập #{e_idx}: " + ", ".join(f"{k}={v}" for k, v in e_vars.items())
                return txt

            def _bien_btn_text():
                n_emu = sum(1 for v in bien_theo_gia_lap.values() if v)
                return f"🧩{len(bien_cai_dat)}" + (f"+🛍{n_emu}" if n_emu else "")

            btn_bien = RoundedButton(gan_cell, _bien_btn_text(), bg=COL_ORANGE,
                                      container_bg=COL_PANEL_ALT, font=("Segoe UI", 8, "bold"), padx=6, pady=3)
            btn_bien.pack(side="left", padx=2, pady=(0, 0))
            Tooltip(btn_bien, _bien_detail_text)

            # ⏱ "Tính từ lúc chạy thật" (entry['tinh_tu_luc_chay']): TẮT (mặc định) = lưới giờ CỐ ĐỊNH
            # theo Giờ hẹn (vd 3:30 lặp mỗi 4h -> luôn 3:30, 7:30, 11:30... dù lượt trước chạy trễ);
            # BẬT = sau lần chạy thật đầu tiên, mốc kế = lúc lịch THỰC SỰ bắt đầu chạy + Lặp lại
            # (vd tới 4:00 mới chạy được vì giả lập bận -> lần sau 8:00). Xem scheduler._chain_due_time.
            chain_var = tk.BooleanVar(value=bool(entry.get("tinh_tu_luc_chay")))
            chain_chk = DarkCheck(gan_cell, "⏱", chain_var, bg=COL_PANEL_ALT, font=("Segoe UI", 8, "bold"),
                                   box_size=14)
            chain_chk.pack(side="left", padx=(4, 0), pady=4)
            Tooltip(chain_chk, lambda: (
                "⏱ Tính từ LÚC CHẠY THẬT\n"
                "• Tắt (mặc định): mốc chạy cố định theo Giờ hẹn + Lặp lại (vd 03:30 lặp 4h -> 03:30, 07:30, "
                "11:30... dù lượt trước chạy trễ).\n"
                "• Bật: lượt đầu vẫn theo Giờ hẹn; sau khi lịch THỰC SỰ bắt đầu chạy (kể cả phải xếp hàng chờ "
                "nên trễ), mốc kế tiếp = lúc bắt đầu chạy thật đó + Lặp lại (vd tới 04:00 mới chạy -> lần sau "
                "08:00).\n"
                "• Chỉ dùng được với 1 Giờ hẹn (không nhiều mốc/ngày). Nhiều giả lập: tính từ giả lập "
                "bắt đầu chạy SAU CÙNG."))

            mode_lbl = tk.Label(gan_cell, text="", bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED, font=("Segoe UI", 9))
            mode_lbl.pack(side="left", padx=(4, 2), pady=4)
            Tooltip(mode_lbl, lambda: {"⚠": "⚠ Chưa gán Giả Lập nào cho lịch này",
                                        "🔁": "🔁 Có xoay vòng tài khoản (Đăng Xuất - Đăng Nhập)",
                                        "➡": "➡ Chạy thẳng, không đổi tài khoản"}.get(mode_lbl.cget("text"), ""))

            def _refresh_mode_label():
                if not gan_may_tk:
                    mode_lbl.config(text="⚠")
                elif any(gan_may_tk.values()):
                    mode_lbl.config(text="🔁")
                else:
                    mode_lbl.config(text="➡")
            _refresh_mode_label()

            # ----- CỘT MỚI: hiện thẳng TÊN Hoạt Động/Giả Lập/Tài khoản khi
            # lịch này chỉ chọn ĐÚNG 1 cái (đỡ phải rê chuột/bấm mở popup
            # mới biết là cái nào) - còn chọn NHIỀU thì vẫn hiện SỐ LƯỢNG
            # như cột 🎯/🔗 cũ (giữ nguyên, không đổi) để khỏi dài dòng. -----
            def _smart_summary_full_text():
                if len(chosen_activities) == 1:
                    act_txt = activity_label_by_id.get(chosen_activities[0], chosen_activities[0])
                elif len(chosen_activities) > 1:
                    act_txt = f"{len(chosen_activities)} Hoạt Động"
                else:
                    act_txt = "(chưa chọn HĐ)"
                idx_list = list(gan_may_tk.keys())
                if len(idx_list) == 1:
                    gl_txt = emu_label_by_idx.get(idx_list[0], f"Giả lập #{idx_list[0]}")
                elif len(idx_list) > 1:
                    gl_txt = f"{len(idx_list)} giả lập"
                else:
                    gl_txt = "(chưa gán GL)"
                # Tài khoản: gộp CHUNG tất cả giả lập (loại trùng, giữ thứ
                # tự) - chỉ 1 tài khoản DUY NHẤT trên toàn lịch (dù 1 hay
                # nhiều giả lập) mới hiện tên, nhiều hơn thì hiện số lượng.
                uniq_tk = list(dict.fromkeys(t for v in gan_may_tk.values() for t in v))
                if len(uniq_tk) == 1:
                    tk_txt = acc_label_by_id.get(uniq_tk[0], uniq_tk[0])
                elif len(uniq_tk) > 1:
                    tk_txt = f"{len(uniq_tk)} tài khoản"
                else:
                    tk_txt = "chạy thẳng (không đổi TK)"
                return f"🎯 {act_txt}\n🔗 {gl_txt}\n👤 {tk_txt}"

            def _smart_summary_line():
                # Bản RÚT GỌN 1 DÒNG cho vừa dòng lịch - rê chuột vào để
                # xem đủ 3 dòng (Hoạt Động/Giả Lập/Tài khoản) không bị cắt.
                line = "   ".join(_smart_summary_full_text().split("\n"))
                return line if len(line) <= 46 else line[:45] + "…"

            def _refresh_smart_summary():
                smart_lbl.config(text=_smart_summary_line())

            smart_lbl = tk.Label(_mk_cell("smart"), text="", bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 8),
                                  anchor="w", width=1)
            smart_lbl.pack(side="left", fill="x", expand=True, padx=(6, 4), pady=4)
            Tooltip(smart_lbl, _smart_summary_full_text)
            _refresh_smart_summary()

            def _pick_activities():
                def _on_save(chosen):
                    chosen_activities[:] = chosen
                    btn_act.set_text(f"🎯{len(chosen_activities)}")
                    _refresh_smart_summary()
                self._open_multi_select_dialog(win, "Chọn Hoạt Động cho lịch này",
                                                activity_items, list(chosen_activities), _on_save,
                                                group_of=activity_group_of, allow_duplicates=True,
                                                system_actions=system_actions, extra_labels=sys_extra_labels,
                                                button_mode=True, geo_key=wg.PICK_ACTIVITIES)
            btn_act.command = _pick_activities

            def _pick_final_actions():
                accounts_full = account_manager.load_accounts()

                def _edit_common():
                    def _on_save(chosen):
                        chosen_final_ids[:] = chosen
                        btn_final.set_text(_final_btn_text())
                    self._open_steps_editor(
                        f"Hành Động Cuối CHUNG của lịch '{entry.get('ten', '')}' (áp cho giả lập chưa soạn riêng; "
                        f"để trống = dùng Hành Động Cuối GỘP theo giả lập)",
                        chosen_final_ids, accounts_full, activity_items, activity_group_of, _on_save)

                def _edit_emu(e_idx):
                    def _on_save(chosen):
                        if chosen:
                            final_theo_gia_lap[e_idx] = list(chosen)
                        else:
                            final_theo_gia_lap.pop(e_idx, None)
                        btn_final.set_text(_final_btn_text())
                    self._open_steps_editor(
                        f"Hành Động Cuối RIÊNG giả lập {emu_label_by_idx.get(e_idx, '#' + e_idx)} - lịch "
                        f"'{entry.get('ten', '')}' (để trống = dùng Hành Động Cuối chung của lịch)",
                        list(final_theo_gia_lap.get(e_idx, [])), accounts_full, activity_items,
                        activity_group_of, _on_save)

                emu_keys = list(gan_may_tk.keys())
                if not emu_keys:
                    _edit_common()      # chưa gán giả lập nào -> chỉ có Hành Động Cuối chung
                    return
                dlg = ThemedToplevel(win)
                dlg.title("Hành Động Cuối - chọn đối tượng")
                _bind_esc_close(dlg)
                dlg.transient(win)
                dlg.configure(bg=COL_PANEL)
                tk.Label(dlg, text="Soạn Hành Động Cuối cho:", bg=COL_PANEL, fg=COL_TEXT,
                         font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 4))

                def _open_and_close(fn, *a):
                    dlg.destroy()
                    fn(*a)
                tk.Button(dlg, text=f"Chung (giả lập chưa soạn riêng) - {len(chosen_final_ids)} bước",
                          command=lambda: _open_and_close(_edit_common), anchor="w").pack(fill="x", padx=12, pady=2)
                for k in emu_keys:
                    n = len(final_theo_gia_lap.get(k, []))
                    tk.Button(dlg, text=f"Riêng giả lập {emu_label_by_idx.get(k, '#' + k)} - "
                                        + (f"{n} bước" if n else "(dùng chung)"),
                              command=lambda kk=k: _open_and_close(_edit_emu, kk), anchor="w").pack(fill="x", padx=12, pady=2)
                tk.Button(dlg, text="Đóng", command=dlg.destroy).pack(pady=(6, 10))
                wg.center_on_parent(dlg)
            btn_final.command = _pick_final_actions

            def _pick_bien():
                def _on_save(new_vars):
                    bien_cai_dat.clear()
                    bien_cai_dat.update(new_vars)
                    btn_bien.set_text(_bien_btn_text())

                def _on_save_emu(new_map):
                    bien_theo_gia_lap.clear()
                    bien_theo_gia_lap.update(new_map)
                    btn_bien.set_text(_bien_btn_text())
                # Giả lập ĐANG gán cho lịch (bảng Shop theo giả lập chỉ hiện các giả lập này).
                emus_of_row = [(str(k), emu_label_by_idx.get(str(k), f"#{k}")) for k in gan_may_tk.keys()]
                self._open_schedule_vars_dialog(
                    win, f"Biến riêng của lịch '{entry.get('ten', '')}'", dict(bien_cai_dat), _on_save,
                    get_activity_ids=lambda: list(chosen_activities) + list(chosen_final_ids)
                    + [i for v in final_theo_gia_lap.values() for i in v],
                    emulators=emus_of_row, per_emu_vars=dict(bien_theo_gia_lap), on_save_emu=_on_save_emu)
            btn_bien.command = _pick_bien

            def _pick_gan():
                # Chuyển key int cho dialog (emulator_items dùng index kiểu int).
                current = {int(k): v for k, v in gan_may_tk.items()}

                def _on_save(result):
                    gan_may_tk.clear()
                    gan_may_tk.update({str(k): v for k, v in result.items()})
                    btn_gan.set_text(_gan_count_text())
                    _refresh_mode_label()
                    _refresh_smart_summary()
                    # Cập nhật ngay thanh lọc (nếu đang lọc theo 1 giả lập cụ
                    # thể) để phản ánh đúng lựa chọn vừa đổi, không cần đóng
                    # mở lại cửa sổ mới thấy.
                    _apply_emu_filter()
                # Lịch KHÁC đã có tài khoản (lấy đúng bộ đang hiện trong cửa sổ, kể cả dòng đang bị lọc ẩn).
                sources, used = [], set()
                for rec in all_rows:
                    if rec is row_record or not any(rec["gan"].values()):
                        continue
                    other = rec["entry"]
                    base = f"{other.get('ten') or 'Lịch không tên'} ({other.get('gio_hen', '')})"
                    label, n = base, 2
                    while label in used:
                        label, n = f"{base} [{n}]", n + 1
                    used.add(label)
                    sources.append((label, {k: list(v) for k, v in rec["gan"].items()}))
                self._open_gan_may_tk_dialog(
                    win, f"Gán Giả Lập ↔ Tài Khoản cho lịch '{entry.get('ten', '')}'",
                    emulator_items, account_items, account_group_of, current, _on_save,
                    allow_toggle_emulator=True, show_assign_groups=True, copy_sources=sources,
                    intro_text="Tick chọn (các) giả lập áp dụng cho lịch này, rồi bấm '👤 Chọn TK' của từng giả "
                               "lập để chọn tài khoản xoay vòng trên đúng giả lập đó (để trống = chạy thẳng, "
                               "không đổi tài khoản). Có thể LƯU bộ chọn hiện tại thành 'Nhóm' để áp dụng lại 1 phát "
                               "(Nhóm dùng chung với bảng '▶ Chạy', ⚡ Log Nhanh và 👥 Quản Lý Tài Khoản).")
            btn_gan.command = _pick_gan

            def _save_row(silent=False):
                # Nhớ giá trị TRƯỚC khi sửa để biết lần lưu này có đổi giờ hẹn /
                # chu kỳ lặp / bật lại lịch hay không (xem đoạn mark_triggered
                # bên dưới - tránh lịch tự chạy ngay sau khi bấm 💾).
                _old_bat = bool(entry.get("bat", True))
                _old_gio = entry.get("gio_hen")
                _old_interval = entry.get("interval_hours")
                _old_once = scheduler.is_one_shot(entry)
                _old_chain = bool(entry.get("tinh_tu_luc_chay"))
                entry["bat"] = bool(bat_var.get())
                entry["ten"] = ten_var.get().strip() or "Lịch không tên"
                gio_text = gio_var.get().strip() or "07:00"
                try:
                    entry["gio_hen"] = scheduler.hhmm_multi_to_stored(gio_text)
                except ValueError as ve:
                    messagebox.showerror("Giờ hẹn không hợp lệ",
                                          f"{ve}\n\nNhập theo dạng HH:MM, vd 07:00 hoặc 22:30. Muốn nhiều mốc/ngày "
                                          f"thì cách nhau dấu phẩy, vd '07:00, 09:00, 14:00'.", parent=win)
                    return False
                gio_var.set(entry["gio_hen"])
                if chain_var.get() and len(scheduler.parse_gio_hen_list(entry["gio_hen"])) > 1:
                    messagebox.showerror("Không dùng được '⏱ tính từ lúc chạy thật'",
                                          "Chế độ '⏱ tính từ lúc chạy thật' chỉ dùng được với 1 Giờ hẹn (không phải "
                                          "nhiều mốc/ngày). Hãy chỉ để 1 giờ trong ô Giờ hẹn, hoặc bỏ tick ⏱.",
                                          parent=win)
                    return False
                try:
                    if not (interval_var.get() or "").strip():
                        raise ValueError("trống")
                    _h = scheduler.hhmm_to_hours_allow_zero(interval_var.get())
                except Exception:
                    messagebox.showerror("Giờ lặp lại không hợp lệ",
                                          f"'{interval_var.get()}' không đúng định dạng hh:mm. Nhập vd 24:00 "
                                          f"(hằng ngày), 04:00 (mỗi 4 tiếng), 00:30 (mỗi 30 phút để test), "
                                          f"hoặc 00:00 (chạy ĐÚNG 1 LẦN rồi tự xoá lịch).",
                                          parent=win)
                    return False
                if _h <= 0:
                    # 00:00 = chạy 1 lần rồi xoá: interval_hours giữ 24 chỉ để tính lưới giờ lần chạy đầu.
                    entry["chay_mot_lan"] = True
                    entry["interval_hours"] = 24
                else:
                    entry.pop("chay_mot_lan", None)
                    entry["interval_hours"] = _h
                try:
                    entry["chu_ky_xoay_tk_gio"] = scheduler.hhmm_to_hours_allow_zero(xoay_tk_var.get())
                except Exception:
                    messagebox.showerror("Chu kỳ xoay tài khoản không hợp lệ",
                                          f"'{xoay_tk_var.get()}' không đúng định dạng hh:mm. Để 00:00 = TẮT "
                                          f"(chạy hết cả danh sách tài khoản trong 1 lượt như trước), hoặc vd "
                                          f"24:00 = mỗi lượt chỉ chạy 1 tài khoản, đổi tài khoản kế tiếp sau mỗi "
                                          f"24 giờ.",
                                          parent=win)
                    return False
                entry["hoat_dong_ids"] = list(chosen_activities)
                entry["hanh_dong_cuoi_ids"] = list(chosen_final_ids)
                # chỉ giữ giả lập còn được gán cho lịch
                entry["hanh_dong_cuoi_theo_gia_lap"] = {k: list(v) for k, v in final_theo_gia_lap.items()
                                                        if v and k in gan_may_tk}
                entry["bien_cai_dat"] = dict(bien_cai_dat)
                entry["bien_theo_gia_lap"] = {k: dict(v) for k, v in bien_theo_gia_lap.items() if v}
                entry["gan_may_tk"] = dict(gan_may_tk)
                if chain_var.get():
                    entry["tinh_tu_luc_chay"] = True
                else:
                    entry.pop("tinh_tu_luc_chay", None)
                # LỖI CŨ: đổi Giờ hẹn / Lặp lại (hoặc tick Bật lại lịch đã tắt
                # lâu) rồi bấm 💾 mà KHÔNG cập nhật lan_chay_luc -> lưới giờ mới
                # có mốc đã qua NHƯNG mới hơn lan_chay_luc -> is_due() = True ->
                # _check_schedules (20s/lần) tự chạy lịch ngay sau khi lưu (và
                # nếu tắt app trước đó thì mở lại cũng bị coi là 'bỏ lỡ'/tự
                # chạy). Giống _add_new(): khi người dùng vừa ĐỔI lịch, coi các
                # mốc đã qua là 'đã xử lý' (lan_chay_luc = bây giờ) - lịch chỉ
                # chạy ở mốc lưới TIẾP THEO. Chỉ đổi nội dung (Hoạt Động, Gán
                # GL/TK, biến...) thì KHÔNG đụng lan_chay_luc như cũ.
                _timing_changed = (
                    entry.get("gio_hen") != _old_gio
                    or entry.get("interval_hours") != _old_interval
                    or scheduler.is_one_shot(entry) != _old_once
                    or (entry["bat"] and not _old_bat)
                    or bool(entry.get("tinh_tu_luc_chay")) != _old_chain
                )
                if _timing_changed:
                    # Đổi giờ hẹn/chu kỳ/bật lại: neo lưới giờ về HÔM NAY (chạy đúng giờ hẹn mới, chu kỳ không cần
                    # chia hết 24h) và bỏ mốc 'chạy thật' cũ để chế độ ⏱ không đè mất giờ hẹn vừa đặt.
                    scheduler.set_anchor_today(entry)
                    entry.pop("lan_chay_that_luc", None)
                    scheduler.mark_triggered(entry)
                    last_run_lbl.config(text=f"🕐{_fmt_last_run(entry.get('lan_chay_luc'))}")
                self.schedules = scheduler.upsert_schedule(self.schedules, entry)
                scheduler.save_schedules(self.schedules)
                next_run_lbl.config(text=_next_due_text())
                _refresh_next_overall()
                _apply_emu_filter()      # vừa tắt/đổi gán tài khoản -> áp lại bộ lọc
                trang_thai = "🟢 ĐANG BẬT - sẽ tự chạy đúng giờ" if entry["bat"] else "🔴 ĐANG TẮT - sẽ KHÔNG tự chạy cho tới khi bạn tick lại 'Bật'"
                if not silent:
                    che_do = "có xoay vòng tài khoản" if any(gan_may_tk.values()) else "chạy thẳng giả lập"
                    self._log("success", f"Đã lưu lịch '{entry['ten']}' ({scheduler.describe(entry)}, "
                                          f"{len(chosen_activities)} hoạt động, {len(gan_may_tk)} giả lập, chế độ "
                                          f"{che_do}) - {trang_thai}.")
                    messagebox.showinfo("Đã lưu", f"Đã lưu lịch '{entry['ten']}'.\n\n{trang_thai}.", parent=win)
                return True
            row_record["save"] = _save_row

            def _delete_row():
                if not messagebox.askyesno("Xác nhận", f"Xoá lịch '{entry.get('ten', '')}' này?", parent=win):
                    return
                self.schedules = scheduler.remove_schedule(self.schedules, entry.get("id"))
                scheduler.save_schedules(self.schedules)
                row.destroy()
                all_rows[:] = [r for r in all_rows if r["frame"] is not row]
                _forget_schedule_in_groups(entry.get("id"))   # gỡ khỏi mọi nhóm lịch
                _apply_emu_filter()
                self._log("warn", f"Đã xoá lịch '{entry.get('ten', '')}'.")
                _refresh_next_overall()

            def _run_now():
                if not _save_row(silent=True):
                    return
                if not entry.get("hoat_dong_ids"):
                    messagebox.showwarning("Thiếu Hoạt Động",
                                            "Lịch này chưa chọn Hoạt Động nào - bấm '🎯 HĐ' để chọn trước.",
                                            parent=win)
                    return
                if not entry.get("gan_may_tk"):
                    messagebox.showwarning("Chưa gán Giả Lập",
                                            "Lịch này chưa gán Giả Lập nào - bấm '🔗 Gán GL/TK' để chọn ít nhất 1 "
                                            "giả lập trước (có thể để trống Tài khoản của giả lập đó nếu chỉ "
                                            "muốn chạy thẳng, không đổi tài khoản).",
                                            parent=win)
                    return
                if not entry.get("bat", True):
                    # "Chạy Ngay" vẫn cho chạy thử dù lịch đang TẮT (không tick
                    # 'Bật') - nhưng phải cảnh báo rõ, nếu không người dùng dễ
                    # hiểu nhầm là lịch "vẫn hoạt động bình thường, tự chạy
                    # được" trong khi thực ra _check_schedules() sẽ bỏ qua nó
                    # hoàn toàn (không ghi log gì cả) cho tới khi tick lại Bật.
                    messagebox.showwarning(
                        "Lịch đang TẮT",
                        f"Lịch '{entry.get('ten', '')}' đang ở trạng thái TẮT (cột 'Bật' chưa tick) - "
                        f"nó sẽ KHÔNG tự chạy khi đến giờ hẹn. Lượt chạy thử này vẫn tiếp tục vì bạn bấm "
                        f"'Chạy Ngay' thủ công. Hãy tick 'Bật' rồi bấm 💾 nếu muốn lịch tự chạy sau này.",
                        parent=win)
                scheduler.mark_triggered(entry)
                scheduler.save_schedules(self.schedules)
                last_run_lbl.config(text=f"🕐{_fmt_last_run(entry.get('lan_chay_luc'))}")
                next_run_lbl.config(text=_next_due_text())
                _refresh_next_overall()
                self._log("info", f"▶ Chạy ngay lịch '{entry.get('ten', '')}' theo yêu cầu thủ công.")
                self._trigger_schedule(entry)

            def _clone_row():
                # Lưu dòng gốc trước để bản sao giống đúng những gì đang thấy trên màn hình.
                if not _save_row(silent=True):
                    return
                now = datetime.now()
                clone = copy.deepcopy(entry)
                clone.update({
                    "id": scheduler.new_schedule_id(),
                    "ten": f"{entry.get('ten', '')} (bản sao)",
                    "bat": False,      # TẮT sẵn để không chạy trùng với lịch gốc trước khi kịp sửa
                    "moc_neo": now.strftime("%Y-%m-%d"),
                    "lan_chay_ngay": now.strftime("%Y-%m-%d"),
                    "lan_chay_luc": now.isoformat(timespec="seconds"),
                })
                clone.pop("lan_chay_that_luc", None)
                clone.pop("tk_xoay_trang_thai", None)
                self.schedules = scheduler.upsert_schedule(self.schedules, clone)
                scheduler.save_schedules(self.schedules)
                _add_row(clone)
                # Bản sao nằm cùng (các) nhóm lịch với bản gốc.
                in_groups = [g for g in sched_groups if entry.get("id") in g["schedule_ids"]]
                for g in in_groups:
                    g["schedule_ids"].append(clone["id"])
                if in_groups:
                    _save_groups()
                    cur = _current_group()
                    _refresh_group_combo(select_id=cur["id"] if cur else None)
                if only_on[0]:
                    _toggle_only_on()      # bản sao đang TẮT - bỏ lọc 'chỉ hiện lịch bật' để không bị ẩn
                _apply_emu_filter()
                win.update_idletasks()
                canvas.configure(scrollregion=canvas.bbox("all"))
                canvas.yview_moveto(1.0)   # cuộn xuống cuối để thấy dòng vừa tạo
                self._log("success", f"Đã tạo bản sao lịch '{entry.get('ten', '')}' (đang TẮT, nằm cuối danh sách).")

            RoundedButton(row, "▶", command=_run_now, bg=COL_TEAL, container_bg=COL_PANEL_ALT,
                          font=("Segoe UI", 8, "bold"), padx=7, pady=3).pack(side="right", padx=2, pady=4)
            btn_clone = RoundedButton(row, "⧉", command=_clone_row, bg=COL_PURPLE, container_bg=COL_PANEL_ALT,
                                      font=("Segoe UI", 9, "bold"), padx=7, pady=3)
            btn_clone.pack(side="right", padx=2, pady=4)
            Tooltip(btn_clone, lambda: "⧉ Tạo bản sao lịch này (bản sao đang TẮT)")
            RoundedButton(row, "💾", command=_save_row, bg=COL_GREEN, container_bg=COL_PANEL_ALT,
                          font=("Segoe UI", 9, "bold"), padx=7, pady=3).pack(side="right", padx=3, pady=4)
            RoundedButton(row, "🗑", command=_delete_row, bg=COL_RED, container_bg=COL_PANEL_ALT,
                          font=("Segoe UI", 9, "bold"), padx=7, pady=3).pack(side="right", padx=2, pady=4)

        # Hiển thị theo THỨ TỰ THỜI GIAN CHẠY trong ngày (giờ hẹn sớm nhất
        # lên đầu) thay vì thứ tự thêm vào file - dễ nhìn tổng quan lịch
        # nào chạy trước/sau trong ngày. KHÔNG đổi thứ tự lưu trong
        # schedules.json, chỉ đổi thứ tự HIỂN THỊ ở đây.
        for entry in sorted(self.schedules, key=scheduler.sort_key):
            _add_row(entry)
        filter_count_lbl.config(text=f"Đang hiện {len(all_rows)}/{len(all_rows)} lịch")

        def _add_new():
            # QUAN TRỌNG: KHÔNG để lan_chay_luc=None cho lịch MỚI TẠO.
            # scheduler._is_due_ignoring_bat() dùng "lưới giờ cố định" (neo
            # từ 2020-01-01 theo gio_hen, lặp lại mỗi interval_hours) để
            # tính mốc lưới GẦN NHẤT đã qua so với hiện tại - việc này đúng
            # cho lịch ĐÃ TỪNG CHẠY (để "chạy bù" nếu app tắt đúng lúc lỡ
            # giờ), nhưng nếu lan_chay_luc=None thì is_due() coi mốc lưới
            # gần nhất đã qua (vd hôm qua, hoặc vài giờ trước) là "CHƯA XỬ
            # LÝ" -> trả về True NGAY, khiến lịch mới tạo bị trigger chạy
            # ngay khi lưu (dù giờ hẹn hôm nay CHƯA tới). Đánh dấu sẵn
            # lan_chay_luc = "bây giờ" khi vừa tạo = coi như mốc lưới quá
            # khứ gần nhất đã "xử lý" rồi, nên is_due() chỉ trả True ở mốc
            # lưới TIẾP THEO trong tương lai - đúng như người dùng mong đợi.
            now = datetime.now()
            entry = {
                "id": scheduler.new_schedule_id(),
                "ten": "Lịch mới",
                "gio_hen": "07:00",
                "interval_hours": 24,
                "chu_ky_xoay_tk_gio": 0,
                "hoat_dong_ids": [],
                "hanh_dong_cuoi_ids": [],
                "hanh_dong_cuoi_theo_gia_lap": {},
                "bien_cai_dat": {},
                "bien_theo_gia_lap": {},
                "gan_may_tk": {},
                "bat": True,
                "moc_neo": now.strftime("%Y-%m-%d"),
                "lan_chay_ngay": now.strftime("%Y-%m-%d"),
                "lan_chay_luc": now.isoformat(timespec="seconds"),
            }
            _add_row(entry)
            # Đang xem 1 nhóm lịch -> lịch mới tạo TỰ vào nhóm đó (để khỏi bị ẩn như 'mất tích').
            _cur_grp = _current_group()
            if _cur_grp:
                _cur_grp["schedule_ids"].append(entry["id"])
                _save_groups()
                _refresh_group_combo(select_id=_cur_grp["id"])
            # Lịch mới chưa gán giả lập nào - nếu đang lọc theo 1 giả lập cụ
            # thể, dòng vừa thêm sẽ bị ẩn ngay lập tức trông như "mất tích".
            # Về lại "Tất cả giả lập" để chắc chắn thấy dòng vừa tạo.
            if filter_var.get() != "Tất cả giả lập":
                filter_var.set("Tất cả giả lập")
            acc_filter_combo.current(0)      # lịch mới chưa gán tài khoản - tránh bị ẩn ngay
            _apply_emu_filter()

        # ----- 💾 Lưu Tất Cả: lưu MỘT LƯỢT toàn bộ các dòng lịch đang hiển
        # thị (kể cả những dòng đang gõ dở chưa bấm 💾 riêng từng dòng) -
        # khỏi phải bấm 💾 từng dòng một khi sửa nhiều lịch cùng lúc. Dòng
        # nào lỗi định dạng (Giờ hẹn/Lặp lại/Đổi TK sau) vẫn báo lỗi riêng
        # y hệt bấm 💾 từng dòng (không bị bỏ qua âm thầm), các dòng còn lại
        # vẫn được lưu bình thường rồi mới gộp 1 thông báo tổng kết cuối cùng.
        def _save_all():
            if not all_rows:
                messagebox.showinfo("Lưu Tất Cả", "Chưa có lịch nào để lưu.", parent=win)
                return
            so_luong = len(all_rows)
            so_loi = 0
            for r in list(all_rows):
                save_fn = r.get("save")
                if not save_fn:
                    continue
                try:
                    if not save_fn(silent=True):
                        so_loi += 1
                except Exception:
                    so_loi += 1
            _refresh_next_overall()
            if so_loi:
                self._log("warn", f"Đã bấm 'Lưu Tất Cả': {so_luong - so_loi}/{so_luong} lịch lưu thành công, "
                                   f"{so_loi} lịch bị LỖI (xem hộp thoại báo lỗi riêng từng dòng).")
                messagebox.showwarning("Lưu Tất Cả", f"Đã lưu {so_luong - so_loi}/{so_luong} lịch.\n\n"
                                        f"{so_loi} lịch bị LỖI (thường do 'Giờ hẹn'/'Lặp lại'/'Đổi TK sau' sai "
                                        f"định dạng - xem hộp thoại lỗi riêng của từng dòng vừa hiện) - sửa lại "
                                        f"rồi bấm 'Lưu Tất Cả' lần nữa.", parent=win)
            else:
                self._log("success", f"Đã 'Lưu Tất Cả': {so_luong}/{so_luong} lịch lưu thành công.")
                messagebox.showinfo("Lưu Tất Cả", f"Đã lưu thành công tất cả {so_luong} lịch.", parent=win)

        bottom_bar.add(RoundedButton(bottom_bar, "💾 Lưu Tất Cả", command=_save_all, bg=COL_GREEN,
                                      container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))
        bottom_bar.add(RoundedButton(bottom_bar, "➕ Thêm Lịch Mới", command=_add_new, bg=COL_ACCENT, fg="#241a00",
                                      container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        # ----- 🗑 Xoá Nhiều Lịch: bảng tick các lịch muốn xoá rồi xoá 1 phát (xoá thật + gỡ khỏi mọi nhóm lịch) -----
        def _bulk_delete():
            if not all_rows:
                messagebox.showinfo("Chưa có lịch", "Chưa có lịch nào để xoá.", parent=win)
                return
            dlg = ThemedToplevel(win)
            dlg.title("Xoá Nhiều Lịch")
            dlg.configure(bg=COL_PANEL)
            wg.restore_geometry(dlg, "schedule_bulk_delete", default="560x560")
            wg.autosave(dlg, "schedule_bulk_delete")
            dlg.transient(win)
            _bind_esc_close(dlg)
            tk.Label(dlg, text="🗑 Tick các lịch muốn XOÁ", bg=COL_PANEL, fg=COL_TEXT,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(12, 2))
            tk.Label(dlg, text="Xoá xong KHÔNG khôi phục được. Lịch đang hiện theo bộ lọc Giả Lập/Nhóm lịch được "
                               "đánh dấu '●' ; bấm '☑ Chọn lịch đang hiện' để tick nhanh đúng các lịch đó.",
                     bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=520,
                     justify="left").pack(anchor="w", padx=12, pady=(0, 6))
            count_lbl = tk.Label(dlg, text="", bg=COL_PANEL, fg=COL_ACCENT, font=("Segoe UI", 8, "bold"))
            bar = FlowBar(dlg, bg=COL_PANEL)
            bar.pack(side="bottom", fill="x", padx=12, pady=10)
            count_lbl.pack(side="bottom", anchor="w", padx=12)
            cv = tk.Canvas(dlg, bg=COL_PANEL, highlightthickness=0)
            vb = ttk.Scrollbar(dlg, orient="vertical", command=cv.yview)
            body = tk.Frame(cv, bg=COL_PANEL)
            wid = cv.create_window((0, 0), window=body, anchor="nw")
            body.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
            cv.bind("<Configure>", lambda e: cv.itemconfigure(wid, width=e.width))
            cv.configure(yscrollcommand=vb.set)
            cv.pack(side="left", fill="both", expand=True, padx=(12, 0))
            vb.pack(side="right", fill="y", padx=(0, 8))
            items = []   # (row_record, var, đang_hiện)
            for r in all_rows:
                ent = r.get("entry") or {}
                try:
                    vis = r["frame"].winfo_manager() == "grid"
                except tk.TclError:
                    vis = False
                var = tk.BooleanVar(value=False)
                state = "" if r["bat_var"].get() else "  (tắt)"
                DarkCheck(body, f"{'● ' if vis else '   '}{ent.get('ten', '?')}  —  {ent.get('gio_hen', '')}{state}",
                          var, bg=COL_PANEL, box_size=14).pack(anchor="w", pady=2)
                var.trace_add("write", lambda *_a: count_lbl.config(
                    text=f"Đã tick {sum(1 for _r, v, _x in items if v.get())}/{len(items)} lịch"))
                items.append((r, var, vis))
            count_lbl.config(text=f"Đã tick 0/{len(items)} lịch")

            def _set(pred):
                for r, var, vis in items:
                    var.set(bool(pred(vis)))

            def _do_delete():
                chosen = [r for r, var, _v in items if var.get()]
                if not chosen:
                    messagebox.showinfo("Chưa chọn lịch", "Hãy tick ít nhất 1 lịch cần xoá.", parent=dlg)
                    return
                names = ", ".join((r.get("entry") or {}).get("ten", "?") for r in chosen[:5])
                if len(chosen) > 5:
                    names += f" … (+{len(chosen) - 5})"
                if not messagebox.askyesno("Xác nhận xoá", f"Xoá {len(chosen)} lịch: {names}?\n\nKhông khôi phục "
                                           "được.", parent=dlg):
                    return
                ids = {r.get("id") for r in chosen}
                self.schedules = [e for e in self.schedules if e.get("id") not in ids]
                scheduler.save_schedules(self.schedules)
                for r in chosen:
                    try:
                        r["frame"].destroy()
                    except tk.TclError:
                        pass
                all_rows[:] = [r for r in all_rows if r.get("id") not in ids]
                for g in sched_groups:
                    g["schedule_ids"] = [i for i in g["schedule_ids"] if i not in ids]
                _save_groups()
                cur = _current_group()
                dlg.destroy()
                _refresh_group_combo(select_id=cur["id"] if cur else None)
                self._log("warn", f"Đã xoá {len(chosen)} lịch: {names}.")
                _refresh_next_overall()
            bar.add(RoundedButton(bar, "☑ Chọn tất cả", command=lambda: _set(lambda v: True), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold")))
            bar.add(RoundedButton(bar, "☑ Chọn lịch đang hiện", command=lambda: _set(lambda v: v), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold")))
            bar.add(RoundedButton(bar, "☐ Bỏ chọn", command=lambda: _set(lambda v: False), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold")))
            bar.add(RoundedButton(bar, "🗑 Xoá Các Lịch Đã Tick", command=_do_delete, bg=COL_RED,
                                  container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))
            bar.add(RoundedButton(bar, "Đóng", command=dlg.destroy, bg=COL_GRAY_BTN, container_bg=COL_PANEL,
                                  font=("Segoe UI", 8, "bold")))

        bottom_bar.add(RoundedButton(bottom_bar, "🗑 Xoá Nhiều Lịch", command=_bulk_delete, bg=COL_RED,
                                      container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        # ----- ☑ Chọn Tất Cả / ☐ Bỏ Chọn Tất Cả: tick / bỏ tick ô "Bật" của MỌI lịch đang hiển thị (lịch bị
        # ẩn do thanh lọc theo giả lập thì KHÔNG bị đổi). Chỉ đổi ô tick trên màn hình - bấm "💾 Lưu Tất Cả"
        # (hoặc 💾 từng dòng) để lưu, y như tự tick tay từng dòng. -----
        def _set_all_bat(value):
            n = 0
            for r in list(all_rows):
                var = r.get("bat_var")
                if var is None:
                    continue
                try:
                    if r["frame"].winfo_manager() != "grid":
                        continue            # dòng đang bị ẩn do lọc
                except tk.TclError:
                    continue
                var.set(bool(value))
                n += 1
            self._log("info", f"{'Đã TICK' if value else 'Đã BỎ TICK'} 'Bật' cho {n} lịch đang hiển thị - "
                               f"bấm '💾 Lưu Tất Cả' để lưu.")
        bottom_bar.add(RoundedButton(bottom_bar, "☑ Chọn Tất Cả", command=lambda: _set_all_bat(True),
                                      bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))
        bottom_bar.add(RoundedButton(bottom_bar, "☐ Bỏ Chọn Tất Cả", command=lambda: _set_all_bat(False),
                                      bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        # "🏁 Hành Động Cuối" - shortcut mở THẲNG popup soạn chuỗi bước hậu
        # kỳ theo giả lập (self._post_run_steps_by_emulator, xem
        # _pick_post_run_actions() ở dashboard_run.py) NGAY TỪ cửa sổ Hẹn
        # Giờ, không cần đóng cửa sổ này quay ra thanh công cụ chính. LƯU Ý:
        # đây là cấu hình DÙNG CHUNG theo GIẢ LẬP (không phải riêng theo
        # từng lịch) - 1 giả lập chạy xong bất kỳ lịch nào trên nó (hoặc
        # CHẠY tay/Xoay Vòng) đều tự áp dụng CÙNG chuỗi bước này.
        bottom_bar.add(RoundedButton(bottom_bar, "🏁 Hành Động Cuối Theo Giả Lập", command=self._pick_post_run_actions,
                                      bg=COL_PURPLE, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        # Đã dựng xong toàn bộ dòng lịch + thanh nút -> HIỆN cửa sổ 1 lần (đã ẩn bằng withdraw() ở đầu hàm).
        _show_win()
