"""
dashboard_run.py — Chạy các Hoạt Động đã tick trên (các) giả lập đã chọn, đa luồng theo giả lập: xếp hàng chờ khi giả lập bận, tạm dừng/dừng, gate theo kết quả 'Tự Login', thực thi 1 Hoạt Động (_exec_entry, dùng chung cho cả 3 kiểu chạy: tay/xoay vòng/lịch hẹn giờ), và 2 tuỳ chọn hậu kỳ (tắt giả lập / đăng nhập tài khoản chỉ định sau khi chạy xong).

Đây là 1 phần của class DashboardApp (xem dashboard.py), tách riêng thành
1 Mixin theo chức năng để dễ đọc/sửa - mọi tham chiếu "self." trong file
này trỏ vào cùng 1 instance DashboardApp như khi mọi hàm còn nằm chung
1 file (không đổi hành vi, chỉ tổ chức lại code).
"""

import os
import re
import json
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

from adb_helper import ADBHelper
from logic_engine import LogicEngine, BreakGroupSignal, ContinueGroupSignal
from window_finder import WindowFinder
import task_registry
import window_geometry as wg
import run_state
import session_journal
import notifier
import session_report
import health_watchdog
import account_manager
import activity_groups
from dashboard_theme import *
from dashboard_widgets import RoundedButton, DarkCheck, _bind_esc_close, ThemedToplevel
from dashboard_schedule import SYS_EMU_ON, SYS_EMU_OFF, SYS_LOGOUT, SYS_LOGIN_PREFIX


class RunMixin:
    _STOP_TARGET_ALL = "🌐 Tất cả giả lập"

    # ================= CHẠY TÁC VỤ (ĐA LUỒNG THEO GIẢ LẬP) =================
    def run_selected_tasks(self):
        if self.is_running:
            return

        selected = [
            t for t in self.tasks
            if self.task_vars.get(t.get("id") or task_registry.make_task_id(t.get("file_json", "")), tk.BooleanVar(value=False)).get()
        ]
        if not selected:
            messagebox.showwarning("Lưu ý", "Chưa chọn tác vụ nào để chạy!")
            return

        selected_emulators = self._get_selected_emulators()
        selected = sorted(selected, key=lambda e: (e.get("muc", ""), e.get("thu_tu", 0)))
        if not selected_emulators:
            # Chưa tick giả lập nào KHÔNG còn bị chặn ngay: vẫn hiện bảng chọn giả lập (+ tài khoản) để tick tại
            # đó, chỉ báo thiếu nếu bấm ▶ Chạy trong bảng mà vẫn chưa chọn giả lập nào.
            if not self.account_rotate_var.get():
                _items = [("t", e.get("id") or task_registry.make_task_id(e.get("file_json", "")), e,
                           e.get("ten_hien_thi", e.get("id", "?"))) for e in selected]
                self._open_run_assign_dialog(
                    self.root, f"Chạy {len(selected)} tác vụ đang tick: " + ", ".join(n for *_x, n in _items[:6])
                    + (" …" if len(_items) > 6 else ""),
                    lambda kept, assignment, _it=_items: self._launch_picker_run(_it, kept, assignment))
                return
            # Đang tick 'Xoay Vòng Tài Khoản' -> popup chọn Tài khoản bên dưới đã liệt kê mọi giả lập để tick.

        # Lấy TOÀN BỘ giá trị biến đã khai báo sẵn ở "🧩 Quản Lý Biến" (vd
        # số lượng mua Shop) - KHÔNG còn hộp thoại hỏi ở đây nữa (đã bỏ
        # theo yêu cầu), giá trị áp dụng THẲNG cho lượt chạy này, muốn đổi
        # thì mở Quản Lý Biến sửa rồi Lưu trước khi bấm Chạy.
        preset_vars = self._get_registry_preset_vars()

        if self.account_rotate_var.get():
            self._start_run_with_accounts(selected, selected_emulators, preset_vars)
            return

        login_entry = None
        if self.auto_login_var.get():
            login_entry = task_registry.find_task(self.tasks, "auto_login")
            if not login_entry:
                self._log("warn", "Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' (xem '📖 Hướng Dẫn').")

        self._start_run(selected, selected_emulators, login_entry, preset_vars)

    def _split_busy_emulators(self, selected_emulators):
        """Tách danh sách giả lập đã chọn thành (available, busy) dựa theo
        self._busy_emulator_indexes - dùng ở các nơi cần XẾP HÀNG CHỜ cho
        phần busy thay vì bỏ qua hẳn (xem _queue_job). Đang TẠM DỪNG CẢ
        CHƯƠNG TRÌNH -> coi mọi giả lập là bận để lượt mới vào hàng chờ."""
        if self.program_paused:
            return [], list(selected_emulators)
        available = [e for e in selected_emulators if e.index not in self._busy_emulator_indexes]
        busy = [e for e in selected_emulators if e.index in self._busy_emulator_indexes]
        return available, busy

    def _queue_job(self, emulator, job, context_label=""):
        """XẾP 1 job (dict có khoá 'kind', xem self._emulator_job_queue ở
        __init__) vào hàng chờ của đúng giả lập đang bận - job này sẽ tự
        được lấy ra chạy tiếp ngay khi giả lập đó rảnh (_after_emulator_freed),
        KHÔNG cần người dùng làm gì thêm và KHÔNG bị bỏ qua/bỏ dở như trước
        đây (trước đây các giả lập bận bị loại thẳng khỏi lượt CHẠY hiện tại,
        khiến người dùng phải tự bấm CHẠY lại thủ công sau khi giả lập rảnh)."""
        queue_len = self._enqueue_job(emulator.index, job)
        if self.program_paused:
            why, when = "Chương trình đang TẠM DỪNG", "khi bấm '▶ Tiếp Tục'"
        else:
            why = f"Giả lập '{emulator.name}' đang bận (có lịch hẹn giờ hoặc phiên khác đang chạy)"
            when = "ngay khi giả lập rảnh"
        self._log("warn", f"{why} - lượt {context_label} vừa yêu cầu đã XẾP HÀNG CHỜ (vị trí {queue_len} trên giả "
                           f"lập '{emulator.name}'), sẽ tự chạy {when}, KHÔNG bị bỏ qua.",
                   emulator_name=emulator.name)

    def _start_run(self, selected, selected_emulators, login_entry, preset_vars=None):
        available, busy = self._split_busy_emulators(selected_emulators)
        for e in busy:
            self._queue_job(e, {"kind": "manual_run", "selected": selected, "login_entry": login_entry,
                                 "preset_vars": preset_vars},
                             "chạy tác vụ")
        selected_emulators = available
        if not selected_emulators:
            if not busy:
                messagebox.showwarning("Lưu ý", "Tất cả giả lập đã chọn đang bận (có lịch hẹn giờ hoặc phiên khác "
                                                 "đang chạy).\nThử lại sau.")
            # busy != [] -> đã xếp hàng chờ hết, không cần cảnh báo lỗi, chỉ
            # cần các dòng log ở _queue_job là đủ rõ.
            return

        _was_running = self.is_running
        self.is_running = True
        self.stop_flag = False
        self.pause_flag = False
        self.btn_pause.set_text("⏸ Tạm Dừng")
        # cộng dồn nếu đang có phiên khác chạy (vd vừa 'chạy tiếp' nhiều giả lập bị gián đoạn)
        self.active_threads = (self.active_threads if _was_running else 0) + len(selected_emulators)
        self.btn_run.set_state("disabled")
        # Xoá cờ DỪNG/TẠM DỪNG RIÊNG còn sót lại (nếu giả lập này từng bị
        # dừng riêng ở lượt chạy trước) - tránh lượt chạy MỚI bị coi là "đã
        # bị dừng" ngay từ đầu do cờ cũ chưa được dọn.
        for e in selected_emulators:
            self.stop_flags.pop(e.index, None)
            self.pause_flags.pop(e.index, None)
        self._refresh_run_control_buttons()

        # Một Hoạt Động có thể xuất hiện NHIỀU lần trong `selected` (chọn lặp ở 'Chọn Hành Động Để Chạy')
        # -> tổng số lượt = số giả lập x số lần xuất hiện, để thanh tiến độ không bị vượt quá tổng.
        _occ = {}
        for entry in selected:
            _tid = entry.get("id") or task_registry.make_task_id(entry.get("file_json", ""))
            _occ[_tid] = _occ.get(_tid, 0) + 1
        for entry in selected:
            task_id = entry.get("id") or task_registry.make_task_id(entry.get("file_json", ""))
            self.task_progress[task_id] = {"total": len(selected_emulators) * _occ.get(task_id, 1), "done": 0, "error": 0, "running": 0, "stopped": 0}
            self.task_activity.pop(task_id, None)   # dòng trạng thái ngắn của phiên trước
            lbl = self.task_status_lbl.get(task_id)
            if lbl:
                lbl.config(text="⏳ Đang chờ", fg=COL_TEXT_MUTED)

        self._update_status_label()
        names = ", ".join(e.name for e in selected_emulators)
        self._log("info", f"══════ Bắt đầu phiên chạy: {len(selected)} tác vụ trên [{names}] ══════")

        for emulator in selected_emulators:
            self._busy_emulator_indexes.add(emulator.index)
            threading.Thread(target=self._worker_run_emulator, args=(emulator, selected, login_entry, preset_vars), daemon=True).start()

    # ================= DỪNG / TẠM DỪNG (TẤT CẢ hoặc 1 giả lập chỉ định) =================
    def _emulator_name_by_index(self, emulator_index):
        for e in getattr(self, "emulators", []) or []:
            if e.index == emulator_index:
                return e.name
        return f"#{emulator_index}"

    def _refresh_stop_target_options(self):
        """Cập nhật danh sách lựa chọn ở ô 'Áp dụng cho' (combo_stop_target,
        xem dashboard_ui.py) - luôn có mục '🌐 Tất cả giả lập' + 1 mục cho
        MỖI giả lập đang bận (self._busy_emulator_indexes) để người dùng có
        thể chọn Dừng/Tạm Dừng RIÊNG đúng luồng đang chạy trên giả lập đó."""
        if not hasattr(self, "combo_stop_target"):
            return
        all_label = self._STOP_TARGET_ALL
        options = [all_label]
        mapping = {all_label: None}
        for idx in sorted(self._busy_emulator_indexes):
            label = f"🎯 {self._emulator_name_by_index(idx)} (#{idx})"
            options.append(label)
            mapping[label] = idx
        self.combo_stop_target["values"] = options
        self._stop_target_label_to_index = mapping
        if self.stop_target_var.get() not in mapping:
            self.stop_target_var.set(all_label)

    def _get_stop_target_index(self):
        """None = đang chọn '🌐 Tất cả giả lập'; ngược lại trả về index của
        1 giả lập cụ thể đang được chọn ở ô 'Áp dụng cho'."""
        if not hasattr(self, "stop_target_var"):
            return None
        label = self.stop_target_var.get()
        mapping = getattr(self, "_stop_target_label_to_index", {})
        return mapping.get(label)

    def _is_stop_requested(self, emulator_index, event=False):
        """True nếu luồng của giả lập `emulator_index` cần DỪNG HẲN - do
        bấm DỪNG áp dụng cho TẤT CẢ (self.stop_flag) HOẶC bấm DỪNG chỉ định
        RIÊNG đúng giả lập này (self.stop_flags[emulator_index]).

        `event=True` (dùng bởi 🎁 Hành Động Sự Kiện, xem dashboard_event.py):
        chuyển hẳn sang kiểm tra cờ RIÊNG của Sự Kiện (self._event_stop_flags,
        HOÀN TOÀN ĐỘC LẬP với self.stop_flag(s) ở trên - Dừng CHẠY tay không
        ảnh hưởng Sự Kiện và ngược lại), CỘNG THÊM: coi như "cần dừng" luôn
        nếu giả lập này đang có 1 job khác (CHẠY tay/Hẹn Giờ/Nhóm Hành Động)
        XẾP HÀNG CHỜ (self._emulator_job_queue) - đây chính là cơ chế Sự Kiện
        tự NHƯỜNG NGAY, không đợi hết cả chuỗi bước, mỗi khi có hành động
        khác cần dùng giả lập này."""
        if event:
            if getattr(self, "_event_stop_flags", {}).get(emulator_index, False):
                return True
            if self.program_paused:   # đang tạm dừng cả chương trình: job chờ chưa được chạy -> khỏi nhường
                return False
            return bool(getattr(self, "_emulator_job_queue", {}).get(emulator_index))
        return self.stop_flag or self.stop_flags.get(emulator_index, False)

    def _is_pause_requested(self, emulator_index, event=False):
        """Tương tự _is_stop_requested nhưng cho TẠM DỪNG. `event=True` ->
        dùng self._event_pause_flags (riêng của Sự Kiện). self.program_paused
        (tạm dừng cả chương trình) áp dụng cho cả hai loại."""
        if self.program_paused:
            return True
        if event:
            return getattr(self, "_event_pause_flags", {}).get(emulator_index, False)
        return self.pause_flag or self.pause_flags.get(emulator_index, False)

    def stop_run(self):
        target = self._get_stop_target_index()
        if target is None:
            self.stop_flag = True
            self.pause_flag = False
            # Bấm DỪNG "Tất cả" thì các cờ dừng/tạm dừng RIÊNG từng giả lập
            # (nếu có) cũng coi như đã dừng theo, không cần giữ lại riêng lẻ.
            for idx in list(self.stop_flags.keys()):
                self.stop_flags[idx] = True
            for idx in list(self.pause_flags.keys()):
                self.pause_flags[idx] = False
            self._log("warn", "Người dùng bấm DỪNG (Tất cả giả lập) - đang chờ các luồng/lịch hiện tại kết thúc...")
        else:
            self.stop_flags[target] = True
            self.pause_flags[target] = False
            self._log("warn", f"Người dùng bấm DỪNG RIÊNG giả lập '{self._emulator_name_by_index(target)}' - "
                               f"các giả lập khác vẫn tiếp tục chạy bình thường.",
                       emulator_name=self._emulator_name_by_index(target))
        self._reset_pause_button()

    def _any_active_work(self):
        """True nếu có BẤT KỲ việc gì đang chạy - phiên CHẠY thủ công (tick
        chọn tác vụ) HOẶC 1 lịch hẹn giờ đang thực thi. Dùng để bật/tắt nút
        DỪNG + Tạm Dừng đúng lúc kể cả khi việc đang chạy là do lịch tự kích
        hoạt (người dùng không hề bấm nút CHẠY)."""
        return (self.is_running or self._active_schedule_count > 0
                or getattr(self, "_active_quicklogin_count", 0) > 0)

    def _refresh_run_control_buttons(self):
        active = self._any_active_work()
        self.btn_stop.set_state("normal" if active else "disabled")
        self.btn_pause.set_state("normal")   # luôn bấm được: tạm dừng cả chương trình kể cả khi đang rảnh
        self._refresh_stop_target_options()
        if not active:
            # Không còn gì chạy -> RESET stop_flag để LẦN TRIGGER TIẾP THEO
            # của 1 lịch hẹn giờ (không đi qua _start_run - nơi duy nhất
            # trước đây reset cờ này) không bị coi là "đã bị dừng" ngay từ
            # đầu và im lặng không chạy gì cả. Dọn luôn các cờ dừng/tạm dừng
            # RIÊNG theo giả lập (self.stop_flags/self.pause_flags) vì
            # không còn giả lập nào đang bận để áp dụng nữa.
            self.stop_flag = False
            self.pause_flag = False
            self.stop_flags.clear()
            self.pause_flags.clear()
            self._reset_pause_button()
            if hasattr(self, "stop_target_var"):
                self.stop_target_var.set(self._STOP_TARGET_ALL)

    def _reset_pause_button(self):
        """Đưa chữ nút Tạm Dừng về mặc định - vẫn giữ '▶ Tiếp Tục' nếu cả chương trình đang tạm dừng."""
        self.btn_pause.set_text("▶ Tiếp Tục" if self.program_paused else "⏸ Tạm Dừng")

    def toggle_pause(self):
        """Bật/tắt tạm dừng, theo ô 'Áp dụng cho' cạnh nút (xem
        _get_stop_target_index):
          - '🌐 Tất cả giả lập': TẠM DỪNG CẢ CHƯƠNG TRÌNH (self.program_paused),
            bấm được cả khi không có gì đang chạy. Việc đang chạy đứng lại, việc
            đến giờ/mới bấm chạy thì XẾP HÀNG CHỜ, Sự Kiện cũng đứng chờ; bấm
            '▶ Tiếp Tục' thì chạy tiếp (xem _resume_program).
          - 1 giả lập đang bận: chỉ tạm dừng riêng giả lập đó.
        Không dừng hẳn luồng - chỉ chặn LogicEngine lại NGAY TRƯỚC lần kiểm tra
        dừng kế tiếp (xem _make_stop_checker)."""
        if self.program_paused:
            self._resume_program()
            return
        target = self._get_stop_target_index()
        if target is None:
            self.program_paused = True
            self._reset_pause_button()
            self._update_status_label()
            self._refresh_queue_window()
            self._log("warn", "Người dùng bấm TẠM DỪNG CẢ CHƯƠNG TRÌNH - việc đang chạy sẽ đứng lại ở điểm an toàn "
                               "kế tiếp, việc đến giờ/mới yêu cầu sẽ XẾP HÀNG CHỜ. Bấm '▶ Tiếp Tục' để chạy tiếp.")
            return
        if not self._any_active_work():
            return
        paused = not self.pause_flags.get(target, False)
        self.pause_flags[target] = paused
        who = f"giả lập '{self._emulator_name_by_index(target)}'"
        if paused:
            self.btn_pause.set_text("▶ Tiếp Tục")
            self._log("warn", f"Người dùng bấm TẠM DỪNG ({who}) - sẽ dừng lại giữa bước hiện tại, "
                               f"bấm '▶ Tiếp Tục' để chạy tiếp.")
        else:
            self.btn_pause.set_text("⏸ Tạm Dừng")
            self._log("info", f"Đã bấm TIẾP TỤC ({who}) - chạy lại bình thường.")

    def _resume_program(self):
        """Hết tạm dừng cả chương trình: luồng đang đứng chờ tự chạy tiếp; giả
        lập rảnh có job trong hàng chờ thì lấy job đầu hàng ra chạy ngay."""
        self.program_paused = False
        self.pause_flag = False
        self._reset_pause_button()
        self._update_status_label()
        self._log("info", "Đã bấm TIẾP TỤC - chương trình chạy lại bình thường.")
        for idx in list(self._queue_snapshot()):
            if idx not in self._busy_emulator_indexes:
                try:
                    self._after_emulator_freed(idx)
                except Exception as e:
                    self._log("error", f"Không chạy được hàng chờ giả lập #{idx}: {e}")
        self._refresh_queue_window()

    def _make_stop_checker(self, emulator_index, event=False):
        """Trả về hàm stop_checker() cho LogicEngine của 1 luồng giả lập
        (`emulator_index`). LogicEngine gọi hàm này liên tục ở MỌI điểm
        dừng an toàn (giữa mỗi bước, trong vòng lặp chờ ảnh...) để biết có
        nên dừng hẳn không - tận dụng luôn các điểm gọi đó làm điểm TẠM
        DỪNG: khi _is_pause_requested(emulator_index) đang bật, hàm sẽ
        'đứng chờ' tại đây (vẫn kiểm tra _is_stop_requested để nút DỪNG
        luôn hoạt động ngay cả khi đang tạm dừng) thay vì trả về ngay, nên
        KHÔNG cần sửa gì trong logic_engine.py.

        Cả 2 hàm _is_stop_requested/_is_pause_requested đều gộp CẢ cờ TỔNG
        (self.stop_flag/self.pause_flag - áp dụng Tất Cả) LẪN cờ RIÊNG của
        đúng emulator_index này (self.stop_flags/self.pause_flags) - nên
        luồng này dừng/tạm dừng khi BẤT KỲ cờ nào trong 2 loại đó bật lên.

        `event=True` (🎁 Hành Động Sự Kiện): dùng cờ RIÊNG của Sự Kiện +
        tự "dừng" ngay khi có job khác đang xếp hàng chờ giả lập này (xem
        _is_stop_requested)."""
        def checker():
            while self._is_pause_requested(emulator_index, event=event) and \
                    not self._is_stop_requested(emulator_index, event=event):
                time.sleep(0.15)
            return self._is_stop_requested(emulator_index, event=event)
        return checker

    def _worker_run_emulator(self, emulator, selected, login_entry, preset_vars=None):
        # Nhãn cho tin Telegram "Xong phiên <tên tác vụ>" (xem session_report.py)
        self._make_stop_checker(emulator.index)()   # đang tạm dừng -> đứng chờ, chưa bật giả lập
        session_report.REPORT.set_label(
            emulator.index, "phiên " + session_report.short_names(
                [e.get("ten_hien_thi", e.get("id")) for e in selected]))
        # Sổ tiến độ: nếu app bị tắt/treo giữa chừng, lần mở sau có thể CHẠY TIẾP phần còn lại
        # (xem session_journal.py / dashboard_resume.py). Kết thúc bình thường -> _on_emulator_thread_done xoá.
        session_journal.begin_manual(
            emulator.index, emulator.name,
            [e.get("id") or task_registry.make_task_id(e.get("file_json", "")) for e in selected],
            login_entry is not None, preset_vars)
        # Tự BẬT giả lập nếu đang tắt (trước đây hàm này chỉ kiểm tra
        # 'adb devices' bằng ensure_adb_connected() - nếu giả lập đang tắt
        # thì DỪNG LUÔN, không tự bật, khác với luồng Xoay Vòng Tài Khoản/
        # Hẹn Giờ vốn đã tự bật từ trước - giờ đồng bộ lại, dùng
        # ensure_running() giống 2 luồng kia để hành vi nhất quán dù chạy
        # kiểu nào (CHẠY tay/Chọn Hành Động Để Chạy/Xoay Vòng/Hẹn Giờ)).
        if not self.emu_manager.is_ready(emulator):
            self._log("info", f"Giả lập '{emulator.name}' đang tắt - đang tự bật...", emulator_name=emulator.name)
            self._ctl_set_phase(emulator.index, "🟢 Đang bật giả lập")
            ready_info, _auto_started = self.emu_manager.ensure_running(
                emulator.index, timeout=120,
                on_log=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name))
            if not ready_info:
                self._log("error", f"Không tự bật được giả lập '{emulator.name}' - bỏ qua giả lập này.",
                           emulator_name=emulator.name)
                session_report.REPORT.add_note(emulator.index, emulator.name, "không tự bật được giả lập")
                self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
                return
            emulator = ready_info  # dùng thông tin MỚI NHẤT (hwnd/serial có thể đổi sau khi vừa bật lại)
            # Vừa TỰ KHỞI ĐỘNG -> chờ thêm (ô 'Chờ boot') cho game lên hẳn; ngay sau đó
            # vòng lặp bên dưới chạy 'auto_login' trước tác vụ đầu tiên như thường lệ.
            if _auto_started and login_entry is not None:
                self._wait_after_boot_for_autologin(emulator)

        if not self.emu_manager.ensure_adb_connected(emulator):
            self._log("error", f"Không thấy giả lập trong 'adb devices' (serial: {emulator.adb_serial}). "
                                f"Bỏ qua giả lập này - hãy bấm 'Quét Giả Lập' hoặc 'Kết nối lại ADB' rồi thử lại.",
                       emulator_name=emulator.name)
            session_report.REPORT.add_note(emulator.index, emulator.name, "không thấy giả lập trong adb devices")
            self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
            return

        adb = ADBHelper()
        adb.device_id = emulator.adb_serial
        adb.update_resolution()
        self._log("info", f"Độ phân giải nhận diện: {adb.screen_w}x{adb.screen_h}px", emulator_name=emulator.name)

        wf = WindowFinder(adb)
        attached = wf.attach_hwnd(emulator.hwnd) if emulator.hwnd else False
        if not attached:
            wf.find_ld_windows()

        if wf.ensure_window_visible():
            self._log("warn", f"Cửa sổ LDPlayer '{emulator.name}' đang bị THU NHỎ - đã tự khôi phục lại "
                               f"(cửa sổ thu nhỏ thường khiến ADB gửi được lệnh nhưng KHÔNG có tác dụng chạm/vuốt).",
                       emulator_name=emulator.name)
            time.sleep(0.5)

        engine = LogicEngine(
            adb,
            stop_checker=self._make_stop_checker(emulator.index),
            popup_notifier=lambda msg, dur=0, bg=None, fg=None, alpha=None, pos_box=None, _wf=wf: self._show_ingame_popup(_wf, msg, dur, bg, fg, alpha, pos_box),
            logger=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        )

        # "Tự Login" (login_entry, Hoạt Động id 'auto_login') là 1 HÀNH
        # ĐỘNG RIÊNG, KHÔNG phải kịch bản đăng nhập tài khoản
        # ('account_login' - dùng cho Xoay Vòng Tài Khoản) - mục đích CHỈ
        # là đưa giả lập VÀO ĐÚNG MÀN HÌNH GAME (tự soạn kịch bản này với
        # các bước wait_image/if_image để tự kiểm tra đã vào game hay
        # chưa). Chạy lại TRƯỚC MỖI tác vụ đã tick (không chỉ 1 lần đầu)
        # để tự phát hiện + đăng nhập lại nếu giữa chừng bị văng ra khỏi
        # game (crash, bị đá về màn hình chờ...) - tác vụ nào mà lúc đó
        # 'auto_login' báo THẤT BẠI (không vào được game) sẽ bị BỎ QUA
        # RIÊNG tác vụ đó (không huỷ hẳn cả phiên), rồi vẫn thử tiếp tác
        # vụ kế tiếp trong danh sách đã tick.
        _login_mode = self._auto_login_mode()
        _login_done = False  # chế độ 'session': đã Tự Login thành công trong phiên này chưa
        for _pos, entry in enumerate(selected):
            if self._is_stop_requested(emulator.index):
                break
            session_journal.progress(emulator.index, act_pos=_pos)   # các tác vụ trước vị trí này đã xong/bỏ qua
            if login_entry is not None:
                # Ghi nhớ để _exec_entry() chạy lại Tự Login sau khi tự khởi động
                # lại giả lập bị treo (game phải đăng nhập lại trước khi chạy lại tác vụ).
                self._login_by_emu = getattr(self, "_login_by_emu", {})
                self._login_by_emu[emulator.index] = login_entry
            if login_entry is not None and (_login_mode == "each" or not _login_done):
                ok_login = self._exec_entry(engine, emulator, login_entry, preset_vars=None, tracked=False)
                if self._is_stop_requested(emulator.index):
                    break
                if ok_login:
                    _login_done = True
                if not ok_login:
                    task_name = entry.get("ten_hien_thi", entry.get("id"))
                    self._log("error", f"Tự Login thất bại (chưa vào được game) trên '{emulator.name}' trước khi "
                                        f"chạy '{task_name}' - bỏ qua RIÊNG tác vụ này, thử tiếp tác vụ kế tiếp.",
                               emulator_name=emulator.name)
                    continue
            self._exec_entry(engine, emulator, entry, preset_vars=preset_vars, tracked=True)

        getattr(self, "_login_by_emu", {}).pop(emulator.index, None)
        session_journal.progress(emulator.index, act_pos=len(selected), phase="final")
        self._apply_post_run_options(engine, emulator)
        self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))

    # ================= "📦 NHÓM HÀNH ĐỘNG" - CHẠY THẲNG 1 NHÓM (xem
    # activity_groups.py + dashboard_groups.py) =================
    def _start_run_group(self, group_ids, tag, selected_emulators):
        """Chạy thẳng 1 '📦 Nhóm Hành Động' (danh sách bước đã soạn sẵn -
        Hoạt Động/Hành động hệ thống/Nhóm lồng nhau) trên các giả lập đã
        chọn - mirror y hệt _start_run() (xếp hàng chờ nếu giả lập đang
        bận, KHÔNG tự bỏ qua) nhưng KHÔNG đụng tới self.task_progress/nhãn
        trạng thái trên danh sách Hoạt Động chính, vì 1 Nhóm không phải là
        1 dòng trong danh sách đó (xem _worker_run_group bên dưới, tái
        dùng lõi _run_post_run_steps() để thực thi)."""
        available, busy = self._split_busy_emulators(selected_emulators)
        for e in busy:
            self._queue_job(e, {"kind": "run_group", "group_ids": group_ids, "tag": tag}, f"chạy Nhóm '{tag}'")
        selected_emulators = available
        if not selected_emulators:
            if not busy:
                messagebox.showwarning("Lưu ý", "Tất cả giả lập đã chọn đang bận (có lịch hẹn giờ hoặc phiên khác "
                                                 "đang chạy).\nThử lại sau.")
            return

        self.is_running = True
        self.stop_flag = False
        self.pause_flag = False
        self.btn_pause.set_text("⏸ Tạm Dừng")
        self.active_threads = len(selected_emulators)
        self.btn_run.set_state("disabled")
        for e in selected_emulators:
            self.stop_flags.pop(e.index, None)
            self.pause_flags.pop(e.index, None)
        self._refresh_run_control_buttons()
        self._update_status_label()
        names = ", ".join(e.name for e in selected_emulators)
        self._log("info", f"══════ Bắt đầu chạy Nhóm '{tag}' trên [{names}] ══════")

        for emulator in selected_emulators:
            self._busy_emulator_indexes.add(emulator.index)
            threading.Thread(target=self._worker_run_group, args=(emulator, group_ids, tag), daemon=True).start()

    def _run_group_from_ui(self, group_ids, tag, selected_emulators):
        """Chạy 1 '📦 Nhóm Hành Động' do NGƯỜI DÙNG bấm (bộ chọn 'Chọn Hành Động Để Chạy' / nút ▶ Chạy
        ở cửa sổ Nhóm). Nếu đang tick 'Xoay Vòng Tài Khoản' -> mở popup chọn Tài khoản cho từng giả
        lập rồi chạy Nhóm lần lượt qua từng tài khoản (Nhóm được bọc thành 1 entry ảo đi qua đúng
        luồng xoay vòng của Hoạt Động thường); không thì chạy thẳng như cũ. KHÔNG dùng cho hàng chờ/
        hẹn giờ (các nơi đó gọi thẳng _start_run_group để khỏi bật lại popup)."""
        rotate = getattr(self, "account_rotate_var", None)
        if rotate is not None and rotate.get():
            entry = {"id": "GROUP-RUN", "ten_hien_thi": tag, "__group_ids__": list(group_ids)}
            self._start_run_with_accounts([entry], selected_emulators, self._get_registry_preset_vars())
            return
        self._start_run_group(group_ids, tag, selected_emulators)

    def _worker_run_group(self, emulator, group_ids, tag, resume=None):
        """Chạy 1 '📦 Nhóm Hành Động' trên ĐÚNG 1 giả lập - tự bật giả lập
        nếu đang tắt (giống _worker_run_emulator), rồi giao hẳn việc thực
        thi cho _run_post_run_steps() (lõi dùng chung 3 nơi: Hành Động Cuối
        theo giả lập, Hành Động Cuối riêng theo lịch, và Nhóm chạy thẳng ở
        đây)."""
        self._make_stop_checker(emulator.index)()   # đang tạm dừng -> đứng chờ, chưa bật giả lập
        session_report.REPORT.set_label(emulator.index, f"nhóm {tag}")   # tiêu đề tin "Xong nhóm <tên>"
        _skip = int((resume or {}).get("act_pos", 0) or 0)
        session_journal.begin_group(emulator.index, emulator.name, group_ids, tag)
        session_journal.progress(emulator.index, act_pos=_skip)
        if not self.emu_manager.is_ready(emulator):
            self._log("info", f"Giả lập '{emulator.name}' đang tắt - đang tự bật...", emulator_name=emulator.name)
            self._ctl_set_phase(emulator.index, "🟢 Đang bật giả lập")
            ready_info, _auto_started = self.emu_manager.ensure_running(
                emulator.index, timeout=120,
                on_log=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name))
            if not ready_info:
                self._log("error", f"Không tự bật được giả lập '{emulator.name}' - bỏ qua giả lập này.",
                           emulator_name=emulator.name)
                session_report.REPORT.add_note(emulator.index, emulator.name, "không tự bật được giả lập")
                self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
                return
            emulator = ready_info
            if _auto_started:
                self._wait_after_boot_for_autologin(emulator, context_label=tag)

        if not self.emu_manager.ensure_adb_connected(emulator):
            self._log("error", f"Không thấy giả lập trong 'adb devices' (serial: {emulator.adb_serial}). "
                                f"Bỏ qua giả lập này - hãy bấm 'Quét Giả Lập' hoặc 'Kết nối lại ADB' rồi thử lại.",
                       emulator_name=emulator.name)
            session_report.REPORT.add_note(emulator.index, emulator.name, "không thấy giả lập trong adb devices")
            self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
            return

        adb = ADBHelper()
        adb.device_id = emulator.adb_serial
        adb.update_resolution()
        self._log("info", f"Độ phân giải nhận diện: {adb.screen_w}x{adb.screen_h}px", emulator_name=emulator.name)

        wf = WindowFinder(adb)
        attached = wf.attach_hwnd(emulator.hwnd) if emulator.hwnd else False
        if not attached:
            wf.find_ld_windows()
        if wf.ensure_window_visible():
            self._log("warn", f"Cửa sổ LDPlayer '{emulator.name}' đang bị THU NHỎ - đã tự khôi phục lại.",
                       emulator_name=emulator.name)
            time.sleep(0.5)

        engine = LogicEngine(
            adb,
            stop_checker=self._make_stop_checker(emulator.index),
            popup_notifier=lambda msg, dur=0, bg=None, fg=None, alpha=None, pos_box=None, _wf=wf: self._show_ingame_popup(_wf, msg, dur, bg, fg, alpha, pos_box),
            logger=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        )

        # autologin=True: Nhóm chạy thẳng cũng phải Tự Login trước các Hoạt Động (trước đây bỏ sót -> chọn Nhóm
        # ở '🔀 Chọn Hành Động Để Chạy' thì KHÔNG chạy auto_login dù ô '🔐 Tự Login' đang bật).
        self._run_post_run_steps(engine, emulator, group_ids, tag=tag, skip_steps=_skip,
                                  on_step=lambda pos, _i=emulator.index: session_journal.progress(_i, act_pos=pos),
                                  autologin=True)
        self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))

    # ================= TỰ LOGIN KHI GIẢ LẬP VỪA KHỞI ĐỘNG / TRƯỚC ĐĂNG XUẤT-ĐĂNG NHẬP =================
    AUTO_LOGIN_MODE_LABELS = {
        "session": "1 lần mỗi phiên",
        "each": "Trước mỗi hành động",
        # MỚI: chạy Tự Login TRƯỚC MỖI LẦN đăng nhập/đổi tài khoản (xoay vòng, bước Đăng Nhập/Đăng Xuất, Log Nhanh,
        # TK mặc định); các hành động không đổi tài khoản chạy y như '1 lần mỗi phiên' (Tự Login 1 lần ở đầu).
        "account": "Trước mỗi lần đổi tài khoản",
    }

    def _auto_login_enabled(self, emulator=None):
        """'🔐 Tự Login' có đang áp dụng cho `emulator` (đối tượng giả lập hoặc index) không: ô Tự Login đang bật
        VÀ giả lập này không nằm trong `_no_login_emus` (lượt chạy được bấm 'Không Tự Login (lượt này)' ở
        '🔀 Chọn Hành Động Để Chạy'; chỉ trong bộ nhớ, xoá khi giả lập chạy xong, KHÔNG đổi ô Tự Login)."""
        if not (getattr(self, "auto_login_var", None) and self.auto_login_var.get()):
            return False
        idx = getattr(emulator, "index", emulator)
        return idx is None or idx not in getattr(self, "_no_login_emus", ())

    def _auto_login_mode(self):
        """'session' (mặc định): Tự Login chạy ĐÚNG 1 LẦN mỗi phiên/giả lập (chỉ chạy lại nếu lần
        trước THẤT BẠI hoặc giả lập vừa được khởi động lại giữa chừng). 'each': chạy trước MỖI hành động."""
        var = getattr(self, "auto_login_mode_var", None)
        label = var.get() if var is not None else ""
        for key, text in self.AUTO_LOGIN_MODE_LABELS.items():
            if text == label:
                return key
        return "session"

    def _get_boot_wait_seconds(self):
        """Số giây CHỜ thêm sau khi giả lập báo boot xong (Android đã lên)
        rồi mới chạy 'auto_login' - đọc từ ô 'Chờ boot (s)' ở thanh trên.
        Máy khởi động nhanh để nhỏ, máy chậm để lớn. Giá trị hỏng -> 10s."""
        try:
            v = int(float(self.boot_wait_var.get()))
        except Exception:
            v = 10
        return max(0, min(v, 600))

    def _wait_after_boot_for_autologin(self, emulator, context_label=None, event=False):
        """Sau khi 1 giả lập VỪA ĐƯỢC KHỞI ĐỘNG (boot xong theo ADB), chờ
        thêm `_get_boot_wait_seconds()` giây cho launcher/game kịp lên hẳn
        rồi mới cho 'auto_login' chạy. CHỈ chờ khi 'Tự Login' đang bật (nếu
        không có gì chạy 'auto_login' thì chờ cũng vô ích). Ngắt ngay nếu
        người dùng bấm DỪNG."""
        if not self._auto_login_enabled(emulator):
            return
        secs = self._get_boot_wait_seconds()
        if secs <= 0:
            return
        self._ctl_set_phase(emulator.index, f"⏳ Chờ game lên ({secs}s)")
        prefix = f"[{context_label}] " if context_label else ""
        self._log("info", f"{prefix}Giả lập '{emulator.name}' vừa khởi động - chờ thêm {secs}s cho game/launcher "
                           f"lên hẳn rồi mới chạy Tự Login...", emulator_name=emulator.name)
        end = time.time() + secs
        while time.time() < end:
            if self._is_stop_requested(emulator.index, event=event):
                return
            time.sleep(0.5)

    def _autologin_after_boot(self, engine, emulator, context_label=None, event=False):
        """Dùng cho bước hệ thống 'Bật giả lập' (kể cả 'Tắt' rồi 'Bật' lại):
        khi giả lập THẬT SỰ vừa được khởi động -> chờ boot-wait rồi chạy
        'auto_login' để vào game, bất kể bước này nằm ở đâu trong chuỗi.
        Trả về True nếu không cần/đã vào game, False nếu Tự Login thất bại
        hoặc bị dừng (nơi gọi chỉ cảnh báo, KHÔNG coi là 'Bật giả lập' thất bại)."""
        if not self._auto_login_enabled(emulator):
            return True
        entry = task_registry.find_task(self.tasks, "auto_login")
        if not entry:
            self._log("warn", "Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' (xem '📖 Hướng Dẫn') "
                               "- bỏ qua Tự Login sau khi khởi động.", emulator_name=emulator.name)
            return False
        self._wait_after_boot_for_autologin(emulator, context_label, event=event)
        if self._is_stop_requested(emulator.index, event=event):
            return False
        ok = self._exec_entry(engine, emulator, entry, preset_vars=None, tracked=False,
                               context_label=context_label, event=event)
        if not ok and not self._is_stop_requested(emulator.index, event=event):
            self._log("warn", f"Tự Login thất bại (chưa vào được game) sau khi khởi động '{emulator.name}'.",
                       emulator_name=emulator.name)
        return ok

    def _autologin_before_step(self, engine, emulator, context_label, tag, step_name, event=False):
        """Chạy 'auto_login' NGAY TRƯỚC 1 bước hệ thống Đăng Xuất/Đăng Nhập
        (nếu 'Tự Login' đang bật) để chắc giả lập đang ở trong game - giống
        luồng Xoay Vòng Tài Khoản/Log Nhanh. Thất bại chỉ cảnh báo, vẫn chạy
        tiếp bước đó. Trả về False nếu người dùng bấm DỪNG giữa chừng."""
        if not self._auto_login_enabled(emulator):
            return True
        entry = task_registry.find_task(self.tasks, "auto_login")
        if not entry:
            self._log("warn", f"[{tag}] {step_name}: đã bật 'Tự Login' nhưng chưa có Hoạt Động 'auto_login' - "
                               f"chạy thẳng bước này.", emulator_name=emulator.name)
            return True
        ok = self._exec_entry(engine, emulator, entry, preset_vars=None, tracked=False,
                               context_label=context_label, event=event)
        if self._is_stop_requested(emulator.index, event=event):
            return False
        if not ok:
            self._log("warn", f"[{tag}] {step_name}: Tự Login thất bại (chưa vào được game) - vẫn chạy bước này "
                               f"như bình thường.", emulator_name=emulator.name)
        return True

    def _run_login_check_standalone(self, emulator, context_label="Tự Login"):
        """Chạy Hoạt Động 'auto_login' (nếu có) trên `emulator` MỘT MÌNH,
        KHÔNG cần đã có sẵn 1 phiên CHẠY nào đang mở - tự dựng riêng
        ADB/WindowFinder/LogicEngine cho đúng 1 lần chạy này. Dùng ở
        NHỮNG NƠI CHƯA có `engine` sẵn (vd tự chạy ngay sau khi khởi
        động xong 1 giả lập ở dashboard_emulators.py, xem
        _worker_wait_boot_then_autologin) - nơi ĐÃ có `engine` sẵn (vòng
        lặp tác vụ trong _worker_run_emulator ở trên) thì gọi thẳng
        `_exec_entry(engine, ...)` cho nhẹ, không cần qua hàm này.

        Trả về True/False (có vào được game hay không); False luôn kèm
        1 dòng log giải thích lý do (chưa soạn 'auto_login', mất kết nối
        ADB, hay 'auto_login' tự báo thất bại)."""
        login_entry = task_registry.find_task(self.tasks, "auto_login")
        if not login_entry:
            self._log("warn", f"Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' (xem "
                               f"'📖 Hướng Dẫn') - bỏ qua {context_label} trên '{emulator.name}'.",
                       emulator_name=emulator.name)
            return False

        if not self.emu_manager.ensure_adb_connected(emulator):
            self._log("error", f"Không thấy giả lập '{emulator.name}' trong 'adb devices' - bỏ qua "
                                f"{context_label}.", emulator_name=emulator.name)
            return False

        adb = ADBHelper()
        adb.device_id = emulator.adb_serial
        adb.update_resolution()

        wf = WindowFinder(adb)
        attached = wf.attach_hwnd(emulator.hwnd) if emulator.hwnd else False
        if not attached:
            wf.find_ld_windows()
        if wf.ensure_window_visible():
            time.sleep(0.5)

        engine = LogicEngine(
            adb,
            stop_checker=self._make_stop_checker(emulator.index),
            popup_notifier=lambda msg, dur=0, bg=None, fg=None, alpha=None, pos_box=None, _wf=wf: self._show_ingame_popup(_wf, msg, dur, bg, fg, alpha, pos_box),
            logger=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        )
        ok = self._exec_entry(engine, emulator, login_entry, preset_vars=None, tracked=False)
        if ok:
            self._log("success", f"{context_label}: đã vào game trên '{emulator.name}'.", emulator_name=emulator.name)
        else:
            self._log("error", f"{context_label}: KHÔNG vào được game trên '{emulator.name}'.", emulator_name=emulator.name)
        return ok

    # ================= HÀNH ĐỘNG CUỐI (KỊCH BẢN MINI SAU KHI 1 GIẢ LẬP
    # CHẠY XONG) =================
    # Thay vì chỉ 1 hành động cố định (4 mode) như bản trước, giờ mỗi giả
    # lập được gán 1 DANH SÁCH BƯỚC CÓ THỨ TỰ (self._post_run_steps_by_emulator,
    # khoá str(emulator.index) -> list id) - TÁI DÙNG NGUYÊN XI cơ chế "Hành
    # động hệ thống" (SYS_EMU_ON/SYS_EMU_OFF/SYS_LOGOUT/SYS_LOGIN_PREFIX,
    # _build_activity_steps(), _exec_system_action()) đã có sẵn ở '⏰ Hẹn
    # Giờ' (xem dashboard_schedule.py) thay vì viết lại 1 bộ khác - mỗi id
    # trong danh sách hoặc là 1 Hoạt Động thật (macro), hoặc là 1 "Hành
    # động hệ thống" (Bật/Tắt giả lập, Đăng Xuất, Đăng Nhập 1 TK CỤ THỂ -
    # chọn thẳng bất kỳ tài khoản nào, không còn khái niệm "TK mặc định"
    # riêng nữa). Nhờ vậy có thể soạn ví dụ: Đăng Xuất -> Đăng Nhập TK X ->
    # Hoạt Động B -> Tắt giả lập, y hệt cách soạn 1 lịch hẹn giờ.
    def _post_run_action_summary_text(self):
        """Chuỗi tóm tắt cạnh nút '🏁 Hành Động Cuối Theo Giả Lập' ở thanh
        trên - đếm bao nhiêu giả lập đã được soạn ít nhất 1 bước."""
        mapping = getattr(self, "_post_run_steps_by_emulator", None) or {}
        n = sum(1 for v in mapping.values() if v)
        txt = f"Đã cấu hình {n} giả lập" if n else "(chưa cấu hình giả lập nào)"
        if self._post_run_schedule_only():
            txt += " · chỉ chạy cho Hẹn Giờ"
        return txt

    def _post_run_schedule_only(self):
        """Ô tick '🏁 Chỉ khi Hẹn Giờ' (khung HÀNH ĐỘNG CUỐI & SỰ KIỆN) có đang bật không: True = Hành Động
        Cuối CHỈ chạy sau lượt ⏰ Hẹn Giờ, chạy tay/chạy ngay thì bỏ qua."""
        var = getattr(self, "post_run_schedule_only_var", None)
        try:
            return bool(var.get()) if var is not None else False
        except Exception:
            return False

    def _on_toggle_post_run_schedule_only(self):
        """Bấm ô tick 'Chỉ khi Hẹn Giờ': lưu cấu hình + ghi log + làm mới nhãn tóm tắt."""
        self._save_settings()
        on = self._post_run_schedule_only()
        try:
            if hasattr(self, "lbl_post_run_action"):
                self.lbl_post_run_action.config(text=self._post_run_action_summary_text())
        except Exception:
            pass
        self._log("info", "🏁 Hành Động Cuối: CHỈ chạy cho Hẹn Giờ (chạy tay/chạy ngay sẽ bỏ qua)." if on
                   else "🏁 Hành Động Cuối: chạy sau MỌI lượt như bình thường (cả chạy tay lẫn Hẹn Giờ).")

    def _on_toggle_bot_screenshot(self):
        """Bấm ô tick '📸 Bot chụp ảnh': đặt cờ chung của mọi bot (bots.set_debug_images) + lưu cấu hình + ghi log.
        Tick = bot lưu ảnh debug như cũ; bỏ tick = TẤT CẢ bot ngừng lưu ảnh debug (áp dụng ngay cả lượt đang chạy)."""
        on = True
        try:
            on = bool(self.bot_screenshot_var.get())
        except Exception:
            pass
        try:
            import bots as _bots_pkg
            _bots_pkg.set_debug_images(on)
        except Exception:
            pass
        self._save_settings()
        self._log("info", "📸 Bot chụp ảnh: BẬT - các bot lưu ảnh debug khi chạy (bots/debug/...)." if on
                  else "📸 Bot chụp ảnh: TẮT - tất cả bot không lưu ảnh debug nữa.")

    def _run_post_run_steps(self, engine, emulator, ids, tag="🏁 Hành Động Cuối", event=False,
                            preset_vars=None, context_label=None, skip_steps=0, on_step=None,
                            autologin=False):
        """Chạy lần lượt (ĐÚNG THỨ TỰ) 1 danh sách bước `ids` (Hoạt Động +
        Hành động hệ thống, cùng định dạng `hoat_dong_ids` của 1 lịch hẹn
        giờ) trên `emulator` - hàm LÕI dùng chung cho:
          - Hành Động Cuối GỘP theo GIẢ LẬP (self._post_run_steps_by_emulator,
            xem _apply_post_run_options bên dưới).
          - Hành Động Cuối RIÊNG theo TỪNG LỊCH hẹn giờ (entry['hanh_dong_cuoi_ids'],
            xem _apply_post_run_options_for_schedule ở dashboard_schedule.py) -
            độc lập hẳn với giả lập, mỗi lịch tự soạn chuỗi bước của riêng
            nó, không ảnh hưởng lẫn nhau hay ảnh hưởng cấu hình theo giả lập.
          - 🎁 Hành Động Sự Kiện (self._event_action_steps_by_emulator, xem
            dashboard_event.py::_run_one_event_cycle) - truyền `event=True`
            để dùng cờ Dừng/Tạm Dừng RIÊNG của Sự Kiện (self._event_stop_flags/
            self._event_pause_flags, độc lập hẳn với self.stop_flag(s)/
            pause_flag(s) của CHẠY tay/Hẹn Giờ) và tự NHƯỜNG NGAY (dừng dở
            giữa chuỗi, không đợi hết) mỗi khi giả lập này có job khác đang
            xếp hàng chờ (xem _is_stop_requested).

        `autologin=True` (CHỈ `_worker_run_group` truyền - Nhóm Hành Động chạy thẳng từ '🔀 Chọn Hành Động Để
        Chạy'/nút ▶ ở cửa sổ Nhóm/hàng chờ): chạy '🔐 Tự Login' (Hoạt Động 'auto_login') TRƯỚC các Hoạt Động
        thường trong chuỗi, y như luồng CHẠY tay/Hẹn Giờ không xoay vòng (chế độ 'session' = 1 lần đầu phiên,
        chạy lại nếu lần trước thất bại; 'each' = trước MỖI Hoạt Động) và tôn trọng '⏭ Không Tự Login (lượt
        này)'. Hoạt Động nào lúc đó Tự Login thất bại thì bỏ qua RIÊNG Hoạt Động đó. Mặc định False nên Hành
        Động Cuối/Sự Kiện/Nhóm trong vòng xoay vòng tài khoản (đã tự lo Tự Login riêng) giữ nguyên như cũ."""
        if not ids:
            return
        tasks_by_id = {(t.get("id") or task_registry.make_task_id(t.get("file_json", ""))): t
                        for t in self.tasks}
        accounts_by_id = {a.get("id"): a for a in account_manager.load_accounts()}
        steps = self._build_activity_steps(ids, tasks_by_id, accounts_by_id)
        if not steps:
            return

        login_entry = task_registry.find_task(self.tasks, "account_login")
        logout_entry = task_registry.find_task(self.tasks, "account_logout")
        # Tự Login trước các Hoạt Động thường (chỉ khi `autologin=True`, xem docstring).
        auto_login_entry = None
        _login_mode = "session"
        _login_done = False
        if autologin and not event and self._auto_login_enabled(emulator):
            auto_login_entry = task_registry.find_task(self.tasks, "auto_login")
            if not auto_login_entry:
                self._log("warn", f"[{tag}] Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' (xem "
                                   f"'📖 Hướng Dẫn') - chạy thẳng các Hoạt Động, không Tự Login.",
                           emulator_name=emulator.name)
            else:
                _login_mode = self._auto_login_mode()
        self._log("info", f"[{tag}] Bắt đầu {len(steps)} bước hậu kỳ trên '{emulator.name}'...",
                   emulator_name=emulator.name)
        for _spos, step in enumerate(steps):
            if _spos < skip_steps:
                continue            # đã xong ở lượt trước bị gián đoạn (chạy tiếp Nhóm)
            if on_step is not None:
                on_step(_spos)
            if self._is_stop_requested(emulator.index, event=event):
                if event:
                    self._log("info", f"[{tag}] Nhường giả lập '{emulator.name}' cho hành động khác - dừng dở "
                                       f"chuỗi bước Sự Kiện giữa chừng, sẽ tự chạy lại từ đầu ở lượt kế tiếp.",
                               emulator_name=emulator.name)
                break
            if step.get("__he_thong__"):
                self._exec_system_action(engine, emulator, step, tag, tag, login_entry, logout_entry, event=event)
            else:
                if auto_login_entry is not None and (_login_mode == "each" or not _login_done):
                    ok_login = self._exec_entry(engine, emulator, auto_login_entry, preset_vars=None,
                                                 tracked=False, context_label=context_label or tag, event=event)
                    if self._is_stop_requested(emulator.index, event=event):
                        break
                    if ok_login:
                        _login_done = True
                    else:
                        step_name = step.get("ten_hien_thi", step.get("id"))
                        self._log("error", f"[{tag}] Tự Login thất bại (chưa vào được game) trên '{emulator.name}' "
                                            f"trước khi chạy '{step_name}' - bỏ qua RIÊNG Hoạt Động này, thử tiếp "
                                            f"bước kế tiếp.", emulator_name=emulator.name)
                        continue
                # preset_vars/context_label (tuỳ chọn): chỉ dùng khi 1 Nhóm Hành Động chạy TRONG vòng
                # xoay vòng tài khoản (xem dashboard_accounts._exec_selected_item) để các bước nhận
                # được biến của tài khoản hiện tại; mọi nơi gọi khác giữ nguyên (None -> như cũ).
                self._exec_entry(engine, emulator, step, preset_vars=preset_vars, tracked=False,
                                  context_label=context_label or tag, event=event)

    def _apply_post_run_options(self, engine, emulator, from_schedule=False):
        """Chạy 'Hành Động Cuối' GỘP THEO GIẢ LẬP (xem '🏁 Hành Động Cuối
        Theo Giả Lập' ở thanh trên, self._post_run_steps_by_emulator) -
        gọi SAU KHI 1 giả lập vừa chạy xong hết các tác vụ của lượt hiện
        tại (CHẠY tay/Chọn Hành Động Để Chạy/Xoay Vòng Tài Khoản đều dùng
        chung). Lịch hẹn giờ KHÔNG gọi thẳng hàm này nữa - xem
        _apply_post_run_options_for_schedule() ở dashboard_schedule.py
        (mỗi lịch có Hành Động Cuối RIÊNG, độc lập, chỉ rơi về dùng hàm
        này khi lịch đó CHƯA soạn Hành Động Cuối riêng).

        `from_schedule=True` (chỉ dashboard_schedule.py truyền): lượt này do ⏰ Hẹn Giờ chạy. Khi ô tick
        '🏁 Chỉ khi Hẹn Giờ' BẬT mà `from_schedule=False` (chạy tay/chạy ngay) thì KHÔNG chạy Hành Động
        Cuối (vẫn đăng nhập lại ⭐ TK mặc định như thường vì đó là tính năng riêng).

        KHÔNG áp dụng nếu người dùng đã bấm DỪNG giữa chừng (self.stop_flag)
        - chạy tiếp hành động cuối ngay sau khi vừa bị dừng dở dang dễ gây
        hiểu nhầm/ghi đè trạng thái người dùng đang muốn giữ nguyên để
        kiểm tra."""
        if self._is_stop_requested(emulator.index):
            return
        ids = (getattr(self, "_post_run_steps_by_emulator", None) or {}).get(str(emulator.index)) or []
        skip_final = (not from_schedule) and self._post_run_schedule_only()
        # ⭐ Có đổi tài khoản + có TK mặc định -> Đăng Xuất/Đăng Nhập lại TK mặc định TRƯỚC Hành Động Cuối
        # (xem dashboard_accounts.py::_restore_default_account). Hành Động Cuối bị bỏ qua thì truyền [] để
        # không coi như 'Hành Động Cuối đã có bước Đăng Nhập TK riêng'.
        self._restore_default_account(engine, emulator, "Cuối phiên", [] if skip_final else ids)
        if self._is_stop_requested(emulator.index):
            return
        if skip_final:
            if ids:
                self._log("info", f"🏁 Bỏ qua Hành Động Cuối trên '{emulator.name}' (ô 'Chỉ khi Hẹn Giờ' đang "
                                   f"bật, lượt này là chạy tay).", emulator_name=emulator.name)
            return
        self._run_post_run_steps(engine, emulator, ids, tag="🏁 Hành Động Cuối")

    @wg.single_window("run_pick_post_run_actions")
    def _pick_post_run_actions(self):
        """Popup DUY NHẤT liệt kê từng giả lập, mỗi giả lập soạn 1 DANH
        SÁCH BƯỚC có thứ tự (tái dùng popup '🎯 Chọn Hoạt Động' kèm '⚙
        Thao tác hệ thống' y hệt Hẹn Giờ, xem _open_multi_select_dialog
        ở dashboard_dialogs.py) - thay cho popup chọn 1-trong-4-mode ở
        bản trước."""
        if not getattr(self, "emulators", None):
            messagebox.showinfo("Chưa có giả lập",
                                 "Chưa quét được giả lập nào - bấm '🔄 Quét Giả Lập' rồi thử lại.")
            return

        mapping = getattr(self, "_post_run_steps_by_emulator", None)
        if mapping is None:
            mapping = {}
            self._post_run_steps_by_emulator = mapping

        accounts = account_manager.load_accounts()
        activity_items = [
            (t.get("id") or task_registry.make_task_id(t.get("file_json", "")), t.get("ten_hien_thi", "?"))
            for t in sorted(self.tasks, key=lambda e: (e.get("muc", ""), e.get("thu_tu", 0)))
        ]
        activity_group_of = {
            (t.get("id") or task_registry.make_task_id(t.get("file_json", ""))): (t.get("muc") or "")
            for t in self.tasks
        }
        # "Nhóm Hành Động" cũng chọn được như 1 Hoạt Động (xem cách dùng y
        # hệt ở dashboard_schedule.py::_open_schedule_manager).
        for g in activity_groups.load_groups():
            gid = f"{activity_groups.GROUP_PREFIX}{g.get('id')}"
            activity_items.append((gid, f"📦 {g.get('ten', '?')}"))
            activity_group_of[gid] = "📦 Nhóm Hành Động"

        win = ThemedToplevel(self.root)
        win.title("Chọn Hành Động Cuối Theo Giả Lập")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "run_pick_post_run_actions", default="480x520")
        wg.autosave(win, "run_pick_post_run_actions")
        _bind_esc_close(win)

        tk.Label(win, text="Mỗi giả lập soạn 1 CHUỖI BƯỚC (Hoạt Động thường xen kẽ Hành động hệ thống: Bật/"
                            "Tắt giả lập, Đăng Xuất, Đăng Nhập 1 TK cụ thể) tự chạy LẦN LƯỢT ĐÚNG THỨ TỰ ngay "
                            "sau khi giả lập đó chạy xong hết:",
                 bg=COL_PANEL, fg=COL_TEXT, font=("Segoe UI", 9, "bold"),
                 wraplength=440, justify="left").pack(anchor="w", padx=12, pady=(12, 6))

        # Soạn MỘT chuỗi bước rồi áp cho TẤT CẢ giả lập (khỏi soạn từng giả lập 1)
        RoundedButton(win, "📋 Soạn Chung Cho TẤT CẢ Giả Lập", command=lambda: _open_common_editor(),
                      bg=COL_BLUE, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold"),
                      padx=12, pady=5).pack(anchor="w", padx=12, pady=(0, 6))

        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=6)
        vbar.pack(side="right", fill="y", padx=(0, 6))

        def _on_wheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_wheel)
        win.bind("<Destroy>", lambda e: canvas.unbind_all("<MouseWheel>"))

        def _refresh_summary():
            if hasattr(self, "lbl_post_run_action"):
                self.lbl_post_run_action.config(text=self._post_run_action_summary_text())

        row_btns = {}

        def _btn_label(idx):
            n = len(mapping.get(str(idx)) or [])
            return f"🏁 Hành Động Cuối ({n} bước)" if n else "🏁 Hành Động Cuối (chưa soạn)"

        def _open_common_editor():
            """Soạn 1 chuỗi bước Hành Động Cuối rồi GHI cho tất cả giả lập đã quét (ghi đè chuỗi riêng của từng
            giả lập; có hỏi xác nhận nếu giả lập nào đang có chuỗi khác). Bản nháp ban đầu = chuỗi chung hiện tại
            nếu mọi giả lập đang giống nhau, không thì trống."""
            emus = list(self.emulators)
            lists = [list(mapping.get(str(e.index)) or []) for e in emus]
            initial = lists[0] if lists and all(x == lists[0] for x in lists) else []

            def _on_common_saved(chosen_ids):
                chosen = list(chosen_ids)
                n_diff = sum(1 for x in lists if x and x != chosen)
                if n_diff:
                    if not messagebox.askyesno(
                            "Ghi đè Hành Động Cuối?",
                            f"Có {n_diff} giả lập đang có Hành Động Cuối KHÁC.\n"
                            f"Áp chuỗi chung ({len(chosen)} bước) cho TẤT CẢ {len(emus)} giả lập và ghi đè?",
                            parent=win):
                        return
                for e in emus:
                    mapping[str(e.index)] = list(chosen)
                self._save_settings()
                for e in emus:
                    b = row_btns.get(e.index)
                    if b is not None:
                        b.set_text(_btn_label(e.index))
                _refresh_summary()
                self._log("info", f"🏁 Hành Động Cuối: đã áp chuỗi chung ({len(chosen)} bước) cho {len(emus)} giả lập.")

            self._open_steps_editor("Chọn Hành Động Cuối CHUNG cho TẤT CẢ giả lập (Hoạt Động + Hành động hệ thống)",
                                     initial, accounts, activity_items, activity_group_of, _on_common_saved)

        for e in self.emulators:
            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=3, padx=4)
            tk.Label(row, text=e.name, bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 9, "bold"),
                     width=16, anchor="w").pack(side="left", padx=8, pady=6)

            btn = RoundedButton(row, _btn_label(e.index), bg=COL_PURPLE, container_bg=COL_PANEL_ALT,
                                 font=("Segoe UI", 8, "bold"), padx=8, pady=3)
            btn.pack(side="right", padx=8, pady=4)
            row_btns[e.index] = btn

            def _open_editor(idx=e.index, btn=btn):
                self._open_post_run_steps_editor(idx, accounts, activity_items, activity_group_of,
                                                  on_saved=lambda: (btn.set_text(_btn_label(idx)), _refresh_summary()))
            btn.command = _open_editor

        RoundedButton(win, "Đóng", command=win.destroy, bg=COL_GREEN, container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=16, pady=6).pack(side="bottom", pady=10)

    def _open_steps_editor(self, title, current_ids, accounts, activity_items, activity_group_of, on_save):
        """Mở popup '🎯 Chọn Hoạt Động' kèm '⚙ Thao tác hệ thống' (dùng
        chung `_open_multi_select_dialog`, xem cách dựng `system_actions`
        y hệt ở dashboard_schedule.py::_open_schedule_manager) để soạn 1
        chuỗi bước có thứ tự - hàm TỔNG QUÁT, không tự lưu vào đâu cả, chỉ
        gọi `on_save(list_id_đã_chọn)` khi bấm Lưu - bên gọi tự quyết định
        lưu vào đâu (mapping theo GIẢ LẬP hay theo TỪNG LỊCH riêng, xem
        _open_post_run_steps_editor() bên dưới và
        dashboard_schedule.py::_open_schedule_final_action_editor())."""
        sys_extra_labels = {
            SYS_EMU_ON: "🟢 Bật giả lập",
            SYS_EMU_OFF: "🔴 Tắt giả lập",
            SYS_LOGOUT: "🚪 Đăng xuất tài khoản",
        }
        sys_extra_labels.update({
            f"{SYS_LOGIN_PREFIX}{a.get('id')}":
                f"🔑 Đăng nhập tài khoản: {a.get('ten_hien_thi') or a.get('username') or a.get('id')}"
            for a in accounts
        })

        def _sys_action_login(add_fn):
            if not accounts:
                messagebox.showwarning("Chưa có tài khoản",
                                        "Chưa có Tài Khoản nào - hãy thêm ở '👥 Quản Lý Tài Khoản' trước.",
                                        parent=self.root)
                return
            acc_by_id = {a.get("id"): a for a in accounts}
            acc_choices = [(a.get("id"), a.get("ten_hien_thi") or a.get("username") or a.get("id"))
                           for a in accounts]

            def _on_pick(acc_id):
                acc = acc_by_id.get(acc_id)
                if not acc:
                    return
                iid = f"{SYS_LOGIN_PREFIX}{acc_id}"
                label = f"🔑 Đăng nhập tài khoản: {acc.get('ten_hien_thi') or acc.get('username') or acc_id}"
                add_fn(iid, label)

            self._open_single_select_dialog(self.root, "Chọn tài khoản để Đăng Nhập", acc_choices, _on_pick)

        system_actions = [
            ("🟢 Bật giả lập", lambda add_fn: add_fn(SYS_EMU_ON, "🟢 Bật giả lập")),
            ("🔴 Tắt giả lập", lambda add_fn: add_fn(SYS_EMU_OFF, "🔴 Tắt giả lập")),
            ("🚪 Đăng xuất tài khoản", lambda add_fn: add_fn(SYS_LOGOUT, "🚪 Đăng xuất tài khoản")),
            ("🔑 Đăng nhập tài khoản", _sys_action_login),
        ]

        self._open_multi_select_dialog(
            self.root, title, activity_items, list(current_ids or []), on_save,
            group_of=activity_group_of, allow_duplicates=True,
            system_actions=system_actions, extra_labels=sys_extra_labels, geo_key=wg.PICK_ACTIVITIES)

    def _open_post_run_steps_editor(self, emulator_index, accounts, activity_items, activity_group_of, on_saved=None):
        """Soạn Hành Động Cuối GỘP THEO GIẢ LẬP (self._post_run_steps_by_emulator) -
        wrapper mỏng quanh _open_steps_editor()."""
        mapping = getattr(self, "_post_run_steps_by_emulator", None)
        if mapping is None:
            mapping = {}
            self._post_run_steps_by_emulator = mapping
        current = mapping.get(str(emulator_index)) or []

        def _on_save(chosen_ids):
            mapping[str(emulator_index)] = list(chosen_ids)
            self._save_settings()
            if on_saved:
                on_saved()

        self._open_steps_editor("Chọn Hành Động Cuối (Hoạt Động + Hành động hệ thống)", current, accounts,
                                 activity_items, activity_group_of, _on_save)

    def _exec_entry(self, engine, emulator, entry, preset_vars, tracked, context_label=None, event=False,
                    notify_run=None, account_label=None):
        self._make_stop_checker(emulator.index, event=event)()   # đang tạm dừng -> chưa bắt đầu Hoạt Động
        task_id = entry.get("id") or task_registry.make_task_id(entry.get("file_json", ""))
        name = entry.get("ten_hien_thi", task_id)
        file_path = entry.get("file_json")

        # `context_label` (tuỳ chọn): mô tả NGẮN gọn đang chạy trong bối
        # cảnh nào - vd '⏰ Đá Gà - Tài khoản thứ 5/8 - Hân' hoặc '👥 Xoay
        # Vòng - Tài khoản thứ 2/3 - Clone01' - được ghép sẵn vào các dòng
        # Nhật Ký của tác vụ này (bên dưới) để lúc xem Nhật Ký thời gian
        # thực BIẾT NGAY đang chạy tác vụ nào, của lịch hẹn giờ/xoay vòng
        # nào, và đang ở tài khoản thứ mấy - trùng tên - trong danh sách.
        # Chỉ áp dụng cho các nơi CÓ xoay vòng tài khoản (xem nơi gọi ở
        # dashboard_accounts.py/dashboard_schedule.py); các nơi khác gọi
        # _exec_entry() như cũ (không truyền context_label) thì log vẫn
        # như trước, không đổi gì.
        prefix = f"[{context_label}] " if context_label else ""
        # Có gửi Telegram "bắt đầu/hoàn thành/lỗi" cho lượt chạy này không: mặc định
        # theo `tracked` (Hoạt Động chính); các nơi chạy Hoạt Động mà tracked=False
        # (vd Hẹn Giờ) truyền notify_run=True. Đăng nhập/đăng xuất/Tự Login thì KHÔNG gửi.
        do_notify = tracked if notify_run is None else notify_run
        ctx_txt = f" [{context_label}]" if context_label else ""

        # Ghi nhận kết quả lượt chạy này cho tin Telegram "Xong toàn bộ phiên" (xem session_report.py):
        # chạy cái gì, trên giả lập nào, TÀI KHOẢN nào, từ lúc nào tới lúc nào. `account_label` (tuỳ
        # chọn) do nơi gọi truyền khi biết tên tài khoản mà không có context_label (vd Log Nhanh);
        # không có thì lấy từ context_label (xoay vòng/hẹn giờ), rồi tới tài khoản app đăng nhập gần nhất.
        t_start = time.time()
        acc_name, acc_is_last = session_report.REPORT.resolve_account(
            emulator.index, context_label, account_label)
        acc_line = f"\n👤 Tài khoản: {acc_name}{' (gần nhất)' if acc_is_last else ''}" \
            if (acc_name and not context_label) else ""
        hang_attempt = 0

        def _rec(status, note=""):
            if event:   # 🎁 Sự Kiện chạy lặp suốt ngày, không thuộc "phiên"
                return
            session_report.REPORT.add(emulator.index, emulator.name, name, t_start, time.time(), status,
                                      account=acc_name, account_is_last=acc_is_last, note=note)

        # Bất kỳ Hoạt Động nào chạy = bước liền trước KHÔNG còn là "Đăng Xuất"
        # hệ thống (xem _exec_system_action: Đăng Nhập ngay sau Đăng Xuất thì
        # không chạy auto_login xen giữa).
        getattr(self, "_prev_sys_loai", {}).pop(emulator.index, None)

        # Dòng trạng thái CỐ ĐỊNH (self.lbl_current_task, KHÔNG cuộn mất
        # như log thường) - hiển thị NGAY đang chạy tác vụ nào, TRÊN GIẢ
        # LẬP nào, kèm bối cảnh lịch hẹn giờ/xoay vòng + tài khoản thứ mấy
        # nếu có. LUÔN có tên giả lập trong status_text (kể cả khi có
        # context_label) - trước đây nhánh có context_label KHÔNG kèm tên
        # giả lập, nên khi 2+ giả lập cùng chạy song song 1 lịch/xoay vòng,
        # dòng trạng thái gộp (xem _set_current_task_status) hiện 2 đoạn y
        # hệt nhau về nội dung, KHÔNG cách nào biết đoạn nào của giả lập
        # nào - phải tự đoán qua Nhật Ký cuộn liên tục.
        status_text = f"[{emulator.name}] {context_label} → {name}" if context_label \
            else f"{name} (trên {emulator.name})"
        self._set_current_task_status(emulator.name, status_text)

        # Dòng trạng thái nhỏ cho popup "🪟 Popup Dừng/Tạm Dừng" (dashboard_popup_ctl.py): ĐÚNG bước đang chạy
        # + 'TK i/n' (lấy từ context_label của Xoay Vòng/Hẹn Giờ). Tự Login/Đăng nhập/Đăng xuất cũng hiện
        # (trước đây bị bỏ qua nên popup chỉ hiện 'Đang chuẩn bị...' hoặc tên Hoạt Động cũ); các bước này
        # không có 'TK i/n' riêng thì giữ lại TK của bước trước, Đăng nhập kèm tên tài khoản nếu biết.
        if not hasattr(self, "_ctl_status"):
            self._ctl_status = {}
        _m_acc = re.search(r"Tài khoản thứ (\d+)/(\d+)", context_label or "")
        _acc = (_m_acc.group(1), _m_acc.group(2)) if _m_acc else None
        _sys_label = {"auto_login": "🔐 Tự Login", "account_login": "🔑 Đăng nhập",
                      "account_logout": "🚪 Đăng xuất"}.get(task_id)
        if _sys_label:
            if _acc is None:
                _acc = (self._ctl_status.get(emulator.index) or {}).get("acc")
            _m_name = re.search(r"Tài khoản thứ \d+/\d+ - (.+)$", context_label or "")
            _acc_name = _m_name.group(1) if _m_name else (account_label or "")
            _ctl_task = f"{_sys_label}: {_acc_name}" if (task_id == "account_login" and _acc_name) else _sys_label
        else:
            _ctl_task = name
        self._ctl_status[emulator.index] = {"task": _ctl_task, "acc": _acc, "ctx": context_label or ""}

        # THÊM ĐOẠN NÀY VÀO ĐẦU HÀM _exec_entry:
        if not file_path or not os.path.exists(file_path):
            if file_path:
                base_name = os.path.basename(file_path)
                local_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks", base_name)
                if os.path.exists(local_path):
                    file_path = local_path

        if tracked:
            self._bump_task_progress(task_id, "running")
            self._note_task_activity(task_id, emulator.name, "running", t_start=t_start)
        self._log("info", f"{prefix}── Bắt đầu tác vụ: {name} ──", emulator_name=emulator.name)

        if not file_path or not os.path.exists(file_path):
            self._log("error", f"{prefix}Không tìm thấy file kịch bản: {file_path}", emulator_name=emulator.name)
            if tracked:
                self._bump_task_progress(task_id, "error")
                self._note_task_activity(task_id, emulator.name, "error", note="không thấy file kịch bản")
            _rec("error", "không tìm thấy file kịch bản")
            if do_notify:
                notifier.notify("task_error", f"⚠️ Tác vụ '{name}' trên '{emulator.name}'{ctx_txt}: không tìm thấy file kịch bản.",
                                key=f"err:{emulator.index}:{task_id}")
            return False

        # Watchdog (health_watchdog.py): phát hiện màn hình ĐỨNG IM / văng khỏi game / hộp thoại ANR.
        # Đi kèm Hoạt Động thường; Tự Login/đăng nhập/đăng xuất thì TẠM NGƯNG (ở launcher là bình thường).
        wd = None
        wd_owner = False
        wd_paused = False
        t_start = time.time()
        if do_notify:
            notifier.notify("task_start",
                            f"▶️ Bắt đầu '{name}' trên giả lập '{emulator.name}'{ctx_txt}{acc_line}\n🕐 Lúc: {notifier.fmt_time(t_start)}",
                            force=True)

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                steps = json.load(f)
            hang_attempt = 0
            # Phát hiện giả lập bị TẮT/đóng giữa chừng bằng cách hỏi trực tiếp
            # ldconsole (theo index - vẫn đúng sau khi `emulator` bị thay bằng
            # bản mới ở vòng phục hồi bên dưới), rồi dùng lại luồng `hung`.
            _emu_idx = emulator.index
            engine.alive_checker = lambda _i=_emu_idx: self._emulator_process_alive(_i)

            wd = getattr(engine, "_watchdog", None)
            if task_id in ("auto_login", "account_login", "account_logout"):
                if wd is not None:
                    wd.pause()
                    wd_paused = True
            elif wd is None:
                cfg = self._watchdog_cfg()
                if cfg.get("enabled", True):
                    wd = health_watchdog.HealthWatchdog(
                        engine.adb, cfg,
                        log=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name),
                        suspended=lambda _i=_emu_idx, _ev=event: self._is_pause_requested(_i, event=_ev),
                        game_pkg=lambda _i=_emu_idx: self._game_pkg_for(_i),
                        on_learn=lambda pkg, _i=_emu_idx: self._learn_game_pkg(_i, pkg))
                    engine._watchdog = wd
                    wd.start()
                    wd_owner = True
            while True:
                engine.reset_variables()
                engine.apply_preset_vars(preset_vars)
                engine.execute_steps(steps, is_root=True)

                # Giả lập bị tắt đúng lúc/ngay sau bước cuối -> engine chưa kịp
                # hỏi alive_checker: kiểm tra lại 1 lần, tránh báo "Hoàn thành" oan.
                if (not getattr(engine.adb, "hung", False)
                        and not self._is_stop_requested(emulator.index, event=event)
                        and not self._emulator_process_alive(emulator.index)):
                    engine.adb.mark_hung("giả lập đã bị tắt/đóng giữa lúc đang chạy")

                # Giả lập TREO giữa lúc chạy (adb_helper đặt cờ `hung`, engine tự
                # dừng) -> tự khởi động lại rồi chạy lại TỪ ĐẦU Hoạt Động này.
                # Chạy lại từ đầu (không nối tiếp giữa chừng) vì kịch bản có
                # biến/nhãn/vòng lặp - nối tiếp dễ sai trạng thái.
                if not getattr(engine.adb, "hung", False):
                    break
                if self._is_stop_requested(emulator.index, event=event):
                    break
                hang_attempt += 1
                new_emu = None
                if hang_attempt <= self.MAX_HANG_RETRIES:
                    if wd is not None:
                        wd.pause()
                    try:
                        new_emu = self._recover_hung_emulator(engine, emulator, name, hang_attempt, prefix)
                    finally:
                        if wd is not None:
                            wd.resume()
                if new_emu is None:
                    if tracked:
                        self._bump_task_progress(task_id, "error")
                        self._note_task_activity(task_id, emulator.name, "error", note="giả lập treo, không cứu được")
                    self._log("error", f"{prefix}Bỏ cuộc tác vụ '{name}': giả lập treo và không phục hồi được.",
                               emulator_name=emulator.name)
                    _rec("error", "giả lập treo, không cứu được")
                    notifier.notify(
                        "emu_recover_failed",
                        f"❌ Giả lập '{emulator.name}' treo và KHÔNG cứu được khi chạy '{name}'"
                        f" (đã thử {min(hang_attempt, self.MAX_HANG_RETRIES)} lần). Cần can thiệp thủ công.",
                        key=f"giveup:{emulator.index}")
                    return False
                emulator = new_emu
                login_entry = getattr(self, "_login_by_emu", {}).get(emulator.index)
                # Ngoài luồng CHẠY tay (nơi duy nhất ghi _login_by_emu) - Hẹn Giờ, Xoay Vòng
                # Tài Khoản, Nhóm Hành Động, Hành Động Cuối, Sự Kiện... đều gọi thẳng
                # _exec_entry nên trước đây sau khi mở lại game/giả lập bị văng thì chạy lại
                # tác vụ NGAY mà KHÔNG đăng nhập lại (kẹt ở màn hình chờ/đăng nhập). Nay nếu ô
                # 'Tự Login' đang bật thì tự tìm Hoạt Động 'auto_login' để chạy lại ở mọi luồng.
                if (login_entry is None and task_id != "auto_login"
                        and self._auto_login_enabled(emulator)):
                    login_entry = task_registry.find_task(self.tasks, "auto_login")
                    if login_entry is None:
                        self._log("warn", f"{prefix}Đã bật 'Tự Login' nhưng chưa có Hoạt Động 'auto_login' "
                                           f"- không đăng nhập lại được sau khi mở lại game.",
                                   emulator_name=emulator.name)
                if login_entry is not None and login_entry is not entry:
                    self._log("info", f"{prefix}Chạy lại Tự Login sau khi khởi động lại giả lập...",
                               emulator_name=emulator.name)
                    ok_relogin = self._exec_entry(engine, emulator, login_entry, preset_vars=None, tracked=False,
                                                   context_label=context_label, event=event)
                    if getattr(engine.adb, "hung", False):
                        continue  # chính Tự Login lại treo -> vòng sau tự phục hồi tiếp
                    if not ok_relogin and not self._is_stop_requested(emulator.index, event=event):
                        self._log("warn", f"{prefix}Tự Login thất bại (chưa vào được game) sau khi mở lại - "
                                           f"vẫn chạy lại '{name}'.", emulator_name=emulator.name)

            if self._is_stop_requested(emulator.index, event=event):
                if tracked:
                    self._bump_task_progress(task_id, "stopped")
                    self._note_task_activity(task_id, emulator.name, "stopped")
                self._log("warn", f"{prefix}Tác vụ '{name}' bị dừng giữa chừng (thủ công).", emulator_name=emulator.name)
                _rec("stopped", "bị dừng thủ công")
                return False

            # XÁC NHẬN HOÀN THÀNH THẬT (xem _result_verdict): kịch bản chạy hết chưa chắc đã làm được việc
            # (wait_image mặc định chỉ cảnh báo rồi chạy tiếp). Nếu kịch bản có đặt biến `ket_qua` thì
            # 0 = KHÔNG thấy dấu hiệu hoàn thành -> báo "chưa xác nhận", KHÔNG ghi nhớ đã xong.
            verdict = self._result_verdict(engine)
            if verdict is False:
                if tracked:
                    self._bump_task_progress(task_id, "error")
                    self._note_task_activity(task_id, emulator.name, "error", note="chưa xác nhận được hoàn thành")
                self._log("warn", f"{prefix}⚠ Tác vụ '{name}' chạy hết nhưng KHÔNG xác nhận được đã hoàn thành "
                                   f"(biến '{self.RESULT_VAR}' = {engine.variables.get(self.RESULT_VAR)!r}).",
                           emulator_name=emulator.name)
                _rec("error", "chạy hết nhưng chưa xác nhận được hoàn thành")
                if do_notify:
                    shot = None
                    try:
                        if notifier.wants_photo("task_error"):
                            shot = notifier.encode_jpeg(engine.adb.screencap_fast())
                    except Exception:
                        shot = None
                    t_end = time.time()
                    notifier.notify("task_error",
                                    f"⚠️ '{name}' trên '{emulator.name}'{ctx_txt}: chạy hết kịch bản nhưng "
                                    f"KHÔNG xác nhận được đã hoàn thành.{acc_line}\n"
                                    f"🕐 Bắt đầu: {notifier.fmt_time(t_start)}\n"
                                    f"🏁 Hết: {notifier.fmt_time(t_end)}\n"
                                    f"⏱ Mất: {notifier.fmt_duration(t_end - t_start)}",
                                    key=f"unverified:{emulator.index}:{task_id}", photo_jpeg=shot)
                return False

            if tracked:
                self._bump_task_progress(task_id, "done")
                self._note_task_activity(task_id, emulator.name, "done")
                run_state.mark_done(task_id, emulator.name)
            self._log("success", f"{prefix}Hoàn thành tác vụ: {name}"
                                 + (" (đã xác nhận)" if verdict is True else ""), emulator_name=emulator.name)
            _done_notes = []
            if hang_attempt:
                _done_notes.append(f"treo, đã chạy lại {min(hang_attempt, self.MAX_HANG_RETRIES)} lần")
            if verdict is True:
                _done_notes.append("đã xác nhận")
            _rec("done", ", ".join(_done_notes))
            if task_id == "account_login" and acc_name and not acc_is_last:
                session_report.REPORT.set_last_account(emulator.index, acc_name)
            if do_notify:
                t_end = time.time()
                notifier.notify("task_done",
                                f"✅ Hoàn thành '{name}' trên giả lập '{emulator.name}'{ctx_txt}{acc_line}\n"
                                f"🕐 Bắt đầu: {notifier.fmt_time(t_start)}\n"
                                f"🏁 Xong: {notifier.fmt_time(t_end)}\n"
                                f"⏱ Mất: {notifier.fmt_duration(t_end - t_start)}",
                                force=True)
            return True

        except (BreakGroupSignal, ContinueGroupSignal):
            if tracked:
                self._bump_task_progress(task_id, "done")
                self._note_task_activity(task_id, emulator.name, "done")
                run_state.mark_done(task_id, emulator.name)
            self._log("warn", f"{prefix}Tác vụ '{name}' kết thúc sớm do break/continue nằm ngoài GROUP.",
                       emulator_name=emulator.name)
            _rec("done", "kết thúc sớm (break/continue ngoài GROUP)")
            return True
        except Exception as e:
            if tracked:
                self._bump_task_progress(task_id, "error")
                self._note_task_activity(task_id, emulator.name, "error", note=str(e).replace("\n", " "))
            self._log("error", f"{prefix}Lỗi khi chạy '{name}': {e}", emulator_name=emulator.name)
            _rec("error", f"lỗi: {str(e)[:80]}")
            if do_notify:
                shot = None
                try:
                    if notifier.wants_photo("task_error"):
                        shot = notifier.encode_jpeg(engine.adb.screencap_fast())
                except Exception:
                    shot = None
                notifier.notify("task_error", f"⚠️ Tác vụ '{name}' trên '{emulator.name}'{ctx_txt} bị LỖI lúc {notifier.fmt_time()}"
                                f" (chạy được {notifier.fmt_duration(time.time() - t_start)}):\n{e}",
                                key=f"err:{emulator.index}:{task_id}", photo_jpeg=shot)
            return False
        finally:
            if wd is not None:
                if wd_owner:
                    wd.stop()
                    engine._watchdog = None
                elif wd_paused:
                    wd.resume()

    # Số lần tối đa tự khởi động lại giả lập + chạy lại 1 Hoạt Động khi bị treo.
    MAX_HANG_RETRIES = 2

    # ----- XÁC NHẬN HOÀN THÀNH THẬT của 1 Hoạt Động -----
    # Kịch bản tự BÁO KẾT QUẢ bằng 1 biến tên RESULT_VAR ('ket_qua'). CÁCH DỄ NHẤT: thêm bước
    # 🏁 "Xác Nhận Hoàn Thành" (action verify_done) ở cuối kịch bản, chọn NHIỀU ảnh dấu hiệu xong
    # (popup "Nhận thành công", nút Nhận đã xám...) - thấy bất kỳ ảnh nào -> ket_qua = 1, không thấy -> 0.
    # (Cách thủ công tương đương: wait_image + SET_VAR ket_qua = 1/0 bằng on_fail=skip_to_label.)
    # Kịch bản KHÔNG đặt biến này thì chạy y như cũ (chạy hết = hoàn thành).
    RESULT_VAR = LogicEngine.RESULT_VAR   # = "ket_qua", cùng tên với bước 🏁 verify_done của engine
    _RESULT_FAIL_WORDS = ("", "0", "false", "no", "fail", "failed", "loi", "lỗi", "that bai", "thất bại",
                          "khong", "không")

    @classmethod
    def _result_verdict(cls, engine):
        """None = kịch bản không báo kết quả (giữ hành vi cũ); True = đã xác nhận hoàn thành;
        False = chạy hết nhưng KHÔNG xác nhận được. Không bao giờ ném lỗi."""
        try:
            variables = getattr(engine, "variables", None) or {}
            if cls.RESULT_VAR not in variables:
                return None
            val = variables[cls.RESULT_VAR]
            if isinstance(val, bool):
                return val
            if isinstance(val, (int, float)):
                return val != 0
            txt = str(val).strip().lower()
            try:
                return float(txt) != 0
            except ValueError:
                return txt not in cls._RESULT_FAIL_WORDS
        except Exception:
            return None

    def _emulator_process_alive(self, emulator_index):
        """False CHỈ KHI chắc chắn tiến trình giả lập `emulator_index` đã tắt
        (ldconsole list2 báo pid <= 0). Không có ldconsole / không tra được /
        lỗi -> True (coi như còn sống, tránh báo oan)."""
        try:
            mgr = self.emu_manager
            if not mgr.has_ldconsole():
                return True
            info = mgr.find_by_index(emulator_index)
            if info is None:
                return True
            return bool(info.running)
        except Exception:
            return True

    # ----- cấu hình + package game cho watchdog (xem health_watchdog.py) -----
    def _watchdog_cfg(self):
        """Cấu hình watchdog = mặc định + khoá "watchdog" trong data/dashboard_settings.json."""
        cfg = dict(health_watchdog.DEFAULT_CFG)
        try:
            cfg.update((getattr(self, "_settings", None) or {}).get("watchdog") or {})
        except Exception:
            pass
        return cfg

    def _game_pkg_for(self, emulator_index):
        """Package game của giả lập: đặt cứng ở settings, hoặc đã tự học; None nếu chưa biết."""
        fixed = str(self._watchdog_cfg().get("game_package") or "").strip()
        if fixed:
            return fixed
        return getattr(self, "_game_pkg_by_emu", {}).get(emulator_index)

    def _learn_game_pkg(self, emulator_index, pkg):
        self._game_pkg_by_emu = getattr(self, "_game_pkg_by_emu", {})
        if self._game_pkg_by_emu.get(emulator_index) != pkg:
            self._game_pkg_by_emu[emulator_index] = pkg
            self._log("info", f"🎮 Watchdog: nhận diện package game của giả lập #{emulator_index} = {pkg}")

    def _soft_recover_game(self, adb, emulator, name, kind, prefix=""):
        """Phục hồi NHẸ khi game đơ/văng/ANR mà giả lập + adb vẫn sống: force-stop rồi mở lại game
        (không khởi động lại cả giả lập). True nếu đã mở lại game; False -> nơi gọi phải khởi động
        lại giả lập (không biết package game, adb không trả lời, hoặc mở game thất bại)."""
        elog = lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        pkg = self._game_pkg_for(emulator.index)
        if not pkg:
            elog("warn", f"{prefix}Chưa biết package game (chưa tự học được) - không mở lại game được; "
                         f"có thể đặt cứng ở dashboard_settings.json -> watchdog.game_package.")
            return False
        out, _err, rc = adb.run_cmd_full(["shell", "echo", "alive"], timeout=8)
        if rc != 0 or "alive" not in out:
            elog("warn", f"{prefix}adb không trả lời - phải khởi động lại giả lập.")
            return False
        elog("warn", f"{prefix}Đang đóng và mở lại game ({pkg}) - lý do: {kind}...")
        adb.run_cmd_full(["shell", "am", "force-stop", pkg], timeout=15)
        time.sleep(2)
        out, err, rc = adb.run_cmd_full(
            ["shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"], timeout=20)
        if rc != 0 or "No activities found" in (out + err) or "monkey aborted" in (out + err):
            elog("warn", f"{prefix}Không mở lại được game ({pkg}): {(out + err).strip()[:100]}")
            return False
        adb.reset_health()
        time.sleep(3)
        self._wait_after_boot_for_autologin(emulator)
        adb.reset_health()
        return True

    def _recover_hung_emulator(self, engine, emulator, name, attempt, prefix=""):
        """Phục hồi giả lập vừa bị phát hiện TREO giữa lúc chạy `name`.
        Trả về EmulatorInfo MỚI (đã sẵn sàng, adb đã gắn lại) hoặc None nếu
        không cứu được. Lần 1: nếu adb vẫn trả lời thì chỉ thử lại; từ lần 2
        (hoặc khi adb không trả lời) TẮT HẲN rồi bật lại giả lập."""
        adb = engine.adb
        reason = getattr(adb, "last_fail_reason", None) or "adb không phản hồi"
        elog = lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        elog("error", f"{prefix}🧊 Giả lập '{emulator.name}' TREO khi chạy '{name}' ({reason}) "
                      f"- phục hồi lần {attempt}/{self.MAX_HANG_RETRIES}...")
        notifier.notify("emu_hung",
                        f"🧊 Giả lập '{emulator.name}' treo khi chạy '{name}'.\nLý do: {reason}\n"
                        f"Đang tự khởi động lại (lần {attempt}/{self.MAX_HANG_RETRIES}).",
                        key=f"hung:{emulator.index}")
        kind = getattr(adb, "hung_kind", None)
        game_kind = kind in ("frozen", "left_game", "anr")
        if game_kind and attempt == 1:
            # Lần 1 với lỗi ở phía GAME: chỉ đóng/mở lại game, không khởi động lại cả giả lập.
            if self._soft_recover_game(adb, emulator, name, kind, prefix):
                elog("success", f"{prefix}✅ Đã mở lại game trên '{emulator.name}' - chạy lại '{name}' từ đầu.")
                notifier.notify("emu_restarted",
                                f"✅ Đã mở lại game trên '{emulator.name}' (lý do: {kind}), chạy lại '{name}' từ đầu.",
                                key=f"restarted:{emulator.index}")
                return emulator
        try:
            mgr = self.emu_manager
            forced = False
            if attempt >= 2 or game_kind:
                info = mgr.find_by_index(emulator.index)
                if info is not None and mgr.is_ready(info):
                    forced = True
                    # Lần 1 chỉ thử lại mà vẫn treo dù adb có trả lời -> ép TẮT HẲN
                    # (ensure_running() sẽ trả về ngay nếu thấy giả lập "đang sẵn sàng").
                    mgr.quit_and_wait_stopped(emulator.index, on_log=elog)
            ready, _auto = mgr.ensure_running(emulator.index, timeout=120, on_log=elog)
        except Exception as e:
            elog("error", f"{prefix}Lỗi khi phục hồi giả lập: {e}")
            return None
        if not ready:
            return None
        # reset_health() LÊN TRƯỚC và nằm riêng: nếu 1 bước gắn lại bên dưới ném
        # lỗi mà cờ `hung` vẫn còn True thì lượt chạy lại sẽ dừng ngay bước đầu.
        adb.device_id = ready.adb_serial
        adb.reset_health()
        for _step in (adb.turbo_reset, adb.update_resolution,
                      lambda: self._wait_after_boot_for_autologin(ready)):
            try:
                _step()  # (cuối) chờ thêm cho game/launcher ổn định sau boot (ô 'Chờ boot')
            except Exception as e:
                elog("warn", f"{prefix}Phục hồi xong nhưng gắn lại ADB gặp lỗi: {e}")
        adb.reset_health()  # update_resolution/chờ boot có thể vừa ghi nhận thất bại
        if _auto or forced:
            elog("success", f"{prefix}✅ Đã khởi động lại '{ready.name}' - chạy lại '{name}' từ đầu.")
            notifier.notify("emu_restarted",
                            f"✅ Đã khởi động lại '{ready.name}', chạy lại '{name}' từ đầu (lần {attempt}).",
                            key=f"restarted:{emulator.index}")
        else:
            elog("warn", f"{prefix}Giả lập '{ready.name}' vẫn phản hồi ADB nên chưa khởi động lại - "
                         f"thử chạy lại '{name}' từ đầu (nếu còn treo, lần sau sẽ tắt hẳn rồi bật lại).")
        return ready

    def _on_emulator_thread_done(self, emulator_index=None):
        if emulator_index is not None:
            session_journal.end(emulator_index)      # phiên kết thúc bình thường -> không cần "chạy tiếp"
            self._clear_account_switch(emulator_index)   # ⭐ hết phiên -> xoá cờ 'đã đổi tài khoản'
            self._busy_emulator_indexes.discard(emulator_index)
            self._no_login_emus.discard(emulator_index)   # hết lượt -> hết hiệu lực 'Không Tự Login (lượt này)'
            # Dọn cờ dừng/tạm dừng RIÊNG của đúng giả lập này - luồng đã kết
            # thúc nên cờ cũ không còn ý nghĩa gì, để lại có thể khiến lượt
            # chạy KẾ TIẾP trên cùng giả lập này bị coi là "đã bị dừng" ngay
            # từ đầu một cách oan uổng.
            self.stop_flags.pop(emulator_index, None)
            self.pause_flags.pop(emulator_index, None)
            self._clear_current_task_for_index(emulator_index)
            session_report.REPORT.close(emulator_index)   # các lượt của giả lập này thuộc tin "xong phiên"
            self._after_emulator_freed(emulator_index)
        self.active_threads = max(0, self.active_threads - 1)
        if self.active_threads == 0:
            self._on_finish_all()
        else:
            self._update_status_label()

    def _update_status_label(self):
        parts = []
        if self.active_threads > 1:
            parts.append(f"Đang chạy đa luồng ({self.active_threads} luồng)")
        elif self.active_threads == 1:
            parts.append("Đang chạy...")
        if self._active_schedule_count:
            parts.append(f"⏰ {self._active_schedule_count} lịch hẹn giờ đang chạy nền")
        if self.program_paused:
            parts.insert(0, f"⏸ ĐANG TẠM DỪNG ({self._queue_total_count()} lượt chờ)")
        self.lbl_status.config(text="Trạng thái: " + (" | ".join(parts) if parts else "Sẵn sàng"))

    def _on_finish_all(self):
        self._no_login_emus.clear()   # chốt an toàn: 'Không Tự Login (lượt này)' không bao giờ sót sang lượt sau
        self.is_running = False
        self.btn_run.set_state("normal")
        self._refresh_run_control_buttons()
        self._update_status_label()
        self._log("info", "══════ Kết thúc phiên chạy ══════")
        # Tin tổng kết: chạy cái gì, giả lập nào, tài khoản nào, mất bao lâu (xem session_report.py).
        # force=True: mỗi phiên đều phải có tin riêng (trước đây 2 phiên sát nhau bị chống-ngập nuốt mất).
        notifier.notify("all_done", session_report.format_report(session_report.REPORT.drain()),
                        key="all_done", force=True)

