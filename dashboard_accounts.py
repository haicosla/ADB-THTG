"""
dashboard_accounts.py — Xoay Vòng Tài Khoản: chạy lần lượt nhiều tài khoản trên CÙNG 1 giả lập (đăng xuất - đổi - đăng nhập - chạy các Hoạt Động đã chọn), và cửa sổ 'Quản Lý Tài Khoản' (thêm/sửa/xoá tài khoản, lọc theo Nhóm).

Đây là 1 phần của class DashboardApp (xem dashboard.py), tách riêng thành
1 Mixin theo chức năng để dễ đọc/sửa - mọi tham chiếu "self." trong file
này trỏ vào cùng 1 instance DashboardApp như khi mọi hàm còn nằm chung
1 file (không đổi hành vi, chỉ tổ chức lại code).
"""

import json
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

import window_geometry as wg

from adb_helper import ADBHelper
from logic_engine import LogicEngine
from window_finder import WindowFinder
import task_registry
import activity_groups
import session_report
import session_journal
import account_manager
from dashboard_theme import *
from dashboard_widgets import RoundedButton, DarkCheck, FlowBar, _bind_esc_close, ThemedToplevel


class AccountsMixin:
    # ================= CHẠY XOAY VÒNG TÀI KHOẢN (tự bật giả lập + đổi tài khoản) =================
    def _start_run_with_accounts(self, selected, selected_emulators, preset_vars=None):
        self.accounts = account_manager.load_accounts()

        # KHÔNG loại giả lập đang bận ở bước này nữa - vẫn cho người dùng
        # gán Tài khoản cho MỌI giả lập đã tick ở màn hình chính (kể cả
        # đang bận), rồi mới tách phần bận ra XẾP HÀNG CHỜ ở
        # _launch_run_with_accounts (sau khi đã có đủ assignment gán cho
        # từng giả lập) thay vì loại âm thầm ngay từ đầu.

        # Tài khoản không còn gán cố định theo giả lập (xem account_manager.py)
        # - trước khi chạy, mở popup để CHỌN THỦ CÔNG tài khoản xoay vòng cho
        # TỪNG giả lập đã tick sẵn ở màn hình chính. Để trống 1 giả lập =
        # chạy các tác vụ đã tick 1 lần trên giả lập đó, không xoay vòng.
        account_items = [(a.get("id"), a.get("ten_hien_thi") or a.get("username") or a.get("id"))
                         for a in self.accounts]
        account_group_of = {a.get("id"): (a.get("nhom") or "") for a in self.accounts}
        # Popup liệt kê TẤT CẢ giả lập (kể cả đang TẮT, ghi rõ "(đang tắt)") và ô tick của từng dòng GIỐNG HỆT ô tick
        # ở thanh Giả lập bên ngoài: tick ngoài = tick trong hộp, không tick ngoài = không tick trong hộp. `current` chỉ chứa
        # giả lập đang tick (key có mặt = được tick sẵn, xem _open_gan_may_tk_dialog). Người dùng vẫn đổi tick trong hộp được
        # (chỉ áp dụng cho lượt chạy này, không đổi ô tick ở màn hình chính).
        all_emulators = list(self.emulators)
        for e in selected_emulators:                      # phòng hờ: giả lập đang tick mà không còn trong danh sách quét
            if all(e.index != x.index for x in all_emulators):
                all_emulators.append(e)
        selected_idx = {e.index for e in selected_emulators}
        emulator_items = [(e.index, f"#{e.index} - {e.name}" + ("" if e.running else " (đang tắt)")) for e in all_emulators]
        current = {e.index: [] for e in all_emulators if e.index in selected_idx}

        def _on_confirm(assignment):
            # Popup có ô tick từng giả lập: bỏ tick = KHÔNG chạy giả lập đó lượt này (chỉ loại khỏi lượt chạy
            # hiện tại, không đổi ô tick ở màn hình chính). `assignment` chỉ chứa các giả lập còn được tick.
            kept = [e for e in all_emulators if e.index in assignment]
            if not kept:
                messagebox.showwarning("Lưu ý", "Bạn đã bỏ tick tất cả giả lập - không có gì để chạy.")
                return
            self._launch_run_with_accounts(selected, kept, assignment, preset_vars)

        self._open_gan_may_tk_dialog(
            self.root, "Chọn Tài Khoản xoay vòng cho từng giả lập", emulator_items, account_items,
            account_group_of, current, _on_confirm, allow_toggle_emulator=True,
            intro_text="Ô tick của từng giả lập dưới đây GIỐNG HỆT ô tick ở màn hình chính (giả lập đang tắt cũng hiện, "
                       "ghi '(đang tắt)'). Đổi tick ở đây chỉ áp dụng cho lượt chạy này, không đổi ô tick ở màn hình chính "
                       "(vd tick 4 nhưng chỉ chạy 2). Bấm '👤 Chọn TK' để chọn tài khoản xoay vòng "
                       "cho TỪNG giả lập - để trống 1 giả lập nếu chỉ muốn chạy các tác vụ đã tick 1 lần trên đó, "
                       "không xoay vòng tài khoản.")

    def _launch_run_with_accounts(self, selected, selected_emulators, assignment, preset_vars=None):
        available, busy = self._split_busy_emulators(selected_emulators)
        for e in busy:
            self._queue_job(e, {"kind": "manual_accounts", "selected": selected,
                                 "account_ids": assignment.get(e.index, []),
                                 "preset_vars": preset_vars},
                             "xoay vòng tài khoản")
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

        for entry in selected:
            if entry.get("__group_ids__") is not None:
                continue  # Nhóm Hành Động chạy xoay vòng: không phải 1 dòng trong danh sách Hoạt Động
            task_id = entry.get("id") or task_registry.make_task_id(entry.get("file_json", ""))
            self.task_progress[task_id] = {"total": len(selected_emulators), "done": 0, "error": 0, "running": 0, "stopped": 0}
            self.task_activity.pop(task_id, None)   # dòng trạng thái ngắn của phiên trước
            lbl = self.task_status_lbl.get(task_id)
            if lbl:
                lbl.config(text="⏳ Đang chờ", fg=COL_TEXT_MUTED)

        self._update_status_label()
        names = ", ".join(e.name for e in selected_emulators)
        self._log("info", f"══════ Bắt đầu phiên CHẠY XOAY VÒNG TÀI KHOẢN: {len(selected)} tác vụ trên [{names}] ══════")

        for emulator in selected_emulators:
            self._busy_emulator_indexes.add(emulator.index)
            account_ids = assignment.get(emulator.index, [])
            threading.Thread(target=self._worker_run_emulator_with_accounts,
                              args=(emulator, selected, account_ids, preset_vars), daemon=True).start()

    # ================= 🔀 CHỌN HÀNH ĐỘNG XONG -> BẢNG CHỌN GIẢ LẬP + TÀI KHOẢN CHO TỪNG GIẢ LẬP =================
    def _open_run_assign_dialog(self, parent, summary, on_confirm, run_label="▶ Chạy"):
        """Bảng hiện SAU '🔀 Chọn Hành Động Để Chạy' (bấm ▶ Chạy): liệt kê TẤT CẢ giả lập (kể cả đang tắt), tick
        giả lập nào chạy (mặc định = giả lập đang tick ở thanh Giả Lập; KHÔNG tick sẵn cái nào vẫn hiện bảng để
        tick tại đây), rồi '👤 Chọn TK' cho TỪNG giả lập - mỗi giả lập đăng nhập được NHIỀU tài khoản lần lượt
        (vd giả lập A 4 tk, giả lập B 3 tk). Giả lập để trống tài khoản = chạy thẳng, không đổi tài khoản.
        Có 'Nhóm' tuỳ chỉnh: 💾 Lưu bộ tick + tài khoản hiện tại thành Nhóm, 📂 Áp Dụng, 🗑 Xoá
        (account_manager.load/save/delete_assign_group) - kho Nhóm này DÙNG CHUNG với ⚡ Log Nhanh và 👥 Quản Lý Tài
        Khoản (nhóm lưu ở đâu cũng hiện ở cả 3 nơi). Nút '🔄 Reset' đưa bảng về: chỉ tick các giả lập đang tích ở thanh
        Giả Lập và CHƯA chọn tài khoản nào (không bấm thì bảng vẫn giữ tài khoản của lần chạy trước như cũ).
        Bấm '▶ Chạy' mà chưa tick giả lập nào thì mới báo thiếu. on_confirm(emulators, {index: [id TK]})."""
        if not getattr(self, "emulators", None):
            messagebox.showinfo("Chưa có giả lập",
                                 "Chưa quét được giả lập nào - bấm '🔄 Quét Giả Lập' rồi thử lại.", parent=parent)
            return
        self.accounts = account_manager.load_accounts()
        account_items = [(a.get("id"), a.get("ten_hien_thi") or a.get("username") or a.get("id"))
                         for a in self.accounts]
        name_by_id = dict(account_items)
        account_group_of = {a.get("id"): (a.get("nhom") or "") for a in self.accounts}

        win = ThemedToplevel(parent)
        win.title("Chọn Giả Lập & Tài Khoản Để Chạy")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, wg.ASSIGN_EMU_ACCOUNTS, default="760x600")
        win.minsize(560, 380)
        wg.autosave(win, wg.ASSIGN_EMU_ACCOUNTS)
        win.transient(parent)
        win.focus_set()
        _bind_esc_close(win)

        tk.Label(win, text="👥 Chọn giả lập & tài khoản cho từng giả lập", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(14, 2))
        tk.Label(win, text=summary, bg=COL_PANEL, fg=COL_TEAL, font=("Segoe UI", 8), wraplength=700,
                 justify="left").pack(anchor="w", padx=14)
        tk.Label(win, text="Tick giả lập sẽ chạy, bấm '👤 Chọn TK' để chọn các tài khoản đăng nhập LẦN LƯỢT trên giả lập "
                           "đó (để trống = chạy thẳng, không đổi tài khoản). Có thể LƯU bộ chọn hiện tại thành 'Nhóm' để "
                           "áp dụng lại 1 phát (Nhóm dùng chung với ⚡ Log Nhanh và 👥 Quản Lý Tài Khoản). '🔄 Reset' = chỉ "
                           "tick giả lập đang tích, bỏ hết tài khoản đã chọn.", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8),
                 wraplength=700, justify="left").pack(anchor="w", padx=14, pady=(2, 6))

        assign_groups = account_manager.load_assign_groups()    # kho Nhóm DÙNG CHUNG (cả ⚡ Log Nhanh, 👥 Quản Lý TK)

        def _group_names():
            return sorted(assign_groups.keys())

        group_bar = tk.Frame(win, bg=COL_PANEL)
        group_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(group_bar, text="Nhóm:", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
        group_var = tk.StringVar(value="")
        group_combo = ttk.Combobox(group_bar, textvariable=group_var, values=_group_names(), width=24)
        group_combo.pack(side="left", padx=(4, 8))

        btn_bar = FlowBar(win, bg=COL_PANEL)
        btn_bar.pack(side="bottom", fill="x", padx=14, pady=(0, 10))
        status_lbl = tk.Label(win, text="", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "italic"),
                              wraplength=700, justify="left")
        status_lbl.pack(side="bottom", anchor="w", padx=14, pady=(0, 2))

        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        inner_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(inner_id, width=e.width))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=4)
        vbar.pack(side="right", fill="y", padx=(0, 8))

        ticked_now = {e.index for e in (self._get_selected_emulators() or [])}
        last = getattr(self, "_last_run_assign", None) or {}
        row_state = {}   # emulator_index -> {"emulator", "check_var", "accounts": [ids], "btn", "summary"}

        def _acc_summary(ids):
            names = [name_by_id.get(i, "?") for i in ids]
            if not names:
                return "chạy thẳng (không đổi TK)"
            txt = ", ".join(names[:3])
            return txt + (f" … +{len(names) - 3}" if len(names) > 3 else "")

        for e in self.emulators:
            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=2, padx=2)
            check_var = tk.BooleanVar(value=(e.index in ticked_now))
            DarkCheck(row, "", check_var, bg=COL_PANEL_ALT, box_size=14).pack(side="left", padx=(6, 2), pady=6)
            label = f"#{e.index} - {e.name}" + ("" if e.running else " (đang tắt)")
            tk.Label(row, text=label, bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 9), anchor="w",
                     width=24).pack(side="left", padx=4, pady=6)
            ids = [i for i in (last.get(e.index) or []) if i in name_by_id]
            btn = RoundedButton(row, f"👤 Chọn TK ({len(ids)})", bg=COL_PURPLE, container_bg=COL_PANEL_ALT,
                                font=("Segoe UI", 8, "bold"), padx=8, pady=3)
            btn.pack(side="right", padx=6, pady=4)
            summ = tk.Label(row, text=_acc_summary(ids), bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED,
                            font=("Segoe UI", 8), anchor="w")
            summ.pack(side="left", fill="x", expand=True, padx=4)
            st = {"emulator": e, "check_var": check_var, "accounts": ids, "btn": btn, "summary": summ}
            row_state[e.index] = st

            def _pick(st=st, label=label):
                def _on_save(chosen):
                    st["accounts"] = list(chosen)
                    st["btn"].set_text(f"👤 Chọn TK ({len(chosen)})")
                    st["summary"].config(text=_acc_summary(st["accounts"]))
                    if chosen:
                        st["check_var"].set(True)
                self._open_multi_select_dialog(
                    win, f"Chọn Tài Khoản đăng nhập lần lượt trên {label}", account_items, list(st["accounts"]),
                    _on_save, group_of=account_group_of,
                    extra_groups=account_manager.account_lists_for_entries(self.accounts), geo_key=wg.PICK_ACCOUNTS)
            btn.command = _pick

        def _set_all(value):
            for st in row_state.values():
                st["check_var"].set(value)

        def _set_accounts(st, ids):
            st["accounts"] = list(ids)
            st["btn"].set_text(f"👤 Chọn TK ({len(ids)})")
            st["summary"].config(text=_acc_summary(st["accounts"]))

        def _refresh_group_values(select=None):
            group_combo.configure(values=_group_names())
            group_var.set(select if select is not None else "")

        def _apply_group():
            name = group_var.get().strip()
            mapping = assign_groups.get(name)
            if not name or mapping is None:
                messagebox.showinfo("Chưa chọn Nhóm", "Hãy chọn (hoặc gõ đúng) tên 1 Nhóm đã lưu ở ô 'Nhóm' rồi bấm lại.",
                                    parent=win)
                return
            _set_all(False)
            applied, miss_emu, miss_acc = 0, [], 0
            for idx_str, ids in mapping.items():
                try:
                    idx = int(idx_str)
                except ValueError:
                    continue
                st = row_state.get(idx)
                if not st:
                    miss_emu.append(idx_str)
                    continue
                good = [i for i in ids if i in name_by_id]
                miss_acc += len(ids) - len(good)
                _set_accounts(st, good)
                st["check_var"].set(True)
                applied += 1
            msg = f"Đã áp dụng Nhóm '{name}': {applied} giả lập."
            if miss_emu:
                msg += f" Bỏ qua giả lập không còn: {', '.join(miss_emu)}."
            if miss_acc:
                msg += f" Bỏ qua {miss_acc} tài khoản không còn tồn tại."
            status_lbl.configure(text=msg)

        def _save_group():
            name = group_var.get().strip()
            if not name:
                messagebox.showinfo("Chưa đặt tên Nhóm", "Gõ 1 tên Nhóm mới (vd 'Nhóm 1') vào ô 'Nhóm' rồi bấm lại để lưu.",
                                    parent=win)
                return
            mapping = {str(idx): list(st["accounts"]) for idx, st in row_state.items() if st["check_var"].get()}
            if not mapping:
                messagebox.showinfo("Chưa tick giả lập nào", "Hãy tick ít nhất 1 giả lập (kèm tài khoản nếu cần) "
                                    "trước khi lưu thành Nhóm.", parent=win)
                return
            overwrite = name in assign_groups
            assign_groups.clear()
            assign_groups.update(account_manager.save_assign_group(name, mapping))
            _refresh_group_values(select=name)
            status_lbl.configure(text=f"Đã {'ghi đè' if overwrite else 'lưu'} Nhóm '{name}' ({len(mapping)} giả lập).")

        def _delete_group():
            name = group_var.get().strip()
            if not name or name not in assign_groups:
                messagebox.showinfo("Không tìm thấy Nhóm", "Hãy chọn đúng tên 1 Nhóm đã lưu ở ô 'Nhóm' rồi bấm lại.",
                                    parent=win)
                return
            if not messagebox.askyesno("Xoá Nhóm", f"Xoá hẳn Nhóm '{name}' đã lưu?", parent=win):
                return
            assign_groups.clear()
            assign_groups.update(account_manager.delete_assign_group(name))
            _refresh_group_values()
            status_lbl.configure(text=f"Đã xoá Nhóm '{name}'.")

        def _reset_selection():
            """🔄 Reset: về đúng bộ chọn mặc định - CHỈ tick các giả lập đang tích ở thanh Giả Lập, chưa chọn tài khoản
            nào (xoá luôn tài khoản của lần chạy trước đang hiện trong bảng). Chỉ đổi bảng này; `_last_run_assign` chỉ bị
            ghi đè khi bấm ▶ Chạy."""
            ticked = {e.index for e in (self._get_selected_emulators() or [])}
            for idx, st in row_state.items():
                _set_accounts(st, [])
                st["check_var"].set(idx in ticked)
            group_var.set("")
            status_lbl.configure(text=f"🔄 Đã reset: tick {len(ticked & set(row_state))} giả lập đang tích ở thanh Giả "
                                      f"Lập, chưa chọn tài khoản nào.")

        gb = FlowBar(group_bar, bg=COL_PANEL)
        gb.pack(side="left", fill="x", expand=True)
        for text, cmd in (("📂 Áp Dụng", _apply_group), ("💾 Lưu thành Nhóm", _save_group), ("🗑️ Xoá Nhóm", _delete_group)):
            gb.add(RoundedButton(gb, text, command=cmd, bg=(COL_PURPLE if "Áp" in text else COL_GRAY_BTN),
                                 container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=5))

        def _confirm():
            kept = [st["emulator"] for st in row_state.values() if st["check_var"].get()]
            if not kept:
                messagebox.showwarning("Chưa chọn giả lập", "Chưa chọn giả lập nào để chạy! Tick ít nhất 1 giả lập "
                                       "trong bảng rồi bấm ▶ Chạy lại.", parent=win)
                return
            assignment = {e.index: list(row_state[e.index]["accounts"]) for e in kept}
            self._last_run_assign = {idx: list(st["accounts"]) for idx, st in row_state.items()}
            win.destroy()
            on_confirm(kept, assignment)

        btn_bar.add(RoundedButton(btn_bar, "☑️ Chọn Tất Cả", command=lambda: _set_all(True), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=6))
        btn_bar.add(RoundedButton(btn_bar, "◻️ Bỏ Chọn", command=lambda: _set_all(False), bg=COL_GRAY_BTN,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=6))
        btn_bar.add(RoundedButton(btn_bar, "🔄 Reset", command=_reset_selection, bg=COL_ORANGE,
                                  container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=6))
        btn_bar.add(RoundedButton(btn_bar, run_label, command=_confirm, bg=COL_GREEN, container_bg=COL_PANEL,
                                  font=("Segoe UI", 9, "bold"), padx=18, pady=8))
        btn_bar.add(RoundedButton(btn_bar, "✖ Huỷ", command=win.destroy, bg=COL_RED, container_bg=COL_PANEL,
                                  font=("Segoe UI", 8, "bold"), padx=10, pady=6))

    def _launch_picker_run(self, items, emulators, assignment, no_login=False):
        """Chạy danh sách `items` = [(kind 't'/'g', key, obj, tên)] (từ 'Chọn Hành Động Để Chạy') trên `emulators`
        theo `assignment` {emulator_index: [id tài khoản]} lấy từ _open_run_assign_dialog.
          - Có ÍT NHẤT 1 giả lập được chọn tài khoản -> chạy qua luồng XOAY VÒNG (mỗi giả lập đăng nhập lần lượt
            các tài khoản của nó rồi chạy hết hành động; giả lập để trống tài khoản chạy thẳng 1 lần); mỗi Nhóm
            Hành Động thành 1 entry ảo ('__group_ids__') đứng đúng thứ tự đã chọn.
          - Không ai chọn tài khoản -> giữ NGUYÊN cách chạy cũ (Tự Login nếu bật, 1 Nhóm chạy thẳng, nhiều loại xen
            kẽ gộp thành 1 chuỗi) - KHÔNG hiện lại popup 'Xoay Vòng Tài Khoản'.
        `no_login=True` (nút '⏭ Không Tự Login (lượt này)' ở picker): lượt này KHÔNG chạy 'auto_login' trên các giả lập
        đang rảnh, dù ô '🔐 Tự Login' đang bật; không ghi nhớ (tập `_no_login_emus` chỉ trong bộ nhớ, tự xoá khi giả lập
        chạy xong). Giả lập đang bận thì job xếp hàng chờ của nó vẫn theo ô Tự Login bình thường."""
        preset_vars = self._get_registry_preset_vars()
        if no_login:
            _free = [e for e in emulators if e.index not in self._busy_emulator_indexes]
            _busy = [e for e in emulators if e.index in self._busy_emulator_indexes]
            self._no_login_emus.update(e.index for e in _free)
            if self.auto_login_var.get() and _free:
                self._log("info", "⏭ Lượt này KHÔNG chạy Tự Login trên: " + ", ".join(e.name for e in _free)
                                   + " (chỉ lượt này, ô '🔐 Tự Login' giữ nguyên).")
            if self.auto_login_var.get() and _busy:
                self._log("warn", "Giả lập đang bận: " + ", ".join(e.name for e in _busy) + " - lượt xếp hàng chờ "
                                   "của chúng vẫn theo ô '🔐 Tự Login' bình thường (không áp dụng 'Không Tự Login').")
        if any(assignment.get(e.index) for e in emulators):
            entries = []
            for kind, key, obj, name in items:
                if kind == "g":
                    entries.append({"id": "GROUP-RUN", "ten_hien_thi": name if name.startswith("📦") else f"📦 {name}",
                                    "__group_ids__": list(obj.get("hoat_dong_ids", []))})
                else:
                    entries.append(obj)
            self._launch_run_with_accounts(entries, emulators, assignment, preset_vars)
            return
        if len(items) == 1 and items[0][0] == "g":
            _k, _key, obj, name = items[0]
            self._start_run_group(list(obj.get("hoat_dong_ids", [])), name if name.startswith("📦") else f"📦 {name}",
                                  emulators)
            return
        if all(k == "t" for k, *_ in items):
            login_entry = None
            if self.auto_login_var.get() and not no_login:
                login_entry = task_registry.find_task(self.tasks, "auto_login")
                if not login_entry:
                    self._log("warn", "Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' "
                                       "(xem '📖 Hướng Dẫn').")
            self._start_run([obj for _k, _key, obj, _n in items], emulators, login_entry=login_entry,
                            preset_vars=preset_vars)
            return
        ids = [key if kind == "t" else activity_groups.GROUP_PREFIX + key for kind, key, _o, _n in items]
        tag = "🔀 " + " → ".join(n for *_x, n in items)
        if len(tag) > 70:
            tag = tag[:69] + "…"
        self._start_run_group(ids, tag, emulators)

    def _worker_run_emulator_with_accounts(self, emulator, selected, account_ids, extra_preset_vars=None,
                                            resume=None):
        self._make_stop_checker(emulator.index)()   # đang tạm dừng -> đứng chờ, chưa bật giả lập
        # Sổ tiến độ (xem session_journal.py): `resume` = {"act_pos": số mục đã xong của tài khoản đầu tiên,
        # "final_only": chỉ còn Hành Động Cuối} khi đang CHẠY TIẾP 1 phiên bị gián đoạn.
        resume = resume or {}
        _skip = int(resume.get("act_pos", 0) or 0)
        session_journal.begin_rotation(emulator.index, emulator.name, session_journal.selected_to_specs(selected),
                                       account_ids, extra_preset_vars)
        session_journal.progress(emulator.index, act_pos=_skip)
        # Nhãn cho tin Telegram "Xong phiên <tên> (xoay vòng tài khoản)" (xem session_report.py)
        session_report.REPORT.set_label(
            emulator.index, "phiên " + session_report.short_names(
                [e.get("ten_hien_thi", e.get("id")) for e in selected]) + " (xoay vòng tài khoản)")
        # 1) Đảm bảo giả lập ĐANG BẬT VÀ SẴN SÀNG - tự khởi động qua
        # ldconsole nếu đang tắt (đây chính là "tự nhận diện bật/tắt, nếu
        # tắt thì khởi động" mà tính năng xoay vòng tài khoản cần).
        self._ctl_set_phase(emulator.index, "🟢 Đang bật giả lập")
        ready_info, _auto_started = self.emu_manager.ensure_running(
            emulator.index, timeout=120,
            on_log=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        )
        if not ready_info:
            session_report.REPORT.add_note(emulator.index, emulator.name, "không tự bật được giả lập")
            self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
            return
        emulator = ready_info  # dùng thông tin MỚI NHẤT (hwnd/serial có thể đổi sau khi vừa bật lại)
        # Vừa TỰ KHỞI ĐỘNG -> chờ thêm cho game lên hẳn, rồi luồng bên dưới chạy
        # 'auto_login' (trước Đăng Xuất) như thường lệ.
        if _auto_started:
            self._wait_after_boot_for_autologin(emulator)

        if not self.emu_manager.ensure_adb_connected(emulator):
            self._log("error", f"Không thấy giả lập trong 'adb devices' (serial: {emulator.adb_serial}) sau khi "
                                f"khởi động. Bỏ qua giả lập này.", emulator_name=emulator.name)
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

        # 2) Danh sách tài khoản đã CHỌN THỦ CÔNG cho giả lập này (qua popup
        # '👤 Chọn TK' ngay lúc bấm CHẠY - xem _start_run_with_accounts).
        # Không chọn tài khoản nào -> chạy tác vụ 1 lần bình thường (không
        # xoay vòng) thay vì bỏ trắng cả phiên chạy.
        # "Tự Login" (Hoạt Động id 'auto_login') dùng để KIỂM TRA đã vào
        # đúng màn hình game hay chưa. Với luồng CÓ XOAY VÒNG TÀI KHOẢN (bên
        # dưới), 'auto_login' chỉ chạy ĐÚNG 1 LẦN cho mỗi tài khoản, NGAY
        # TRƯỚC Đăng Xuất (không chạy lại trước mỗi tác vụ nữa) - lý do:
        # phải chắc đang ở TRONG GAME thì mới bấm được nút Đăng Xuất; nếu
        # giữa chừng bị văng ra khỏi game (crash, bị đá về màn hình chờ...)
        # thì 'auto_login' sẽ tự vào lại game trước khi đổi tài khoản. Nếu
        # 'auto_login' THẤT BẠI vẫn KHÔNG chặn gì - cứ Đăng Xuất/Đăng Nhập
        # tài khoản mới rồi chạy tiếp như bình thường (chỉ log cảnh báo).
        # Trường hợp KHÔNG xoay vòng tài khoản (fallback bên dưới, không
        # chọn Tài khoản nào) vẫn giữ hành vi CŨ: gọi 'auto_login' TRƯỚC
        # MỖI tác vụ, giống hệt luồng CHẠY TAY không xoay vòng (xem
        # _worker_run_emulator ở dashboard_run.py).
        auto_login_entry = None
        if self._auto_login_enabled(emulator):
            auto_login_entry = task_registry.find_task(self.tasks, "auto_login")
            if not auto_login_entry:
                self._log("warn", "Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' (xem "
                                   "'📖 Hướng Dẫn').", emulator_name=emulator.name)

        def _exec_selected_item(entry, preset_vars_for_tasks, context_label=None):
            """Chạy 1 mục trong `selected`: Hoạt Động thường (như cũ) hoặc 1 Nhóm Hành Động bọc
            thành entry ảo (có '__group_ids__' - xem dashboard_run._run_group_from_ui)."""
            if entry.get("__group_ids__") is not None:
                self._run_post_run_steps(engine, emulator, entry["__group_ids__"],
                                          tag=entry.get("ten_hien_thi") or "📦 Nhóm",
                                          preset_vars=preset_vars_for_tasks, context_label=context_label)
                return True
            return self._exec_entry(engine, emulator, entry, preset_vars=preset_vars_for_tasks, tracked=True,
                                     context_label=context_label)

        def _run_selected_with_autologin(preset_vars_for_tasks, context_label=None, skip=0):
            """CHỈ dùng cho trường hợp KHÔNG xoay vòng tài khoản (fallback
            bên dưới): chạy lần lượt các tác vụ đã tick, gọi 'auto_login'
            TRƯỚC MỖI tác vụ (nếu đang bật) - tác vụ nào mà lúc đó
            'auto_login' báo THẤT BẠI sẽ bị BỎ QUA RIÊNG tác vụ đó, không
            huỷ hẳn cả phiên, rồi vẫn thử tiếp tác vụ kế tiếp (giống hệt
            hành vi ở _worker_run_emulator của dashboard_run.py)."""
            _login_mode = self._auto_login_mode()
            _login_done = False
            for _pos, entry in enumerate(selected):
                if self._is_stop_requested(emulator.index):
                    break
                if _pos < skip:
                    continue        # đã xong ở lượt trước bị gián đoạn
                session_journal.progress(emulator.index, act_pos=_pos)
                if auto_login_entry is not None and (_login_mode == "each" or not _login_done):
                    ok_login = self._exec_entry(engine, emulator, auto_login_entry, preset_vars=None,
                                                 tracked=False, context_label=context_label)
                    if self._is_stop_requested(emulator.index):
                        break
                    if ok_login:
                        _login_done = True
                    if not ok_login:
                        task_name = entry.get("ten_hien_thi", entry.get("id"))
                        self._log("error", f"Tự Login thất bại (chưa vào được game) trên '{emulator.name}' "
                                            f"trước khi chạy '{task_name}' - bỏ qua RIÊNG tác vụ này, thử tiếp "
                                            f"tác vụ kế tiếp.", emulator_name=emulator.name)
                        continue
                _exec_selected_item(entry, preset_vars_for_tasks, context_label)

        def _run_selected_plain(preset_vars_for_tasks, context_label=None, skip=0):
            """Dùng cho trường hợp CÓ xoay vòng tài khoản: chạy lần lượt các
            tác vụ đã tick, KHÔNG kiểm tra lại 'auto_login' trước mỗi tác vụ
            nữa (đã kiểm tra ĐÚNG 1 LẦN ngay trước khi Đăng Xuất, xem vòng
            lặp xoay vòng bên dưới)."""
            for _pos, entry in enumerate(selected):
                if self._is_stop_requested(emulator.index):
                    break
                if _pos < skip:
                    continue        # đã xong ở lượt trước bị gián đoạn
                session_journal.progress(emulator.index, act_pos=_pos)
                _exec_selected_item(entry, preset_vars_for_tasks, context_label)

        accounts_by_id = {a.get("id"): a for a in self.accounts}
        accounts = [accounts_by_id[aid] for aid in account_ids
                    if aid in accounts_by_id and accounts_by_id[aid].get("bat", True)]
        session_journal.progress(emulator.index, account_ids=[a.get("id") for a in accounts])
        if resume.get("final_only"):
            self._log("info", f"Chạy tiếp: chỉ còn Hành Động Cuối trên '{emulator.name}'.", emulator_name=emulator.name)
            session_journal.progress(emulator.index, phase="final")
            self._apply_post_run_options(engine, emulator)
            self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
            return
        if not accounts:
            self._log("warn", f"Giả lập '{emulator.name}' (#{emulator.index}) không chọn Tài khoản nào để xoay "
                               f"vòng - chạy các tác vụ đã chọn 1 lần, không xoay vòng.",
                       emulator_name=emulator.name)
            _run_selected_with_autologin(extra_preset_vars, skip=_skip)
            self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
            return

        login_entry = task_registry.find_task(self.tasks, "account_login")
        logout_entry = task_registry.find_task(self.tasks, "account_logout")
        if not login_entry:
            self._log("error", "Chưa có Hoạt Động với id 'account_login' - hãy soạn kịch bản đăng nhập (dùng "
                                "{tk_user} / {tk_pass} ở bước Gõ Chữ) rồi Đăng Ký Tác Vụ với tên file "
                                "tasks/account_login.json. Đã bỏ qua xoay vòng cho giả lập này.",
                       emulator_name=emulator.name)
            self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))
            return
        if not logout_entry:
            self._log("warn", "Chưa có Hoạt Động với id 'account_logout' - sẽ đăng nhập tài khoản mới mà KHÔNG "
                               "đăng xuất tài khoản trước đó (nên soạn thêm tasks/account_logout.json để tránh "
                               "đăng nhập chồng).", emulator_name=emulator.name)

        # 3) Lần lượt từng tài khoản: đăng xuất (nếu có) -> đăng nhập (điền
        # {tk_user}/{tk_pass}) -> chạy các tác vụ đã tick -> tài khoản kế tiếp.
        tong_so_tk = len(accounts)
        for idx, acc in enumerate(accounts, start=1):
            if self._is_stop_requested(emulator.index):
                break

            ten = acc.get("ten_hien_thi") or acc.get("username") or acc.get("id")
            # context_label: hiện NGAY trong Nhật Ký (tiền tố mỗi dòng tác
            # vụ bên dưới) để biết đang xoay vòng tới tài khoản thứ mấy -
            # tên gì, không cần đếm ngược lên dòng '═══ Tài khoản ═══' phía
            # trên để đoán.
            context_label = f"👥 Xoay Vòng - Tài khoản thứ {idx}/{tong_so_tk} - {ten}"
            session_journal.progress(emulator.index, acc_pos=idx - 1, act_pos=(_skip if idx == 1 else 0))
            self._log("info", f"═══ Tài khoản thứ {idx}/{tong_so_tk}: {ten} ═══", emulator_name=emulator.name)

            if auto_login_entry is not None:
                ok_pre = self._exec_entry(engine, emulator, auto_login_entry, preset_vars=None,
                                           tracked=False, context_label=context_label)
                if self._is_stop_requested(emulator.index):
                    break
                if not ok_pre:
                    self._log("warn", f"Tự Login thất bại (chưa vào được game) trước khi đổi sang tài khoản "
                                       f"'{ten}' - vẫn tiếp tục Đăng Xuất/Đăng Nhập như bình thường.",
                               emulator_name=emulator.name)

            if logout_entry:
                self._exec_entry(engine, emulator, logout_entry, preset_vars=None, tracked=False,
                                  context_label=context_label)
                if self._is_stop_requested(emulator.index):
                    break

            # Gộp Biến Nhập Trước Khi Chạy (vd số lượng mua Shop, hỏi 1 LẦN
            # DUY NHẤT lúc bấm Chạy - xem dashboard_run.py) với tk_user/
            # tk_pass của TỪNG tài khoản - tk_user/tk_pass luôn ưu tiên
            # (đứng sau) để không bị biến nào trùng tên vô tình ghi đè.
            preset_vars = {**(extra_preset_vars or {}), "tk_user": acc.get("username", ""),
                            "tk_pass": acc.get("password", "")}
            ok_login = self._exec_entry(engine, emulator, login_entry, preset_vars=preset_vars, tracked=False,
                                         context_label=context_label)
            self._note_account_switch(emulator, acc)      # ⭐ có đổi tài khoản -> cuối phiên đăng nhập lại TK mặc định
            if not ok_login:
                self._log("error", f"Đăng nhập thất bại cho tài khoản '{ten}' - bỏ qua tài khoản này, chuyển "
                                    f"tiếp tài khoản kế tiếp.", emulator_name=emulator.name)
                continue

            _run_selected_plain(preset_vars, context_label=context_label, skip=(_skip if idx == 1 else 0))

            if not self._is_stop_requested(emulator.index):
                account_manager.mark_run(self.accounts, acc.get("id"))
                self._log("success", f"Hoàn thành tài khoản '{ten}' trên giả lập '{emulator.name}'.",
                           emulator_name=emulator.name)
                session_journal.progress(emulator.index, acc_pos=idx, act_pos=0)

        if not self._is_stop_requested(emulator.index):
            session_journal.progress(emulator.index, phase="final")
        self._apply_post_run_options(engine, emulator)
        self.root.after(0, lambda: self._on_emulator_thread_done(emulator.index))

    # ================= ⭐ TÀI KHOẢN MẶC ĐỊNH THEO GIẢ LẬP =================
    # Mỗi giả lập có thể đặt 1 tài khoản mặc định (account_manager.load_default_accounts).
    # CHỈ khi phiên chạy trên giả lập đó CÓ SỰ KIỆN ĐỔI TÀI KHOẢN (xoay vòng tài khoản hoặc bước
    # hệ thống 'Đăng Nhập TK' - xem _note_account_switch) thì CUỐI PHIÊN Dashboard Đăng Xuất rồi
    # Đăng Nhập lại tài khoản mặc định (_restore_default_account). Chạy thẳng không đổi tài khoản
    # = không dùng. Đăng xuất/đăng nhập tái dùng _exec_system_action (nên 'Tự Login' vẫn chạy
    # trước Đăng Xuất như mọi nơi khác).
    def _note_account_switch(self, emulator, acc):
        """Ghi nhận giả lập `emulator` vừa bị ĐỔI sang tài khoản `acc` (dict) trong phiên này."""
        try:
            if not hasattr(self, "_acc_switch_by_emu"):
                self._acc_switch_by_emu = {}
            self._acc_switch_by_emu[emulator.index] = (acc or {}).get("id") or ""
        except Exception:
            pass

    def _clear_account_switch(self, emulator_index):
        """Xoá cờ 'đã đổi tài khoản' của giả lập (gọi khi luồng/phiên kết thúc)."""
        try:
            getattr(self, "_acc_switch_by_emu", {}).pop(emulator_index, None)
        except Exception:
            pass

    def _restore_default_account(self, engine, emulator, tag, final_ids=None):
        """Cuối phiên: nếu giả lập này đã ĐỔI tài khoản trong phiên VÀ có tài khoản mặc định thì
        Đăng Xuất -> Đăng Nhập lại tài khoản mặc định. Bỏ qua (không làm gì) khi: không đổi tài
        khoản; chưa đặt mặc định / tài khoản mặc định đã bị xoá; đã DỪNG giữa chừng; tài khoản đang
        đăng nhập CHÍNH LÀ mặc định; hoặc Hành Động Cuối đã tự có bước 'Đăng Nhập TK' (ưu tiên lựa
        chọn riêng đó). Gọi TRƯỚC Hành Động Cuối để 'Tắt giả lập' (nếu có) vẫn là bước cuối."""
        from dashboard_schedule import SYS_LOGOUT, SYS_LOGIN_PREFIX
        switched = getattr(self, "_acc_switch_by_emu", None)
        if not switched or emulator.index not in switched:
            return
        last_id = switched.pop(emulator.index, None)
        if self._is_stop_requested(emulator.index):
            return
        acc = account_manager.get_default_account(emulator.index)
        if not acc:
            return
        ten = acc.get("ten_hien_thi") or acc.get("username") or acc.get("id")
        if last_id and last_id == acc.get("id"):
            self._log("info", f"[{tag}] ⭐ Giả lập '{emulator.name}' đang ở đúng tài khoản mặc định '{ten}' - "
                               f"không cần đăng nhập lại.", emulator_name=emulator.name)
            return
        if any(str(i).startswith(SYS_LOGIN_PREFIX) for i in (final_ids or [])):
            self._log("info", f"[{tag}] ⭐ Hành Động Cuối đã có bước Đăng Nhập TK riêng - bỏ qua đăng nhập lại "
                               f"tài khoản mặc định '{ten}'.", emulator_name=emulator.name)
            return
        self._log("info", f"[{tag}] ⭐ Cuối phiên có đổi tài khoản - Đăng Xuất rồi đăng nhập lại tài khoản mặc định "
                           f"'{ten}' trên '{emulator.name}'.", emulator_name=emulator.name)
        self._run_post_run_steps(engine, emulator, [SYS_LOGOUT, f"{SYS_LOGIN_PREFIX}{acc.get('id')}"],
                                  tag=f"{tag} ⭐ TK Mặc Định")
        switched.pop(emulator.index, None)   # bước Đăng Nhập vừa rồi tự ghi cờ lại - xoá đi

    @wg.single_window("accounts_default_by_emulator")
    def _open_default_account_dialog(self):
        """Cửa sổ '⭐ TK Mặc Định Theo Giả Lập': mỗi giả lập chọn 1 tài khoản mặc định (hoặc không đặt)."""
        if not getattr(self, "emulators", None):
            messagebox.showinfo("Chưa có giả lập",
                                 "Chưa quét được giả lập nào - bấm '🔄 Quét Giả Lập' rồi thử lại.")
            return
        self.accounts = account_manager.load_accounts()
        if not self.accounts:
            messagebox.showinfo("Chưa có tài khoản",
                                 "Chưa có Tài khoản nào - vào '👥 Quản Lý Tài Khoản' để thêm trước.")
            return

        NONE_LABEL = "(không đặt)"
        label_to_id = {}
        labels = [NONE_LABEL]
        for a in self.accounts:
            ten = a.get("ten_hien_thi") or a.get("username") or a.get("id")
            label = f"{ten}" + ("" if a.get("bat", True) else " (đang tắt)")
            if label in label_to_id:
                label = f"{label} [{a.get('id')}]"
            label_to_id[label] = a.get("id")
            labels.append(label)
        id_to_label = {v: k for k, v in label_to_id.items()}
        current = account_manager.load_default_accounts()

        win = ThemedToplevel(self.root)
        win.title("Tài Khoản Mặc Định Theo Giả Lập")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "accounts_default_by_emulator", default="560x460")
        win.minsize(460, 300)
        _bind_esc_close(win)
        wg.autosave(win, "accounts_default_by_emulator")

        tk.Label(win, text="⭐ Tài Khoản Mặc Định Theo Giả Lập", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(14, 4))
        tk.Label(win,
                 text="Giả lập nào có tài khoản mặc định: nếu trong phiên chạy CÓ ĐỔI TÀI KHOẢN (Xoay Vòng Tài "
                      "Khoản, lịch hẹn giờ có chọn tài khoản, hoặc bước hệ thống 'Đăng Nhập TK') thì CUỐI PHIÊN "
                      "Dashboard tự Đăng Xuất (có chạy 'Tự Login' trước nếu đang bật) rồi Đăng Nhập lại tài khoản "
                      "mặc định, TRƯỚC Hành Động Cuối. Chạy thẳng không đổi tài khoản = KHÔNG dùng. Không làm gì "
                      "nếu bấm Dừng, hoặc tài khoản đang đăng nhập đã là mặc định, hoặc Hành Động Cuối đã có "
                      "bước Đăng Nhập TK riêng. Cần có 2 Hoạt Động 'account_login' và 'account_logout'.",
                 bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=520, justify="left"
                 ).pack(anchor="w", padx=14, pady=(0, 8))

        body = tk.Frame(win, bg=COL_PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=4)
        row_vars = {}
        for e in self.emulators:
            row = tk.Frame(body, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"#{e.index} - {e.name}", bg=COL_PANEL_ALT, fg=COL_TEXT,
                     font=("Segoe UI", 9, "bold"), width=22, anchor="w").pack(side="left", padx=8, pady=6)
            cur_id = current.get(str(e.index))
            var = tk.StringVar(value=id_to_label.get(cur_id, NONE_LABEL))
            ttk.Combobox(row, textvariable=var, values=labels, width=28, state="readonly"
                         ).pack(side="left", padx=4, pady=6, fill="x", expand=True)
            row_vars[e.index] = var

        def _save():
            mapping = dict(current)            # giữ nguyên giả lập không hiện trong lần quét này
            for idx, var in row_vars.items():
                acc_id = label_to_id.get(var.get())
                if acc_id:
                    mapping[str(idx)] = acc_id
                else:
                    mapping.pop(str(idx), None)
            account_manager.save_default_accounts(mapping)
            n = sum(1 for idx in row_vars if mapping.get(str(idx)))
            self._log("info", f"⭐ Đã lưu tài khoản mặc định cho {n}/{len(row_vars)} giả lập.")
            win.destroy()

        btns = tk.Frame(win, bg=COL_PANEL)
        btns.pack(fill="x", padx=14, pady=(6, 12))
        RoundedButton(btns, "💾 Lưu", command=_save, bg=COL_GREEN, container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=14, pady=5).pack(side="right", padx=(6, 0))
        RoundedButton(btns, "Đóng", command=win.destroy, bg=COL_GRAY_BTN, container_bg=COL_PANEL,
                      font=("Segoe UI", 9, "bold"), padx=14, pady=5).pack(side="right")

    @wg.single_window("accounts_manager")
    def _open_account_manager(self):
        self.accounts = account_manager.load_accounts()

        win = ThemedToplevel(self.root)
        win.title("Quản Lý Tài Khoản (Xoay Vòng)")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "accounts_manager", default="960x560")
        win.minsize(720, 460)
        _bind_esc_close(win)
        wg.autosave(win, "accounts_manager")

        tk.Label(win, text="👥 Danh Sách Tài Khoản Xoay Vòng", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(14, 4))
        tk.Label(
            win,
            text="Tài khoản ở đây KHÔNG gán cố định theo 1 giả lập nào - bạn tự chọn tài khoản chạy trên giả lập "
                 "nào ngay lúc bấm '👥 Xoay Vòng Tài Khoản' hoặc lúc soạn 1 lịch hẹn giờ (dùng lại được cùng danh "
                 "sách này cho bất kỳ giả lập/lịch nào). Có thể gắn 1 Nhóm - gõ tên tuỳ ý, không giới hạn chỉ "
                 "'Clone' / 'Acc chính' (dùng ô 'Thêm Nhóm mới' ở trên để lưu hẳn 1 tên Nhóm vào danh sách gợi ý, "
                 "hiện sẵn cho cả những lần sau dù chưa có tài khoản nào thuộc nhóm đó) - để lọc/chọn nhanh. Khi "
                 "xoay vòng: Dashboard tự BẬT giả lập nếu đang tắt, "
                 "rồi lần lượt từng tài khoản: Đăng Xuất -> Đăng Nhập (điền {tk_user}/{tk_pass}) -> chạy các tác vụ "
                 "đang tick -> sang tài khoản kế tiếp. Cần soạn sẵn 2 Hoạt Động 'account_login' và 'account_logout' "
                 "(xem '📖 Hướng Dẫn').",
            bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=920, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        filter_bar = tk.Frame(win, bg=COL_PANEL)
        filter_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(filter_bar, text="Lọc nhanh theo Nhóm:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=(0, 6))
        filter_btns_frame = FlowBar(filter_bar, bg=COL_PANEL)
        filter_btns_frame.pack(side="left", fill="x", expand=True)

        # Thêm hẳn 1 tên Nhóm MỚI vào danh sách GỢI Ý đã lưu (account_groups.json)
        # - khác với gõ tay trực tiếp vào ô 'Nhóm' của 1 dòng tài khoản (chỉ lưu
        # cho đúng dòng đó): tên thêm ở đây sẽ hiện sẵn trong combobox 'Nhóm' của
        # TẤT CẢ các dòng (kể cả dòng mới thêm sau) NGAY CẢ KHI chưa có tài khoản
        # nào gán vào nhóm đó.
        new_group_var = tk.StringVar()
        RoundedButton(filter_bar, "➕ Thêm Nhóm", command=lambda: _add_group_preset(),
                      bg=COL_BLUE, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                      padx=8, pady=3).pack(side="right", padx=(4, 0))
        tk.Entry(filter_bar, textvariable=new_group_var, width=12, bg=COL_PANEL, fg=COL_TEXT,
                 insertbackground=COL_TEXT, relief="flat").pack(side="right", padx=(4, 0))
        tk.Label(filter_bar, text="Thêm Nhóm mới:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="right", padx=(10, 0))

        # ----- 1 nút DÙNG CHUNG để ẩn/hiện Mật khẩu cho TOÀN BỘ danh sách
        # cùng lúc (thay vì phải bấm riêng từng dòng) - chỉ đổi hiển thị
        # TẠM THỜI trên popup này, KHÔNG đổi dữ liệu đã lưu trong
        # accounts.json. pass_visible dùng dict để đổi được giá trị từ
        # trong hàm lồng nhau (_toggle_all_pass, _add_row). -----
        pass_visible = {"value": False}

        def _toggle_all_pass():
            pass_visible["value"] = not pass_visible["value"]
            show_char = "" if pass_visible["value"] else "•"
            for rw in row_widgets:
                rw["pass_entry"].configure(show=show_char)
            pass_toggle_btn.set_text("🙈 Ẩn Mật Khẩu" if pass_visible["value"] else "👁 Hiện Mật Khẩu")

        pass_toggle_btn = RoundedButton(filter_bar, "👁 Hiện Mật Khẩu", command=_toggle_all_pass,
                                         bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                         padx=8, pady=3)
        pass_toggle_btn.pack(side="right", padx=(10, 0))

        # ----- Độ rộng cột Username/Password DÙNG CHUNG cho header + TOÀN
        # BỘ các dòng (áp dụng đồng thời khi kéo giãn) - mặc định RỘNG HƠN
        # trước (18/16 ký tự thay vì 14) cho đỡ bị che chữ, và có thể KÉO
        # GIÃN/THU HẸP tay qua vạch kéo (⋮⋮) đặt cạnh mỗi tiêu đề cột. -----
        col_width = {"user": tk.IntVar(value=18), "pass": tk.IntVar(value=16)}
        header_col_labels = {}  # "user"/"pass" -> Label tiêu đề cột (đổi width theo col_width)

        def _apply_col_width(key):
            w = max(6, col_width[key].get())
            lbl = header_col_labels.get(key)
            if lbl is not None:
                lbl.configure(width=w)
            entry_key = f"{key}_entry"
            for rw in row_widgets:
                entry = rw.get(entry_key)
                if entry is not None:
                    entry.configure(width=w)

        col_width["user"].trace_add("write", lambda *_a: _apply_col_width("user"))
        col_width["pass"].trace_add("write", lambda *_a: _apply_col_width("pass"))

        def _make_resize_handle(parent, key):
            """Vạch kéo (⋮⋮) đặt giữa 2 cột - rê chuột ngang (giữ chuột
            trái) để tăng/giảm độ rộng cột `key` - áp dụng NGAY cho cả
            header lẫn toàn bộ ô nhập liệu cùng cột ở mọi dòng bên dưới
            (thông qua trace ở 'col_width' phía trên), không cần bấm Lưu."""
            handle = tk.Label(parent, text="⋮", bg=COL_HEADER, fg=COL_TEXT_MUTED, font=("Segoe UI", 8),
                               cursor="sb_h_double_arrow", width=1)
            handle.pack(side="left", fill="y")
            drag = {"x0": 0, "w0": 0}

            def _press(e):
                drag["x0"] = e.x_root
                drag["w0"] = col_width[key].get()

            def _motion(e):
                dx = e.x_root - drag["x0"]
                # ước lượng ~7px ngang / 1 ký tự độ rộng - đủ mượt tay kéo,
                # không cần đo pixel chính xác tuyệt đối theo font.
                new_w = max(6, drag["w0"] + round(dx / 7))
                if new_w != col_width[key].get():
                    col_width[key].set(new_w)

            handle.bind("<Button-1>", _press)
            handle.bind("<B1-Motion>", _motion)
            return handle

        header = tk.Frame(win, bg=COL_HEADER)
        header.pack(fill="x", padx=10)
        tk.Label(header, text="", bg=COL_HEADER, width=2).pack(side="left", padx=(4, 0), pady=6)   # chỗ tay nắm ☰ kéo thả
        tk.Label(header, text="Bật", bg=COL_HEADER, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "bold"),
                 width=4, anchor="w").pack(side="left", padx=2, pady=6)
        tk.Label(header, text="Tên hiển thị", bg=COL_HEADER, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "bold"),
                 width=14, anchor="w").pack(side="left", padx=2, pady=6)

        header_col_labels["user"] = tk.Label(header, text="Username", bg=COL_HEADER, fg=COL_TEXT_MUTED,
                                              font=("Segoe UI", 8, "bold"), width=col_width["user"].get(), anchor="w")
        header_col_labels["user"].pack(side="left", padx=2, pady=6)
        _make_resize_handle(header, "user")

        header_col_labels["pass"] = tk.Label(header, text="Password", bg=COL_HEADER, fg=COL_TEXT_MUTED,
                                              font=("Segoe UI", 8, "bold"), width=col_width["pass"].get(), anchor="w")
        header_col_labels["pass"].pack(side="left", padx=2, pady=6)
        _make_resize_handle(header, "pass")

        for text, w in [("Nhóm", 10), ("Ghi chú", 12), ("Chạy cuối", 14)]:
            tk.Label(header, text=text, bg=COL_HEADER, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "bold"),
                     width=w, anchor="w").pack(side="left", padx=2, pady=6)

        # ----- Thanh nút dưới cùng (➕ Thêm Tài Khoản / 💾 Lưu Tất Cả) - PACK
        # TRƯỚC vùng cuộn (side='bottom') để LUÔN CHIẾM SẴN chỗ, không bị
        # khuất trên cửa sổ nhỏ (xem giải thích trong _open_multi_select_dialog).
        # Nội dung (2 nút) được thêm vào SAU khi đã có đủ hàm _add_row/_save_all. -----
        btn_bar = FlowBar(win, bg=COL_PANEL)
        btn_bar.pack(side="bottom", fill="x", padx=10, pady=8)

        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=4)
        vbar.pack(side="right", fill="y", padx=(0, 6))

        row_widgets = []
        # Thứ tự HIỂN THỊ đầy đủ (tiêu đề Nhóm xen kẽ các dòng) - dùng để
        # vẽ lại ĐÚNG THỨ TỰ mỗi khi bấm nút lọc theo Nhóm, vì pack() sau
        # pack_forget() sẽ đẩy widget xuống CUỐI danh sách đang hiển thị
        # (làm xáo trộn thứ tự Nhóm) nếu không chủ động vẽ lại toàn bộ
        # theo đúng thứ tự này mỗi lần lọc.
        layout_order = []  # list các tuple ("header", widget, group) / ("row", widget, group)

        # Nhóm/nút lọc đang được CHỌN hiện tại (None = "Tất cả") - lưu lại để
        # sau khi ĐỔI THỨ TỰ 1 dòng (⬆️/⬇️) có thể vẽ lại đúng bộ lọc đang
        # xem, thay vì tự động nhảy về "Tất cả".
        current_filter = {"group": None}

        def _apply_filter(g):
            """Vẽ lại TOÀN BỘ theo ĐÚNG layout_order (thay vì chỉ
            pack/pack_forget từng widget riêng lẻ) để giữ đúng thứ tự
            Nhóm dù đã lọc qua lại/đổi thứ tự nhiều lần trước đó. Hoisted
            ra ngoài (không còn nằm trong _rebuild_filter_buttons) để
            _move_row() cũng gọi lại được sau khi đổi chỗ 1 dòng."""
            current_filter["group"] = g
            # g = None (Tất cả) | tên Nhóm (str) | ("list", tên) = Danh Sách Tuỳ Chỉnh
            # (1 tài khoản nằm được nhiều danh sách; chỉ hiện dòng, ẩn tiêu đề Nhóm).
            list_ids = None
            if isinstance(g, tuple) and len(g) == 2 and g[0] == "list":
                list_ids = set(account_manager.load_account_lists().get(g[1], []))
            for kind, w, _gname in layout_order:
                w.pack_forget()
            for kind, w, gname in layout_order:
                if list_ids is not None:
                    if kind == "row":
                        rw = next((r for r in row_widgets if r["row"] is w), None)
                        if rw is not None and rw["id"] in list_ids:
                            w.pack(fill="x", pady=2)
                    continue
                # Dùng nhom_var HIỆN TẠI của từng dòng (không phải
                # "group" lúc tạo dòng) để lọc đúng ngay cả khi người
                # dùng vừa gõ đổi Nhóm trong ô combobox trước khi lọc.
                if kind == "row":
                    rw = next((r for r in row_widgets if r["row"] is w), None)
                    row_group = ((rw["nhom_var"].get() or "").strip() or "Chưa phân nhóm") if rw else gname
                    if g is not None and row_group != g:
                        continue
                    w.pack(fill="x", pady=2)
                else:
                    if g is not None and gname != g:
                        continue
                    w.pack(anchor="w", pady=(10, 2), padx=4)

        def _move_row(rid, delta):
            """Đổi chỗ 1 dòng Tài khoản (rid) lên/xuống (delta=-1/+1) với
            dòng LIỀN KỀ CÙNG NHÓM - đây chính là thứ tự sẽ lưu vào
            accounts.json (account_manager.py: thứ tự trong file = thứ
            tự xoay vòng MẶC ĐỊNH khi chọn nhanh 'Tất cả'), nên đổi thứ
            tự ở đây có tác dụng thật, không chỉ đổi hiển thị. CHỈ cho
            đổi chỗ trong CÙNG 1 Nhóm (dùng "group" lúc tạo dòng, không
            phải nhom_var hiện tại) để không xáo trộn các tiêu đề 📁
            Nhóm đang hiển thị theo từng khối - đổi Nhóm cho 1 tài khoản
            thì gõ lại ô 'Nhóm' rồi bấm 💾, không dùng nút ⬆️/⬇️."""
            idx = next((k for k, rw in enumerate(row_widgets) if rw["id"] == rid), None)
            if idx is None:
                return
            jdx = idx + delta
            if not (0 <= jdx < len(row_widgets)):
                return
            rw_a, rw_b = row_widgets[idx], row_widgets[jdx]
            if rw_a["group"] != rw_b["group"]:
                return
            row_widgets[idx], row_widgets[jdx] = rw_b, rw_a
            li = next(k for k, item in enumerate(layout_order) if item[0] == "row" and item[1] is rw_a["row"])
            lj = next(k for k, item in enumerate(layout_order) if item[0] == "row" and item[1] is rw_b["row"])
            layout_order[li], layout_order[lj] = layout_order[lj], layout_order[li]
            _apply_filter(current_filter["group"])

        # ----- KÉO THẢ để sắp xếp: giữ chuột vào tay nắm ☰ ở đầu dòng rồi kéo lên/xuống - dòng đi theo chuột và
        # đổi chỗ NGAY với dòng nó đi ngang qua (như ⬆️/⬇️ nhưng nhiều bước 1 lần). Cũng chỉ trong CÙNG 1 Nhóm (các
        # tiêu đề 📁 Nhóm đứng yên); thứ tự này là thứ tự lưu vào accounts.json (bấm 💾 Lưu Tất Cả). Kéo sát mép
        # trên/dưới vùng danh sách thì tự cuộn. Khi đang lọc theo Nhóm/Danh Sách, chỉ các dòng đang hiện nhận thả. -----
        drag_state = {"rid": None}

        def _drag_start(rid):
            drag_state["rid"] = rid
            rw = next((r for r in row_widgets if r["id"] == rid), None)
            if rw:
                rw["row"].configure(bg=COL_BLUE)

        def _drag_motion(e):
            rid = drag_state["rid"]
            if rid is None:
                return
            # tự cuộn khi kéo sát mép
            try:
                top = canvas.winfo_rooty()
                bottom = top + canvas.winfo_height()
                if e.y_root < top + 24:
                    canvas.yview_scroll(-1, "units")
                elif e.y_root > bottom - 24:
                    canvas.yview_scroll(1, "units")
            except tk.TclError:
                pass
            src = next((r for r in row_widgets if r["id"] == rid), None)
            if not src:
                return
            for tgt in row_widgets:
                if tgt["id"] == rid or tgt["group"] != src["group"] or not tgt["row"].winfo_ismapped():
                    continue
                t0 = tgt["row"].winfo_rooty()
                if t0 <= e.y_root < t0 + tgt["row"].winfo_height():
                    # chỉ xáo các dòng CÙNG Nhóm, ghi lại đúng các vị trí cũ của Nhóm đó (dòng Nhóm khác không xê dịch,
                    # kể cả khi dòng mới thêm bằng ➕ nằm lẻ ở cuối danh sách)
                    pos = [k for k, r in enumerate(row_widgets) if r["group"] == src["group"]]
                    sub = [row_widgets[k] for k in pos]
                    sub.insert(sub.index(tgt), sub.pop(sub.index(src)))
                    for k, r in zip(pos, sub):
                        row_widgets[k] = r
                    # các Nhóm giữ nguyên vị trí khối nên chỉ cần gán lại các ô 'row' theo thứ tự mới
                    slots = [k for k, it in enumerate(layout_order) if it[0] == "row"]
                    for k, rw in zip(slots, row_widgets):
                        layout_order[k] = ("row", rw["row"], rw["group"])
                    _apply_filter(current_filter["group"])
                    break

        def _drag_end(_e=None):
            rid = drag_state["rid"]
            drag_state["rid"] = None
            rw = next((r for r in row_widgets if r["id"] == rid), None)
            if rw:
                try:
                    rw["row"].configure(bg=COL_PANEL_ALT)
                except tk.TclError:
                    pass

        # Gợi ý Nhóm: danh sách đã LƯU SẴN (account_groups.json - mặc định
        # 'Acc chính'/'Clone' nếu chưa từng lưu, có thể bổ sung thêm qua ô
        # 'Thêm Nhóm mới' phía trên) + nhóm đã có sẵn trong dữ liệu tài
        # khoản nhưng chưa được lưu vào danh sách gợi ý - vẫn gõ tay được
        # tên nhóm khác tuỳ ý (combobox KHÔNG readonly).
        saved_presets = account_manager.load_group_presets()
        existing_groups = sorted({(a.get("nhom") or "").strip() for a in self.accounts if (a.get("nhom") or "").strip()})
        group_suggestions = list(saved_presets) + [g for g in existing_groups if g not in saved_presets]

        def _add_row(acc):
            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=2)
            bat_var = tk.BooleanVar(value=bool(acc.get("bat", True)))
            _rid_for_drag = acc.get("id") or account_manager.new_account_id()
            acc = dict(acc, id=_rid_for_drag)
            grip = tk.Label(row, text="☰", bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED, font=("Segoe UI", 9, "bold"),
                            width=2, cursor="fleur")
            grip.pack(side="left", padx=(4, 0))
            grip.bind("<ButtonPress-1>", lambda e, r=_rid_for_drag: _drag_start(r))
            grip.bind("<B1-Motion>", _drag_motion)
            grip.bind("<ButtonRelease-1>", _drag_end)
            DarkCheck(row, "", bat_var, bg=COL_PANEL_ALT, box_size=14).pack(side="left", padx=(2, 2), pady=4)

            ten_var = tk.StringVar(value=acc.get("ten_hien_thi", ""))
            tk.Entry(row, textvariable=ten_var, width=14, bg=COL_PANEL, fg=COL_TEXT,
                     insertbackground=COL_TEXT, relief="flat").pack(side="left", padx=2, pady=4)

            user_var = tk.StringVar(value=acc.get("username", ""))
            user_entry = tk.Entry(row, textvariable=user_var, width=col_width["user"].get(), bg=COL_PANEL,
                                   fg=COL_TEXT, insertbackground=COL_TEXT, relief="flat")
            user_entry.pack(side="left", padx=2)

            pass_var = tk.StringVar(value=acc.get("password", ""))
            pass_entry = tk.Entry(row, textvariable=pass_var, width=col_width["pass"].get(),
                                   show=("" if pass_visible["value"] else "•"),
                                   bg=COL_PANEL, fg=COL_TEXT, insertbackground=COL_TEXT, relief="flat")
            pass_entry.pack(side="left", padx=2)

            nhom_var = tk.StringVar(value=acc.get("nhom", ""))
            nhom_combo = ttk.Combobox(row, textvariable=nhom_var, values=group_suggestions, width=12)
            nhom_combo.pack(side="left", padx=2)

            ghichu_var = tk.StringVar(value=acc.get("ghi_chu", ""))
            tk.Entry(row, textvariable=ghichu_var, width=12, bg=COL_PANEL, fg=COL_TEXT,
                     insertbackground=COL_TEXT, relief="flat").pack(side="left", padx=2)

            tk.Label(row, text=acc.get("lan_chay_cuoi") or "-", bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED,
                     font=("Segoe UI", 8), width=14, anchor="w").pack(side="left", padx=2)

            rid = acc.get("id") or account_manager.new_account_id()
            rw = {
                "id": rid, "bat_var": bat_var, "ten_var": ten_var, "user_var": user_var, "user_entry": user_entry,
                "pass_var": pass_var, "pass_entry": pass_entry, "nhom_var": nhom_var, "nhom_combo": nhom_combo,
                "ghichu_var": ghichu_var, "lan_chay_cuoi": acc.get("lan_chay_cuoi"), "row": row,
                # Nhóm LÚC TẠO DÒNG - chỉ dùng để biết dòng này thuộc phần
                # tiêu đề Nhóm nào (xem group_header_by_name bên dưới), vì
                # nếu tự tay đổi Nhóm ngay trong ô combobox thì dòng vẫn ở
                # NGUYÊN vị trí cũ cho tới khi đóng/mở lại cửa sổ này.
                "group": (acc.get("nhom") or "").strip() or "Chưa phân nhóm",
            }

            def _delete(rid=rid, row=row):
                row.destroy()
                row_widgets[:] = [x for x in row_widgets if x["id"] != rid]

            # ⬆️/⬇️ đổi thứ tự với dòng liền kề CÙNG NHÓM - thứ tự này
            # chính là thứ tự lưu vào accounts.json (= thứ tự xoay vòng
            # mặc định), xem _move_row() ở trên để biết vì sao giới hạn
            # trong cùng 1 Nhóm.
            btn_up = tk.Label(row, text="⬆️", bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 8), cursor="hand2")
            btn_up.pack(side="left", padx=(4, 0))
            btn_up.bind("<Button-1>", lambda e, rid=rid: _move_row(rid, -1))
            btn_down = tk.Label(row, text="⬇️", bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 8), cursor="hand2")
            btn_down.pack(side="left", padx=(1, 4))
            btn_down.bind("<Button-1>", lambda e, rid=rid: _move_row(rid, 1))

            RoundedButton(row, "🗑", command=_delete, bg=COL_RED, container_bg=COL_PANEL_ALT,
                          font=("Segoe UI", 8, "bold"), padx=8, pady=2).pack(side="left", padx=4)

            row_widgets.append(rw)
            layout_order.append(("row", row, rw["group"]))

        # ----- TÁCH RIÊNG các dòng THEO TỪNG NHÓM (giống '📁 Mục' ở popup
        # 'Chọn Hành Động Để Chạy') - mỗi Nhóm có 1 tiêu đề riêng, dễ rà
        # soát hơn hẳn 1 danh sách phẳng khi có nhiều Tài khoản thuộc nhiều
        # Nhóm khác nhau. Tài khoản chưa gán Nhóm gom vào 'Chưa phân nhóm'.
        # Sắp theo thứ tự Nhóm xuất hiện ĐẦU TIÊN trong self.accounts (giữ
        # thứ tự quen thuộc thay vì xáo trộn theo A-Z).
        group_header_by_name = {}
        _seen_groups = []
        for acc in self.accounts:
            g = (acc.get("nhom") or "").strip() or "Chưa phân nhóm"
            if g not in _seen_groups:
                _seen_groups.append(g)
        accounts_by_group = {g: [] for g in _seen_groups}
        for acc in self.accounts:
            g = (acc.get("nhom") or "").strip() or "Chưa phân nhóm"
            accounts_by_group[g].append(acc)

        for g in _seen_groups:
            header = tk.Label(inner, text=f"📁 {g}", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                               font=("Segoe UI", 9, "bold"))
            header.pack(anchor="w", pady=(10, 2), padx=4)
            group_header_by_name[g] = header
            layout_order.append(("header", header, g))
            for acc in accounts_by_group[g]:
                _add_row(acc)

        def _rebuild_filter_buttons():
            """Vẽ lại hàng nút lọc nhanh theo Nhóm - gọi lại sau khi Lưu Tất
            Cả để nhóm MỚI người dùng vừa gõ (chưa từng có trước đó) cũng
            xuất hiện thành nút lọc ngay, không cần đóng mở lại cửa sổ."""
            filter_btns_frame.clear()
            groups_now = sorted({(rw["nhom_var"].get() or "").strip() for rw in row_widgets if (rw["nhom_var"].get() or "").strip()})

            # _apply_filter() giờ được định nghĩa Ở NGOÀI (phía trên, cạnh
            # row_widgets/layout_order) để _move_row() (nút ⬆️/⬇️ đổi thứ
            # tự từng dòng) cũng gọi lại được sau khi đổi chỗ 1 dòng, không
            # còn là hàm lồng riêng trong _rebuild_filter_buttons() nữa.
            filter_btns_frame.add(RoundedButton(filter_btns_frame, "Tất cả", command=lambda: _apply_filter(None),
                                                 bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                                 padx=8, pady=3))
            for g in groups_now:
                filter_btns_frame.add(RoundedButton(filter_btns_frame, g, command=lambda g=g: _apply_filter(g),
                                                     bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                                     padx=8, pady=3))
            # Danh Sách Tuỳ Chỉnh (1 tài khoản ở nhiều danh sách) - nút màu tím, có tiền tố 📋
            for ln in account_manager.load_account_lists().keys():
                filter_btns_frame.add(RoundedButton(filter_btns_frame, f"📋 {ln}",
                                                     command=lambda ln=ln: _apply_filter(("list", ln)),
                                                     bg=COL_PURPLE, container_bg=COL_PANEL,
                                                     font=("Segoe UI", 8, "bold"), padx=8, pady=3))

        _rebuild_filter_buttons()

        def _add_group_preset():
            """Lưu tên Nhóm mới gõ ở ô 'Thêm Nhóm mới' vào account_groups.json,
            rồi cập nhật NGAY combobox 'Nhóm' của mọi dòng đang mở + nút lọc
            nhanh - không cần đóng mở lại cửa sổ này."""
            name = new_group_var.get().strip()
            if not name:
                return
            updated_presets = account_manager.add_group_preset(name)
            new_group_var.set("")
            groups_in_rows = sorted({(rw["nhom_var"].get() or "").strip() for rw in row_widgets
                                      if (rw["nhom_var"].get() or "").strip()})
            all_suggestions = list(updated_presets) + [g for g in groups_in_rows if g not in updated_presets]
            for rw in row_widgets:
                rw["nhom_combo"]["values"] = all_suggestions
            _rebuild_filter_buttons()

        btn_bar.add(RoundedButton(btn_bar, "➕ Thêm Tài Khoản", command=lambda: _add_row({}),
                                   bg=COL_BLUE, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        def _open_lists():
            def _accounts_now():
                return [(rw["id"], (rw["ten_var"].get().strip() or rw["user_var"].get().strip() or rw["id"]))
                        for rw in row_widgets]

            def _on_lists_changed():
                _rebuild_filter_buttons()
                # đang lọc theo 1 danh sách vừa bị xoá/đổi tên -> quay về Tất cả
                cf = current_filter["group"]
                if isinstance(cf, tuple) and cf[1] not in account_manager.load_account_lists():
                    _apply_filter(None)
                elif isinstance(cf, tuple):
                    _apply_filter(cf)

            self._open_account_lists_dialog(win, _accounts_now, _on_lists_changed)

        btn_bar.add(RoundedButton(btn_bar, "📋 Danh Sách Tuỳ Chỉnh", command=_open_lists,
                                   bg=COL_PURPLE, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        def _open_groups():
            def _accounts_now():
                return [(rw["id"], (rw["ten_var"].get().strip() or rw["user_var"].get().strip() or rw["id"]))
                        for rw in row_widgets]
            self._open_assign_groups_manager(win, _accounts_now)

        btn_bar.add(RoundedButton(btn_bar, "🗂 Nhóm Gán GL↔TK", command=_open_groups,
                                   bg=COL_TEAL, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

        def _save_all():
            new_entries = []
            for rw in row_widgets:
                new_entries.append({
                    "id": rw["id"],
                    "ten_hien_thi": rw["ten_var"].get().strip(),
                    "username": rw["user_var"].get(),
                    "password": rw["pass_var"].get(),
                    "nhom": rw["nhom_var"].get().strip(),
                    "ghi_chu": rw["ghichu_var"].get(),
                    "bat": bool(rw["bat_var"].get()),
                    "lan_chay_cuoi": rw.get("lan_chay_cuoi"),
                })
            account_manager.save_accounts(new_entries)
            self.accounts = new_entries
            self._log("info", f"Đã lưu {len(new_entries)} tài khoản vào accounts.json.")
            # Đồng bộ Nhóm gán: bỏ các tài khoản vừa xoá khỏi mọi Nhóm (Log Nhanh/bảng chạy dùng chung kho này).
            try:
                _pruned = account_manager.prune_assign_groups([a.get("id") for a in new_entries])
                if _pruned:
                    self._log("info", f"Đã bỏ {_pruned} tài khoản không còn tồn tại khỏi các Nhóm gán.")
            except Exception as _ex:
                self._log("warn", f"Không dọn được tài khoản đã xoá khỏi các Nhóm gán: {_ex}")
            _rebuild_filter_buttons()
            messagebox.showinfo("Đã lưu", f"Đã lưu {len(new_entries)} tài khoản.", parent=win)

        btn_bar.add(RoundedButton(btn_bar, "💾 Lưu Tất Cả", command=_save_all,
                                   bg=COL_GREEN, container_bg=COL_PANEL, font=("Segoe UI", 9, "bold")))

    # ================= 🗂 NHÓM GÁN GIẢ LẬP ↔ TÀI KHOẢN (kho DÙNG CHUNG với Log Nhanh + bảng chọn khi chạy) =================
    def _open_assign_groups_manager(self, parent, get_accounts=None):
        """Cửa sổ xem/đổi tên/xoá các 'Nhóm gán' (Giả lập ↔ Tài khoản) đã lưu - cùng kho với nút 💾 Lưu thành Nhóm ở
        ⚡ Log Nhanh và bảng chọn tài khoản sau '🔀 Chọn Hành Động Để Chạy' (account_manager.load/save/rename/delete_
        assign_group), nên nhóm tạo ở đâu cũng quản lý được ở đây. Muốn TẠO/SỬA nội dung nhóm: mở Log Nhanh hoặc bảng
        chạy, tick + chọn tài khoản rồi 💾 Lưu thành Nhóm (ghi đè theo tên). `get_accounts()` -> [(id, nhãn)] (danh sách
        tài khoản đang mở, kể cả chưa Lưu Tất Cả); không truyền thì đọc accounts.json."""
        from tkinter import simpledialog
        accs = list(get_accounts()) if get_accounts else [
            (a.get("id"), a.get("ten_hien_thi") or a.get("username") or a.get("id")) for a in account_manager.load_accounts()]
        name_by_id = dict(accs)
        emu_name = {str(e.index): e.name for e in (getattr(self, "emulators", None) or [])}
        groups = account_manager.load_assign_groups()

        win = ThemedToplevel(parent)
        win.title("Nhóm Gán Giả Lập ↔ Tài Khoản")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "assign_groups_manager", default="720x480")
        win.minsize(520, 320)
        _bind_esc_close(win)
        wg.autosave(win, "assign_groups_manager")

        tk.Label(win, text="🗂 Nhóm dùng chung cho ⚡ Log Nhanh và bảng chọn tài khoản khi chạy. Chọn 1 nhóm bên trái để "
                           "xem nội dung; đổi tên/xoá tại đây. Muốn tạo hoặc sửa nội dung: mở ⚡ Log Nhanh hoặc bảng chạy, "
                           "tick giả lập + chọn tài khoản rồi bấm '💾 Lưu thành Nhóm'.",
                 bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=680,
                 justify="left").pack(anchor="w", padx=14, pady=(12, 6))
        body = tk.Frame(win, bg=COL_PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        left = tk.Frame(body, bg=COL_PANEL)
        left.pack(side="left", fill="y")
        listbox = tk.Listbox(left, width=26, height=14, exportselection=False, bg=COL_PANEL_ALT, fg=COL_TEXT,
                             selectbackground=COL_BLUE, relief="flat", highlightthickness=0)
        listbox.pack(fill="both", expand=True)
        btns = FlowBar(left, bg=COL_PANEL)
        btns.pack(fill="x", pady=(6, 0))
        detail = tk.Text(body, bg=COL_PANEL_ALT, fg=COL_TEXT, relief="flat", highlightthickness=0, wrap="word",
                         font=("Segoe UI", 9), state="disabled")
        detail.pack(side="left", fill="both", expand=True, padx=(12, 0))

        def _selected():
            sel = listbox.curselection()
            return listbox.get(sel[0]) if sel else None

        def _show(_e=None):
            name = _selected()
            lines = []
            if name in groups:
                for idx_str, ids in groups[name].items():
                    emu = f"#{idx_str} - {emu_name.get(idx_str, 'giả lập không còn')}"
                    if not ids:
                        lines.append(f"{emu}: chạy thẳng (không đổi tài khoản)")
                    else:
                        shown = [name_by_id.get(i, "⚠ tài khoản đã xoá") for i in ids]
                        lines.append(f"{emu}: " + ", ".join(shown))
            detail.config(state="normal")
            detail.delete("1.0", "end")
            detail.insert("1.0", "\n".join(lines) if lines else "(chọn 1 nhóm bên trái)")
            detail.config(state="disabled")

        def _refresh(select=None):
            listbox.delete(0, "end")
            for n in sorted(groups.keys()):
                listbox.insert("end", n)
            if select in groups:
                listbox.selection_set(sorted(groups.keys()).index(select))
            _show()

        def _rename():
            old = _selected()
            if not old:
                return
            new = simpledialog.askstring("Đổi tên Nhóm", f"Tên mới cho Nhóm '{old}':", initialvalue=old, parent=win)
            if new is None:
                return
            res, err = account_manager.rename_assign_group(old, new)
            if err:
                messagebox.showwarning("Không đổi được", err, parent=win)
                return
            groups.clear()
            groups.update(res)
            _refresh(select=new.strip())

        def _delete():
            name = _selected()
            if not name:
                return
            if not messagebox.askyesno("Xoá Nhóm", f"Xoá hẳn Nhóm '{name}'? (cũng mất ở Log Nhanh và bảng chọn khi chạy)",
                                       parent=win):
                return
            groups.clear()
            groups.update(account_manager.delete_assign_group(name))
            _refresh()

        listbox.bind("<<ListboxSelect>>", _show)
        btns.add(RoundedButton(btns, "✏️ Đổi Tên", command=_rename, bg=COL_BLUE, container_bg=COL_PANEL,
                               font=("Segoe UI", 8, "bold"), padx=8, pady=4))
        btns.add(RoundedButton(btns, "🗑 Xoá", command=_delete, bg=COL_RED, container_bg=COL_PANEL,
                               font=("Segoe UI", 8, "bold"), padx=8, pady=4))
        _refresh()

    # ================= 📋 DANH SÁCH TUỲ CHỈNH (1 tài khoản ở NHIỀU danh sách) =================
    def _open_account_lists_dialog(self, parent, get_accounts, on_change=None):
        """Cửa sổ tạo/đổi tên/xoá 'Danh Sách Tuỳ Chỉnh' và tick tài khoản vào từng danh sách. Khác 'Nhóm'
        (mỗi tài khoản 1 nhóm), 1 tài khoản tick được vào NHIỀU danh sách. Lưu vào data/account_lists.json
        (account_manager.load/save_account_lists), TỰ LƯU mỗi lần tick/đổi - không cần bấm Lưu.
        `get_accounts()` -> [(id, nhãn)]; `on_change()` gọi sau mỗi thay đổi để cửa sổ cha vẽ lại nút lọc."""
        from tkinter import simpledialog
        lists = account_manager.load_account_lists()
        win = ThemedToplevel(parent)
        win.title("Danh Sách Tuỳ Chỉnh (1 tài khoản ở nhiều danh sách)")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "account_lists_dialog", default="720x520")
        win.minsize(560, 360)
        _bind_esc_close(win)
        wg.autosave(win, "account_lists_dialog")

        tk.Label(win, text="📋 Chọn 1 danh sách bên trái, rồi tick các tài khoản thuộc danh sách đó ở bên phải. "
                           "Mỗi tài khoản có thể nằm trong NHIỀU danh sách. Tự lưu ngay khi tick.",
                 bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8), wraplength=680,
                 justify="left").pack(anchor="w", padx=14, pady=(12, 6))

        body = tk.Frame(win, bg=COL_PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        left = tk.Frame(body, bg=COL_PANEL)
        left.pack(side="left", fill="y")
        right = tk.Frame(body, bg=COL_PANEL)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        listbox = tk.Listbox(left, width=24, height=14, exportselection=False, bg=COL_PANEL_ALT, fg=COL_TEXT,
                             selectbackground=COL_BLUE, relief="flat", highlightthickness=0)
        listbox.pack(fill="both", expand=True)
        btns = FlowBar(left, bg=COL_PANEL)
        btns.pack(fill="x", pady=(6, 0))

        canvas = tk.Canvas(right, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(right, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        vbar.pack(side="right", fill="y")

        state = {"name": None}

        def _persist():
            account_manager.save_account_lists(lists)
            if on_change:
                on_change()

        def _refresh_names(select=None):
            listbox.delete(0, "end")
            for n in lists:
                listbox.insert("end", f"{n}  ({len(lists[n])})")
            names = list(lists)
            if select in names:
                listbox.selection_set(names.index(select))
            state["name"] = select if select in names else None
            _draw_accounts()

        def _on_select(_e=None):
            sel = listbox.curselection()
            names = list(lists)
            state["name"] = names[sel[0]] if sel else None
            _draw_accounts()

        listbox.bind("<<ListboxSelect>>", _on_select)

        def _toggle(aid, var):
            n = state["name"]
            if n is None:
                return
            ids = lists[n]
            if var.get() and aid not in ids:
                ids.append(aid)
            elif not var.get() and aid in ids:
                ids.remove(aid)
            _persist()
            names = list(lists)
            listbox.delete(names.index(n))
            listbox.insert(names.index(n), f"{n}  ({len(ids)})")
            listbox.selection_set(names.index(n))

        def _draw_accounts():
            for w in inner.winfo_children():
                w.destroy()
            n = state["name"]
            if n is None:
                tk.Label(inner, text="(Chọn hoặc tạo 1 danh sách ở bên trái)", bg=COL_PANEL,
                         fg=COL_TEXT_MUTED).pack(anchor="w", pady=10, padx=4)
                return
            for aid, label in get_accounts():
                v = tk.BooleanVar(value=aid in lists[n])
                DarkCheck(inner, label, v, command=lambda aid=aid, v=v: _toggle(aid, v),
                          bg=COL_PANEL, wraplength=380).pack(anchor="w", pady=2, padx=4)

        def _new():
            name = (simpledialog.askstring("Tạo danh sách", "Tên danh sách mới:", parent=win) or "").strip()
            if not name:
                return
            if name in lists:
                messagebox.showinfo("Trùng tên", f"Đã có danh sách '{name}'.", parent=win)
                return
            lists[name] = []
            _persist()
            _refresh_names(select=name)

        def _rename():
            old = state["name"]
            if old is None:
                return
            name = (simpledialog.askstring("Đổi tên", "Tên mới:", initialvalue=old, parent=win) or "").strip()
            if not name or name == old:
                return
            if name in lists:
                messagebox.showinfo("Trùng tên", f"Đã có danh sách '{name}'.", parent=win)
                return
            # giữ nguyên thứ tự các danh sách
            items = [(name if k == old else k, v) for k, v in lists.items()]
            lists.clear()
            lists.update(items)
            _persist()
            _refresh_names(select=name)

        def _delete():
            n = state["name"]
            if n is None:
                return
            if not messagebox.askyesno("Xoá danh sách", f"Xoá danh sách '{n}'? (tài khoản vẫn còn nguyên)",
                                       parent=win):
                return
            lists.pop(n, None)
            _persist()
            _refresh_names()

        for text, cmd, col in (("➕ Tạo", _new, COL_BLUE), ("✏️ Đổi tên", _rename, COL_GRAY_BTN),
                               ("🗑 Xoá", _delete, COL_RED)):
            btns.add(RoundedButton(btns, text, command=cmd, bg=col, container_bg=COL_PANEL,
                                    font=("Segoe UI", 8, "bold"), padx=8, pady=3))

        _refresh_names(select=next(iter(lists), None))

    # ================= ⚡ LOG NHANH (chọn NHIỀU giả lập, mỗi giả lập gán 1 tài khoản, đăng nhập đồng thời, lưu theo Nhóm) =================
    @wg.single_window("accounts_quick_log")
    def _open_quick_login_dialog(self):
        """Popup '⚡ Log Nhanh' - tick chọn 1 hay NHIỀU Giả lập, mỗi giả lập
        được gán ĐÚNG 1 Tài khoản (qua combobox riêng trên từng dòng) rồi
        đăng nhập NGAY LẬP TỨC & ĐỒNG THỜI trên TẤT CẢ giả lập đã tick
        (đăng xuất tài khoản cũ trước, nếu có Hoạt Động 'account_logout'),
        KHÔNG cần mở popup 'Xoay Vòng Tài Khoản' hay tick chọn Hoạt
        Động/chạy nguyên phiên - dùng khi cần đổi nhanh/kiểm tra nhiều tài
        khoản trên nhiều giả lập cùng lúc. Mỗi cặp Giả lập/Tài khoản được
        khởi chạy qua '_start_quick_login' RIÊNG (1 luồng nền/giả lập) nên
        các giả lập đăng nhập SONG SONG, không chờ nhau.

        Có thêm 'Nhóm Log Nhanh' (xem account_manager.load/save/delete_
        quick_login_group) - 1 bộ gán SẴN Giả lập <-> Tài khoản đã đặt
        tên, LƯU LẠI để chọn 1 phát ra đúng bộ tick + Tài khoản đó (vd
        Nhóm 1 = dàn giả lập X đi kèm 4 tài khoản A, Nhóm 2 = CÙNG dàn
        giả lập X đó nhưng đi kèm 4 tài khoản B khác) thay vì phải chọn
        tay lại từ đầu mỗi lần đổi lượt tài khoản. Bấm '🔑 Đăng Nhập Ngay'
        KHÔNG tự đóng cửa sổ này nữa - để có thể tiếp tục theo dõi/đổi
        Nhóm khác và bấm đăng nhập tiếp cho đợt giả lập khác mà không cần
        mở lại popup từ đầu."""
        if not getattr(self, "emulators", None):
            messagebox.showinfo("Chưa có giả lập",
                                 "Chưa quét được giả lập nào - bấm '🔄 Quét Giả Lập' rồi thử lại.")
            return
        accounts = account_manager.load_accounts()
        if not accounts:
            messagebox.showinfo("Chưa có Tài khoản",
                                 "Chưa có Tài khoản nào - vào '👥 Quản Lý Tài Khoản' để thêm trước.")
            return

        win = ThemedToplevel(self.root)
        win.title("⚡ Log Nhanh")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "accounts_quick_log", default="700x620")
        win.minsize(620, 420)
        wg.autosave(win, "accounts_quick_log")
        # KHÔNG transient(self.root): cửa sổ độc lập (nút riêng trên taskbar), thu nhỏ cửa sổ chính không kéo theo.
        win.focus_set()
        _bind_esc_close(win)

        tk.Label(win, text="Tick chọn 1 hay NHIỀU Giả lập, chọn Tài khoản cho từng giả lập rồi bấm "
                            "'🔑 Đăng Nhập Ngay' để đăng nhập ĐỒNG THỜI trên tất cả cùng lúc (tự đăng xuất tài "
                            "khoản cũ trước nếu có Hoạt Động 'account_logout', cần có Hoạt Động 'account_login' "
                            "để hoạt động). Có thể LƯU bộ tick+Tài khoản hiện tại thành 1 'Nhóm' để chọn lại "
                            "nhanh sau này (Nhóm dùng chung với bảng chọn tài khoản khi chạy và 👥 Quản Lý Tài Khoản):",
                 bg=COL_PANEL, fg=COL_TEXT, font=("Segoe UI", 9, "bold"),
                 wraplength=670, justify="left").pack(anchor="w", padx=14, pady=(14, 8))

        acc_by_id = {a.get("id"): a for a in accounts}
        acc_labels = [(a.get("ten_hien_thi") or a.get("username") or a.get("id")) +
                      (f"  [{a.get('nhom')}]" if a.get("nhom") else "") for a in accounts]
        acc_label_by_id = {a.get("id"): lbl for a, lbl in zip(accounts, acc_labels)}

        quick_groups = account_manager.load_assign_groups()     # kho Nhóm DÙNG CHUNG (cả bảng Chạy, 👥 Quản Lý TK)
        custom_lists = account_manager.load_account_lists()      # 📋 Danh Sách Tuỳ Chỉnh (như 👥 Quản Lý TK)

        # ----- Hàng chọn/lưu/xoá 'Nhóm' (dùng chung với bảng chọn tài khoản khi chạy) -----
        group_bar = tk.Frame(win, bg=COL_PANEL)
        group_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(group_bar, text="Nhóm:", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
        group_var = tk.StringVar(value="")
        group_combo = ttk.Combobox(group_bar, textvariable=group_var, values=sorted(quick_groups.keys()),
                                    width=20)
        group_combo.pack(side="left", padx=(4, 8))

        # ----- Hàng nút Chọn Tất Cả/Bỏ Chọn/Đăng Nhập Ngay - PACK TRƯỚC
        # vùng cuộn (side="bottom") để LUÔN CHIẾM SẴN chỗ, không bị khuất
        # trên cửa sổ nhỏ (giống _open_gan_may_tk_dialog ở dashboard_schedule.py). -----
        btn_bar = FlowBar(win, bg=COL_PANEL)
        btn_bar.pack(side="bottom", fill="x", padx=14, pady=(0, 10))

        status_lbl = tk.Label(win, text="", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "italic"),
                               wraplength=670, justify="left")
        status_lbl.pack(side="bottom", anchor="w", padx=14, pady=(0, 2))

        # ----- Lọc nhanh danh sách Tài khoản theo Nhóm / 📋 Danh Sách (giống 👥 Quản Lý Tài Khoản, 🔑 Đăng Nhập 1 Acc
        # và nút '👤 Chọn TK' ở bảng chạy) - chỉ thu gọn các lựa chọn trong ô Tài khoản của từng giả lập. -----
        filter_bar = tk.Frame(win, bg=COL_PANEL)
        filter_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(filter_bar, text="Lọc TK theo Nhóm:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=(0, 6))
        filter_btns = FlowBar(filter_bar, bg=COL_PANEL)
        filter_btns.pack(side="left", fill="x", expand=True)

        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=4)
        vbar.pack(side="right", fill="y", padx=(0, 8))

        row_state = {}  # emulator_index -> {"emulator": obj, "check_var": BooleanVar, "acc_var": StringVar, "combo": Combobox}

        for e in self.emulators:
            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=2, padx=2)

            check_var = tk.BooleanVar(value=False)
            DarkCheck(row, "", check_var, bg=COL_PANEL_ALT, box_size=14).pack(side="left", padx=(6, 2), pady=6)

            label = f"#{e.index} - {e.name}" + ("" if e.running else " (đang tắt)")
            tk.Label(row, text=label, bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 9),
                     anchor="w", width=24).pack(side="left", padx=4, pady=6)

            acc_var = tk.StringVar(value=acc_labels[0] if acc_labels else "")
            combo = ttk.Combobox(row, textvariable=acc_var, values=acc_labels, width=28, state="readonly")
            combo.pack(side="left", padx=4, pady=6, fill="x", expand=True)

            row_state[e.index] = {"emulator": e, "check_var": check_var, "acc_var": acc_var, "combo": combo}

        def _set_all(value):
            for st in row_state.values():
                st["check_var"].set(value)

        def _labels_for_filter(g):
            if g is None:
                return list(acc_labels)
            if isinstance(g, tuple):                       # ("list", tên) = 📋 Danh Sách Tuỳ Chỉnh
                ids = set(custom_lists.get(g[1], []))
                return [acc_label_by_id[a.get("id")] for a in accounts if a.get("id") in ids]
            return [acc_label_by_id[a.get("id")] for a in accounts if (a.get("nhom") or "").strip() == g]

        def _apply_account_filter(g):
            """Chỉ đổi DANH SÁCH lựa chọn của ô Tài khoản - tài khoản đang chọn sẵn ở mỗi giả lập (vd vừa áp Nhóm)
            được giữ nguyên."""
            labels = _labels_for_filter(g)
            for st in row_state.values():
                st["combo"]["values"] = labels
            shown = "Tất cả" if g is None else (f"📋 {g[1]}" if isinstance(g, tuple) else g)
            status_lbl.configure(text=f"Đang lọc Tài khoản: {shown} ({len(labels)} tài khoản).")

        filter_btns.add(RoundedButton(filter_btns, "Tất cả", command=lambda: _apply_account_filter(None),
                                      bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                      padx=8, pady=3))
        for _g in sorted({(a.get("nhom") or "").strip() for a in accounts if (a.get("nhom") or "").strip()}):
            filter_btns.add(RoundedButton(filter_btns, _g, command=lambda g=_g: _apply_account_filter(g),
                                          bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                          padx=8, pady=3))
        for _ln in custom_lists.keys():
            filter_btns.add(RoundedButton(filter_btns, f"📋 {_ln}",
                                          command=lambda ln=_ln: _apply_account_filter(("list", ln)),
                                          bg=COL_PURPLE, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                          padx=8, pady=3))

        def _refresh_group_values(select=None):
            names = sorted(quick_groups.keys())
            group_combo.configure(values=names)
            group_var.set(select if select is not None else "")

        def _apply_group():
            name = group_var.get().strip()
            mapping = quick_groups.get(name)
            if not name or mapping is None:
                messagebox.showinfo("Chưa chọn Nhóm",
                                     "Hãy chọn (hoặc gõ đúng) tên 1 Nhóm đã lưu ở ô 'Nhóm' rồi bấm lại.",
                                     parent=win)
                return
            # Nhóm dùng CHUNG với bảng chọn tài khoản khi chạy: ở đó 1 giả lập có thể có NHIỀU tài khoản, còn Log Nhanh
            # chỉ đăng nhập 1 tài khoản/giả lập -> lấy tài khoản ĐẦU TIÊN; giả lập để trống tài khoản (chạy thẳng) bỏ qua.
            missing, no_acc = [], []
            applied = multi = 0
            _set_all(False)
            for idx_str, ids in mapping.items():
                try:
                    idx = int(idx_str)
                except ValueError:
                    continue
                st = row_state.get(idx)
                good = [i for i in ids if i in acc_by_id and acc_label_by_id.get(i) is not None]
                if not st or (ids and not good):
                    missing.append(idx_str)
                    continue
                if not ids:
                    no_acc.append(idx_str)
                    continue
                st["check_var"].set(True)
                st["acc_var"].set(acc_label_by_id[good[0]])
                applied += 1
                if len(good) > 1:
                    multi += 1
            msg = f"Đã áp dụng Nhóm '{name}': {applied} giả lập."
            if multi:
                msg += f" ({multi} giả lập có nhiều tài khoản - Log Nhanh chỉ lấy tài khoản đầu tiên.)"
            if no_acc:
                msg += f" ({len(no_acc)} giả lập trong Nhóm không có tài khoản nên bỏ qua: {', '.join(no_acc)})"
            if missing:
                msg += (f" ({len(missing)} dòng trong Nhóm này bị bỏ qua vì giả lập/tài khoản không còn tồn tại: "
                        f"{', '.join(missing)})")
            status_lbl.configure(text=msg)

        def _save_group():
            name = group_var.get().strip()
            if not name:
                messagebox.showinfo("Chưa đặt tên Nhóm",
                                     "Hãy gõ 1 tên cho Nhóm (vd 'Nhóm 1') vào ô 'Nhóm' rồi bấm lại để lưu.",
                                     parent=win)
                return
            mapping = {}
            for idx, st in row_state.items():
                if not st["check_var"].get() or not st["acc_var"].get():
                    continue
                account = accounts[acc_labels.index(st["acc_var"].get())]
                mapping[str(idx)] = account.get("id")
            if not mapping:
                messagebox.showinfo("Chưa tick giả lập nào",
                                     "Hãy tick ít nhất 1 giả lập + chọn Tài khoản cho giả lập đó trước khi lưu "
                                     "thành Nhóm.", parent=win)
                return
            overwrite = name in quick_groups
            if overwrite and any(len(v) > 1 for v in quick_groups[name].values()):
                if not messagebox.askyesno("Ghi đè Nhóm", f"Nhóm '{name}' đang có giả lập gán NHIỀU tài khoản. Lưu từ Log "
                                           f"Nhanh (mỗi giả lập 1 tài khoản) sẽ làm mất các tài khoản thừa đó.\n\n"
                                           f"Vẫn ghi đè?", parent=win):
                    return
            quick_groups.clear()
            quick_groups.update(account_manager.save_assign_group(name, {k: [v] for k, v in mapping.items()}))
            _refresh_group_values(select=name)
            status_lbl.configure(text=f"Đã {'ghi đè' if overwrite else 'lưu'} Nhóm '{name}' ({len(mapping)} giả lập).")

        def _delete_group():
            name = group_var.get().strip()
            if not name or name not in quick_groups:
                messagebox.showinfo("Không tìm thấy Nhóm",
                                     "Hãy chọn đúng tên 1 Nhóm đã lưu ở ô 'Nhóm' rồi bấm lại để xoá.",
                                     parent=win)
                return
            if not messagebox.askyesno("Xoá Nhóm", f"Xoá hẳn Nhóm '{name}' đã lưu? (Nhóm dùng chung nên cũng mất ở bảng "
                                       f"chọn tài khoản khi chạy.)", parent=win):
                return
            quick_groups.clear()
            quick_groups.update(account_manager.delete_assign_group(name))
            _refresh_group_values()
            status_lbl.configure(text=f"Đã xoá Nhóm '{name}'.")

        group_bar_btns = FlowBar(group_bar, bg=COL_PANEL)
        group_bar_btns.pack(side="left", fill="x", expand=True)
        group_bar_btns.add(RoundedButton(group_bar_btns, "📂 Áp Dụng", command=_apply_group, bg=COL_PURPLE,
                                          container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=5))
        group_bar_btns.add(RoundedButton(group_bar_btns, "💾 Lưu thành Nhóm", command=_save_group, bg=COL_GRAY_BTN,
                                          container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=5))
        group_bar_btns.add(RoundedButton(group_bar_btns, "🗑️ Xoá Nhóm", command=_delete_group, bg=COL_GRAY_BTN,
                                          container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=5))

        def _confirm():
            pairs = []
            for st in row_state.values():
                if not st["check_var"].get() or not st["acc_var"].get():
                    continue
                account = accounts[acc_labels.index(st["acc_var"].get())]
                pairs.append((st["emulator"], account))
            if not pairs:
                messagebox.showinfo("Chưa chọn giả lập",
                                     "Hãy tick ít nhất 1 giả lập và chọn Tài khoản cho giả lập đó.", parent=win)
                return
            # KHÔNG đóng cửa sổ (win.destroy()) nữa - để người dùng còn thấy
            # trạng thái, đổi Nhóm khác, hoặc bấm đăng nhập tiếp cho đợt
            # giả lập khác mà không phải mở lại popup từ đầu. Mỗi cặp Giả
            # lập/Tài khoản được khởi qua '_start_quick_login' RIÊNG - mỗi
            # lần gọi tự mở 1 luồng nền (xem _worker_quick_login) nên vòng
            # lặp này chỉ tuần tự ở bước "khởi", còn việc đăng nhập thực tế
            # trên từng giả lập chạy SONG SONG với nhau.
            started, queued = [], []
            for emulator, account in pairs:
                res = self._start_quick_login(emulator, account)
                (queued if res == "queued" else started).append(emulator.name)
            parts = []
            if started:
                parts.append(f"⏳ Đã bắt đầu đăng nhập song song trên {len(started)} giả lập: "
                             f"{', '.join(started)} - theo dõi tiến trình ở khung Nhật Ký.")
            if queued:
                parts.append(f"🕒 {len(queued)} giả lập đang bận đã XẾP HÀNG CHỜ (tự đăng nhập khi rảnh, xem nút "
                             f"'⏳ Hàng Chờ'): {', '.join(queued)}.")
            status_lbl.configure(text="  ".join(parts))

        btn_bar.add(RoundedButton(btn_bar, "☑️ Chọn Tất Cả", command=lambda: _set_all(True), bg=COL_GRAY_BTN,
                                   container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=6))
        btn_bar.add(RoundedButton(btn_bar, "◻️ Bỏ Chọn", command=lambda: _set_all(False), bg=COL_GRAY_BTN,
                                   container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=10, pady=6))
        btn_bar.add(RoundedButton(btn_bar, "🔑 Đăng Nhập Ngay", command=_confirm, bg=COL_GREEN,
                                   container_bg=COL_PANEL, font=("Segoe UI", 9, "bold"), padx=16, pady=8))

    # ================= 🔑 ĐĂNG NHẬP 1 ACC (chọn ĐÚNG 1 giả lập, chọn Tài khoản qua các NÚT + lọc nhanh theo Nhóm) =================
    @wg.single_window("accounts_single_login")
    def _open_single_login_dialog(self):
        """Popup '🔑 Đăng Nhập 1 Acc' - phiên bản ĐƠN GIẢN của '⚡ Log Nhanh'
        cho trường hợp chỉ cần đổi/đăng nhập 1 Tài khoản trên 1 Giả lập:
        chọn Giả lập ở 1 combobox (chỉ chọn được 1), có hàng nút 'Lọc nhanh
        theo Nhóm' (giống '👥 Quản Lý Tài Khoản') để rút gọn danh sách, rồi
        chọn Tài khoản bằng cách BẤM 1 NÚT trong danh sách các nút - MỖI
        NÚT LÀ TÊN 1 TÀI KHOẢN (không phải dropdown, cũng không phải bảng
        dạng hàng) - nút Tài khoản đang chọn được tô nổi bật màu khác. Bấm
        '🔑 Đăng Nhập' để đăng nhập NGAY trên Giả lập đã chọn - dùng lại
        đúng luồng nền '_start_quick_login'/'_worker_quick_login' sẵn có
        của '⚡ Log Nhanh' (đăng xuất tài khoản cũ trước nếu có Hoạt Động
        'account_logout', cần có Hoạt Động 'account_login' để hoạt động)."""
        if not getattr(self, "emulators", None):
            messagebox.showinfo("Chưa có giả lập",
                                 "Chưa quét được giả lập nào - bấm '🔄 Quét Giả Lập' rồi thử lại.")
            return
        accounts = account_manager.load_accounts()
        if not accounts:
            messagebox.showinfo("Chưa có Tài khoản",
                                 "Chưa có Tài khoản nào - vào '👥 Quản Lý Tài Khoản' để thêm trước.")
            return

        win = ThemedToplevel(self.root)
        win.title("🔑 Đăng Nhập 1 Acc")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "accounts_single_login", default="640x560")
        win.minsize(520, 420)
        wg.autosave(win, "accounts_single_login")
        # KHÔNG transient(self.root): cửa sổ độc lập (nút riêng trên taskbar), thu nhỏ cửa sổ chính không kéo theo.
        win.focus_set()
        _bind_esc_close(win)

        tk.Label(win, text="Chọn 1 Giả lập, (tuỳ chọn) lọc nhanh theo Nhóm, rồi bấm chọn 1 nút Tài khoản bên "
                            "dưới (nút đang chọn được tô nổi bật), sau đó bấm '🔑 Đăng Nhập' để đăng nhập tài "
                            "khoản đó trên giả lập đã chọn (tự đăng xuất tài khoản cũ trước nếu có Hoạt Động "
                            "'account_logout', cần có Hoạt Động 'account_login' để hoạt động).",
                 bg=COL_PANEL, fg=COL_TEXT, font=("Segoe UI", 9, "bold"),
                 wraplength=610, justify="left").pack(anchor="w", padx=14, pady=(14, 8))

        # ----- Chọn 1 Giả lập -----
        emu_bar = tk.Frame(win, bg=COL_PANEL)
        emu_bar.pack(fill="x", padx=14, pady=(0, 8))
        tk.Label(emu_bar, text="Giả lập:", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
        emu_labels = [f"#{e.index} - {e.name}" + ("" if e.running else " (đang tắt)") for e in self.emulators]
        emu_by_label = {lbl: e for lbl, e in zip(emu_labels, self.emulators)}
        emu_var = tk.StringVar(value=emu_labels[0] if emu_labels else "")
        ttk.Combobox(emu_bar, textvariable=emu_var, values=emu_labels, state="readonly",
                     width=40).pack(side="left", padx=(6, 0), fill="x", expand=True)

        # ----- Lọc nhanh theo Nhóm (giống '👥 Quản Lý Tài Khoản') -----
        group_filter_bar = tk.Frame(win, bg=COL_PANEL)
        group_filter_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(group_filter_bar, text="Lọc nhanh theo Nhóm:", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=(0, 6))
        group_filter_btns = FlowBar(group_filter_bar, bg=COL_PANEL)
        group_filter_btns.pack(side="left", fill="x", expand=True)

        # ----- Ô lọc nhanh theo chữ (tên/username/Nhóm/Ghi chú) -----
        filter_bar = tk.Frame(win, bg=COL_PANEL)
        filter_bar.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(filter_bar, text="Lọc:", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
        filter_var = tk.StringVar()
        tk.Entry(filter_bar, textvariable=filter_var, bg=COL_PANEL_ALT, fg=COL_TEXT,
                  insertbackground=COL_TEXT, relief="flat").pack(side="left", padx=(6, 0), fill="x",
                                                                  expand=True, ipady=3)

        # ----- Hàng nút Đăng Nhập (PACK TRƯỚC vùng cuộn, side="bottom", để
        # luôn chiếm sẵn chỗ, không bị khuất trên cửa sổ nhỏ) -----
        btn_bar = FlowBar(win, bg=COL_PANEL)
        btn_bar.pack(side="bottom", fill="x", padx=14, pady=(0, 10))

        status_lbl = tk.Label(win, text="", bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8, "italic"),
                               wraplength=610, justify="left")
        status_lbl.pack(side="bottom", anchor="w", padx=14, pady=(0, 2))

        # ----- Vùng cuộn chứa các NÚT Tài khoản (mỗi nút = tên 1 Tài
        # khoản) - CHỌN BẰNG CÁCH BẤM 1 NÚT, không phải dropdown/bảng -----
        canvas = tk.Canvas(win, bg=COL_PANEL, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COL_PANEL)
        canvas_window_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        # QUAN TRỌNG: mỗi FlowBar con (1 cho mỗi Nhóm, tạo trong _populate
        # bên dưới) tự xếp nút bằng place() nên KHÔNG tự nới rộng theo nút
        # con - nếu để canvas tự đo kích thước mặc định (rất nhỏ, ~1px) thì
        # các nút coi như bị "giam" trong vùng 1px đó và KHÔNG hiển thị ra
        # ngoài (dù vẫn được tạo ra bình thường). Phải CHỦ ĐỘNG ép chiều
        # rộng của `inner` bằng đúng chiều rộng hiển thị của canvas mỗi khi
        # canvas đổi kích thước - mỗi FlowBar con (pack fill='x' bên trong
        # inner) sẽ tự nhận đúng chiều rộng qua cơ chế pack bình thường.
        def _on_canvas_configure(event):
            canvas.itemconfigure(canvas_window_id, width=event.width)

        canvas.bind("<Configure>", _on_canvas_configure)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=4)
        vbar.pack(side="right", fill="y", padx=(0, 8))

        acc_by_id = {a.get("id"): a for a in accounts}
        acc_buttons = {}  # id -> RoundedButton
        selected = {"id": None, "group": None}
        custom_lists = account_manager.load_account_lists()  # Danh Sách Tuỳ Chỉnh {tên: [id,...]}

        def _account_label(a):
            return a.get("ten_hien_thi") or a.get("username") or a.get("id")

        def _select_account(acc_id):
            prev = selected["id"]
            if prev is not None and prev in acc_buttons:
                acc_buttons[prev].bg_color = COL_GRAY_BTN
                acc_buttons[prev]._redraw()
            selected["id"] = acc_id
            btn = acc_buttons.get(acc_id)
            if btn is not None:
                btn.bg_color = COL_BLUE
                btn._redraw()
            acc = acc_by_id.get(acc_id)
            ten = (acc.get("ten_hien_thi") or acc.get("username") or acc.get("id")) if acc else ""
            status_lbl.configure(text=f"Đã chọn Tài khoản: {ten}")

        def _populate(group=None, text_filter=""):
            # TÁCH RIÊNG THEO TỪNG NHÓM (giống '👥 Quản Lý Tài Khoản' và
            # '📁 Mục' ở popup 'Chọn Hành Động Để Chạy') - mỗi Nhóm 1 tiêu
            # đề + 1 hàng nút riêng, thay vì 1 hàng nút phẳng gộp chung tất
            # cả Tài khoản kèm '[Nhóm]' ghi trong nhãn như trước đây. Vẽ
            # lại TOÀN BỘ từ đầu mỗi lần lọc/gõ chữ (đơn giản, không cần
            # theo dõi thứ tự cũ vì popup này chỉ dùng để CHỌN, không sửa
            # trực tiếp Nhóm của Tài khoản tại đây).
            for w in inner.winfo_children():
                w.destroy()
            acc_buttons.clear()
            needle = (text_filter or "").strip().lower()

            filtered = []
            for a in accounts:
                if isinstance(group, tuple):  # ("list", tên) = Danh Sách Tuỳ Chỉnh
                    if a.get("id") not in custom_lists.get(group[1], []):
                        continue
                elif group and (a.get("nhom") or "").strip() != group:
                    continue
                if needle:
                    haystack = " ".join([a.get("ten_hien_thi") or "", a.get("username") or "",
                                          a.get("nhom") or "", a.get("ghi_chu") or ""]).lower()
                    if needle not in haystack:
                        continue
                filtered.append(a)

            seen_groups = []
            for a in filtered:
                g = (a.get("nhom") or "").strip() or "Chưa phân nhóm"
                if g not in seen_groups:
                    seen_groups.append(g)
            by_group = {g: [] for g in seen_groups}
            for a in filtered:
                g = (a.get("nhom") or "").strip() or "Chưa phân nhóm"
                by_group[g].append(a)

            if not filtered:
                tk.Label(inner, text="(Không có Tài khoản nào khớp)", bg=COL_PANEL,
                         fg=COL_TEXT_MUTED).pack(anchor="w", pady=10, padx=4)
                return

            for g in seen_groups:
                tk.Label(inner, text=f"📁 {g}", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                         font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(10, 2), padx=4)
                flow = FlowBar(inner, bg=COL_PANEL)
                flow.pack(fill="x")
                for a in by_group[g]:
                    aid = a.get("id")
                    is_sel = (aid == selected["id"])
                    btn = RoundedButton(flow, _account_label(a), command=lambda aid=aid: _select_account(aid),
                                         bg=COL_BLUE if is_sel else COL_GRAY_BTN, container_bg=COL_PANEL,
                                         font=("Segoe UI", 9, "bold"), padx=10, pady=6)
                    flow.add(btn)
                    acc_buttons[aid] = btn

        def _apply_group_filter(g):
            selected["group"] = g
            _populate(group=g, text_filter=filter_var.get())

        groups_now = sorted({(a.get("nhom") or "").strip() for a in accounts if (a.get("nhom") or "").strip()})
        group_filter_btns.add(RoundedButton(group_filter_btns, "Tất cả", command=lambda: _apply_group_filter(None),
                                             bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                             padx=8, pady=3))
        for g in groups_now:
            group_filter_btns.add(RoundedButton(group_filter_btns, g, command=lambda g=g: _apply_group_filter(g),
                                                 bg=COL_GRAY_BTN, container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"),
                                                 padx=8, pady=3))

        for ln in custom_lists.keys():
            group_filter_btns.add(RoundedButton(group_filter_btns, f"📋 {ln}",
                                                 command=lambda ln=ln: _apply_group_filter(("list", ln)),
                                                 bg=COL_PURPLE, container_bg=COL_PANEL,
                                                 font=("Segoe UI", 8, "bold"), padx=8, pady=3))

        _populate()
        filter_var.trace_add("write", lambda *_a: _populate(group=selected["group"], text_filter=filter_var.get()))

        def _do_login():
            emulator = emu_by_label.get(emu_var.get())
            if emulator is None:
                messagebox.showinfo("Chưa chọn Giả lập", "Hãy chọn 1 Giả lập ở ô 'Giả lập' trước.", parent=win)
                return
            account = acc_by_id.get(selected["id"])
            if account is None:
                messagebox.showinfo("Chưa chọn Tài khoản",
                                     "Hãy bấm chọn 1 nút Tài khoản trong danh sách bên dưới trước.", parent=win)
                return
            res = self._start_quick_login(emulator, account)
            ten = account.get("ten_hien_thi") or account.get("username") or account.get("id")
            if res == "queued":
                status_lbl.configure(text=f"🕒 Giả lập '{emulator.name}' đang bận - đăng nhập '{ten}' đã XẾP HÀNG "
                                           f"CHỜ, sẽ tự chạy khi giả lập rảnh (xem nút '⏳ Hàng Chờ').")
            else:
                status_lbl.configure(text=f"⏳ Đã bắt đầu đăng nhập '{ten}' trên '{emulator.name}' - theo dõi "
                                           f"tiến trình ở khung Nhật Ký.")

        btn_bar.add(RoundedButton(btn_bar, "🔑 Đăng Nhập", command=_do_login, bg=COL_GREEN,
                                   container_bg=COL_PANEL, font=("Segoe UI", 9, "bold"), padx=16, pady=8))

    def _start_quick_login(self, emulator, account):
        """Kiểm tra giả lập có đang bận không rồi bắt đầu luồng nền Log
        Nhanh. Giả lập ĐANG BẬN (lịch hẹn giờ / phiên CHẠY khác) -> XẾP HÀNG
        CHỜ như các tính năng khác (job kind 'quick_login', xem
        dashboard_queue.py) - tự đăng nhập ngay khi giả lập rảnh, xem/xoá/
        đổi thứ tự ở nút '⏳ Hàng Chờ'. (Trước đây chỉ báo 'đang bận' rồi
        huỷ hẳn.) Trả về "started" (chạy ngay) hoặc "queued" (đã xếp hàng
        chờ, kể cả khi đã có sẵn 1 lượt y hệt đang chờ - không xếp trùng)."""
        if self.program_paused or emulator.index in self._busy_emulator_indexes:
            ten = account.get("ten_hien_thi") or account.get("username") or account.get("id") or "?"
            if self._queue_has_quick_login(emulator.index, account.get("id")):
                self._log("warn", f"⚡ Log Nhanh '{ten}' trên '{emulator.name}' đã có sẵn trong hàng chờ - "
                                   f"không xếp trùng thêm lượt nữa.", emulator_name=emulator.name)
                return "queued"
            self._queue_job(emulator, {"kind": "quick_login", "account": account}, f"⚡ Log Nhanh '{ten}'")
            # Chống hụt: nếu giả lập vừa rảnh ĐÚNG lúc đang xếp hàng (luồng nền nhả
            # giả lập giữa lúc kiểm tra bận và lúc thêm job) thì job sẽ nằm chờ mãi
            # tới lần nhả sau - kiểm tra lại và chạy luôn nếu đã rảnh.
            if emulator.index not in self._busy_emulator_indexes:
                self._after_emulator_freed(emulator.index)
            return "queued"
        self._begin_quick_login(emulator, account)
        return "started"

    def _begin_quick_login(self, emulator, account):
        """Bắt đầu THẬT luồng nền Log Nhanh cho (giả lập, tài khoản) - dùng
        chung cho lượt chạy ngay (_start_quick_login) lẫn lượt lấy từ hàng
        chờ ra chạy (_run_queued_quick_login_job). Không kiểm tra bận."""
        self._busy_emulator_indexes.add(emulator.index)
        # Trước đây Log Nhanh không set self.is_running/không gọi
        # _refresh_run_control_buttons() nên nút '⏹ Dừng' vẫn bị khoá
        # (disabled) suốt quá trình đăng nhập, dù stop_flag vẫn hoạt động
        # bên trong - người dùng bấm Dừng không có phản ứng gì vì nút
        # đang bị khoá. Dùng riêng 1 bộ đếm (không đụng self.is_running,
        # vốn dành cho phiên CHẠY chính) để _any_active_work() biết có
        # việc đang chạy và bật nút Dừng/Tạm Dừng lên đúng lúc.
        self._active_quicklogin_count = getattr(self, "_active_quicklogin_count", 0) + 1
        self._refresh_run_control_buttons()
        ten = account.get("ten_hien_thi") or account.get("username") or account.get("id")
        self._log("info", f"⚡ Log Nhanh: bắt đầu đăng nhập '{ten}' trên '{emulator.name}'...",
                   emulator_name=emulator.name)
        threading.Thread(target=self._worker_quick_login, args=(emulator, account), daemon=True).start()

    def _worker_quick_login(self, emulator, account):
        """Luồng nền của '⚡ Log Nhanh' - tự bật giả lập nếu đang tắt, đăng
        xuất (nếu có 'account_logout') rồi đăng nhập ĐÚNG 1 tài khoản đã
        chọn, KHÔNG chạy thêm Hoạt Động nào khác và KHÔNG áp dụng 2 tuỳ
        chọn hậu kỳ (tắt giả lập / đăng nhập TK chỉ định) - Log Nhanh chỉ
        làm đúng 1 việc: đổi/kiểm tra nhanh tài khoản đang đăng nhập."""
        self._make_stop_checker(emulator.index)()   # đang tạm dừng -> đứng chờ, chưa bật giả lập
        ready_info, _auto_started = self.emu_manager.ensure_running(
            emulator.index, timeout=120,
            on_log=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        )
        if not ready_info:
            self.root.after(0, lambda: self._finish_quick_login(emulator.index))
            return
        emulator = ready_info  # dùng thông tin MỚI NHẤT (hwnd/serial có thể đổi sau khi vừa bật lại)
        if _auto_started:
            self._wait_after_boot_for_autologin(emulator)

        if not self.emu_manager.ensure_adb_connected(emulator):
            self._log("error", f"Không thấy giả lập trong 'adb devices' (serial: {emulator.adb_serial}) sau khi "
                                f"khởi động - huỷ Log Nhanh trên giả lập này.", emulator_name=emulator.name)
            self.root.after(0, lambda: self._finish_quick_login(emulator.index))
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

        login_entry = task_registry.find_task(self.tasks, "account_login")
        logout_entry = task_registry.find_task(self.tasks, "account_logout")
        if not login_entry:
            self._log("error", "Chưa có Hoạt Động với id 'account_login' - hãy soạn kịch bản đăng nhập (dùng "
                                "{tk_user}/{tk_pass} ở bước Gõ Chữ) rồi Đăng Ký Tác Vụ với tên file "
                                "tasks/account_login.json. Đã huỷ Log Nhanh.", emulator_name=emulator.name)
            self.root.after(0, lambda: self._finish_quick_login(emulator.index))
            return

        ten = account.get("ten_hien_thi") or account.get("username") or account.get("id")

        # "Tự Login" (Hoạt Động id 'auto_login') chạy TRƯỚC Đăng Xuất - giống
        # hệt luồng Xoay Vòng/Hẹn Giờ (xem _worker_run_emulator_with_accounts ở trên):
        # phải chắc đang ở TRONG GAME thì 'account_logout' mới bấm được nút
        # Đăng Xuất. Đặc biệt quan trọng khi giả lập vừa được TỰ BẬT (đang
        # ở màn hình chủ Android, game chưa mở) - nếu bỏ qua bước này thì
        # mọi IF trong 'account_logout' đều SAI và không có gì xảy ra.
        # Thất bại KHÔNG chặn (chỉ cảnh báo) - vẫn Đăng Xuất/Đăng Nhập như
        # bình thường, đúng quy ước của luồng xoay vòng.
        if getattr(self, "auto_login_var", None) and self.auto_login_var.get():
            auto_login_entry = task_registry.find_task(self.tasks, "auto_login")
            if not auto_login_entry:
                self._log("warn", "Đã bật 'Tự Login' nhưng chưa có Hoạt Động với id 'auto_login' (xem "
                                   "'📖 Hướng Dẫn') - Log Nhanh sẽ Đăng Xuất/Đăng Nhập luôn.",
                           emulator_name=emulator.name)
            else:
                self._log("info", "⚡ Log Nhanh: chạy 'Tự Login' để vào game trước khi đổi tài khoản...",
                           emulator_name=emulator.name)
                ok_pre = self._exec_entry(engine, emulator, auto_login_entry, preset_vars=None, tracked=False,
                                          account_label=ten)
                if self._is_stop_requested(emulator.index):
                    self.root.after(0, lambda: self._finish_quick_login(emulator.index))
                    return
                if not ok_pre:
                    self._log("warn", f"Tự Login thất bại (chưa vào được game) trước khi đổi sang tài khoản "
                                       f"'{ten}' - vẫn tiếp tục Đăng Xuất/Đăng Nhập như bình thường.",
                               emulator_name=emulator.name)
        else:
            self._log("info", "⚡ Log Nhanh: đang TẮT 'Tự Login' ở thanh trên - bỏ qua bước vào game trước khi "
                               "Đăng Xuất (tick 'Tự Login' nếu muốn tự vào game trước).",
                       emulator_name=emulator.name)

        if logout_entry:
            self._exec_entry(engine, emulator, logout_entry, preset_vars=None, tracked=False, account_label=ten)
            if self._is_stop_requested(emulator.index):
                self.root.after(0, lambda: self._finish_quick_login(emulator.index))
                return

        preset_vars = {"tk_user": account.get("username", ""), "tk_pass": account.get("password", "")}
        ok = self._exec_entry(engine, emulator, login_entry, preset_vars=preset_vars, tracked=False,
                              account_label=ten)
        if ok:
            # mark_run_by_id - an toàn khi nhiều giả lập/luồng Log Nhanh
            # khác đang ghi accounts.json cùng lúc (xem docstring trong
            # account_manager.py).
            account_manager.mark_run_by_id(account.get("id"))
            self._log("success", f"⚡ Log Nhanh: đã đăng nhập '{ten}' trên '{emulator.name}'.",
                       emulator_name=emulator.name)
        else:
            self._log("error", f"⚡ Log Nhanh: đăng nhập '{ten}' trên '{emulator.name}' THẤT BẠI.",
                       emulator_name=emulator.name)

        self.root.after(0, lambda: self._finish_quick_login(emulator.index))

    def _finish_quick_login(self, emulator_index):
        """Dọn trạng thái bận sau khi luồng '_worker_quick_login' kết thúc
        (thành công/lỗi/bị huỷ đều gọi tới đây) - giải phóng giả lập và lấy
        tiếp job đang XẾP HÀNG CHỜ cho giả lập đó nếu có (xem
        _after_emulator_freed ở dashboard_schedule.py), để không làm kẹt
        hàng chờ của các tính năng khác (CHẠY tay/Xoay Vòng/Hẹn Giờ)."""
        self._busy_emulator_indexes.discard(emulator_index)
        self.stop_flags.pop(emulator_index, None)
        self.pause_flags.pop(emulator_index, None)
        self._active_quicklogin_count = max(0, getattr(self, "_active_quicklogin_count", 0) - 1)
        self._refresh_run_control_buttons()
        self._clear_current_task_for_index(emulator_index)
        session_report.REPORT.discard(emulator_index)   # Log Nhanh không thuộc tin "xong phiên"

        self._after_emulator_freed(emulator_index)
