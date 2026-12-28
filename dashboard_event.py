"""
dashboard_event.py — EventActionMixin: "🎁 Hành Động Sự Kiện" - dành cho các
sự kiện trong game chỉ diễn ra trong vài ngày (thỉnh thoảng hiện quà để
nhận): soạn 1 CHUỖI BƯỚC riêng cho từng giả lập (y hệt cách soạn "🏁 Hành
Động Cuối" - tái dùng chung self._open_steps_editor()/self._run_post_run_steps(),
KHÔNG viết lại phần thực thi), rồi bấm "▶ Bắt Đầu Sự Kiện" để chuỗi bước đó
tự LẶP LẠI SUỐT NGÀY trên các giả lập đã tick, cho tới khi bấm Dừng.

ƯU TIÊN (yêu cầu gốc của người dùng - "tích chọn thì chạy suốt cả ngày,
nhưng có hành động khác (chạy tay/hẹn giờ) thì dừng lại ưu tiên hành động
khác trước, xong lại chạy tiếp"):
  - Mỗi khi CHẠY tay / Hẹn Giờ / Nhóm Hành Động cần dùng ĐÚNG giả lập đang
    chạy Sự Kiện, Sự Kiện tự NHƯỜNG NGAY - không đợi hết cả chuỗi bước, chỉ
    đợi tới điểm dừng an toàn kế tiếp (giữa 2 bước, hoặc giữa 1 vòng lặp chờ
    ảnh - đúng độ trễ như nút "⏸ Tạm Dừng" thường, xem
    self._is_stop_requested(idx, event=True)/self._make_stop_checker(idx,
    event=True) đã sửa ở dashboard_run.py để tự kiểm tra
    self._emulator_job_queue).
  - Ngay sau khi nhường xong (self._busy_emulator_indexes.discard +
    self._after_emulator_freed), job đang xếp hàng chờ (CHẠY tay/Hẹn Giờ/
    Nhóm) được chạy NGAY, y hệt cơ chế XẾP HÀNG CHỜ sẵn có.
  - Sự Kiện tự đứng chờ giả lập rảnh trở lại rồi tự chạy tiếp (chạy LẠI TỪ
    ĐẦU chuỗi bước - chuỗi Sự Kiện thường ngắn/lặp lại được, không cố resume
    dở dang).

NGHỈ GIỮA CÁC LƯỢT: có ô 'Nghỉ (phút)' CHUNG ở thanh chính (event_interval_var) và
ô 'Nghỉ (p)' RIÊNG từng giả lập trong '🎁 Soạn Hành Động Sự Kiện Theo Giả Lập'
(self._event_interval_by_emulator) - giả lập nào ĐÃ đặt nghỉ riêng thì dùng số
riêng đó (ƯU TIÊN), để trống thì dùng nghỉ chung (xem _get_event_interval_seconds).

NGHỈ = 0 phút -> CHẠY LIÊN TỤC: xong lượt này vào lượt kế ngay (chỉ chờ ~2s cho các job khác kịp nhận giả lập),
vẫn tự NHƯỜNG khi có CHẠY tay/Hẹn Giờ/Nhóm cần giả lập (xem _worker_event_action).

GIỜ BẮT ĐẦU (HH:MM, giống Hẹn Giờ): ô 'Giờ bắt đầu' CHUNG + giờ RIÊNG từng giả lập (riêng ưu tiên hơn chung, trống = chạy
ngay khi bấm ▶). Có giờ -> luồng Sự Kiện của giả lập đó đứng chờ tới đúng giờ mới chạy lượt đầu tiên. Giờ đã qua trong
ngày: '⏰ Lưu & Hẹn Giờ Chạy' chờ tới giờ đó NGÀY MAI, '▶ Chạy' thì chạy ngay. Chỉ chặn LƯỢT ĐẦU sau khi bấm ▶, các lượt sau lặp như bình thường.

TỰ LOGIN: ô tích '🔑 Tự Login trước mỗi lượt' (event_auto_login_var) - chạy Hoạt Động 'auto_login' trước MỖI lượt Sự Kiện
(độc lập với ô 'Tự Login' ở thanh trên). Login thất bại -> bỏ qua lượt này, thử lại sau ít nhất 10s.

ĐỘC LẬP VỚI CHẠY TAY/HẸN GIỜ: Sự Kiện dùng RIÊNG self._event_stop_flags /
self._event_pause_flags (theo từng emulator_index) - KHÔNG dùng chung
self.stop_flag(s)/pause_flag(s) - nên bấm DỪNG/TẠM DỪNG ở thanh CHẠY chính
KHÔNG ảnh hưởng Sự Kiện và ngược lại; có nút Dừng/Tạm Dừng RIÊNG cho Sự Kiện
(xem stop_event_action/toggle_pause_event_action bên dưới).

Đây là 1 phần của class DashboardApp (xem dashboard.py), tách riêng thành
1 Mixin theo chức năng để dễ đọc/sửa - mọi tham chiếu "self." trong file
này trỏ vào cùng 1 instance DashboardApp như các Mixin khác.
"""

import re
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

from adb_helper import ADBHelper
from logic_engine import LogicEngine
from window_finder import WindowFinder
import task_registry
import account_manager
import activity_groups
import window_geometry as wg
from dashboard_theme import *
from dashboard_widgets import RoundedButton, DarkCheck, ToolGroup, _bind_esc_close, ThemedToplevel
from ui_scale import S   # Tỷ Lệ Giao Diện


class EventActionMixin:
    # ================= TÓM TẮT / TIỆN ÍCH =================
    def _event_rest_summary_text(self):
        """Tóm tắt nghỉ RIÊNG đang đặt, vd 'Nghỉ riêng: LD1 2p, LD3 0.5p ·
        còn lại dùng nghỉ chung 5p' - để xem lại sau khi áp."""
        mp = getattr(self, "_event_interval_by_emulator", None) or {}
        parts = []
        for k in sorted(mp, key=lambda x: (not str(x).isdigit(), int(x) if str(x).isdigit() else 0, str(x))):
            v = self._get_event_rest_override_minutes(k)
            if v is None:
                continue
            try:
                name = self._emulator_name_by_index(int(k))
            except Exception:
                name = f"#{k}"
            parts.append(f"{name} " + ("liên tục" if v == 0 else f"{v:g}p"))
        try:
            common = int(self._get_event_interval_seconds() // 60)
        except Exception:
            common = 5
        common_txt = "liên tục (0p)" if common == 0 else f"{common}p"
        if not parts:
            return f"Chưa đặt nghỉ riêng - tất cả giả lập dùng nghỉ chung {common_txt}"
        return "Nghỉ riêng: " + ", ".join(parts) + f"  ·  còn lại dùng nghỉ chung {common_txt}"

    def _event_action_summary_text(self):
        mapping = getattr(self, "_event_action_steps_by_emulator", None) or {}
        n_cfg = sum(1 for v in mapping.values() if v)
        n_active = len(getattr(self, "_event_active_indexes", None) or ())
        base = f"Đã soạn {n_cfg} giả lập" if n_cfg else "(chưa soạn giả lập nào)"
        n_rest = sum(1 for k in (getattr(self, "_event_interval_by_emulator", None) or {})
                     if self._get_event_rest_override_minutes(k) is not None)
        if n_rest:
            base += f" - nghỉ riêng {n_rest} giả lập"
        if n_active:
            base += f" - ĐANG CHẠY NỀN {n_active} giả lập"
        return base

    def _event_selected_names(self, indexes):
        out = []
        for i in indexes:
            try:
                out.append(self._emulator_name_by_index(int(i)))
            except Exception:
                out.append(f"#{i}")
        return ", ".join(out)

    def _event_selected_summary_text(self):
        """Dòng cho biết ĐANG CHỌN giả lập nào để chạy Sự Kiện (tick ở '🎁 Soạn Hành Động Sự Kiện Theo
        Giả Lập', được LƯU lại) và giả lập nào đang chạy nền."""
        sel = sorted(getattr(self, "_event_selected_indexes", None) or ())
        active = sorted(getattr(self, "_event_active_indexes", None) or ())
        if sel:
            text = f"🎯 Chọn chạy Sự Kiện: {self._event_selected_names(sel)}"
        else:
            text = "🎯 Chưa chọn giả lập riêng cho Sự Kiện → dùng giả lập đang tick ở thanh Giả Lập"
        if active:
            text += f"   ·   🟢 ĐANG CHẠY NỀN: {self._event_selected_names(active)}"
        return text

    def _event_emulators_to_start(self):
        """Giả lập sẽ được mở luồng Sự Kiện khi bấm '▶ Bắt Đầu Sự Kiện': ƯU TIÊN danh sách đã chọn (và lưu) ở
        cửa sổ soạn Sự Kiện; chưa chọn gì (hoặc không còn giả lập nào khớp) thì dùng giả lập tick ở thanh
        Giả Lập như bản cũ."""
        idxs = getattr(self, "_event_selected_indexes", None) or set()
        if idxs:
            chosen = [e for e in (getattr(self, "emulators", None) or []) if e.index in idxs]
            if chosen:
                return chosen
        return self._get_selected_emulators()

    def _refresh_event_action_summary(self):
        if hasattr(self, "lbl_event_action"):
            try:
                self.lbl_event_action.config(text=self._event_action_summary_text())
            except tk.TclError:
                pass  # cửa sổ chính đang đóng
        if hasattr(self, "lbl_event_selected"):
            try:
                self.lbl_event_selected.config(text=self._event_selected_summary_text())
            except tk.TclError:
                pass

    EVENT_REST_MIN_MINUTES = 0.5     # giá trị > 0 nhỏ hơn mức này được nâng lên; 0 = CHẠY LIÊN TỤC (không nghỉ)
    EVENT_REST_MAX_MINUTES = 240.0
    EVENT_FAIL_BACKOFF_S = 10        # Tự Login thất bại: nghỉ tối thiểu chừng này giây rồi mới thử lại

    @staticmethod
    def _parse_event_rest_text(text):
        """Đọc ô 'Nghỉ (phút)' RIÊNG của 1 giả lập: rỗng -> None (= dùng ô
        Nghỉ CHUNG); 0 -> 0.0 (= CHẠY LIÊN TỤC, không nghỉ); số khác (cho phép thập phân,
        dấu phẩy hoặc chấm) -> float phút, kẹp trong [0.5, 240]. Không đọc được -> ValueError."""
        t = str(text or "").strip().replace(",", ".")
        if not t:
            return None
        v = float(t)  # ValueError nếu gõ sai
        if v != v or v < 0:
            raise ValueError("phải >= 0")
        if v == 0:
            return 0.0
        return max(EventActionMixin.EVENT_REST_MIN_MINUTES,
                   min(v, EventActionMixin.EVENT_REST_MAX_MINUTES))

    def _get_event_rest_override_minutes(self, emulator_index):
        """Số phút nghỉ RIÊNG đã đặt cho giả lập này (self._event_interval_by_emulator),
        None nếu chưa đặt/không hợp lệ."""
        mp = getattr(self, "_event_interval_by_emulator", None) or {}
        try:
            return self._parse_event_rest_text(mp.get(str(emulator_index)))
        except (ValueError, TypeError):
            return None

    def _event_rest_text(self, emulator_index):
        v = self._get_event_rest_override_minutes(emulator_index)
        return "" if v is None else f"{v:g}"

    def _get_event_interval_seconds(self, emulator_index=None):
        """Khoảng nghỉ giữa 2 lượt chạy chuỗi bước Sự Kiện - tránh chạy dồn
        dập liên tục cả ngày.
        ƯU TIÊN: nếu truyền emulator_index và giả lập đó ĐÃ đặt ô 'Nghỉ (phút)'
        RIÊNG (trong '🎁 Soạn Hành Động Sự Kiện Theo Giả Lập') -> dùng số
        riêng đó. Không đặt riêng (hoặc không truyền index) -> dùng ô 'Nghỉ
        (phút)' CHUNG (trong ⚙ Cài Đặt), mặc định 5 phút. 0 (chung hoặc riêng) = CHẠY LIÊN TỤC."""
        if emulator_index is not None:
            own = self._get_event_rest_override_minutes(emulator_index)
            if own is not None:
                return own * 60
        try:
            v = int(float(self.event_interval_var.get()))
        except Exception:
            v = 5
        return max(0, min(v, 240)) * 60

    # ================= GIỜ BẮT ĐẦU (HH:MM) + TỰ LOGIN =================
    @staticmethod
    def _parse_event_start_text(text):
        """Đọc ô 'Giờ bắt đầu': rỗng -> None (chạy ngay khi bấm ▶); 'HH:MM' / 'H:MM' / 'HHhMM' / 'HH.MM' /
        chỉ 'H' (= H:00) -> (giờ, phút). Sai định dạng hoặc ngoài 00:00-23:59 -> ValueError."""
        t = str(text or "").strip().lower().replace(" ", "")
        if not t:
            return None
        m = re.match(r"^(\d{1,2})(?:[:h.](\d{1,2}))?$", t)
        if not m:
            raise ValueError("định dạng HH:MM")
        h, mi = int(m.group(1)), int(m.group(2) or 0)
        if not (0 <= h <= 23 and 0 <= mi <= 59):
            raise ValueError("ngoài 00:00-23:59")
        return h, mi

    def _get_event_start_override(self, emulator_index):
        """Giờ bắt đầu RIÊNG đã đặt cho giả lập này (self._event_start_by_emulator), None nếu chưa đặt/không hợp lệ."""
        mp = getattr(self, "_event_start_by_emulator", None) or {}
        try:
            return self._parse_event_start_text(mp.get(str(emulator_index)))
        except (ValueError, TypeError):
            return None

    def _event_start_text(self, emulator_index):
        v = self._get_event_start_override(emulator_index)
        return "" if v is None else f"{v[0]:02d}:{v[1]:02d}"

    def _get_event_start_hm(self, emulator_index=None):
        """(giờ, phút) bắt đầu của giả lập: ƯU TIÊN giờ RIÊNG, không có thì dùng ô CHUNG; None = chạy ngay."""
        if emulator_index is not None:
            own = self._get_event_start_override(emulator_index)
            if own is not None:
                return own
        var = getattr(self, "event_start_var", None)
        try:
            return self._parse_event_start_text(var.get() if var is not None else "")
        except (ValueError, TypeError):
            return None

    def _event_start_epoch(self, emulator_index, now=None):
        """Mốc thời gian (epoch) sẽ bắt đầu chạy lượt ĐẦU TIÊN: hôm nay lúc HH:MM nếu còn ở phía trước. Giờ đó đã
        qua: giả lập được hẹn bằng '⏰ Lưu & Hẹn Giờ Chạy' (self._event_next_day) -> HH:MM NGÀY MAI (vd 22h hẹn
        01:00); bấm '▶ Chạy' -> None = chạy ngay. Không đặt giờ -> None."""
        hm = self._get_event_start_hm(emulator_index)
        if hm is None:
            return None
        now = time.time() if now is None else now
        lt = time.localtime(now)
        target = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, hm[0], hm[1], 0, 0, 0, -1))
        if target > now:
            return target
        if emulator_index in getattr(self, "_event_next_day", ()):
            return time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday + 1, hm[0], hm[1], 0, 0, 0, -1))
        return None

    @staticmethod
    def _event_when_text(target):
        """'HH:MM hôm nay' / 'HH:MM ngày mai (dd/mm)'."""
        t = time.localtime(target)
        today = time.localtime()
        if (t.tm_year, t.tm_yday) == (today.tm_year, today.tm_yday):
            return time.strftime("%H:%M hôm nay", t)
        return time.strftime("%H:%M ngày mai (%d/%m)", t)

    def _event_start_summary_text(self):
        mp = getattr(self, "_event_start_by_emulator", None) or {}
        parts = []
        for k in sorted(mp, key=lambda x: (not str(x).isdigit(), int(x) if str(x).isdigit() else 0, str(x))):
            t = self._event_start_text(k)
            if t:
                try:
                    name = self._emulator_name_by_index(int(k))
                except Exception:
                    name = f"#{k}"
                parts.append(f"{name} {t}")
        common = self._get_event_start_hm(None)
        ctxt = f"{common[0]:02d}:{common[1]:02d}" if common else "chạy ngay"
        if not parts:
            return f"Giờ bắt đầu chung: {ctxt} (chưa đặt giờ riêng)"
        return "Giờ bắt đầu riêng: " + ", ".join(parts) + f"  ·  còn lại dùng giờ chung ({ctxt})"

    def _event_auto_login_enabled(self):
        var = getattr(self, "event_auto_login_var", None)
        try:
            return bool(var.get()) if var is not None else False
        except tk.TclError:
            return False

    def _event_run_auto_login(self, engine, emulator, booted=False):
        """Chạy Hoạt Động 'auto_login' TRƯỚC 1 lượt Sự Kiện (khi ô '🔑 Tự Login trước mỗi lượt' được tích). Trả về
        True = vào được game (hoặc không có 'auto_login' để chạy), False = thất bại/bị dừng -> bỏ lượt này."""
        idx = emulator.index
        entry = task_registry.find_task(self.tasks, "auto_login")
        if not entry:
            self._log("warn", "🎁 Đã tích 'Tự Login trước mỗi lượt' nhưng chưa có Hoạt Động với id 'auto_login' "
                               "(xem '📖 Hướng Dẫn') - chạy thẳng chuỗi Sự Kiện.", emulator_name=emulator.name)
            return True
        if booted:
            secs = self._get_boot_wait_seconds()
            if secs > 0:
                self._log("info", f"🎁 Giả lập '{emulator.name}' vừa khởi động - chờ thêm {secs}s cho game lên hẳn "
                                   f"rồi mới Tự Login...", emulator_name=emulator.name)
                end = time.time() + secs
                while time.time() < end:
                    if self._is_stop_requested(idx, event=True):
                        return False
                    time.sleep(0.5)
        ok = self._exec_entry(engine, emulator, entry, preset_vars=None, tracked=False,
                              context_label="🎁 Sự Kiện", event=True)
        if self._is_stop_requested(idx, event=True):
            return False
        if not ok:
            self._log("warn", f"🎁 Tự Login thất bại (chưa vào được game) trên '{emulator.name}' - bỏ qua lượt Sự "
                               f"Kiện này, thử lại sau.", emulator_name=emulator.name)
            return False
        return True

    def _event_wait_for_start_time(self, emulator):
        """Đứng chờ tới GIỜ BẮT ĐẦU (nếu có đặt) rồi mới cho chạy lượt đầu. Trả về False nếu bị Dừng trong lúc chờ."""
        idx = emulator.index
        target = self._event_start_epoch(idx)
        if target is None:
            hm = self._get_event_start_hm(idx)
            if hm is not None:
                self._log("info", f"🎁 '{emulator.name}': giờ bắt đầu {hm[0]:02d}:{hm[1]:02d} đã qua trong ngày - "
                                   f"chạy Sự Kiện ngay.", emulator_name=emulator.name)
            return True
        self._log("info", f"🎁 '{emulator.name}' sẽ bắt đầu Sự Kiện lúc {self._event_when_text(target)} "
                           f"(đang đứng chờ tới giờ).", emulator_name=emulator.name)
        waiting = self.__dict__.setdefault("_event_waiting_start", set())
        waiting.add(idx)
        self.__dict__.setdefault("_event_next_run", {})[idx] = target
        rearm = self.__dict__.setdefault("_event_rearm", set())
        rearm.discard(idx)
        try:
            while True:
                if self._event_stop_flags.get(idx, False) or idx not in self._event_active_indexes:
                    return False
                # Người dùng vừa bấm '💾 Lưu' / '⏰ Lưu & Hẹn Giờ Chạy' trong lúc đang chờ -> tính lại mốc giờ.
                # (Chỉ đọc lại khi bấm nút, KHÔNG đọc theo từng phím gõ: gõ '18:00' mới được '1' = 01:00 sẽ chạy nhầm.)
                if idx in rearm:
                    rearm.discard(idx)
                    target = self._event_start_epoch(idx)
                    if target is None:
                        break
                    self._event_next_run[idx] = target
                    self._log("info", f"🎁 '{emulator.name}' đổi giờ hẹn Sự Kiện sang "
                                       f"{self._event_when_text(target)}.", emulator_name=emulator.name)
                if time.time() >= target:
                    break
                time.sleep(1)
        finally:
            waiting.discard(idx)
        self._log("info", f"🎁 Đến giờ bắt đầu - '{emulator.name}' chạy Sự Kiện.", emulator_name=emulator.name)
        return True

    # ================= SOẠN CHUỖI BƯỚC (giống 🏁 Hành Động Cuối) =================
    @wg.single_window("pick_event_actions")
    def _pick_event_actions(self):
        if not getattr(self, "emulators", None):
            messagebox.showinfo("Chưa có giả lập",
                                 "Chưa quét được giả lập nào - bấm '🔄 Quét Giả Lập' rồi thử lại.")
            return

        mapping = getattr(self, "_event_action_steps_by_emulator", None)
        if mapping is None:
            mapping = {}
            self._event_action_steps_by_emulator = mapping

        accounts = account_manager.load_accounts()
        activity_items = [
            (t.get("id") or task_registry.make_task_id(t.get("file_json", "")), t.get("ten_hien_thi", "?"))
            for t in sorted(self.tasks, key=lambda e: (e.get("muc", ""), e.get("thu_tu", 0)))
        ]
        activity_group_of = {
            (t.get("id") or task_registry.make_task_id(t.get("file_json", ""))): (t.get("muc") or "")
            for t in self.tasks
        }
        # "Nhóm Hành Động" cũng chọn được như 1 Hoạt Động (giống 🏁 Hành Động Cuối/⏰ Hẹn Giờ).
        for g in activity_groups.load_groups():
            gid = f"{activity_groups.GROUP_PREFIX}{g.get('id')}"
            activity_items.append((gid, f"📦 {g.get('ten', '?')}"))
            activity_group_of[gid] = "📦 Nhóm Hành Động"

        win = ThemedToplevel(self.root)
        win.title("Chọn Hành Động Sự Kiện Theo Giả Lập")
        win.configure(bg=COL_PANEL)
        wg.restore_geometry(win, "pick_event_actions", default="760x640")
        wg.autosave(win, "pick_event_actions")
        _bind_esc_close(win)

        tk.Label(win, text="Mỗi giả lập soạn 1 CHUỖI BƯỚC (Hoạt Động thường xen kẽ Hành động hệ thống: Bật/Tắt "
                            "giả lập, Đăng Xuất, Đăng Nhập) - khi bấm '▶ Bắt Đầu Sự Kiện', chuỗi này tự LẶP LẠI "
                            "SUỐT NGÀY trên giả lập đó, tự NHƯỜNG NGAY mỗi khi CHẠY tay/Hẹn Giờ/Nhóm Hành Động "
                            "cần dùng giả lập này, rồi tự chạy tiếp ngay khi giả lập rảnh trở lại:",
                 bg=COL_PANEL, fg=COL_TEXT, font=("Segoe UI", 9, "bold"),
                 wraplength=560, justify="left").pack(anchor="w", padx=12, pady=(12, 6))

        # Nghỉ CHUNG giữa các lượt (trước đây là ô ở thanh chính, nay gom về cửa sổ ⚙ Cài Đặt này).
        common_row = tk.Frame(win, bg=COL_PANEL)
        common_row.pack(anchor="w", padx=12, pady=(0, 4))
        tk.Label(common_row, text="Nghỉ chung giữa các lượt (phút):", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0, 6))
        _sp = ttk.Spinbox(common_row, from_=0, to=240, increment=1, width=5, textvariable=self.event_interval_var)
        _sp.pack(side="left")
        _sp.bind("<FocusOut>", lambda e: self._save_settings(), add="+")
        _sp.bind("<Return>", lambda e: self._save_settings(), add="+")
        win.bind("<Destroy>", lambda e: self._save_settings() if e.widget is win else None, add="+")
        tk.Label(common_row, text="(0 = chạy liên tục · giả lập nào đặt 'Nghỉ (p)' riêng bên dưới thì dùng số riêng)",
                 bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8)).pack(side="left", padx=8)

        # Giờ bắt đầu CHUNG (HH:MM, trống = chạy ngay khi bấm ▶) + ô tích Tự Login trước mỗi lượt.
        start_row = tk.Frame(win, bg=COL_PANEL)
        start_row.pack(anchor="w", padx=12, pady=(0, 4))
        tk.Label(start_row, text="Giờ bắt đầu chung (HH:MM):", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0, 6))
        _start_ent = tk.Entry(start_row, textvariable=self.event_start_var, width=7, bg=COL_ENTRY, fg=COL_TEXT,
                              insertbackground=COL_TEXT, relief="flat", justify="center")
        _start_ent.pack(side="left")

        def _commit_common_start(_e=None):
            try:
                hm = self._parse_event_start_text(self.event_start_var.get())
            except (ValueError, TypeError):
                try:
                    _start_ent.config(fg=COL_RED)
                except tk.TclError:
                    pass
                return False
            try:
                _start_ent.config(fg=COL_TEXT)
            except tk.TclError:
                pass
            norm = "" if hm is None else f"{hm[0]:02d}:{hm[1]:02d}"
            if self.event_start_var.get() != norm:
                self.event_start_var.set(norm)
            self._save_settings()
            try:
                _refresh_start_summary()
            except NameError:
                pass
            return True
        _start_ent.bind("<FocusOut>", _commit_common_start, add="+")
        _start_ent.bind("<Return>", _commit_common_start, add="+")
        tk.Label(start_row, text="(trống = chạy ngay; giờ đã qua: ⏰ Hẹn = chờ tới ngày mai, ▶ Chạy = chạy ngay)",
                 bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8)).pack(side="left", padx=8)

        login_row = tk.Frame(win, bg=COL_PANEL)
        login_row.pack(anchor="w", padx=12, pady=(0, 4))
        DarkCheck(login_row, "🔑 Tự Login trước mỗi lượt Sự Kiện", self.event_auto_login_var, bg=COL_PANEL,
                  box_size=16).pack(side="left")
        self.event_auto_login_var.trace_add("write", lambda *_a: self._save_settings())
        tk.Label(login_row, text="(chạy Hoạt Động 'auto_login' trước MỖI lượt; thất bại thì bỏ lượt đó)",
                 bg=COL_PANEL, fg=COL_TEXT_MUTED, font=("Segoe UI", 8)).pack(side="left", padx=8)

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
        win.bind("<Destroy>", lambda e: canvas.unbind_all("<MouseWheel>") if e.widget is win else None, add="+")

        def _refresh_summary():
            self._refresh_event_action_summary()

        def _btn_label(idx):
            n = len(mapping.get(str(idx)) or [])
            return f"🎁 Sự Kiện ({n} bước)" if n else "🎁 Sự Kiện (chưa soạn)"

        # ---- Chọn nhanh nhiều giả lập cùng lúc, để soạn CHUNG 1 lần rồi áp
        # dụng đồng loạt (đỡ phải bấm '🎁 Sự Kiện' + soạn lại từng giả lập
        # một) - pick_vars chỉ tồn tại trong lúc mở dialog này, không lưu lại. ----
        # ĐÃ SỬA: tick giờ được LƯU (self._event_selected_indexes -> dashboard_settings.json) và là danh sách
        # giả lập CHẠY Sự Kiện khi bấm '▶ Bắt Đầu Sự Kiện' - trước đây là biến tạm, đóng cửa sổ là mất tick và
        # không biết giả lập nào được chọn.
        selected_set = getattr(self, "_event_selected_indexes", None)
        if selected_set is None:
            selected_set = set()
            self._event_selected_indexes = selected_set
        pick_vars = {e.index: tk.BooleanVar(value=(e.index in selected_set)) for e in self.emulators}
        row_btns = {}
        row_labels = {}
        _bulk = [False]

        def _on_pick_changed(idx):
            if pick_vars[idx].get():
                selected_set.add(idx)
            else:
                selected_set.discard(idx)
            if _bulk[0]:
                return
            self._save_settings()
            _refresh_pick_summary()
            self._refresh_event_action_summary()

        def _set_all_picks(val):
            _bulk[0] = True
            try:
                for v in pick_vars.values():
                    v.set(val)
            finally:
                _bulk[0] = False
            for _i, _v in pick_vars.items():
                if _v.get():
                    selected_set.add(_i)
                else:
                    selected_set.discard(_i)
            self._save_settings()
            _refresh_pick_summary()
            self._refresh_event_action_summary()

        def _apply_common_to_picked(chosen_ids):
            picked = [idx for idx, v in pick_vars.items() if v.get()]
            for idx in picked:
                mapping[str(idx)] = list(chosen_ids)
                if idx in row_btns:
                    row_btns[idx].set_text(_btn_label(idx))
            self._save_settings()
            _refresh_summary()
            if picked:
                names = ", ".join(self._emulator_name_by_index(idx) for idx in picked)
                self._log("info", f"🎁 Đã áp dụng CHUNG 1 chuỗi bước Sự Kiện cho [{names}].")

        def _compose_for_picked():
            picked = [idx for idx, v in pick_vars.items() if v.get()]
            if not picked:
                messagebox.showwarning("Lưu ý", "Chưa tick giả lập nào ở cột ☑ bên trái mỗi dòng - tick giả lập "
                                                 "cần soạn CHUNG rồi bấm lại nút này.")
                return
            # Lấy chuỗi bước đang có sẵn của giả lập ĐẦU TIÊN được tick làm gợi ý
            # khởi điểm (nếu có) để đỡ soạn lại từ đầu khi các giả lập đã có sẵn
            # cấu hình gần giống nhau.
            current = mapping.get(str(picked[0])) or []
            self._open_steps_editor("Soạn CHUNG Hành Động Sự Kiện (áp dụng cho các giả lập đã tick)",
                                     current, accounts, activity_items, activity_group_of,
                                     _apply_common_to_picked)

        pick_bar = tk.Frame(win, bg=COL_PANEL)
        pick_bar.pack(fill="x", padx=12, pady=(0, 6))
        RoundedButton(pick_bar, "☑ Chọn Tất Cả", command=lambda: _set_all_picks(True), bg=COL_PANEL_ALT,
                      container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=8, pady=3).pack(side="left")
        RoundedButton(pick_bar, "☐ Bỏ Chọn", command=lambda: _set_all_picks(False), bg=COL_PANEL_ALT,
                      container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=8, pady=3).pack(side="left", padx=6)
        RoundedButton(pick_bar, "🎁 Soạn Chung Cho Đã Tick", command=_compose_for_picked, bg=COL_ORANGE,
                      container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=8, pady=3).pack(side="left")

        # ---- Ô 'Nghỉ (phút)' RIÊNG từng giả lập (ƯU TIÊN hơn ô Nghỉ chung ở
        # thanh chính). Để TRỐNG = dùng ô Nghỉ chung. Lưu vào
        # self._event_interval_by_emulator {"<index>": phút}. ----
        rest_vars = {e.index: tk.StringVar(value=self._event_rest_text(e.index)) for e in self.emulators}
        rest_entries = {}
        rest_map = getattr(self, "_event_interval_by_emulator", None)
        if rest_map is None:
            rest_map = {}
            self._event_interval_by_emulator = rest_map

        def _commit_rest(idx, save=False):
            ent = rest_entries.get(idx)
            def _ent_fg(color):
                # Lúc ĐÓNG cửa sổ, ô nhập đã bị huỷ trước khi <Destroy> của cửa sổ chạy -> ent.config ném
                # TclError và làm hỏng bước lưu cuối (_commit_all_rest). Bỏ qua lỗi đó.
                if ent is not None:
                    try:
                        ent.config(fg=color)
                    except tk.TclError:
                        pass
            try:
                val = self._parse_event_rest_text(rest_vars[idx].get())
            except (ValueError, TypeError):
                _ent_fg(COL_RED)
                return False
            _ent_fg(COL_TEXT)
            if val is None:
                rest_map.pop(str(idx), None)
            else:
                rest_map[str(idx)] = val
            if save:
                self._save_settings()
            try:
                _refresh_rest_summary()
            except NameError:
                pass  # chưa dựng xong nhãn tóm tắt (lúc khởi tạo)
            return True

        def _apply_rest_to_picked():
            picked = [idx for idx, v in pick_vars.items() if v.get()]
            if not picked:
                messagebox.showwarning("Lưu ý", "Chưa tick giả lập nào ở cột ☑ bên trái mỗi dòng.")
                return
            text = bulk_rest_var.get()
            try:
                self._parse_event_rest_text(text)
            except (ValueError, TypeError):
                messagebox.showerror("Lỗi", "Số phút nghỉ không hợp lệ (vd 2, 10, 0.5, 0 = chạy liên tục) - để trống để xoá nghỉ riêng.")
                return
            for idx in picked:
                rest_vars[idx].set(text.strip())
                _commit_rest(idx)
            self._save_settings()
            shown = ("chạy liên tục (0p)" if self._parse_event_rest_text(text) == 0 else f"{text.strip()} phút") \
                if text.strip() else "dùng Nghỉ chung"
            names = ", ".join(self._emulator_name_by_index(idx) for idx in picked)
            self._log("info", f"🎁 Đã đặt nghỉ RIÊNG [{shown}] cho [{names}].")
            messagebox.showinfo("Đã áp nghỉ riêng", f"Đã đặt [{shown}] cho: {names}\n\n" + self._event_rest_summary_text())

        bulk_rest_var = tk.StringVar(value="")
        rest_bar = tk.Frame(win, bg=COL_PANEL)
        rest_bar.pack(fill="x", padx=12, pady=(0, 6), before=canvas)
        tk.Label(rest_bar, text="⏱ Nghỉ riêng (phút):", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Entry(rest_bar, textvariable=bulk_rest_var, width=6, bg=COL_ENTRY, fg=COL_TEXT,
                 insertbackground=COL_TEXT, relief="flat").pack(side="left", padx=6)
        RoundedButton(rest_bar, "Áp Cho Đã Tick", command=_apply_rest_to_picked, bg=COL_TEAL,
                      container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=8, pady=3).pack(side="left")
        tk.Label(rest_bar, text="(trống = dùng Nghỉ chung · 0 = chạy liên tục)", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=6)

        # ---- Giờ bắt đầu RIÊNG từng giả lập (ƯU TIÊN hơn giờ chung). Trống = dùng giờ chung. Lưu vào
        # self._event_start_by_emulator {"<index>": "HH:MM"}. ----
        start_vars = {e.index: tk.StringVar(value=self._event_start_text(e.index)) for e in self.emulators}
        start_entries = {}
        start_map = getattr(self, "_event_start_by_emulator", None)
        if start_map is None:
            start_map = {}
            self._event_start_by_emulator = start_map

        def _commit_start(idx, save=False):
            ent = start_entries.get(idx)

            def _fg(color):
                if ent is not None:
                    try:
                        ent.config(fg=color)
                    except tk.TclError:
                        pass
            try:
                hm = self._parse_event_start_text(start_vars[idx].get())
            except (ValueError, TypeError):
                _fg(COL_RED)
                return False
            _fg(COL_TEXT)
            if hm is None:
                start_map.pop(str(idx), None)
            else:
                start_map[str(idx)] = f"{hm[0]:02d}:{hm[1]:02d}"
            if save:
                self._save_settings()
            try:
                _refresh_start_summary()
            except NameError:
                pass
            return True

        bulk_start_var = tk.StringVar(value="")

        def _apply_start_to_picked():
            picked = [idx for idx, v in pick_vars.items() if v.get()]
            if not picked:
                messagebox.showwarning("Lưu ý", "Chưa tick giả lập nào ở cột ☑ bên trái mỗi dòng.")
                return
            text = bulk_start_var.get()
            try:
                self._parse_event_start_text(text)
            except (ValueError, TypeError):
                messagebox.showerror("Lỗi", "Giờ bắt đầu không hợp lệ (vd 08:00, 7:30) - để trống để xoá giờ riêng.")
                return
            for idx in picked:
                start_vars[idx].set(text.strip())
                _commit_start(idx)
            self._save_settings()
            names = ", ".join(self._emulator_name_by_index(idx) for idx in picked)
            shown = text.strip() or "dùng giờ chung"
            self._log("info", f"🎁 Đã đặt giờ bắt đầu RIÊNG [{shown}] cho [{names}].")

        start_bar = tk.Frame(win, bg=COL_PANEL)
        start_bar.pack(fill="x", padx=12, pady=(0, 6), before=canvas)
        tk.Label(start_bar, text="🕐 Giờ bắt đầu riêng (HH:MM):", bg=COL_PANEL, fg=COL_TEXT,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Entry(start_bar, textvariable=bulk_start_var, width=7, bg=COL_ENTRY, fg=COL_TEXT,
                 insertbackground=COL_TEXT, relief="flat", justify="center").pack(side="left", padx=6)
        RoundedButton(start_bar, "Áp Cho Đã Tick", command=_apply_start_to_picked, bg=COL_TEAL,
                      container_bg=COL_PANEL, font=("Segoe UI", 8, "bold"), padx=8, pady=3).pack(side="left")
        tk.Label(start_bar, text="(trống = dùng giờ chung)", bg=COL_PANEL, fg=COL_TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=6)

        lbl_start_summary = tk.Label(win, text=self._event_start_summary_text(), bg=COL_PANEL, fg=COL_ORANGE,
                                     font=("Segoe UI", 8, "bold"), wraplength=700, justify="left", anchor="w")
        lbl_start_summary.pack(fill="x", padx=12, pady=(0, 6), before=canvas)

        def _refresh_start_summary():
            try:
                lbl_start_summary.config(text=self._event_start_summary_text())
            except tk.TclError:
                pass

        lbl_rest_summary = tk.Label(win, text=self._event_rest_summary_text(), bg=COL_PANEL, fg=COL_ORANGE,
                                    font=("Segoe UI", 8, "bold"), wraplength=560, justify="left", anchor="w")
        lbl_rest_summary.pack(fill="x", padx=12, pady=(0, 6), before=canvas)

        lbl_pick_summary = tk.Label(win, text=self._event_selected_summary_text(), bg=COL_PANEL, fg=COL_GREEN,
                                    font=("Segoe UI", 8, "bold"), wraplength=560, justify="left", anchor="w")
        lbl_pick_summary.pack(fill="x", padx=12, pady=(0, 6), before=canvas)

        def _refresh_pick_summary():
            try:
                lbl_pick_summary.config(text=self._event_selected_summary_text())
            except tk.TclError:
                pass

        def _refresh_rest_summary():
            try:
                lbl_rest_summary.config(text=self._event_rest_summary_text())
            except tk.TclError:
                pass  # đang đóng cửa sổ - nhãn đã bị huỷ
            self._refresh_event_action_summary()

        def _commit_all_rest(_e=None):
            for _idx in list(rest_vars):
                _commit_rest(_idx)
            for _idx in list(start_vars):
                _commit_start(_idx)
            _commit_common_start()
            self._save_settings()
        win.bind("<Destroy>", lambda e: _commit_all_rest() if e.widget is win else None, add="+")

        # ---- 💾 LƯU / ⏰ LƯU & HẸN GIỜ CHẠY ----
        def _save_event_settings():
            """Kiểm tra + lưu mọi ô đang nhập; False = có ô sai định dạng (đã báo lỗi)."""
            bad = []
            if not _commit_common_start():
                bad.append("Giờ bắt đầu chung")
            for em in self.emulators:
                if em.index in start_vars and not _commit_start(em.index):
                    bad.append(f"Giờ BĐ của {em.name}")
                if em.index in rest_vars and not _commit_rest(em.index):
                    bad.append(f"Nghỉ (p) của {em.name}")
            try:
                int(self.event_interval_var.get())
            except (ValueError, tk.TclError):
                bad.append("Nghỉ chung")
            if bad:
                messagebox.showerror("Chưa lưu được", "Ô sai định dạng (giờ nhập HH:MM, nghỉ nhập số phút):\n- "
                                     + "\n- ".join(bad), parent=win)
                return False
            self._save_settings()
            # luồng Sự Kiện đang đứng chờ giờ -> nhận giờ mới
            self.__dict__.setdefault("_event_rearm", set()).update(
                getattr(self, "_event_waiting_start", set()))
            _refresh_pick_summary()
            _refresh_summary()
            return True

        def _on_save_click():
            if not _save_event_settings():
                return
            # Đã đặt Giờ bắt đầu cho giả lập nào cần chạy Sự Kiện -> bấm 💾 Lưu cũng TỰ HẸN GIỜ (như '⏰ Lưu & Hẹn
            # Giờ Chạy'), khỏi phải bấm thêm nút khác mới chạy.
            if any(self._get_event_start_hm(em.index) is not None for em in self._event_emulators_to_start()):
                _on_save_and_arm()
                return
            msg = "Đã lưu cài đặt Sự Kiện."
            pending = [em.name for em in self._event_emulators_to_start()
                       if em.index not in self._event_active_indexes
                       and self._get_event_start_hm(em.index) is not None]
            if pending:
                msg += (f"\n\nCHƯA hẹn chạy cho: {', '.join(pending)}.\nBấm '⏰ Lưu & Hẹn Giờ Chạy' để chương "
                        f"trình chờ tới giờ rồi tự chạy.")
            self._log("success", "🎁 " + msg.replace("\n\n", " ").replace("\n", " "))
            messagebox.showinfo("Đã lưu", msg, parent=win)

        def _on_save_and_arm():
            if not _save_event_settings():
                return
            targets = self._event_emulators_to_start()
            active_before = set(self._event_active_indexes)
            # luồng đang chờ sẵn cũng chuyển sang kiểu hẹn (giờ đã qua = ngày mai) rồi tính lại mốc
            self.__dict__.setdefault("_event_next_day", set()).update(em.index for em in targets)
            self.__dict__.setdefault("_event_rearm", set()).update(
                getattr(self, "_event_waiting_start", set()))
            self.start_event_action(next_day=True)      # tự cảnh báo nếu chưa chọn giả lập nào
            if not targets:
                return
            lines = []
            for em in targets:
                idx = em.index
                at = self._event_start_epoch(idx)
                if idx not in self._event_active_indexes:
                    lines.append(f"✖ {em.name}: CHƯA soạn chuỗi bước Sự Kiện - không chạy")
                elif idx in active_before and idx not in getattr(self, "_event_waiting_start", set()):
                    lines.append(f"• {em.name}: đang chạy sẵn (muốn hẹn lại: bấm ⏹ Dừng rồi bấm nút này)")
                elif at:
                    lines.append(f"⏰ {em.name}: sẽ chạy lúc {self._event_when_text(at)}")
                else:
                    lines.append(f"▶ {em.name}: không đặt giờ - chạy ngay")
                if idx in row_labels:
                    row_labels[idx].config(
                        text=("🟢 " if idx in self._event_active_indexes else "") + em.name)
            _refresh_pick_summary()
            messagebox.showinfo("Hẹn giờ Sự Kiện", "\n".join(lines) +
                                "\n\nGiữ chương trình mở; tắt chương trình là phải hẹn lại.", parent=win)

        # pack TRƯỚC vùng cuộn để hàng nút luôn nằm ở đáy, không bị vùng cuộn đẩy khuất
        action_bar = tk.Frame(win, bg=COL_PANEL)
        action_bar.pack(side="bottom", fill="x", padx=12, pady=10, before=canvas)
        for _text, _cmd, _bg in (("💾 Lưu", _on_save_click, COL_BLUE),
                                 ("⏰ Lưu & Hẹn Giờ Chạy", _on_save_and_arm, COL_ORANGE),
                                 ("Đóng", win.destroy, COL_GREEN)):
            RoundedButton(action_bar, _text, command=_cmd, bg=_bg, container_bg=COL_PANEL,
                          font=("Segoe UI", 9, "bold"), padx=16, pady=6).pack(side="left", padx=(0, 8))

        for e in self.emulators:
            row = tk.Frame(inner, bg=COL_PANEL_ALT)
            row.pack(fill="x", pady=3, padx=4)
            DarkCheck(row, "", pick_vars[e.index], bg=COL_PANEL_ALT, box_size=16).pack(side="left", padx=(6, 0))
            name_lbl = tk.Label(row, text=(("🟢 " if e.index in self._event_active_indexes else "") + e.name),
                                bg=COL_PANEL_ALT, fg=COL_TEXT, font=("Segoe UI", 9, "bold"),
                                width=16, anchor="w")
            name_lbl.pack(side="left", padx=8, pady=6)
            row_labels[e.index] = name_lbl
            pick_vars[e.index].trace_add("write", lambda *_a, _i=e.index: _on_pick_changed(_i))

            btn = RoundedButton(row, _btn_label(e.index), bg=COL_ORANGE, container_bg=COL_PANEL_ALT,
                                 font=("Segoe UI", 8, "bold"), padx=8, pady=3)
            btn.pack(side="right", padx=8, pady=4)
            row_btns[e.index] = btn

            # Ô nghỉ RIÊNG của giả lập này (trống = dùng Nghỉ chung).
            ent = tk.Entry(row, textvariable=rest_vars[e.index], width=5, bg=COL_ENTRY, fg=COL_TEXT,
                           insertbackground=COL_TEXT, relief="flat", justify="center")
            ent.pack(side="right", padx=(0, 2), pady=4)
            tk.Label(row, text="Nghỉ (p):", bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED,
                     font=("Segoe UI", 8)).pack(side="right")
            rest_entries[e.index] = ent
            rest_vars[e.index].trace_add("write", lambda *_a, _i=e.index: _commit_rest(_i))
            ent.bind("<FocusOut>", lambda _ev, _i=e.index: _commit_rest(_i, save=True))
            ent.bind("<Return>", lambda _ev, _i=e.index: _commit_rest(_i, save=True))

            # Giờ bắt đầu RIÊNG của giả lập này (HH:MM, trống = dùng giờ chung).
            sent = tk.Entry(row, textvariable=start_vars[e.index], width=6, bg=COL_ENTRY, fg=COL_TEXT,
                            insertbackground=COL_TEXT, relief="flat", justify="center")
            sent.pack(side="right", padx=(0, 8), pady=4)
            tk.Label(row, text="Giờ BĐ:", bg=COL_PANEL_ALT, fg=COL_TEXT_MUTED,
                     font=("Segoe UI", 8)).pack(side="right")
            start_entries[e.index] = sent
            start_vars[e.index].trace_add("write", lambda *_a, _i=e.index: _commit_start(_i))
            sent.bind("<FocusOut>", lambda _ev, _i=e.index: _commit_start(_i, save=True))
            sent.bind("<Return>", lambda _ev, _i=e.index: _commit_start(_i, save=True))

            def _open_editor(idx=e.index, btn=btn):
                self._open_event_steps_editor(idx, accounts, activity_items, activity_group_of,
                                               on_saved=lambda: (btn.set_text(_btn_label(idx)), _refresh_summary()))
            btn.command = _open_editor

    def _open_event_steps_editor(self, emulator_index, accounts, activity_items, activity_group_of, on_saved=None):
        """Soạn Hành Động Sự Kiện của 1 GIẢ LẬP (self._event_action_steps_by_emulator) -
        wrapper mỏng quanh self._open_steps_editor() (TÁI DÙNG NGUYÊN XI popup
        '🎯 Chọn Hoạt Động' + '⚙ Thao tác hệ thống' đã có ở dashboard_run.py,
        y hệt cách '🏁 Hành Động Cuối' đang dùng)."""
        mapping = getattr(self, "_event_action_steps_by_emulator", None)
        if mapping is None:
            mapping = {}
            self._event_action_steps_by_emulator = mapping
        current = mapping.get(str(emulator_index)) or []

        def _on_save(chosen_ids):
            mapping[str(emulator_index)] = list(chosen_ids)
            self._save_settings()
            if on_saved:
                on_saved()

        self._open_steps_editor("Chọn Hành Động Sự Kiện (Hoạt Động + Hành động hệ thống)", current, accounts,
                                 activity_items, activity_group_of, _on_save)

    # ================= BẮT ĐẦU / TẠM DỪNG / DỪNG =================
    def start_event_action(self, next_day=False):
        """Bắt đầu chạy nền Sự Kiện trên các giả lập ĐANG ĐƯỢC TICK ở thanh
        Giả Lập (self._get_selected_emulators(), giống mọi nút CHẠY khác) -
        mỗi giả lập ĐÃ SOẠN chuỗi bước (self._event_action_steps_by_emulator)
        và CHƯA đang chạy sẵn sẽ được mở 1 luồng nền riêng
        (_worker_event_action), tự lặp lại tới khi bấm Dừng."""
        selected_emulators = self._event_emulators_to_start()
        if not selected_emulators:
            messagebox.showwarning("Lưu ý", "Chưa chọn giả lập nào để Bắt Đầu Sự Kiện! Tick giả lập ở '🎁 Soạn Hành "
                                             "Động Sự Kiện Theo Giả Lập' (được lưu lại) hoặc tick ở thanh Giả Lập.")
            return
        mapping = getattr(self, "_event_action_steps_by_emulator", None) or {}
        started, skipped = [], []
        next_day_set = self.__dict__.setdefault("_event_next_day", set())
        for e in selected_emulators:
            # next_day=True ('⏰ Lưu & Hẹn Giờ Chạy'): giờ hẹn đã qua thì chờ tới NGÀY MAI, kể cả luồng đang chờ sẵn.
            if next_day:
                next_day_set.add(e.index)
            elif e.index not in self._event_active_indexes:
                next_day_set.discard(e.index)
            ids = mapping.get(str(e.index)) or []
            if not ids:
                skipped.append(e.name)
                continue
            if e.index in self._event_active_indexes:
                continue  # đã đang chạy sẵn rồi - không mở thêm luồng thứ 2 trên cùng 1 giả lập
            self._event_stop_flags[e.index] = False
            self._event_pause_flags[e.index] = False
            self._event_active_indexes.add(e.index)
            started.append(e.name)
            threading.Thread(target=self._worker_event_action, args=(e,), daemon=True).start()
        if started:
            self._log("info", f"🎁 Bắt đầu Hành Động Sự Kiện (chạy nền suốt ngày, tự nhường ưu tiên cho CHẠY "
                               f"tay/Hẹn Giờ/Nhóm Hành Động) trên [{', '.join(started)}].")
        if skipped:
            self._log("warn", f"🎁 Bỏ qua [{', '.join(skipped)}] - chưa soạn Hành Động Sự Kiện cho giả lập này "
                               f"(bấm '🎁 Soạn Hành Động Sự Kiện Theo Giả Lập').")
        self._refresh_event_action_summary()

    def _event_targets_from_ui(self):
        """Danh sách emulator_index để áp dụng Tạm Dừng/Dừng Sự Kiện - ưu
        tiên đúng các giả lập ĐANG ĐƯỢC TICK ở thanh Giả Lập (nếu trong số
        đó có giả lập đang chạy Sự Kiện); không tick trúng giả lập nào đang
        chạy Sự Kiện thì áp dụng cho TẤT CẢ giả lập đang chạy Sự Kiện (giống
        '🌐 Tất cả giả lập' ở nút Dừng/Tạm Dừng CHẠY tay)."""
        active = set(self._event_active_indexes)
        if not active:
            return []
        ticked = {e.index for e in self._get_selected_emulators()} & active
        return sorted(ticked) if ticked else sorted(active)

    def stop_event_action(self):
        targets = self._event_targets_from_ui()
        if not targets:
            messagebox.showinfo("Sự Kiện", "Hiện không có giả lập nào đang chạy Hành Động Sự Kiện.")
            return
        for idx in targets:
            self._event_stop_flags[idx] = True
            self._event_pause_flags[idx] = False
        names = ", ".join(self._emulator_name_by_index(idx) for idx in targets)
        self._log("warn", f"🎁 Người dùng bấm DỪNG Sự Kiện trên [{names}] - sẽ dừng lại ở điểm an toàn kế tiếp "
                           f"(không huỷ dở bước đang chạy dở nếu có).")

    def toggle_pause_event_action(self):
        targets = self._event_targets_from_ui()
        if not targets:
            messagebox.showinfo("Sự Kiện", "Hiện không có giả lập nào đang chạy Hành Động Sự Kiện.")
            return
        # Đảo NGƯỢC theo trạng thái của giả lập ĐẦU TIÊN trong danh sách rồi áp
        # dụng ĐỒNG LOẠT 1 chiều (tất cả cùng Tạm Dừng hoặc cùng Tiếp Tục) -
        # tránh rối khi mỗi giả lập đang ở 1 trạng thái khác nhau lúc bấm hàng loạt.
        new_state = not self._event_pause_flags.get(targets[0], False)
        for idx in targets:
            self._event_pause_flags[idx] = new_state
        names = ", ".join(self._emulator_name_by_index(idx) for idx in targets)
        if new_state:
            self._log("warn", f"🎁 Đã TẠM DỪNG Sự Kiện trên [{names}] - bấm lại để Tiếp Tục.")
        else:
            self._log("info", f"🎁 Đã TIẾP TỤC Sự Kiện trên [{names}].")
        if hasattr(self, "btn_event_pause"):
            self.btn_event_pause.set_text("▶ Tiếp Tục" if new_state else "⏸ Tạm Dừng")

    # ================= 📋 BẢNG HÀNH ĐỘNG TIẾP THEO (mỗi giả lập 1 dòng) =================
    _NEXT_TABLE_COLS = (("emu", "Giả lập", 90), ("now", "Đang chạy", 150), ("queue", "⏳ Tiếp theo (hàng chờ)", 190),
                        ("sched", "⏰ Lịch hẹn giờ kế tiếp", 190), ("event", "🎁 Sự Kiện", 140))

    def _build_next_action_table(self, parent):
        """Khối '📋 HÀNH ĐỘNG TIẾP THEO' (tạo trong `parent`, TRẢ VỀ ToolGroup để người gọi pack/grid): bảng mỗi giả lập 1 dòng cho biết RÕ việc
        đang chạy, việc kế tiếp trong HÀNG CHỜ (xếp khi giả lập bận), lịch Hẹn Giờ kế tiếp và trạng thái 🎁 Sự Kiện.
        Tự làm mới mỗi giây (chỉ sửa dòng nào đổi nội dung)."""
        g = ToolGroup(parent, "📋 HÀNH ĐỘNG TIẾP THEO (từng giả lập)", accent=COL_TEAL, expand_body=True)
        r = g.new_row(expand=True)
        cols = [c[0] for c in self._NEXT_TABLE_COLS]
        tree = ttk.Treeview(r, columns=cols, show="headings", height=5, selectmode="none")
        for key, text, width in self._NEXT_TABLE_COLS:
            tree.heading(key, text=text)
            tree.column(key, width=S(width), minwidth=S(60), anchor="w", stretch=True)
        vb = ttk.Scrollbar(r, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vb.set)
        tree.pack(side="left", fill="both", expand=True)
        vb.pack(side="left", fill="y")
        tree.tag_configure("busy", foreground="#2ecc71")
        tree.tag_configure("queued", foreground="#f2994a")
        self._next_table = tree
        self._next_table_cache = {}
        try:
            self.root.after(1500, self._next_table_tick)
        except Exception:
            pass
        return g

    @staticmethod
    def _short(text, mx):
        text = str(text or "")
        return text if len(text) <= mx else text[:mx - 1] + "…"

    def _next_table_row(self, e):
        """(giả lập, đang chạy, hàng chờ, lịch hẹn giờ, sự kiện, tag) của giả lập `e`."""
        idx = e.index
        busy = idx in self._busy_emulator_indexes
        is_event = idx in getattr(self, "_event_cycle_indexes", ())
        paused = bool(self._ctl_is_paused(idx)) if busy and hasattr(self, "_ctl_is_paused") else False
        if busy and is_event:
            now = "🎁 Sự Kiện đang chạy" + (" (tạm dừng)" if paused else "")
        elif busy:
            try:
                now = self._ctl_status_text(idx)
            except Exception:
                now = "Đang chạy"
            now = "▶ " + now + (" ⏸" if paused else "")
        else:
            now = "— rảnh —" + ("" if e.running else " (giả lập tắt)")

        queue_txt = "—"
        try:
            jobs = self._queue_snapshot().get(idx) or []
            if jobs:
                label, _c, detail = self._queue_job_summary(jobs[0])
                queue_txt = f"{label}: {detail}" + (f"  (+{len(jobs) - 1})" if len(jobs) > 1 else "")
        except Exception:
            pass

        try:
            sched = self._next_schedule_text(idx) or "chưa có lịch"
        except Exception:
            sched = "—"

        active = idx in getattr(self, "_event_active_indexes", ())
        mapping = getattr(self, "_event_action_steps_by_emulator", None) or {}
        if active:
            if idx in getattr(self, "_event_waiting_start", ()):
                nxt = (getattr(self, "_event_next_run", None) or {}).get(idx)
                ev = ("⏳ chờ giờ BĐ " + time.strftime("%H:%M", time.localtime(nxt))) if nxt else "⏳ chờ giờ bắt đầu"
            elif self.program_paused or self._event_pause_flags.get(idx, False):
                ev = "⏸ tạm dừng"
            elif is_event:
                ev = "đang chạy lượt"
            else:
                nxt = (getattr(self, "_event_next_run", None) or {}).get(idx)
                if busy:
                    ev = "chờ giả lập rảnh"
                elif nxt and nxt > time.time():
                    ev = "nghỉ - lượt kế " + time.strftime("%H:%M", time.localtime(nxt))
                else:
                    ev = "sắp chạy lượt mới"
        elif mapping.get(str(idx)):
            ev = "đã soạn - chưa chạy" + (" (đã chọn)" if idx in (getattr(self, "_event_selected_indexes", None) or ()) else "")
        else:
            ev = "—"
        tag = "busy" if busy else ("queued" if queue_txt != "—" else "")
        return (f"#{idx} {e.name}", self._short(now, 44), self._short(queue_txt, 56), self._short(sched, 60), ev), tag

    def _next_table_tick(self):
        tree = getattr(self, "_next_table", None)
        try:
            if tree is None or not tree.winfo_exists():
                return
        except Exception:
            return
        try:
            self._refresh_next_action_table()
        except Exception:
            pass
        try:
            self.root.after(1000, self._next_table_tick)
        except Exception:
            pass

    def _refresh_next_action_table(self):
        tree = self._next_table
        cache = self._next_table_cache
        emus = list(getattr(self, "emulators", None) or [])
        want = {str(e.index): self._next_table_row(e) for e in emus}
        for iid in list(cache):
            if iid not in want:
                try:
                    tree.delete(iid)
                except tk.TclError:
                    pass
                cache.pop(iid, None)
        for e in emus:
            iid = str(e.index)
            vals, tag = want[iid]
            if iid not in cache:
                tree.insert("", "end", iid=iid, values=vals, tags=(tag,) if tag else ())
                cache[iid] = (vals, tag)
            elif cache[iid] != (vals, tag):
                tree.item(iid, values=vals, tags=(tag,) if tag else ())
                cache[iid] = (vals, tag)

    # ================= LUỒNG NỀN (1 luồng / 1 giả lập) =================
    def _worker_event_action(self, emulator):
        idx = emulator.index
        logged_waiting = False
        logged_continuous = False
        try:
            # GIỜ BẮT ĐẦU: đứng chờ tới giờ đã đặt rồi mới chạy lượt đầu (không đặt/đã qua giờ = chạy ngay).
            if not self._event_wait_for_start_time(emulator):
                return
            while idx in self._event_active_indexes and not self._event_stop_flags.get(idx, False):
                # Tạm dừng RIÊNG của Sự Kiện - đứng chờ tại đây, vẫn kiểm tra
                # Dừng để nút Dừng luôn có tác dụng ngay cả khi đang tạm dừng.
                while (self.program_paused or self._event_pause_flags.get(idx, False)) \
                        and not self._event_stop_flags.get(idx, False):
                    time.sleep(0.3)
                if self._event_stop_flags.get(idx, False):
                    break

                mapping = getattr(self, "_event_action_steps_by_emulator", None) or {}
                ids = mapping.get(str(idx)) or []
                if not ids:
                    # Chuỗi bước vừa bị xoá/chưa soạn - đứng chờ, tự kiểm tra lại
                    # định kỳ thay vì thoát hẳn luồng (người dùng có thể soạn lại
                    # ngay trong lúc Sự Kiện đang "Bắt Đầu").
                    time.sleep(15)
                    continue

                # Nhường giả lập nếu đang bận (CHẠY tay/Hẹn Giờ/Nhóm/1 lượt Sự
                # Kiện khác) - KHÔNG tự xếp hàng chờ qua self._queue_job (Sự
                # Kiện không phải job "phải chạy đúng 1 lần" như CHẠY tay/Hẹn
                # Giờ - bỏ lỡ 1 lượt cũng không sao, tự thử lại ngay vòng sau).
                if idx in self._busy_emulator_indexes or getattr(self, "_emulator_job_queue", {}).get(idx):
                    if not logged_waiting:
                        self._log("info", f"🎁 Giả lập '{emulator.name}' đang bận (CHẠY tay/Hẹn Giờ/Nhóm Hành "
                                           f"Động khác) - Sự Kiện đứng chờ, sẽ tự chạy tiếp ngay khi rảnh.",
                                   emulator_name=emulator.name)
                        logged_waiting = True
                    time.sleep(2)
                    continue
                logged_waiting = False

                booted_now = False
                fresh = self.emu_manager.find_by_index(idx) or emulator
                if not self.emu_manager.is_ready(fresh):
                    self._log("info", f"🎁 Giả lập '{fresh.name}' đang tắt - Sự Kiện tự bật...",
                               emulator_name=fresh.name)
                    ready, _auto_started = self.emu_manager.ensure_running(
                        idx, timeout=120,
                        on_log=lambda lvl, msg, _e=fresh: self._log(lvl, f"🎁 {msg}", emulator_name=_e.name))
                    if not ready:
                        self._log("error", f"🎁 Không tự bật được giả lập '{fresh.name}' - Sự Kiện thử lại sau "
                                            f"60s.", emulator_name=fresh.name)
                        time.sleep(60)
                        continue
                    fresh = ready
                    booted_now = bool(_auto_started)
                emulator = fresh

                self._busy_emulator_indexes.add(idx)
                self._event_cycle_indexes.add(idx)
                cycle_ok = True
                try:
                    cycle_ok = self._run_one_event_cycle(emulator, ids, booted=booted_now)
                finally:
                    self._event_cycle_indexes.discard(idx)
                    self._busy_emulator_indexes.discard(idx)
                    # Nhả giả lập NGAY - nếu có job CHẠY tay/Hẹn Giờ/Nhóm nào
                    # đang xếp hàng chờ đúng giả lập này, job đó được chạy
                    # NGAY LẬP TỨC ở đây, không cần đợi vòng kiểm tra kế tiếp.
                    self._after_emulator_freed(idx)

                if self._event_stop_flags.get(idx, False):
                    break

                # Nghỉ giữa các lượt (ô 'Nghỉ giữa lượt (phút)') - chờ theo
                # TỪNG GIÂY để Dừng/Tạm Dừng vẫn phản hồi ngay trong lúc nghỉ,
                # không phải đợi hết cả khoảng nghỉ mới nhận ra.
                rest_s = self._get_event_interval_seconds(idx)
                if cycle_ok is False and rest_s < self.EVENT_FAIL_BACKOFF_S:
                    rest_s = self.EVENT_FAIL_BACKOFF_S      # lượt vừa thất bại (Tự Login/ADB) - không thử dồn dập
                elif rest_s <= 0:
                    # NGHỈ = 0 -> CHẠY LIÊN TỤC. Chỉ chờ ngắn để job CHẠY tay/Hẹn Giờ/Nhóm vừa được `_after_emulator_freed`
                    # lấy giả lập kịp đánh dấu bận (vòng sau thấy bận thì tự đứng chờ), không phải nghỉ thật.
                    if not logged_continuous:
                        self._log("info", f"🎁 '{emulator.name}' đặt nghỉ 0 phút - Sự Kiện chạy LIÊN TỤC (vẫn tự nhường "
                                           f"khi có CHẠY tay/Hẹn Giờ/Nhóm cần giả lập này).", emulator_name=emulator.name)
                        logged_continuous = True
                    rest_s = 2
                    self.__dict__.setdefault("_event_next_run", {}).pop(idx, None)
                if rest_s > 2 and self._get_event_rest_override_minutes(idx) is not None:
                    self._log("info", f"🎁 '{emulator.name}' nghỉ {rest_s / 60:g} phút (nghỉ RIÊNG của giả lập này) "
                                       f"rồi chạy lượt tiếp.", emulator_name=emulator.name)
                rest_end = time.time() + rest_s
                if rest_s > 2:
                    self.__dict__.setdefault("_event_next_run", {})[idx] = rest_end   # cho bảng 'Hành Động Tiếp Theo'
                while time.time() < rest_end:
                    if self._event_stop_flags.get(idx, False):
                        break
                    time.sleep(1)
        except Exception as e:
            self._log("error", f"🎁 Lỗi Hành Động Sự Kiện trên '{emulator.name}': {e}", emulator_name=emulator.name)
        finally:
            self._event_active_indexes.discard(idx)
            self.__dict__.setdefault("_event_waiting_start", set()).discard(idx)
            self.__dict__.setdefault("_event_next_run", {}).pop(idx, None)
            self._event_stop_flags.pop(idx, None)
            self._event_pause_flags.pop(idx, None)
            self.root.after(0, self._refresh_event_action_summary)
            self._log("info", f"🎁 Hành Động Sự Kiện trên '{emulator.name}' đã DỪNG HẲN.",
                       emulator_name=emulator.name)

    def _run_one_event_cycle(self, emulator, ids, booted=False):
        """Chạy ĐÚNG 1 LƯỢT chuỗi bước Sự Kiện trên `emulator` - tự dựng
        ADB/WindowFinder/LogicEngine riêng cho lượt này (giống
        _run_login_check_standalone ở dashboard_run.py), rồi giao thẳng cho
        self._run_post_run_steps(..., event=True) (LÕI dùng chung với 🏁
        Hành Động Cuối) để thực thi - KHÔNG viết lại phần chạy bước. Trả về False nếu lượt bị bỏ vì lỗi (mất ADB / Tự
        Login thất bại) để luồng nền nghỉ tối thiểu EVENT_FAIL_BACKOFF_S giây rồi mới thử lại; còn lại True."""
        if not self.emu_manager.ensure_adb_connected(emulator):
            self._log("error", f"🎁 Không thấy giả lập '{emulator.name}' trong 'adb devices' - bỏ qua lượt Sự "
                                f"Kiện này, thử lại ở lượt kế tiếp.", emulator_name=emulator.name)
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
            stop_checker=self._make_stop_checker(emulator.index, event=True),
            popup_notifier=lambda msg, dur=0, bg=None, fg=None, alpha=None, pos_box=None, _wf=wf:
                self._show_ingame_popup(_wf, msg, dur, bg, fg, alpha, pos_box),
            logger=lambda lvl, msg, _e=emulator: self._log(lvl, msg, emulator_name=_e.name)
        )
        # 🔑 Tự Login trước MỖI lượt (ô tích trong ⚙ Cài Đặt Sự Kiện) - thất bại thì bỏ lượt này.
        if self._event_auto_login_enabled():
            if not self._event_run_auto_login(engine, emulator, booted=booted):
                return False
        self._run_post_run_steps(engine, emulator, ids, tag="🎁 Sự Kiện", event=True)
        return True
