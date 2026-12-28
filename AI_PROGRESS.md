## Đợt mới (2026-12-28) - NÂNG CẤP TỐI ƯU bản 25: 11 LỖI TỪ PHIÊN 18:21 (patch `upgrade_bot_v25.patch`, áp lên bản `bots/upgrade_bot.py` người dùng gửi kèm - bản đó CHƯA có trên repo; chỉ sửa file này)
- 'Cách Nhận': `AdbUI._close_popup` (tối nền + không thấy nút Tăng cấp) đóng bằng X, đặt `shortage`; bot dừng riêng loại vé (`short_tickets`, `_take_shortage`, `_settle_shortage`). Gọi ở press, press_many, _x10_state, next_item, _rescue_page.
- Số dư: mất dấu chấm (×10) sửa ở mọi màn; đã bấm nâng loại vé nào (`_spent_tk`) thì số đọc TĂNG không bao giờ được nhận; mốc đầu to đúng 10 lần thì 2 lần đọc đúng là sửa.
- Giá: `_price_suspect` / `_check_price` (thấp hơn giá đã biết, >2 lần khi giá >= 1000, Nhà tắm dưới khác 1000+40×cấp) -> đọc lại 3 lần; đối chiếu cả giá đã lưu. Bước giá < 500 chỉ học khi vé trừ đúng bằng giá.
- Số vé rút gọn: mức trừ < 20 bước hiển thị thì không so số dư (`_spend_visible`), kiểm bằng giá trên nút.
- Giá '?' : đọc lại 3 lần; sau nâng thử tính theo công thức ở mọi màn. Bảng: hàng từng mở mà thiếu vé ghi 'thiếu vé'. Tổng kết đọc lại số dư (`_refresh_balance`).
- File kết quả mới đặt tên theo hình ô 1 của phòng (`<kiểu>_<hex>`), field bước `tab` để tự đặt tên; file số cũ vẫn dùng lại theo khoá.
- Sai cửa sổ: thử lại 3 lần; field `open_taps` [[x,y]] để tự mở (CHƯA có ảnh trang 'Nghiệp Vụ Bộ Phận' nên chưa tự nhận được thẻ cần bấm).
- Test: `--selftest` thêm `_selftest_v25`; phát lại ảnh 'Cách Nhận' thật qua AdbUI với ADB giả. CHƯA chạy trên LDPlayer. CHƯA rõ nguyên nhân giá hàng dưới đọc '?' khi đang chạy (cần price_fail_*.png).

## 2026-12-28 — upgrade_bot.py bản 26 (log testup.txt)
- Nhà tắm: giá số nguyên đọc riêng từ đúng các chữ số (`read_int_price`); ảnh price_fail: 750/860 trước đọc ra 70/0, nay đúng.
- `_text_mask`: khi ít hơn 3 thành phần, không còn xoá chữ số dính nhau (3400 bị xoá trắng khi cắt sau icon).
- Giá hàng dưới lệch 1 (3161) → nắn về 3160.
- Ruộng: hệ số giá đo < 1.0085 coi là đo sai, dùng hệ số dự phòng.
- Giá lưu lần trước: giá cao hơn hẳn mà đọc lại vẫn vậy → tin.
- Kẹt chuyển ô: bấm lại mũi tên, lưu `nav_fail_*.png`. Giá "?" ngoài Nhà tắm: lưu `price_fail_*.png`.
- selftest OK (gồm bản 26). CHƯA thử trên LDPlayer. CHƯA rõ nguyên nhân: kẹt ô 19 Giọng Hát; Ruộng Ô4-trên "giá ?".

## Đợt mới (2026-12-23) - NÚT TẠM DỪNG = TẠM DỪNG CẢ CHƯƠNG TRÌNH (patch `tam_dung_ca_chuong_trinh.patch`; sửa `dashboard.py`, `dashboard_run.py`, `dashboard_schedule.py`, `dashboard_accounts.py`, `dashboard_event.py`, `dashboard_queue.py`, `dashboard_popup_ctl.py`, `dashboard_ui.py`, `dashboard_theme.py`, `logic_engine.py`)
- YÊU CẦU: nút Tạm Dừng bấm được cả khi không chạy gì; tạm dừng cả chương trình, việc đến giờ thì xếp hàng chờ, Tiếp Tục thì chạy tiếp.
- Cờ mới `self.program_paused` (dashboard.py), bật khi 'Áp dụng cho' = Tất cả; chọn 1 giả lập thì vẫn tạm dừng riêng như cũ. `_resume_program` chạy tiếp hàng chờ.
- Khi tạm dừng: `_split_busy_emulators`, `_trigger_schedule`, `_start_quick_login` đưa việc vào hàng chờ; `_after_emulator_freed` không lấy job; Sự Kiện đứng chờ và không nhường giả lập; các worker/`_exec_entry`/bước hệ thống đứng chờ trước khi làm gì.
- `LogicEngine._now()`: timeout chờ ảnh, delay, lặp theo thời lượng, `max_runtime_seconds` không tính thời gian tạm dừng.
- GIỚI HẠN: đồng hồ riêng trong các bot `auto_*` và Chế Độ Siêu Tốc chưa trừ thời gian tạm dừng. Trạng thái tạm dừng không lưu qua lần mở app. Lịch lặp đến giờ nhiều lần trong lúc tạm dừng sẽ xếp nhiều lượt.
- Test: chạy Dashboard trên màn hình ảo với giả lập giả (Linux): xếp hàng 4 loại việc, tiếp tục chạy đúng thứ tự; CHƯA chạy LDPlayer thật.

## Đợt mới (2026-12-21, bản 11) - DŨNG SĨ NÉM NÉM: SỬA GIEO LẠI (patch `dungsi_v11.patch` áp SAU `dungsi_v10.patch`; sửa `bots/dungsi_bot.py`, `bots/dungsi_templates_data.py`)
- Mẫu nhúng `die_tim_9` (trước đọc Trái Tim thành thường), `rr_0_9`/`rr_1_9`/`rr_3_9`.
- Ý Niệm ra 6 không gieo lại (bỏ ngoại lệ "?"); Trái Tim chưa vào bộ luôn gieo lại.
- Bỏ luật xúc xắc "kẹt" và luật bộ đếm lượt chỉ giảm (2 nguyên nhân bỏ phí lượt).
- CHƯA chạy LDPlayer thật.

## Đợt mới (2026-12-21, bản 10) - DŨNG SĨ NÉM NÉM: ĐỌC THỂ LỰC, NHẬN Ý NIỆM, GẮN + GIEO LẠI (patch `dungsi_v10.patch` áp SAU `dungsi_v9.patch`; sửa `bots/dungsi_bot.py`, `bots/dungsi_templates_data.py`)
- "9/30" khớp nhầm "0/30" -> thêm `read_stamina_zero` kiểm hình chữ số.
- Mẫu nhúng mới `die_y_niem_9`, `die_q_2`; màn Tiến Lên cũng ghi nhớ huy hiệu.
- `_attach`: không chặn viên Ý Niệm khi gắn Điểm Cao Nhất (nguyên nhân luôn gắn viên trắng).
- Gieo lại: Ý Niệm < 4 -> gieo; 4-5 trong bộ hoặc 6 -> giữ.
- CHƯA chạy LDPlayer thật; chưa có ảnh 0/30 thật và ảnh khay gắn thẻ.

## Đợt mới (2026-12-21, bản 9) - DŨNG SĨ NÉM NÉM: KẸT MÀN TIẾN LÊN, LƯỢT GIEO, XÚC XẮC "?", ĐỔI ĐIỂM (patch `dungsi_v9.patch`; sửa `bots/dungsi_bot.py`, `bots/dungsi_templates_data.py`)
- Kẹt "màn lạ": bàn tay hướng dẫn che nút Tiến Lên, xúc xắc "+0" -> thêm mẫu nhúng `tieu_hao` (chữ "Tiêu hao Thể Lực", khớp mặt nạ chữ kem).
- Lượt gieo: số đọc từ ảnh chỉ được làm GIẢM bộ đếm; popup "Gợi ý" lạ có nút Hủy -> Hủy.
- Xúc xắc "?" = vòng quay truy kích (người dùng): `q_bonus` = 2 tầng/lần gieo (ƯỚC LƯỢNG), nhận trên bàn bằng mẫu `die_q` (>= 0.85).
- Đổi Điểm: `skill_slots` nhớ Ý Niệm/Trái Tim cả ải; ưu tiên Ý Niệm > Trái Tim > xanh chưa nhận ra > thường.
- CHƯA BIẾT: bảng dùng vật phẩm khi hết lượt gieo (chưa có ảnh); số tầng thật của "?". CHƯA chạy LDPlayer thật.

## Đợt mới (2026-12-21, bản 8) - DŨNG SĨ NÉM NÉM: SỬA KẸT GIEO LẠI MÃI MỘT Ô (patch `dungsi_stuck_die.patch` áp SAU `dungsi_doi_diem_fix.patch`; sửa `bots/dungsi_bot.py`)
- LỖI người dùng báo (log Kyle 18:40): mặt [6,6,1,6,5], bot gieo lại ô 3 (xúc xắc xanh "?", mặt 1) 3 lượt liền rồi Tấn Công, sang lượt sau (game GIỮ NGUYÊN mặt giữa các lượt) lại gieo ô 3 3 lần... ô đó cứ ra 1, bỏ phí hết lượt gieo.
- Sửa: `DungSiBot.reroll_hist`/`stuck_slots`/`last_tap` (ghi mặt sau mỗi lần gieo lại; >=3 lần liền cùng 1 mặt <6 -> KẸT, log warn), `choose_reroll(..., skip=())` bỏ qua ô kẹt; reset ở `_reset_level`. Mô phỏng trên ảnh người dùng: vòng 1 gieo ô 3 x3, vòng 2 chuyển sang ô 5 (mặt 5).
- Ghi nhận: bàn đấu đọc xúc xắc Trái Tim (ô 2) và xúc xắc "?" (ô 3) là "plain" (mẫu `die_tim` khớp <0.6 ở ảnh này) - CHƯA sửa; xúc xắc "?" nhiều khả năng là "Ngẫu Nhiên 1 Hoặc 6" (1 hoặc 6), cần người dùng xác nhận. Test: `--selftest` OK (+2 ca). CHƯA chạy LDPlayer thật.

## Đợt mới (2026-12-21, bản 7) - DŨNG SĨ NÉM NÉM: SỬA ĐỔI ĐIỂM GẮN NHẦM XÚC XẮC TRẮNG (patch `dungsi_doi_diem_fix.patch` áp SAU `dungsi_doi_diem.patch`; sửa `bots/dungsi_bot.py`, `bots/dungsi_templates_data.py`)
- LỖI người dùng báo: bot gắn Đổi Điểm (2 mặt -> 6) vào xúc xắc trắng dù Ý Niệm / Trái Tim chưa đủ 2 lần đổi (hoặc chưa có Điểm Cao Nhất). NGUYÊN NHÂN: bot dựa vào trí nhớ kỹ năng từ bàn đấu (`last_kinds`) - bàn bị tối/không khớp mẫu thì coi xúc xắc Ý Niệm/Trái Tim là "thường"; thẻ cũng không giới hạn 2 lần/xúc xắc.
- Sửa: `read_tray_specs(scr, n, dy)` đọc kỹ năng thật từ KHAY (khớp mẫu `die_*` + màu: xanh lá = Độc, xanh dương lạ = "other"); `_attach` dùng khay (ô đã có kỹ năng -> `attach_blocked`); `choose_attach("doi_diem")`: Ý Niệm (chưa Điểm Cao Nhất, <2 lần) > Trái Tim (<2 lần) > thường; `edits` đếm số lần mỗi ô; `_pick` tính `has_target` từ khay ở màn Chọn Kỹ Năng -> không còn đích thì Đổi Điểm bậc 8; Đổi Điểm không còn bị coi là "thay kỹ năng" (`attach_forced`). Thêm mẫu `die_q_1` (xúc xắc huy hiệu "?", cắt từ ảnh bàn người dùng gửi; chỉ dùng ở khay, khớp tốt khi >= 0.9 và hơn `tim` 0.08).
- Test: `--selftest` OK (+3 ca); khay ảnh người dùng: [y_niem, tim, other, plain, plain]; mô phỏng gắn Đổi Điểm: ô Ý Niệm -> (đủ 2 lần) ô Trái Tim. CHƯA chạy LDPlayer thật. CÒN CHƯA BIẾT: xúc xắc "?" là kỹ năng gì (Điểm Cao Nhất?), nếu là Điểm Cao Nhất thì bot nên ghi vào `max_slots`.

## Đợt mới (2026-12-21, bản 6) - DŨNG SĨ NÉM NÉM: LUẬT THẺ "ĐỔI ĐIỂM" + LUẬT GIEO LẠI Ý NIỆM/TRÁI TIM (patch `dungsi_doi_diem.patch` áp SAU `dungsi_popups.patch`; sửa `bots/dungsi_bot.py`, `bots/dungsi_templates_data.py`)
- YÊU CẦU (người dùng trả lời): Đổi Điểm = đổi 2 mặt ngẫu nhiên thành 6; nếu chưa có xúc xắc "Điểm Cao Nhất" thì chọn được 2 lần cho Ý Niệm Truy Kích (tối đa tầng) hoặc xúc xắc tạo bộ. Gieo lại: Ý Niệm luôn ra 6 mà <4 và không tạo được bộ thì gieo lại; đã tạo bộ mà 5-6 thì không; sau đó ưu tiên gieo lại xúc xắc tạo bộ để tăng tầng Truy Kích. Ảnh thêm: popup "Xúc Xắc" + nút "Xác Nhận" (kết quả sau khi đổi: 1,2,6,6,5,6).
- `bots/dungsi_bot.py`: `card_tier` -> `doi_diem` bậc 4 khi chưa có Điểm Cao Nhất (cfg `has_max` do `_pick` truyền từ `max_slots`), bậc 8 khi đã có; `GOOD_RED` thêm `doi_diem`; `choose_attach("doi_diem")` ưu tiên ô Ý Niệm > Trái Tim > thường (bỏ qua `blocked`); `DieSpec.e` (số mặt đã đổi thành 6, `cls()` thành 4 phần tử) + `DungSiBot.edits` (ô -> số lần Đổi Điểm, reset mỗi ải) -> `choose_reroll` tính P(6)=(1+e)/6; `choose_reroll` thêm 3 luật đè (Ý Niệm+6 chắc <4 chưa bộ -> gieo; bộ + 5-6 -> không gieo; ưu tiên Trái Tim chưa vào bộ, trong 5% kỳ vọng); popup `chinh_xuc_xac` bấm theo thứ tự Xác Nhận > Hoàn Thành > Chỉnh Sửa (tối đa 2 lần).
- `bots/dungsi_templates_data.py`: thêm `xuc_xac_popup_1` + `btn_xac_nhan_xx_1` (cắt từ ảnh THU NHỎ ~0.83 rồi phóng 1.2 lần -> khớp có thể yếu, CHƯA kiểm trên ảnh 720x1280; nếu không nhận thì chụp lại popup "Xúc Xắc" đủ màn hình).
- Test: `--selftest` TẤT CẢ OK (+12 ca); phân loại 34 ảnh cũ không đổi. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-12-21, bản 5) - BOT "DŨNG SĨ NÉM NÉM": 3 POPUP MỚI + THẺ BÚA LỚN XÚC PHONG / ĐỔI ĐIỂM (patch `dungsi_popups.patch`; sửa `bots/dungsi_bot.py`, thêm `bots/dungsi_templates_data.py`)
- YÊU CẦU: "sửa dungsi_bot" kèm dungsi_templates.zip (mẫu đã cắt), Screenshots.zip (33 ảnh) và 1 ảnh màn Chọn Kỹ Năng (Búa Lớn Xúc Phong / Trúng Độc Hiện Hình / Gieo Lại Gây Độc). Đã chạy bot OFFLINE trên 34 ảnh: 29 ảnh cũ nhận đúng, 4 ảnh 16:57 đọc SAI (popup mới bị coi là màn Chọn Kỹ Năng) và thẻ Búa Lớn Xúc Phong khớp mẫu yếu (0.62, nhầm Súng Săn).
- Sửa `bots/dungsi_bot.py`: (1) popup "Gợi ý" LÀM MỚI tốn 100 kim cương (hết lượt miễn phí) -> màn `goi_y_lam_moi` -> LUÔN bấm Hủy + `refresh_ok=False` (bot không bao giờ tiêu kim cương). (2) popup "Gợi ý" THAY KỸ NĂNG ("Cấp kỹ năng cũ sẽ không được kế thừa") -> màn `goi_y_thay` -> Hủy, ghi nhớ ô (`attach_blocked`), gắn lại ô khác; thêm `read_tray` (đo màu khay: nâu=thường, xanh dương=Truy Kích, xanh lá=Độc) để biết trước ô đã có kỹ năng mà bàn đấu không nhận ra (vd xúc xắc Độc); `choose_attach(card_key, specs, blocked=())` bỏ qua ô bị chặn, hết ô trống thì thay ô ít giá trị và Xác nhận. (3) popup "Chỉnh Xúc Xắc" của thẻ "Đổi Điểm" -> màn `chinh_xuc_xac` -> CHƯA biết luật chỉnh mặt, chỉ bấm nút hiện có (Hoàn Thành / Chỉnh Sửa) để thoát; thẻ `doi_diem` để bậc 8 (tránh), có trong `ATTACH_NEEDS`. (4) `next_state` thêm 3 màn mới; `Templates` nạp thêm mẫu NHÚNG SẴN (file cùng tên trong templates/dungsi/ được ưu tiên); thêm mẫu Búa Lớn Xúc Phong (`card_bua_lon_title_2/icon_2`). Docstring: bản 5, mục 1.i-k, mục 5 (điều chưa biết về Đổi Điểm), mục 6.
- File mới `bots/dungsi_templates_data.py`: 10 ảnh mẫu PNG base64 (goi_y_title, goi_y_lam_moi, goi_y_thay, btn_huy, btn_xac_nhan, chinh_xuc_xac, btn_chinh_sua, btn_hoan_thanh, card_bua_lon_title_2, card_bua_lon_icon_2) - không cần thêm file vào templates/dungsi/.
- Test: `py_compile`; `python bots/dungsi_bot.py --selftest` (thêm 9 ca) TẤT CẢ OK; phân loại 34 ảnh chỉ đổi đúng 4 ảnh 16:57 (chon_ky_nang -> goi_y_lam_moi / goi_y_thay / chinh_xuc_xac x2); mô phỏng adb giả: Hủy tại (217,710), tránh ô khay xanh dương. CHƯA chạy LDPlayer thật. CẦN NGƯỜI DÙNG CHO BIẾT: luật thẻ "Đổi Điểm" (đổi mấy mặt, bấm thế nào, tốn gì) để bot dùng được.

## Đợt mới (2026-12-21) - BOT "DŨNG SĨ NÉM NÉM": THUẬT TOÁN + NỐI VÀO STUDIO (patch `dungsi_studio.patch` + file `bots/dungsi_bot.py` bản 2; sửa `logic_engine.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`, `bots/end_screen.py`, thêm `bots/dungsi_bot.py`)
- YÊU CẦU: bot chơi sự kiện "Dũng Sĩ Ném Ném" (gieo xúc xắc tạo bộ + thẻ kỹ năng Truy Kích/Độc). Chỉ dùng Gậy Gỗ; ưu tiên chọn thẻ: Ý Niệm Truy Kích > Mở Khóa Xúc Xắc (đến 5 viên) > Điểm Cao Nhất > xúc xắc xanh dương Truy Kích > hệ số > thẻ tăng Truy Kích/sát thương; xanh lá (Độc) và vũ khí lạ cuối.
- `bots/dungsi_bot.py` (bản 2): MỌI thông tin game (màn hình, toạ độ 720x1280, danh sách thẻ, bảng bộ xúc xắc, điều chưa biết, ảnh mẫu dự kiến) ghi ở docstring đầu file. Hàm: `classify_card`/`pick_card`/`card_tier` (chọn thẻ theo tên), `should_refresh` (làm mới 1 lần: màn đỏ không có thẻ ngon hoặc cả 3 thẻ độc/vũ khí), `choose_attach` (gắn Điểm Cao Nhất + Ý Niệm chung 1 xúc xắc), `eval_set`/`turn_score`/`choose_reroll` (bấm 1 xúc xắc = gieo riêng nó; tối ưu kỳ vọng theo bảng hệ số; GIẢ ĐỊNH mỗi lần bấm trừ 1 trong 3 lượt), `next_state`. `run_auto_dungsi_step` vẫn là STUB (chỉ ghi log cảnh báo qua `log("warn", ...)`, trả False).
- NỐI STUDIO: menu "🎮 Mini Game ▾" -> "🎲 Auto Dũng Sĩ Ném Ném" (`add_manual_auto_dungsi`, hỏi chạy thật/TEST), chuột phải bước -> đổi TEST (`_toggle_auto_dungsi_test`), nhãn bước trong danh sách (`gui_steplist_ops.py`), nhánh `auto_dungsi` ở `logic_engine.py` qua `run_bot_guarded("dungsi", ...)`, thêm "dungsi" vào `end_screen.KEYS`.
- CHƯA LÀM: nhận diện ảnh + bấm ADB (cần cắt ảnh mẫu `templates/dungsi/`, xem docstring mục 6), màn kết quả/hết Thể Lực/sảnh chọn ải chưa có ảnh, xác nhận "mỗi lần bấm xúc xắc trừ 1 lượt".
- Test: `py_compile` các file sửa; `python bots/dungsi_bot.py --selftest` OK; gọi `run_bot_guarded("dungsi", run_auto_dungsi_step, ...)` không lỗi; `git apply --check` trên bản repo mới. CHƯA chạy Tkinter/Studio thật (menu, chuột phải chưa nhìn trên màn hình).

## Đợt mới (2026-12-11, #2) - HẸN GIỜ: LẤY DANH SÁCH TÀI KHOẢN TỪ LỊCH KHÁC (patch `schedule_copy_accounts.patch`, áp SAU `popup_arrange_minimize.patch`, trên main 8e10bcc; sửa `dashboard_schedule.py`)
- Hộp '🔗 Gán GL/TK' của lịch có thêm thanh 'Lấy từ lịch' + nút '📥 Lấy': thay bộ chọn hiện tại bằng giả lập + tài khoản của lịch đã chọn.
- Hộp '👤 Chọn TK' có nút chọn nhanh '⏰ <tên lịch>' (lịch nhiều giả lập thì thêm '· #n'): chỉ thêm tài khoản, dùng được cho giả lập khác.
- Là bản SAO một lần, lịch nguồn đổi sau đó không tự đổi theo. Vẫn phải bấm 💾 Lưu trong hộp và 💾 ở dòng lịch như trước.
- `_open_gan_may_tk_dialog` thêm tham số tuỳ chọn `copy_sources`; phần áp dụng tách thành `_apply_mapping` dùng chung với '📂 Áp Dụng' Nhóm.

## Đợt mới (2026-12-11) - POPUP: THÊM NÚT SẮP XẾP GIẢ LẬP + THU NHỎ HẾT GIẢ LẬP (patch `popup_arrange_minimize.patch`, áp lên main bae53e7; sửa `dashboard_popup_ctl.py`, `dashboard_emulators.py`, `emulator_manager.py`)
- Thanh nút popup: 📌 | ⬆ | ▦ (mới) | 🗕 (mới) | 🔀, chỉ icon, có tooltip.
- ▦ `arrange_all_emulators`: chạy nền, khôi phục cửa sổ đang thu nhỏ -> `EmulatorManager.sort_windows()` (`ldconsole sortWnd`, thứ tự/số cột theo thiết lập sắp xếp của LDPlayer) -> đưa lên trên.
- 🗕 `minimize_all_emulators`: thu nhỏ mọi giả lập đang mở, không cần tick (`_all_emulator_hwnds` gọi `list2` 1 lần).
- CHƯA test Windows/LDPlayer thật.

## Đợt mới (2026-12-09) - Ô TICK "📸 BOT CHỤP ẢNH" + NÂNG CẤP TỐI ƯU: BỎ LƯU TRONG data/, TEST = NÂNG THỬ 1 CẤP MỖI Ô (patch `bot_screenshot_upgrade.patch`, áp lên main hiện tại; sửa `bots/__init__.py`, `bots/upgrade_bot.py`, `bots/{ads,animal,candy,merge2048,phs,pig,thtg,vohau,xiangqi}_bot.py`, `dashboard.py`, `dashboard_ui.py`, `dashboard_run.py`, `gui_manual_steps.py`)
- YÊU CẦU: (1) Dashboard thêm ô tick "bot chụp ảnh": tick = như hiện tại, BỎ tick = tất cả bot không chụp/lưu ảnh debug khi chạy nữa; (2) bot Nâng Cấp Tối Ưu không lưu file trong `data/` nữa, gom vào thư mục bot; (3) chế độ test của Nâng Cấp Tối Ưu = nâng 1 lần mỗi ô, đọc chỉ số, lưu lại.
- CỜ CHUNG (`bots/__init__.py`): `set_debug_images(on)`, `debug_images_enabled()` (mặc định BẬT; đồng thời đặt biến môi trường `THTG_DEBUG_IMAGES` để Studio mở từ Dashboard thừa hưởng), `upgrade_data_dir()` = `bots/upgrade_data`. Dashboard: `bot_screenshot_var` (dashboard_ui.py, cạnh ô "Chờ boot (s)"), lưu khoá `bot_screenshot` trong `dashboard_settings.json` (dashboard.py `_save_settings`, mặc định True), `RunMixin._on_toggle_bot_screenshot` đặt cờ + lưu + log; áp dụng ngay cả lượt đang chạy vì các bot kiểm cờ mỗi lần lưu ảnh.
- CHẶN LƯU ẢNH DEBUG khi cờ tắt (chỉ ảnh debug; ảnh mẫu `templates/`, log, file kết quả, jsonl KHÔNG bị chặn): ads `_save_debug`; animal `save_debug` + ảnh hộp thoại kỹ năng; candy/vohau/phs/xiangqi `save_debug`; phs thêm `read_board(save_unknown)` + `_save_shot`; xiangqi thêm `_save_step`/`_save_unread` (qua `_save_step`); merge2048 `save_debug`; thtg `_save` + `_save_unread` (ảnh `chua_doc/` để cắt mẫu cũng không lưu khi tắt); pig `_save_img` + `_overlay` + `_cmp_overlay` (ảnh phiên/ảnh so sánh; log `pig_log.jsonl`/`pig_cmp.jsonl` vẫn ghi - nhưng tắt thì `calib_run`/`pig_calib.py` không có ảnh để hiệu chỉnh, muốn hiệu chỉnh phải bật lại ô tick); upgrade `AdbUI._save`/`_dump_num_crops`/`_save_gain_shot`. Lệnh CLI chạy tay (`python bots/x_bot.py anh.png`) vẫn lưu ảnh vì cờ mặc định BẬT.
- NÂNG CẤP TỐI ƯU: (a) CSV mặc định `bots/upgrade_data/upgrade_data_<thiết bị>__<màn hình>.csv` (trước `data/`); file `data/upgrade_data_*.csv` + `data/upgrade_state_*.json` kiểu cũ tự chuyển sang thư mục mới 1 lần (`_migrate_old_data_files`, đích có rồi thì giữ nguyên). (b) CHẾ ĐỘ TEST (`test: true`, cũng là mặc định khi bước không ghi `test`): quét từng ô, nâng thử ĐÚNG 1 cấp mỗi hàng nâng được (`_scan` luôn nâng thử khi test, bỏ qua `probe_on_scan`; vẫn tắt x10 trước khi bấm), đọc mức tăng/giá/hiệu quả, in bảng "Kết quả đo ở chế độ TEST" + TỔNG KẾT, KHÔNG nâng theo kế hoạch/không đi lượt `_do_pass`; kết quả lưu vào `bots/upgrade_data/upgrade_state_<thiết bị>__<màn hình>.json` (`_state_path` tự đặt khi test, `state_file` ghi rõ thì dùng đường dẫn đó, `""` = không lưu) + dòng CSV mỗi lần nâng thử. `_save_state`/`_csv`/`_summary` không còn bỏ qua khi test. Chạy thật: vẫn KHÔNG lưu state mặc định (như bản 17), CSV vẫn ghi vào `bots/upgrade_data/`. Lưu ý: nếu đọc hỏng mức tăng thì `gain_retry` (mặc định 2) có thể nâng thêm 1-2 cấp ở hàng đó như khi chạy thật. `gui_manual_steps.py::add_manual_auto_upgrade`: đổi chữ hỏi "Chạy THẬT?" cho đúng chế độ TEST mới.
- Test (Linux): py_compile mọi file sửa; `python bots/upgrade_bot.py --selftest` (mục (d) viết lại: TEST nâng đúng 1 cấp mỗi hàng, mỗi hàng có mức tăng, file state + CSV đúng số dòng; thêm kiểm `_state_path`/`_data_path` trỏ `bots/upgrade_data/`); thử bật/tắt cờ: tắt = 0 ảnh được ghi (pig `_save_img`/`_overlay`, upgrade `AdbUI._save`, candy `save_debug`), bật = có ảnh. CHƯA chạy Tkinter/Windows/LDPlayer thật (ô tick, tooltip, lưu `dashboard_settings.json` chưa nhìn trên màn hình).

## Đợt mới (2026-12-06) - GIAO HÀNG NHANH: LƯỚT/TÌM Ô VÀ THOÁT Ô CHẬM (patch `delivery_speed.patch`, áp SAU `delivery_team_safe.patch`; sửa `bots/delivery_bot.py`)
- TRIỆU CHỨNG: bot lướt tìm ô chậm, xong ô thoát chậm.
- NGUYÊN NHÂN (theo code + đo dò ảnh trên khung hình video): (1) mỗi lần chụp/bấm/vuốt đều mở `adb.exe` mới (`screencap_fast` nén PNG, `tap_px`/`swipe_px` qua `run_cmd`) - theo ghi chú ở adb_helper.py riêng tiến trình mới đã 50-300ms trên máy yếu, chưa kể `input` của Android; (2) mỗi khung dò ảnh mẫu bằng matchTemplate ở độ phân giải đầy đủ, MỖI mẫu đổi xám lại cả vùng; vừa mở bản đồ lại dò cả 14 ô, rồi `goto_and_tap` dò lại lần nữa; (3) vòng lặp nghỉ cố định `poll_s`=0.4s sau mỗi lần chụp, chờ nút 'Đến'/vào ô nghỉ 0.15-0.2s/vòng -> trễ phản ứng khi ô vừa xong.
- `match_tpl_fast` + `_Gray` (mới): dò THÔ trên ảnh 1/2 rồi TINH lại ở độ phân giải gốc quanh chỗ tìm được; đo trên 2 video: nhanh ~4,3-4,6 lần (129 -> 30 ms/khung cho 14 ô), 185/185 kết quả mạnh trùng vị trí. `_has` dùng nó + cache xám theo khung.
- `_grab`/`_tap`/`_adb_swipe`: turbo qua socket (field `turbo`, mặc định true); chụp lỗi 3 lần liên tiếp thì tắt turbo cho lần chạy; không có hàm turbo (adb giả) thì dùng cách cũ. Vuốt dùng `exec:input swipe` qua socket (cùng `input swipe` như trước, chỉ bỏ adb.exe).
- `_on_map`: bản đồ vừa mở căn nhãn ô vừa rời ở ~(360,775) -> đoán độ lệch và chỉ dò các ô dự kiến trong màn (không thấy thì dò đủ 14); `goto_and_tap`/`_enter_plot` nhận `vis0` để không dò lại.
- `poll_s` 0.4 -> 0.15; `_press_den` nghỉ 0.06s, `_await_zone` 0.08s. 'Màn hình lạ' nay tính theo thời gian (>= 0,8 x unknown_max giây, phím Back mỗi >=3,2s) vì vòng lặp nhanh hơn.
- Log mới mỗi 60s: '⏱ tốc độ 60s qua: chụp .. | dò trạng thái .. | vuốt .. | bấm .. | turbo/adb thường' -> nếu vẫn chậm gửi dòng này để biết khâu nào.
- Test (Linux): py_compile + `--selftest` (thêm: dò thô->tinh trùng match_tpl trên ảnh giả, rơi về cách cũ khi thiếu turbo/lỗi turbo, tự tắt turbo sau 3 lần lỗi); đo tốc độ dò trên khung hình 2 video. CHƯA chạy trên LDPlayer thật: tap_turbo_px dùng sendevent nếu dò được cảm ứng - nếu bấm sai chỗ đặt `turbo`=false ở bước auto_delivery (hoặc THTG_TURBO_ROT như ghi chú trong turbo_engine.py).
- Chưa làm (cần máy thật để đo): vuốt bằng sendevent (bỏ hẳn độ trễ khởi động của `input`), bấm ô ngay sau vuốt không chụp kiểm lại.

## Đợt mới (2026-12-05) - GIAO HÀNG NHANH (auto_delivery): NHẬN PHE TỪ SẢNH, SỬA BỎ SÓT MŨ XANH, CHỌN Ô AN TOÀN HƠN (patch `delivery_team_safe.patch`, áp lên main eed0ebd; sửa `bots/delivery_bot.py`)
- TRIỆU CHỨNG (người dùng gửi 2 video tự chơi: video1 phe XANH 'Ăn No Chưa', video3 phe VÀNG 'Giao Đồ Ăn Ngon'): bot nhận diện phe yếu, hay chọn ô đông địch rồi bị đánh lui; mỗi lần chơi chỉ 1 phe và sảnh chờ đã cho biết.
- NGUYÊN NHÂN (đã chạy các hàm đọc của bot trên khung hình 2 video): (1) `helmets_near` dùng ngưỡng bão hoà S>140 nhưng mũ XANH chỉ S~110 -> KHÔNG BAO GIỜ thấy mũ xanh (ta/địch đều thiếu); (2) `read_my_team` (chữ tên) với phe xanh đọc sai: video1 (xanh) ra cam/vàng/hồng 62/156 khung, chỉ đúng xanh 0 -> bot có thể KHOÁ NHẦM phe rồi coi đồng đội là địch; (3) luật chỉ loại ô khi địch > ta nên hoà 3/3 vẫn vào (video3: vào Khu Dân Cư 3 ta/3 hồng, thanh đang đếm của hồng -> bị đánh lui); (4) ô chưa thấy/số quân cũ coi như TRỐNG (xác suất 0,67).
- `read_lobby_team` (mới): đọc huy hiệu tròn trong ô 'Phe của tôi' ở SẢNH (góc phải trên, tâm ~(553,265)); `DeliveryBot._learn_lobby` gọi ở nhánh `lobby` TRƯỚC khi bấm 'Đại Chiến Giành Đơn', 2 lần giống nhau thì khoá phe (ép tay `my_color` thì bỏ qua). Đo trên video1: ra 'blue' đúng.
- `helmets_near`: mũ xanh có ngưỡng riêng (H92-112, S>85, V>150) + lọc kích thước 14-34 x 22-36 px, area<=650 (loại vùng nước/mái xanh). Đã khảo sát trên 2 video: mũ xanh đọc được (trước 0).
- `read_my_team`: so với màu NỀN của ô tên (khác hẳn nền), hue xanh nới tới 118, NAME_BOX thu hẹp (283,720,438,741); vẫn kém với phe xanh nên chỉ là dự phòng: `_learn_team` cần 6 lần liên tiếp (`_learn_color(col, need=6)`).
- `risk_ok(ta, địch)` (mới): vào ô có địch chỉ khi (ta + bản thân) >= 2 x địch. Dùng ở `plan`, cổng trước khi bấm ô (`goto_and_tap`), ô ép gần nhất (`_on_map`) và luật rời ô (`_zone_decide`: hoà/địch đông thì rời, trừ khi ô của ta còn <= 3s).
- `plan`: ô chưa biết/số quân cũ xác suất 0,45 (không còn coi là trống); ô vắng (0 địch) 0,75+; có địch thì p=(ta+1)/(ta+1+1,5 x địch), số cũ > 15s thì +1 địch và x0,85.
- `_update_from_map` luôn lưu mũ theo màu (`known[slug]['helm']`) kể cả chưa biết phe; `_lock_team` tính lại ta/địch + vòng sáng; `_probe_slug` (vào thử khi chưa biết phe) chọn ô VẮNG nhất. CLI `--team` in thêm huy hiệu sảnh.
- Test (Linux): py_compile + `python bots/delivery_bot.py --selftest` (thêm test risk_ok, hoà 3/3 bị loại, khoá phe từ sảnh, tính lại ta/địch); `--team` video1 ra sảnh = xanh; chạy các hàm đọc trên 377 + 260 khung của 2 video. CHƯA chạy thật trên LDPlayer; thư mục `templates/delivery` không có trong repo nên chưa thử dò nhãn ô bằng ảnh mẫu thật.
- Nếu sau patch vẫn khoá nhầm phe hoặc vào ô đông địch: gửi log (có dòng '🎨 Phe của mình ... [đọc từ ...]' và '🎯 Chọn ...') hoặc ép `my_color` ở bước auto_delivery.

## Đợt mới (2026-12-04) - HẸN GIỜ CHẠY ĐÚNG GIỜ HẸN: chu kỳ không chia hết 24h, ⏱ tính từ lúc chạy thật, 🎁 Sự Kiện (patch `schedule_exact_time.patch`, áp lên main hiện tại; sửa `scheduler.py`, `dashboard_schedule.py`, `dashboard_event.py`)
- TRIỆU CHỨNG: đang 9h, hẹn 9h05 rồi lưu mà không chạy lúc 9h05.
- NGUYÊN NHÂN (đã mô phỏng bằng code): (1) lưới giờ neo cố định từ 2020-01-01 nên chu kỳ KHÔNG chia hết 24h (5h, 7h...) lệch pha, mốc trong ngày không rơi vào giờ hẹn (hẹn 09:05 lặp 5h chạy 13:05; lặp 7h chạy 10:05); (2) lịch tick '⏱ tính từ lúc chạy thật' đã từng chạy: `_chain_due_time` lấy lan_chay_luc (vừa đặt lúc bấm 💾) + chu kỳ nên bỏ qua giờ hẹn mới (chạy 9:00 NGÀY MAI); (3) 🎁 Sự Kiện: nút '💾 Lưu' chỉ lưu, không hẹn giờ - phải bấm '⏰ Lưu & Hẹn Giờ Chạy' mới chạy.
- `scheduler.py`: khoá mới `moc_neo` (YYYY-MM-DD, tự ghi). Hàm mới `_anchor_day(entry)` (moc_neo -> ngày lan_chay_luc -> lan_chay_ngay -> hôm nay) và `set_anchor_today(entry, now)`. `_grid_anchor_epochs` dựng mốc gốc = ngày neo lúc hh:mm (thay vì 2020-01-01), nên mốc = giờ hẹn + k*chu kỳ: 09:05 lặp 5h -> 09:05, 14:05, 19:05, 00:05... Chu kỳ chia hết 24h cho kết quả y như cũ. `mark_triggered` ghi cố định `moc_neo` cho lịch cũ chưa có (lấy từ lần chạy cuối) để lưới không trôi. Mọi hàm khác (`is_due`, `next_due_time`, `missed_count`, `last_due_time`) tự hưởng vì dùng chung `_grid_anchor_epochs`. Không đổi tên hàm/khoá cũ.
- `dashboard_schedule.py`: `_save_row` khi `_timing_changed` (đổi giờ hẹn/chu kỳ/bật lại/đổi kiểu ⏱) gọi `scheduler.set_anchor_today(entry)` + bỏ `lan_chay_that_luc` cũ rồi mới `mark_triggered` -> lượt đầu đúng giờ hẹn mới, sau khi thực sự chạy ⏱ mới tính chuỗi từ lúc chạy thật. `_add_new` ghi `moc_neo`.
- `dashboard_event.py`: `_on_save_click` ('💾 Lưu') - nếu giả lập cần chạy Sự Kiện nào có Giờ bắt đầu thì tự đi đường '⏰ Lưu & Hẹn Giờ Chạy' (giờ đã qua = ngày mai, giả lập đang chờ nhận giờ mới); không đặt giờ thì chỉ lưu như cũ.
- Test (mô phỏng quét 20s, lưu lúc 9:00 hẹn 9:05): lặp 24h/4h/5h/7h chạy đúng 09:05 rồi 14:05/19:05/... theo chu kỳ; ⏱ đã từng chạy chạy đúng 09:05 (24h và 5h); 2 mốc/ngày (09:05, 14:30) đúng; lưu 10:00 hẹn 09:05 lặp 5h -> mốc kế 14:05; lưu 8:00 hẹn 9:05 -> chạy 9:05; lịch cũ chưa có moc_neo vẫn giữ nhịp. CHƯA chạy Tkinter/Windows thật, chưa test hộp thoại Sự Kiện trên máy thật (chỉ sửa 1 nhánh gọi hàm có sẵn).
- Lưu ý: lịch cũ chu kỳ không chia hết 24h sẽ đổi pha theo lần chạy gần nhất (giữ nhịp), muốn về đúng giờ hẹn thì mở cửa sổ Hẹn Giờ, sửa/ nhập lại giờ rồi bấm 💾.

## Đợt mới (2026-11-29, #3) - TỰ XỬ LÝ GIẢ LẬP KẸT LÚC KHỞI ĐỘNG (0% + hộp thoại 'LDPlayer gặp sự cố ... WriteDataDenied') (patch `emu_stuck_launch.patch`, áp lên main 8b33edb)
- TRIỆU CHỨNG (ảnh người dùng gửi): cửa sổ LDPlayer 9.1.45 đứng 0%, hộp thoại 'Tải thất bại 9.1.45 - Lỗi ghi dữ liệu (WriteDataDenied)'; chương trình báo 'khởi động lại giả lập thất bại'; người dùng tắt tay cửa sổ rồi bật lại là được.
- NGUYÊN NHÂN (theo code, chưa có log máy người dùng): lúc kẹt này `ldconsole list2` thường báo pid <= 0 (coi như đã TẮT) nên (1) `quit_and_wait_stopped` thoát ngay vì 'không còn chạy', (2) `kill_emulator_process` chỉ giết pid lấy từ list2 (> 0) nên không giết gì, (3) `wait_until_ready` ở giai đoạn 'process' chỉ gửi lại `launch` 1 lần - mà `launch` bị bỏ qua vì cửa sổ cũ vẫn mở -> chờ tới hết timeout. Cửa sổ kẹt không bao giờ bị đóng.
- `emulator_manager.py`: thêm `kill_stuck_emulator(index, on_log, grace)` giết cứng cửa sổ/tiến trình LDPlayer còn sót của ĐÚNG giả lập đó, `_emulator_pids(index)` tìm pid theo 3 nguồn (pid/vbox_pid của list2; tiến trình CHỦ cửa sổ top_hwnd/bind_hwnd qua win32process; dnplayer/Ld*BoxHeadless có dòng lệnh `index=N` hoặc `leidianN`), chỉ giữ tiến trình tên dnplayer.exe/Ld*BoxHeadless.exe (`_is_ld_proc_name`; không đụng ldconsole/adb/LdVBoxSVC, không đụng chính Dashboard), `_list2_extra`, `find_error_dialog(index)` (dò cửa sổ của giả lập đó có tiêu đề chứa 'thất bại'/'failed'/'sự cố' - `ERROR_TITLE_KEYWORDS`).
- `quit_and_wait_stopped`: khi list2 báo đã tắt vẫn dọn tiến trình/cửa sổ sót (chờ 3s cho tự thoát rồi giết); `kill_emulator_process` thêm bước giết theo cửa sổ/dòng lệnh.
- `wait_until_ready(auto_recover=True)`: giai đoạn 'process' đã gửi lại launch mà sau `BOOT_PROC_RESTART_GRACE` (45s) vẫn chưa chạy -> TẮT HẲN + giết cứng rồi bật lại; từ `BOOT_ERR_CHECK_AFTER` (8s) dò hộp thoại lỗi mỗi `BOOT_ERR_CHECK_EVERY` (6s), thấy thì khởi động lại ngay (không chờ 90-100s). `BOOT_MAX_RESTARTS` 1 -> 2. Mọi nơi gọi (`ensure_running`, `_recover_hung_emulator`, bật giả lập ở Dashboard, Hẹn Giờ, Sự Kiện) tự được hưởng, không đổi tên hàm/tham số cũ.
- Test (Linux, đồng hồ ảo): kẹt 'process' -> gửi lại launch lúc 30s, giết + bật lại lúc ~76s, sẵn sàng; có hộp thoại lỗi -> khởi động lại lúc 8s; khớp tiến trình đúng index (index=1 không dính index=10/leidian10, không đụng adb/LdVBoxSVC/chrome). CHƯA test Windows/LDPlayer thật. CHƯA XÁC NHẬN: dòng lệnh dnplayer.exe có chứa `index=N` hay không, và hộp thoại lỗi có phải cửa sổ riêng (có tiêu đề) hay vẽ trong cửa sổ LDPlayer - nếu không dò được thì vẫn có đường lùi theo thời gian (45s). Nếu vẫn không tự xử lý được, cần log dòng 'Khởi động giả lập #N: ...' để xem giả lập kẹt ở giai đoạn nào.

## Đợt mới (2026-11-29, #2) - LOG NHANH ĐỘC LẬP, CỬA SỔ CÙNG LOẠI DÙNG CHUNG KÍCH THƯỚC, TỐI ƯU CỬA SỔ (patch `windows_optimize.patch`, áp SAU `bots_2_move.patch`)
- `dashboard_accounts.py`: ⚡ Log Nhanh + 🔑 Đăng Nhập 1 Acc bỏ `transient(self.root)` -> thu nhỏ cửa sổ chính không kéo theo, có nút riêng trên taskbar.
- Khoá CHUNG trong `window_geometry.py`: `PICK_ACCOUNTS` (mọi hộp '👤 Chọn TK'), `PICK_ACTIVITIES` (chọn Hoạt Động của lịch + `_open_steps_editor`), `ASSIGN_EMU_ACCOUNTS` (`_open_gan_may_tk_dialog` + `_open_run_assign_dialog`). `_open_multi_select_dialog` thêm tham số `geo_key`. Khoá cũ theo tiêu đề được lấy lại 1 lần rồi dọn (`LEGACY_PREFIXES`).
- `restore_geometry`: vị trí ngoài màn hình -> kéo về; chưa lưu -> giữa cửa sổ cha; nhớ trạng thái phóng to (`<tên>::max`).
- `single_window(name)` trên 17 hàm mở cửa sổ quản lý: bấm lại chỉ đưa cửa sổ đang mở lên trước (muốn nạp lại dữ liệu thì đóng rồi mở). Cửa sổ mới loại này: thêm decorator cùng tên với `autosave`.
- Hộp 'Phiên chạy bị gián đoạn' nhớ kích thước; hộp 'Hành Động Cuối - chọn đối tượng' theo theme, Esc đóng, nằm giữa cửa sổ Hẹn Giờ.
- CHƯA đụng hộp thoại của LD Macro Studio (`gui_dialogs*.py`) ngoài phần dùng chung `window_geometry`.
- Test: DashboardApp thật trên Xvfb (Linux, win32/pynput giả): 17 cửa sổ mở 2 lần chỉ có 1 bản, đóng mở lại được; thu nhỏ cửa sổ chính thì Log Nhanh vẫn hiện; kích thước dùng chung + lấy lại khoá cũ đúng. CHƯA test Windows thật (taskbar, phóng to, nhiều màn hình).

## Đợt mới (2026-11-29) - GOM BOT VÀO `bots/`, DEBUG VÀO `bots/debug/` (patch `bots_1_updater.patch` rồi `bots_2_move.patch`, áp lên main 738bac2)
- Chuyển (git mv) 22 file vào `bots/`: mọi `*_bot.py`, `end_screen.py`, `thtg_solver.py`, `animal_sim/tune/tune_gui`, `pig_arena/calib/fakegame/selfplay*`. `turbo_engine.py`, `turbo_selftest.py`, `safe_calc.py` KHÔNG phải bot nên ở lại gốc.
- Import đổi thành `from bots.x import ...` (không đổi tên hàm/biến). File chạy tay có đoạn thêm thư mục gốc vào `sys.path` -> `python bots/x.py` và `python -m bots.x` đều chạy.
- Debug: `bots/debug/<ads|animal|...>` (mới `bots/__init__.py`: `debug_path`, `migrate_old_files` tự chuyển `debug_*/` + `animal_defaults.json` cũ, đích đã có thì giữ nguyên bản cũ). Bước kịch bản tự đặt `debug_dir` vẫn dùng giá trị đã đặt. `logs/` giữ nguyên.
- Đường dẫn theo `__file__` của ads/delivery/phs/end_screen trỏ lên thư mục gốc để vẫn thấy `templates/`.
- `updater.py` (`CODE_DIRS`, chỉ nhận `bots/*.py`), `publisher.py` (quét bots/), `build_installer.py` (chép + cài bots/), `build_portable.py` (biên dịch thử cả bots/).
- LƯU Ý PHÁT HÀNH: máy đang chạy bản cũ TỪ CHỐI gói có `bots/` -> phải phát hành 1 bản sau patch 1, đợi mọi máy cập nhật, rồi mới áp patch 2 và phát hành tiếp. File bot cũ ở gốc trên máy nhận không tự bị xoá (không còn được import).
- `sync_git.bat`: đẩy thêm `bots/*.py`, `bots/*.md` (không đẩy `bots/debug/`).
- Test (Linux, Python 3.13): py_compile; import toàn bộ bot + logic_engine; selftest ads/end_screen/upgrade/delivery + animal_sim chạy được trước và sau; pig_fakegame ghi đúng `bots/debug/fake`. CHƯA test Dashboard/Studio Tkinter và Windows/LDPlayer thật.

## Đợt mới (2026-11-28) - SỰ KIỆN: NÚT LƯU + HẸN GIỜ CHẠY; HẸN GIỜ: LỌC LỊCH ĐANG BẬT + THEO TÀI KHOẢN (patch `event_save_schedule_filter.patch`, áp lên main a51c3a5)
- NGUYÊN NHÂN 'hẹn giờ không chạy' (theo code, chưa có log máy người dùng): ô 'Giờ bắt đầu' chỉ lưu giờ, KHÔNG mở luồng Sự Kiện - phải bấm '▶ Chạy' ở thanh chính; cửa sổ cài đặt chỉ có nút 'Đóng' pack sau vùng cuộn (dễ bị đẩy khuất).
- `dashboard_event.py`: hàng nút đáy (pack trước canvas) '💾 Lưu' (kiểm tra định dạng + lưu, nhắc nếu chưa hẹn chạy), '⏰ Lưu & Hẹn Giờ Chạy' (lưu rồi `start_event_action`, báo từng giả lập: chờ tới giờ / chạy ngay / đang chạy sẵn / chưa soạn bước), 'Đóng'. `_event_wait_for_start_time`: giả lập đang chờ nhận giờ mới sau khi bấm 2 nút trên (`self._event_rearm`; không đọc theo từng phím gõ).
- `dashboard_schedule.py` (`_open_schedule_manager`): ô lọc '👤 Tài khoản' (kết hợp với lọc Giả Lập: tài khoản phải gán đúng giả lập đó) + nút bật/tắt '🟢 Chỉ hiện lịch đang bật' (theo ô tick 'Bật'; áp lại sau khi 💾). Thêm lịch mới thì ô tài khoản về 'Tất cả'. Bộ lọc không được lưu khi đóng cửa sổ.
- GIỮ NGUYÊN: mở lại app không tự chạy lại Sự Kiện (phải hẹn lại); giờ đã qua trong ngày thì chạy ngay.
- Test: py_compile; chạy DashboardApp thật trên Xvfb (Linux, giả lập + win32 giả): đếm số dòng theo từng tổ hợp lọc đúng, 3 nút hiện đủ ở 760x640, hẹn +1h thì đứng chờ, đổi giờ + 💾 thì nhận giờ mới, giờ sai không chạy. CHƯA test Windows/LDPlayer thật.

## Đợt mới (2026-11-23, Nâng Cấp Tối Ưu #8) - SỬA NHÀ TẮM KHÔNG ĐỌC ĐƯỢC THU NHẬP TĂNG + NUÔI DƯỠNG XOAY VÒNG, 2 KỸ NĂNG (patch tăng dần `upgrade_bot_slots_circular.patch` áp SAU #7; hoặc `upgrade_bot_all_from_main.patch` áp thẳng lên main = #7+#8)
- NGUỒN: 6 ảnh 23/11 (1 ảnh Nhà tắm CÓ banner 'Tăng Thu Nhập 12.62tỷ +75.9k', 5 ảnh Nuôi dưỡng Nghệ Sĩ tab Giọng Hát: kỹ năng 1 và kỹ năng 2 'Cấp Hát vang dội khắp nơi 95' giá 2.19tr, 4 màu sách tím/xanh dương/đỏ/xanh lá) + lời người dùng: Nhà tắm chưa đọc được thu nhập tăng; Nuôi dưỡng KHÔNG dừng ở cuối mà XOAY VÒNG (cái cuối bấm tiếp về cái đầu); mỗi nghệ sĩ có 2 kỹ năng (tương tự 2 hàng ở Ruộng) nhưng phải bấm sang mới hiện, phải nhận diện ô 1-2.
- NHÀ TẮM - banner: banner 'Tăng Thu Nhập' nằm ở VỊ TRÍ CỐ ĐỊNH trên màn hình (bbox (146,132,580,250), dòng số (279,194,560,231) @720 - trùng với video Ruộng Đồng) chứ không theo cửa sổ. Bản #7 tìm khối màu xanh ngọc (`_find_banner`) nên hỏng khi nền cửa sổ/chân dung có màu xanh ngọc. SỬA: `_banner_fixed` đo tỉ lệ điểm xanh ngọc trong vùng cố định (không banner = 0.00, có banner 0.37-0.69, ngưỡng `BANNER_MIN_FRAC`=0.25); `AdbUI._banner` dùng nó trước (kiểu Ruộng Đồng vẫn thử hộp theo nút trước), `_find_banner` chỉ còn là đường lùi. Mô phỏng `press` trên ảnh thật: đọc đúng +75.9k, 1.6s.
- NHÀ TẮM - vé/giá: viên thuốc số dư (góc phải trên) bị banner đè nên hình vé đọc ra 'teal' -> `icon_box` của kiểu B đổi sang HÌNH VÉ CỦA HÀNG (cạnh giá, không bị banner che): ra nhatam:blue đúng. Giá số nguyên '1430' đọc nhanh ra 1480 (3/8) -> kiểu có giá số nguyên (`plain_cost`) luôn đọc đủ 9 lần (đo 8/8 đúng).
- NUÔI DƯỠNG - XOAY VÒNG: `Layout.circular` (kiểu C). `_scan` không lùi về ô đầu (mũi tên trái luôn hiện, ô đang mở = ô 1), đi phải tới khi `_same_item(trang mới, khoá ô 1)` = quay lại ô 1 -> n_total = số nghệ sĩ, pos = 1. `_plan_move/_advance/_dist/_goto` đi đường NGẮN NHẤT qua đầu/cuối (vd 1 -> 4 trong 4 ô = lùi 1 bước); `_do_pass` chọn đầu gần hơn theo khoảng cách vòng.
- NUÔI DƯỠNG - 2 KỸ NĂNG = 2 HÀNG: `Layout.slots` (tâm biểu tượng kỹ năng so với nút: (-358,-175), (-240,-175), ... tối đa 5, mặc định dùng `skills`=2). Biểu tượng đang chọn nhận qua VÒNG SÁNG vàng (`_slot_glow`: chọn 0.51-0.52, không chọn <= 0.03; `_selected_slot`). `read_page` kiểu C chỉ trả hàng của kỹ năng đang chọn (idx = biểu tượng đang chọn). `AdbUI.page()` và `next_item()` gọi `_merge_slots`: bấm chọn từng biểu tượng còn lại -> đọc -> ghép thành trang đủ hàng (không chọn được = kỹ năng khoá, bỏ), rồi chọn lại biểu tượng 1. `press`/`press_many` tự `_select_slot(idx)` trước khi bấm; sau bấm `_carry_rows` ghép lại hàng còn lại (giá không đổi, 'đủ vé' tính lại theo số dư mới) để `_visit` còn bấm tiếp hàng kia.
- Field mới bước `auto_upgrade`: `skills` (2).
- Test: selftest (S) thêm vòng sáng chọn biểu tượng (giả), banner cố định, quét danh sách XOAY VÒNG bằng game giả (4 ô, dừng khi quay lại ô 1, `_plan_move`, chừa >= 5% vé); mô phỏng `AdbUI`+bot trên ảnh thật: 4 nghệ sĩ xoay vòng, ô có kỹ năng 2 hiện đủ 'trên 198.7k | dưới 2.19tr'; `press_many` hàng 2 = chọn biểu tượng 2, bật x10, 2 lần x10, tắt, 3 lần lẻ = 23 cấp đúng. CHƯA chạy LDPlayer thật. LƯU Ý: chưa biết khi nghệ sĩ chưa mở kỹ năng 2 thì bấm vào biểu tượng khoá hiện gì (bot thử 2 lần rồi bỏ hàng đó); và khi bấm sang nghệ sĩ khác game có giữ kỹ năng đang chọn không (bot không phụ thuộc: luôn chọn lại).

## Đợt mới (2026-11-22, Nâng Cấp Tối Ưu #7) - NHIỀU KIỂU MÀN HÌNH NÂNG CẤP + TỰ NHẬN LOẠI VÉ TRONG 1 FILE (gộp trong `upgrade_bot_all_from_main.patch`)
- NGUỒN: `Screenshots.rar` (8 ảnh 720x1280 ngày 22/11) + yêu cầu: còn nhiều chỗ như vậy để nâng, bot tự nhận diện các loại vé khác, vẫn dùng 1 file `upgrade_bot.py`. 3 KIỂU màn hình: (A) Ruộng Đồng - kể cả tab 'Đào Tạo Nghệ Sĩ' (vé xanh lá, giá 1.32tr/52.33k, số dư 212.7tr) dùng được ngay vì cùng bố cục; (B) 'Nhà tắm' - khung hồng, 2 hàng, giá là SỐ NGUYÊN không đơn vị (2200/1800/1200/1440...), số dư 'xxx.xk' ở viên thuốc góc phải trên, mỗi kỹ thuật viên 1 loại vé (xanh dương / đỏ / hồng), ô x10 nằm dưới nút trong viên thuốc tối; (C) 'Nuôi dưỡng Nghệ Sĩ' (tab Giọng Hát...) - sổ tay, CHỈ 1 hàng (kỹ năng đang chọn), giá hiện 'số dư/giá' (17.99tr/45.15k), ô 'Thăng x10' nằm BÊN TRÁI nút, mỗi nghệ sĩ 1 màu vé (sách tím/xanh dương/đỏ/xanh lá).
- THIẾT KẾ: `Layout` (frozen dataclass) gom toàn bộ toạ độ của 1 kiểu (hộp giá, số dư, hình vé, hình nhận ô, dải chân dung, ô x10, mũi tên, nút mong đợi...), `LAYOUT_A/B/C`, `LAYOUTS`, `detect_layout(frame)` nhận kiểu theo VỊ TRÍ các nút 'Tăng cấp' (dung sai 20px; A: (453,786)+(453,940); B: (480,769)+(480,928); C: (504,950)). `read_page(frame, scale, thorough, layout)` tự nhận kiểu; kiểu A giữ nguyên đường đọc cũ (`_read_page_a`, tự đo tỉ lệ từ nút), kiểu B/C dùng `_read_page_generic` (tỉ lệ = rộng khung/720). `Page.layout`. AdbUI chốt kiểu sau trang đọc được đầu tiên (log 'nhận diện kiểu màn hình ...'); mũi tên, ô x10, khoá nhận ô theo kiểu.
- ĐỌC: giá không đơn vị (`read_amount(plain=True)`, bỏ phục hồi dấu chấm vì nhiễu thành '22.00'); 'số dư/giá' (`read_pair`/`_parse_pair`, chịu cả khi OCR rớt dấu '/': '17.98tr105k'); viên thuốc B nền olive không đều -> thử nhanh hỏng thì đọc kỹ. Đã chạy lại trên 11 ảnh: mọi kiểu đọc đúng giá + số dư + loại vé (vd B: 320.3k/2200/1800 vé xanh dương; C: 17.99tr/45.15k vé tím, 17.98tr/105k xanh dương, 18.09tr/105k đỏ, 17.99tr/46.95k xanh lá).
- LOẠI VÉ: Ruộng Đồng giữ tên cũ blue/pink/green; kiểu mới = '<id kiểu>:<màu>' (`_hue_name` bỏ dải hue 8-35 của giấy nền: đỏ, xanh lá, xanh ngọc, xanh dương, tím, hồng, vàng, trắng) - mỗi kiểu/vé là 1 ngân sách riêng, hiển thị 'Nuôi dưỡng/tím' (`_tk`). Chú ý: tên màu chỉ để phân biệt, không đảm bảo trùng tên với vé người chơi gọi.
- BANNER: `_find_banner` tìm banner xanh ngọc 'Tăng Thu Nhập' bằng MÀU ở nửa trên màn hình (kiểu mới chưa có video nên không biết banner hiện ở đâu); hộp dòng '<tổng> +<tăng>' suy ra theo tỉ lệ đo trên video (x 0.31-0.96, y 0.53-0.84) - trên khung video kiểu A cho cùng hộp (279,194,560,231) và cùng số đọc. `AdbUI._banner` dùng hộp theo nút cho kiểu A, rồi thử tìm bằng màu; kiểu B/C chỉ tìm bằng màu. CHƯA CÓ VIDEO kiểu B/C nên chưa chắc banner có hiện/ở đâu: nếu log báo 'KHÔNG thấy banner' khi nâng thử thì cần quay video 1 lần nâng ở kiểu đó.
- FILE LƯU / CSV TÁCH THEO MÀN HÌNH TỰ ĐỘNG: tên file có `{tab}` = '<id kiểu>_<số thứ tự>' (vd `upgrade_state_<thiết bị>__nhatam_1.json`); `_tab_pick` chọn id bằng cách so khoá ô 1 với các file đã lưu (`_same_item`), khớp thì dùng lại, không thì lấy số mới; file KIỂU CŨ (chưa có {tab}) khớp ô 1 thì tự đổi tên. Nhờ vậy Ruộng Đồng/Nghệ Sĩ/Nhà tắm/Nuôi dưỡng trên cùng 1 giả lập không ghi đè nhau.
- HỆ SỐ GIÁ MẶC ĐỊNH: GROWTH_PRIOR (trên 1.009/dưới 1.012) chỉ cho kiểu Ruộng Đồng; kiểu mới dùng 1.01 cho tới khi đo (giá nhỏ nên đo 1 cấp đã chính xác).
- GIỚI HẠN CHƯA LÀM: kiểu C mỗi nghệ sĩ có tới 4 tab (Sản Nghiệp, Duyên Phận, Tài Nghệ, Giọng Hát) x 5 kỹ năng (bấm biểu tượng để chọn) - bot hiện chỉ xử lý kỹ năng/tab ĐANG HIỂN THỊ và đi qua các nghệ sĩ bằng mũi tên; người dùng mở sẵn tab + kỹ năng cần nâng rồi chạy bước (chạy nhiều lần cho nhiều tab/kỹ năng). Chưa biết khi kỹ năng/ô bị khoá thì nút hiện thế nào nên ô khoá có thể bị coi là 'còn Tăng cấp' nếu vẫn có ô 'x10'.
- Test: selftest (L) thêm: nhận kiểu từ khung giả (A/B/C/không thấy), `_parse_pair`, `_hue_name` 6 màu, `_tk`, `_find_banner` khung giả, `_tab_pick` (cùng màn hình cùng id, khác thì id mới, chuyển file kiểu cũ). Mô phỏng `AdbUI`+bot (chế độ TEST) trên ảnh thật: B (3 kỹ thuật viên) và C (4 nghệ sĩ) quét đủ, đọc đúng; `press_many` + x10 mô phỏng đúng cho cả 3 kiểu (23 cấp = bật, 2 lần x10, tắt, 3 lần lẻ). CHƯA chạy LDPlayer thật.

## Đợt mới (2026-11-21, Nâng Cấp Tối Ưu #6) - TÍNH THEO CÔNG THỨC + CHỪA 5% VÉ + LOG 'ĐÃ NÂNG / DỰ TÍNH' + AN TOÀN CHO NHIỀU GIẢ LẬP/TÀI KHOẢN (patch `upgrade_bot_formula_multi.patch`, đã nằm trong code main (commit 23/11))
- NGUỒN: ảnh công thức người dùng gửi (giá cấp N = P0*r^N; hiệu quả = ΔThu nhập / P_N; tổng vé để bấm N lần liên tiếp = P0*(r^N-1)/(r-1); 10 cấp = 10.56*P0 với r=1.012 hàng dưới, 10.41*P0 với r=1.009 hàng trên) + yêu cầu: đọc chỉ số xong dùng công thức tính ô nào nâng bao nhiêu lần, chừa ~5% vé làm sai số, log rõ 'đã nâng / dự tính'; phần ghi nhớ người dùng chưa chắc nhưng PHẢI dùng được cho nhiều acc, nhiều giả lập cùng lúc.
- CÔNG THỨC TRONG CODE: `_cost_sum(c,g,n)` = c*(g^n-1)/(g-1); `_levels_within(c,g,B,nmax)` = floor(ln(1+B*(g-1)/c)/ln g) rồi hiệu chỉnh sai số số thực (tổng vé <= B < tổng vé của k+1 cấp); hệ số giá mặc định theo hàng `GROWTH_PRIOR=(1.009, 1.012)` (khớp log thật: hàng trên ~0.9%, hàng dưới ~1.2%, vài hàng ~1.0%) CHỈ cho hàng chưa đo chính xác - hàng đã đo chính xác (giá < 1tr hiện 4 chữ số, hoặc qua lô >= 5 cấp) dùng số đo; >= 3 hàng cùng vị trí đo chính xác thì dùng trung vị của chúng. `cost_growth` nay mặc định None (không đặt = theo hàng; đặt số = ép chung, bỏ default 1.02 cũ).
- CHỪA 5% VÉ: `reserve_pct` (mặc định 5) tính theo số vé LÚC BẮT ĐẦU của từng loại vé (`start_balances`, cố định - không co lại sau mỗi lượt nên các lượt sau không ăn dần vào phần chừa); `_reserve_of(tk)` = reserve tuyệt đối + 5% vé đầu. Ngân sách lập kế hoạch = số dư - phần chừa (`_do_pass` truyền vào `plan_upgrades`); `_press_batch`/`_press_row` cũng không bấm quá số dư - phần chừa.
- LOG 'ĐÃ NÂNG / DỰ TÍNH' (`_pass_report`, cuối mỗi lượt): từng hàng 'đã nâng a / dự tính n cấp | vé tốn x / dự tính y | thu nhập tăng ~ / dự tính ~' (+ '<-- THIẾU k cấp' nếu hụt), từng loại vé 'tốn / dự tính; số dư a -> b; chừa lại c (5% vé lúc bắt đầu)', 'Tổng lượt k: đã nâng X / dự tính Y cấp'. Kế hoạch (`_log_plan`) ghi rõ 'dư, chừa lại, dùng được'. Tổng kết cuối có 'Theo kế hoạch (công thức): đã nâng X / dự tính Y cấp'.
- NHIỀU GIẢ LẬP/TÀI KHOẢN CHẠY CÙNG LÚC: (1) `_dev_tag(adb, step)` = device_id (+ `__<tài khoản>` nếu có `step['account']` hoặc `adb.account_key`/`adb.account`, đã làm sạch ký tự) -> file lưu `data/upgrade_state_<tag>.json`, CSV `data/upgrade_data_<tag>.csv`, thư mục ảnh debug `debug_upgrade/<tag>/` RIÊNG cho từng giả lập (trước đây ảnh debug dùng chung 1 thư mục). (2) `_lock_for(path)`: ghi file có khoá theo đường dẫn (nhiều luồng trong 1 tiến trình không ghi chồng); ghi JSON nguyên tử qua `paths.save_json(..., backup=False)`. (3) Không có biến toàn cục dùng chung giữa các lần chạy (mọi trạng thái nằm trong từng `UpgradeBot`/`AdbUI`). (4) Kết quả đã lưu chỉ dùng cho ô còn KHỚP (`_same_item`: hình + dải chân dung nhân tài, mỗi tài khoản khác nhau) - ô khác thì log 'KHÁC ô đã lưu (danh sách đổi / tài khoản khác?)' và đo lại, nên nhiều tài khoản dùng chung 1 giả lập không lẫn mức tăng. LƯU Ý: dashboard CHƯA gắn `adb.account_key` (chưa sửa dashboard_run.py) - muốn tách file theo từng tài khoản trên cùng 1 giả lập thì gắn `adb.account_key = <tên tk>` trước khi chạy bước, hoặc đặt `account` trong bước.
- Test: selftest OK (thêm c00: công thức khớp ảnh - 10 cấp r=1.012 -> 10.56, r=1.009 -> 10.41, `_levels_within` đúng biên; c01: `_dev_tag`/đường dẫn khác nhau theo thiết bị+tài khoản, 6 luồng chạy song song mỗi luồng file riêng cho cùng kết quả; (c) kiểm luôn chừa >= 5% vé đầu và 'đã nâng = dự tính'). Mô phỏng x10/replay press vẫn đúng. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-11-21, Nâng Cấp Tối Ưu #5) - CHỈ ĐO LƯỢT ĐẦU, SAU ĐÓ BẤM LIÊN TIẾP + DÙNG Ô x10 + THU THẬP DATA (đã nằm trong code main)
- NGUỒN: log chạy thật 21:26-21:31 (34 ô, 40 hàng, đo mức tăng ĐÚNG, ~4s/lần nâng thử) + bảng tính của người dùng. Người dùng xác nhận: mức tăng mỗi ô CỐ ĐỊNH (chắc chắn) nên chỉ cần đo lượt đầu; khi nâng có thể bấm liên tiếp không đợi đọc banner; nâng nhiều thì tích ô 'Nâng cấp x10' (vd 57 cấp = tích x10 bấm 5 lần, bỏ tích bấm 7 lần); muốn tính/dự đoán số vé theo cấp, hoặc dùng bot thu thập data. Công thức của người dùng: số cấp = ROUNDUP(LN(giá đích/giá nay)/LN(1+0.012)), vé = giá*((1+0.012)^cấp-1)/0.012.
- PHÂN TÍCH LOG (27 hàng đo bằng giá 4 chữ số): hệ số giá mỗi cấp KHÔNG phải 1.2% chung: ~0.90% (hầu hết hàng TRÊN: Ô1,3,4,5,6,8,9,10,14,15,18,24,27,31), ~1.0% (Ô1-dưới, 5-dưới, 13-dưới), ~1.2% (hầu hết hàng DƯỚI: 2,3,4,6,7,8,15,18,31 và Ô19-trên). Mức tăng hàng trên = 22.06k x số nhân tài (88.25k / 110.3k / 132.3k = 4/5/6 nhân tài). Giá >= 1tr chỉ hiện 3 chữ số (vd '1.29tr -> 1.31tr' = 1.55% thật ra ~0.9%) nên đo 1 cấp ở giá lớn SAI ~0.4% -> không dùng để lập kế hoạch.
- THAY ĐỔI `UpgradeBot`: (1) `_visit`: hàng chưa biết mức tăng -> `_press_row` (nâng 1 cấp + đọc banner, CHỈ 1 LẦN, hoặc nạp từ file lưu); đã biết -> `_press_batch(n)`: giới hạn n theo số vé thật (`_levels_within`), chia `k10 = n//10` (khi n >= `x10_min`) + `k1` lẻ, gọi `ui.press_many`, đọc lại giá + số dư MỘT lần, kiểm tra tiền tốn khớp dự kiến (sai > 6% = chỉ nâng được 1 phần -> log 'CHỈ NÂNG ĐƯỢC a/n', 2 lần không ăn -> bỏ hàng), cộng thu nhập ước tính = số cấp x mức tăng cố định. (2) HỆ SỐ GIÁ: sau lô >= 5 cấp tính lại g = (giá sau/giá trước)^(1/n) (chỉ nhận khi khớp số vé tốn) -> `growth_precise`/`growth_L`; đo 1 cấp ở giá >= 1tr coi là chưa chính xác và dùng trung vị các hàng chính xác (`_growth_prior`). Lưu vào file trạng thái. (3) Log kế hoạch có tổng tốn/tăng/hiệu quả mỗi loại vé và từng hàng 'nâng n cấp (k10×x10 + k1×1): giá a -> b, tốn ~, tăng ~'; log mỗi lô 'nâng a/n cấp (...) | giá | vé trước -> sau (tốn) | thu nhập tăng ~ (mức tăng/cấp, cố định)'. (4) CSV `data/upgrade_data_<device_id>.csv` (utf-8-sig): thoi_gian, o, hang, ve, loai (probe/batch/x10), so_cap, gia_truoc, gia_sau, so_du_truoc, so_du_sau, ve_ton, tang_moi_cap, he_so_gia, tong_cap_da_nang. `self.presses` nay đếm CẤP (không phải lần bấm).
- THAY ĐỔI `AdbUI`: `press_many(pg, idx, k10, k1)` bấm liên tiếp cách `press_gap` 0.2s, không đọc banner. Ô x10: tâm = (29.6, 18.4) từ góc trái-DƯỚI nút (đo (490,851) trên ảnh 720x1280, ô bỏ tích = vuông xám đậm phẳng, tỉ lệ pixel xám đậm = 1.0). Bật: yêu cầu ô đang phẳng xám đậm (>= 0.8), bấm, hình ô phải ĐỔI (độ lệch > 8) - nếu không thì tắt x10 cả lần chạy và bấm lẻ (log + ảnh `debug_upgrade/x10_fail_*.png`). Tắt: bấm lại, hình phải về giống lúc chưa bật (độ lệch < 5, chờ tối đa 0.6s trước khi bấm lần 2 để tránh bật lại); không chắc -> `x10_dirty`, NGỪNG bấm lẻ và bot dừng với thông báo (tránh bấm lẻ mà thành x10). CHƯA thấy ảnh ô đã TÍCH thật nên dò bằng 'hình ô đổi', không dựa vào màu cụ thể.
- Field mới bước `auto_upgrade`: `use_x10` (True), `x10_min` (10), `press_gap` (0.2), `data_file` ("" = không ghi CSV).
- Test: selftest OK (thêm c0: game giả chỉ bị gọi `press` lẻ đúng 8 lần = nâng thử, còn lại `press_many` có x10, hệ số giá đo lại khớp tuyệt đối); mô phỏng `AdbUI.press_many` trên ảnh thật + ô x10 giả lập: bình thường 53 cấp = 10 lần bấm (bật, 5, tắt, 3), x10 hỏng -> 53 lần bấm lẻ, bỏ tích hỏng -> dừng. CHƯA chạy LDPlayer thật: lần đầu xem log 'nâng a/n cấp (k×x10 + k1×1)' có khớp 'tốn' không; nếu game không nhận bấm nhanh thì tăng `press_gap` (0.3).

## Đợt mới (2026-11-21, Nâng Cấp Tối Ưu #4) - SỬA 'TĂNG ?' (KHÔNG ĐO ĐƯỢC THU NHẬP) + NÂNG THỬ NGAY LÚC QUÉT + LƯU KẾT QUẢ ĐỂ CHẠY TIẾP (patch `upgrade_bot_gain_resume.patch`, áp SAU `upgrade_bot_fastnav_cost.patch`)
- LỖI NGƯỜI DÙNG BÁO: log 'Ô26-trên: nâng 1/1 | giá 755.9k -> 762.7k | tăng ? | hiệu quả ?/vé ... chưa đo hàng nào', mỗi ô ~8s. Yêu cầu: (1) đo được mức tăng thu nhập; (2) lúc dò/đọc vé thì bấm tăng luôn cho đỡ mất thời gian; (3) lưu kết quả để chạy lại/chạy tiếp thì dùng.
- NGUYÊN NHÂN 'tăng ?': `press` bản 2-4 gọi OCR KỸ (`read_amount(thorough=True)` ~0.9s) ở MỖI lần chụp để chờ 2 lần đọc bằng nhau; banner 'Tăng Thu Nhập' chỉ sống ~2s (số chạy lên ~1.3s rồi đứng yên ~1s) nên chỉ kịp đọc 1 lần -> không bao giờ có 2 lần liền bằng nhau -> hết `gain_wait` 4s -> gain=None. Tái hiện bằng replay khung video với đồng hồ = giờ THẬT (có tính thời gian OCR): bản cũ gain None, ~8s/lần bấm (khớp ~8s/ô trong log). Bản replay cũ dùng đồng hồ ảo không tính OCR nên từng không thấy lỗi.
- SỬA `AdbUI.press`: chụp liên tục (chờ 0.03s) + so chữ ký vùng banner `_gain_sig` (không OCR; `GAIN_STILL_MAD`=0.5, đo: số đứng yên = 0.0, đang chạy >= 1.1); 2 lần chụp liền không đổi = số đã đứng yên -> OCR đúng 1 lần (`_ocr_gain`: nhanh ~0.2s, không ra mới đọc kỹ) + kiểm lại bằng 1 khung nữa; đọc luôn trang từ khung có banner (banner chỉ đè tiêu đề, không che giá/nút) nên KHÔNG đợi banner tắt. Banner lần bấm trước còn hiện (<2.5s) thì phải thấy số đổi (đếm lại từ +0) mới nhận. Lỗi thì log rõ lý do: 'KHÔNG thấy banner' hay 'THẤY banner nhưng OCR không ra số' + ảnh `debug_upgrade/gain_fail_*.png`. Kết quả replay: đọc đúng +151.7k, ~3.2-3.7s/lần bấm (gồm OCR).
- NÂNG THỬ NGAY LÚC QUÉT (`probe_on_scan`, mặc định True): `_scan` tới ô nào thì nâng thử 1 cấp mỗi hàng chưa biết mức tăng ngay tại đó (khỏi đi lại 1 vòng để dò). Chế độ TEST vẫn không bấm.
- LƯU KẾT QUẢ: file `data/upgrade_state_<device_id>.json` (qua `paths`; field bước `state_file`, "" = không lưu; `resume` True; `max_age_hours` 0 = không giới hạn). Lưu mức tăng + hệ số giá + giá + số lần nâng từng hàng, khoá nhận ô từng vị trí, tổng số lần nâng. Ghi sau MỖI lần nâng (ghi nguyên tử, không tạo .bak). Lần sau `_scan` nạp file; ô nào khớp khoá đã lưu (`_same_item`) thì `_adopt` lại mức tăng, KHÔNG nâng thử; ô khác (danh sách đổi) thì cảnh báo và đo lại. Hàng đã có mức tăng cũ thì đọc hỏng vài lần không bị coi là chết.
- Selftest (c1): lần 1 nâng thử đúng 8 lần NGAY trong lúc quét; lần 2 (game mới, cùng danh sách) dùng lại 8 hàng, 0 lần nâng thử lúc quét; danh sách đổi (salt) thì không dùng; resume=False thì đo lại.
- CHƯA chạy LDPlayer thật. Nếu vẫn 'tăng ?': xem dòng cảnh báo mới (thấy/không thấy banner) và gửi ảnh `debug_upgrade/gain_fail_*.png`. Nếu tổng thu nhập dài hơn ('123.4tỷ') mà chữ '+tăng' bị cắt thì nới phải `GAIN_BOX`.

## Đợt mới (2026-11-21, Nâng Cấp Tối Ưu #3) - SỬA ĐỌC GIÁ SAI '338.7k' -> '8.7k' + BẤM MŨI TÊN LIÊN TỤC CHO NHANH (patch `upgrade_bot_fastnav_cost.patch`, áp SAU patch #2 - repo main đã có #2)
- NGUỒN: ảnh `Screenshot_20261121-142742.png` (ô 'Cải Tiến Ướp', vé hồng, giá 338.7k / 302.1k) + log người dùng: bot đọc 'Ô2-trên giá 8.7k' (sai), 'Ô2-dưới 302.1k' (đúng); và 2 yêu cầu tốc độ: lùi về ô đầu lâu -> bấm LIÊN TỤC tới khi hết mũi tên; tiến/lùi ô cũng lâu -> bấm liên tục cách nhau 0.1-0.2s.
- LỖI ĐỌC GIÁ: trong `_text_mask`, bỏ hình tờ vé bằng cách cắt tới mép phải của thành phần lớn nhất bên trái (w>=18*s_up, h>=14*s_up). '33' của '338.7k' dính nhau thành 1 khối rộng 90 (s_up=4) nên bị coi là hình tờ vé và cắt mất -> '8.7k'. SỬA: chỉ coi là hình tờ vé khi cao >= 1.35 lần chiều cao chữ số điển hình (trung vị; tờ vé cao ~1.7 lần). Chạy lại 55 trang (3 ảnh + khung video): 35 trang trước đây đọc sai giá (vd 439.5k -> 9.5k, 461.7k -> 1.7k, 449.9k -> 9.9k, 1.53tr -> không đọc được) nay đúng; không trang nào đọc đúng bị hỏng; giá '69tr' của ô chưa mở cũng đọc được. Selftest (f) vẽ 2 chữ số dính nhau + tờ vé giả để chặn tái phát.
- TỐC ĐỘ (AdbUI): `go_edge(pg, step)` bấm liên tục (mỗi `nav_gap`=0.15s, `burst`=4 lần rồi kiểm `_arrow_visible` 2 lần liền) tới khi hết mũi tên -> về ô đầu mà không đọc từng ô; `jump(pg, step, n)` bấm n lần liên tục để tới ô xa; `UpgradeBot._goto` dùng `jump` rồi so khoá trang với khoá đã lưu lúc quét (`self.keys[pos]`), lệch thì `_locate` xác định lại vị trí + cảnh báo 'bấm liên tục lệch' + đi nốt từng ô (selftest c2 giả lập nuốt 1 lần bấm). `next_item`: đợi đổi ô bằng khoá rẻ `_page_key` (không OCR) rồi chỉ OCR 1 lần khi trang đứng yên (bản cũ OCR mỗi lần chụp + đọc lại bằng `page()`); chờ sau bấm chỉ `nav_gap`. `settle_wait` mặc định 0.45 -> 0.2.
- Field mới bước `auto_upgrade`: `nav_gap` (0.15), `burst` (4). Giao diện ui tuỳ chọn thêm `go_edge`/`jump` (game giả trong selftest có đủ).
- Test: selftest OK; mô phỏng `AdbUI`+bot trên 3 ảnh thật (độ trễ chụp 0.25s): lùi về ô đầu 4 lần bấm, quét 3 ô, đọc đúng 'Ô2: trên 338.7k, dưới 302.1k, vé hồng', tổng ~5.3s. CHƯA chạy LDPlayer thật: nếu bấm liên tục bị game nuốt thì tăng `nav_gap` (0.2) hoặc giảm `burst`.

## Đợt mới (2026-11-21, Nâng Cấp Tối Ưu #2) - QUÉT HẾT DANH SÁCH Ô + LOG RÕ + KHÔNG BẤM 'KÍCH HOẠT' (patch `upgrade_bot_scan_log.patch`, áp SAU `upgrade_bot_scale_gain.patch`)
- NGUỒN: 2 ảnh chuẩn 720x1280 người dùng gửi (ô đầu 'Bảo Quản Thịt' có nút 'Tăng cấp'; ô chưa mở có nút 'Kích hoạt') + lời giải thích. Người dùng xác nhận: có RẤT NHIỀU ô; danh sách TUYẾN TÍNH (ô đầu không có mũi tên trái); bấm mũi tên phải đến khi không còn nút 'Tăng cấp' như ô chưa mở (3 ô liên tiếp) thì dừng để biết TỔNG số ô; mục tiêu tối ưu TOÀN BỘ ô: nâng thử từng hàng 1 cấp để đọc tỉ lệ tăng thu nhập/vé rồi nâng hàng rẻ (hiệu quả cao) trước.
- LỖI A - NÚT 'KÍCH HOẠT' CŨNG XANH LÁ: ô chưa mở mà đủ vé hiện 'Kích hoạt' màu xanh y 'Tăng cấp' (bot cũ coi là bấm được, sẽ tốn 69tr vé kích hoạt). SỬA: `_has_x10` - chỉ là 'Tăng cấp' khi dưới nút có ô tích 'Nâng cấp x10' (`X10_BOX`); `read_page` đặt `active=False` nếu không có.
- LỖI B - GIẢ ĐỊNH VÒNG TRÒN: bot cũ đi 1 vòng tới khi gặp lại ô đầu (nhận ô bằng dHash hình) nên với danh sách tuyến tính sẽ dừng sớm/không biết tổng. Lại có ô TRÙNG HÌNH minh hoạ (vd 'Bảo Quản Thịt' và 'Kỹ Thuật Phơi Khô') nên không thể định danh bằng hình. SỬA `UpgradeBot`: định danh ô bằng VỊ TRÍ (1 = ô đầu): `_scan` lùi về ô đầu (`rewind`), đi phải đọc hết tới khi gặp `end_locked`(3) ô liên tiếp không còn 'Tăng cấp' hoặc hết mũi tên phải -> `n_total`, `n_items` (ô cuối nâng được); `_do_pass` chỉ đi đúng khoảng ô có việc (tới/lui, chọn đầu gần hơn); khoá hàng đổi thành `"<vị trí>#<hàng>"`.
- ĐỔI GIAO DIỆN UI: `next_item(pg, step=1)` nay TRẢ TRANG MỚI (hoặc None = không đổi được), step=-1 là mũi tên trái. `_arrow_visible` (đếm điểm vàng quanh mũi tên: có >=590, không có ~17) cho biết hết danh sách; `_same_item` = hình minh hoạ (<=6 bit) + dải chân dung `STRIP_BOX` (độ lệch xám 24x12 <= 5; đo trên video: cùng ô <= 1.9, khác ô >= 8.3). Sau khi nâng, `press` chờ banner 'Tăng Thu Nhập' tắt (`_banner_visible`) rồi mới đọc trang (banner đè tiêu đề).
- LOG MỚI: mỗi ô quét 1 dòng; 'QUÉT XONG - đã xem N ô, ô cuối nâng được là ô L, ...'; bảng hàng 'Ô3-dưới | vé | giá | tăng | hiệu quả'; mỗi lượt in kế hoạch THEO LOẠI VÉ (dư vé, hiệu quả THẤP NHẤT/CAO NHẤT và ở hàng nào, ngưỡng biên, từng hàng nâng bao nhiêu lần, hàng nâng thử, hàng thiếu vé); mỗi lần nâng 1 dòng (nâng k/n, giá cũ->mới, tăng, hiệu quả lần này/lần kế, vé còn, thấp nhất/cao nhất); 'TỔNG KẾT' cuối (số lần, vé tiêu, hàng đã nâng). Hiệu quả = tăng thu nhập / vé.
- Field mới bước `auto_upgrade`: `rewind` (True), `end_locked` (3). Selftest: game giả TUYẾN TÍNH (4 ô nâng được + 3 ô chưa mở, bắt đầu giữa danh sách) kiểm lùi về ô đầu, n_items=4, n_total=7, có log thấp nhất/cao nhất/tổng kết.
- Test thật: chạy `AdbUI`+bot (chế độ test) trên 2 ảnh người dùng gửi giả lập bấm mũi tên: tìm đúng 'Ô1 có 2 hàng bấm được (493.5k, 308.2k, vé xanh dương 433.1tr)', 'Ô2 chưa mở' (cả hàng 'Kích hoạt' xanh lá), tâm mũi tên bấm (21,569) và (685,569) khớp ảnh. CHƯA chạy LDPlayer thật: lần đầu chạy chế độ TEST xem dòng QUÉT XONG có đúng tổng số ô không.

## Đợt mới (2026-11-21, Nâng Cấp Tối Ưu #1) - SỬA `upgrade_bot.py` THEO VIDEO QUAY NÂNG TAY (patch `upgrade_bot_scale_gain.patch`, patch ĐẦU TIÊN của cuộc trò chuyện, tính từ repo main 4764992)
- NGUỒN: video `bandicam_2026-11-21_08-23-56-059.mp4` (LDPlayer 720x1280, nâng tay 2 hàng 'Tăng cấp', đổi mục bằng mũi tên). Tách khung hình (10 fps) rồi chạy lại đúng các hàm đọc của bot trên khung thật.
- LỖI 1 - TỈ LỆ: giao diện thật to hơn toạ độ mẫu ~1.26 lần (nút 165x42, 2 hàng cách 156; mẫu `BTN_W/BTN_H`=132x33, `ROW_GAP`=123) nhưng bot dùng `scale = rộng_khung/720 = 1.0` -> mọi vùng tính từ nút lệch: số dư vé (`PILL_BOX`) đọc ra None, banner mức tăng (`GAIN_BOX`) rơi vào đoạn mô tả, mũi tên đổi mục lệch ~100px. SỬA: `_scale_from_buttons()` (trung vị bề rộng/cao nút + khoảng cách 2 hàng) trong `read_page` khi KHÔNG đặt `scale` (đo thật = 1.268, số dư 264.2tr, loại vé pink, giá 2 hàng đúng); `AdbUI._read()` chốt tỉ lệ sau lần đọc đầu thấy đủ 2 nút (field bước `scale` đặt tay vẫn được). `_blobs` nới ngưỡng nút (100-230 x 22-64 theo s) vì nút 165 sát biên cũ 170.
- LỖI 2 - MỨC TĂNG GHI SAI: banner 'Tăng Thu Nhập 12.26tỷ +<tăng>' CHẠY LÊN từ +0 tới giá trị cuối (~1s rồi đứng yên; đo: +21k, +78k, +80.43k, +91.06k, +106.2k, +124.4k, +138.1k, +151.7k), bản cũ nhận lần đọc đầu khác lần trước -> lấy số đang chạy dở, hiệu quả (tăng/vé) sai nên kế hoạch lệch. SỬA `AdbUI.press`: đọc lặp mỗi `gain_poll` (0.3s) tới khi 2 lần liền bằng nhau mới nhận (bằng lần nâng trước thì đợi tới 1.5s phòng banner cũ chưa tắt); quá `gain_wait` (nay 4.0s) mà chưa đứng yên thì lấy số lớn nhất đã thấy + log cảnh báo (số chỉ tăng).
- LỖI 3 - ĐỌC CHỮ BANNER: chữ '+tăng' xanh nhạt trên nền xanh ngọc, ảnh xám/Otsu làm chữ chìm (OCR đọc mất đơn vị). SỬA `read_gain`: `_gain_segment()` dùng kênh ĐỎ (nền thấp, chữ cao) + tách theo màu (tổng = chữ VÀNG hue<40, tăng = chữ xanh nhạt) rồi đưa riêng đoạn '+tăng' vào `read_amount` (bỏ phiếu + dấu chấm). `GAIN_BOX` đo lại (-135,-469,85,-440). Hàm trả tổng = None (không dùng); `_gain_of` giữ nguyên (không còn gọi).
- Field mới của bước `auto_upgrade`: `gain_poll` (0.3), `scale` (không đặt = tự đo); `gain_wait` mặc định 2.0 -> 4.0. Không đổi tên hàm/biến cũ; `--selftest` thêm ca (e) kiểm tỉ lệ tự đo (nút giả 165x42).
- Test: `python upgrade_bot.py --selftest` OK; replay `AdbUI.press` trên khung video (đồng hồ ảo): nhận đúng +151.7k (cũ sẽ nhận +21k/+78k); `read_gain` đọc đúng 80.43k/91.06k/106.2k/124.4k/138.1k/151.7k. CHƯA chạy LDPlayer thật - lần đầu hãy chạy chế độ TEST rồi chạy thật 1 mục, xem log 'tăng=' và ảnh `debug_upgrade/`.

## Đợt mới (Phát Hành #1) - NÚT '🚀 Phát Hành': TICK CÁC MỤC -> TỰ ĐẨY THÀNH BẢN CẬP NHẬT (FILE MỚI: `publisher.py`, `dashboard_publish.py`)
- Bấm '🚀 Phát Hành' -> chọn mục (Code, Kịch bản tasks/, Nhóm ngoài groups/, Ảnh mẫu templates/, Tuỳ chỉnh Hoạt Động, Nhóm Hành Động, Biến, Nhóm Dữ Liệu, Lịch Hẹn Giờ) -> đóng gói zip + manifest.json (SHA-256) -> tạo Release trên GitHub (nháp -> tải file đính kèm `ADB-THTG_update.zip` -> công bố; lỗi thì xoá nháp). Máy khác bấm '🔄 Cập Nhật' như cũ.
- KHOÁ không cho phát hành: Tài khoản (repo công khai = lộ mật khẩu) và Cài đặt Dashboard (đường dẫn máy + token Telegram). `updater.classify()` là danh sách trắng DUY NHẤT dùng cho cả máy gửi lẫn máy nhận; máy nhận từ chối cả gói nếu có file ngoài danh sách.
- CHÍNH SÁCH data/ ĐÃ ĐỔI: gói manifest được phép ghi đè 5 file data/ (task_registry, activity_groups, variables, data_groups, schedules) khi mục tương ứng được tick; có sao lưu vào backup_cap_nhat/. Gói zipball kiểu cũ vẫn KHÔNG đụng data/.
- Token GitHub (fine-grained, Contents: Read and write) lưu ở data/publish_config.json. Tag tự đặt vYYYY.MM.DD[.n], luôn lớn hơn tag cũ.

## Đợt mới (2026-11-17, Tự Cập Nhật #1) - 1 MÁY PUSH GITHUB, CÁC MÁY KHÁC HIỆN "CÓ BẢN MỚI - CẬP NHẬT" (FILE MỚI: `updater.py`, `dashboard_update.py`, `.gitignore`; sửa `dashboard.py`, `dashboard_ui.py`; áp SAU 2 patch trước)

Người dùng: cài nhiều máy, muốn 1 máy đẩy lên rồi các máy khác tự báo có bản cập nhật, bấm để cập nhật; có máy chỉ là bản cài, không có pip/python hệ thống. Đã chọn: báo bằng Release/tag có số phiên bản; cập nhật cả code lẫn dữ liệu dùng chung.
- `updater.py` (logic thuần, chỉ thư viện chuẩn - dùng được trên bản cài vì chạy bằng chính `python\python.exe` đi kèm, không cần git/token): hỏi `api.github.com/repos/haicosla/adb-thtg/releases/latest` (không có Release thì lấy tag có SỐ lớn nhất, so theo số không theo chữ: 9 < 11), so với `data/app_version.json`. Tải zipball -> giải vào `cap_nhat_tmp/stage` -> KIỂM CÚ PHÁP mọi `.py` mới (hỏng 1 file = bỏ cả đợt, máy nguyên vẹn) -> chỉ giữ file thực sự khác (SHA-256) -> sao lưu bản cũ vào `backup_cap_nhat/<ngày_giờ>_<bản cũ>/` (giữ 5 lần) -> `os.replace`; lỗi giữa chừng thì trả lại file cũ + gỡ file mới -> ghi phiên bản. Chặn zip-slip (`..`, đường dẫn tuyệt đối, ổ đĩa), chặn gói quá lớn/zip bom, gói thiếu `dashboard.py` bị từ chối. Danh sách trắng: `*.py` ở gốc (trừ `build_installer.py`, `build_portable.py`), `requirements.txt`, `tasks/`, `groups/`, `templates/` (không xoá file chỉ có ở máy). KHÔNG BAO GIỜ đụng `data/`. Máy có `.git` = máy dev, không tự cập nhật. `install_requirements()` chỉ chạy khi `requirements.txt` đổi, dùng Python đang chạy app. `spawn_restart()` mở lại Dashboard sau 3 giây.
- `dashboard_update.py` (UpdateMixin) + nút `self.btn_update` ở `dashboard_ui.py` + `self._init_update()` cuối `DashboardApp.__init__`: 8 giây sau khi mở app kiểm tra im lặng ở thread nền; có bản mới -> nút cam "🔄 Có bản mới vX" + log, không popup. Bấm nút -> xác nhận (kèm ghi chú Release) -> thanh tiến độ -> hỏi khởi động lại. Từ chối khi `is_running`. Không ghi `dashboard_settings.json`.
- `.gitignore` mới: `data/`, `logs/`, `backup*/`, `cap_nhat_tmp/`, `xuat_*/`, `__pycache__/`, `python/`, `Tesseract-OCR/`... để dữ liệu riêng từng máy (tài khoản, token Telegram, đường dẫn LDPlayer) không lên GitHub nhầm.
- BẮT BUỘC BIẾT: (1) `tasks/`, `groups/`, `templates/` hiện KHÔNG nằm trong repo GitHub (0 file được theo dõi) nên phần "dữ liệu dùng chung" chưa có gì để cập nhật cho tới khi máy phát hành `git add tasks groups templates` và push (cố ý KHÔNG ignore 3 thư mục này). (2) Máy mới cài từ bộ cài chưa có `data/app_version.json` nên lần đầu luôn thấy "có bản mới" (bản đúng cùng code thì chỉ ghi phiên bản, không đổi file nào). (3) Cách phát hành từ máy dev: push rồi `git tag v2026.11.17 && git push origin v2026.11.17` (hoặc tạo Release trên GitHub). Tag/Release phải có SỐ (`vYYYY.MM.DD`, thêm `.2` nếu phát hành lần 2 trong ngày). (4) GitHub API ẩn danh giới hạn 60 lượt/giờ/IP - kiểm tra 1 lần/lần mở app nên đủ, nhưng nhiều máy chung 1 IP mở app liên tục có thể báo "GitHub từ chối" (tạm thời). (5) Repo phải công khai.
- Test: py_compile; `updater.py` chạy với GitHub GIẢ cục bộ (server HTTP) 34 ca: so phiên bản theo số, cập nhật đầy đủ (ghi đè/thêm đúng, `data/` không bị đè, file chỉ có ở máy không bị xoá, `.bak`/`README`/`.gitignore`/`templates/backup`/`build_installer.py` không chép, file giống hệt bị bỏ qua), file `.py` lỗi cú pháp -> máy giữ nguyên, zip-slip, gói thiếu `dashboard.py`, lỗi ghi giữa chừng -> trả lại đúng nội dung cũ + không ghi phiên bản, chỉ có tag, mất mạng không ném lỗi, máy `.git`, dọn backup, tiến độ + huỷ. Test đã bắt 1 lỗi thật (zip bị xoá cùng thư mục tạm) và đã sửa. `dashboard_update.py` chạy với Tk giả 23 ca (kiểm tra lúc mở app im lặng, từ chối khi đang chạy, xác nhận/không, thành công + restart, lỗi, pip lỗi). CHƯA chạy GUI Tk thật (sandbox không có tkinter, nên chưa nhìn tận mắt nút/hộp thoại/thanh tiến độ) và CHƯA thử với GitHub thật (sandbox bị GitHub API trả 403) - cần thử 1 vòng thật: tạo tag trên GitHub, mở Dashboard ở máy khác.

## Đợt mới (2026-11-21, Làm lại bố cục giao diện chính + các khung KÉO ĐỔI KÍCH THƯỚC #1) - sửa `dashboard_ui.py`, `dashboard_event.py`, `dashboard_widgets.py`, `window_geometry.py`, `dashboard_progress.py`; THÊM `dashboard_layout.py`; patch `ui_layout_resize.patch` (áp SAU `popup_drag_final_common.patch`, tính từ main c5a1a55)
- YÊU CẦU: sắp xếp lại phần đầu cho gọn, dễ thao tác, thẳng hàng cột; bảng '📋 HÀNH ĐỘNG TIẾP THEO' để 1 bên; làm gọn các nút; thanh Giả lập các nút đang lung tung; các khung Danh sách tác vụ / Nhật ký / Phần đầu / Phần chạy kéo đổi kích thước được.
- BỐ CỤC MỚI (`dashboard_ui.py::_build_ui`): hàng tiêu đề cố định (thêm nút '↔ Đặt Lại Khung') + 1 `PanedWindow` DỌC `self._vpane` gồm 4 khung: `_pane_header` (PHẦN ĐẦU) | `_pane_tasks` (danh sách, giãn theo cửa sổ) | `_pane_run` (nút CHẠY/DỪNG) | `_pane_log` (nhật ký); kéo thanh ngăn dày 6px giữa các khung để đổi chiều cao. Mỗi hàm `_build_task_scroll_area/_build_bottom_controls/_build_log_panel(parent)` nay nhận `parent` (khung con của vpane) và TRẢ VỀ khung gốc; `_build_top_toolbar` tách thành `_build_title_row` + `_build_header_pane` + `_build_tool_groups`.
- PHẦN ĐẦU: `PanedWindow` NGANG `self._hpane`: trái `self._hp_left` = lưới 2x2 thẻ CÙNG RỘNG (🚀 TÁC VỤ NHANH | 👤 TÀI KHOẢN / ⏰ LỊCH & HÀNG CHỜ | 🏁 HÀNH ĐỘNG CUỐI & 🎁 SỰ KIỆN), nút trong thẻ xếp `grid` 3 cột đều (4 cột ở thẻ Sự Kiện) và giãn kín ngang thẻ nên thẳng hàng; phải = bảng '📋 HÀNH ĐỘNG TIẾP THEO' cao kín khung (`_build_next_action_table(parent)` nay TRẢ VỀ ToolGroup, `ToolGroup(expand_body=True)`, `new_row(expand=True)`). Kéo thanh ngăn giữa để đổi độ rộng. Nhãn rút gọn: '👥 Quản Lý TK', '⭐ TK Mặc Định' (tooltip đủ), 'Xoay Vòng TK', '⚠ Lỗi / Chưa Xong (n)' (đã sửa chuỗi tương ứng ở `dashboard_progress.py`). Các nhãn ẩn `lbl_post_run_action/lbl_event_action/lbl_event_selected` và mọi biến cũ giữ nguyên.
- THANH GIẢ LẬP (`_build_emulator_bar(parent)`): dòng 1 = nhãn + chip giả lập (FlowBar) + '📁 Chọn ldconsole.exe' (phải); dòng 2 = 3 cụm CÙNG RỘNG, mỗi cụm lưới 3x2: ĐIỀU KHIỂN (🟢 Bật | 🔴 Tắt | 🗕 Thu Nhỏ / ⬆ Đưa Lên Trên + ☐ 📌 Ghim), CHỌN & QUÉT (☑ Chọn Tất Cả | ☐ Bỏ Chọn | 🔄 Quét Giả Lập / 🔄 Quét Lại Danh Mục + 🔀 Sắp Xếp), TỰ ĐỘNG (⚙ Giả Lập Tự Bật / ☐ Tự bật khi mở app, ☐ Cùng Windows). Tên các biến (auto_launch_var, win_startup_var, _emu_pin_var, emu_chip_frame) giữ nguyên.
- LƯU KÍCH THƯỚC (`dashboard_layout.py` MỚI): `make_paned`, `build_vertical_panes`, `save_layout` (gọi khi nhả chuột trên thanh ngăn), `apply_saved_layout` (gọi cuối `_build_ui`), `reset_layout`. Lưu chiều cao Đầu/Phần chạy/Nhật ký + độ rộng khối trái (đã quy về 100% bằng `ui_scale.unscale`) vào `data/window_geometry.json` khoá `dashboard_layout` (theo TỪNG MÁY) nhờ 2 hàm mới `window_geometry.get_value/set_value`. Nhật ký mặc định cao 180px (Text height=4, giãn theo khung).
- Test: py_compile; chạy Tkinter thật trên Xvfb (khung hình 1634x900 @100%, 1020x700, @130%): các thẻ/cụm nút thẳng cột, bảng bên phải kín cao; kéo sash (dọc + ngang) -> lưu -> mở lại khôi phục đúng (lệch <=3px) -> '↔ Đặt Lại Khung' xoá phần lưu và về mặc định. LƯU Ý: cửa sổ rất thấp (<~750px) thì Phần đầu bị cắt bớt (kéo thanh ngăn để chỉnh); hàng 'Reset/Telegram' của Phần chạy chưa tự xuống dòng ở bề ngang 1020 (như cũ). Chưa chạy trên Windows thật (font/DPI).

## Đợt mới (2026-11-21, Popup Dừng/Tạm Dừng hiện đúng bước đang chạy #1) - sửa `dashboard_run.py`, `dashboard_popup_ctl.py`, `dashboard_schedule.py`, `dashboard_accounts.py`; patch `popup_status_steps.patch` (áp SAU `group_autologin.patch`)
- LỖI người dùng báo: popup Dừng/Tạm Dừng hiện chưa đúng hành động đang chạy, chỉ hiện 'Đang chuẩn bị...' (không ghi rõ Tự Login, Đăng nhập, TK 3/4...).
- NGUYÊN NHÂN: dòng trạng thái popup (`_ctl_status`, đọc ở `dashboard_popup_ctl.py::_ctl_status_text`) chỉ được ghi trong `_exec_entry` cho Hoạt Động chính và CỐ Ý bỏ qua `auto_login`/`account_login`/`account_logout`; các giai đoạn khác (bật giả lập, chờ game lên, bước hệ thống Bật/Tắt giả lập) không ghi gì. Nên lúc Tự Login/Đăng nhập/chuẩn bị popup chỉ hiện 'Đang chuẩn bị...' hoặc tên Hoạt Động CŨ.
- SỬA: (1) `dashboard_run.py::_exec_entry` ghi trạng thái cho MỌI bước: Tự Login -> '🔐 Tự Login', account_logout -> '🚪 Đăng xuất', account_login -> '🔑 Đăng nhập: <tên TK>' (tên lấy từ context_label 'Tài khoản thứ i/n - tên' hoặc `account_label`); 3 bước này không có 'TK i/n' riêng thì GIỮ TK của bước trước nên dòng luôn dạng '🔐 Tự Login, TK 3/4'. Thêm khoá `ctx` (context_label đầy đủ). (2) `dashboard_popup_ctl.py`: hàm mới `_ctl_set_phase(emulator_index, text)` đặt trạng thái cho giai đoạn không phải Hoạt Động (giữ TK/ctx cũ, không ném lỗi); tooltip tên giả lập (`_ctl_tip_text`) thêm dòng bối cảnh đầy đủ (lịch/xoay vòng - tài khoản thứ mấy - tên). (3) Gọi `_ctl_set_phase`: '🟢 Đang bật giả lập' trước `ensure_running` ở 4 worker (chạy tay, chạy Nhóm `_worker_run_group`, xoay vòng tài khoản, Hẹn Giờ); '⏳ Chờ game lên (Ns)' trong `_wait_after_boot_for_autologin`; tên bước hệ thống (🟢 Bật giả lập/🔴 Tắt giả lập/🚪 Đăng xuất/🔑 Đăng nhập) đầu `_exec_system_action`. Không đổi tên hàm/biến cũ; popup vẫn xoá trạng thái khi hết phiên (`_clear_current_task_for_index`).
- Test: py_compile 4 file; trích đúng khối ghi trạng thái trong `_exec_entry` + `_ctl_set_phase`/`_ctl_status_text`/`_ctl_tip_text` từ file thật bằng `ast`, chạy với `self` giả: chuỗi Bật giả lập -> Tự Login -> Đăng xuất -> Đăng nhập -> Hoạt Động -> Chờ game lên cho ra '🟢 Đang bật giả lập' / '🔐 Tự Login, TK 3/4' / '🚪 Đăng xuất, TK 3/4' / '🔑 Đăng nhập: Hân, TK 3/4' / 'Nhiệm vụ ngày, TK 3/4' / '⏳ Chờ game lên (10s), TK 3/4'. CHƯA chạy Tkinter/LDPlayer thật. Lưu ý: popup chỉ làm mới theo nhịp tick của nó nên bước rất ngắn có thể không kịp hiện.

## Đợt mới (2026-11-21, Tự Login khi chạy Nhóm #1) - CHỌN NHÓM Ở '🔀 CHỌN HÀNH ĐỘNG ĐỂ CHẠY' THÌ KHÔNG CHẠY auto_login (sửa `dashboard_run.py`; patch `group_autologin.patch`, patch ĐẦU TIÊN của cuộc trò chuyện, tính từ repo main 61a20cf)
- LỖI người dùng báo: chọn hành động chạy mà chọn Nhóm thì không chạy Tự Login (auto_login), dù ô '🔐 Tự Login' đang bật.
- NGUYÊN NHÂN: `dashboard_accounts.py::_launch_picker_run` - khi chọn 1 Nhóm (hoặc Nhóm xen Hoạt Động) và không chọn tài khoản xoay vòng thì gọi `_start_run_group` -> `_worker_run_group` -> `_run_post_run_steps`. Lõi `_run_post_run_steps` chỉ chạy lần lượt các bước, KHÔNG có đoạn gọi `auto_login` trước Hoạt Động thường (chỉ bước hệ thống Bật giả lập/Đăng Xuất/Đăng Nhập mới có Tự Login qua `_autologin_after_boot`/`_autologin_before_step`). Nhánh chỉ chọn Hoạt Động thường (`_start_run`) và Hẹn Giờ (`_run_activities_with_autologin`) thì có, nên chỉ riêng Nhóm bị thiếu.
- SỬA (`dashboard_run.py`): `_run_post_run_steps(..., autologin=False)` - tham số MỚI có mặc định False nên mọi nơi gọi cũ không đổi (Hành Động Cuối, Hành Động Cuối theo lịch, 🎁 Sự Kiện vốn có Tự Login riêng, Nhóm trong vòng xoay vòng tài khoản vốn đã Tự Login 1 lần/tài khoản). `autologin=True` (CHỈ `_worker_run_group` truyền; `_worker_run_group` là nơi chung của chạy Nhóm từ picker, nút ▶ cửa sổ Nhóm, hàng chờ và chạy tiếp phiên gián đoạn): nếu `_auto_login_enabled(emulator)` (ô Tự Login bật VÀ không bị '⏭ Không Tự Login (lượt này)') thì chạy `auto_login` TRƯỚC các Hoạt Động thường trong chuỗi, theo `_auto_login_mode()` như Hẹn Giờ (`session` = 1 lần đầu phiên và chạy lại nếu lần trước thất bại; `each` = trước MỖI Hoạt Động; `account` chạy như `session`). Tự Login thất bại -> log lỗi + bỏ qua RIÊNG Hoạt Động đó, thử tiếp bước kế. Chưa soạn `auto_login` -> log cảnh báo, vẫn chạy các Hoạt Động. Bước hệ thống không bị chạy thêm Tự Login (đã tự lo như cũ).
- Test: py_compile; trích đúng `_run_post_run_steps` từ file thật bằng `ast`, chạy với `self` giả - 12 ca: session/each, mặc định autologin=False như cũ, ô Tự Login tắt, 'Không Tự Login lượt này', thiếu auto_login (có cảnh báo), login fail rồi ok, xen bước hệ thống, `event=True` không thêm Tự Login, bấm Dừng sau login, `skip_steps` - đều đúng. CHƯA chạy LDPlayer/Tkinter thật (sandbox không có tkinter).

## Đợt mới (2026-11-20, Popup Điều Khiển #2) - GIỮ LẠI DÒNG TRẠNG THÁI NHƯ CŨ (sửa `dashboard_popup_ctl.py`; patch `popup_keep_status.patch`, áp SAU `popup_final_merge.patch`)
- Người dùng: popup vẫn giữ dòng trạng thái như cũ. Đã đưa lại: dòng "Hoạt Động, TK i/n" + dòng "⏰ Tiếp: <lịch hẹn giờ>" phía trên mỗi giả lập, chân popup "⏰ Lịch kế tiếp: ..." và dòng "Không có giả lập nào đang chạy" khi rỗng. GIỮ nguyên phần mới của đợt trước: nút chỉ icon (⏸/▶, ⏹), thanh nút 📌/⬆ (đưa tất cả giả lập lên trên)/🔀 (chọn hành động chạy), kéo giãn + nhớ kích thước (cỡ mặc định 300x150, chiều cao tối thiểu theo số dòng). Tooltip ở tên giả lập vẫn còn.
- Test bằng stub (sandbox không có tkinter); CHƯA test Tkinter thật.

## Đợt mới (2026-11-20, Popup Điều Khiển gọn + Hành Động Cuối "chỉ Hẹn Giờ" + gộp ô với Sự Kiện) - sửa `dashboard_popup_ctl.py`, `dashboard_emulators.py`, `dashboard_ui.py`, `dashboard_run.py`, `dashboard_schedule.py`, `dashboard.py`; patch `popup_final_merge.patch` (patch ĐẦU TIÊN của cuộc trò chuyện, tính từ repo main bafa7e8)
- YÊU CẦU: (1) popup Dừng/Tạm Dừng gọn hơn, bỏ chữ chỉ để nút, thêm 1 nút đưa TẤT CẢ giả lập lên đầu (như ở giao diện chính), 1 nút bé chọn hành động chạy, chỉnh được kích thước popup. (2) Hành Động Cuối thêm tuỳ chọn CHỈ chạy cho Hẹn Giờ (chạy tay/chạy ngay thì không chạy). (3) Hành Động Cuối làm gọn, gộp chung 1 ô (khung) với Hành Động Sự Kiện.
- (1) `dashboard_popup_ctl.py`: bỏ hết dòng chữ (dòng trạng thái "Hoạt Động, TK i/n", "⏰ Tiếp: ...", chân "⏰ Lịch kế tiếp", chữ "📌 Luôn trên cùng", chữ trên nút). Thanh nút trên: `📌` (ô tick ghim, mặc định bật) | `⬆` (`_ctl_bring_all` -> `bring_all_emulators_to_front`, xong nâng lại popup) | `🔀` (`_ctl_pick_action` -> `_open_task_picker`). Mỗi giả lập đang bận 1 dòng: tên ngắn (tối đa 11 ký tự, 🎁 nếu đang chạy Sự Kiện) + nút `⏸/▶` + nút `⏹` (chỉ icon, 2 nút co giãn theo cỡ popup). Thông tin chi tiết (đang chạy gì, TK mấy, lịch hẹn giờ kế tiếp) chuyển sang TOOLTIP khi rê chuột vào tên giả lập (`_ctl_tip_text`) và tooltip từng nút. Popup `resizable(True, True)`, nhớ cả VỊ TRÍ + KÍCH THƯỚC (`_ctl_restore_position` nay khôi phục nguyên chuỗi geometry; lần đầu cỡ 200x110), `_ctl_fit_height` đặt chiều cao tối thiểu theo số dòng và chỉ nới (không tự thu nhỏ cửa sổ người dùng đã kéo). Cơ chế cờ Dừng/Tạm Dừng (stop_flags/pause_flags/_event_*_flags) GIỮ NGUYÊN. Các hàm `_ctl_status_text`/`_ctl_next_text`/`_ctl_footer_text`/`_ctl_is_paused` vẫn còn (dashboard_event.py còn gọi); bỏ biến `_ctl_empty_lbl`/`_ctl_footer_next` (không còn dòng chữ).
- `dashboard_emulators.py`: tách lõi `_bring_emulators_to_front(emus, label, quiet_missing)` từ `bring_selected_emulators_to_front` (hành vi + câu log cũ giữ nguyên) và thêm `bring_all_emulators_to_front()` (tất cả giả lập đã quét, giả lập không có cửa sổ thì bỏ qua êm).
- (2) Ô tick mới `post_run_schedule_only_var` ("Chỉ khi Hẹn Giờ", lưu ở `dashboard_settings.json` khoá `post_run_schedule_only`, thêm vào `_save_settings` của dashboard.py). `RunMixin._apply_post_run_options(engine, emulator, from_schedule=False)`: bật ô tick + `from_schedule=False` (CHẠY TẤT CẢ / Chọn Hành Động Để Chạy / Xoay Vòng Tài Khoản chạy tay, kể cả chạy tiếp phiên gián đoạn kiểu chạy tay) thì BỎ QUA Hành Động Cuối (log 1 dòng nếu giả lập đó có soạn); ⭐ TK mặc định cuối phiên vẫn chạy như cũ (truyền ids=[] nên không coi là "Hành Động Cuối đã có Đăng Nhập TK"). `dashboard_schedule.py::_apply_post_run_options_for_schedule` truyền `from_schedule=True` cho nhánh rơi về Hành Động Cuối gộp theo giả lập; Hành Động Cuối RIÊNG của lịch (`hanh_dong_cuoi_ids`) vốn chỉ chạy trong luồng Hẹn Giờ nên không bị ảnh hưởng. Nút "▶ Chạy Ngay" của 1 lịch (cửa sổ Hẹn Giờ) tính là lượt Hẹn Giờ (vẫn chạy Hành Động Cuối); chạy Nhóm Hành Động trực tiếp vốn không chạy Hành Động Cuối. Hàm mới `_post_run_schedule_only()`, `_on_toggle_post_run_schedule_only()` (dashboard_run.py); `_post_run_action_summary_text()` thêm đuôi " · chỉ chạy cho Hẹn Giờ" khi bật.
- (3) `dashboard_ui.py::_build_top_toolbar`: 2 khung "🏁 HÀNH ĐỘNG CUỐI" và "🎁 HÀNH ĐỘNG SỰ KIỆN" gộp thành 1 `ToolGroup` "🏁 HÀNH ĐỘNG CUỐI & 🎁 SỰ KIỆN" gồm 2 hàng: `🏁 Cuối` = [⚙ Cài Đặt] [☐ Chỉ khi Hẹn Giờ]; `🎁 Sự Kiện` = [⚙ Cài Đặt] [▶ Chạy] [⏸ Tạm Dừng] [⏹ Dừng]. Nhãn tóm tắt `lbl_post_run_action` vẫn tạo (không hiện, xem ở tooltip nút Cài Đặt của hàng Cuối); mọi tên biến/nút cũ (btn_event_pause, lbl_event_action, lbl_event_selected...) giữ nguyên. Nút "🏁 Hành Động Cuối Theo Giả Lập" trong cửa sổ Hẹn Giờ (dashboard_schedule.py) không đổi.
- Test: py_compile + pyflakes các file sửa (không lỗi mới); máy sandbox KHÔNG có tkinter nên test bằng stub: logic `_apply_post_run_options` (tắt/bật tuỳ chọn x chạy tay/hẹn giờ, ids rỗng, đã Dừng, restore TK mặc định), logic popup (dựng dòng, chỉ icon, ⏸<->▶, cờ Dừng/Tạm Dừng giả lập thường + Sự Kiện, nới chiều cao không thu nhỏ, tooltip, nút ⬆/🔀 gọi đúng hàm), `bring_all_emulators_to_front`/`bring_selected_emulators_to_front` (log cũ không đổi). CHƯA chạy Tkinter/Windows thật: nên xem lại bề ngang khung gộp (FlowBar tự xuống dòng nếu hẹp), cảm giác kéo giãn popup và nút ⬆ trên LDPlayer thật.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #11) - CHỈ TÍNH NƯỚC KHI XE TA HIỆN NGOẶC XANH (+); KHÔNG ĐỌC ĐƯỢC QUÂN THÌ DỪNG + LƯU ẢNH (sửa `xiangqi_bot.py`; patch `xiangqi_marks_stable.patch`, áp SAU `xiangqi_debug_marks.patch` - Sửa #10)
- YÊU CẦU: (1) màn chỉ tính là ỔN ĐỊNH khi xe ta đã hiện các dấu ngoặc xanh (+) (nước đi được); chưa có = còn hoạt ảnh nên không tính. (2) không đọc được quân thì dừng, lưu ảnh vào debug.
- (1) Hàm mới `marks_ready(frame, grid, st)` -> (số ô xanh, số ô có ngoặc, số ô xe tới được), chỉ xét ô xe tới được, ưu tiên ô TRỐNG (chữ xanh lục của quân địch dễ bị đọc nhầm là ngoặc). `_stable` chưa thấy ngoặc xanh thì xoá lịch sử khung + chờ tiếp (không tính khung đó là đứng yên); hạn đợi đứng yên `stable_timeout_s` chỉ bắt đầu tính từ lúc ngoặc xanh hiện. Chờ quá `marks_wait_s` (6s; sau 2 lượt liên tiếp phải chạm xe thì chỉ chờ 1.5s) -> `marks_missing`; `run()` chạm xe 1 lần cho game vẽ ngoặc rồi chờ lại; vẫn không có `nomark_limit` (3) lần liên tiếp thì DỪNG + lưu ảnh `nomarks_*`. Chỉ thấy ngoặc ĐỎ (mọi nước đều bị chiếu) thì sau hạn chờ vẫn tính. Cổng này đặt TRƯỚC `_ok/_fail/_verify` nên khung hoạt ảnh không còn gây báo "dự đoán LỆCH" sai.
- (2) `stop_on_unread` (mặc định true): màn đã ổn định mà `st.low_conf` còn quân (không nhận ra loại) -> log cảnh báo + DỪNG (`_Stop`, bước trả False). Hết `lost_limit` lần mà thấy quân trên bàn nhưng không xác định được xe ta -> cũng dừng + lưu ảnh (không còn coi là "ván xong"); không thấy bàn nào thì vẫn coi là ván xong như cũ. `_save_unread` luôn lưu (kể cả `save_shots` false): `debug_xiangqi/<giả lập>/unread_raw_*.png` (ảnh GỐC để cắt mẫu) + `unread_*.jpg` (ảnh vẽ, quân không đọc được có vòng VÀNG; `_save_step` thêm tham số `force`, vòng vàng cũng hiện ở ảnh step_/miss_). Ảnh `unread_*`/`nomarks_*` KHÔNG bị `_prune_shots` xoá.
- Field mới của bước: `require_marks` (true), `marks_wait_s` (6.0), `nomark_limit` (3), `stop_on_unread` (true); docstring mục 2a2 + mục 3 cập nhật. TEST (`test: true`) không áp cổng/dừng (chỉ chụp 1 lần). Đặt `require_marks: false` / `stop_on_unread: false` để về hành vi cũ. Không đổi tên biến/hàm có sẵn.
- Test: py_compile; ADB giả (monkeypatch find_grid/read_board/marks_ready): (A) ngoặc xanh hiện ở khung 9 -> chạm đầu tiên ở khung 11, không chạm xe để vẽ ngoặc; (B) có quân không đọc được -> dừng, không chạm, lưu unread_raw + unread jpg; (C) không bao giờ có ngoặc -> chạm xe 3 lần rồi dừng, lưu 3 cặp nomarks_*; (D) stop_on_unread false -> vẫn đi nước như cũ; `git apply --check` trên repo mới clone + so file. CHƯA chạy LDPlayer thật; chưa có ảnh thật để kiểm `marks_ready` (ngưỡng ngoặc dùng lại `GREEN_MIN` của `overlay_states`).
- Lưu ý: engine (`logic_engine.py`) bỏ qua giá trị trả về của bot nên sau khi bot dừng, kịch bản vẫn chạy tiếp bước kế; muốn dừng cả kịch bản cần sửa thêm ở đó (chưa làm vì chưa được yêu cầu). Quân KHAY (`read_tray`) đọc không ra vẫn là 'u' như cũ, không làm bot dừng.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #10) - ẢNH DỰ ĐOÁN: CHỮ + CHẤM XANH Ở RÌA TRÊN-TRÁI (sửa `xiangqi_bot.py` `_save_step`; patch `xiangqi_debug_marks.patch`, áp SAU `xiangqi_rook_id.patch` - Sửa #9)
- Chữ loại quân (p/a/r/X...) nay viết ở rìa trên-trái vòng tròn (cỡ chữ 0.6) và chấm ngoặc xanh/đỏ của game vẽ ở rìa trên-trái ô (bán kính 5), không còn đè lên chữ Hán trên quân -> ảnh `step_*.jpg` dùng cắt ảnh mẫu được (vòng tròn quân vẫn vẽ). Test: py_compile + `_save_step` trên ảnh thật, xem lại ảnh. Ảnh gốc `raw_*.png` vẫn chỉ lưu khi có quân đọc không chắc.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #9) - BOT NHẬN NHẦM QUÂN ĐỊCH CẠNH XE LÀ XE TA (sửa `xiangqi_bot.py`; patch `xiangqi_rook_id.patch`, áp SAU `xiangqi_options.patch` - Sửa #8)
- LỖI (ảnh step_0139_*): xe ta thật ở (1,6) (game vẽ ngoặc xanh cả hàng 1 + ô (0,6), (2,6)), nhưng bot coi quân địch ở (0,6) (tướng) là xe -> nước "(0,6)->(0,0)" tính từ vị trí SAI (xe thật không tới được ô đó), bấm lung tung, không chấm ô nguy hiểm đúng. Nguyên nhân: `read_board` chọn xe = đĩa có NHIỀU điểm đỏ nhất; hình ma/hào quang ĐỎ của xe tràn lên đĩa quân địch ngay trên nó, trong khi chữ xe bị tia sáng chọn làm nhạt -> địch ăn điểm đỏ hơn.
- SỬA: hàm mới `pick_rook` (read_board gọi): (1) ảnh mẫu XE TA nếu có; (2) ứng viên chữ đỏ; (3) NGOẶC game phải xếp thành chữ thập quanh xe (điểm = số ô ngoặc cùng hàng/cột - số ô lệch, hơn ứng viên theo màu >= 3 thì đổi sang ô theo ngoặc); (4) `XiangqiBot.rook_hint` = (ô cũ, ô đích) của nước vừa đi (xe chỉ di chuyển bằng nước của mình); (5) còn nhiều ứng viên: điểm đỏ - 2 x xanh. `BoardState.rook_why` ghi cách chọn (img/red/marks/hint).
- ẢNH MẪU XE TA: `templates/xiangqi/ta_1.png` (hoặc xe_ta_N, xe_do_N, minh_N, x_N) - loại 'X'; `xe_1.png` vẫn là xe ĐỊCH. `classify_by_images` không xét mẫu 'X' cho quân địch (tách `_image_scores`, `rook_image_score`). HUONG_DAN.txt + docstring mục 6 cập nhật.
- Test: py_compile; 3 ảnh step_0139 (lưới đúng, hàng 0 ở y~331): trước sửa chọn (0,6), sau sửa chọn (1,6) (lý do 'marks'), ảnh thứ 3 (xe thật ở (0,6)) vẫn (0,6); tên file mẫu (ta_1, xe_ta_2, xe_do_1, minh_3, x_1 -> X; xe_1 -> r); rook_image_score trên mẫu cắt từ ảnh. CHƯA chạy LDPlayer thật. Ảnh test là ảnh DEBUG đã vẽ chồng nên điểm chỉ mang tính tham khảo.

# AI Progress

## Đợt mới (2026-11-16, Sửa Cờ Tướng #8) - XÁC NHẬN HIỆU ỨNG NỔ + TUỲ CHỌN LƯU ẢNH DỰ ĐOÁN + THỜI GIAN GIỚI HẠN (sửa `xiangqi_bot.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`; patch `xiangqi_options.patch`, áp SAU `xiangqi_depth_skewer_blast.patch` - Sửa #7, trên repo đã có chỉnh tay của người dùng)

- KIỂM TRA HIỆU ỨNG NỔ bằng ảnh debug người dùng gửi (debug_xiangqi_1.rar, step_0048..0053_171xxx): L49 xe ăn tướng (1,3)->(3,3); L50 (3,3)->(5,3) ăn pháo - sang L51 mọi quân ở HÀNG 5 và CỘT 3 biến mất hết, quân ngoài hai đường đó vẫn còn. Đúng với `_rank_blast`: chọn ô đích có tổng giá trị quân cùng hàng+cột lớn nhất (quân ở chính ô đích cũng bị tính), an toàn tính sau khi nổ (quân sắp bị nổ không còn ăn được xe; quân nằm ngoài hàng/cột vẫn ăn được xe nên vẫn bị coi nguy hiểm). Cờ nổ chỉ dùng 1 nước (L51 trở lại bình thường). Không phải sửa luật.
- THÊM tuỳ chọn ở GUI cho bước auto_xiangqi (lúc tạo bước qua menu chuột trái: hỏi Độ sâu -> Thời gian giới hạn -> Lưu ảnh dự đoán; sau đó đổi bằng chuột phải vào bước): `search_time_s` (giây/nước, 0 = không giới hạn; `_ask_xiangqi_time`, `_set_auto_xiangqi_time`), `save_shots` (bật/tắt lưu ảnh step_/miss_/raw_ vào debug_xiangqi/; `_toggle_auto_xiangqi_shots`). Ghi chú/dòng bước hiện "(sâu N, Xs)" và "(không lưu ảnh)".
- SỬA: mặc định `search_time_s` ở `XiangqiBot.__init__` và `run_auto_xiangqi_step` còn 0.5 nên đè mất giá trị `Config.search_time_s = 3` người dùng đã sửa tay -> đổi cả hai về 3.0. Xoá dòng trùng `king_blast` trong `Config`. Giữ nguyên các `value` người dùng đã chỉnh (p10 a10 b18 n25 c25 r36 k100 u5).
- Test: py_compile; chạy `run_auto_xiangqi_step` ADB giả với (search_time_s 0, save_shots false -> không tạo file) và (3.0, true -> có ảnh). CHƯA chạy LDPlayer thật.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #6) - LOG "nhận quân bằng ẢNH mẫu 0, mẫu cũ 0, không nhận ra 0" LUÔN BẰNG 0 (chỉ sửa `xiangqi_bot.py`; áp SAU `xiangqi_edge_fix.patch` - Sửa #5)

Người dùng thấy log lượt 72 ghi 0/0/0 dù bàn có 22 quân, hỏi có phải không nhận được bằng ảnh.
- NGUYÊN NHÂN: chỉ là LOG sai, không phải nhận diện hỏng. `_stable()` gộp nhiều khung bằng bầu chọn rồi dựng `BoardState` mới nhưng QUÊN truyền `src` (nguồn nhận diện từng quân) nên log đếm trên dict rỗng -> luôn 0.
- SỬA: `BoardState(..., src=st.src)` trong `_stable`; dòng log thêm thành phần loại quân đang đọc, vd `| loại: a:4 b:1 n:1 p:5 u:1` (X xe ta không tính) để thấy ngay quân nào còn là 'u'.
- Test: py_compile; chạy `_stable()` thật (ADB giả trả ảnh xq_160847.png + bộ ảnh mẫu người dùng): 11 quân nhận bằng ảnh, 0 mẫu cũ, 1 không nhận ra (quân phát sáng), loại p:5 a:4 b:1 n:1 u:1 - đúng với bàn. Không đổi hành vi chọn nước.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #5) - QUÂN Ở RÌA (CỘT 0 / CỘT CUỐI) KHÔNG ĐƯỢC NHẬN BẰNG ẢNH MẪU (chỉ sửa `xiangqi_bot.py`; áp SAU `xiangqi_imgtpl.patch` - Sửa #4)

Người dùng gửi thư mục `templates/xiangqi/` (13 ảnh tự cắt + xq_kinds.json) và báo quân ngoài rìa hay đọc sai.
- NGUYÊN NHÂN: `classify_by_images` lấy cửa sổ so khớp rộng 1.6 bước quanh tâm đĩa; quân ở cột 0 (x~56) và cột 7 (x~665) làm cửa sổ tràn ra ngoài ảnh nên hàm `return None` -> quân rìa KHÔNG BAO GIỜ được nhận bằng ảnh, chỉ còn mẫu mặt nạ cũ (yếu) -> đọc thành 'u'/sai (vd mã (7,0), tượng (5,7), sĩ (2,0)/(6,7)/(8,7), tốt (1,7)).
- SỬA: cắt phần cửa sổ nằm trong ảnh rồi `cv2.copyMakeBorder(..., BORDER_REPLICATE)` đệm phần thiếu (chỉ bỏ khi phần trong ảnh < nửa cửa sổ). Không đổi tên hàm/tham số.
- Test với bộ ảnh mẫu của người dùng trên 3 ảnh debug: trước sửa mọi quân cột 0/7 cho `img -> None`; sau sửa: (7,0) mã 0.87, (6,7) sĩ 0.91, (8,7) sĩ 0.87, (5,7) tượng 0.84, (2,0) sĩ 0.96, (1,7) tốt 0.84 - đều đúng loại, hơn loại thứ 2 xa. Quân ở giữa không đổi. CHƯA chạy LDPlayer thật.
- Ghi chú: ảnh mẫu người dùng cắt là chữ sát (20-45 px) không phải cả đĩa - vẫn khớp tốt nhờ nhiều tỉ lệ + mặt nạ tròn. Quân vừa hiện (đĩa phát sáng, vd (7,6)) điểm thấp hơn (k 0.67 < 0.72) -> rơi về cách cũ/'u'; nên thêm 1-2 ảnh mẫu của quân đang phát sáng nếu hay gặp.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #4) - NHẬN QUÂN BẰNG ẢNH TỰ CẮT TAY Trong `templates/xiangqi/` (chỉ sửa `xiangqi_bot.py`; áp SAU `xiangqi_recog_fix.patch` - Sửa #3)

Người dùng: muốn tự cắt ảnh quân cờ, bỏ vào 1 thư mục (cùng file json), bot đọc ảnh trong đó; không nhận được bằng ảnh thì dùng cách cũ.
- THƯ MỤC: `templates/xiangqi/` (hằng `TEMPLATE_DIR`, tự tạo khi `XiangqiBot.run`, có `HUONG_DAN.txt`). `xq_kinds.json` giờ nằm ở đây (`TEMPLATE_FILE` đổi đường dẫn; `add_template`/CLI ghi vào đây). File cũ `templates/xq_kinds.json` (`LEGACY_TEMPLATE_FILE`) vẫn được ĐỌC nếu có, nên không mất mẫu cũ. `load_templates` giờ tự nạp lại khi file json đổi.
- TÊN ẢNH: `<loại>_<số>.png|jpg|bmp`, loại = r c n p b a k hoặc xe phao ma tot tuong(=tượng 象 = b) si vua(=tướng 将 = k) (`_KIND_ALIASES`, `_kind_from_filename`); tên lạ bị bỏ qua. Thêm/sửa/xoá ảnh KHÔNG cần khởi động lại (`load_image_templates` so chữ ký thư mục).
- THUẬT TOÁN (`classify_by_images`, `classify_piece`): `cv2.matchTemplate` TM_CCOEFF_NORMED trên ảnh xám, vùng quanh tâm đĩa, 3 tỉ lệ (0.9/1.0/1.1 x pitch/`IMG_REF_PITCH` 86.7), mặt nạ tròn bỏ nền gỗ (lỗi mặt nạ thì thử không mặt nạ). Nhận khi điểm >= `img_match` (field mới của bước, mặc định `IMG_MATCH_THR` 0.72) VÀ hơn loại thứ 2 >= `IMG_MARGIN` 0.04. THỨ TỰ: ảnh (src `img`) -> mẫu mặt nạ/json cũ với `min_match` (src `mask`) -> quân lạ 'u' (src `none`). `BoardState.src` ghi nguồn từng quân; log mỗi lượt "nhận quân bằng ẢNH mẫu X, mẫu cũ Y, không nhận ra Z". `read_board`/`read_tray` có thêm tham số `img_match` (có mặc định, các nơi gọi cũ không đổi).
- Test: py_compile; cắt 4 ảnh (b, tot, si, ma) từ ảnh debug L29 rồi `read_board`: tượng/tốt/sĩ/mã khác nhau được nhận `img` đúng loại (kể cả quân KHÁC ô cắt: (3,5),(6,4) -> a, (3,3),(4,4) -> p); quân bị vòng/mũi tên vẽ chồng ((0,1),(5,7)) không khớp -> rơi về cách cũ/'u'; thêm ảnh giữa chừng tự nạp lại; xoá thư mục -> chạy cách cũ. Ảnh test là ảnh DEBUG nên điểm chưa đại diện - nên cắt từ ảnh GỐC. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #3) - XE ĂN SĨ Ở (0,1) RỒI BỊ TƯỢNG (2,3) ĂN: NHẬN DIỆN SAI QUÂN (chỉ sửa `xiangqi_bot.py`; áp SAU patch `xiangqi_cap_fix.patch` - Sửa Cờ Tướng #2)

Người dùng gửi ảnh debug `L29 (0,4)->(0,1) an a`: xe ăn sĩ ở (0,1), tượng (2,3) ăn chéo 2 ô (mắt (1,2) trống) -> thua.
- NGUYÊN NHÂN: luật tượng (`attacks('b')`) đúng, nhưng bot đọc tượng (2,3) (và (5,7)) thành TỐT 'p' (điểm khớp 0.62-0.65 >= ngưỡng 0.55; mẫu dựng sẵn chỉ có 4 mẫu tốt thật, các loại khác lấy từ ảnh Hình Tượng nên yếu). Tốt chỉ ăn 1 ô liền kề nên (0,1) bị coi an toàn. Ngoặc xanh của game ở ô có quân không giúp được (xem Đợt #2).
- SỬA: (1) `min_match` mặc định 0.55 -> 0.68 (`read_board`, `read_tray`, `XiangqiBot.__init__`, `run_auto_xiangqi_step`; field của bước nếu đã đặt riêng thì giữ nguyên - nên xoá field `min_match` cũ trong bước nếu có): quân nào điểm < 0.68 coi là quân LẠ 'u'. Tốt thật điểm 0.76-0.92 vẫn nhận được. (2) quân lạ 'u' trong `attacks` giờ giả định xấu nhất của các quân đi NGẮN: 1 ô thẳng (tốt/tướng), 1 chéo (sĩ), 2 chéo có chặn mắt (tượng), chữ L có chặn chân (mã); không tính đường dài xe/pháo (sẽ coi cả bàn nguy hiểm). (3) `_save_step`: khi có quân đọc không chắc thì lưu thêm ảnh GỐC `debug_xiangqi/raw_NNNN_*.png` (ảnh step_*.jpg đã bị vẽ vòng tròn/chữ nên làm hỏng chữ, không dùng cắt mẫu được); `_prune_shots` dọn cả raw_*.
- Test: py_compile; `python xiangqi_bot.py anh.png` trên ảnh L29: trước sửa chọn ((0,1),'u') điểm 98.5, sau sửa (0,1) bị loại (nguy hiểm, nguồn model), chọn (0,7); ảnh L21 vẫn không chọn (1,3). Cả 2 ảnh là ảnh DEBUG đã vẽ chồng nên hầu hết quân bị đọc 'u' - đây là ảnh xấu cho nhận diện; chưa chạy trên ảnh GỐC/LDPlayer thật.
- VIỆC NÊN LÀM: thêm mẫu chữ thật từ ảnh GỐC (chụp màn hình LDPlayer hoặc `raw_*.png`): `python xiangqi_bot.py anh.png <hàng> <cột> <loại: r c n p b a k>` cho tượng (b), sĩ (a), mã (n), pháo (c), xe (r), tướng (k) - cần vài mẫu mỗi loại. Có mẫu tốt thì quân đọc chắc hơn, bot đỡ né thừa.

## Đợt mới (2026-11-16, Sửa Cờ Tướng #2) - BOT XE ĂN SĨ Ở (1,3) RỒI BỊ TỐT (2,3) Ở DƯỚI ĂN LẠI (chỉ sửa `xiangqi_bot.py`; áp lên origin/main cda3ad9 đã có luật Tốt 4 hướng + tìm sâu)

Người dùng gửi ảnh debug `L21 (1,2)->(1,3) an a`: xe ăn sĩ ở (hàng 1, cột 3), tốt ngay bên dưới (2,3) ăn lại xe.
- NGUYÊN NHÂN: luật Tốt 4 hướng trong `attacks` đã ĐÚNG (tốt (2,3) ăn được (1,3)), nhưng `rank_moves` cho ngoặc XANH của game ưu tiên hơn mô hình luật (`danger=False, src="game"`), nên mô hình không bao giờ được hỏi. Game vẫn vẽ xanh ở ô có quân (chỉ báo 'đi tới được') và cả ô sát tốt, nên xanh KHÔNG đảm bảo an toàn.
- CÁCH SỬA (`rank_moves`): nguy hiểm = ngoặc ĐỎ của game HOẶC mô hình luật báo bị ăn (`is_attacked`). Ngoặc xanh chỉ được tin (nguồn `game`) khi ô TRỐNG và mô hình cũng thấy an toàn; còn lại dùng mô hình (nguồn `model`). Tên hàm/biến/field không đổi. Hệ quả: bot né mọi ô sát tốt (kể cả khi game vẽ xanh) - cố ý, ưu tiên sống.
- Test: py_compile; `python xiangqi_bot.py anh.png` trên ảnh người dùng: trước sửa chọn ((1,3),'u') điểm 68.3, sau sửa (1,3) bị loại và chọn (1,1). Ảnh này là ảnh DEBUG có vẽ vòng tròn nên loại quân/ngoặc đọc từ nó không chuẩn. Bộ đếm lệch game-vs-mô hình (`self.mis`) chỉ còn đếm ô nguồn `game`, nên ô xanh bị mô hình bác không còn tính vào đó. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-11-16, Không Tự Login #1) - NÚT "⏭ Không Tự Login (lượt này)" Ở HÀNG CUỐI '🔀 Chọn Hành Động Để Chạy' (sửa `dashboard_tasks.py`, `dashboard_accounts.py`, `dashboard_run.py`, `dashboard.py`; áp SAU patch Sửa Gõ Chữ #1 vốn chỉ đụng `adb_helper.py`)

Người dùng: ở chỗ chọn hành động để chạy thêm 1 nút dòng cuối: không chạy auto login, chỉ áp dụng cho lượt đó, không ghi nhớ.
- GIAO DIỆN (`dashboard_tasks.py::_open_task_picker`): nút bật/tắt "⏭ Không Tự Login (lượt này): tắt/BẬT" (xám -> cam) đặt ở hàng nút cuối (▶ Chạy, Bỏ Chọn Tất Cả, **nút mới**, Đóng). Trạng thái là dict cục bộ `no_login` của cửa sổ -> mỗi lần mở lại luôn 'tắt', KHÔNG ghi `dashboard_settings.json`, KHÔNG đổi ô '🔐 Tự Login'. `_on_confirm` truyền `no_login=no_login["on"]` vào `_launch_picker_run`.
- LUỒNG CHẠY: `_launch_picker_run(items, emulators, assignment, no_login=False)` (tham số mới có mặc định nên các nơi gọi cũ không đổi): `no_login=True` thì thêm index các giả lập ĐANG RẢNH vào tập mới `self._no_login_emus` (khởi tạo ở `dashboard.py`), nhánh "chỉ Hoạt Động thường" không tạo `login_entry` nữa. Giả lập đang BẬN không bị đánh dấu (tránh tắt Tự Login của phiên khác đang chạy trên nó, vd Hẹn Giờ) - job xếp hàng chờ của chúng theo ô Tự Login bình thường, có log cảnh báo.
- HÀM MỚI `RunMixin._auto_login_enabled(emulator=None)` (`dashboard_run.py`) = ô Tự Login bật VÀ giả lập không nằm trong `_no_login_emus` (nhận đối tượng giả lập hoặc index). Thay cho đọc thẳng `auto_login_var.get()` ở các chỗ trong luồng chạy có sẵn giả lập: `_wait_after_boot_for_autologin`, `_autologin_after_boot`, `_autologin_before_step` (bước hệ thống Bật giả lập/Đăng Xuất/Đăng Nhập trong Nhóm), tự đăng nhập lại sau khi cứu giả lập treo trong `_exec_entry`, và `_worker_run_emulator_with_accounts` (dashboard_accounts.py). CỐ Ý KHÔNG đổi: các chỗ đọc ô Tự Login ngoài luồng picker (Hẹn Giờ `dashboard_schedule.py`, tự đăng nhập sau khi bấm bật giả lập `dashboard_emulators.py`, nút CHẠY ở thanh chính `dashboard_run.py::_run_clicked`).
- DỌN CỜ: `_on_emulator_thread_done(index)` -> `_no_login_emus.discard(index)`; `_on_finish_all` -> `.clear()` (chốt an toàn). Nên lượt sau trên cùng giả lập luôn về hành vi bình thường.
- GIỚI HẠN đã biết: (1) bật nút mà giả lập đang bận thì lượt xếp hàng chờ của giả lập đó KHÔNG được áp 'Không Tự Login' (cờ không đi theo job trong hàng chờ). (2) Nhánh xoay vòng tài khoản vẫn chạy `account_login`/`account_logout` như thường - nút chỉ tắt 'auto_login'.
- Test: py_compile 4 file; trích đúng `_auto_login_enabled` + `_launch_picker_run` từ file thật bằng `ast`, chạy với `self` giả: bảng 2x2x3 (ô Tự Login x trong tập x kiểu tham số obj/index/None), mặc định vẫn có login_entry, `no_login=True` -> login_entry=None + chỉ đánh dấu giả lập rảnh + ô Tự Login không đổi, giả lập bận không đánh dấu + có cảnh báo, nhánh xoay vòng TK vẫn đánh dấu - 22 ca đều đúng. CHƯA chạy GUI Tk thật (sandbox không có tkinter) nên nút mới chưa được xem tận mắt (vị trí/màu/chữ khi bật) và chưa chạy LDPlayer thật - cần bạn mở '🔀 Chọn Hành Động Để Chạy' thử.

## Đợt mới (2026-11-16, Sửa Gõ Chữ #1) - GÕ MẬT KHẨU CÓ KÝ TỰ ĐẶC BIỆT (`&`, `;`, `|`, `$`...) BỊ SAI: `&` THÀNH `\` (chỉ sửa `adb_helper.py::input_text`)

Người dùng: đăng nhập tài khoản gõ sai, ký tự `&` biến thành `\`.
- NGUYÊN NHÂN: nhánh gõ ASCII của `ADBHelper.input_text` escape bằng vòng `for ch in ['&','<','>','|',';','(',')','"',"'",'$','`','\\']: escaped = escaped.replace(ch, "\\" + ch)`. Dấu `\\` nằm CUỐI danh sách nên lượt cuối nhân đôi luôn các `\` vừa chèn ở các lượt trước: `&` -> `\&` -> `\\&`. `adb shell` đưa chuỗi qua `sh -c` trên máy ảo, `\\&` = 1 dấu `\` chữ + `&` TRẦN (toán tử chạy nền), nên lệnh `input text` chỉ nhận phần trước `&` kèm 1 dấu `\` (mật khẩu `abc&def` -> gõ ra `abc\`), phần sau chạy thành lệnh khác. Mọi ký tự trong danh sách (`; | $ ( ) < > " ' \``) đều hỏng cùng kiểu (vd `$HOME` bị khai triển thành đường dẫn). Chữ chỉ gồm chữ + số không bị ảnh hưởng nên bấy lâu không lộ.
- CÁCH SỬA: escape MỘT LƯỢT bằng `re.sub(r'([&<>|;()"\'$`\\*?\[\]{}~#!])', r'\\\1', escaped)` (backslash được escape cùng lượt với các ký tự khác, không bị nhân đôi). Thêm `* ? [ ] { } ~ # !` vào tập escape để mật khẩu có các ký tự này cũng không bị sh khai triển (glob/`~`/`#`). Khoảng trắng vẫn đổi thành `%s` như cũ. Tên hàm/tham số không đổi; nhánh ADBKeyboard (chữ có dấu) không đổi.
- Test: py_compile; trích đúng hàm `input_text` trong file bằng `ast`, chạy với `self` giả, đưa đối số qua `sh -c` thật (thư mục có sẵn file `abXd`, `file1`, `file2` để bắt lỗi glob) và so với chuỗi gốc: 114 chuỗi (mọi ký tự ASCII in được + các mật khẩu mẫu) đều khớp. Chạy cùng bài test lên bản CŨ thì báo SAI đúng như triệu chứng (`abc&def` -> `abc\`), nên bài test có bắt được lỗi. CHƯA chạy LDPlayer thật (sandbox không có), cần bạn thử đăng nhập tài khoản có mật khẩu chứa `&`.
- LƯU Ý: `input text` của Android tự đổi `%s` thành khoảng trắng nên mật khẩu chứa đúng chuỗi `%s` vẫn sẽ bị gõ thành khoảng trắng (giới hạn của Android, chưa xử lý).

## Đợt mới (2026-11-09, Xác Nhận Hoàn Thành #2) - BƯỚC `verify_done` "🏁 Xác Nhận Hoàn Thành": CHỌN NHIỀU ẢNH, 1 BƯỚC TỰ GÁN `ket_qua` (thay cho cách thủ công wait_image + SET_VAR nhiều bước)

Người dùng: cách #1 (wait_image + SET_VAR 1/0 + skip_to_label) quá nhiều bước, muốn 1 bước hành động chọn nhiều ảnh, thấy/không thấy thì tự gán kết quả.
- ENGINE (`logic_engine.py`): action mới `verify_done` (cạnh `multi_image`). Nạp `templates` -> `_poll_any_template` (dùng chung với multi_image: timeout/conf/region/scan_interval/match_mode/template_modes/turbo) -> thấy BẤT KỲ ảnh nào: `variables["ket_qua"]=1`; không thấy: `=0`. KHÔNG click, KHÔNG dừng kịch bản. Không có ảnh/thiếu file ảnh -> `=0` + cảnh báo. Đang bị Dừng thì KHÔNG ghi 0 (tránh kết quả sai). Nhiều bước verify_done trong 1 kịch bản: bước chạy SAU CÙNG quyết định. Hằng `LogicEngine.RESULT_VAR="ket_qua"`; `dashboard_run.RunMixin.RESULT_VAR` nay trỏ tới nó (1 nơi định nghĩa).
- GIAO DIỆN Studio: nút `🏁 Xác Nhận Hoàn Thành` (gui_ui_build.py, cạnh Quét Đa Ảnh) -> `add_verify_done_step` (gui_manual_steps.py) mở hộp chọn nhiều ảnh, tạo bước {action:verify_done, templates, timeout 8, conf 0.80, scan_interval, delay 0.1}. Dòng trên danh sách: `🏁 Xác nhận hoàn thành: thấy 1 trong N ảnh → ket_qua=1, không thấy → 0` (⚠️ CHƯA CHỌN ẢNH nếu rỗng) (gui_steplist_ops.py). Menu chuột phải tái dùng khối ảnh sẵn có: Sửa Độ Khớp/Timeout/Tốc Độ Quét/Vùng Quét/Kiểu Quét/Siêu Tốc/Quản lý ảnh trong nhóm (KHÔNG có click/on_fail/đếm ảnh vì không áp dụng). Cũng thêm vào: sửa hàng loạt (`_BULK_*` gui_step_edit.py), nút "áp dụng cho tất cả bước ảnh", nhãn comment sau khi quản lý ảnh, vẽ vùng quét lên Preview (gui_inspector.py).
- Phần đọc kết quả ở Dashboard giữ nguyên như đợt #1 (`_result_verdict` trong `_exec_entry`): 1 = "(đã xác nhận)", 0 = "chưa xác nhận được" (trạng thái lỗi, không `mark_done`, Telegram `task_error`), không có biến = như cũ.
- Script validator / đóng gói / thay ảnh hàng loạt vốn đọc field `templates` theo khoá chứ không theo action nên tự nhận bước mới, không cần sửa.
- Test: py_compile 7 file; test engine bằng ADB giả 7 ca (thấy 1 trong 2 ảnh=1 / không thấy=0 / file thiếu=0 / không ảnh=0 / 2 bước fail-rồi-pass=1 / pass-rồi-fail=0 / bấm Dừng không ghi 0) đều đúng. CHƯA chạy GUI Tk thật (sandbox không có tkinter) nên menu/nút/dòng danh sách mới chưa được xem tận mắt - cần bạn mở Studio thử.

## Đợt mới (2026-11-09, Phân Loại Lỗi Khởi Động #1) - `wait_until_ready` CHIA 3 GIAI ĐOẠN, TỰ CỨU TỪNG GIAI ĐOẠN KẸT, BÁO ĐÚNG CHỖ KẸT (sửa `emulator_manager.py` + `dashboard_emulators.py`)

Người dùng: chưa biết giả lập bị TREO/ĐỨNG lúc khởi động hay lỗi khởi động, chỉ thấy "không gửi được adb". Trước đây `wait_until_ready` gộp 3 điều kiện vào 1 vòng chờ, hết giờ chỉ trả `None` + câu chung "khởi động quá lâu".
- 3 GIAI ĐOẠN (kiểm tra theo thứ tự mỗi vòng): `process` (tiến trình LDPlayer chạy) -> `adb` (có trong `adb devices`) -> `boot` (`sys.boot_completed`==1). Giai đoạn đang kẹt ghi vào `self.last_boot_stage[index]` = {stage, restarts, relaunched, elapsed}; `boot_stage_text(index)` trả mô tả tiếng Việt để báo lỗi. Chữ ở `BOOT_STAGE_TEXT`.
- `wait_until_ready(..., on_stage=None, should_stop=None, auto_recover=False)`: `on_stage(level,msg)` nhận log đổi giai đoạn + nhắc mỗi `BOOT_REPORT_EVERY`=15s + log các bước tự cứu; `should_stop()` True -> thoát sớm (giai đoạn `stopped`, trước đây bấm Dừng KHÔNG ngắt được lúc chờ boot); `auto_recover=False` mặc định = hành vi cũ nên các nơi gọi khác không đổi.
- TỰ CỨU (chỉ khi `auto_recover=True`): `process` quá `BOOT_PROC_GRACE`=30s -> gửi lại `launch` 1 lần; `adb` quá `BOOT_ADB_GRACE`=60s -> `adb start-server` 1 lần (CỐ Ý không `kill-server` vì ngắt cả các giả lập khác); `boot` quá `BOOT_BOOT_GRACE`=100s -> `quit_and_wait_stopped` rồi `launch` lại, tối đa `BOOT_MAX_RESTARTS`=1 lần và tính lại đồng hồ timeout (nên xấu nhất chờ ~2x timeout).
- `launch()`: trả `(False, "ldconsole trả mã N: ...")` khi mã trả về khác 0 KÈM nội dung stderr (mã khác 0 mà stderr rỗng vẫn coi là gửi được, tránh báo sai).
- Nơi dùng: `ensure_running` (Hẹn Giờ/Xoay Vòng...) và `_worker_wait_boot_then_autologin` (nút khởi động giả lập) bật `auto_recover=True` + `on_stage` ra log Dashboard. Khi bỏ cuộc: log lỗi nêu giai đoạn kẹt; worker còn gửi Telegram `task_error` (key `boot:<index>`); bấm Dừng thì log "đã dừng chờ" chứ không báo lỗi.
- CHƯA làm: giai đoạn 4 "game đã lên chưa" (cần biết tên gói game / ảnh nhận diện); `dashboard_ld_setup.py` còn gọi `launch` riêng, chưa dùng chung.
- Test: py_compile; test `wait_until_ready` bằng manager giả (ngưỡng thu nhỏ) 7 ca: sẵn sàng nhanh / kẹt process (gửi lại launch đúng 1 lần) / không auto_recover (không gọi gì) / kẹt adb / kẹt boot rồi bật lại được / kẹt boot mãi (chỉ restart 1 lần) / bấm Dừng - đều đúng. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-11-08, Xác Nhận Hoàn Thành #1) - HOẠT ĐỘNG TỰ BÁO KẾT QUẢ BẰNG BIẾN `ket_qua`: CHẠY HẾT NHƯNG KHÔNG THẤY DẤU HIỆU XONG THÌ KHÔNG TÍNH "HOÀN THÀNH" (chỉ sửa `dashboard_run.py`)

Người dùng: chương trình mới chỉ GỬI thao tác chứ chưa biết hoạt động đã xong thật chưa (vd nhận thưởng xong). Chọn làm phần "xác nhận hoàn thành" trước (phần phân loại lỗi/treo lúc KHỞI ĐỘNG giả lập làm sau).
- NGUYÊN NHÂN: `_exec_entry` ghi "Hoàn thành" + `run_state.mark_done` + Telegram "✅" ngay khi `execute_steps` chạy hết không ngoại lệ/không treo/không bị dừng; `wait_image` mặc định `on_fail="continue"` chỉ cảnh báo rồi chạy tiếp, nên "xong" = "đã bấm hết các bước".
- CÁCH LÀM (không đổi engine/kịch bản cũ): kịch bản tự báo kết quả bằng biến `ket_qua` (`RunMixin.RESULT_VAR`) đặt bằng bước SET_VAR sẵn có. Cuối kịch bản: `wait_image` ảnh xác nhận (popup "Nhận thành công", nút Nhận đã xám, ...) -> thấy thì SET_VAR `ket_qua`=1; không thấy (`on_fail=skip_to_label`) -> SET_VAR `ket_qua`=0. Số khác 0 / "1"/"ok" = xác nhận; 0 / "" / "false" / "fail" / "lỗi"... = không xác nhận.
- `_result_verdict(engine)` (classmethod mới, `dashboard_run.py`): None = kịch bản KHÔNG đặt `ket_qua` -> chạy y như cũ (chạy hết = hoàn thành); True / False như trên; không bao giờ ném lỗi. `_exec_entry` đọc ngay sau khi hết vòng chạy (sau kiểm treo/dừng tay): False -> `_bump_task_progress(error)` + `_note_task_activity(error, "chưa xác nhận được hoàn thành")` (hiện ở khung ⚠ Lỗi/Chưa Xong), KHÔNG `mark_done`, ghi báo cáo phiên status `error` + ghi chú, Telegram `task_error` (kèm ảnh nếu bật) rồi trả `False`; True -> như cũ + log/báo cáo thêm "(đã xác nhận)". Tái dùng trạng thái `error` sẵn có nên không phải sửa `dashboard_progress.py`/`session_report.py`/`notifier.py`.
- LƯU Ý: `reset_variables()` chạy đầu mỗi vòng nên `ket_qua` không dính từ lần chạy trước; trả `False` cũng áp cho cả `auto_login` nếu kịch bản đó đặt `ket_qua`=0 (= "chưa vào được game", đúng ý nghĩa). Chưa làm: tự chạy lại hoạt động 1 lần khi chưa xác nhận.
- Test: py_compile; test hàm `_result_verdict` bằng engine giả với 11 giá trị (không có biến/1/0/0.0/"0"/"1"/""/"Lỗi"/"ok"/True/False) đều đúng. CHƯA chạy Dashboard/LDPlayer thật (sandbox không có Tk/LDPlayer).

## Đợt mới (2026-10-30, Xem Quảng Cáo #7) - `auto_ads`: CHẠM TÌM NÚT X QUÁ NHANH, VÀO-RA CH PLAY LIÊN TỤC -> GIÃN NHỊP + ĐỢI 20s SAU KHI BỊ ĐẨY RA (sửa `ads_bot.py`)

Người dùng: chạm để tìm nút close nhanh quá, nó thoát ra vào lại liên tục; nếu chạm mà bị out ra cửa hàng phải BACK lại thì đợi 20s mới ấn tiếp.
- Field mới `reveal_redirect_wait_s` (20.0): khi `_play_ad` phát hiện QC nhảy sang CH Play/web (`_is_redirect`) và bấm BACK, đặt `no_reveal_until = lúc BACK + 20s`; điều kiện chạm hiện nút X (`_reveal_close`) thêm `now >= no_reveal_until`.
- `reveal_every_s` mặc định 4s -> 8s (giãn nhịp chạm giữa các lần).
- `rbacks` (đếm BACK vì redirect) giờ đếm LIÊN TIẾP: về lại QC thì reset 0, tránh cứ 4 lần BACK rời rạc là mở lại game oan.
- Test selftest 3m: FakeAdb `touch_redirect` (chạm vào QC -> nhảy ra CH Play): các lần chạm cách nhau >= 20s, >=3 lần chạm, >=2 lần redirect, chỉ mở lại game tối đa 1 lần (lúc kết thúc QC kẹt). Đã kiểm test BẮT được: đặt `reveal_redirect_wait_s=0` thì chạm cách nhau ~11s và test báo lỗi. CHƯA chạy LDPlayer thật. Selftest chạy chậm hơn trước (~vài chục giây thật) vì mô phỏng nhiều giây QC.

## Đợt mới (2026-10-29, Xem Quảng Cáo #5) - `auto_ads`: QC ẨN NÚT X - CHẠM MÀN HÌNH CHO X HIỆN RỒI QUÉT NHANH ĐỂ BẤM KỊP (sửa `ads_bot.py`; áp SAU #4)

Người dùng: có QC không hiện nút close, phải ấn vào màn hình 1 cái thì nút tắt hiện vài giây rồi lại ẩn.
- `_reveal_close(scr, n)`: chạm 1 điểm (`reveal_taps`, tỉ lệ màn hình, mặc định [[0.5,0.5]], nhiều điểm thì xoay vòng) rồi quét nhanh mỗi `reveal_scan_s` (0.4s) trong `reveal_window_s` (3s) tìm mẫu `close` (`_find_close`) và bấm ngay khi thấy. Gọi trong `_play_ad` khi `el >= reveal_after_s` (6s), cách lần chạm trước >= `reveal_every_s` (4s), tối đa `reveal_max` (15) lần/QC, CHỈ khi đang ở màn QC (`_ad_screen`: cửa sổ khác game, hoặc cùng cửa sổ nhưng có mẫu `game` và không thấy mốc) - không chạm lên màn game. Tắt bằng `reveal_taps: []`.
- Cần mẫu `close` cắt lúc nút X ĐANG HIỆN (chạm màn hình QC rồi chụp ngay). Chạm vào QC có thể mở web/CH Play: vẫn có nhánh BACK sẵn.
- Test: FakeAdb thêm `hidden_x` (X chỉ hiện 3s sau mỗi lần chạm): bot chạm + quét nhanh + bấm X, không cần BACK; `reveal_taps=[]` thì chỉ thoát bằng BACK. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-10-29, Xem Quảng Cáo #4) - `auto_ads`: ĐỢI 1s TRƯỚC KHI BẤM NÚT XEM, ĐỢI >=5s SAU KHI BẤM, CHUỘT PHẢI ĐẶT SỐ LẦN XEM TỐI ĐA (sửa `ads_bot.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`)

Người dùng: thấy nút xem QC thì đợi 1s rồi mới ấn 1 lần; ấn xong đợi ít nhất 5s mới quét tiếp/ấn tiếp; thêm tuỳ chọn (chuột phải vào hành động) chọn số lần xem QC tối đa. Đã kiểm repo GitHub trước khi sửa: `ads_bot.py` trên GitHub ĐÃ KHÁC bản #3 (có `watch_color_check`, `close_thr`, `close_repeat`, `retry_max=0`, `max_fail=2`, `scroll_plan=[up,down]`) nên sửa trực tiếp trên bản GitHub đó.
- `ads_bot.py`: field mới `pre_tap_s` (1.0) và `post_tap_s` (5.0). `run()`: thấy nút xem -> `_wait(pre_tap_s)` -> chụp lại + dò lại (nút biến mất/bị cửa sổ `claim` che thì bỏ, chưa bấm) -> bấm ĐÚNG 1 lần -> `_wait(post_tap_s)` -> `_play_ad(t0=lúc bấm)` (thêm tham số `t0`, nên `start_wait_s`/`ad_min_s`... vẫn tính từ lúc bấm). `_last_tap` đảm bảo 2 lần bấm nút xem cách nhau >= `post_tap_s` (cả khi bấm hụt `nostart`). `_wait()` ngắt được khi bấm Dừng.
- `max_ads` đã có sẵn trong bot (0 = không giới hạn); thêm GUI: `gui_manual_steps._set_auto_ads_max` (hộp nhập số), mục menu chuột phải "🔢 Số lần xem QC tối đa" ở `gui_ui_build.py`, hỏi số lần ngay lúc tạo bước (`add_manual_auto_ads`), dòng bước hiện "(tối đa N lần)" ở `gui_steplist_ops.py`.
- Test: `python ads_bot.py --selftest` thêm: lần bấm xem đầu >= 1s sau khi thấy nút; mọi cú bấm khác (X/nhận) cách lần bấm xem >= 5s; nút xem bấm không ăn thì các lần bấm cách nhau >= 5s; `max_ads=1` đúng 1 lần. Đã kiểm test có BẮT được: đặt `pre_tap_s=0,post_tap_s=0` thì selftest báo lỗi. py_compile 4 file GUI/bot. GUI (hộp thoại, menu) CHƯA chạy thật (không có Tk trong sandbox).
- LƯU Ý: bot đợi 5s mù sau khi bấm nên lần quét đầu tiên ở khoảng 6s (5s + `poll_s`); `start_wait_s` (8s) tính từ lúc bấm nên chỉ còn ~2s để thấy QC bắt đầu - nếu game hay bấm hụt thì tăng `start_wait_s` lên 10-12.

## Đợt mới (2026-10-28, Màn Hình Kết Thúc #1) - THÊM `end_screen.py`: MỌI BOT auto_* TỰ KẾT THÚC KHI THẤY ẢNH "HẾT LƯỢT" (file mới `end_screen.py`; sửa `logic_engine.py`)

Người dùng: các bot cứ thử nhiều lần mới tự dừng; muốn mỗi bot có ảnh màn hình kết thúc (vd game 2048: popup "Cách Nhận" - Mứt Khô 0/1 = hết lượt), thấy ảnh đó (hoặc đi không được thì kiểm tra) là kết thúc. Ảnh mẫu người dùng tự lưu vào thư mục template.
- CÁCH LÀM (không sửa vòng lặp từng bot): `end_screen.run_bot_guarded(key, runner, adb, step, should_stop, log)` bọc `run_auto_*_step`. (1) Gắn tạm vào `adb.screencap_fast` (chỉ trên instance, gỡ sạch ở `finally`): mỗi ảnh bot chụp được so khớp với ảnh mẫu; (2) đưa cho bot `should_stop` mới = True khi đã thấy màn hình kết thúc (hoặc người dùng Dừng); (3) bot đứng/kẹt không chụp ảnh thì `should_stop` tự chụp thêm 1 ảnh mỗi `end_idle_s` (3s) để kiểm -> phủ cả trường hợp "không đi được". Bot thoát vòng lặp như khi Dừng nhưng `_should_stop` THẬT của engine không đổi nên kịch bản chạy tiếp bước sau. Chỉ dùng `adb.screencap_fast()` (đã kiểm: cả 11 bot chỉ chụp bằng hàm này).
- ẢNH MẪU: `templates/end/<bot>_N.png` (`<bot>` = merge2048, photo, thtg, pig, xiangqi, animal, candy, phs, vohau, upgrade, ads), `all_N.png` dùng cho mọi bot, hoặc thư mục con `templates/end/<bot>/`; tiền tố `end_` được. So khớp xám, thu nhỏ 1/2 (~10ms/mẫu trên 720x1280), PHẢI cùng độ phân giải với lúc bot chạy (đo: ảnh bị kéo giãn 684x1204 -> 720x1280 chỉ còn 0.72). Mẫu nên cắt phần ổn định của popup (tiêu đề "Cách Nhận" + khung vật phẩm), tránh điểm số/nền động.
- FIELD bước (tuỳ chọn): `end_screen` (true; false = tắt), `end_thr` (0.85), `end_check_s` (0.6), `end_idle_s` (3.0; 0 = tắt tự chụp), `end_confirm` (2 = thấy 2 lần liên tiếp mới dừng, chống popup nháy), `end_region` ([x1,y1,x2,y2] tỉ lệ 0..1), `end_dir`, `end_key`. Không có ảnh mẫu nào cho bot thì chạy y như cũ (log 1 dòng nhắc, mỗi bot 1 lần/lần mở app). Lỗi trong phần kiểm không bao giờ làm sập bot.
- CLI: `python end_screen.py anh.png [bot]` (in độ khớp từng mẫu), `python end_screen.py --add <bot> anh.png x1 y1 x2 y2` (cắt mẫu), `--selftest` (game giả: dừng khi thấy popup, popup nháy không dừng, idle tự chụp, Dừng tay vẫn được tôn trọng, gỡ hook sạch). Thử trên ảnh thật "Cách Nhận" (684x1204): mẫu cắt từ chính ảnh khớp 1.00, màn không popup 0.40.
- `logic_engine.py`: import `run_bot_guarded`, 11 chỗ gọi `run_auto_*_step(...)` đổi thành `run_bot_guarded("<bot>", run_auto_*_step, ...)` (cùng đối số). Không đổi tên biến/hàm có sẵn; các file bot không bị sửa. LƯU Ý: log của vài bot (photo, thtg) khi thoát vì kết thúc vẫn ghi "đã dừng/người dùng bấm Dừng" - ngay trước đó có dòng "🏁 Thấy màn hình KẾT THÚC (...)". CHƯA chạy LDPlayer thật; chưa có ảnh mẫu trong repo (người dùng tự thêm).

## Đợt mới (2026-10-28, Xem Quảng Cáo #8) - SỬA `auto_ads`: XEM QC XONG BỊ KẸT Ở MÀN CHAT, CỨ BẤM NHẦM `close` (áp SAU #7; chỉ sửa `ads_bot.py`)

Người dùng báo: bot xem QC xong rồi kẹt ở cửa sổ chat, cứ bấm "2-4" (= mẫu `ads_close_2.png` nút X xám 25x25 và `ads_close_4.png` nút ▶| 15x14) vì đọc nhầm thành nút close của QC.
- NGUYÊN NHÂN: sau QC bot về màn game (thị trấn); mẫu `close` được bấm ở `_play_ad` + `_clear_popups` (dọn popup sau QC và khi không thấy nút xem) ngay trên MÀN GAME. Đo trên ảnh thật 720x1280: `close_2` khớp X của cửa sổ chat 0.742 tại (686,115); `close_4/5/6` khớp linh tinh ở thị trấn 0.62-0.67 / chat 0.64-0.68 (chỉ cần `thr` hạ xuống ~0.6-0.7 là bấm nhầm, bấm trúng thanh chat/biểu tượng làm mở chat rồi lại bấm X chat, lặp mãi).
- SỬA: (1) `_find_close`: `close` phải khớp >= max(`thr`, `close_thr` mặc định 0.85) - cả 2 ảnh thật không còn nhận nhầm ở thr 0.80 lẫn 0.60. (2) `_clear_popups`: chỉ bấm `close` khi cửa sổ nhận phím KHÔNG còn là game (đang kẹt trong QC); ở màn game bỏ qua `close` (vẫn bấm `claim`). (3) `_count_close`: bấm `close` cùng 1 chỗ (ô 24px) `close_repeat` (3) lần trong 1 lượt QC mà không ăn thì bỏ qua chỗ đó + log cảnh báo (đếm reset mỗi lượt QC mới). Field mới `close_thr`, `close_repeat` (docstring mục 2/3 + `run_auto_ads_step`). Không đổi tên biến/hàm có sẵn.
- Selftest thêm 3k (màn game có hình y hệt mẫu close -> không bấm) và 3l (X của QC không ăn -> bấm tối đa 3 lần rồi bỏ qua). CHƯA chạy LDPlayer thật. LƯU Ý: nếu X của QC thật khớp < 0.85 thì hạ `close_thr` (vd 0.75) hoặc cắt lại mẫu `close` sát nút hơn; nên để `close_thr` >= 0.75 vì X cửa sổ chat khớp 0.74.

## Đợt mới (2026-10-28, Xem Quảng Cáo #7) - `auto_ads`: GAME BÁO "CHƯA CÓ QC" THÌ DỪNG LUÔN (áp SAU #6; chỉ sửa `ads_bot.py`)

Người dùng muốn game báo chưa có quảng cáo thì dừng ngay, không chờ/thử lại. Đổi mặc định `retry_max` 3 -> 0 (nhánh `unavail` của vòng chính: `retries > retry_max` => dừng với log "game báo chưa có QC - dừng"); `retry_max`/`retry_wait_s` vẫn còn, đặt `retry_max` > 0 để thử lại như cũ. Docstring mục 1(b) + mục 3 cập nhật; selftest thêm ca 3j (có popup unavail -> dừng < 25s, watched 0). LƯU Ý: nhánh này chỉ chạy khi có mẫu `ads_unavail_N.png` (gói `ads.rar` hiện CHƯA có mẫu `unavail`) - cần cắt từ popup "chưa có quảng cáo" của game. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-10-28, Xem Quảng Cáo #6) - SỬA `auto_ads`: KẸT Ở POPUP "THẺ CÀO MIỄN PHÍ" CÒN 1 LƯỢT MÀ KHÔNG BẤM "XEM" (áp SAU #5; chỉ sửa `ads_bot.py`)

Người dùng báo bot kẹt ở popup có nút "Xem" XANH (Lượt còn lại: 1) mà không bấm, kèm gói mẫu `ads.rar` (watch_1..3, close_1..6, claim_0..2, game_1..3, disabled_1 145x41, icon_173x49_3086.png).
- NGUYÊN NHÂN (đo trên ảnh thật): `ads_watch_3` khớp nút xanh 1.000 nhưng `ads_disabled_1` (nút xám) cũng khớp nút XANH 0.998 (gray) / 0.957 (color) - đúng ngược với lỗi #3. `_find_watch` loại mọi nút xem trùng vị trí mẫu `disabled` nên nút xanh còn lượt bị coi là xám -> không bấm.
- SỬA: `_disabled_ok`: chỗ khớp mẫu `disabled` chỉ được tính khi độ bão hoà màu của vùng khớp gần mẫu `disabled` (chênh <= 30), tắt cùng `watch_color_check`. Kết quả với bộ mẫu thật: màn nút xanh -> nhận (473,687, 1.00); màn nút xám -> None. Selftest thêm ca 3h3 (mẫu disabled xám cùng hình KHÔNG được nuốt nút xem xanh).
- Ghi chú: các mẫu `close_*` chấm 0.52-0.67 trên màn popup này (< thr 0.80) nên không bấm nhầm; nút X cam to của popup chưa có mẫu `close` (bot chưa tự đóng popup khi hết lượt). CHƯA chạy LDPlayer thật.

## Đợt mới (2026-10-28, Xem Quảng Cáo #5) - `auto_ads`: MẶC ĐỊNH CUỘN CHỈ 1 LÊN + 1 XUỐNG (áp SAU #4; chỉ sửa `ads_bot.py`)

Người dùng muốn chỉ cuộn lên 1 lần và xuống 1 lần. Đổi mặc định `scroll_plan` từ ["up","up","down","down","down"] thành ["up","down"] (code + docstring). Field `scroll_plan` của bước vẫn ghi đè được. Selftest OK; chưa chạy LDPlayer thật.

## Đợt mới (2026-10-28, Xem Quảng Cáo #4) - SỬA `auto_ads`: NÚT XEM XÁM MÀ BOT CHẠY MÃI (áp SAU #3; chỉ sửa `ads_bot.py`)

Người dùng báo log lặp mỗi ~2s "bỏ qua nút xem tại (473,687) ... XÁM màu" mà không dừng. NGUYÊN NHÂN: popup "Thẻ Cào Miễn Phí" che mốc `game` -> `_in_game` False -> vòng chính vào `_play_ad(resume=True)` chờ QC tới `ad_max_s` (120s) rồi lặp (log mỗi poll). SỬA: `_find_watch` đặt `self.gray_seen` khi thấy nút xem đã xám; nhánh "chưa ở màn game" bị bỏ qua khi `gray_seen` (nút xám = chắc chắn đang ở màn có nút xem) -> dọn popup, cuộn `scroll_plan`, dò `find_tries` lần rồi dừng (~15s). Selftest thêm ca 3h2 (mốc game bị che + nút xám -> dừng < 60s, không bấm). CHƯA chạy LDPlayer thật. Chưa có mẫu `close` cho popup này (nút X/Hủy) nên popup vẫn mở khi dừng.

## Đợt mới (2026-10-28, Xem Quảng Cáo #3) - SỬA `auto_ads`: NÚT XEM ĐÃ XÁM (HẾT LƯỢT) VẪN BỊ QUÉT RA NHƯ NÚT XANH VÀ BẤM TIẾP (áp SAU #2; chỉ sửa `ads_bot.py`)

Người dùng báo (kèm ảnh popup "Thẻ Cào Miễn Phí - Lượt còn lại: 0" có nút "Xem" XÁM và mẫu `ads_watch_3.png` là nút "Xem" XANH): nút xem đã xám = hết lượt nhưng bot vẫn quét ra nút xanh và bấm tiếp.
- NGUYÊN NHÂN (đo trên ảnh thật 720x1280): mẫu nút xanh khớp NÚT XÁM tại (473,687) với điểm 0.957 ở chế độ `color` (0.998 ở `gray`), ngưỡng `thr` 0.80 nên lọt. `TM_CCOEFF_NORMED` trừ trung bình rồi chuẩn hoá nên gần như BỎ QUA việc nút mất màu (cùng hình, cùng chữ, chỉ xám đi); `color_sqdiff` cũng cho 0.969. Độ bão hoà HSV trung bình: mẫu xanh 85, vùng nút xám 3.
- SỬA: `AdsBot._color_ok` + `_mean_sat`; `_find_watch` kiểm màu từng chỗ khớp của mẫu `watch`: nếu mẫu có màu (độ bão hoà >= 40) mà vùng khớp có độ bão hoà < `watch_color_ratio` (0.5) x của mẫu => nút đã XÁM, bỏ qua và ghi log "bỏ qua nút xem tại (x,y) ... đã XÁM màu (hết lượt)". Mẫu `watch` vốn xám (độ bão hoà < 40) thì không so màu. Field mới của bước `auto_ads`: `watch_color_check` (mặc định True) và `watch_color_ratio` (mặc định 0.5), đã thêm vào `run_auto_ads_step` + docstring mục 3. KHÔNG đổi tên biến/hàm có sẵn; mẫu `disabled` vẫn dùng như cũ (không bắt buộc nữa cho trường hợp nút xám).
- LƯU Ý: mẫu `watch` phải là nút XANH (bấm được). Đừng cắt nút xám làm `watch`.
- Kiểm: trên ảnh thật `Screenshot_20261028-100745.png` `_find_watch` trả None (nút xám bị bỏ); ghép nút xanh vào đúng chỗ đó thì vẫn nhận (0.9999). `python ads_bot.py --selftest` thêm ca 3h (nút xám cùng hình với mẫu xanh => không bấm, ads_done 0) và 3i (tắt `watch_color_check` thì nút xám bị bấm lại, chứng minh 3h đúng là nhờ kiểm màu) + py_compile. CHƯA chạy LDPlayer thật.
- Khi hết lượt kiểu này: không còn nút xem bấm được -> bot dọn popup -> cuộn `scroll_plan` -> dò lại `find_tries` lần -> kết luận hết lượt, dừng. Cuộn xảy ra khi popup còn mở (vô hại, chỉ chậm vài giây); muốn dừng ngay có thể thêm mẫu `limit` cắt từ chữ "Lượt còn lại: 0".

## Đợt mới (2026-10-28, Xem Quảng Cáo #2) - SỬA `auto_ads`: QC NHẢY WEB/CH PLAY, KHÔNG COI "ĐANG TRONG QC" LÀ HẾT LƯỢT, TỰ BẤM "XÁC NHẬN" LỢI NHUẬN OFFLINE (áp SAU #1; sửa `ads_bot.py` + thêm 3 ảnh mẫu `templates/ads/ads_{watch,claim,game}_1.png`)

Người dùng báo (kèm 2 ảnh màn "Tiệm" 720x1280: 3 nút "Xem quảng cáo" kèm "Còn: n", và cửa sổ "Lợi nhuận offline" có nút "Xác nhận"): (1) QC hay nhảy ra web / CH Play; (2) đang trong QC mà không thấy nút xem thì bot tự coi là hết lượt; (3) xem xong 1 QC hay hiện cửa sổ offline cần bấm Xác nhận.
- (2) NGUYÊN NHÂN: nhánh "không thấy nút xem" của vòng chính và nhánh "quiet" của `_play_ad` kết luận hết lượt dù chưa chắc đang ở màn game. SỬA: thêm mẫu `game` (mốc màn game, vd tiêu đề "Tiệm"); chỉ kết luận hết lượt khi `_in_game` (thấy mốc; không có mẫu thì dựa vào cửa sổ đang nhận phím). Không ở màn game -> `_play_ad(resume=True)` chờ/đóng QC rồi dò lại. Trước khi kết luận hết lượt còn cuộn danh sách theo `scroll_plan` (mặc định lên,lên,xuống,xuống,xuống).
- (1) SỬA: cửa sổ đang nhận phím là chrome/vending/browser... (`REDIRECT_HINTS`, thêm gói bằng field `redirect_pkgs`) -> BACK ngay mỗi 2s, cứ 4 lần chưa về thì mở lại game.
- (3) SỬA: mẫu `claim` được kiểm TRƯỚC khi dò nút xem ở vòng chính (cửa sổ đè lên màn game, nút xem bị làm tối vẫn khớp được) và trong `_play_ad`/`_post_ad`; mẫu `ads_claim_1.png` cắt từ nút "Xác nhận".
- Thêm: mẫu `disabled` (nút xem xám bị bỏ qua), `match_all` (nhiều nút xem cùng lúc, lấy nút trên cùng), `watch_mode` mặc định "color" (phân biệt nút xanh/xám).
- Mẫu cắt từ ảnh thật (ads_watch_1 170x43, ads_claim_1 200x55, ads_game_1 84x46): watch khớp 1.00 ở 3 dòng (575,506/795/1084); claim khớp 1.00 tại (362,822); game khớp 1.00. LƯU Ý: ảnh có cửa sổ offline đè thì nút xem bị làm tối vẫn khớp 0.99 (nên claim phải kiểm trước - đã làm).
- Test: `python ads_bot.py --selftest` (thêm: QC nhảy CH Play phải BACK ngay, cửa sổ offline sau mỗi QC, QC cùng cửa sổ chạy 20s có mốc game không bị coi là xong, hết lượt thì cuộn trước khi dừng) + py_compile. CHƯA chạy LDPlayer thật. Chưa có mẫu `close` (nút X của QC) vì chưa có ảnh QC đang chạy; chưa có `disabled` (cần ảnh nút xem khi "Còn: 0").
- CHỜ NGƯỜI DÙNG: ảnh QC đang chạy (nút X/Bỏ qua), ảnh dòng "Còn: 0" (nút xám) để cắt `close`/`disabled`.

## Đợt mới (2026-10-28, Xem Quảng Cáo #1) - BOT MỚI `auto_ads` TỰ XEM QUẢNG CÁO NHẬN VẬT PHẨM (áp SAU commit `74c8adf`; thêm `ads_bot.py`, sửa `logic_engine.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`)

Người dùng: game có vật phẩm nhận bằng cách xem quảng cáo, muốn làm bot xem QC đó (chưa gửi ảnh game).
- THÊM `ads_bot.py` (bước `auto_ads`): bot KHÔNG đoán giao diện game mà dùng ẢNH MẪU `templates/ads/ads_<watch|close|claim|unavail|limit>_N.png` (`watch` bắt buộc) + `get_focus` (dumpsys window) để biết đã rời game vào QC hay chưa. Vòng: dò nút xem -> bấm -> `_play_ad` (bấm `close` khi thấy, bấm `claim` = xong, nút xem hiện lại = xong; QC không có X thì BACK sau `back_after_s`, mở lại game sau `relaunch_after_s`) -> dọn popup -> lặp tới hết lượt/`max_ads`/Dừng. Không thấy nút xem sau `find_tries` lần dò = hết lượt, dừng. Field + cách cắt mẫu: docstring đầu file.
- Công cụ: `python ads_bot.py --add <loại> anh.png x1 y1 x2 y2` (cắt mẫu), `--focus` (xem gói/activity), `anh.png` (kiểm mẫu), `--selftest`.
- GẮN: `logic_engine.py` (import + nhánh `auto_ads`), `gui_manual_steps.py` (`add_manual_auto_ads`, `_toggle_auto_ads_test`), `gui_ui_build.py` (menu Mini Game + chuột phải đổi TEST/THẬT), `gui_steplist_ops.py` (dòng hiển thị bước).
- Test: `python ads_bot.py --selftest` với game giả (3 QC có X + popup nhận rồi hết lượt; max_ads; QC không có X phải BACK; QC cùng cửa sổ game; QC không popup nhận; TEST không bấm; Dừng giữa chừng; thiếu mẫu watch) + py_compile các file sửa. CHƯA chạy trên LDPlayer thật, chưa có ảnh/mẫu của game thật. LẦN ĐẦU chạy ở chế độ TEST.
- CHỜ NGƯỜI DÙNG: ảnh chụp màn có nút xem QC, popup nhận thưởng, và 1-2 QC đang chạy (có nút X) để cắt mẫu / chỉnh thời gian; nếu QC hay nhảy sang Play Store thì báo để thêm xử lý.

## Đợt mới (2026-10-24, Ngưu Ma Vương #25) - MỞ RỘNG CỬA SỔ KHỚP MẪU QUÁI/NHỆN/LỒNG ±0.52 -> ±0.62 ô (áp SAU #24 / commit `6489d6a`, chỉ sửa `thtg_bot.py`)

Người dùng hỏi: sao quái ở hàng cuối không nhận diện bằng ảnh (kèm ảnh bàn cờ map "Nộ Chiến Tiên Phật - Phần đầu" 720x1280 + 1 mẫu đầu chuột 48x73).
- ĐO (sandbox, ảnh thật): `find_board_rect` đúng (pitch 100.1, đáy bàn y=1096 < 1280 nên KHÔNG bị cắt khung). Hình quái to KHÔNG luôn nằm đúng tâm ô: mẫu cắt từ chuột (0,0) tìm thấy chuột (0,6) lệch (-0.08, 0) ô, chuột (6,1) lệch (-0.06, -0.11) ô, chuột (5,2) lệch (-0.08, -0.09) ô (lên trên + sang trái). Cửa sổ khớp cũ chỉ ±0.52 ô quanh (tâm ô + 0.11 ô) mà mẫu rộng 0.84 ô nên chỉ còn dư ~±0.1 ô -> mẫu bị cắt khỏi cửa sổ, điểm tụt: (6,1) 0.11, (5,2) 0.03 (chuột (0,0) 0.84).
- SỬA `BoardDetector.classify`: thêm `cellw` (cửa sổ ±0.62 ô) CHỈ dùng khớp mẫu quái (`m_mon`), nhện (`m_spi`), lồng (`m_cage`); `cell` cũ (±0.52) vẫn dùng cho kim cương và các phần còn lại. Điểm mới: (6,1) 0.36-0.37, (5,2) 0.27, chuột (0,0) 1.00, (0,6) 0.75; ô không phải quái tối đa 0.22-0.28 (cửa sổ 0.75 cũng cho kết quả tương tự). Phân loại 49 ô y hệt cũ (không ô nào đổi loại).
- LƯU Ý: điểm của (6,1)/(5,2) vẫn < `monster_thr` 0.40 khi chỉ có 1 mẫu (mẫu của chuột (0,0) có hào quang xanh + số "2"/"6" khác; (5,2) hào quang hồng). Cần thêm mẫu: `python thtg_bot.py --add-monster anh.png HÀNG CỘT` cho (6,1) và (5,2) trong ảnh này; hoặc hạ `monster_thr` (field bước auto_thtg) xuống ~0.33 nếu chắc không có ô thú nào bị nhận nhầm.
- Test: chỉ py_compile + chạy `classify` trên 1 ảnh; CHƯA test LDPlayer thật.

## Đợt mới (2026-10-24) - "Chọn Hành Động Để Chạy": chọn 1 Hoạt Động/Nhóm NHIỀU LẦN (áp SAU commit origin/main hiện tại)

Người dùng yêu cầu: cửa sổ Chọn Hành Động Để Chạy cho chọn 1 hành động nhiều lần.
- `dashboard_tasks.py::_open_task_picker`: bấm 1 nút = THÊM 1 lần vào danh sách chạy (trước: bấm lại là bỏ chọn); nút hiện mọi vị trí, vd "1,3. Tên"; chuột phải lên nút = bớt lần chọn gần nhất (`_remove_last`); bấm 1 nút trong "Danh sách chạy" vẫn bỏ đúng mục đó, kéo thả đổi thứ tự như cũ. Nhánh chạy giữ nguyên (nhiều mục -> chạy theo thứ tự, trùng id vẫn chạy lặp).
- `dashboard_run.py::_start_run`: `task_progress[...]["total"]` = số giả lập x số lần Hoạt Động xuất hiện, để tiến độ/trạng thái không vượt tổng khi 1 Hoạt Động chạy lặp.
- Test: chỉ py_compile; CHƯA test Tkinter/LDPlayer thật.

## Đợt mới (2026-10-24, Ngưu Ma Vương #23) - SỬA LỒNG MÀU: đi vào lồng lúc chuỗi đang TỰ DO (sau kim cương) thì chuỗi phải mang màu lồng (áp SAU #22 / commit `0d92b43`; sửa `thtg_bot.py` + `thtg_solver.py`)

Người dùng gửi ảnh kế hoạch lượt 2 (map Uy Chấn Thần Sơn - Phần đầu): đường đi 25 (mèo) -> 26, 27 (kim cương) -> 28 (LỒNG ĐỎ hàng 4 cột 5) -> 29 (BÒ) -> 30, 31... : lồng đỏ lại nối thẳng với con bò (sai luật: lồng chỉ nối với thú cùng màu).
- NGUYÊN NHÂN: `_step` (thtg_bot.py) và nhánh `k == "L"` của DFS trong `thtg_solver.py` chỉ kiểm màu lồng khi chuỗi ĐÃ có màu (`color != -1`). Sau kim cương `color = -1` (tự do) nên lồng lọt qua mà vẫn trả `color = -1` -> con tiếp theo là bất kỳ màu nào, lồng đỏ biến thành "kim cương" đổi màu miễn phí.
- SỬA: vào lồng khi `color == -1` và lồng có màu thì chuỗi MANG MÀU LỒNG từ đó (`x.color`/`lcol[j]`): ô sau chỉ được cùng màu lồng hoặc kim cương. Lồng màu không rõ (-1) giữ nguyên hành vi cũ (qua được mọi màu). Luật cũ (đang nối màu khác lồng thì bị chặn) không đổi. Cận trên của bộ giải chính xác (L tính chung M) vẫn hợp lệ vì luật mới chặt hơn.
- Test (sandbox): `_step` tự do + lồng heo -> màu 3, rồi bò bị chặn, heo/kim cương qua; bộ giải chính xác trên bàn thử (kim cương -> lồng đỏ -> chỉ còn bò): BẢN CŨ đi `D, L(đỏ), bò, bò, bò` (lỗi), BẢN SỬA bỏ lồng. CHƯA chạy trên LDPlayer thật. Lưu ý: nếu người dùng thật sự thấy game cho phép đổi màu qua lồng thì báo lại để đảo.

## Đợt mới (2026-10-23, Ngưu Ma Vương #22) - HẠ NGƯỠNG KHỚP MẪU QUÁI TO 0.50 -> 0.40 + cho chỉnh ngưỡng từ bước (áp SAU #21 / commit `80997d1`, chỉ sửa `thtg_bot.py`)

Người dùng gửi `chua_doc.rar` (5 ảnh gốc do #21 tự lưu) + `thtg.rar` (12 mẫu quái đã cắt tay/bằng lệnh) và báo "có ảnh rồi mà vẫn không đọc được".
- ĐO (sandbox, ảnh thật, mẫu của người dùng đặt vào `templates/thtg/`): 5 ô bị báo (6,2) (6,5) (6,5) (4,1) (6,0) đều là chuột. Điểm khớp mẫu cao nhất 0.46-0.55 - sát/dưới ngưỡng `monster_thr` 0.50 nên lúc qua lúc trượt. Toàn bộ 14 quái to trong 5 ảnh: 0.46-0.72; 226 ô khác (thú/đá/kim cương): <= 0.34 -> khoảng trống 0.34-0.46 giữa 2 nhóm.
- NGUYÊN NHÂN điểm thấp: (1) chuột có LỬA HÀO QUANG xanh/hồng/cam đổi hình mỗi khung, (2) mẫu cắt có dính 2 SỐ ở góc dưới (3-4, 2-4, 3-3, 2-5 - mỗi lượt khác nhau), (3) vài mẫu cắt tay có cỡ khác nhau (rat_xanh 75x55...). Bot VẪN nhận các ô này là quái to bằng cách cũ (huy hiệu số) - kết quả phân loại không đổi; chỉ là báo "chưa có mẫu" và lưu ảnh `chua_doc`.
- `BoardDetector.__init__`: `monster_thr` mặc định 0.50 -> 0.40. Kiểm lại trên 5 ảnh: 14/14 quái nhận bằng MẪU (trước 11/14), 0 ô nhận bằng cách cũ; phân loại cả bàn y hệt cũ (187 thú, 30 đá, 9 kim cương, 14 quái).
- `THTGBot.__init__` thêm `monster_thr`, `spider_thr`, `cage_thr` (None = mặc định của `BoardDetector`); bước `auto_thtg` có field cùng tên để chỉnh không cần sửa code. Không đổi tên/field cũ.
- CHƯA XÁC NHẬN: chỉ đo trên 5 ảnh 1 map (Câu Hồn Thiết Phiên - Phần sau); map khác/quái khác có thể có điểm nền cao hơn 0.34. Nếu thấy ô thú bị nhận nhầm thành quái thì tăng `monster_thr` (vd 0.45).

## Đợt mới (2026-10-23, Ngưu Ma Vương #21) - LƯU ẢNH GỐC KHI CÓ Ô CHƯA NHẬN BẰNG MẪU ẢNH (quái to / lồng / hộp) vào `debug_thtg/chua_doc/` (áp SAU #20 / commit `cf5eac9`, chỉ sửa `thtg_bot.py`)

Người dùng yêu cầu: ảnh nào không đọc được quái to hoặc hộp thì chụp lại (không vẽ chồng chữ) để tự cắt mẫu, để trong 1 folder riêng trong debug.
- `THTGBot._save_unread(frame, board)` (gọi ngay sau `_vote_monsters` trong `play_turn`): lượt nào có (a) quái to/lồng nhận bằng CÁCH CŨ (`det.last_src` = "cũ"), (b) quái không đọc được số (`self._unread_nums`, do `_vote_monsters` ghi), (c) ô hộp gỗ (`Cell.box`, nhận bằng màu, chưa có mẫu ảnh) -> lưu ảnh GỐC nguyên bản (`frame`, không vẽ khung/chữ) vào `<debug_dir>/chua_doc/<ngàythángnăm_giờ>_luot<N>.png` + `.txt` cùng tên (liệt kê ô nào + lệnh cắt mẫu). Tên luôn riêng, không ghi đè ảnh có sẵn. Ảnh chỉ-vì-có-hộp lưu tối đa `UNREAD_BOX_MAX` = 3 ảnh/lần chạy (hộp luôn nhận bằng màu nên nếu không giới hạn sẽ lưu mọi lượt).
- Field mới của bước `auto_thtg` (đều có mặc định, không đổi field cũ): `save_unread` (true), `unread_dir` (null = `<debug_dir>/chua_doc`), `unread_keep` (60, xoá ảnh cũ nhất, ảnh vừa lưu luôn giữ; 0 = không xoá). Chạy ở cả chế độ test.
- Test (sandbox, dữ liệu giả): không có lý do -> không lưu; quái cũ + lồng cũ + quái mất số -> 1 ảnh + .txt đúng nội dung, ảnh lưu GIỐNG HỆT ảnh gốc; lưu liên tiếp cùng giây không ghi đè; `unread_keep` dọn đúng và giữ ảnh vừa lưu; chỉ có hộp -> tối đa 3 ảnh; `save_unread=false` -> không lưu. CHƯA chạy trên LDPlayer thật.

## Đợt mới (2026-10-23, Ngưu Ma Vương #20) - ĐỔI THỨ TỰ NHẬN DIỆN Ô (đá -> hộp -> quái to -> lồng) + GOM ẢNH MẪU VÀO `templates/thtg/` (áp SAU #19 / `thtg_tpl_first.patch`, chỉ sửa `thtg_bot.py`; sửa thêm `PROJECT_CONTEXT.md`)

Người dùng yêu cầu: thứ tự nhận diện đá, hộp, quái to, rồi mới đến lồng; gộp hết ảnh mẫu vào 1 folder trong templates.
- `BoardDetector.classify` đổi thứ tự: (1) ĐÁ (màu be, như cũ) -> (2) HỘP GỖ đóng (`_box_state` = "closed" -> coi như đá) -> (3) QUÁI TO: khớp mẫu `thtg_monster_*` hoặc `thtg_spider_*` -> quái (nhện nếu khớp mẫu nhện/màu tím-đen) -> (4) LỒNG: khớp mẫu `thtg_cage_*` rồi cách cũ (huy hiệu >= 25 + `_cage_info`) -> (3b) quái chưa có mẫu (huy hiệu >= 60) -> (5) kim cương -> (6) thú. Trước đây lồng (mẫu) chạy trước quái (mẫu) và đá/hộp chạy sau cùng. Không đổi tên hàm/field cũ.
- Thay đổi hành vi cần biết: (a) mẫu quái khớp là quái ngay, không còn so với điểm mẫu lồng (trước đây lồng thắng nếu điểm cao hơn) - ô khớp cả hai mẫu thì ra quái; (b) đá/hộp đóng được xét trước quái nên quái to có >= 75% điểm màu be ở giữa ô sẽ bị nhận là đá (chưa có ảnh thật để đo) - gặp thì xem log/ảnh kế hoạch; (c) cách cũ vẫn xét lồng trước huy hiệu quái (lồng có huy hiệu mờ).
- Thư mục ảnh mẫu: `_TPL_DIR` = `templates/thtg/` (mới `_TPL_ROOT`). Mọi `--add-num/--add-turns/--add-monster/--add-spider/--add-cage` lưu vào đó; `thtg_hero.png`, `thtg_diamond.png`, `thtg_bigmonster.png`, `thtg_num_*`, `thtg_turn_*` cũng đọc ở đó. `_migrate_legacy_templates()` (chạy lúc import) tự CHUYỂN `templates/thtg_*.png` cũ vào `templates/thtg/` nếu file đích chưa có (có rồi thì để nguyên, không ghi đè). Ảnh mẫu của game khác (phs_*, candy...) và ảnh của kịch bản KHÔNG bị đụng.
- Test (sandbox, dữ liệu giả): ảnh cũ chuyển đúng vào `templates/thtg/`, file khác (`khac.png`) nằm yên; ô màu đá -> stone; ô khớp mẫu quái -> boss; ô khớp mẫu lồng -> cage màu từ tên file; ô khớp cả 2 mẫu -> quái. CHƯA XÁC NHẬN trên ảnh game thật (repo không có `templates/` lẫn ảnh chụp).

## Đợt mới (2026-10-23, Ngưu Ma Vương #19) - NHẬN QUÁI TO / LỒNG BẰNG MẪU ẢNH TRƯỚC, không khớp mới dùng cách cũ (áp SAU #18 / `thtg_step_counter.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_tpl_first.patch`; sửa thêm `PROJECT_CONTEXT.md`)

Người dùng báo (ảnh kế hoạch lượt 5, 6 map "Câu Hồn Thiết Phiên" nền be): bot VẪN nhận nhầm quái to / lồng; yêu cầu quét quái to, lồng theo ẢNH, không quét được mới dùng cách cũ. Lượt 5: gấu hàng 0 cột 6 bị ghi "LONG 5" (viền cyan), lượt 6 cùng ô đó lại là quái "BO 5" đúng -> cách cũ (màu hào quang/giáp) lúc đúng lúc sai.
- NGUYÊN NHÂN: trong `classify`, nhánh LỒNG bằng màu (`_badge_red_px` >= 25 rồi `_cage_info`) chạy TRƯỚC khớp mẫu quái, nên dù mẫu `thtg_monster_*.png` khớp, gấu có hào quang hồng vẫn bị coi là lồng. Chưa có mẫu cho LỒNG. (Ảnh kế hoạch bị bot vẽ chồng khung cam/cyan nên không đo lại được chỉ số màu trên ảnh đó; nền be của map này cũng khác viền gỗ của #17, có thể làm bước bỏ viền hàng 0 của #17 không kích hoạt.)
- `BoardDetector.classify` đổi thứ tự: (0) khớp MẪU LỒNG `templates/thtg_cage_*.png` (`cage_thr` 0.6, phải >= điểm mẫu quái và kim cương) -> lồng, màu lấy từ TÊN FILE (`_cage_color_from_name`: ech/bo/meo/heo hoặc xanhla/cam/xanhduong/do; tên không có màu thì dùng `_cage_info`); (1) khớp MẪU QUÁI (`monster_thr` 0.5, như cũ) -> quái to và BỎ QUA hẳn nhánh lồng bằng màu; (2) không khớp mẫu nào -> cách cũ y như trước (huy hiệu số + `_cage_info`, huy hiệu >= 60 = quái). Không có mẫu lồng thì hành vi lồng như cũ. `BoardDetector.__init__` thêm tham số `cage_thr=0.6` (mặc định, không đổi chữ ký cũ), `tpl_cages`, `last_src` ((hàng, cột) -> "mẫu"/"cũ", reset mỗi `detect`).
- Công cụ thêm mẫu: `python thtg_bot.py --add-cage anh.png HÀNG CỘT [ech|bo|meo|heo]` (`add_cage_template`; bỏ trống màu = đoán bằng `_cage_info`, không đoán được lưu `thtg_cage_N.png`); quái to vẫn `--add-monster`. Nên chụp mẫu từ ảnh GỐC (không vẽ chồng) và thêm mỗi biến thể (có/không hào quang hồng, mỗi màu lồng, mỗi map nền khác nhau) 1 mẫu.
- Log: sau dòng "quái to/lồng: ..." thêm dòng "ô nhận bằng CÁCH CŨ (không khớp mẫu ảnh nào): [...]" để biết ô nào cần thêm mẫu.
- Test (sandbox, ảnh lượt 5 người dùng gửi, khung đặt tay vì ảnh bị vẽ chồng): gấu (0,6) KHÔNG mẫu -> lồng (cách cũ, nguồn "cũ", tái hiện đúng lỗi); CÓ mẫu quái -> quái to (nguồn "mẫu"); ô thú thường vẫn là thú; mẫu lồng giả (khung xanh dương) -> lồng màu mèo (2) từ tên `thtg_cage_meo_1.png`, mẫu lồng + mẫu quái cùng có thì mỗi ô nhận đúng loại; `--add-cage` lưu đúng tên (heo/meo tự đoán), từ chối màu sai.
- CHƯA XÁC NHẬN: `templates/` không có trong repo nên chưa đo điểm khớp thật của `thtg_monster_*.png` trên map nền be (ngưỡng `monster_thr` 0.5 giữ nguyên); mẫu lồng thật chưa có ảnh gốc để thử. Cần LDPlayer thật: thêm mẫu gấu/chuột/lồng của map này bằng `--add-monster` / `--add-cage`, chạy rồi xem dòng "ô nhận bằng CÁCH CŨ".

## Đợt mới (2026-10-23, Ngưu Ma Vương #18) - ĐỌC SAI SỐ BƯỚC TRÊN NÚT CHIẾN (21 đọc thành 2 -> bấm bù vô ích) (áp SAU #17 / `thtg_boss_row0.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_step_counter.patch`)

Người dùng báo: log "số bước trên nút Chiến = 2 < kế hoạch 21 (bấm rớt) - bấm bù 19 ô" lặp 2 lần dù nút Chiến hiện đúng 21 (ảnh `103931_luot2_truoc_chien.png`).
- NGUYÊN NHÂN (tái hiện đúng trên ảnh): mặt nạ chữ vàng tách sạch "2" + "1", nhưng `read_step_counter` OCR CẢ CỤM: chữ "1" mảnh, nghiêng, tách rời chữ "2" nên tesseract rớt (phiếu: "2" x5, "21" x2 -> thắng "2"). Đo trên 7 ảnh (đáp án đọc bằng mắt 21/14/14/20/25/25/24) bản cũ đọc đúng chỉ 2/7 (2, 4, 4, 20, 26, 2, 24): hầu hết lỗi là RỚT chữ số. Bấm bù khi chưa thiếu thật còn có thể làm lùi đường đã nối và tốn ~10s/lần.
- `_read_digits_by_component` (mới): tách từng chữ số bằng thành phần liên thông (bỏ chấm nhiễu + VỆT LỬA cam sau số: bắt đầu thấp hơn hẳn, y >= 160 so với chữ số y ~ 64-68 trên 232), thành phần mảnh + cao (rộng/cao <= 0.40) = "1" (không OCR), chữ khác OCR riêng từng chữ, chỉ nhận khi phiếu ÁP ĐẢO (>= 3 và >= 2 lần hạng nhì; chữ "5" kiểu này tesseract hay đọc 2/4/7 nên có thể ra None); 2 chữ dính nhau / số chữ lạ -> None.
- `read_step_counter`: đọc 2 cách (từng chữ số + cả cụm như cũ). Lệch nhau mà cả cụm chỉ là bản RỚT 1 chữ số của từng-chữ-số thì tin từng-chữ-số, lệch kiểu khác thì None (bỏ qua kiểm tra). Không đổi tên hàm/field cũ.
- `_dropped_digit(got, want)` (mới) + `_verify_steps`: số đọc đúng bằng số kế hoạch bị rớt 1 chữ số (21->2/1, 14->4, 25->2/5) thì coi là OCR rớt, log info và BỎ QUA kiểm tra (không bấm bù). Thêm: bấm bù xong mà số đọc KHÔNG đổi -> nghi đọc sai, dừng bấm bù (trước đây bấm đủ `verify_retries` lần). Bấm rớt thật (vd đọc 20 / kế hoạch 26) vẫn bấm bù như cũ.
- Test (sandbox, 7 ảnh thật): bản mới 21 / 14 / 14 / 20 / None / 2 / 24 so với đáp án 21 / 14 / 14 / 20 / 25 / 25 / 24 -> 5/7 đúng; 2 ảnh còn lại (chữ "5" dính vệt lửa cam) KHÔNG đúng nhưng không còn gây hại: ảnh 100830 ra None, ảnh 100842 ra 2 nhưng bị `_dropped_digit(2, 25)` chặn. Ghép chữ số thật: 21, 11, 12, 2, 1 đều đọc đúng. Mô phỏng `_verify_steps`: (21, đọc 2) không bấm bù; (26, đọc 20 -> 26) bấm bù 6 ô rồi khớp; (26, đọc 20 mãi) dừng sau 1 lần bù; (21, đọc 21) khớp.
- CHƯA XÁC NHẬN: chưa chạy LDPlayer thật; chữ "5" (và các chữ chưa có ảnh: 3, 6, 7, 8, 9) vẫn dựa vào tesseract nên có thể ra None -> chỉ bỏ qua kiểm tra, không hại. Muốn đọc chắc mọi chữ số: gửi vài ảnh nút Chiến với các số khác nhau để làm mẫu chữ số.

## Đợt mới (2026-10-23, Ngưu Ma Vương #17) - QUÁI TO Ở HÀNG 0 bị nhận nhầm thành LỒNG (áp SAU #16 / `thtg_spider_fix.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_boss_row0.patch`)

Người dùng báo: "bot đang đọc quái thành lồng, không đọc được quái to" (gửi `debug_thtg.rar`: 6 cặp ảnh trước chiến + kế hoạch từ 3 lượt).
- NGUYÊN NHÂN (đo trên 6 ảnh): gấu (quái to, số 7 góc dưới phải, hào quang hồng) đứng ở HÀNG 0 - ô (0,3) lượt 1 (2 lần), (0,2) lượt 3 - bị `_cage_info` trả "là lồng" (`Quái to: []`, `Lồng: [(0, 3, 5)]`, ảnh kế hoạch ghi "LONG 5"). Vùng cắt ô của `_cage_info` ở hàng 0 chạm VIỀN GỖ cam phía trên bàn cờ: 4 dòng đầu = 1.00 "ấm" ở MỌI ô hàng 0 (ô ếch (0,0), (0,1), (0,5) đều vậy) nên điều kiện "thanh ngang trên >= 0.6" luôn đạt; chỉ còn điều kiện `cols >= 12` mà gấu có hào quang hồng + giáp cam ra 10-26 cột (lồng thật 24-34) -> nhận nhầm. Quái ở hàng khác (vd (6,4), (5,2)) có thanh ngang 0.28-0.29 nên không bị. Lượt 2 gấu (0,3) đọc đúng chỉ vì hào quang lúc đó ít cột hơn.
- `_cage_info.bars`: với hàng 0 bỏ các dòng đầu có tỉ lệ ấm >= 0.97 (viền gỗ; thanh lồng thật tối đa 0.93 nên không bị coi là viền) + 1 dòng viền mờ; có viền để bỏ thì thanh ngang phải DÀY >= 3 dòng (mũ/giáp nhú của quái không tính). Hàng 1-6 giữ nguyên hành vi cũ (`start == 0`). Không đổi tên hàm/biến/field nào.
- Test (sandbox): ảnh debug bị vẽ chồng nên mất viền, đã dựng lại viền (y 399-402) rồi so bản CŨ/MỚI: (0,3) lượt 1 x2 và (0,2) lượt 3 từ "lồng" -> "không phải lồng" (sẽ rơi xuống nhánh quái to); (5,2), (6,4), (3,0) không đổi. Lồng GIẢ (thanh ngang dày 6 + 10 thanh dọc, hồng và xanh dương) ở hàng 0 và hàng 3: vẫn nhận đúng cả bản cũ và mới, đúng màu (hồng=3, xanh dương=2).
- CHƯA XÁC NHẬN: không có ảnh GỐC (không vẽ chồng) và không có `templates/` trong repo nên chưa chạy được `classify`/OCR đầy đủ; chưa thử trên LDPlayer thật. LỒNG THẬT ở hàng 0 chưa có ảnh để kiểm (giả định thanh ngang bắt đầu sau viền và dày >= 3 dòng): nếu sau patch lồng hàng 0 bị đọc thành quái, gửi ảnh gốc lượt đó. Ảnh debug hiện chỉ lưu ảnh đã vẽ chồng - nên lưu thêm ảnh gốc nếu cần chẩn đoán tiếp.

## Đợt mới (2026-10-20, IF Ảnh: tuỳ chọn click vào ảnh tìm thấy) - patch `if_image_click.patch`, nền = patch `flat_ui_perf.patch` (KHÔNG push git; sửa `logic_engine.py`, `gui_ui_build.py`, `gui_step_edit.py`, `gui_steplist_ops.py`, `AI_PROGRESS.md`)

Người dùng yêu cầu: khi tạo hoạt động, các hàm if / if ảnh... thêm tuỳ chọn click vào ảnh tìm thấy.
- `logic_engine.py`: `check_condition` ghi vị trí ảnh khớp vào `self._last_hit` (kiểu trả về bool giữ nguyên); thêm `_click_found_image(s, hit)`: chờ `click_delay_after_found`, cộng `click_offset` [dx,dy] (pixel thật), `click_jitter`, rồi tap (turbo hoặc thường), log "IF Ảnh: đã click vào ...". Nhánh `if_image` chỉ click khi `click` = True, điều kiện ĐÚNG, `wait_for` khác "vanish" (biến mất thì không có gì để click) và chưa bị dừng. Với nhóm ảnh (`templates`) click vào đúng ảnh khớp. MẶC ĐỊNH KHÔNG click -> script cũ chạy y như trước.
- GUI: menu chuột phải của bước IF Ảnh có mục bật/tắt click + offset + chờ trước khi click + jitter (hiện khi click bật); `gui_step_edit.py` thêm if_image vào `_BULK_FIELD_ACTIONS` cho click_toggle/click_offset/click_delay_after_found/click_jitter (sửa hàng loạt); danh sách bước hiện " Click" khi bật.
- Chưa mở rộng: `if_group` (nhóm điều kiện) không có tuỳ chọn click; `if_ocr` vốn đã có click từ trước.
- Test (giả lập ADB, màn 1000x500): 10/10 (mặc định không click, click=False, click tâm ảnh, offset, không thấy ảnh, vanish, nhóm ảnh -> đúng ảnh khớp, jitter trong ±5px, chờ >= 0,4s, turbo). CHƯA test Windows/LDPlayer thật; menu GUI chưa chạy thử trên Windows.

## Đợt mới (2026-10-20, giao diện PHẲNG 2D + tăng tốc dựng nút/cửa sổ Hẹn Giờ) - patch `flat_ui_perf.patch`, nền = commit 7fd0982 (origin/main lúc 20/10, KHÔNG push git; sửa `dashboard_widgets.py`, `dashboard_schedule.py`, `dashboard_ui.py`, `auto_notify.py`, `popup_widget.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng yêu cầu: (1) đo chữ bằng `tkinter.font.Font.measure()` thay vì tạo Label tạm + `update_idletasks()`; (2) bỏ vẽ lại khi kích thước không đổi, gradient chỉ tô mỗi 2px; (3) ẩn cửa sổ Hẹn Giờ (`withdraw`) khi đang dựng các dòng, xong hiện 1 lần (hết kiểu hiện từ từ); (4) chỉ gửi file patch, không push git; rồi đổi về giao diện PHẲNG 2D (bỏ đổ bóng, bo góc), GIỮ việc lưu kích thước các cửa sổ + nút tự xuống dòng, không tạo lại nút khi cửa sổ không đổi.
- `dashboard_widgets.py`: `RoundedButton` vẽ PHẲNG: 1 hình chữ nhật màu + viền 1px sáng hơn (rê chuột sáng hơn, giữ chuột tối hơn, disabled xám) - KHÔNG bóng/gradient/bo góc nên mục 2 "gradient mỗi 2px" không còn cần (không còn gradient để tô); `radius` vẫn được nhận nhưng bỏ qua, `DEPTH` = 0 (nút thấp hơn bản cũ đúng 3px vì hết 'gờ' 3D, chiều rộng GIỮ NGUYÊN - đã đối chiếu 99 tổ hợp chữ/font/đệm với bản cũ, 0 lệch). Đo chữ: `_get_font`/`_measure_text`/`_label_chrome` (Font.measure + linespace, cache theo (root, font, chữ); phần 'khung' Label đo đúng 1 lần/process để kích thước y hệt cách cũ trên mọi nền tảng; lỗi thì rơi về Label tạm như cũ). `_compute_size` bỏ qua khi (chữ, font, padx, pady, width) không đổi; `set_text` cùng chữ = không làm gì; `_redraw()` lưu khoá (w, h, trạng thái, màu, chữ, font) và KHÔNG vẽ lại khi khoá không đổi (API cũ `btn.bg_color = ...; btn._redraw()` vẫn chạy vì khoá có màu). `Btn3D` đo bề rộng `width=` bằng `_get_font`. `DarkCheck`: ô vuông phẳng (bỏ polygon bo góc + vệt sáng), nhớ trạng thái đã vẽ nên không vẽ lại thừa. `ToolGroup`: bỏ dải bóng 3px dưới thẻ. Theme ttk: `TButton`/`Treeview.Heading` `relief` raised -> flat, bỏ màu sáng/tối của viền nổi. `FlowBar` (vẫn tự xuống dòng như cũ): 1 lần `update_idletasks()` cho cả thanh (trước gọi riêng từng nút), nhớ khoá (bề ngang, kích thước từng nút) và KHÔNG `place` lại khi không đổi (`add()`/`clear()` ép xếp lại), có cờ chống gọi lồng. `ChipOrderBar.set_chips`: danh sách chữ + tooltip y hệt lần trước thì GIỮ nguyên chip, không huỷ/tạo lại.
- `dashboard_schedule.py::_open_schedule_manager`: `win.withdraw()` ngay sau khi tạo cửa sổ, `_show_win()` (update_idletasks + deiconify, chỉ chạy 1 lần) ở CUỐI hàm; thêm `win.after(0, _show_win)` làm lưới an toàn: nếu dựng lỗi giữa chừng thì sau khi hàm kết thúc cửa sổ vẫn hiện, không bị ẩn mãi. Việc lưu/khôi phục kích thước (`window_geometry`) không đổi.
- `dashboard_ui.py`: bỏ dải bóng 3px dưới thanh điều khiển dưới cùng. `auto_notify.py`: biểu tượng loại thông báo là ô vuông 1 màu (bỏ bóng, ánh sáng, hình tròn). `popup_widget.py`: `_rounded_rect` vẽ hình chữ nhật thường (giữ tên + chữ ký hàm).
- Test (Xvfb + tkinter 8.6, giả lập module win32*): 26/26 kiểm tra widget (không vẽ lại khi không đổi, Configure cùng kích thước không vẽ lại, hover chỉ vẽ 1 lần, bấm/nhả ngoài/disabled, Btn3D configure/state, FlowBar xuống dòng 4 hàng ở 420px -> 2 hàng ở 1000px -> 4 hàng lại, `_reflow` lặp không `place` lại, thêm nút/clear, `set_chips` giữ chip, DarkCheck); 11/11 cửa sổ Hẹn Giờ với 40 lịch (1286 widget): `withdraw` khi còn trống, `deiconify` đúng 1 lần khi đã đủ widget, lần MAP đầu đã đủ 1286/1286 widget (bản cũ đã hiện khi mới có 61 widget = hiện dần), lưu 1000x500 rồi mở lại khôi phục đúng, giả lập lỗi giữa chừng vẫn tự hiện; smoke ChipBoard/ToolGroup/CategorySection/auto_notify/popup in-game OK và ảnh chụp xác nhận không còn bóng/bo góc. Đo trong sandbox (Linux, font dự phòng): dựng 420 nút kiểu 1 dòng lịch 1,35s -> 0,20s; dựng cả cửa sổ Hẹn Giờ 40 lịch 1,55s -> 0,68s.
- CHƯA chạy trên Windows/LDPlayer thật. Chưa đổi: góc cửa sổ bo của Windows 11 (do hệ điều hành vẽ, không phải widget), `Tooltip` vẫn dùng `COL_SHADOW` làm màu viền 1px, các cửa sổ popup khác chưa dùng `withdraw` (chỉ Hẹn Giờ theo yêu cầu).

## Đợt mới (2026-10-18, Thế Giới Động Vật: kỹ năng theo luật mới) - patch `animal_skills.patch`, nền = commit b16c57a (sửa `animal_bot.py`, `animal_sim.py`, `gui_manual_steps.py`, `AI_PROGRESS.md`)
- BỎ dùng Gấu chủ động khi >= 8 ô trâu (`bear_bull_cells` nay không có tác dụng, mặc định 0). Kỹ năng CHỈ dùng khi KẸT hết nước hoặc nước sau CHẾT; GẤU được xét đầu tiên (nếu dùng xong còn sống), không có Gấu / Gấu không cứu được thì chọn kỹ năng có giá trị cao nhất trong các loài còn lại.
- `skill_kinds` mặc định "KYPB" (Gấu, Sư tử, Hươu, Voi): BẬT Hươu + Voi. Bước tạo mới từ GUI cũng dùng "KYPB" (bước ĐÃ LƯU từ trước giữ field cũ, cần sửa `skill_kinds`).
- Kỹ năng áp lên CẢ LOÀI (ảnh 3->4: cả 7 sư tử cùng đổi): thêm `skill_apply_kind`, `skill_candidates` nay trả 1 ứng viên mỗi loài.
- SƯ TỬ viết lại (`_lion_extend`): nuốt chuỗi thú cách tối đa 1 ô, chọn phía nuốt nhiều hơn, thêm (1 + số thú nuốt - số ô lấp) ô trống. Kiểm tra: dự đoán từ ảnh 3 khớp 100% bàn đọc từ ảnh 4. Đuôi tự rút 1 ô/hiệp tới 3 ô: chưa mô phỏng (bot đọc lại bàn thật mỗi hiệp).
- Gấu: số hiệp đóng băng không cố định -> `read_freeze_count` đọc chữ xanh trong bong bóng "Ra đông sau khi di chuyển N lần" (thử ảnh thật: đọc đúng 3), đồng bộ lại mỗi hiệp; mặc định 3 nếu không đọc được.
- `animal_sim.py --skill-compare [ván] [depth] [beam] [--kinds=KYPB] [--hard]`: so không kỹ năng | Gấu luôn trước | kỹ năng giá trị cao nhất (hiệp sống TB + điểm TB). `choose_skill` thêm tham số `bear_first` (mặc định True, chỉ đổi khi mô phỏng).
- Tìm nước sâu hơn khi bàn đông: `depth_crowd` (6) khi thú cao tới hàng <= `crowd_row` (4), còn lại dùng `depth`. Đo trên bàn thật: depth 3/4/5 mất 0.1/0.1/0.2s. Mô phỏng bull dày (8 hiệp/con): depth 2 chết 1/5 ván, depth 3 sống 5/5. Mô phỏng KHÔNG tái hiện được cái chết thật (bot depth 2 sống đủ 500 hiệp), nên cần log chết thật để chỉnh tiếp.
- 3 ảnh chết thật (hiệp 324 / 381 / 441): đọc lại bằng bot, mọi nước đều chết (0/27, 0/24, 0/27 nước sống, không nước nào ăn được hàng), bàn đầy 77-79/99 ô, hàng 0 có thú; năng lượng 4470/5000, 4560/6000, 4180/10000 = CHƯA đủ giá kỹ năng nên không cứu được. Bàn thật: trâu ~32% số thanh (dài 2-5), thú 1 ô chỉ ~8%.
- LỖI `read_energy`: khi chưa đủ năng lượng số hiện có chuyển ĐỎ, bản cũ chỉ lấy chữ trắng nên trả None đúng lúc cần biết (`_energy`/`_need` cũ). Nay thử xám 200 -> kênh R 170 -> kênh R 150 (3/3 ảnh trên đọc đúng). `_skill_fail` hụt 3 lần không còn khoá kỹ năng cả ván: mở lại sau 25 hiệp (`_skill_fail_move`).
- Mô phỏng mặc định QUÁ DỄ (45% thú 1 ô): thêm `animal_sim.py --real` (1 ô 30%: bot depth 3 không kỹ năng chết ở hiệp ~307-480, giống ván thật) và `--real-hard` (1 ô 22%). 16 ván mỗi cấu hình, cap 500, không kỹ năng, `--real-hard` (sống TB / đủ 500): depth 3 = 248 / 3 | depth 3 + crowd 6 = 339 / 5 | depth 5 = 341 / 7 (có ván chết hiệp 22) | depth 4 + crowd 7 = 357 / 6 | depth 5 + crowd 7 = 293 / 6 | crowd 6 mở rộng hàng<=6 = 341 / 6 | crowd 8 = 333 / 6. Sai số ~±43 hiệp: tìm sâu khi bàn đông cho +35-40%, sâu hơn nữa không phân biệt được -> giữ depth 3 + depth_crowd 6 + crowd_row 4. Chưa cấu hình nào đảm bảo đủ 500: `--real` depth 3 đủ 500 ở 12/16 ván, thêm crowd 6 là 13/16.
- CHƯA chạy LDPlayer thật. Xem `skill_log.jsonl` (before/pred/after) sau lần dùng Sư tử/Hươu/Voi đầu tiên để đối chiếu.

## Đợt mới (2026-10-17, Võ Hậu Khai Quốc: quái + bắn theo cột + chọn mục tiêu kỹ năng) - patch `vohau_monsters.patch`, nền = commit f6240d7 (sửa `vohau_bot.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng yêu cầu hoàn thiện chế độ Võ Hậu Khai Quốc: (1) kỹ năng cần chọn mục tiêu đang bị KẸT - phải nhấn vào THANH MÁU quái, chọn quái máu nhiều hơn; (2) quái có nhiều đợt, đánh hết quái trên sân thì đợt kế hiện ra; (3) chỉ khối ăn nằm thẳng cột dưới quái mới bắn trúng (ăn 3 ô mà 2 ô dưới quái thì 2 ô trúng, ô còn lại hụt). Người dùng chụp mô tả 5 kỹ năng (tím/đỏ/lam/vàng/lục, xem `SKILLS`).
- `vohau_bot.py`: `Enemy`, `read_enemies` (thanh máu theo màu, tâm = tâm chữ 'a/b', số cột LẺ: quái thường 3, boss 5 `back_cols`; OCR `_ocr_hp_text` thử 3 ngưỡng), `col_weights` (cột có quái 1 + `w_focus`x(1-tỉ lệ máu), cột không quái `w_miss`; chồng nhau `overlap`='front'), `pick_target`; `resolve`/`apply_swap` nhận `weigh`+`acc` (cộng trọng số màu x cột của từng khối thường bị ăn, kể cả bị bom/mũi tên nổ), `eval_result`/`plan_moves(colw=...)`. Không đổi tên/chữ ký cũ (tham số mới đều có mặc định).
- Chọn mục tiêu: `_resolve_target(frame, kind)` nhấn vào thanh máu quái nhiều máu nhất (điểm nhấn đổi mỗi lần: thanh -> 1/4 trái thanh -> thân quái -> quái khác -> `monster_xy`), `target_tries` mặc định 2 -> 4; vẫn tối thì nhấn lại thẻ huỷ (`cancel_stuck`). Dùng lần đọc quái gần nhất (`self.enemies`) vì khung tối có thể mất thanh máu.
- Tung kỹ năng: `_hero_kinds` khoá màu nghề ở lần đọc đầu ra đủ 5 màu khác nhau (đọc biểu tượng góc thẻ SAI trên 2/7 ảnh: tím->đỏ, lục->không rõ); `_want_cast` (hồi máu chỉ khi ai đó < `heal_below` hoặc đã chết; R/O chờ `wave_wait_s` khi không thấy quái), `cast_order` 'BPORG'; chống kẹt nhấn thẻ: nghỉ gấp đôi nếu nhấn lại mà thanh vẫn đầy, tối đa 3 lần nhấn liền rồi bắt buộc đi 1 nước.
- Field mới của bước `auto_vohau` (tất cả tuỳ chọn): `w_miss w_focus overlap back_cols ocr_hp target_kinds need_enemy_kinds cast_order heal_below wave_wait_s cancel_stuck hero_kinds`. CLI `python vohau_bot.py anh.png` in thêm quái + trọng số cột; chế độ test log quái/mục tiêu/trọng số cột.
- Test: 7 ảnh người dùng gửi (720x1280): đọc đúng chữ máu cả 3 quái ở đợt 2 (vd 2174/7200, 12902/14400, 3546/7200) và quái đơn 4776/17976 ở màn 1-1; `apply_swap` ăn RRR có 2 ô dưới quái cho trọng số 2.15 (=1+1+0.15) đúng ví dụ người dùng; mô phỏng ADB giả: thẻ lam tung trước, nghề cam nhấn đúng thanh máu boss rồi đổi điểm nhấn, kẹt hẳn thì nhấn lại thẻ huỷ; chạy `run()` test + thật 2 nước không lỗi.
- CHƯA thử trên LDPlayer thật. CÒN ĐOÁN: quái chồng cột ai ăn đạn (`overlap`); boss luôn 5 cột; đạn bắn trúng quái khi ô ăn nằm dưới toàn bộ bề rộng thanh máu; chữ 'x2/x3' cạnh quái chưa dùng (không chắc là số đợt hay số lượt quái đánh), số đợt 'Đợt a/b' chưa đọc; có kỹ năng cần chọn thứ khác ngoài quái thì chưa xử lý; màu nghề khoá 1 lần (đổi đội hình giữa chừng cần chạy lại bước).

## Đợt mới (2026-10-15, nút kéo thả cho Sắp Xếp Hành Động + Nhóm Hành Động) - patch `arrange_chips.patch`, nền = commit 52bfc63 (sửa `dashboard_widgets.py`, `dashboard_tasks.py`, `dashboard_groups.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng yêu cầu: '🔀 Sắp Xếp Hành Động' phải là các NÚT kéo thả sắp xếp được, các Mục và Nhóm cũng thế (trước: dòng có tay cầm ⠿ + ô gõ tên; Nhóm Hành Động đổi thứ tự bằng ⬆/⬇).
- Widget mới `ChipBoard` (`dashboard_widgets.py`): bảng nhiều khung Mục, mỗi khung 1 `FlowBar` chip. KÉO chip: đổi chỗ trong khung hoặc thả sang khung khác = chuyển Mục (thanh vàng chỉ chỗ chèn, khung đích viền vàng, bản sao chip bay theo con trỏ, chip nguồn xám đi; thả vào Mục trống được). KÉO nút xanh tên Mục (⠿ 📁 ...): đổi thứ tự cả khối Mục. Bấm đúp / chuột phải chip hoặc ✏ ở Mục = đổi tên; ✕ chỉ hiện ở Mục TRỐNG. Tự cuộn khi rê sát mép trên/dưới (`scroll_canvas`). Widget chỉ hiển thị: người gọi giữ dữ liệu, nhận `on_move_chip(si, ti, dsi, dti)` (dti tính SAU khi bỏ nguồn) / `on_move_section(src, dst)` / `on_rename_*` / `on_delete_section` rồi gọi lại `set_sections`. Import thêm `COL_ACCENT` từ dashboard_theme.
- `_open_arrange_tasks_dialog` (`dashboard_tasks.py`): viết lại bằng `ChipBoard` trên danh sách `secs` = [{name, entries}] thay cho `flat` + tay cầm ⠿ + ô gõ. Giữ NGUYÊN logic Lưu: `_apply_task_file_renames` (đổi tên Hoạt Động đổi luôn tên file .json), gộp Mục trùng tên, gán `muc`/`thu_tu`, `_muc_order_override`, `_save_settings`, `save_registry`, `reload_tasks`. Đổi tên qua `simpledialog.askstring` (đã theme). Bỏ `bind_all('<MouseWheel>')` ở cửa sổ này vì `wheel_scroll` đã lo lăn chuột (tránh đè nhau). Mục mới '➕ Mục Mới' + 'Đóng (không lưu)' như cũ.
- `_open_group_manager` (`dashboard_groups.py`): thêm thanh 'Thứ tự Nhóm' dùng `ChipOrderBar` (mỗi Nhóm 1 nút, giữ + rê để đổi chỗ, lưu ngay, tooltip = số bước); thanh tự cập nhật khi đổi tên/thêm/xoá Nhóm. Đã BỎ cột ⬆/⬇ ở từng dòng (thay bằng kéo thả); hàm `_move_group` vẫn còn nguyên tên.
- Test (Xvfb, `event_generate` giả lập chuột thật): chip sang Mục khác ra đúng vị trí chèn; đổi chỗ cùng Mục (thả sau chip cuối); kéo Mục lên ĐẦU (chỉ số 0 - đã sửa lỗi `if not tgt` làm bỏ qua chỉ số 0); thả vào Mục trống; đổi tên bằng chuột phải; Lưu ra đúng `muc`/`thu_tu`/`_muc_order_override`; kéo Nhóm cuối lên đầu lưu đúng thứ tự. Import riêng `dashboard_widgets`/`dashboard_tasks`/`dashboard_groups` OK; CHƯA chạy cả `DashboardApp` (sandbox Linux thiếu `win32gui`) - 2 cửa sổ được test bằng lớp giả chỉ chứa Mixin tương ứng. CHƯA thử trên Windows/LDPlayer thật (bấm đúp + cảm giác kéo trên Windows có thể cần chỉnh `ChipBoard.DRAG_PX`); bấm đúp chưa kiểm bằng script (Tk không cho giả lập Double) nên đã thêm chuột phải để chắc chắn đổi tên được.
- CÒN dạng checkbox/tay cầm (chưa yêu cầu): cột ☑ chọn giả lập trong cửa sổ soạn Sự Kiện, '⚙ Giả Lập Tự Bật', danh sách TK trong 'Danh Sách Tuỳ Chỉnh', cửa sổ Quản Lý Tài Khoản (⬆️/⬇️ đổi dòng).

## Đợt mới (2026-10-15, chip kéo thả + sửa tick giả lập Sự Kiện) - nút kéo thả đổi thứ tự ở popup chọn Hoạt Động/Tài Khoản; giả lập chọn chạy Sự Kiện được LƯU + hiển thị rõ (patch `event_chips.patch`, nền = commit 2359042; sửa `dashboard_widgets.py`, `dashboard_dialogs.py`, `dashboard_tasks.py`, `dashboard_event.py`, `dashboard_ui.py`, `dashboard.py`, `dashboard_emulators.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng yêu cầu: (1) các chỗ SẮP XẾP hành động / CHỌN tài khoản để chạy phải là dạng NÚT, KÉO THẢ được như '▶ Chạy Ngay' (Chọn Hành Động Để Chạy); (2) lỗi Hành Động Sự Kiện: tick giả lập để chạy Sự Kiện, đóng cửa sổ/tắt rồi bật lại thì MẤT tick, và không biết đang chọn giả lập nào để chạy.
- Widget mới `ChipOrderBar` (`dashboard_widgets.py`, kế thừa `FlowBar`): các chip `RoundedButton` tự xuống dòng; BẤM nhanh = `on_click(vị_trí)`, GIỮ + RÊ tới chip khác rồi nhả = `on_reorder(nguồn, đích)` (nguồn chiếm chỗ của đích, chip đích tô xanh dương khi rê, bấm không bị chạy nhầm sau khi kéo); gọi `set_chips(texts, tips)` để dựng lại. Callback gọi bằng `after_idle`.
- `_open_task_picker` (`dashboard_tasks.py`, '▶ Chạy Ngay'): 'Danh sách chạy' dùng `ChipOrderBar` -> kéo thả đổi thứ tự được (trước chỉ bấm để bỏ).
- `_open_multi_select_dialog` (`dashboard_dialogs.py`): tham số `button_mode` đổi MẶC ĐỊNH False -> True (giữ nguyên tên/tham số; `button_mode=False` vẫn ra checklist + cột phải kiểu cũ). Ở button_mode cột phải '▶ Thứ tự chạy' cũng là `ChipOrderBar` (kéo thả đổi thứ tự, bấm 1 nút để bỏ ĐÚNG bản ở vị trí đó - dùng `_remove_at_pos`, an toàn khi `allow_duplicates`). Tất cả nơi gọi (Chọn TK xoay vòng ở Hẹn Giờ/Gán giả lập-TK, soạn chuỗi bước Hành Động Cuối/Sự Kiện/Nhóm Hành Động qua `_open_steps_editor`) tự chuyển sang dạng nút. Có dòng gợi ý cách kéo.
- Lỗi Sự Kiện (`dashboard_event.py`): tick ở 'Soạn Hành Động Sự Kiện Theo Giả Lập' (`pick_vars`) trước là biến tạm tạo mới mỗi lần mở cửa sổ nên mất tick; nút '▶ Bắt Đầu Sự Kiện' lại chạy theo ô tick ở THANH GIẢ LẬP (khác chỗ) nên không biết giả lập nào chạy. Sửa: tick được lưu vào `self._event_selected_indexes` (khoá `event_selected_emulators` trong `dashboard_settings.json`, ghi ở `dashboard.py::_save_settings`, đọc ở `dashboard_ui.py`); `start_event_action` dùng `_event_emulators_to_start()` = giả lập đã chọn ở đây (chưa chọn gì/không khớp -> dùng tick ở thanh Giả Lập như cũ). Thêm dòng '🎯 Chọn chạy Sự Kiện: ... · 🟢 ĐANG CHẠY NỀN: ...' (`lbl_event_selected`, `_event_selected_summary_text`) ở thẻ HÀNH ĐỘNG SỰ KIỆN và trong cửa sổ soạn; dòng giả lập đang chạy nền có 🟢. Nút đổi chữ thành '▶ Bắt Đầu Sự Kiện (Giả Lập Đã Chọn)'.
- Thanh Giả Lập (`dashboard_emulators.py::refresh_emulators`): quét lại (vd sau Tắt/Bật giả lập) GIỮ trạng thái tick cũ theo TÊN giả lập (trước đặt lại: giả lập đang tắt luôn mất tick); chỉ giả lập mới dùng mặc định cũ. Quét xong cập nhật tên ở dòng '🎯 Chọn chạy Sự Kiện'.
- Sửa lỗi phụ có sẵn: lúc ĐÓNG cửa sổ soạn Sự Kiện, `<Destroy>` -> `_commit_all_rest` ném `TclError` (ô nhập/nhãn đã bị huỷ) nên bước lưu nghỉ riêng cuối cùng bị bỏ dở; bọc try/except `tk.TclError` ở `_commit_rest`, `_refresh_rest_summary`, `_refresh_event_action_summary`.
- Test (Xvfb, giả lập thao tác chuột thật bằng `event_generate`): kéo chip A->vị trí 3 ra [B,C,A,D] và không chạy nhầm lệnh bấm; popup chọn Tài Khoản chọn 5,1,3 rồi kéo -> Lưu đúng thứ tự; Dashboard thật khởi động + `_open_task_picker` kéo thả đúng; cửa sổ Sự Kiện: tick Kyle+LD2, đóng, mở lại vẫn tick, Bắt Đầu chạy đúng 2 giả lập đó; quét lại giữ tick. CHƯA chạy trên Windows/LDPlayer thật (con trỏ/cảm giác kéo trên Windows có thể cần chỉnh `ChipOrderBar.DRAG_PX`).
- CÒN dạng checkbox (chưa đổi, chưa được yêu cầu): cột ☑ chọn giả lập trong cửa sổ soạn Sự Kiện, '⚙ Giả Lập Tự Bật', danh sách TK trong 'Danh Sách Tuỳ Chỉnh', cửa sổ Quản Lý Tài Khoản (⬆️/⬇️ đổi dòng), 'Sắp Xếp Hành Động' (tay cầm ⠿ kéo dòng).

## Đợt mới (2026-10-15, PHS bản 4) - `auto_phs`: kéo nhiều cách (có `sendevent`) + học món mới rơi + hạ `hole_weight` (patch `phs_v4.patch`, nền = commit 246c3b7; sửa `phs_bot.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Nền 246c3b7 của `phs_bot.py` là bản CŨ (chỉ 1 cách kéo `hold`, chưa có `_fix_steps`/`hole_weight`), nên patch này gồm cả phần kéo nhiều cách + ảnh chẩn đoán + sửa OCR bước (từ drag2) lẫn phần mới. Người dùng báo kéo không ăn (4 điểm thả đều hụt) và bot hay ấn tăng cấp.
- Kéo: `drag_methods` mặc định ["sendevent", "hold", "swipe", "dnd"]. `sendevent` (`build_drag_cmds`, `PhsBot._gesture_sendevent`): cả cú kéo là 1 lệnh `adb shell "sendevent ...; sleep ...; ..."` (như zoom 2 ngón, dò thiết bị bằng `adb._get_touch_device()`), canh giờ ngay trong giả lập; không dò được thì rơi về `hold`. Không cách nào làm bàn đổi sau `drag_tries` (6) lần -> tắt kéo. Chưa thử trên LDPlayer thật; chụp `debug_phs/drag_mid_*.png` giữa lúc kéo.
- Sau ảnh `drag_mid_110622.png` của người dùng (món cấp 3 được nhấc lên - ô gốc trống - nhưng chỉ nằm ở ô bên cạnh chứ KHÔNG ở khay; điểm thả (490,330) sát mép trên khay): `sendevent` đổi thành 2 lệnh (nhấn+di chuyển -> chụp ảnh khi ngón còn đặt trên màn hình -> giữ `drag_hold_ms` -> lệnh nhả) thay vì luồng + ước lượng giờ; ảnh `drag_*.png` giờ VẼ cấp đọc được từng ô, vòng xanh lá = ô kéo, vòng xanh dương = điểm thả, đường vàng = đường kéo; log "cú kéo ... mất thực tế X s (dự định Y s)"; thêm điểm thả giữa khay (500,372),(420,372),(590,372); `drag_tries` 8; log ấn thêm "gộp ngay +X" (doanh thu dự đoán của chính nước đó) để đối chiếu với game. Nguyên nhân ngón không tới khay CHƯA rõ.
- Mô phỏng 8 ván x 4 vòng x 7 bước (bàn 5x5, món rơi min..min+2, bot không biết phân bố): `hole_weight` 0.3 -> 155k, 0.0 -> 169k => mặc định 0. `pot_weight` 0.2 / `discount` 0.92 vẫn tốt nhất. `beam_scenarios` (mô phỏng món rơi, 3 kịch bản) KHÔNG hơn rõ rệt (3 ván: 151k vs 161k, chậm ~5x) nên `scenarios` mặc định 0.
- `learn_refill`: so bàn dự đoán với bàn thật để đếm cấp món mới rơi, log phân bố mỗi 20 mẫu.
- Field mới: `scenarios`, `sim_refill`, `learn_refill`, `drag_methods`, `drag_pick_ms`, `drag_slow_ms`, `drag_tries`, `hole_weight`, `refill_level`.

## Đợt mới (2026-10-14, candy v3) - `auto_candy`: ưu tiên mũi tên+mũi tên > mũi tên+bom > ... ; L/T = mũi tên; bàn "đứng yên" chịu được hoạt ảnh bom/mũi tên; đọc thanh trái tim (patch `candy_bot_v3.patch`, ÁP SAU `candy_bot_v2.patch`; sửa `candy_bot.py`, `AI_PROGRESS.md`)

Phản hồi người dùng sau khi chạy: (1) thanh trái tim "7/8" trên đầu là số nước còn lại/tối đa (không quan trọng lắm); (2) bánh bị bom/mũi tên xoá có tính vào đơn; (3) bánh rơi ngẫu nhiên; bot đi chưa tối ưu: có 2 mũi tên cạnh nhau mà không ăn, lại đi mũi tên với bánh -> yêu cầu ưu tiên mũi tên+mũi tên > mũi tên+bom > mũi tên/bom+bánh; bàn không bao giờ "đứng yên" vì bom/mũi tên luôn có hoạt ảnh; thêm L/T = mũi tên.
- Ưu tiên cứng trong `candidate_moves` (`move_tier`, `tier_bonus`): hễ có nước dùng bánh đặc biệt thì chỉ giữ thứ bậc cao nhất (AA 4 > XA 3 > XX 2 > đặc biệt+bánh 1) + thưởng `w_aa/w_xa/w_xx`, cuối đoạn mô phỏng thưởng 2 bánh đặc biệt nằm cạnh nhau (`pair_bonus`, `w_pair`) -> kiểm tra: ảnh có 2 mũi tên (3,3)-(4,3) cạnh nhau, bot chọn kéo ghép 2 mũi tên (trước đó chọn mũi tên với kẹo).
- `resolve`: hình L / T (đoạn ngang >= 3 và đoạn dọc >= 3 cùng loại chung 1 ô) sinh MŨI TÊN ở ô giao (đã thử bàn tay: L và T đều ăn 5 bánh + sinh 1 'A').
- Nhận diện bàn: `classify_cell` cho bom/mũi tên lệch tới 0.40 nếu rõ ràng gần đặc biệt hơn bánh thường; `_stable_read` + `_merge_reads`: bánh thường phải giống hệt, ô đặc biệt đọc khi X khi A khi '?' vẫn tính là ổn định (nhấp nháy thì chụp thêm tới 4 lần rồi bỏ phiếu), cho phép tối đa 3 ô '?' cố định. Đã thử bằng khung ảnh nhái hoạt ảnh (dán bom lên mũi tên, làm tối, xoá ô): đều ổn định sau 2-3 lần chụp, đọc đúng loại theo đa số.
- Đọc thanh trái tim: `read_moves` (lọc chữ màu kem theo độ sáng + tesseract) -> bot dùng a làm số nước còn lại (field `read_moves`, mặc định true; ảnh có dòng thông báo che thì không đọc được -> tự đếm). OCR đơn hàng: tesseract hay mất dấu '/' ("11/20" -> "1120") -> `_split_ab` tách lại (11, 20); thử trên ảnh mới: đơn bánh quy 11/20 -> còn 9, trái tim 7/8.
- Ván giả sau thay đổi: cần 36+36+36, tham lam 15/20 xong đơn, Monte Carlo 0.4s/nước 9/10. CHƯA chạy LDPlayer thật.

## Đợt mới (2026-10-14, candy v4) - `auto_candy`: SỬA hướng combo bom+mũi tên và chọn chiều kéo tránh hụt ở mép (patch `candy_bot_v4.patch`; sửa `candy_bot.py`, `AI_PROGRESS.md`)

Người dùng: kéo bom vào mũi tên chưa tối ưu - kéo từ hàng 2 xuống hàng 1 (hàng mép) thì nổ MẤT 1 hàng, kéo từ hàng 1 lên hàng 2 thì được đủ 3 hàng (không sát mép). => 3 đường của combo bom+mũi tên xếp liền nhau THEO CHIỀU KÉO (kéo dọc = 3 HÀNG + 1 cột; kéo ngang = 3 CỘT + 1 hàng), tâm là ô ĐÍCH. Trước đó mình hiểu ngược (kéo ngang = 3 hàng) nên chọn sai chiều kéo.
- `_combo_cells`: đổi hướng như trên (2 mũi tên = 3 hàng + 3 cột và 2 bom = 5x5 vẫn tâm tại ô đích, cũng hụt ở mép). `candidate_moves` vốn đã thử cả 2 chiều kéo cho cặp đặc biệt-đặc biệt nên giờ tự chọn chiều không bị hụt.
- Kiểm tra bàn tay (bom ở hàng 4, mũi tên ở hàng đáy 5, cùng cột): kéo bom xuống hàng đáy ăn 18 ô, kéo mũi tên lên hàng 4 ăn 24 ô; bot xếp hạng nước kéo mũi tên lên đầu. Kéo ngang cũng vậy: vào ô sát mép cột ăn 15, vào ô cách mép 1 ô ăn 20.
- Lưu ý: số "kéo ngang 22 / kéo dọc 20" ở mục candy v2 là theo hướng cũ (sai), đã thay bằng hướng mới.

## Đợt mới (2026-10-14, PHS điểm thả) - `auto_phs`: kéo bán thả ở QUẦY ĐIỆN THOẠI (phía trên nút Mở tiệm) + ô khoá kéo được (patch `phs_drop.patch`, ÁP SAU `phs_remove.patch` (đã commit ddf8b34); sửa `phs_bot.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng xác nhận: (1) kéo tốn 1 bước, ưu tiên kéo món cấp cao hoặc kéo để tạo nhiều nước ăn; (2) ô khoá cũng kéo được; (3) thả vào khu quầy điện thoại PHÍA TRÊN nút Mở tiệm (không phải chính nút), kéo lúc nào cũng được khi còn bước, hết bước (tiệm sáng) thì không kéo được.
- Điểm thả đổi từ nút Mở tiệm (`SHOP_BTN`, vẫn dùng cho `shop_ready`) sang `SHOP_DROP_CANDIDATES` = [(640,350), (640,300), (640,250), (600,300)] (toạ độ ảnh 720x1280). Toạ độ chính xác CHƯA đo (chưa có ảnh): bot thử lần lượt, lần kéo nào làm bàn đổi thì nhớ điểm đó (`_drop_ok`, `_drop_idx`) và dùng tiếp; thử hết mà không lần nào đổi thì TẮT kéo + log cảnh báo (`_drop_tries`); khi điểm thả đã đúng thì lỗi kéo từng ô xử lý như cũ (thử lại 1 lần, 2 lần chặn ô, 3 ô thì tắt). Field mới `drop_xy` [x, y] chốt 1 điểm cố định. Chế độ TEST/debug: ảnh `debug_phs/` có chữ thập xanh "tha" đánh dấu điểm thả (`save_debug(..., drop=)`, tham số mới ở cuối) để người dùng đối chiếu bằng mắt; `python phs_bot.py anh.png` cũng vẽ.
- `remove_locked` mặc định true (trước false): ô khoá vẫn KHÔNG ấn được (`gen_taps`) nhưng kéo bán được (`gen_removes`, `apply_remove` xoá khoá).
- Ưu tiên kéo cấp cao / tạo nước ăn: không cần sửa thuật toán - `beam_search` đã chấm kéo = +V(cấp) tức thì + hiệu quả món phía trên rơi xuống (gộp dây chuyền được mô phỏng); `pot_weight` 0.2 quyết định lúc nào để dành.
- Hết bước thì không kéo: bot đã dừng khi số bước = 0 hoặc tiệm sáng (không đổi).
- Test (game giả có vùng thả cấu hình được): điểm đầu đúng -> kéo ngay; chỉ điểm thứ 3 đúng -> tự xoay 2 lần rồi dùng được; không điểm nào đúng -> tự tắt kéo sau khi thử hết (bot vẫn ấn bình thường); `drop_xy` chốt điểm; ô khoá kéo được/ấn không được. CHƯA chạy LDPlayer thật - cần người dùng gửi ảnh màn chơi (hoặc toạ độ quầy điện thoại) để chốt điểm thả mặc định.

## Đợt mới (2026-10-14, PHS kéo bán) - `auto_phs`: thêm hành động KÉO 1 ô vào nút Mở tiệm để bán + bảng giá trị chính thức V(1..9) (patch `phs_remove.patch`, ÁP SAU `phs_settle.patch` (đã commit 47d7ea5); sửa `phs_bot.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng bổ sung luật: kéo 1 ô vào ô Mở tiệm thì ô đó bị loại, điểm bằng với gộp ra món đó (cấp 1 = 10, 2 = 31, 3 = 64, 4 = 177, 5 = 354, 6 = 614, 7 = 979, 8 = 1477, 9 = 2141...); mở tiệm xong bàn không đổi nên có thể dựng bàn cho ván sau, không cần ăn hết.
- Bảng giá trị: `V_KNOWN` = {1: 10, 2: 31, 3: 64, 4: 177, 5: 354, 6: 614, 7: 979, 8: 1477, 9: 2141}. Hai số cũ NỘI SUY sai: V(4) 136 -> 177, V(5) 289 -> 354 (ảnh hưởng cả điểm gộp `(n-2) x V(L+1)`). Cấp >= 10 ĐOÁN: hiệu V(k)-V(k-1) nhân 1.33/cấp (`V_DIFF_GROWTH`; V(10) ~ 3024). `Rules.V(1)` = 10 (trước 0). `merge_values` vẫn ghi đè từ V(2).
- Hành động mới: `gen_removes`, `apply_remove` (ô biến mất, +V(cấp), món phía trên rơi, gộp dây chuyền), `gen_actions`, `apply_action`; hành động trong kế hoạch: ấn = `(hàng, cột)`, kéo = `(hàng, cột, "x")` - `beam_search` thử cả hai, `save_debug` vẽ kéo màu cam. Bot kéo bằng `adb.swipe_px` từ tâm ô tới `SHOP_BTN` (field `drag_ms`, 450). `beam_search(..., no_remove=())` thêm tham số cuối (không đổi tham số cũ).
- Kiểm tra tác dụng: kéo mà bàn + số bước không đổi -> thử lại 1 lần; 2 lần liền thì không kéo ô đó nữa (`_blocked_rm`); 3 ô khác nhau đều thất bại thì TẮT kéo trong bước đó + log cảnh báo (nghi sai toạ độ nút Mở tiệm; mỗi bước `auto_phs` mới bắt đầu thử lại từ đầu).
- Field mới (tuỳ chọn, giao diện không cần sửa): `allow_remove` (true; false = chỉ ấn như bản cũ), `remove_locked` (false), `drag_ms` (450). `pot_weight` mặc định: 0.2 khi `allow_remove`, 0.05 khi không (trước 0.05 chung) - vì bàn giữ nguyên giữa các vòng nên món trên bàn có giá trị để dành.
- Test (game giả có hoạt ảnh + kéo): chỉ ấn 40.7k -> có kéo 63.0k (5 vòng, 1 ván); bot kéo/ấn đúng toạ độ, 0 cú bị bỏ qua lúc hoạt ảnh; kéo không có tác dụng -> bot tự tắt sau 3 ô. Mô phỏng thuần 16 ván x 8 vòng (bàn giữ nguyên giữa các vòng): chỉ ấn 62.9k; kéo + `pot_weight` 0.05 -> 89.6k, 0.20 -> 91.3k (tốt nhất), 0.40 -> 85.6k, 0.60 -> 80.0k, 0.80 -> 55.2k (để dành quá nhiều thì bỏ phí bước). `beam_search` mặc định (depth 6, beam 120) ~0.47s/lần (trước ~0.13s vì số hành động gấp đôi). CHƯA chạy LDPlayer thật.
- CÒN HỎI/ĐOÁN: (1) kéo có tốn 1 bước như ấn không (bot đang coi là có, đọc lại số bước mỗi vòng nên nếu miễn phí thì chỉ lệch kế hoạch); (2) ô khoá có kéo được không (đang coi là không); (3) kéo khi số bước = 0 có được không (bot dừng ở 0 như cũ); (4) toạ độ nút Mở tiệm `SHOP_BTN` (640, 435) có nhận thả kéo không; (5) V cấp >= 10.

## Đợt mới (2026-10-14, PHS chờ bàn) - `auto_phs`: CHỜ BÀN ĐỨNG YÊN sau mỗi lần ấn + ưu tiên nước ĂN ĐƯỢC + phát hiện ấn không có tác dụng (patch `phs_settle.patch`, áp thẳng lên origin/main 3f5b985; sửa `phs_bot.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Lỗi người dùng báo: bot "ấn lung tung, ấn mà không ăn được"; yêu cầu ấn xong phải chờ bàn dừng (các nước ăn có hoạt ảnh) mới tính và ấn tiếp.
- Nguyên nhân 1: sau mỗi lần ấn chỉ `sleep(tap_wait=0.9)` cố định rồi chụp + tính + ấn tiếp -> hoạt ảnh gộp/rơi/sinh món (nhất là gộp dây chuyền, mỗi lần ~1s+) còn đang chạy: bàn đọc sai (ô trống/ô lạ) và cú ấn lúc game bận bị game bỏ qua. Sửa: `_wait_stable(min_wait)` chụp liên tục tới khi `settle_reads` lần đọc liên tiếp cho cùng 1 bàn (cấp + khoá) VÀ ảnh vùng bàn lệch <= `pix_thr` (`board_roi`, `roi_diff`); còn ô trống (đang rơi) đòi gấp đôi; hoạt ảnh nhỏ lặp mãi thì cho qua khi bàn đọc giống nhau thêm 4 lần mà không còn ô trống; hạn chờ `settle_max` giây KỂ TỪ LẦN BÀN ĐỔI GẦN NHẤT (chuỗi gộp dây chuyền dài vẫn chờ hết) và trần cứng `settle_hard`. `run()` luôn chờ yên trước khi đọc số bước/tính nước; bàn chưa đọc được (màn hoạt ảnh "Đang mở tiệm"...) cũng được chờ thay vì bị tính vào `lost_limit` quá sớm (trước đây có thể kết thúc nhầm giữa hoạt ảnh).
- Nguyên nhân 2: `evaluate()` thưởng "tiềm năng" mỗi lần tăng cấp (`pot_weight` 0.3) quá lớn so với doanh thu gộp thật -> beam search ưu tiên ấn tăng cấp ô lẻ thay vì ăn nhóm nhỏ. Sửa: `pot_weight` mặc định 0.05; `Rules.discount` (0.92) nhân doanh thu gộp theo số nước đã ấn trước lúc ăn (ăn sớm chắc hơn vì sau mỗi lần ăn rơi món NGẪU NHIÊN); `Rules.near_bonus` (0.05) thưởng 2 ô kề nhau hơn kém đúng 1 cấp (ấn ô thấp 1 lần là thành cặp). `beam_search` vẫn trả doanh thu THẬT (không chiết khấu).
- Phát hiện ấn không có tác dụng: sau khi bàn yên mà bàn + số bước đều không đổi -> chờ thêm 1s đọc lại; vẫn không đổi thì ấn lại 1 lần; 2 lần liền không đổi thì ô đó bị chặn (`_blocked`, tính như ô khoá trong `_planning_board`) tới khi ô đổi cấp (ví dụ ô khoá mà bot không nhận ra). Cả 2 dấu hiệu (bàn + số bước) phải cùng không đổi mới tính là hỏng, để OCR đọc sai số bước không làm ấn đúp.
- Field mới của bước `auto_phs` (đều tuỳ chọn, giao diện KHÔNG cần sửa): `settle_max` (6), `settle_hard` (60), `settle_reads` (4), `settle_gap` (0.25), `pix_thr` (2.0), `discount` (0.92), `near_bonus` (0.05); `tap_wait` đổi nghĩa thành nghỉ TỐI THIỂU sau ấn (mặc định 0.6, trước 0.9); `pot_weight` mặc định 0.3 -> 0.05. Không đổi tên/xoá hàm, biến, tham số cũ (tham số mới của `PhsBot.__init__` thêm ở CUỐI).
- Test (ADB giả + game giả có hoạt ảnh + đồng hồ ảo, mẫu cấp giả; hoạt ảnh mỗi lần gộp = ô biến mất 0.4s -> món rơi 0.4s -> món mới 0.4s, cú ấn lúc đang hoạt ảnh bị bỏ qua): bản CŨ (HEAD) 124 cú ấn bị bỏ qua / 48 cú có hiệu lực mỗi ván; bản MỚI 0 cú bị bỏ qua. Qua `run_auto_phs_step` với hoạt ảnh 0.4s/0.6s và có dừng 0.5s giữa các lần gộp dây chuyền: 0 cú bị bỏ qua. Ca cực đoan (pha 0.7s + dừng 0.6s giữa các lần gộp) vẫn lọt ấn sớm -> tăng `settle_reads`/`settle_gap`. So chính sách chấm điểm (40 ván x 8 vòng, không dựng ảnh): doanh thu TB 74.3k -> 77.8k (+4.6%), tỉ lệ cú ấn ăn được 55.9% -> 63.9%. Ảnh có nhiễu liên tục vẫn đi tiếp (không treo), màn hình không phải bàn kết thúc nhanh, `test: true` vẫn không bấm, `should_stop` dừng được giữa chừng, ô "khoá ngầm" bị chặn sau 2 lần.
- CHƯA chạy LDPlayer thật: thời gian hoạt ảnh thật của game chưa đo (nếu bot vẫn ấn sớm lúc chuỗi gộp dài, tăng `settle_reads`/`settle_gap`; nếu chờ quá lâu mà bàn có hiệu ứng lấp lánh chạy mãi, tăng `pix_thr`). Mỗi lần ấn giờ tốn thêm ~1s chờ bàn yên. Vẫn CÒN ĐOÁN như đợt trước: V(4)/V(5), món kết quả gộp, món khoá có gộp được không, cấp 8+ chưa có mẫu ảnh.

## Đợt mới (2026-10-14, PHS) - Thêm bot `auto_phs` (Điện Thoại PHS Mạnh) theo luật người dùng cung cấp (patch `phs_full.patch`, áp thẳng lên origin/main; thêm `phs_bot.py`, `templates/phs_lv1..7.png`, `templates/phs_lock.png`; sửa `logic_engine.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Game gộp điện thoại bàn 5x5: ấn 1 ô = +1 cấp (ô khoá không ấn được); nhóm n >= 3 món cùng cấp nối liền NGANG/DỌC (không chéo) gộp thành cấp + n - 2; ô trống được món phía trên rơi xuống theo cột, trên cùng rơi món ngẫu nhiên; cửa hàng cấp 2 món cấp 1..8, cấp 4 món cấp 3..10 (nhóm cấp tối đa bị ăn thì biến mất); doanh thu gộp: ra món cấp 2 = 31, cấp 3 = 64, cấp 6 = 614, nhóm n món cấp L cho (n-2) x V(L+1) (4 cái cấp 1 = 31+31, 4 cái cấp 2 = 128). Người dùng tự Mở tiệm: bot KHÔNG bấm Mở tiệm, hết bước hoặc không còn ô ấn được thì DỪNG.
- `phs_bot.py`: nhận diện cấp từng ô bằng NCC với mẫu `templates/phs_lv<N>.png` (che góc khoá + ô số; ô không khớp = ô lạ, không ấn, lưu `debug_phs/unknown_*.png`), khoá bằng `phs_lock.png`, đọc "Số bước"/cấp cửa hàng bằng pytesseract, nút Mở tiệm sáng bằng độ bão hoà; `Rules.V(k)` (V4=136, V5=289 NỘI SUY, V7+ ngoại suy x2.126), `resolve_merges` (gộp -> `_gravity` -> gộp tiếp), `apply_tap` trả (bàn, doanh thu), `beam_search` tối đa tổng doanh thu gộp + chút tiềm năng bàn (`pot_weight`, `pair_bonus`; mặc định `depth` 6, `beam` 120, ~0.3s); cấp món min/max theo cấp cửa hàng (`default_level_range`: min = cấp-1, max = cấp+6, suy từ 2 mốc; field `shop_level`/`min_level`/`max_level` ghi đè); mỗi vòng ấn nước đầu rồi chụp lại. `python phs_bot.py anh.png` kiểm nhận diện + kế hoạch, `--add-level N hàng cột` / `--add-lock hàng cột` thêm mẫu.
- Giao diện: "🎮 Mini Game" có thêm "📱 Auto Điện Thoại PHS" (hỏi THẬT/TEST), chuột phải vào bước đổi THẬT <-> TEST (`_toggle_auto_phs_test`), danh sách bước hiển thị tên + nhãn TEST. `logic_engine.py` nhận action `auto_phs` -> `run_auto_phs_step`.
- Test: 5 ảnh 720x1280 của người dùng nhận đúng bàn/khoá/số bước/cấp cửa hàng; ảnh "Đang mở tiệm" và popup "Mở tiệm thành công" bị loại (không phải bàn); unit test gộp (62/128/614), gộp + rơi theo cột, nhóm cấp 8 biến mất, ô khoá không ấn được; ADB giả: ấn đúng toạ độ ô, hết bước thì dừng không bấm gì. CHƯA chạy LDPlayer thật.
- CÒN ĐOÁN: V(4)/V(5), doanh thu khi nhóm cấp tối đa biến mất (ngoại suy, rất lớn), vị trí món kết quả (ô vừa ấn), món khoá có gộp được không, cấp 8+ chưa có mẫu ảnh.

## Đợt mới (2026-10-14, candy v2) - `auto_candy`: thuật toán MONTE CARLO nhìn sâu + luật sinh bom/mũi tên + đơn giới hạn 10 nước (patch `candy_bot_v2.patch`, ÁP SAU `candy_bot_full.patch`; sửa `candy_bot.py`, `PROJECT_CONTEXT.md`, `AI_PROGRESS.md`)

Người dùng bổ sung luật: ăn 4 bánh -> sinh BOM, ăn 5 -> sinh MŨI TÊN, không có bánh đặc biệt nào khác sinh ra; bánh rơi xuống ngẫu nhiên; mỗi đơn giới hạn 10 NƯỚC; xong đơn có đơn mới. Yêu cầu: tối ưu, nhìn sâu hơn.
- Mô phỏng đầy đủ: `resolve(..., rng, swapped)` có sinh bom/mũi tên (`made`), bánh mới ngẫu nhiên, ăn dây chuyền (trần 14 tầng); `apply_swap(..., rng)` trả thêm số bánh đặc biệt sinh ra. `_runs`/`find_matches` viết lại theo đoạn.
- Bộ lập kế hoạch mới: `plan_moves` (tham lam lọc `top_k` nước + `rollout` Monte Carlo tới `depth` nước, tính trung bình, giới hạn `think_s` giây) thay cho chọn nước 1 bước. Điểm có thưởng xong đơn sớm (`w_done`), thưởng để dành bom/mũi tên (`w_board_special`), thưởng sinh bánh đặc biệt (`w_made`). Bot tự đếm số nước còn lại của đơn (`_track_order`: reset khi thấy đơn mới; `read_orders` thêm field `ocr`), field mới `think_s`, `depth`, `top_k`, `max_samples`, `order_moves`, `moves_left_start`, `w_made`, `w_done`, `w_board_special`.
- Test: ván giả 10 nước cần 36+36+36 (40 ván nhỏ/2 bàn): tham lam cũ 14/20 xong đơn (thiếu TB 2.4), Monte Carlo 1s/nước 19/20 (thiếu TB 0.7); 0.3s/nước cũng giảm số bánh thiếu 1.5 -> 0.7. Ván giả dễ hơn game thật nên chỉ dùng so sánh tương đối. Kiểm tra sinh bom (4 bánh) / mũi tên (5 bánh) bằng bàn tay chỉnh, ~3.3ms/mẫu. Ảnh thật + ADB giả vẫn chạy. CHƯA chạy LDPlayer thật; mỗi nước tốn thêm ~`think_s` giây (mặc định 2s).
- Chưa biết: có chỗ hiện số nước còn lại để đọc thay vì tự đếm không; bánh bị bom/mũi tên xoá có tính vào đơn không (đang coi là có); tỉ lệ 4 loại bánh rơi (đang coi là đều).

## Đợt mới (2026-10-14, luật candy) - `auto_candy`: áp LUẬT NGƯỜI DÙNG XÁC NHẬN cho bom/mũi tên/combo (patch `candy_bot_rules.patch`, ÁP SAU `candy_bot.patch`; sửa `candy_bot.py`, `AI_PROGRESS.md`)

Người dùng xác nhận: kéo bom = nổ 3x3; kéo mũi tên = xoá hàng + cột; bom kéo vào mũi tên = xoá 3 hàng/cột theo chiều kéo + 1 đường còn lại; 2 mũi tên = 3 hàng + 3 cột; 2 bom = nổ 5x5; bánh mới rơi NGẪU NHIÊN; xong đơn có đơn mới; thao tác = vuốt từ ô này sang ô kia.
- Thêm `_combo_cells` (tâm hiệu ứng = ô ĐÍCH của nước kéo); `apply_swap` cho phép 2 bánh đặc biệt CÙNG loại đổi chỗ (trước bị loại vì bằng nhau), 2 bánh dùng trong combo bị xoá trước nên không nổ thêm kiểu đơn; `candidate_moves` thử cả 2 chiều kéo với cặp đặc biệt-đặc biệt (vì tâm là ô đích); `count_future_moves` tính cả cặp đặc biệt giống nhau.
- Đã kiểm tra bằng bàn giả: 2 bom 23 bánh (5x5 trừ 2 bom), 2 mũi tên 28, bom+mũi tên kéo ngang 22 / kéo dọc 20 - đều đúng số ô tính tay. Ảnh thật + ADB giả vẫn chạy bình thường.
- Cách hiểu "3 hàng, 3 cột" = 3 đường LIỀN KỀ đặt giữa ô đích; nếu thực tế khác thì sửa `_combo_cells`. Chưa biết: bánh đặc biệt sinh ra khi nào (chưa mô phỏng). CHƯA chạy LDPlayer thật.

## Đợt mới (2026-10-14, bot mới) - Thêm bot `auto_candy` cho game "Cửa Hàng Kỳ Thú" (xếp hình 3 kiểu Candy Crush có đơn hàng khách) (patch `candy_bot.patch`, áp lên origin/main; thêm `candy_bot.py`; sửa `logic_engine.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`, `PROJECT_CONTEXT.md`)

Yêu cầu: làm bot cho game mới như các bot 2048 / Ngưu Ma Vương / phối heo: chạm vào bánh rồi vuốt để đổi chỗ, 3 bánh cùng loại hàng ngang/dọc thì ăn; phía trên có đơn hàng (các bánh mục tiêu cần hoàn thành).
- Giao diện: nút "🎮 Mini Game ▾" có thêm "🍪 Auto Cửa Hàng Kỳ Thú" (hỏi chạy THẬT/TEST rồi chèn bước, không cần chọn vùng); chuột phải vào bước có mục đổi THẬT <-> TEST (`_toggle_auto_candy_test`); danh sách bước hiện tên + nhãn TEST. `logic_engine.py` nhận action `auto_candy` và gọi `run_auto_candy_step` (dùng thẳng `self.adb`, `_should_stop`, `_log` như `auto_animal`).
- `candy_bot.py`: bàn 7 cột x 6 hàng, toạ độ tham chiếu ảnh 720x1280 (tâm ô x = 73 + 94*c, y = 630 + 94.1*r; co giãn theo kích thước ảnh). Nhận diện ô bằng 7 tỉ lệ màu HSV + tâm cụm (`CENTROIDS`): 4 bánh thường C/B/G/R + 2 đặc biệt X (bom) / A (mũi tên 4 hướng); đúng 84/84 ô trên 2 ảnh người dùng gửi (kiểm tra chéo giữa 2 ảnh: 0 lỗi). Đơn hàng: biểu tượng (`classify_icon`) đúng 6/6, dấu tích đúng, số "a/b" bằng tesseract (mất số 0 đầu của "0/10" thì coi là 0; không đọc được thì coi còn `default_need`=10).
- Chọn nước: thử 71 cặp ô kề nhau, mô phỏng ăn + rơi + ăn dây chuyền (chỗ trống bên trên không đoán bánh mới), điểm ưu tiên bánh đúng loại còn thiếu trong đơn (`w_need`), rồi bánh khác, dây chuyền, bánh đặc biệt, số nước còn lại trên bàn. Sau mỗi nước chờ bàn ĐỨNG YÊN (2 lần đọc giống nhau, không có ô '?').
- CÒN ĐOÁN (docstring mục 4): đổi chỗ với bom/mũi tên = kích hoạt (bom nổ 3x3, mũi tên xoá cả hàng + cột); bánh đặc biệt sinh ra khi nào; bánh mới rơi ngẫu nhiên; xong đơn rồi chuyện gì; nút x8/x16, cuốn sách "Làm giàu" x5 bot KHÔNG bấm. `use_specials: false` để né bom/mũi tên khi chưa chắc.
- Test: biên dịch 5 file .py; chạy `python candy_bot.py` trên 2 ảnh; vòng điều khiển với ADB giả (ảnh chụp) - TEST mode, chạy thật 2 nước (đúng toạ độ vuốt), bàn trống thì kết thúc sau `lost_limit`. CHƯA mở GUI/LDPlayer thật.

## Đợt mới (2026-10-13, bỏ lỡ) - Bảng "Lịch Hẹn Giờ Đã Bỏ Lỡ" tự CHẠY sau 60 giây không thao tác (patch `missed_auto_run.patch`, ÁP SAU `autostart_emu_status_line.patch`; sửa `dashboard_missed.py`, `dashboard_schedule.py`, `AI_PROGRESS.md`)

Yêu cầu: sau khi khởi động hiện popup hỏi các hoạt động đã bỏ lỡ; nếu 60s người dùng không bấm gì thì tự chạy; bấm Huỷ/Chạy... thì giữ như bình thường.
- `MissedSchedulesDialog(parent, rows, auto_run_seconds=None)` (mặc định `AUTO_RUN_SECONDS` = 60; <= 0 tắt): đếm ngược mỗi giây, hiện dòng cam "⏱ Không thao tác gì sẽ tự CHẠY sau N giây" ở chân bảng. Hết giờ mà chưa có thao tác thì gọi `_chon_chay()` với các lịch đang tick (mặc định tick sẵn tất cả) và đặt `auto_ran = True`. BẤT KỲ cú bấm chuột/phím nào trong cửa sổ (`<ButtonPress>`/`<KeyPress>`, kể cả tick/bỏ tick, Chạy, Không chạy gì, X, ESC) dừng đếm ngược hẳn và bảng chờ như cũ; di chuột/lăn chuột không tính là thao tác.
- `_handle_missed_schedules`: nếu `dlg.auto_ran` thì ghi 1 dòng Nhật Ký "tự CHẠY BÙ". Phần còn lại giữ nguyên (lịch không tick vẫn đặt 'vừa chạy xong').
- Test: biên dịch + stub tkinter (không có tkinter trong sandbox) kiểm đếm ngược tới 0 -> tự chạy, có bấm giữa chừng -> không tự chạy, `auto_run_seconds=0` -> tắt. CHƯA mở GUI thật.

## Đợt mới (2026-10-13, khởi động) - Tự bật giả lập khi mở chương trình + dòng trạng thái ngắn ở khung Lỗi/Chưa Xong (patch `autostart_emu_status_line.patch`, áp lên origin/main 397df03; sửa `dashboard.py`, `dashboard_ui.py`, `dashboard_emulators.py`, `dashboard_progress.py`, `dashboard_run.py`, `dashboard_accounts.py`, `dashboard_tasks.py`, `PROJECT_CONTEXT.md`)

Yêu cầu: (1) cài đặt trước để mỗi lần bật chương trình tự khởi động giả lập, khởi động xong vẫn chạy auto login để tự vào game; (2) ở chỗ "Xem Lỗi / Chưa Xong" hiện trạng thái hoạt động gần giống thông báo Telegram nhưng ngắn gọn, 1 dòng.
- Tự bật khi mở app: thanh Giả lập có ô "🚀 Tự bật khi mở app" (`auto_launch_var`) + nút "⚙ Giả Lập Tự Bật" mở hộp tick chọn giả lập (`_open_autostart_dialog`, lưu theo TÊN giả lập ở `dashboard_settings.json`: `auto_launch_on_start`, `auto_launch_emulators`; `_save_settings` ghi lại 2 khoá này). Bật ô mà chưa chọn giả lập nào thì tự mở hộp chọn. Sau khi mở app 3s `_auto_launch_on_startup` gọi ĐÚNG luồng của "🟢 Bật Đã Chọn" (`_worker_launch_emulators` -> `_worker_wait_boot_then_autologin`): giả lập đã bật sẵn và sẵn sàng thì bỏ qua, boot xong chờ "Chờ boot (s)" rồi chạy `auto_login` nếu ô "🔐 Tự Login" đang tick (ô này tắt thì ghi log cảnh báo chứ không tự đăng nhập). Chỉ ghi Nhật Ký, không hộp thoại. Tên giả lập đã lưu mà không còn thấy thì log cảnh báo.
- Dòng trạng thái ngắn: `self.task_activity` = {task_id: {tên giả lập: {state, t_start, t_end, note}}} ghi bằng `_note_task_activity` (dashboard_progress.py) từ `_exec_entry` ngay cạnh các lần `_bump_task_progress` (đang chạy/xong/lỗi/dừng, chỉ tác vụ `tracked`). Khung "Lỗi / Chưa Xong" (`show_error_panel`) hiện thêm 1 dòng nhỏ dưới tên mỗi tác vụ (`_task_activity_line`), ví dụ `⚠ Clone01 12:15 lỗi: Không thấy ảnh mẫu…  │  ✅ Clone02 12:10→12:12 (2p13s)` (lỗi xếp trước, lỗi cắt 38 ký tự). Xoá khi bắt đầu phiên mới (`_start_run`, Xoay Vòng) và khi nạp lại danh mục. Không đổi tên hàm/biến cũ.
- Test: biên dịch 7 file; test stub (sandbox không có tkinter/win32) `_task_activity_line` (nhiều giả lập, lỗi/xong/dừng/rỗng) và `_auto_launch_on_startup` (tắt, chưa chọn giả lập, thiếu giả lập, Tự Login tắt). CHƯA mở GUI/LDPlayer thật. Khung Lỗi/Chưa Xong là cửa sổ dựng 1 lần khi mở (không tự làm mới) - muốn cập nhật thì đóng rồi mở lại.

## Đợt mới (2026-10-13, 2 bot mới) - Thêm bot `auto_xiangqi` (Cờ Tướng - Đối Thủ Ngang Tài) và `auto_animal` (Thế Giới Động Vật), KHUNG SƯỜN để người dùng cung cấp luật rồi chỉnh từng game (patch `xiangqi_animal_bots.patch`, áp lên origin/main 6eb820b; thêm `xiangqi_bot.py`, `animal_bot.py`, `templates/xq_kinds.json`; sửa `logic_engine.py`, `gui_manual_steps.py`, `gui_ui_build.py`, `gui_steplist_ops.py`, `PROJECT_CONTEXT.md`)

Yêu cầu: tạo 2 file bot cho 2 game, mô tả CHI TIẾT điều đã biết trong docstring file .py, thêm vào giao diện như các bot khác; sau đó người dùng chỉnh và đưa luật để làm từng cái.
- Giao diện: nút "🎮 Mini Game ▾" có thêm "♟️ Auto Cờ Tướng" và "🦁 Auto Thế Giới Động Vật" (hỏi chạy THẬT/TEST rồi chèn bước, không cần chọn vùng); chuột phải vào bước có mục đổi THẬT <-> TEST (`_toggle_auto_xiangqi_test`, `_toggle_auto_animal_test`); danh sách bước hiển thị tên + nhãn TEST. `logic_engine.py` nhận 2 action mới và gọi `run_auto_xiangqi_step` / `run_auto_animal_step` (dùng thẳng `self.adb`, `should_stop`, `log` như `auto_pig`).
- `xiangqi_bot.py`: game xe sinh tồn (người chơi 1 xe chữ đỏ; sau mỗi lượt 1 quân địch NGẪU NHIÊN đi, ăn được xe là thua, địch hay chạy quân bị chiếu; đồng hồ khay = số lượt tới khi quân trên khay hiện ở ô ngẫu nhiên; 1 vòng = 1 lượt đi; sống đủ số vòng "Điều kiện vượt ải" thì qua ải). Bàn đo được 8 cột x 9 hàng, ô vuông. Nhận diện: dò lưới từ vạch đỏ (đúng cả 2 ảnh 922x2048 và 720x1600), tìm đĩa quân (đúng 2/2 và 26/26), màu chữ đỏ=xe mình, loại quân khớp mẫu chữ 1-NN (leave-one-out 24/26; cần thêm mẫu). Solver `choose_move`: loại ô bị chiếu > ăn quân + đường thoát > trừ rủi ro quân mới hiện (trong bộ mô phỏng riêng 150 ván: đi ngẫu nhiên ~2% qua ải, chỉ tránh ô bị chiếu 65%, bản có tính rủi ro quân mới 75%; ~88% ván thua xảy ra khi xe đang ở ô an toàn do quân mới hiện trúng ô chiếu). Chưa làm: đọc khay/đồng hồ/số vòng/điểm. Các chỗ ĐOÁN (điểm quân, cách đi quân địch không cung/sông, cách địch chọn quân, quân mới có ăn xe ngay không, thao tác chạm-chạm hay kéo) liệt kê ở mục 5 docstring.
- `animal_bot.py`: game thanh trượt (bàn 9 cột x 11 hàng, thanh ngang dài 1-5 ô, màu = loài: đỏ trâu, vàng sư tử, xanh voi, trắng-đen ngựa vằn; luật người dùng nói: chỉ dời khối theo chiều ngang, trống bên dưới thì rơi, đầy hàng thì ăn). Nhận diện theo màu từng ô trên ảnh 566x960: hàng 1..10 khớp bản đọc tay, sai chỗ 2 thanh cùng màu sát nhau bị gộp và hàng 0 bị dải "Vòng này sắp kết thúc" che. Mô phỏng rơi + ăn hàng + beam search (trọng số tự đặt). Chưa rõ: hàng mới sinh, kỹ năng, điểm, "vòng/hiệp", mèo đặc biệt (mục 4 docstring).
- Test: biên dịch 4 file đã sửa + 2 file mới; chạy `python xiangqi_bot.py`/`python animal_bot.py` trên 3 ảnh người dùng gửi; chạy vòng điều khiển với ADB giả (ảnh chụp) kiểm tra đúng toạ độ chạm/kéo. Sandbox không có tkinter nên CHƯA mở GUI, CHƯA chạy LDPlayer thật.

## Đợt mới (2026-10-12, chạy tiếp) - CHẠY TIẾP phiên bị gián đoạn: chạy tay, Hẹn Giờ, 👥 Xoay Vòng, 📦 Nhóm + LƯU HÀNG CHỜ xuống đĩa (patch `resume_full.patch`, áp lên origin/main ac8f4ff; sửa `session_journal.py`, `dashboard_resume.py`, `dashboard.py`, `dashboard_run.py`, `dashboard_schedule.py`, `dashboard_accounts.py`, `dashboard_queue.py`, `PROJECT_CONTEXT.md`)

Trước: app tắt đột ngột/treo giữa lượt chạy thì mở lại không chạy tiếp được; hàng chờ job mất hẳn. (Repo trên GitHub đã có `session_journal.py`/`dashboard_resume.py` bản đầu nhưng CHƯA nối vào luồng chạy: `dashboard_run.py`/`dashboard_schedule.py`/`dashboard.py` chưa có hook - patch này nối đủ.)
- `session_journal.py`: 1 bản ghi/giả lập: `manual` (task_ids, act_pos), `schedule` (activity_ids, account_ids, acc_pos, act_pos, final_ids, schedule_vars), `rotation` (specs = id Hoạt Động hoặc {"group","name"}, account_ids, acc_pos, act_pos), `group` (group_ids, tag, act_pos = số bước đã bung phẳng đã xong); `phase` run|final. XOÁ ở `_on_emulator_thread_done`/`_on_schedule_thread_done`. Khoá `__queue__` = hàng chờ `{emu_index: [spec]}`. `save_queue/load_queue/selected_to_specs/begin_rotation/begin_group` mới.
- Workers: `_worker_run_emulator` (manual), `_worker_run_schedule(..., schedule_id, resume)`, `_worker_run_emulator_with_accounts(..., resume)`, `_worker_run_group(..., resume)` ghi tiến độ trước mỗi mục và bỏ qua `act_pos` mục đầu của tài khoản đầu tiên khi `resume`; `resume.final_only` chạy thẳng Hành Động Cuối. `_run_post_run_steps(..., skip_steps, on_step)`. `_start_run` cộng dồn `active_threads` nếu đang chạy phiên khác. `_check_schedules` chờ khi hộp chạy tiếp đang mở.
- Hàng chờ: `_notify_queue_changed` (dashboard_queue.py) gọi `_persist_queue` (ghi 5 loại job: schedule, manual_run, manual_accounts, run_group, quick_login; tài khoản lưu theo id, KHÔNG lưu mật khẩu). `_queue_persist_enabled=False` tới khi hộp mở-app xử lý xong để không ghi đè hàng chờ cũ bằng rỗng. Hộp liệt kê cả dòng "⏳ Hàng chờ giả lập #N"; tick = nạp lại, giả lập đang rảnh thì chạy job đầu hàng ngay (`_after_emulator_freed`), còn không tick = xoá.
- Việc đang dở lúc bị ngắt chạy LẠI từ đầu; tài khoản đang dở được đăng nhập lại. Lịch/Hoạt Động đã sửa/xoá từ lúc ngắt -> vị trí không đáng tin, chạy lại từ mục đầu của tài khoản đang dở. Lịch đã bị xoá hoặc giả lập không còn -> bỏ qua kèm log.
- KHÔNG phủ: 🎁 Hành Động Sự Kiện (tự lặp suốt ngày).
- Test bằng stub (sandbox không có tkinter): ghi sổ cả 4 loại phiên + hàng chờ, hộp dựng dòng, `_resume_one`, nạp lại 5 loại job; không lộ mật khẩu trong file. CHƯA chạy GUI/LDPlayer thật.

## Đợt mới (2026-10-10, hẹn giờ) - Hành Động Cuối RIÊNG TỪNG GIẢ LẬP trong lịch Hẹn Giờ (patch `schedule_final_per_emu.patch`; sửa `scheduler.py`, `dashboard_schedule.py`, `dashboard_tasks.py`)

Trước: 1 lịch chọn nhiều giả lập thì cả lịch dùng CHUNG 1 danh sách `hanh_dong_cuoi_ids`.
- Khoá mới của lịch: `hanh_dong_cuoi_theo_gia_lap` = {"<index giả lập>": [id, ...]}. `scheduler.get_emulator_final_ids(entry, idx)`: giả lập có danh sách riêng -> dùng nó; không -> rơi về `hanh_dong_cuoi_ids` chung; cả hai rỗng -> [] (dispatcher dùng Hành Động Cuối gộp theo giả lập như cũ). Lịch cũ không có khoá mới chạy y như trước.
- `_trigger_schedule`: tính `final_ids` theo TỪNG giả lập trong vòng lặp (cả đường chạy ngay lẫn job xếp hàng chờ đã mang đúng `final_ids` riêng).
- Popup sửa lịch, nút 🏁: nếu lịch đã gán giả lập thì hiện hộp chọn "Chung" / "Riêng giả lập X" rồi mở trình soạn bước tương ứng (để trống 1 giả lập = dùng chung). Nút hiện `🏁N+MGL` (M = số giả lập có riêng), tooltip liệt kê từng nhóm. Lưu chỉ giữ giả lập còn được gán cho lịch.
- `dashboard_tasks.py` (đổi id tác vụ) cập nhật cả danh sách riêng; hộp 🧩 tính cả id trong danh sách riêng khi liệt kê biến.
- Mới chỉ biên dịch + test `get_emulator_final_ids`, CHƯA mở GUI thật.

## Đợt mới (2026-10-10, auto_pig) - Phối heo: profile `l10`, n_x2, log/tham số RIÊNG từng giả lập, sửa khoá bị bỏ qua (patch `pig_profile_perdev.patch`, ÁP SAU `pig_cover_count.patch`; sửa `pig_bot.py`)

Dữ liệu: `pig_log.jsonl` 3444 dòng + `pig_params.json` user gửi; tham khảo phân tích gợi ý (bật dồn góc, w_count 60, w_bigpair 20, cand_x 15).
Phát hiện từ log: (1) log là 2-3 ván CHEN nhau (turn 94,103,95,104...) vì nhiều giả lập cùng ghi `debug_pig/pig_log.jsonl` và cùng đọc/ghi `pig_params.json` -> tham số hiệu chỉnh bị trộn giữa các giả lập, `pig_report.py` ghép cặp lượt liên tiếp sẽ sai. (2) `bigpair_min`/`corner_side`/`rad_jit`/`safe_line`/`reserve` trong bước KHÔNG được truyền vào EvalParams (chỉ khoá bắt đầu bằng `w_` mới qua) nên gợi ý `bigpair_min=4` trước giờ vô hiệu. (3) Vật lý: ghép lại 2990 cặp lượt (tách đúng từng ván) - sai số TB trên tập giữ lại: mặc định repo 0.0284, `pig_params.json` user 0.0329, fit lại (gravity 0.83, damping 0.60, friction 0.96, elasticity 0.095, rad_scale 1.02) 0.0271 => chênh nhỏ, vật lý KHÔNG phải điểm nghẽn; gravity 0.8 của file user chạm sàn `CAL_RANGE` nhưng fit rộng cho ~0.83 nên không thiệt.
- `PROFILES["l10"]` (MỚI, mặc định TẮT; bật bằng `profile: "l10"` trong bước; field `w_*` ghi riêng vẫn đè): w_corner 25, w_inv 15, w_buried 10, w_count 60, w_cover 300, w_bigpair 20, w_blocker 15, bigpair_min 4.
- `EP_EXTRA_KEYS` (MỚI): cho bước truyền thêm `bigpair_min`, `corner_side`, `rad_jit`, `safe_line`, `reserve`.
- `choose_drop(..., n_x2=9)` + field bước `n_x2`: số vị trí thử cho con KẾ ở bước nhìn trước (gợi ý 15; chậm hơn).
- Theo giả lập: không ghi `debug_dir` thì tự dùng `debug_pig_<device_id>` (tắt bằng `per_device: false`); chưa có `pig_params.json` ở thư mục mới thì lấy `debug_pig/pig_params.json` cũ làm điểm khởi đầu. Ghi `debug_dir` cố định thì giữ nguyên như cũ.
- Đo giả lập (pig_selfplay_survival.py, cap 300 lượt, cùng seed 61-65, ván hơi khác nhau do giới hạn thời gian nghĩ): base n=5 sống TB 221 lượt, L10 1, điểm TB 6325 | advice n=5 sống TB 240 lượt, L10 2, điểm TB 7402 | mix n=3 sống TB 207 lượt, L10 0, điểm TB 5593. Mẫu nhỏ, SE ~±25 lượt: chênh nằm trong nhiễu, KHÔNG khẳng định `l10` tốt hơn; chỉ bật thử trên 1 giả lập rồi so số L9/L10 thật. Bản chỉ tăng cặp lớn (mix) không tốt hơn.
- CHƯA test trên LDPlayer thật.

## Đợt mới (2026-10-09, auto_pig, lần 2) - Phối heo: phạt ĐÈ con to lên con nhỏ + phạt số con mạnh hơn (patch `pig_cover_count.patch`, ÁP SAU `pig_tidy_small.patch`; sửa `pig_bot.py`)

Báo lỗi (2 ảnh: người chơi tự chơi bước 189 chỉ còn ~6 con L10/L7/L5/L4/L2/L1 rất gọn; bot chơi bước 235 có 27-31 con lộn xộn, kẹt): bot không tính cần bao nhiêu con để gộp lên cấp cao mà đè bừa; chỗ có L1/L2 lại thả L3 lên trên -> kẹt.
Chẩn đoán: tổng KHỐI LƯỢNG (2^(cấp-1), bất biến khi gộp) trên bàn ảnh bot ~689 -> biểu diễn nhị phân chỉ cần ~5 con (người chơi: ~6 con), bot giữ 27 con = 22 con "thừa": nhiều cặp cùng cấp nằm RỜI nhau (2xL8, 3xL5, 4xL4, 9xL1) nên không bao giờ chạm nhau (heo không tự di chuyển). Thế cờ ảnh 2 đã gần thua (mọi nước -37k) nên lỗi nằm ở cách xây bàn trước đó, không phải ở lượt cuối. Đo trong giả lập: khi có con cùng cấp và gộp được thì bot gộp 52/64 lần (không tệ) - vấn đề là cấu trúc (vd lượt 61: 2xL7 ở hai đầu bàn).
- `EvalParams` mới: `w_cover`=150 (phạt heo nhỏ bị heo TO HƠN khác cấp nằm ngay trên và chạm: x (1+cấp); thả L3 lên chỗ có L1/L2 bị phạt), `w_far`=0 (phạt cặp cùng cấp nằm xa nhau x 2^cấp - CÓ code nhưng TẮT vì đo không giúp thêm); `w_count` đổi mặc định 60 -> 250. Hàm mới `_cover_far_penalty`, gọi từ `evaluate`. Khoá `w_*` vẫn truyền từ cấu hình bước như cũ nên `w_cover`/`w_far`/`w_count` chỉnh được ngay trong bước.
- Chỉ số mới để đo (ít nhiễu hơn đo lúc chết): "con thừa" = số con trên bàn - popcount(tổng khối lượng), trung bình từ lượt 40 (8 ván x 170 lượt, giả lập). Bộ seed 31-38: bản trước 8.44 (SE 0.42); w_count 250 7.87; w_cover 150 8.51; w_far 8 7.97; w_count 250+w_cover 150+w_far 8 6.39; w_gain 4 7.51; w_gain 10 + w_count 250 7.47; dồn góc (w_corner 60 + w_inv 12) 8.65; w_count 250 + w_far 30 8.47. Bộ seed 41-48 (lặp lại): bản trước 9.73; combo 7.06; w_count 250 + w_cover 150 (BẢN CHỐT) 6.41; w_cover 300 7.02. => phần có ích là w_cover + w_count; w_far, dồn góc, tăng w_gain KHÔNG giúp.
- Sống sót (10 seed mới 51-60, cap 300 lượt, cùng seed, bản trước = commit pig_tidy_small): sống TB 202.7 -> 245.0 lượt (+42.3, SE 11.6), điểm 5588 -> 7817 (+2229, SE 663), số con lúc cuối 25.9 -> 20.5, heo L1-L2 còn lại 11.1 -> 7.7, L10 0.1 -> 0.4/ván; 2 ván sống hết cap 300. Mô phỏng chỉ gần giống game thật (sim bot giữa ván ~13 con, game thật ảnh bot 27 con) - CHƯA test trên LDPlayer thật.
- Vẫn còn khoảng cách với người chơi (~6 con/bước 189 so với ~11-12 con sim bot giữa ván): cần xây theo bậc thang một chỗ để cascade; dồn góc/bậc thang đã thử (w_corner/w_inv) vẫn không giúp trong sim. Hướng chưa thử: nhìn trước sâu hơn (nghĩ lâu hơn: 1.2s/25 vị trí cho thấy ~+11% sống), hiệu chỉnh vật lý bằng log thật.

## Đợt mới (2026-10-09, auto_pig) - Phối heo: phạt THUA cứng, gộp heo nhỏ cho gọn bàn, thả vào chỗ trũng (patch `pig_tidy_small.patch`, áp lên repo GitHub commit 1c02169; sửa `pig_bot.py`)

Báo lỗi (kèm ảnh bàn lúc bước 252, điểm 71026): bàn tự chơi bị KẸT - tháp heo dựng sát tường trái (L8-L7-L5-L3, con trên cùng cách vạch ~10%), 3 con L5 và 2 con L3 nằm rải rác không chạm nhau; yêu cầu tối ưu gộp heo nhỏ (nhất là L1) nhưng vẫn giữ chỗ gộp con to; ưu tiên cao nhất là KHÔNG CHẾT rồi gộp heo cao dần; ví dụ con trên cùng là L3 sát mép thì không gộp L3 nếu L4 nở ra tràn viền = thua.
Chẩn đoán (đo bằng giả lập, 8 ván bản cũ cùng seed): chết ở lượt 189-264 (TB 221); lúc chết trên bàn 23-27 con mà 8-13 con là L1-L2 (có ván 7 con L1, 6 con L2 rải rác), và có tới 4 cặp cùng cấp L4-L7 nằm riêng không chạm nhau. Nguyên nhân trong `evaluate`: gộp heo nhỏ gần như không được thưởng (L1+L1 chỉ +4 điểm, `w_big_low` còn cộng điểm cho MỖI con heo nên gộp lại bị trừ; `w_area`=500 quá nhỏ: 1% diện tích chỉ đáng 5 điểm) nên bot thờ ơ với việc để heo nhỏ rải rác. Thua cũng chỉ bị phạt mềm (`danger_line`), không có phạt thua cứng. Kiểm trên đúng thế cờ trong ảnh: bot (cũ) chọn x~22% (thả L3 lăn vào L3 trên cùng, gộp dây chuyền L4->L5->L6, đỉnh tụt từ 10% lên 21.5% H) - nước này mô phỏng là an toàn, không phải lỗi chọn nước ở khung hình đó; lỗi nằm ở cách bàn bị dồn thành thế kẹt trước đó.
- `EvalParams` mới: `w_lose`=1e6 + `lose_margin`=0.02 (THUA cứng: mép trên heo sau khi gộp nở xong cao hơn 2%H tính từ đỉnh khung -> phạt 1e6, gần như loại nước đó; các phép thử độ bền x/độ rộng/vật lý cũng dùng `evaluate` nên nước nào chỉ cần lệch chút là thua cũng bị trừ rất nặng - đúng ví dụ "L3 sát mép thì không gộp nếu L4 tràn viền"); `next_weighted`=True (nhìn trước con kế: trung bình có TRỌNG SỐ theo tỉ lệ thả thật `LEVEL_PROB` L1 .31/L2 .28/L3 .28/L4 .14 thay vì trung bình đều); `w_count` đổi mặc định 0 -> 60 (mỗi con heo còn trên bàn -60: mỗi lần gộp, kể cả L1+L1, bớt 1 con = +60); `w_skyline`=3000 (phạt chiều cao TRUNG BÌNH mặt đống 24 cột: heo nhỏ chui vào chỗ trũng thay vì chất lên đỉnh); `w_small_cnt` (phạt riêng heo cấp <= `small_max`=3) và `w_tower` (phạt cột cao vọt so với trung vị) có sẵn nhưng mặc định TẮT (0).
- `choose_drop`: thêm 2 tuỳ chọn cuối (mặc định bật, chữ ký cũ vẫn gọi được): `valleys` (thêm tối đa 4 vị trí thả ở tâm các chỗ TRŨNG của mặt đống, hàm `_valley_xs`) và `refine` (thử thêm 2 điểm sát hai bên mỗi nước trong top 3 sau vòng thô, bước ~0.3 x khoảng cách lưới). Hàm mới: `_col_tops`, `_tower_penalty`, `_valley_xs`; hằng `LEVEL_PROB`. `run_auto_pig_step` truyền thêm `lose_margin`/`next_weighted`/`small_max` (vào EvalParams) và `valleys`/`refine` từ cấu hình bước; mọi khoá `w_*` vẫn truyền như cũ. Không đổi tên hàm/biến/tham số cũ.
- Đo bằng giả lập đến khi thua (thua = heo chạm vạch trên, cap 300 lượt, `think` 0.3s, 15 vị trí, topk 4; thế giới dùng vật lý khác mô hình bot): 8 ván/biến thể (seed 1-8) sống TB lượt: bản cũ 221; chỉ thêm phạt thua cứng+nhìn trước có trọng số 214; +`w_count`=60 229; +`w_small_cnt`=150 213; `w_area` 8000+`w_count` 60 223; `w_area` 20000+`w_count` 120 208; +`w_skyline` 3000 +`w_count` 60 237; `w_skyline` 8000 222 -> mọi biến thể quanh 210-237, chênh nhỏ hơn nhiễu (SE ~9-10 lượt). Bản CHỐT (mặc định hiện tại = phạt thua cứng + nhìn trước có trọng số + `w_count` 60 + `w_skyline` 3000 + `valleys` + `refine`) so với bản cũ trên 16 seed MỚI (11-26) xen kẽ cùng seed: sống TB 234.6 so với 216.5 lượt (+18.1, SE 13.3, ~+8%), điểm 6668 so với 5732 (+936, SE 570, ~+16%), heo L1-L2 còn trên bàn lúc chết 9.7 so với 11.1; 2 ván bản mới sống tới hết cap 300 lượt (bản cũ 0 ván). Chưa đạt mức ý nghĩa thống kê (z ~ 1.4) nhưng 3 lần đo độc lập đều cùng chiều và không thấy hại; KHÔNG khẳng định cải thiện chắc chắn. Chạy nghĩ lâu hơn như thật (1.2s, 25 vị trí, topk 6) trên bản cũ, seed 1-4: 256/209/271/269 (TB 251) so với 211/217/264/214 (TB 226.5) ở cấu hình nhẹ - gợi ý thời gian tính có ích (~+11%) nhưng mẫu quá ít.
- Giới hạn lý thuyết (để đặt kỳ vọng): mỗi lượt đổ vào bàn trung bình ~6.2 "khối lượng" (2^cấp); L10 = 1024 và không biến mất nên ~lượt 330 cũng đầy dù xếp hoàn hảo; bot đang chết quanh lượt 220-235 (bàn ~60% diện tích) -> còn dư địa nhưng khó tăng mạnh bằng chỉnh trọng số.
- Chưa test trên LDPlayer thật (chỉ giả lập + ADB giả ở chế độ `test: true`: chạy 2 lượt không lỗi, thả x=21% trên đúng ảnh bàn kẹt). Cách chỉnh nếu thấy bot quá thận trọng/hay bỏ gộp: `w_lose: 0` (tắt phạt thua cứng), `w_count: 0`, `w_skyline: 0`, `valleys: false`, `refine: false`; thử thêm `w_small_cnt: 150` hoặc `w_tower: 3000` (đã đo: không khác biệt).

## Đợt mới (2026-10-08, auto_pig) - Phối heo: thưởng/phạt CẶP LỚN theo cấp số nhân (patch `pig_bigpair.patch`, ÁP SAU `pig_safety_l10.patch`; sửa `pig_bot.py`)

Người chơi nhắc: đã hứa 4 việc cho mục tiêu L10 nhưng mới làm 2 (phạt thua nặng; đo qua nhiều lượt bằng số L10). Còn thiếu: thưởng cấp số nhân khi 2 con L8/L9 sắp chạm nhau, và giữ chỗ cho chúng chạm nhau. Đợt này làm nốt.
- `_bigpair_score` (MỚI) + `EvalParams.w_bigpair=6`, `w_blocker=4`, `bigpair_min=5`: với mỗi cặp CÙNG CẤP >= L5 có khe <= 2r: nếu KHÔNG có con khác chắn giữa (con nào có tâm cách đoạn nối < 0.9 bán kính của nó, nằm giữa) thì thưởng w_bigpair x 2^cấp x (1 - khe/(2r)); nếu CÓ chắn thì phạt w_blocker x 2^cấp. Kiểm tra: 2 L9 gần nhau không chắn +2962; có L5 chắn giữa -2048; ảnh thua Screenshot_20261008-194340 (2 L9 bị L5/heo nhỏ chắn) -2048. Tắt: w_bigpair=0, w_blocker=0.
- Đo (pig_selfplay_survival.py, thua = heo chạm vạch trên, cap 300 lượt, 5 seed/bên, cùng seed): C (patch trước) sống TB 221 lượt, 0 L10, điểm 6184; D (thêm cặp lớn, MẶC ĐỊNH MỚI) 230 lượt, 1 L10 (seed 4, 285 lượt), điểm 6904; E (D + dồn góc/bậc thang w_corner/w_inv/w_buried/w_dup) 204 lượt, 0 L10, điểm 5462 -> dồn góc/bậc thang làm TỆ hơn, giữ TẮT. D hơn C nhưng 5 ván là quá ít, nằm trong nhiễu: KHÔNG khẳng định cải thiện, chỉ là không thấy hại và khớp yêu cầu.
- Việc "giữ chỗ trống để 2 con to chạm nhau" hiện chỉ có qua phạt chắn giữa + `w_flat`; chưa có cơ chế chủ động đẩy 2 con to lại gần nhau. Chưa test trên LDPlayer thật.

## Đợt mới (2026-10-08, auto_pig) - Phối heo: phạt THUA nặng nhất (đỉnh hiệu dụng khi gộp nở ra), thưởng L10, đo bằng giả lập đến khi thua (patch `pig_safety_l10.patch`, áp lên repo GitHub commit 624ad4b trở đi; sửa `pig_bot.py`, thêm `pig_selfplay_survival.py`)

Dữ kiện mới từ người chơi: không giới hạn số lượt (hết thể lực thì tự chơi tiếp sau), L10 là cấp cuối KHÔNG gộp thêm và KHÔNG biến mất khỏi bàn, thua là điều phải phạt nặng nhất. 2 ảnh thua (Screenshot_20261008-192119: bước 261, có L10 + L9; Screenshot_20261008-194340: bước 244, 2 con L9 ở đáy chưa ghép được): nhận diện L10/L9 ĐÚNG (L10 r=183.6 so với danh nghĩa 186.8, điểm 0.98); cả hai thua vì con trên cùng chạm vạch (mép trên -4px và -2px so với đỉnh khung), cả hai nằm trên cột cao dựng sát tường phải.
Phân tích: (1) trước con thả cuối, trạng thái đã nằm TRONG vùng nguy hiểm cũ (đỉnh +68px / +114px; `danger_line` chỉ 79px) nên mọi nước đi đều xấu; (2) ảnh 2: 2 con L9 cùng cấp ở dưới cột L7-L6-L4, nếu gộp thành L10 (bán kính tăng ~46px) sẽ đẩy cả cột lên ~160px => đỉnh hiệu dụng -45px, tức trạng thái đó ĐÃ coi như thua nhưng hàm chấm cũ chỉ nhìn đỉnh hiện tại (+114); (3) hình học: L10 đường kính ~374px > nửa bề ngang bàn (692px): 2 con L10 không thể nằm cạnh nhau trên sàn, con thứ 2 phải nằm cao hơn (đỉnh khoảng +216px), 3 con L10 không vừa => ước lượng tối đa ~2 L10/ván, và sau L10 đầu tiên (chiếm ~20% diện tích, không biến mất) bàn rất chật.
- `effective_top(balls, W)` (MỚI): đỉnh cao nhất tính cả cú đẩy lên khi heo đỡ bên dưới nở ra (con k đỡ con j và k còn gộp được: có >=2 con cùng cấp trên bàn hoặc cấp<=4 -> mép trên j bị đẩy ~2*dr, cộng dồn theo chuỗi đỡ). Ước lượng hình học bảo thủ, KHÔNG phải vật lý thật của game.
- `surface_roughness` (MỚI): độ lệch chuẩn chiều cao 12 cột bề mặt / H (cột cao hẹp sát tường = gồ ghề).
- `EvalParams` mới (mặc định đã bật, tắt = 0/False): `reserve=True` (dùng đỉnh hiệu dụng trong phạt nguy hiểm), `w_safe=30000` + `safe_line=0.25` (phạt mềm bình phương khi đỉnh hiệu dụng còn cách vạch < 25% H), `w_flat=800`, `w_l10=3000` (thưởng mỗi con L10 trên bàn). Có thêm `w_count` (mặc định 0; thử 40/100 không khác biệt).
- Đo bằng `pig_selfplay_survival.py` (thua = heo chạm vạch trên; cap 300 lượt; 4 ván/bên, cùng seed; world dùng tham số vật lý thật từ phiên chơi): ván giả lập thua ở ~200-260 lượt (khớp 2 ván thật 244 và 261). A = mặc định cũ: sống TB 210 lượt, 0 L10; B = reserve+w_safe: 219 lượt, 0 L10; C = B+w_flat+w_l10 (mặc định mới): 228 lượt, 1 L10 (seed 2), maxlv TB 9.2 so với 8.8. MẪU QUÁ NHỎ (4 ván), chênh lệch nằm trong nhiễu - KHÔNG khẳng định cải thiện; chọn C làm mặc định vì khớp yêu cầu "phạt thua nặng nhất" và mục tiêu L10, không vì số liệu đủ mạnh.
- Chưa test trên LDPlayer thật. Chưa thử: tìm kiếm sâu hơn (tăng `think_s`, `n_x`, `topk`; luận văn LIACS cho thấy Monte Carlo/nhìn trước nhiều bước là hướng mạnh nhất), hiệu chỉnh vật lý cho cú đẩy khi gộp nở ra bằng log thật (cần `pig_log.jsonl` của đúng các lượt cuối trước khi thua).

## Đợt mới (2026-10-08, auto_pig) - Phối heo: nghiên cứu thuật toán + tự chơi giả lập A/B + dừng thể lực chính xác (patch `pig_strategy_stamina.patch`, ÁP SAU `pig_physics_fix.patch`; sửa `pig_bot.py`, thêm `pig_selfplay.py`)

Báo lỗi (kèm `debug_pig.rar` 1 ván 13->128 lượt, thể lực 116->26): heo L1 thả linh tinh kẹt nhiều, con to nhất không dồn về góc (ván thật: L8/L9 nằm GIỮA bàn x~280-410, 5-7 con L1 kẹt trong khe, 3 con L4 rời nhau), yêu cầu "dưới 10 thể lực thì dừng" và tìm thuật toán tốt nhất.
Nghiên cứu (luận văn Leiden LIACS 2025 "Creating an AI that plays Suika game" + hướng dẫn người chơi): (1) tự chơi bằng MÔ PHỎNG vật lý rồi chọn nước đi (Monte Carlo, nhìn trước 1-2 lượt) cho điểm trung vị ~6000-7000, hơn người chơi giỏi (~5000) và hơn hẳn RL/Q-learning (~2300-3000) và luật "thả lên con cùng cấp" (~3500-4000) -> bot hiện tại (mô phỏng + chấm điểm + robust) ĐÃ là hướng tốt nhất; (2) chiến thuật người chơi: dồn con to vào 1 góc, xếp cấp giảm dần như bậc thang để thả 1 con gây gộp dây chuyền, tránh thừa heo cùng cấp, đừng để heo nhỏ bị kẹt giữa 2 con to cùng cấp.
Thử nghiệm: thêm `_structure_penalty` (thưởng con to nhất sát góc `w_corner`, phạt đảo thứ tự `w_inv`, phạt heo nhỏ bị chôn `w_buried`, phạt thừa heo cùng cấp `w_dup`, `corner_side`) và A/B bằng `pig_selfplay.py` (130 lượt/ván, con cầm ngẫu nhiên 1-4 theo tỉ lệ log thật, "thế giới" dùng tham số vật lý thật từ phiên chơi còn bot dùng mô hình riêng, nhiễu bấm 3px; cùng seed 1-8): cũ điểm TB 3574 (±217), mới (30/6/3/2) 3506 (±219), v2 (60/12/8/0) 3338 (±162) -> KHÔNG khác biệt có ý nghĩa; con to nhất sát góc hơn chút (khe 0.166 -> 0.123) nhưng heo L1-2 cuối ván nhiều hơn (5.2 -> 6.6). Kết luận: giữ code nhưng mặc định TẮT (`w_corner=w_inv=w_buried=w_dup=0`); bật thử bằng EvalParams. KHÔNG khẳng định cải thiện điểm. Lưu ý: thế giới giả lập chỉ gần giống game thật (điểm giả lập ~3500 chưa so trực tiếp được với "Điểm ván này" của game).
- Dừng thể lực: trước đây đọc OCR mỗi 25 lượt nên có thể tụt xa dưới 10 (ván thật dừng ở lượt 128 khi còn 26 vì hết lượt cấu hình, chưa kiểm tra). Nay `stamina_every` mặc định 5, tự trừ 1/lượt giữa 2 lần đọc, còn <= `min_stamina`+12 thì đọc mỗi lượt; dừng khi < `min_stamina` (mặc định 10). Test ADB giả: dừng ngay khi 9 < 10.
- `pig_selfplay.py` (MỚI): công cụ A/B không cần LDPlayer. Ván 130 lượt ~65s; kết quả dao động mạnh nên cần >= 8 ván/bên (kể cả cùng seed cũng khác nhau vì giới hạn thời gian nghĩ).
- Gợi ý bước tiếp theo (chưa làm): bước nghĩ sâu hơn (nhìn trước 2 lượt với con kế ngẫu nhiên 1-4 đã có ở `next_levels`; thử tăng `n_x`, `topk`, `think_s` và đo bằng selfplay), hiệu chỉnh `damping` (ván này tự hiệu chỉnh chạm sàn 0.3).

## Đợt mới (2026-10-08, auto_pig) - Phối heo: tính đến heo bị NẢY khi chạm vai con khác + chọn nước đi chịu được sai khác vật lý (patch `pig_physics_fix.patch`, ÁP SAU `pig_width_fix.patch`; sửa `pig_bot.py`)

Báo lỗi (kèm `debug_pig.rar`: 2 phiên 165 + 72 lượt, ảnh lượt 58-72): (1) heo thả xuống chạm con nằm phía trên rồi bị nảy ra chỗ khác, không rơi tới con cần gộp; (2) con thả sát mép cũng lăn xuống dưới, không nằm yên sát mép.
Đối chiếu log + ảnh: lượt 64 thả L2 x=372 - mô phỏng cho L2 rơi thẳng xuống gộp L2 (362,540) rồi gộp tiếp L3 (ra L4), nhưng đường rơi chạm VAI L3 (432,480) TRƯỚC (cách tâm 60 < 91) nên L2 thật bị văng trái tới (158,508), không gộp gì. Lượt 65 thả L1 x=79 rơi lên vai L3 rồi lăn: dự đoán dừng (246,477), thật (312,496) - lăn xa hơn dự đoán ~66px.
Số liệu: `pig_params.json` đã lưu có `rad_scale` = 1.03 = CHẠM TRẦN `CAL_RANGE` (heo thật to hơn vòng đo -> hiệu chỉnh bị kẹt). Hiệu chỉnh lại trên 233 cặp lượt liên tiếp của 2 phiên (khoảng thử rộng hơn): sai số TB 0.063 (mặc định cũ) / 0.049 (đã lưu) -> 0.046 với gravity 1.84, damping 0.78, friction 0.81, elasticity 0.097, rad_scale 1.02. Chia 4 nhóm theo độ PHÂN TÁN giữa các bộ tham số vật lý khác nhau: sai số thật tăng 0.034 -> 0.025 -> 0.044 -> 0.085 (nhóm phân tán cao sai gấp ~2.5 lần) => nước đi mà kết quả đổi nhiều theo ma sát/nảy là nước đi dự đoán kém tin cậy.
- `SimParams` mặc định đổi theo số đo trên (gravity 1.84, damping .78, friction .81, elasticity .097, rad_scale 1.02). `CAL_RANGE`: `rad_scale` (0.90, 1.08), `elasticity` (0, 0.8). LƯU Ý: `debug_pig/pig_params.json` trên máy bạn sẽ ghi đè mặc định - xoá file này (hoặc bật reset_params) để dùng số mới; tự hiệu chỉnh (`auto_calib`) vẫn chạy tiếp.
- `first_contact(balls, x, r)` (MỚI): heo rơi thẳng tại x chạm con nào TRƯỚC (tâm lệch dx, điểm chạm). `PHYS_VARIANTS` (MỚI): 4 biến thể vật lý (trơn x0.5, nhám x1.6, nảy x3.5, rơi mạnh).
- `choose_drop`: (d) thử mỗi nước đi với 4 biến thể vật lý, phạt `w_phys` (0.8) x điểm tụt trung bình + `w_phys_gain` (1.5) x điểm gộp biến mất; (e) phạt `w_graze` (0.6) x điểm gộp khi đường rơi chạm vai con KHÁC (không phải con cùng cấp gộp ngay), nặng hơn khi chạm lệch tâm; thưởng `w_direct` giờ chỉ khi chạm ĐẦU TIÊN đúng con cùng cấp (trước đây chỉ xét x gần tâm, bỏ qua con chắn phía trên). Tắt từng phần: `w_phys: 0`, `w_graze: 0`.
- Thử lại trên 2 lượt lỗi: lượt 64 đổi x 362/372 -> 346 (hết chạm sâu vai L3); lượt 65 đổi x 79 -> 292 (không còn thả lên vai L3). 17/32 lượt cuối đổi lựa chọn; thời gian ~1.3s/lượt (trong `think_s`). Vòng lặp ADB giả 3 lượt chạy ổn.
- CHƯA xử lý riêng "thả sát mép": log cho thấy thả x=24.9 (sát tường) dự đoán khá đúng (sai số 0.008-0.010); phần còn lại là lăn xa hơn dự đoán (ví dụ lượt 65). Nếu vẫn thấy lăn khỏi mép: gửi log + ảnh đúng lượt đó (cần lượt có x gần tường) để chỉnh friction/rolling.
- CHƯA test trên LDPlayer thật; các số liệu trên là đối chiếu mô phỏng với log, không phải điểm ván thật.

## Đợt mới (2026-10-08, auto_pig) - Phối heo: đồng nhất ĐỘ RỘNG (bán kính) cùng cấp + chấm điểm chịu sai số độ rộng (patch `pig_width_fix.patch`; sửa `pig_bot.py`)

Báo lỗi (kèm ảnh debug pig_0034/pig_0035): bot thả heo xuống nhưng không chạm được heo cùng cấp (vd thả L1 không chạm L1 kia) - nghi tính sai độ rộng.
Nguyên nhân (đo trên 2 ảnh): (a) con đang CẦM dùng bán kính danh nghĩa `R_FRAC` +-3px (`detect_held` thử dr -3/0/+3) còn heo trên BÀN dùng bán kính Hough đo được - heo cấp 1 trên bàn đo ra ~0.91 x danh nghĩa (r~22.7 vs 24.9), L4 ~0.97 -> cùng cấp nhưng 2 bán kính khác nhau, mô phỏng tưởng chạm/lọt khe trong khi thực tế không; (b) `choose_drop` chỉ kiểm độ bền theo lệch x (+-1.2%), KHÔNG kiểm độ bền theo độ rộng, nên nước đi chỉ đúng khi khe/tiếp tuyến chính xác từng px vẫn được chọn (thử trên trạng thái pig_0034: thả L2 x=293 mô phỏng ra chuỗi gộp 60 điểm ở rad_scale 1.0/1.08 nhưng 0 điểm ở 1.04/1.12/1.16 - kết quả nhảy theo độ rộng, còn ngoài đời con L1 kẹt giữa L4-L3 không tụt xuống); (c) kiểm độ bền x cũ gọi `simulate` thiếu độ cao thả y0 (khác lúc chọn).
- `RadiusBook` (MỚI): nhớ tỉ lệ bán kính thật từng cấp (trung bình trượt từ vòng viền heo trên bàn, bỏ điểm < 0.7 hoặc tỉ lệ ngoài 0.85-1.12); `update(pigs, W)`, `r(lv, W)`, `snap(pigs, W)` (mọi con cùng cấp dùng 1 bán kính, lệch tối đa +-5% so với r đo riêng của con đó). Cấp chưa từng thấy lấy trung bình 2 cấp gần nhất.
- `run_auto_pig_step`: mỗi lượt cập nhật `rbook`, `balls` đã snap, bán kính con cầm (cả khi đọc lại cấp trước lúc thả) đổi sang `rbook.r(cấp, W)` (mép trên con cầm giữ nguyên, tâm dời theo). Tắt bằng `radius_fix: false` trong bước.
- `choose_drop`: thêm bước (c) kiểm độ bền theo ĐỘ RỘNG - mô phỏng lại nước đi với bán kính x(1 +- `rad_jit`) (copy `SimParams.rad_scale`); phạt `w_width` x phần điểm tụt, và phạt thêm `w_width_gain` x phần điểm gộp BIẾN MẤT. Sửa kiểm độ bền x: truyền đủ y0 thả. `EvalParams` thêm `w_width` (0.8), `w_width_gain` (1.5), `rad_jit` (0.04); đặt `w_width: 0` để tắt.
- Test (sandbox, ảnh pig_0034/0035 là ảnh có vẽ chú thích nên nhận diện không hoàn hảo): nhận diện + chọn x chạy được, vòng lặp `run_auto_pig_step` chạy 2 lượt với ADB giả không lỗi. CHƯA test trên LDPlayer thật: chưa kiểm chứng được độ rộng thật của game (collision radius so với vòng viền). Nếu vẫn không chạm: gửi `debug_pig/pig_log.jsonl` + ảnh các lượt; có thể thử `rad_jit` 0.06, `w_width` 1.5, hoặc `rad_scale` 1.03.
- LƯU Ý: mục "pig_l1_direct.patch" (w_travel, info['travel']) ghi bên dưới KHÔNG có trong code repo hiện tại (`grep w_travel pig_bot.py` rỗng) - có thể chưa được đẩy lên; patch này không phụ thuộc nó.

## Đợt mới (2026-10-08, auto_pig) - Phối heo: không đọc nhầm popup điểm thành heo, chờ bàn cờ YÊN mới đọc, thả thẳng tâm, chống kẹt heo nhỏ chen giữa heo to (patch `pig_stable_fix.patch`; sửa `pig_bot.py`)

Báo lỗi (kèm `debug_pig.rar` 19 ảnh + `pig_log.jsonl`): (1) hay thả LỆCH tâm - vd có con L1 nhưng không thả thẳng vào L1 mà thả sang cạnh; (2) đọc ảnh SỚM, đọc nhầm ĐIỂM thành heo; (3) thả L1/L2 lung tung chen vào giữa làm các con to không chạm nhau để gộp được.
Nguyên nhân (đối chiếu ảnh + log): (a) băng điểm nổi "+50 / +6 / +130" (nền xám-nâu mờ, icon xu/hồng + chữ đỏ) hiện ngay sau khi gộp, đúng lúc con kế xuất hiện -> Hough nhận icon/chữ thành heo cấp 1 viền xám (hoặc viền đỏ) ở giữa bàn (log lượt 2,4,5,12,13: `before` có `[1, ~337, ~250, ~25]`), kéo `pred_err` lên 0.13-0.26 và làm mô phỏng sai; (b) `_wait_ready` trả khung ngay khi con kế vừa hiện nhưng heo còn đang gộp/hiệu ứng + con cầm còn đang trượt vào chỗ (lượt 11: nhận con cầm ở sai chỗ, cấp 1 trong khi thực tế đang cầm cấp 3 -> thả sai); (c) ứng viên thả của `choose_drop` gồm cả tâm heo cùng cấp (x = b.x) lẫn cạnh tiếp tuyến (b.x ± (r+r')*0.97) với CÙNG điểm gộp nên hay chọn cạnh tiếp tuyến (mong manh: lệch vài px là không chạm, không gộp); (d) hàm đánh giá chỉ phạt heo nhỏ bị kẹp >= 2 heo to với trọng số nhẹ (`w_trap`) nên L3 nằm giữa 2 L5, L1/L2 kẹt giữa tường và L5 không bị phạt đủ.
- `find_popups(img, box)` (MỚI): tìm băng điểm nổi bằng mặt nạ xám-nâu mờ (V 55-150, S 25-110, H 10-32) + hình thái, lọc theo hình chữ nhật dẹt (w >= 70, h 18-140, w/h >= 1.6). `_in_popup(cx, cy, r, popups)` (MỚI). `detect_pigs(img, box, thr, popups=None)`: thêm tham số `popups` (None = tự tìm), bỏ vòng tròn có TÂM trong băng điểm; heo cấp 1 (viền xám) bắt buộc `_pink_inside` (như con đang cầm). Thử trên 19 ảnh debug: mất đúng các heo giả (lượt 12, 13), không mất heo thật nào.
- `_wait_stable(adb, box, step, should_stop, frame, log)` (MỚI): sau khi con kế hiện, chụp lặp tới khi (1) hết băng điểm (tối đa `popup_max` 3s), (2) ảnh vùng bàn (đã che băng điểm) khác nhau < `stable_diff` 0.7 giữa 2 khung liên tiếp, (3) con cầm cùng cấp và đứng yên (<= 3px) - đủ `stable_need` 2 khung liền; quá `stable_max` 6s thì dùng khung hiện tại + log cảnh báo. Gọi cho khung đầu tiên (không gọi khi `test`) và sau mỗi `_wait_ready`. Tắt bằng `wait_stable: false`. Thời gian suy nghĩ tối thiểu mỗi lượt đổi 0.6s -> `think_min` 1.2s (vì `held_wait` giờ đã bị chờ yên chiếm).
- `EvalParams` thêm `w_block` (2.0), `w_wedge` (4.0), `w_direct` (2.0), `w_robust` (0.6); hàm mới `_block_wedge_penalty(balls, W, ep)` gọi từ cuối `evaluate`: phạt heo nhỏ nằm trên đường nối 2 heo to cùng cấp (>= 3) đang gần nhau (chặn gộp), và heo cấp <= 3 sát tường đang dính một heo to hơn từ 2 cấp trở lên (kẹt giữa tường và heo to).
- `choose_drop`: thưởng nhẹ (`w_direct` x cấp) khi thả THẲNG vào tâm heo cùng cấp (|x - b.x| <= 0.2*(r+r')) và có gộp; kiểm độ bền: mô phỏng lại ở x ± 1.2% chiều rộng khung, nước nào mất điểm nhiều khi lệch (mong manh) bị trừ `w_robust` x phần mất.
- Giữ nguyên tên hàm/biến/tham số cũ; field mới đều tuỳ chọn (có mặc định). Thử mô phỏng tự chơi (Pymunk, 7 ván, 35-45 lượt) cũ vs mới: điểm gộp xấp xỉ nhau (4 ván đầu mới hơn ~7%, 3 ván sau cũ hơn ~9% - trong khoảng nhiễu), nên KHÔNG kết luận được điểm số tốt hơn; phần chắc chắn là sửa nhận diện (popup, chờ yên) vì lỗi nằm ở đọc ảnh chứ không phải ở mô phỏng. So ván thật chưa có.
- CHƯA test trên LDPlayer thật. Nếu vẫn thấy lệch/đọc sớm: gửi lại `debug_pig/` + log; có thể chỉnh `stable_diff` (nhỏ hơn = chờ yên kỹ hơn), `w_block`, `w_robust`.

## Đợt mới (2026-10-07, Dashboard) - Hẹn Giờ: Lặp lại 00:00 = chạy 1 lần rồi xoá + chọn Hoạt Động bằng nút hàng ngang (patch `hen_gio_mot_lan.patch`; sửa `scheduler.py`, `dashboard_schedule.py`, `dashboard_dialogs.py`)

Yêu cầu: (1) Hẹn Giờ chưa có kiểu chạy 1 lần - để ô "Lặp lại" = 00:00 thì chạy đúng 1 lần rồi tự xoá lịch; (2) cửa sổ "Chọn Hoạt Động cho lịch này" hiển thị nút xếp hàng ngang giống "Chọn Hành Động Để Chạy" (Chạy Ngay). Kèm 2 câu hỏi (trả lời trong chat, KHÔNG đổi code): giờ lặp tối đa (code không giới hạn trên - `hhmm_to_hours` chỉ yêu cầu hh >= 0, mm 0-59) và thứ tự của "▶ CHẠY TẤT CẢ TÁC VỤ ĐANG CHỌN" (`run_selected_tasks`: sort theo (muc theo BẢNG CHỮ CÁI, thu_tu) - KHÔNG theo thứ tự Mục đã kéo ở "🔀 Sắp Xếp Hành Động" hay thứ tự tick).
- `scheduler.py`: khoá lịch mới `chay_mot_lan` (bool, tuỳ chọn); `is_one_shot(entry)`, `interval_text(entry)` ("00:00" cho lịch 1 lần). Lịch 1 lần vẫn lưu `interval_hours = 24` để toàn bộ phép tính lưới giờ (`is_due`/`next_due_time`/`missed_count`) giữ nguyên; `describe()` hiện "Chạy 1 lần lúc HH:MM rồi tự xoá".
- `dashboard_schedule.py`: `_save_row` dùng `hhmm_to_hours_allow_zero` (ô trống vẫn báo lỗi) - 00:00 -> `chay_mot_lan = True` + `interval_hours = 24`, giá trị khác -> bỏ cờ; đổi cờ cũng tính là "đổi giờ" (gọi `mark_triggered` để không chạy ngay sau khi lưu). Ô Lặp lại hiện "00:00" cho lịch 1 lần; cột sắp xếp "Lặp lại" coi 1 lần = 0. `_trigger_schedule` giờ trả `True/False` (False = bỏ qua vì thiếu Hoạt Động/Giả Lập; nơi gọi cũ không dùng giá trị trả về nên không ảnh hưởng). Hàm mới `_remove_one_shot_schedules(entries, reason)`: xoá lịch 1 lần khỏi `self.schedules` + `schedules.json`, gọi từ `_check_schedules` (sau khi trigger thành công) và `_handle_missed_schedules` (chạy bù xong thì xoá; chọn KHÔNG chạy bù cũng xoá vì mốc duy nhất đã qua). Nút "▶" Chạy Ngay thủ công KHÔNG xoá lịch (chỉ chạy thử). Trigger thất bại (False) thì GIỮ lịch lại. Lượt đã xếp hàng chờ giả lập bận vẫn chạy bình thường (job trong hàng chờ tự chứa đủ dữ liệu).
- `dashboard_dialogs.py::_open_multi_select_dialog`: tham số mới `button_mode=False` (mặc định giữ checklist cũ cho Tài Khoản/Hành Động Cuối/...). `button_mode=True`: cột trái là các `RoundedButton` trong `FlowBar` theo từng Mục (`📁 Mục`), bấm = chọn/bỏ chọn (nút xanh + số thứ tự, vd `2. Tên`), CHUỘT PHẢI = thêm lại 1 lần nữa khi `allow_duplicates` (nút hiện `1,4. Tên`); vẫn tạo BooleanVar ẩn nên Tất cả/Bỏ chọn/chọn nhanh theo nhóm/✕ cột phải chạy như cũ. Chỉ `_pick_activities` trong `dashboard_schedule.py` truyền `button_mode=True`.
- Test (sandbox, Xvfb): dialog button_mode chọn/bỏ chọn/chuột phải/Lưu ra đúng `['t2','t2']`, chế độ checkbox cũ vẫn mở được; `scheduler`: lịch 1 lần mô tả đúng, lưu lúc 06:00 -> chưa đến hạn 06:30, đến hạn 07:00; `_remove_one_shot_schedules` chỉ xoá lịch 1 lần. Chưa test trên Windows thật. Lưu ý: nếu cửa sổ Hẹn Giờ đang MỞ đúng lúc lịch 1 lần tự xoá thì dòng đó vẫn còn trên màn hình tới khi mở lại cửa sổ (đừng bấm 💾 dòng đó - sẽ tạo lại lịch).

## Đợt mới (2026-10-07, Dashboard) - Đưa Lên Trên + Chọn nhiều Hành Động + bảng Hẹn Giờ thẳng cột (patch `dashboard_ui_fixes.patch`; sửa `dashboard_emulators.py`, `dashboard_tasks.py`, `dashboard_schedule.py`)

Yêu cầu: (1) nút "⬆ Đưa Lên Trên" không có tác dụng (ô 📌 ghim thì ổn); (2) "Chọn Hành Động Để Chạy" chọn được NHIỀU hành động, chạy theo thứ tự chọn, thêm list chạy + nút xếp hàng ngang ở dưới; (3) cửa sổ Hẹn Giờ Tự Động: tiêu đề lệch nội dung, cột "🎯 HĐ / 🔗 GL-TK" và "Tên GL/TK/HĐ" dính nhau không kéo được, thêm nút chọn tất cả / bỏ chọn tất cả.
- `dashboard_emulators.py::bring_selected_emulators_to_front`: trước đây chỉ `SetWindowPos(HWND_TOP, ..., SWP_NOACTIVATE)` - Windows bỏ qua khi tiến trình gọi không phải cửa sổ đang focus. Giờ đặt HWND_TOPMOST rồi trả HWND_NOTOPMOST ngay (nhảy lên đầu thứ tự xếp lớp thường, KHÔNG ghim) + `BringWindowToTop`; giả lập đang ghim 📌 (`_topmost_emu_indexes`) thì giữ TOPMOST.
- `dashboard_tasks.py::_open_task_picker`: bấm nút = chọn/bỏ chọn (nút hiện số thứ tự + màu xanh, Nhóm Hành Động chọn xen kẽ được); dưới cùng có "📋 Danh sách chạy" (các chip xếp hàng ngang, bấm chip = bỏ) + hàng nút "▶ Chạy (N)", "☐ Bỏ Chọn Tất Cả", "✖ Đóng". Chạy: 1 Hoạt Động / toàn Hoạt Động thường -> `_start_run`/`_start_run_with_accounts` theo ĐÚNG thứ tự chọn (giữ Tự Login/Xoay Vòng như cũ, helper `_start_tasks`); 1 Nhóm -> `_run_group_from_ui` như cũ; có Nhóm trong danh sách nhiều mục -> gộp thành chuỗi id (`id` / `GROUP:<id>`) chạy như 1 Nhóm (lúc này KHÔNG chạy Tự Login riêng trước từng Hoạt Động, giống chạy Nhóm). Nhóm chưa soạn bước thì báo và không chạy.
- `dashboard_schedule.py::_open_schedule_manager`: độ rộng cột đổi từ "số ký tự" sang PIXEL (`col_width`, `COL_MIN_PX`, `ROW_CELL_H`, `HEADER_CELL_H`); header và MỌI dòng lịch dựng từ các ô Frame cố định (`pack_propagate(False)`, hàm `_mk_cell` trong `_add_row`) nên luôn thẳng hàng; mọi cột (kể cả "gan" và "smart") đều có thanh kéo bên phải tiêu đề (đồng thời là vạch phân tách), kéo là đổi width cả header + mọi dòng; ô "gan" chứa các nút 🎯/🔗/🏁/🧩 + ⏱ + biểu tượng chế độ (cần ~320px, mặc định 340). Thêm "☑ Chọn Tất Cả" / "☐ Bỏ Chọn Tất Cả" ở thanh dưới: tick/bỏ tick ô "Bật" của mọi lịch ĐANG HIỂN THỊ (lịch bị ẩn do lọc giả lập không đổi); `row_record["bat_var"]`; vẫn phải bấm "💾 Lưu Tất Cả" để lưu.
- Test (sandbox, Xvfb + stub win32): header/dòng khớp từng pixel, kéo cột cập nhật đồng loạt, 2 nút chọn tất cả đúng; popup chọn nhiều ra đúng thứ tự `['t3','t6']`, trộn Nhóm ra `['t5','GROUP:nhom_1','t2']`. Chưa test trên Windows thật: nút Đưa Lên Trên (cần thử với LDPlayer thật).

## Đợt mới (2026-10-07, Bot) - 🐷 Auto Lợn Giống (game ghép heo kiểu Suika) (patch `pig_bot.patch`; file MỚI `pig_bot.py`; sửa `logic_engine.py`, `gui_manual_steps.py`, `gui_canvas.py`, `gui_ui_build.py`, `gui_steplist_ops.py`, `gui_step_edit.py`, `build_portable.py`)

Yêu cầu: bot tự chơi game "Lợn giống" (thả heo, 2 con cùng cấp CHẠM THẬT thì gộp, 10 cấp, heo đỏ cấp 10 không gộp, con thả ngẫu nhiên cấp 1-4), mục tiêu ghép được nhiều heo cấp cao nhất; thể lực tối đa 300 tự hồi, dưới 10 thì dừng. Tích hợp như 2048/Ngưu Ma Vương.
- `pig_bot.py` (mới): `run_auto_pig_step(adb, step, should_stop, log)`. Mỗi lượt: chụp -> `detect_pigs` (Hough theo bán kính từng cấp từ lớn xuống nhỏ + kiểm tra vòng viền theo cửa sổ hue từng nhóm: ngọc/xanh/tím/vàng/đỏ, heo cấp 1 viền xám; con nhỏ nằm trong tâm con lớn bị loại; cấp chốt theo bán kính gần nhất trong nhóm màu) -> `detect_held` (con đang cầm, cấp 1-4) -> `choose_drop` (mô phỏng Pymunk ~25 vị trí thả + vị trí kề heo cùng cấp, giữ top 6 rồi thử tiếp con kế ngẫu nhiên 1-4, chấm bằng `evaluate`: điểm gộp 2^cấp, phạt đống cao/diện tích/heo nhỏ bị kẹp, thưởng cặp cùng cấp sát nhau + heo lớn nằm thấp + cấp cao nhất) -> bấm `adb.tap_px` (hoặc `swipe_hold_px` khi `drop_mode=swipe`) -> `_wait_settle` (so khung bàn liên tiếp) -> lặp.
- Luật mô phỏng: gộp khi khoảng cách tâm <= r1+r2 (+`merge_eps`); đỏ không gộp; con mới ở trung điểm. Pymunk 6.x/7.x đều chạy (không dùng collision handler). ~4ms/lần mô phỏng, ~1-3s/lượt cả nhận diện.
- Dừng khi: thể lực (OCR `n/300` ở `stamina_box`) < `min_stamina` (mặc định 10; đọc lúc đầu + mỗi `stamina_every`=25 lượt), hết `max_turns`/`max_seconds`, Dừng, không đọc được con cầm 6 lần liền, hoặc màn hình không đổi sau 4 lần thả. `test: true` = chỉ tính + lưu ảnh kế hoạch `debug_pig/pig_NNNN.png`; mọi lượt ghi `debug_pig/pig_log.jsonl` (trạng thái trước, dự đoán, vị trí thả) để hiệu chỉnh mô phỏng sau này; log in "sai số dự đoán" giữa mô phỏng và ảnh thật.
- GUI: nút "🐷 Auto Lợn Giống" + menu chuột phải; kéo khung bao đúng KHUNG NÉT ĐỨT của bàn trên Preview (`board_from/board_to`); chuột phải bước: đổi TEST/THẬT, chọn lại khung. Cần `pip install pymunk` (đã thêm vào `build_portable.REQUIREMENTS`); thiếu Pymunk thì bước báo lỗi rõ và dừng.
- Test (sandbox, headless): nhận diện đúng 16/17, 14, 11 heo trên 3 ảnh máy 946x2048 (thiếu tối đa 1 heo cấp 1); mô phỏng: thả L3 lên L3 -> L4, đỏ+đỏ không gộp, L2 cạnh L2 có hở không gộp; vòng lặp `run_auto_pig_step` chạy với ADB giả (bấm đúng toạ độ trong khung, dừng khi thể lực 5 < 10, chế độ test không bấm). CHƯA chạy trên LDPlayer thật: chưa kiểm chứng (1) điểm bấm `tap_y`/chế độ `tap` có thả đúng x không, (2) tham số vật lý mặc định (gravity/damping/friction/elasticity) so với game thật, (3) ngưỡng nhận diện ở độ phân giải giả lập, (4) vị trí `stamina_box`, (5) điều kiện thua thật của game.

## Đợt mới (2026-10-05, GUI) - "🧪 Test Quét Ảnh": thêm chọn VÙNG QUÉT (áp SAU `popup_footer.patch`; patch `image_test_region.patch`; sửa `gui_image_test.py`, `gui_capture.py`)

Yêu cầu: test quét ảnh có thêm chọn vùng quét.
- Cửa sổ test có thêm dòng "Vùng quét: toàn màn hình / x%,y% → x%,y%" + nút "🖼️ Chọn Vùng..." (mở `RegionPickerDialog` của `gui_dialogs_ifgroup.py` trên ảnh `current_screen_cv`, chưa có thì tự chụp; chưa kết nối thì báo lưu ý) + nút "🖥️ Toàn Màn" (bỏ vùng). Các hàng lưới phía dưới dời 4->5, 5->6, 6->7.
- Vùng lưu ở `self._img_test_region` (None hoặc [x1,y1,x2,y2] tỉ lệ 0..1 - CÙNG định dạng `step["region"]`, nên test xong đặt y hệt cho bước ảnh). Mỗi lần mở cửa sổ reset về toàn màn hình (giống ảnh mẫu).
- `_img_test_worker` đọc lại `self._img_test_region` MỖI vòng nên đổi vùng khi đang quét có hiệu lực ngay (log "đổi vùng quét"), truyền `region=` vào `find_image_on_screen`/`find_image_all_modes` (2 hàm này vốn đã hỗ trợ region, toạ độ trả về vẫn là toạ độ TOÀN màn hình). Log "bắt đầu quét" in thêm vùng. Vùng nhỏ hơn ảnh mẫu (px) -> cảnh báo 1 lần/vùng vì khi đó điểm luôn 0.000.
- Preview: khung vùng quét màu vàng + chữ "SCAN AREA" vẽ ở `gui_capture.render_preview` (thuộc tính `_img_test_region_ov`, vẽ TRƯỚC khung FOUND); tắt khi đóng cửa sổ test.
- Test (sandbox, headless): ảnh mẫu nằm ở (0.825, 0.775): quét toàn màn và vùng chứa ảnh đều ra đúng toạ độ toàn màn hình; vùng loại trừ ảnh -> không thấy (0.09); vùng nhỏ hơn mẫu -> (None, 0.0); `find_image_all_modes` tương tự. CHƯA chạy giao diện Tk thật (bố cục, hộp chọn vùng, khung vàng) trên Windows.

## Đợt mới (2026-10-05, Dashboard) - popup "Điều khiển": thêm chân popup "⏰ Lịch kế tiếp" luôn hiện (áp SAU `chain_schedule.patch`; patch `popup_footer.patch`; chỉ sửa `dashboard_popup_ctl.py`)

Vấn đề: dòng "⏰ Tiếp: ..." chỉ nằm trong từng dòng giả lập ĐANG CHẠY, nên khi không có giả lập nào chạy (popup chỉ hiện "Không có giả lập nào đang chạy") thì popup không cho thấy lịch hẹn giờ kế tiếp.
- Thêm chân popup (có đường kẻ ngăn) với nhãn `self._ctl_footer_next`: "⏰ Lịch kế tiếp: <tên lịch> lúc hh:mm (còn ...)" = lịch BẬT sớm nhất của mọi giả lập (`_next_schedule_text(None)`), hoặc "chưa có lịch hẹn giờ nào đang BẬT". Tự cập nhật theo nhịp 0,4s của `_ctl_refresh_rows` (chỉ `config` khi chữ đổi). Hàm mới `_ctl_footer_text()`. Dòng "⏰ Tiếp:" trong từng dòng giả lập giữ nguyên.
- CHƯA chạy giao diện Tk thật (chỉ biên dịch).

## Đợt mới (2026-10-04, Dashboard) - Hẹn Giờ: tuỳ chọn "⏱ tính từ lúc chạy thật" cho từng lịch (áp SAU `next_schedule.patch`; patch `chain_schedule.patch`; sửa `scheduler.py`, `dashboard_schedule.py`, `dashboard_theme.py`)

Yêu cầu: mặc định lịch là LƯỚI GIỜ CỐ ĐỊNH (3:30 lặp 4h -> 3:30, 7:30, 11:30... dù lượt trước chạy trễ); thêm TUỲ CHỌN để mốc kế tiếp tính từ lúc chạy thật (tới 4:00 mới chạy được -> lần sau 8:00).
- Khoá lịch MỚI (tuỳ chọn, không có = như cũ, KHÔNG cần migrate): `tinh_tu_luc_chay` (bool) và `lan_chay_that_luc` (ISO, lúc 1 giả lập của lịch THỰC SỰ bắt đầu chạy; khác `lan_chay_luc` = lúc trigger, có thể sớm hơn nếu giả lập bận phải xếp hàng chờ).
- `scheduler.py`: hàm `_chain_due_time(entry)` = (`lan_chay_that_luc`, hoặc `lan_chay_luc` nếu lượt trigger mới hơn mà chưa kịp bắt đầu - tạm tính để không trigger chồng) + `interval_hours`. Trả về None (-> lưới cố định như cũ) khi không bật chế độ, hoặc lịch CHƯA TỪNG thực sự chạy (lượt đầu vẫn theo Giờ hẹn). `_is_due_ignoring_bat`, `last_due_time` (None nếu chưa tới hạn), `next_due_time` (đã quá hạn thì trả về bây giờ), `missed_count`, `describe` (thêm "(⏱ tính từ lúc chạy thật)") đều rẽ nhánh theo hàm này; các nơi gọi khác không đổi.
- `dashboard_schedule.py`: `_start_schedule_worker(..., schedule_id=None)` gọi `_note_schedule_actual_start(schedule_id)` (ghi `lan_chay_that_luc` + lưu file, điều phối qua `root.after` vì có thể gọi từ luồng nền); job hàng chờ `kind=="schedule"` mang thêm `schedule_id` (job cũ không có khoá này vẫn chạy bình thường). Dòng lịch có ô tick "⏱" (sau nút 🧩, có tooltip); `_save_row` lưu/xoá `tinh_tu_luc_chay`, đổi ô này tính là "đổi lịch" (đặt `lan_chay_luc` = bây giờ như đổi giờ/lặp lại, tránh tự chạy ngay), và CHẶN lưu nếu bật ⏱ mà ô Giờ hẹn có NHIỀU mốc (sau lần chạy thật đầu tiên mốc phụ sẽ bị bỏ qua nên báo lỗi rõ ràng).
- `dashboard_theme.py`: HELP_TEXT mục 7 thêm ý g) giải thích ô ⏱.
- Hành vi cần biết: nhiều giả lập trong 1 lịch -> tính từ giả lập bắt đầu chạy SAU CÙNG; "▶ Chạy Ngay" và "bỏ qua lịch đã lỡ" (đặt "vừa chạy xong") ở chế độ ⏱ cũng dời mốc kế = lúc đó + Lặp lại; xoá job khỏi Hàng Chờ thì mốc kế tạm tính từ lúc trigger.
- Test (sandbox): tắt ⏱ -> so với `scheduler.py` bản cũ trên 4000 lịch ngẫu nhiên x 6 hàm (24000 phép so), 0 khác biệt; bật ⏱ nhưng chưa chạy thật = y hệt lưới; ví dụ 3:30 lặp 4h trigger 3:30:05, chạy thật 4:00:10 -> mốc 7:30 KHÔNG còn đến hạn, kế tiếp 8:00:10, đúng cả trường hợp đang xếp hàng chờ/đổi cờ/ISO hỏng; hook ghi `lan_chay_that_luc` chỉ với lịch bật ⏱ và chỉ lưu 1 lần. CHƯA chạy giao diện Tk thật (ô tick ⏱, Tooltip, hộp thoại lỗi nhiều mốc) trên Windows.

## Đợt mới (2026-10-04, Dashboard) - thêm "⏰ hành động hẹn giờ kế tiếp" vào popup Dừng/Tạm Dừng + Nhật Ký thời gian thực (patch `next_schedule.patch`, áp lên bản repo gốc; sửa `dashboard_schedule.py`, `dashboard_popup_ctl.py`, `dashboard_ui.py`, `dashboard_log.py`)

Yêu cầu: popup tạm dừng và nhật ký thời gian thực thêm phần "hành động tiếp theo (hẹn giờ)".
- `dashboard_schedule.py` (ScheduleMixin): thêm `_next_schedule_for_emulator(idx|None)` (lịch Hẹn Giờ BẬT + đã có Hoạt Động + có giả lập đó trong `gan_may_tk`, lấy mốc sớm nhất qua `scheduler.next_due_time`), `_next_schedule_text(idx|None)` (chuỗi "Tên lịch lúc hh:mm (còn 1g05p)", cache 10s vì popup vẽ lại mỗi 0,4s), `_fmt_countdown`. Không đổi hàm cũ.
- `dashboard_popup_ctl.py`: mỗi dòng giả lập có thêm dòng nhỏ màu teal "⏰ Tiếp: ..." (dưới dòng trạng thái Hoạt Động, TK i/n), tự cập nhật; không có lịch thì "⏰ Tiếp: chưa có lịch hẹn giờ"; cắt tối đa 46 ký tự để popup không bị giãn rộng (`_CTL_NEXT_MAX_CHARS`).
- `dashboard_ui.py` + `dashboard_log.py`: thêm dòng "⏰ Kế tiếp (hẹn giờ):" (`self.lbl_next_action`) ngay dưới dòng "⏳ Đang chạy" ở thanh Nhật Ký; mỗi giả lập đang bận 1 đoạn "[tên] lịch lúc hh:mm (còn ...)", không giả lập nào bận thì hiện lịch sớm nhất toàn danh sách. Làm mới khi trạng thái "Đang chạy" đổi (`_set_current_task_status`) và mỗi 5s (`_next_action_tick`).
- Hiểu "hành động tiếp theo (hẹn giờ)" = LỊCH HẸN GIỜ sắp chạy (không phải Hoạt Động kế trong cùng phiên). Nếu muốn hiện thêm tên các Hoạt Động trong lịch đó thì báo để thêm.
- Test (sandbox, không có tkinter nên stub): helper trả đúng lịch sớm nhất theo từng giả lập, bỏ lịch TẮT/chưa gán Hoạt Động, giả lập không có lịch -> rỗng, đếm ngược đúng. CHƯA chạy giao diện Tk thật trên Windows.

## Đợt mới (2026-10-04, Ngưu Ma Vương #16) - NỘ dùng như bình thường khi có nhện + log quái bị bỏ (áp SAU #15 / `thtg_spider.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_spider_fix.patch`)

Người dùng: "vẫn dùng nộ như bình thường, không dùng được cũng không ảnh hưởng gì, chỉ ưu tiên diệt hết nhện" + "thỉnh thoảng bot bỏ qua không ăn quái to mặc dù ăn được".
- `spider_lock_rage` mặc định ĐỔI true -> false: bot vẫn đọc/bấm nộ như cũ kể cả khi có nhện (đặt true mới bỏ qua nộ). Khi false không tốn công đếm nhện/dò ổ khoá ở `run()`. `_battle_gone` vẫn coi ổ khoá là còn trong trận (vô hại).
- KIỂM TRA BỎ QUÁI (sandbox): bộ giải so với bản tham chiếu (tắt phạt vị trí cuối, 3 triệu nút) trên ~3800 bàn giống thật (3 màu, 4 ô gỗ, 2-4 quái, có/không nhện) + 62 bàn có lồng màu/kim cương/gỗ mở/`turns_left`: 0 bàn bỏ sót quái ăn được (4/62 chỉ là chưa chứng minh tối ưu nhưng vẫn đủ quái). => khi bot bỏ quái, nguyên nhân gần như chắc chắn nằm ở ĐỌC ẢNH (số bước đọc cao hơn thật nên bot tưởng không đủ bước; hoặc quái bị nhận thành thú thường), KHÔNG ở bộ giải.
- Trọng số nhện: đo 28 bàn có nhện: w_spider 500/2000/3000/5000 diệt nhện 14/18/21/21, tổng quái 57/57/56/56 -> ưu tiên nhện chỉ làm mất 1 quái ở 1/28 bàn (khi nhện xung đột với 2 quái khác); giữ 5000.
- Log MỚI mỗi lượt: "quái BỎ lại lượt này: (r,c) cần N [NHỆN] [đọc số CHƯA chắc] [bộ giải đã chứng minh không ăn thêm được | chưa chứng minh tối ưu]" -> thấy ngay quái nào bị bỏ và vì sao. Gặp lại lỗi thì gửi dòng log này + ảnh `*_ke_hoach.png`/`*_truoc_chien.png` của lượt đó.
- CHƯA XÁC NHẬN: chưa có ảnh/log thật của lượt bị bỏ quái; chưa rõ luật thật là bước >= N hay bước+1 >= N (field `count_step_first`): nếu bot bỏ quái khi số bước gom được đúng bằng N-1 thì thử `count_step_first` = true.

## Đợt mới (2026-10-04, Ngưu Ma Vương #15) - NHỆN: khoá nộ + ưu tiên diệt hết nhện + sửa lệch khung bàn cờ map mới (áp SAU #14 / `thtg_ocr_speed.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_spider.patch`)

Yêu cầu: map mới có thêm con NHỆN; còn nhện thì thanh nộ bị khoá (không dùng được nộ) nên phải ưu tiên tiêu diệt toàn bộ nhện.
Ảnh người dùng gửi: nhện ở ô (0,0) (mạng nhện ở nền ô, tóc/cánh tím đen, chỉ có số bước "5" ở góc, KHÔNG có đồng hồ cát), thanh nộ hiện ổ khoá + "0/1000".
- NHẬN DIỆN NHỆN (`Cell.mtype == "spider"`): trong `BoardDetector.classify`, ô đã là quái to thì xét thêm khớp mẫu `templates/thtg_spider_*.png` (`tpl_spiders`, ngưỡng `spider_thr` 0.6; tuỳ chọn) HOẶC tỉ lệ pixel tím-đen ở nửa trên ô >= `SPIDER_PURPLE_MIN` 0.12 (`_spider_purple`; đo trên ảnh: nhện 0.291, thỏ 0.024, chuột 0.001, thú thường <= 0.05). Nhện không có đồng hồ cát nên `detect`/`_vote_monsters` KHÔNG đọc lượt đếm ngược của nhện (turns = 0) -> đỡ đọc nhầm, nhanh hơn. Thêm mẫu: `python thtg_bot.py --add-spider anh.png HÀNG CỘT` (`add_spider_template`, dùng chung `add_monster_template(prefix=...)`).
- ƯU TIÊN DIỆT NHỆN: `SolverParams.monster_weights` thêm `"spider": 5000.0` (nhện = w_kill 1000 + 5000 = 6000 điểm, hơn 3 quái thường không khẩn cấp cộng lại 3x1500; quái thường đếm ngược 1 lượt vẫn ~5500). Dùng chung hàm `monster_extra` nên cả bộ giải chính xác `thtg_solver.py` (không sửa) lẫn beam đều theo. Field bước: `w_spider` (5000).
- KHOÁ NỘ: `run()` mỗi lượt đếm nhện (`_count_spiders`, chỉ phân loại 49 ô, không OCR) + dò ổ khoá ở thanh nộ (`_rage_lock_visible`, đĩa xám sáng tại (0.270w, 0.938h), đo 0.82 so với 0.2 xung quanh, ngưỡng 0.6). Còn nhện HOẶC thấy ổ khoá -> BỎ QUA đọc/bấm nộ (trước đây nộ đầy mà bị khoá thì bot bấm ảnh nhân vật + Chiến phí lượt, và OCR thanh nộ bị ổ khoá che gây cảnh báo). Log khi ĐỔI trạng thái: "nộ đang bị KHOÁ (N nhện...)" / "hết nhện -> nộ đã mở khoá". Field bước: `spider_lock_rage` (true; false = bỏ qua luật khoá nộ).
- `_battle_gone`: thấy ổ khoá cũng coi là còn trong trận (OCR không đọc được thanh nộ khi bị khoá, tránh kết luận nhầm đã thoát bàn cờ).
- `play_turn`: log số nhện + "kế hoạch diệt HẾT x/y nhện" (cảnh báo nếu chưa hết); ghi chú ảnh kế hoạch có dòng "Nhện (hàng, cột, số bước cần)". `draw_plan`: nhãn "NHEN n" + "NHEN DIET/BO", tiêu đề có "NHEN a/b (no bi khoa)". `board_from_strings`/`Board.pretty`: ký hiệu `S` = nhện (số bước lấy từ monsters[(r,c)], mặc định 5).
- SỬA LỆCH KHUNG BÀN CỜ map mới: `find_board_rect` đo bàn cờ cao 745px (thật 700) do nền trời be sát trên bàn (cách 1 vạch khung 2px) mà vẫn lọt ngưỡng 12% -> `top` = 355 thay vì 392 (hàng 0 lệch gần nửa ô, bấm trượt). Nay lệch > 3% thì thử cách dự phòng (lấy cụm be CUỐI = bàn cờ) trước, cách cũ giữ làm phương án cuối (`cand`). Ảnh người dùng: top 355 -> 392, pitch 100.14.
- Test (sandbox, ảnh người dùng; không có thư mục templates/ trong repo nên đặt `find_geometry` tay): nhận ra nhện (0,0) cần 5 (đọc số đúng), thỏ (0,6) 6/đếm ngược 3, chuột (5,3) 7/đếm ngược 2, 4 ô gỗ đóng, mèo trong mây (3,3) là thú thường; kế hoạch 24 bước diệt đủ 3/3 quái (kể cả nhện); 150 bàn ngẫu nhiên có 1-2 nhện + 1-3 quái: 0 bàn diệt ít nhện hơn mức tối đa khả dĩ, 20 bàn nhờ ưu tiên mà diệt thêm nhện so với trọng số ngang quái thường; 60 bàn KHÔNG nhện: đường đi y hệt bản trước (60/60); chạy `run()` với adb giả: có nhện + nộ "đầy" -> 0 lần đọc nộ, KHÔNG bấm ảnh nhân vật (25 lần bấm = 24 ô + Chiến); `spider_lock_rage=false` -> bấm nộ như cũ; ảnh đã xoá nhện + xoá ổ khoá -> đếm 0 nhện, không thấy khoá.
- CHƯA XÁC NHẬN trên máy thật: (1) chỉ có 1 ảnh nhện (kiểu nhận bằng màu tím-đen dựa trên ảnh này; nếu có loại nhện khác màu, dùng `--add-spider` để thêm mẫu); (2) ổ khoá chưa có ảnh lúc MỞ khoá để so (nên nhận nhện là căn cứ chính, ổ khoá chỉ phụ; nếu ổ khoá nhận nhầm khiến bot không bao giờ dùng nộ thì đặt `spider_lock_rage` = false hoặc báo để chỉnh ngưỡng 0.6); (3) giả định nhện có số bước ở góc như quái thường (đã đọc đúng "5" trên ảnh); (4) khoá nộ hết ngay khi diệt xong nhện (bot lượt sau tự thấy 0 nhện và dùng nộ lại).

## Đợt mới (2026-10-04, Ngưu Ma Vương #14) - LƯỢT MẤT 50-125s: do GỌI TESSERACT QUÁ NHIỀU LẦN (áp SAU #13 / `thtg_cage_exit.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_ocr_speed.patch`)

Người dùng gửi log 1 trận (lượt 3-8): bấm Chiến xong rất lâu sau mới đánh tiếp. Phân tích mốc giờ trong log: chờ bàn cờ sẵn sàng chỉ 7-20s (hoạt ảnh chạy, bình thường) nhưng từ lúc bàn cờ sẵn sàng tới dòng "quái to/lồng" mất 49-94s, đọc "Hiệp còn lại" 3-5s, bấm ô + lưu ảnh 1-11s. => nút cổ chai là OCR sau khi bàn cờ yên, KHÔNG phải thời gian chờ.
- NGUYÊN NHÂN: mỗi `pytesseract.image_to_string` là 1 tiến trình tesseract.exe mới (Windows ~0.3-1s). `_turns_votes` (đếm ngược trên đồng hồ cát) gọi tới 24 lần cho MỖI quái (4 ngưỡng x 2 độ mỏng x 3 psm), `_number_votes` fallback 12 lần, `read_turns_left` 24 lần, `read_rage` 5 lần/hộp (dựng hết rồi mới parse). Đo sandbox trên 49 ô: 502 lần chạy tesseract.
- `_tess_batch`/`_tess_digits` (MỚI): OCR cả LÔ ảnh bằng 1 lần chạy tesseract (danh sách ảnh, trang cách nhau bằng \f); lô lỗi thì rơi về từng ảnh một như cũ. `_turns_votes`: lần 1 chạy psm 10 cho 8 biến thể, >=3 phiếu cùng số thì dừng; không thì chạy thêm psm 8 và 13 (tối đa 3 tiến trình thay vì 24). `_number_votes` fallback 12 -> 4; `read_turns_left` 24 -> 4; `_rage_white_ocr` 3 -> 1.
- `read_rage`: đọc lười - parse từng nguồn OCR (chữ trắng -> adb OCR -> OCR thường), đọc được là dừng (trước: chạy hết 5 nguồn rồi mới parse).
- Đọc số/lượt các quái SONG SONG (`_pmap`, `OCR_WORKERS`=3, `BoardDetector.ocr_workers`) trong `detect` và `_vote_monsters`.
- Log MỚI mỗi lượt: `thời gian lượt N: chờ bàn cờ, đọc nộ, nhận diện+đọc số quái, bỏ phiếu quái, đọc hiệp, giải, bấm ô (cộng ...)` -> thấy ngay lượt mất ở đâu.
- Test (sandbox, ảnh lượt 2): kết quả đọc số/lượt GIỐNG HỆT bản cũ trên 49 ô (0 khác); tesseract 502 -> 66 lần (`_turns_votes`), 24 -> 8 (`_number_votes`); chạy trọn 1 lượt 8-10s -> 2.3s; ép lô lỗi thì kết quả vẫn y hệt; solver vẫn tối ưu 90/90.
- CHƯA XÁC NHẬN trên Windows thật: chế độ danh sách ảnh của tesseract.exe (đã thử 5.3.4 Linux; nếu lỗi sẽ tự rơi về cách cũ = chậm như trước, không sai kết quả). Cần xem dòng `thời gian lượt` trên máy thật.
- Ý "nghỉ 1s/bước rồi đợi đủ 49 ô": không cần sửa code, đặt `attack_wait_per_step`=1.0, `attack_wait_base`=0, `attack_wait_per_kill`=0 là được; nhưng không nhanh hơn vì `_settle` đã đợi đủ 49 ô đứng yên 3 khung (thích nghi theo hoạt ảnh).

## Đợt mới (2026-10-04, Ngưu Ma Vương #13) - LỒNG XANH LÁ bị nhận nhầm thành quái + ảnh kiểm tra ghi màu lồng + THOÁT NGAY khi ra khỏi bàn cờ (áp SAU #12 / `thtg_cage5.patch`, chỉ sửa `thtg_bot.py`; patch `thtg_cage_exit.patch`)

Người dùng báo: (1) "vẫn nhận diện ô lồng sai, có 4 loại lồng xanh lá / xanh lục / nâu (cam) / đỏ; trên ảnh lồng cam thành xanh lục, xanh lá thành cam, cam lại thành xanh lục"; (2) 21 bước di chuyển tính từ lúc bấm Chiến mất tối đa ~20s (nên thời gian chờ là bình thường); (3) "không thấy ô nộ hoặc nhân vật chính thì là đã thoát bàn cờ, kết thúc luôn".
- NGUYÊN NHÂN (1), đo trên ảnh `113721_luot2_truoc_chien.png`: ảnh kế hoạch vẽ MỌI lồng viền cyan ("LONG") bất kể màu -> cyan chỉ nghĩa là "nhận ra là lồng", KHÔNG phải màu; viền CAM + chữ "BO" là ô bị nhận là QUÁI. Lồng xanh lá (3,3) bị nhận thành quái "5 BO" vì mặt nạ xanh lục trong `_cage_info` quá chặt (s>=90, v>=150, h>=35: chỉ 5 cột, cần >=12) trong khi thanh lồng xanh lá NHẠT. Lồng cam (1,5) nhận đúng cam (bò).
- `_cage_info`: mặt nạ xanh lá nới thành h 30-80, s>=50, v>=140 -> lồng (3,3) đo 0.92 + 24 cột (nhận ra, màu ếch); quái có hào quang xanh chỉ 0.2 + 6 cột, không nhầm.
- `draw_plan`: ô lồng giờ ghi MÀU bot nhận được ở góc dưới trái (`_CAGE_COLOR_LABEL`: XANH LA / CAM / XANH DG / DO / MAU ?), viền cyan vẫn chỉ báo "là lồng".
- THOÁT NGAY: `_battle_gone` + `_settle`: khi không thấy nhân vật (`find_geometry`), không thấy khung bàn cờ (`find_board_rect`), không thấy nút Chiến (`_attack_button_visible`, cam bão hoà >= 0.20 ở góc dưới phải) và không đọc được thanh nộ (`read_rage`) trong `gone_frames` (3) khung liên tiếp thì `_left_board = True`, `run` kết thúc trả True. Cố ý chặt hơn "không thấy nhân vật" vì lúc bấm Chiến nhân vật chạy đi (vắng tới ~20s) mà vẫn còn trong trận. Field mới của bước: `exit_when_gone` (true), `gone_frames` (3). Tắt = hành vi cũ (chờ hết `settle_max`).
- Test (sandbox): màn đen -> thoát sau 0.3s thay vì chờ 20s; khung còn nút Chiến nhưng vắng nhân vật -> KHÔNG thoát; thanh nộ đọc được -> không thoát; `exit_when_gone=false` -> không thoát; 90 bàn ngẫu nhiên solve vẫn tối ưu (0.01-0.03s TB).
- CHƯA XÁC NHẬN: màu lồng cam/đỏ/xanh dương trên ảnh thật khác (ảnh kiểm tra bị chữ vẽ đè nên chỉ đo được lồng xanh lá + cam); ngưỡng nút Chiến chưa thử trên màn hình NGOÀI trận (an toàn: nếu không nhận ra thì chỉ chờ `settle_max` như cũ). Nếu lồng đỏ/xanh dương vẫn sai, gửi ảnh GỐC (không vẽ đè) của lượt đó.

## Đợt mới (2026-10-04, Ngưu Ma Vương #12) - LỒNG CÓ MÀU: nhận ra lồng xanh dương + lồng chỉ đi qua khi cùng màu con đang nối (áp SAU #11 / `thtg_cage5.patch`, sửa `thtg_bot.py` + `thtg_solver.py`)

Người dùng báo bot "toàn đổi màu qua lồng" (ảnh lượt 6: mèo -> lồng -> heo, heo -> lồng -> mèo). Luật thật: lồng CÓ MÀU, đang nối con đỏ thì chỉ đi qua lồng đỏ, đi qua xong vẫn nối tiếp đỏ.
- NGUYÊN NHÂN thật của việc "đổi màu": `_is_cage` chỉ dò khung HỒNG/CAM nên lồng XANH DƯƠNG bị nhận nhầm thành QUÁI TO (ảnh kế hoạch ghi "5 DIET" ở các lồng xanh, "diệt 4/8 quái to" tính cả lồng) -> diệt "quái" được đổi màu tự do. Luật giữ màu của #6 vốn đúng, chỉ áp cho lồng nhận ra được.
- `_cage_info` (mới, `_is_cage` giữ tên cũ gọi vào): thêm dò khung xanh dương (đo: 0.80-0.91 thanh trên + 29-34 cột), xanh lục (CHƯA có ảnh để kiểm), và trả MÀU lồng theo màu khung: xanh dương = mèo(2), hồng/đỏ = heo(3), cam = bò(1), lục = ếch(0). Màu lưu ở `Cell.color` của ô lồng (-1 = không rõ -> qua được mọi màu). `classify` chỉ cần dấu hiệu số >= 25 (trước 60) khi khung lồng đã rõ.
- `_step`: đi qua lồng khi đang nối màu X mà lồng màu Y != X (cả hai đã biết) -> KHÔNG đi được; qua xong giữ màu X. `_to_exact_grid` gửi màu lồng cho `thtg_solver.py` (kind "L" tuple[1]); `solve_exact`: thêm mảng `lcol`, ô lồng khác màu bị loại khỏi ứng viên (cận trên vẫn coi lồng là cầu nối - nới lỏng, vẫn hợp lệ). `board_from_strings`: `LF/LO/LC/LP` = lồng màu ếch/bò/mèo/heo, `L` = không rõ.
- Test (sandbox, 2 ảnh người dùng gửi, khung đặt tay vì ảnh bị tối/vẽ đè): ảnh lượt 2 nhận đủ 4 lồng (3 mèo, 1 heo) thay vì chỉ 1; ảnh lượt 6 nhận lồng mèo (4,3) + heo (3,5), lồng (3,1) bị nhãn vẽ đè che số nên không nhận (chỉ do ảnh vẽ đè; ảnh gốc không bị). validate: mèo->lồng mèo->mèo OK, mèo->lồng heo X, mèo->lồng không rõ->mèo OK, mèo->lồng mèo->heo X. 80 bàn ngẫu nhiên có lồng nhiều màu: 0 đường sai luật (133 lần đi qua lồng hợp lệ). Hồi quy ô gỗ/xen kẽ vẫn đạt.
- GIẢ ĐỊNH chưa xác nhận: màu lồng = màu khung (không phải màu viên ngọc bên trong); lồng cam=bò, lục=ếch suy từ quy ước màu thú, chưa có ảnh thật. Ô lồng ĐẦU đường (chưa có màu đang nối) qua được mọi màu rồi đặt màu nối tiếp = màu lồng? - hiện giữ -1 (không ép màu), cần xác nhận.

## Đợt mới (2026-10-04, Ngưu Ma Vương #11) - số bước của LỒNG cố định = 5, không đọc OCR (áp SAU #10 / `thtg_box_alternate.patch`, chỉ sửa `thtg_bot.py`)

Yêu cầu: bot hay đọc sai số của lồng (ảnh người dùng gửi: lồng bị đọc "7?") -> đặt mặc định 5, game không có số khác.
- MỚI hằng số `CAGE_STEPS = 5`. `classify` trả lồng với `n = CAGE_STEPS`; `BoardDetector.detect` với ô lồng gán `n = 5`, `turns = 0`, `last_raw = (5, 0, True)` (coi là đọc chắc) rồi BỎ QUA đọc số/lượt; `THTGBot._vote_monsters` ép mọi lồng về 5, không đưa lồng vào danh sách vote/chụp thêm khung (đỡ tốn thời gian), log thêm "N lồng (luôn cần 5 bước)". Quái to vẫn đọc OCR như cũ. Không đổi tên hàm/field nào.
- Test (sandbox, ảnh người dùng gửi + hình học đặt tay vì ảnh bị làm tối khi đang nối đường nên `find_board_rect` không dò ra - ảnh chụp bình thường trước khi nối thì dò được như trước): lồng nhận ra có `n = 5`; giả vờ lồng bị đọc 9 -> `_vote_monsters` ép lại 5; `solve` chạy bình thường. Do ảnh bị tối/vẽ đè nên chỉ nhận ra 1/3 lồng và (3,2) đọc mặc định 7 - không liên quan đợt này.
- LƯU Ý: `board_from_strings` ký hiệu `L` vẫn nhận số tuỳ ý từ `monsters` (chỉ để test), mặc định 5.

## Đợt mới (2026-10-04, Ngưu Ma Vương #10) - ô gỗ ĐỔI XEN KẼ mỗi lượt (đóng -> mở -> đóng) (áp SAU #9 / `thtg_box.patch`, chỉ sửa `thtg_bot.py`)

Người dùng xác nhận: ô gỗ mở xen kẽ mỗi lượt, đóng rồi mở rồi đóng.
- Lượt đang chơi: vẫn đọc trạng thái từ ảnh (đóng = đá, mở = thú thường) nên đường đi lượt này luôn đúng.
- MỚI `SolverParams.box_alternate` (mặc định true; field bước `box_alternate`): `_EndEval` (phạt vị trí kết thúc - nhân vật đứng lại ở ô cuối, lượt sau bắt đầu từ đó) tính ô gỗ theo trạng thái LƯỢT SAU: ô gỗ đang ĐÓNG sẽ MỞ (đi vào được), ô gỗ đang MỞ sẽ ĐÓNG (không vào được, như đá). Trước đây ô gỗ đóng bị tính là không vào được và ô mở là vào được cả lượt sau -> có thể kết thúc cạnh toàn ô gỗ đang mở rồi lượt sau bị kẹt. `false` = coi ô gỗ giữ nguyên như #9.
- Test (sandbox): ô cuối ở góc kề 3 ô gỗ MỞ: phạt 25 -> 2500 (lượt sau đóng hết = kẹt); kề 3 ô gỗ ĐÓNG: 2500 -> 25 (lượt sau mở hết); 25 bàn không có ô gỗ: đường đi giống hệt bật/tắt; ảnh thật vẫn 24 bước diệt 2; 60 bàn ngẫu nhiên có ô gỗ: 0 đường sai luật.
- GIẢ ĐỊNH chưa xác nhận: (1) đổi trạng thái xảy ra đúng 1 lần mỗi lượt (sau khi bấm Chiến); (2) ô gỗ đứng yên tại chỗ hay rơi xuống cùng các ô khác khi ô phía dưới biến mất - hiện coi như các ô thường (rơi theo cột, `fall_down`); nếu thực tế ô gỗ cố định như đá thì báo để chỉnh; (3) ô gỗ vừa bị nối (đang mở) thì thú trong hộp biến mất như thú thường.

## Đợt mới (2026-10-04, Ngưu Ma Vương #9) - Ô GỖ đóng/mở (map mới) + sửa dò khung bàn cờ nền sa mạc + sửa nhận nhầm quái (áp SAU đợt #8, chỉ sửa `thtg_bot.py`)

Yêu cầu: map mới có ô GỖ với 2 trạng thái: ĐÓNG = như đá, không đi được; MỞ = như ô thú con bình thường.
- Quan sát trên ảnh người dùng gửi (723x1276, map Phàn Đầu): ô gỗ ĐÓNG = hộp CAO che gần hết con thú (chỉ lòi cái đầu; ảnh ở (3,2) và (3,4)); ô gỗ MỞ = hộp THẤP ở đáy ô, con thú lộ rõ (ảnh ở (3,3)).
- `Cell` thêm field `box` ("closed" | "open" | ""). Đóng -> `Cell("stone", box="closed")` (bộ giải/`_EndEval`/`_to_exact_grid`/`validate_path` vốn đã chặn đá nên KHÔNG phải sửa gì thêm, `thtg_solver.py` không đổi). Mở -> `Cell("animal", color=<thú trong hộp>, box="open")` đi như thú thường (vẫn phải cùng loại thú mới nối được).
- `_box_bands` + `_box_state` (mới): đo tỉ lệ điểm màu gỗ/be (cùng ngưỡng HSV với ô đá) theo 10 dải ngang của ô. Dải 5-8 trung bình >= 0.65 -> đóng (đo: đóng 0.83-0.87, mở 0.35, thú thường <= 0.30); mở = dải 8 >= 0.80 và dải 5, 6 <= 0.30. Chịu lệch hình học +-1 dải. `classify` gọi sau bước quái to/kim cương (không đổi hành vi cũ). Ô ĐÁ thật cũng ra "closed" (không sao: cùng không đi được). "open" chỉ để log/vẽ debug nên nhận sai không làm đổi đường đi.
- `Board.pretty`: ô gỗ đóng in ` B `, ô gỗ mở in `F_`/`O_`/`C_`/`P_`. `board_from_strings`: `B` = ô gỗ đóng, hậu tố `_` sau chữ thú = ô gỗ mở (vd `F_`, `P*_`).
- `play_turn` log "ô gỗ ĐÓNG n (...), ô gỗ MỞ m (...)"; file debug .txt thêm dòng ô gỗ; `draw_plan` vẽ khung đỏ "GO DONG" / xanh "GO MO".
- SỬA LỖI 1 (ảnh map mới): `find_board_rect` đo bàn cờ cao gấp đôi (trên = 3, vì trời/nền sa mạc màu be phía trên bàn cờ bị coi là ô) nên cả hàng/cột lệch, và nhận ra bàn cờ sai. Giờ: dò cách cũ, nếu khung KHÔNG gần hình vuông (sai > 12%) thì dò lại: lấy cụm hàng be CUỐI CÙNG (bàn cờ nằm dưới trời) rồi mới dò cột. Ảnh cũ vẫn đi đường cũ (không đổi kết quả). Thêm `_segs`.
- SỬA LỖI 2: `_num_glyph` nhận số LƯỢT (đồng hồ cát, đỏ) của quái ở ô bên PHẢI làm "số bước" của ô bên trái -> con ếch (5,2) bị nhận nhầm là quái to. Giờ bỏ chữ số có tâm nằm ngoài mép phải ô (`cx + 0.5*pitch`). Chữ số bước thật (đo: +0.38p) không bị ảnh hưởng.
- Test (sandbox): ảnh thật: 49 ô nhận đúng (ô gỗ đóng (3,2) (3,4), mở (3,3) = heo; quái số 6, 7, 5; không còn quái giả ở (5,2)); kế hoạch 24 bước diệt 2/3 quái, đi qua ô gỗ mở (3,3), không đi vào ô đóng (đã vẽ ảnh kiểm tra). 80 bàn ngẫu nhiên có ô gỗ đóng/mở/đá/quái/kim cương: 0 đường sai luật, 0 lần đi vào ô gỗ đóng, 133 lần đi qua ô gỗ mở; luật đóng = đá, mở = thú thường, mở nhưng khác loại thú thì không nối được.
- GIẢ ĐỊNH chưa xác nhận (cần người dùng xem game thật): (1) game đổi trạng thái đóng/mở lúc nào chưa biết (theo lượt? sau khi đi qua?) nên bot KHÔNG dự đoán, chỉ đọc lại trạng thái ở đầu MỖI lượt; chưa mô hình hoá việc ô gỗ đổi trạng thái ngay sau lượt đang đi (ảnh hưởng `_EndEval` - vị trí kết thúc); (2) đứng/kết thúc ở ô gỗ mở rồi hộp đóng lại thì sao chưa rõ; (3) ngưỡng màu đo trên 1 ảnh (hộp màu be); ô gỗ màu khác cần ảnh mẫu. Nếu game có quy luật đóng/mở thì báo để thêm vào mô hình.
- CHƯA SỬA (đã có từ trước): số LƯỢT đếm ngược của quái ở (5,3) đọc ra 7 (thật là 3) - ảnh hưởng điểm khẩn cấp `urgency`; repo không có `templates/` nên chưa chạy được `find_geometry` đầy đủ (dò nhân vật) ở sandbox, nhân vật được đặt tay ở (6,3). CHƯA thử trên LDPlayer thật.

## Đợt mới (2026-10-03, Ngưu Ma Vương #8) - đọc "Hiệp còn lại" + lượt cuối + kiểm tra số bước ở nút Chiến + log thưởng kim cương (áp SAU đợt #7, chỉ sửa `thtg_bot.py`)

Yêu cầu: hoàn thiện chế độ Ngưu Ma Vương theo luật: đủ bước thì thưởng kim cương (ảnh: 23 bước = 2 viên, hiện cạnh nút Chiến); bấm Chiến, đánh xong thì LƯỢT SAU 2 ô quái con ngẫu nhiên biến thành kim cương; "Hiệp còn lại" = số lượt đi còn lại, hết (ảnh: còn 9) là thua.
- Đã có từ #7 (giữ nguyên): thưởng `steps // reward_every` (w_reward) trong điểm đường đi. Vị trí kim cương thưởng là ngẫu nhiên nên KHÔNG mô hình hoá; lượt sau nhận diện lại bàn cờ là thấy.
- MỚI `read_turns_left(frame)`: đọc số trong vòng tròn "Hiệp còn lại" (vùng `TURNS_BOX`, theo tỉ lệ ảnh). Chữ số vàng sáng cách điệu (tách bằng HSV `_glow_glyphs`); Tesseract không đọc ra chữ 9 này (đã thử nhiều kiểu tiền xử lý trên ảnh thật) nên ưu tiên KHỚP MẪU (IoU, ngưỡng 0.78) với `templates/thtg_turns_<chữ số>.png`, không có mẫu thì mới OCR bỏ phiếu, không chắc thì trả None (bot chơi như cũ). Lưu mẫu: `python thtg_bot.py --add-turns-template anh.png N` (ảnh chụp lúc còn đúng N hiệp, 1 chữ số). Đã tạo sẵn `thtg_turns_9.png` từ ảnh người dùng gửi; các chữ số khác cần chụp thêm khi chơi tới (mỗi số 1 lần).
- MỚI `read_step_counter(frame)`: đọc số bước ở nút Chiến (vùng `STEPS_BOX`), OCR bỏ phiếu; ảnh thật đọc đúng 23. Cũng có `--add-steps-template` nếu OCR sai.
- `THTGBot._params_for_turn`: còn đúng 1 hiệp (lượt cuối) thì `w_reward=0`, `w_diamond=0`, `end_safety=False` (thưởng kim cương chỉ có ở lượt SAU nên vô nghĩa; dùng kim cương không bị trừ; không cần tránh kẹt) -> chỉ còn ưu tiên diệt quái. Các lượt khác giữ nguyên tham số.
- `THTGBot._verify_steps` (field `verify_steps`, mặc định true): nối xong đọc số ở nút Chiến. Đường chỉ gồm thú/kim cương thì số phải bằng số ô nối; thiếu (bấm hụt) thì bấm bù phần còn lại 1 lần rồi đọc lại; nhiều hơn thì cảnh báo. Đường có quái/lồng chỉ GHI LOG số hiển thị cạnh số dư dự kiến vì chưa biết nút Chiến hiện tổng bước hay số dư sau khi trừ quái - cần người dùng xem log rồi báo lại để chỉnh.
- `play_turn`: log "hiệp còn lại N" mỗi lượt; sau khi bấm Chiến ghi nhớ `plan.reward` (trừ lượt cuối) và đầu lượt sau log "lượt trước thưởng X kim cương, trên bàn có Y" để đối chiếu luật. File debug .txt thêm dòng Hiệp còn lại. Field mới: `verify_steps` (true), `read_turns` (true; false = không đọc hiệp, chơi như #7). `python thtg_bot.py anh.png` in thêm hiệp còn lại + số bước.
- Test (sandbox): ảnh người dùng gửi: số bước = 23 (OCR), hiệp còn lại = 9 (khớp mẫu; không có mẫu thì None, không đoán bừa); `_params_for_turn` đúng; bàn thử: lượt thường 40 bước dùng 1 viên, lượt cuối 41 bước dùng 3 viên; `_verify_steps` giả lập: khớp / thiếu -> bấm bù 2 ô / thừa -> cảnh báo / không đọc được -> bỏ qua. CHƯA chạy trên LDPlayer thật; repo không có `templates/` nên không chạy được nhận diện bàn cờ đầy đủ ở sandbox.
- GIẢ ĐỊNH chưa xác nhận: (1) vùng `TURNS_BOX`/`STEPS_BOX` đúng cho màn hình dọc như ảnh (tỉ lệ theo ảnh); (2) hết hiệp mà chưa thắng là thua nên lượt cuối chỉ lo diệt quái.

## Đợt mới (2026-10-03, Ngưu Ma Vương #7) - luật kim cương (thưởng mỗi 10 bước) + tránh KẸT/góc ở bước cuối + sửa lỗi bộ giải chính xác với ô lồng (áp SAU `thtg_cage.patch` / đợt #6)

Yêu cầu: (1) hạn chế bước cuối đi vào góc / chỗ dễ kẹt (lượt sau quái chặn hết, không còn đường); lồng nếu dư nước thì đi mở (làm trống đường + lấy kim cương); (2) kim cương chỉ để tạo lối đi, không cần ăn hết: đi 10 bước thưởng 1 viên ngẫu nhiên, 20 -> 2, 30 -> 3...; nên tròn mốc, vd 33 bước dùng 3 viên là hợp lý còn 31 bước chỉ cần 2 viên thì dùng 2 viên, chừa 1; (3) mục tiêu vẫn là diệt hết quái to trước.
- `thtg_bot.py::SolverParams`: `w_diamond` ĐỔI NGHĨA + giá trị: từ +15 (thưởng khi ăn) thành -40 (TRỪ mỗi viên dùng); thêm `w_reward=60` (cộng cho mỗi viên thưởng) + `reward_every=10` (thưởng = số bước // 10). Điểm 1 đường = quái + `w_step*bước` + `w_diamond*viên dùng` + `w_reward*(bước//10)` + cage - phạt vị trí cuối. Đo: tối đa 49 bước*10 + 4 mốc*60 = 730 < `w_kill` 1000 nên diệt quái vẫn luôn ưu tiên số 1. Lồng vẫn `w_cage=200` (chỉ đi lồng khi còn dư bước sau khi đã diệt được quái vì diệt quái lớn hơn nhiều).
- `thtg_bot.py::_EndEval` (mới) + field `end_safety`, `fall_down`, `open_pen=(2500,400,150,50)`, `w_corner=150`, `w_edge=40`, `reach_min=8`, `w_reach=25`: phạt VỊ TRÍ CUỐI. Mô phỏng sau lượt: các ô đã đi (và ô xuất phát của nhân vật) biến mất, ô còn lại rơi xuống theo cột, ô mới phía trên chưa biết coi là đi được; nhân vật đứng ở ô cuối. Đầu lượt sau chưa có bước nên chỉ vào được thú/kim cương (quái to, lồng, đá không vào được). Phạt theo số ô kề đi vào được (0 = kẹt hẳn 2500, 1 = 400, 2 = 150, 3 = 50) + góc 150 / mép 40 + vùng đi vào được liền nhau quanh nhân vật < 8 ô thì 25/ô thiếu. KHÔNG phạt khi đường đi diệt nốt quái to cuối (thắng). Beam và `evaluate_path`/`_plan_from_path` dùng cùng hàm này; bộ giải chính xác nhận qua `end_fn(tip, mask)` (phạt <= 0 nên cận trên vẫn hợp lệ). `Plan` thêm `reward`, `end_pen`. Điểm có thể ÂM nên khởi tạo best = -1e18 (trước là 0 -> nếu mọi đường đều âm thì trả "không có đường"); `solve()` coi đường vi phạm luật là -1e18 thay vì 0.
- `thtg_solver.py::solve_exact`: thêm tham số `w_reward=0.0, reward_every=10, end_fn=None` (mặc định = hành vi cũ); cận trên cộng `w_reward*((bước+bs)//reward_every)`, kim cương `dv` chỉ cộng vào cận khi `w_diamond > 0`; phạt vị trí cuối chỉ tính khi điểm gốc đã vượt best.
- SỬA LỖI CÓ SẴN (quan trọng): `bound()` trong `thtg_solver.py` bị `ValueError: negative shift count` khi tip là ÔLỒNG đang giữ loại thú (`comp_of[tip] == -1` nhưng color >= 0). `solve()` bắt `except Exception` nên bộ giải chính xác bị bỏ lặng lẽ và bàn có lồng chỉ còn chạy beam. Sửa: tip là lồng -> dùng nhánh nới lỏng (vẫn là cận hợp lệ). Sau sửa, 14 bàn nhiều chướng ngại có lồng: chứng minh tối ưu 12/14 (trước 1/14).
- Field bước mới (đều tuỳ chọn): `diamond_cost` (40), `diamond_reward` (60), `reward_every` (10), `end_safety` (true), `fall_down` (true), `w_corner` (150), `w_edge` (40). Log mỗi lượt thêm "dùng N kim cương, thưởng M (ròng ±k)" và dòng nhân vật sẽ đứng ở đâu / bị phạt bao nhiêu; file debug .txt thêm phạt vị trí cuối.
- Test (sandbox, mỗi phiên bản chạy tiến trình riêng vì `solve()` import `thtg_solver` lúc gọi): 150 bàn ngẫu nhiên nhiều chướng ngại (3-5 quái, 1-3 lồng, 4-8 đá) cũ -> mới: quái diệt 339 -> 352; kết thúc gần như kẹt (<= 1 ô đi tiếp) 5 -> 0 (3 ca cũ kẹt hẳn, phạt 2650 mỗi ca); kết thúc ở góc 21 -> 3 (còn lại là không tránh được); tổng phạt 16720 -> 2580; kim cương dùng 209 -> 187 trong khi thưởng 194 -> 213. 16 bàn nhẹ: thưởng 30 -> 33, dùng 31 -> 27. Bàn toàn mèo + 3 kim cương: đi 45 bước dùng 0 viên (vẫn đủ 4 viên thưởng); kiểu cũ đi 48 bước ăn cả 3 viên. Hồi quy (tham số kiểu cũ `w_diamond=15, w_reward=0, end_safety=False`): 6 bàn tốt hơn, 10 bằng, 0 kém. Ảnh người dùng gửi (9 quái + 2 lồng): 39 bước, diệt 6 quái, dùng 3 viên, thưởng 3, mở 1 lồng, nhân vật đứng ở (1,6) mép phải (phạt 40, còn nhiều ô đi tiếp).
- GIẢ ĐỊNH chưa xác nhận trên game thật (cần người dùng kiểm khi chạy): (1) ô rơi xuống theo cột và nhân vật đứng yên ở ô cuối; nếu thực tế khác thì đặt `fall_down: false` hoặc chỉnh `open_pen`; (2) thưởng kim cương = bước // 10 xuất hiện ở ô ngẫu nhiên (không mô hình hoá vị trí); (3) `w_diamond=-40`, `w_reward=60`, các mức phạt chỉ là ước lượng. Muốn quay về kiểu cũ (ăn kim cương, không phạt cuối): `diamond_cost: 0, diamond_reward: 0, end_safety: false`.
- LƯU Ý tốc độ: bàn khó nhất (9 quái + 2 lồng) tính khoảng 25-30s trong sandbox (beam ~17s + 2 lần exact ~5s, trước đây ~15s vì exact bị lỗi lồng bỏ qua). Giảm bằng `exact_nodes` (vd 150000); beam có mức tối thiểu 5000 do `run_auto_thtg_step`. Chưa thử LDPlayer thật.

## Đợt mới (2026-10-03, Ngưu Ma Vương #6) - sửa luật ô lồng: đi qua lồng KHÔNG đổi loại (áp SAU `thtg_cage.patch`)

Người dùng đính chính: đi qua lồng thì không được đổi loại thú; phá lồng xong nó thành kim cương thường thì mới đổi loại được (từ lượt sau).
- `thtg_bot.py::_step`: nhánh `mtype == "cage"` trả `color` (GIỮ loại đang nối) thay vì -1; vẫn cần bal >= N, trừ N, +1 bước, không tính diệt, điểm `w_cage`. `_to_exact_grid` gửi lồng sang bộ giải chính xác bằng kind mới `"L"` (quái vẫn là `"M"`).
- `thtg_solver.py`: hỗ trợ kind `"L"` - như `"M"` về số bước/điểm nhưng KHÔNG đặt lại loại (`dfs(j, nm, color, ...)`). Khoá nhớ `seen` thêm loại hiện tại cho ô L (vì qua lồng giữ loại nên loại tại ô L phụ thuộc đường đi). CẬN TRÊN (`bound`) tính L như cầu nối (cho phép đổi loại = nới lỏng hơn thực tế) nên vẫn là cận hợp lệ, không cắt nhầm đường tối ưu, chỉ cắt kém hơn chút.
- Test (sandbox): F-lồng-F hợp lệ, F-lồng-O (đổi loại qua lồng) KHÔNG hợp lệ, F-kim cương-O hợp lệ; 40 bàn nhiều đá so với VÉT CẠN: lệch 0/40 (15 đường có đi qua lồng); 40 bàn đầy có lồng: 0 đường sai luật, solve không thua beam, không bàn nào chậm quá 3s; ảnh thật người dùng gửi: 32 bước, diệt 3 chuột, mở 2/3 lồng, 0.64s (dùng beam vì exact hết số nút, nên "tối ưu" = False).
- LƯU Ý: lồng giờ không còn là cầu nối đổi màu nên kế hoạch trên ảnh thật ngắn hơn (40 -> 32 bước); và bộ giải exact với lồng khó chứng minh tối ưu hơn (cận lỏng) nên thường rơi về beam + exact. Chưa thử LDPlayer thật. Giả định còn lại: đi qua lồng bị trừ N bước; `w_cage` = 200 là ước lượng.

## Đợt mới (2026-10-03, Ngưu Ma Vương #5) - ô LỒNG (thêm vào thtg_bot.py, áp SAU patch `thtg_rage_wait_fix_v2`)

Yêu cầu: ô lồng (khung đỏ/cam nhốt viên ngọc, số N ở góc) giống quái to ở chỗ cần đủ bước mới đi qua được, nhưng đi qua thì lồng KHÔNG mất mà mở khoá thành kim cương thường. Trước đây lồng bị nhận nhầm là quái to (huy hiệu số) nên bị tính là "diệt quái" (+1000 +500 điểm) và bot dồn đường đi vào lồng.
- Nhận diện: `_is_cage()` - lồng có thanh khung hồng/cam chạy ngang gần hết ô + nhiều thanh dọc (đo trên ảnh người dùng gửi: lồng thanh trên 0.90-0.93, 24-27 cột; chuột 0.00 và 0 cột). Chỉ xét ô đã có huy hiệu số. `classify` trả `Cell("monster", mtype="cage")` TRƯỚC khi xét mẫu quái. Không đọc đồng hồ cát cho lồng (trước đây ra số lượt rác, vd lồng đọc ra 7).
- Luật trong solver (`_step`): lồng cần bal >= N như quái, trừ N, +1 bước, đổi loại tự do (-1); KHÔNG tính kill; điểm cộng `SolverParams.w_cage` (mặc định 200: thấp hơn diệt quái 1000, cao hơn kim cương 15; 0 = chỉ qua khi làm cầu nối). Lồng không nằm trong danh sách mục tiêu của beam nhắm quái (`monsters`) nhưng vẫn là cầu nối (`mon_mask`). `_to_exact_grid` truyền `w_cage` cho thtg_solver (không sửa thtg_solver.py). `Plan.killed` không gồm lồng.
- Tiện ích: `board_from_strings` nhận `L` (lồng), `Board.pretty` in `L5`, log "đường đi mở khoá N ô lồng", `_vote_monsters` ghi "LỒNG cần N", file debug .txt thêm dòng "Lồng (hàng, cột, số bước cần)".
- Test (sandbox, ảnh thật người dùng gửi, dựng ô bằng `classify` vì repo không có templates/): 3 lồng (2,3) (4,1) (4,5) số 5 nhận ĐÚNG là lồng, 3 chuột (2,1)=5 (2,5)=6 (4,3)=7 nhận đúng là quái; kế hoạch 40 bước diệt cả 3 chuột và mở cả 3 lồng; 60 bàn ngẫu nhiên có lồng: 0 đường vi phạm luật, exact và beam khớp.
- GIẢ ĐỊNH chưa xác nhận (cần người dùng kiểm khi chạy thật): (1) đi qua lồng cũng bị TRỪ N bước như quái; (2) đi qua lồng thì được đổi loại thú như kim cương; (3) giá trị w_cage = 200 chỉ là ước lượng. Lồng màu khác ngoài hồng/cam chưa có mẫu để thử.
- PHÁT HIỆN CHƯA SỬA: đọc số LƯỢT đếm ngược của chuột trên ảnh này sai (chuột (2,1) thật là 2 nhưng đọc ra 7, chuột (4,3) đọc ra 4 không chắc; thật là 2) - ảnh hưởng điểm khẩn cấp `urgency`. Cần ảnh gốc/ô cắt để chỉnh `_turns_votes`.

## Đợt mới (2026-10-03, Ngưu Ma Vương #4) - chỉnh lại patch `thtg_rage_wait_fix.patch` cho khớp repo (chỉ `thtg_bot.py`)

Patch gốc không áp được (`git apply --check` báo lỗi ở hunk 1) vì repo đã chứa SẴN một phần nội dung của nó. Đã tách từng hunk và đối chiếu:
- ĐÃ CÓ trong repo (giữ nguyên, không áp lại): `SolverParams.target_beams/w_target/w_need` + beam nhắm quái (`run_beam(..., target, bal_need)`), `BoardDetector.signature`, `_settle` dùng chữ ký bàn cờ, `rage_portrait=True` + `rage_delay` + `ready_first_wait`, `_press_skill` mới (TEST chỉ ghi log), lưu ảnh khi kế hoạch <= 4 bước, vòng `rage_tries` trong `run()`, docstring/`run_auto_thtg_step` của `rage_delay`/`ready_first_wait`.
- ĐÃ THÊM (phần còn thiếu): `BoardDetector.last_raw`; `_turns_votes` / `_number_votes` (OCR nhiều kiểu nhị phân hoá + bỏ phiếu, trả `(giá trị, đọc_chắc)`; chỉ nhận lượt 1-9) - `read_monster_turns` / `read_monster_number` giữ nguyên tên và chữ ký, chỉ còn là lớp bọc; `THTGBot._vote_monsters` (chụp thêm tới `vote_frames` khung cho quái đọc chưa chắc, log số đã dùng) gọi trong `play_turn`; `_parse_rage` + `_rage_white_ocr` + `read_rage` mới (tách chữ TRẮNG trên nền cam, 2 vùng đọc, nhận x >= 1000); log + lưu ảnh `*_khong_doc_duoc_no` (tối đa 3 lần) khi không đọc được thanh nộ; field bước mới `vote_frames` (3; 1 = tắt).
- Không đổi tên hàm/lớp/field có sẵn. Test sandbox (Tesseract thật, ảnh giả): `_parse_rage` 7/7, `read_rage` đọc đúng 2685/1000, 1000/1000, 350/1000, `_number_votes` đúng 3/5/6/8/12, `run()` với adb giả không lỗi. CHƯA thử trên LDPlayer thật (số 30/30 trong patch gốc đo trên ảnh thật của người dùng, chưa kiểm lại được ở đây).
- LƯU Ý (giữ đúng thiết kế patch gốc, chưa sửa): `_vote_monsters` khi hoà phiếu thì giữ số của khung đầu, nên nếu khung đầu đọc sai (chưa chắc) và khung thứ 2 đọc đúng (chắc) thì vẫn ra số khung đầu; nên cho số đọc "chắc" thắng nếu người dùng đồng ý.

## Đợt mới (2026-10-02, Telegram #1) - tin "xong" nêu TÊN cái đã chạy + tin tổng kết cho Lịch Hẹn Giờ

Yêu cầu người dùng: tin "🏁 Xong toàn bộ phiên" phải gọi đúng tên (xong phiên Thư ký / xong nhóm X / xong lịch hẹn giờ Y); lịch hẹn giờ trước đây KHÔNG có tin tổng kết.
- `session_report.py`: thêm nhãn theo giả lập - `REPORT.set_label(idx, "phiên A, B +N" | "nhóm X" | "lịch hẹn giờ Y")`, mỗi dòng ghi nhận mang field `label`; `short_names(names, limit=3)`; `REPORT.take(idx)` lấy+xoá riêng dòng của 1 giả lập; `close/discard/take` xoá nhãn. `format_report(rows, t_finish=None, title=None)`: title=None -> tự ghép từ nhãn các dòng ("🏁 Xong phiên Thư ký · nhóm X"), không có nhãn -> "🏁 Xong toàn bộ phiên" như cũ.
- `dashboard_run.py`: `_worker_run_emulator` đặt nhãn "phiên <tên các tác vụ đã tick>"; `_worker_run_group` đặt "nhóm <tên nhóm>". `dashboard_accounts.py::_worker_run_emulator_with_accounts`: "phiên <tên> (xoay vòng tài khoản)". Tin tổng kết vẫn gửi ở `_on_finish_all` (sự kiện `all_done`, mặc định TẮT).
- `dashboard_schedule.py`: `_worker_run_schedule` đặt nhãn "lịch hẹn giờ <tên lịch>", ghi `add_note` khi không bật được giả lập / không thấy adb; `_on_schedule_thread_done(emulator_index, schedule_name=None)` lấy `REPORT.take(idx)` rồi gửi tin RIÊNG "🏁 Xong lịch hẹn giờ <tên>" (kèm giờ, số lượt ✅/⚠️/⏹, từng Hoạt Động) - mỗi LƯỢT lịch trên mỗi giả lập 1 tin. Import thêm `notifier`.
- `notifier.py`: sự kiện mới `schedule_done` ("Xong lịch hẹn giờ ...", mặc định BẬT; config cũ thiếu key sẽ nhận mặc định BẬT; hiện tự động ở Cài Đặt Telegram vì UI lặp theo EVENTS).
- Lưu ý: các tin riêng từng Hoạt Động của lịch (▶️ Bắt đầu / ✅ Hoàn thành) đã có từ trước (notify_run=True) và phụ thuộc 2 ô task_start/task_done ở Cài Đặt Telegram. Chưa có tin "BẮT ĐẦU lịch" riêng. Test bằng mô phỏng (không gửi Telegram thật).

## Đợt mới (2026-10-02, Tự Login sau khi mở lại game #1) - game văng/đơ được mở lại nhưng KHÔNG đăng nhập lại

Lỗi người dùng báo: chương trình (game) bị tắt đột ngột -> bot chỉ mở lại, không chạy `auto_login` nên không vào được game.
- NGUYÊN NHÂN: trong `dashboard_run.py::_exec_entry`, sau khi `_recover_hung_emulator` mở lại game (`_soft_recover_game`: force-stop + monkey) hoặc khởi động lại giả lập, code chỉ chạy lại Tự Login khi `self._login_by_emu[emulator.index]` có giá trị - mà dict này CHỈ được ghi ở `_worker_run_emulator` (nút CHẠY tay). Mọi luồng khác (Hẹn Giờ, Xoay Vòng Tài Khoản, Nhóm Hành Động, Hành Động Cuối, 🎁 Sự Kiện) gọi thẳng `_exec_entry` nên `login_entry = None` -> chạy lại tác vụ ngay từ đầu khi game đang ở màn hình đăng nhập/chờ. (`_soft_recover_game` / `_recover_hung_emulator` chỉ chờ "Chờ boot" chứ không đăng nhập, đúng thiết kế.)
- SỬA (`dashboard_run.py::_exec_entry`, vòng phục hồi treo): nếu `_login_by_emu` không có mà ô "Tự Login" (`auto_login_var`) đang bật và tác vụ đang chạy không phải chính `auto_login` -> tự `task_registry.find_task(self.tasks, "auto_login")` rồi chạy nó (truyền `context_label`/`event` của luồng hiện tại) TRƯỚC khi chạy lại tác vụ. Chưa soạn `auto_login` thì ghi cảnh báo. `auto_login` thất bại (không treo) chỉ cảnh báo rồi vẫn chạy lại tác vụ như hành vi cũ của luồng CHẠY tay. Luồng CHẠY tay không đổi.
- LƯU Ý: điều kiện là ô "Tự Login" phải được TICK. Nếu bỏ tick thì mọi luồng vẫn không đăng nhập lại (như thiết kế cũ). Chưa thử trên LDPlayer thật.

## Đợt mới (2026-10-02, OCR #2) - OCR nhận số ÂM / số LẺ + ô "Ký tự chấp nhận thêm"

Lỗi người dùng báo: bước `ocr_text` chỉ có "Cả chữ và số" / "Chỉ số" / "Chỉ chữ". Chọn "Chỉ số" thì `-100` thành `100` (lớn hơn 90 -> IF Biến `<= 90` sai), `90.8` thành `908`, vì `filter_ocr_charset` + whitelist Tesseract chỉ giữ 0-9, làm rơi dấu `-` và `.`. (Tái hiện được bằng Tesseract thật ở sandbox: `-100` -> `100`, `90.8` -> `908`.)
- `adb_helper.py`: kiểu ký tự mới `charset: "number"` = SỐ có thể âm/lẻ. `_normalize_ocr_number()`: giữ chữ số, đúng 1 dấu `-` ĐỨNG ĐẦU (gộp các dấu gạch lạ − – — ~ về `-`, `-` ở giữa là nhiễu -> bỏ), dấu thập phân `.`; `,` coi là thập phân nếu chỉ có 1 dấu phẩy với 1-2 chữ số sau (`90,8` -> `90.8`), còn lại coi là ngăn cách hàng nghìn (`1,000` -> `1000`); nhiều dấu `.` -> bỏ hết (`1.000.000` -> `1000000`). `ocr_text_in_box(..., extra_chars="")` thêm tham số; whitelist Tesseract của 'number' = `0123456789-.,` + extra. Chọn kết quả: với 'number' ưu tiên các bản đọc LÀ SỐ HỢP LỆ (`ocr_looks_like_number`) rồi mới lấy bản dài nhất (tránh nhiễu như `-.`). `filter_ocr_charset(text, charset, extra_chars="")`.
- Ô "Ký tự chấp nhận thêm" (field mới `extra_chars` của bước `ocr_text` / `if_ocr` / lá `ocr` của `if_group`; thiếu field = rỗng = như cũ): các ký tự này luôn được giữ lại và đưa vào whitelist ở 'digits'/'number', và ở 'letters' (kể cả chữ số được liệt kê thì không còn bị blacklist). 'all' vốn giữ hết nên không ảnh hưởng. Ký tự trắng, `'`, `"`, `\` bị bỏ khỏi ô (làm hỏng chuỗi cấu hình Tesseract).
- `logic_engine.py`: 3 chỗ gọi `ocr_text_in_box` (lá 'ocr' của if_group, `if_ocr`, `ocr_text`) truyền thêm `extra_chars`; `_OCR_CHARSET_VN` thêm "number"; log OCR hiện thêm `+ '<ký tự>'`.
- GUI: `gui_dialogs.py` (`OCR_CHARSET_LABELS` thêm "number": "Chỉ nhận SỐ có thể ÂM / LẺ (-100, 90.8)", `OCR_EXTRA_HINT`, `ocr_charset_tag()`, thêm ô nhập vào `IfOcrDialog` và `OcrVarDialog`, result có `extra_chars`), `gui_dialogs_ifgroup.py` (ô nhập ở `IfGroupOcrLeafDialog`, nhãn nút lá dùng `ocr_charset_tag`), `gui_canvas.py` (ghi `extra_chars` khi thêm bước mới), `gui_step_edit.py` (sửa bước: nạp/ghi `extra_chars`, rỗng thì xoá field), `gui_steplist_ops.py` (danh sách bước hiện `[số âm/lẻ]` và `[+ký tự: ...]`).
- Kịch bản cũ (`charset: "digits"`) giữ nguyên hành vi. Muốn kịch bản cũ nhận số âm/lẻ: sửa bước Quét OCR đổi kiểu sang "Chỉ nhận SỐ có thể ÂM / LẺ" (hoặc giữ "Chỉ số" và gõ `-.` vào ô ký tự thêm).
- Test (sandbox, Tesseract thật + font TrueType): `-100`, `90.8`, `-5.5`, `120.25`, `-0.75` đọc đúng ở chế độ 'number' (nền tối/sáng); 'digits' cũ vẫn ra `100`, `908`. Dựng 3 hộp thoại dưới xvfb: kết quả có `charset` + `extra_chars` đúng. CHƯA thử trên LDPlayer thật.
- LƯU Ý (chưa sửa, theo quy tắc không đổi hành vi cũ): `LogicEngine._compare_values` khi biến RỖNG (OCR không đọc ra gì) và toán tử `<`/`<=` thì so sánh CHUỖI nên `"" <= 90` ra ĐÚNG -> IF "nhỏ hơn" có thể chạy nhánh mua khi OCR thất bại. Nên chặn nếu người dùng đồng ý.

## Đợt mới (2026-10-02, Ngưu Ma Vương #3) - đổi tên game, nước đi ổn định + ưu tiên diệt hết quái to

Yêu cầu: đổi tên game thành Ngưu Ma Vương; nước đi chưa tối ưu (ảnh 1 bot đi 13 bước, diệt 1 gấu; ảnh 2 người đi 16 bước, diệt cả 2 gấu); mỗi lần chạy đi một kiểu.
- NGUYÊN NHÂN tái hiện được: dựng lại bàn cờ từ ảnh (nhân vật (4,4), gấu số 6 ở (2,3) và (3,1), kim cương (2,4)). `solve()` cũ có `time_limit=3.0` rồi `break` giữa chừng: máy chậm/đang bận (ADB, chụp màn hình, nhiều giả lập) thì beam bị cắt sớm. Cùng bàn cờ, giả lập time_limit 3s/0.2s/0.1s/0.05s cho 24/24/13/11 bước, diệt 2/2/2/1 quái -> đúng kiểu "13 bước, 1 gấu" của ảnh 1, và mỗi lần một khác.
- `solve()`: bỏ cắt theo giờ (`SolverParams.time_limit` mặc định 0 = không giới hạn; >0 chỉ để test), xếp hạng beam có khoá phụ cố định (hoà điểm vẫn ra cùng 1 đường), chạy beam 3 bộ trọng số phụ `variants` (w_region, w_pull) rồi lấy đường tốt nhất. Beam mặc định 2000 -> 5000 (40 bàn ngẫu nhiên: beam 2000 thua beam 12000 ở 5/40 bàn, 5000 là 0/40; ~0.12s/bàn). `run_auto_thtg_step` coi 5000 là tối thiểu (kịch bản cũ lưu beam=2000 vẫn được hưởng); `gui_manual_steps.py` bước mới ghi beam 5000.
- Ưu tiên quái to: giữ thứ tự diệt quái > số bước > kim cương (w_kill=1000 luôn lớn hơn 49 bước x 10). Thêm `Cell.mtype` (mặc định "boss") + `SolverParams.monster_weights` (điểm cộng theo loại) + `monster_extra()`: sau này có loại quái mới chỉ cần detector gán `mtype` và thêm 1 dòng trọng số. `_step` trả điểm cộng thay vì cờ 0/1 (chỉ dùng nội bộ).
- `read_monster_number`: trước đây mặt nạ "màu đỏ" lẫn hào quang hồng/móng quái nên Tesseract hay trả 0 -> rơi về `monster_default` 7 (trên 2 ảnh: đọc đúng 1/4 ô). Nay tìm huy hiệu màu KEM, lấp đầy rồi chỉ lấy chữ đỏ nằm TRONG huy hiệu: 4/4 ô đọc đúng số 6.
- Đổi tên hiển thị "Thất Thánh" -> "Ngưu Ma Vương": nút/menu/ghi chú bước (`gui_ui_build.py`, `gui_manual_steps.py`, `gui_steplist_ops.py`), comment `logic_engine.py`, tiền tố log trong `thtg_bot.py`. KHÔNG đổi tên hàm/lớp/field/action (`auto_thtg`, `THTGBot`, `run_auto_thtg_step`, `thtg_*.png`) theo quy tắc dự án.
- Test (sandbox): bàn cờ dựng từ ảnh -> 25 bước diệt cả 2 gấu, `validate_path` hợp lệ; chạy 5 lần + khi 8 luồng ăn CPU: luôn đúng 1 đường. CHƯA thử trên LDPlayer thật; mô hình giả định nhiều bước hơn = sát thương cao hơn (ảnh: 13 bước 381, 16 bước 714).
- LƯU Ý: repo không có `templates/` nên không chạy được nhận diện đầy đủ ở sandbox; `find_board_rect` trả None trên 2 ảnh này (ô nền xanh rêu, không phải màu be) - cần xem log/ảnh `debug_thtg/` nếu bot báo không thấy bàn cờ.

## Đợt mới (2026-10-02, Thất Thánh #2) - sửa auto_thtg: nhân vật ở ô bất kỳ, heo đỏ, ăn hết cụm cuối, lưu ảnh TEST

Lỗi người dùng báo: (1) map mới báo "không thấy nhân vật/bàn cờ"; (2) bot không ăn hết các con cùng màu ở cuối đường đi; (3) chế độ TEST cần lưu lại đường đi thử.
- (1) Nhân vật KHÔNG cố định ở hàng 0: đầu trận có map đứng hàng dưới (hàng 6, cột 3) và sau mỗi lượt đứng ở cuối đường đi. Trước đây chỉ tìm mẫu ở 25-50% chiều cao ảnh + giả định (0,3). Nay `find_board_rect` dò khung 7x7 theo màu nền ô be (chịu được cửa sổ LDPlayer bị cắt/tỉ lệ khác), `find_geometry` tìm mẫu nhân vật trên TOÀN BỘ bàn cờ rồi suy ra (hàng, cột) -> trả `(Geometry, hero)`; `Board.hero` đã có sẵn và solver vốn xuất phát từ `board.hero`. `Geometry.cx0/cy0` giờ là TÂM Ô (bấm đúng giữa ô).
- Map mới có THÊM con HEO đỏ/hồng (loại thứ 4, ký hiệu `P`): `ANIMALS` có 4 loại, `classify` tách bò (hue 5-16) và heo (hue >=165 hoặc <=4); `board_from_strings` nhận `P`.
- Số trên quái to (vd 8): `read_monster_number` đọc chữ số ĐỎ trên huy hiệu (mặt nạ màu đỏ, bỏ chấm nhiễu, Tesseract 3 chế độ rồi bỏ phiếu); không đọc được thì dùng `monster_default`.
- (2) Beam search trước đây xếp hạng theo "số ô đi tiếp" nên hay bỏ sót cụm cùng loại ở cuối. Nay `solve` dùng bitboard (lưới bit rộng 8) + flood-fill: điểm phụ `w_region` = số ô cùng loại (kim cương/quái làm cầu nối) còn nối liền được từ đầu đường -> đường đi ưu tiên ăn hết cụm. Mặc định beam 2000. Thử 150 bàn ngẫu nhiên: trung bình 14,1 bước (cũ 13,0), diệt 77 quái (cũ 67), chỉ 5/150 bàn ngắn hơn bản cũ.
- (3) `THTGBot` có `save_debug` (mặc định = chế độ test) + `debug_dir` (mặc định `debug_thtg/`): mỗi lượt lưu `HHMMSS_luotN.png` (đường đi vẽ lên ảnh, đánh số bước) + `.txt` (ma trận bàn cờ, vị trí nhân vật, đường đi, số quái). Không thấy bàn cờ thì lưu `HHMMSS_khong_thay_ban_co.png` để chẩn đoán. Field bước mới: `save_debug`, `debug_dir`.
- Ngưỡng khớp nhân vật hạ 0,40 -> 0,33 (khung hình đang hoạt ảnh vẫn nhận ra).
- Test (sandbox): ảnh map mới (nhân vật hàng 6) nhận diện đúng 49/49 ô gồm heo, lửa, quái số 8, đường đi 17 bước diệt quái rồi ăn tiếp ếch; ảnh map cũ vẫn đúng; 300 bàn ngẫu nhiên (nhân vật ở ô bất kỳ, 3-4 loại, đá, kim cương, quái) không có đường vi phạm luật.
  CHƯA thử trên LDPlayer thật. Chưa làm: quái nhỏ có lửa đứng cạnh mất máu, phạt quái to có skill không diệt hết lượt, nhận diện đá bằng ảnh, đọc "Hiệp còn lại".

## Đợt mới (2026-10-02, Thất Thánh) - ⚔️ Auto Thất Thánh - Phàn Đầu (bước `auto_thtg`)

Yêu cầu: auto mini game lưới 7x7 (Ngưu Ma Vương): nối các con CÙNG LOẠI (ếch/bò/mèo) thành đường đi 8 HƯỚNG, mỗi ô +1 bước, quái to số N cần đủ N bước (10 bước, quái 7 -> 3, +1 bước vừa đi = 4), kim cương / diệt quái to thì được đổi loại; mỗi lượt ô đã đi biến mất, quái mới rơi từ trên xuống; bấm lần lượt từng ô là nối được; nộ đầy bấm "Chiến".
- `thtg_bot.py` (mới, không import tkinter): `Board/Cell`, `solve()` = beam search (mặc định beam 2000, ~0.3s) tối ưu 1 lượt: diệt quái to (ưu tiên quái có skill) > số bước (nạp nộ) > kim cương; `validate_path()` mô phỏng lại luật; `BoardDetector` (nhận diện: nhân vật bằng `templates/thtg_hero.png` -> suy ra lưới; thú theo màu HSV; kim cương/quái to bằng template; lửa bằng điểm vàng trên đầu; số quái đọc bằng OCR của adb, không được thì dùng `monster_default`); `THTGBot` (chụp -> tính -> bấm từng ô bằng `tap_px` -> chờ hoạt ảnh xong -> lặp; đọc nộ x/1000 bằng OCR, đủ thì bấm Chiến); `run_auto_thtg_step` (điểm nối). Chạy riêng: `python thtg_bot.py anh.png [beam]` -> in bàn cờ + đường đi, lưu `thtg_debug.png`.
- Field bước: `test` (true = chỉ tính, KHÔNG bấm), `max_turns` (50), `beam` (2000), `tap_delay` (0.12), `use_skill` (true), `monster_default` (7), `count_step_first` (false: cần bước >= N; true: cần bước+1 >= N).
- `logic_engine.py`: import + nhánh `act == "auto_thtg"`. `gui_manual_steps.py`: `add_manual_auto_thtg`, `_toggle_auto_thtg_test`. `gui_ui_build.py`: nút "⚔️ Auto Thất Thánh", mục menu chuột phải, menu đổi TEST/thật. `gui_steplist_ops.py`: hiển thị bước. `templates/`: `thtg_hero.png`, `thtg_diamond.png`, `thtg_bigmonster.png`.
- Test (sandbox): nhận diện đúng 49/49 ô loại thú + kim cương + quái to trên ảnh thật 671x1183 (cờ lửa còn sót 1 ô hàng 0, chưa dùng trong điểm); 200 bàn ngẫu nhiên (có đá, nhiều quái, kim cương) không có đường vi phạm luật; chạy qua adb giả: bấm đúng tâm ô, TEST không bấm.
  CHƯA thử trên LDPlayer thật. Chưa làm: quái nhỏ có lửa (đứng cạnh mất máu), quái to có skill phạt khi không diệt hết lượt, ô đá nhận diện bằng ảnh (solver đã chặn đá), đọc "Hiệp còn lại". Cần xác nhận: số 50 cạnh thanh kiếm, ý nghĩa ngọn lửa trên thú, đi vào quái cần bước >= N hay bước+1 >= N.

## Đợt mới (2026-10-02, chụp ảnh) - 📸 Auto Chụp Ảnh (bước `auto_photo`)

Yêu cầu: auto cho game chụp ảnh tiệm ảnh, 25 mức khách (PhotoQuestionDB.csv: 5 phong cách x 5 mức). Chọn 1 Nền (bắt buộc, 12 hình) + 1 Trang Trí (tuỳ chọn, 12 hình), 2 dải kéo ngang; vạch chỉ phải vào vùng vàng trên thanh đo.
- Phân tích 54 ảnh chụp màn hình (720x1280): thanh đo thang 0-20 điểm (~24,65 px/điểm, x=112 là 0); vùng vàng = cột `score` của CSV (2|5, 6|9, 10|13, 14|17, 17|20), sáng lên khi vạch nằm trong; điểm mỗi hình KHÁC nhau theo khách nên bot ĐO trực tiếp bằng cách bấm từng hình rồi đọc vạch.
- `photo_bot.py` (mới, không import tkinter): `detect_bar` (đọc vùng vàng + vạch + trạng thái sáng từ pixel), `PhotoBot` (duyệt Nền -> nền đơn lẻ vào vùng vàng thì chụp; không thì giữ 1 nền duyệt Trang Trí, điểm trang trí = vạch - điểm nền, dự đoán tổ hợp nền+trang trí rồi kiểm lại bằng vạch thật; dự phòng thử vài cặp gần nhất), cuộn dải bằng `estimate_shift` (so ảnh trước/sau mỗi lần kéo, mất mốc thì kéo về đầu đồng bộ lại), `bracket_score` (nhận khung chọn để bấm lại nếu bấm hụt), `run_auto_photo_step` (điểm nối). Ghi bảng điểm đo được vào `photo_scores_log.jsonl`. Chạy riêng: `python photo_bot.py anh.png`.
- Field bước: `shoot` (mặc định true; false = TEST không bấm Chụp ảnh), `max_seconds` (180), `n_bg`/`n_deco` (12), `log_path`, `csv_path`, `shoot_anyway`.
- `logic_engine.py`: import + nhánh `act == "auto_photo"`. `gui_manual_steps.py`: `add_manual_auto_photo` (hỏi chạy thật/TEST), `_toggle_auto_photo_shoot`. `gui_ui_build.py`: nút "📸 Auto Chụp Ảnh", mục menu chuột phải, menu đổi chế độ TEST/thật. `gui_steplist_ops.py`: hiển thị bước.
- Test (sandbox, game giả): detect_bar đúng 54/54 ảnh thật; 120 khách mô phỏng (cuộn đều/lệch ngẫu nhiên/chính xác) đều đúng (kể cả báo lỗi khi vô nghiệm); chạy qua LogicEngine, Dừng, hết giờ, không thấy thanh đo, TEST mode đều đúng.
  CHƯA thử trên LDPlayer thật (cuộn dải bằng adb swipe, quán tính thật) và Tkinter thật. Giả định điểm nền + trang trí CỘNG DỒN là suy ra, bot luôn kiểm lại bằng vạch thật. Màn hình phải dọc 720x1280 (tự co giãn theo ảnh chụp). Nên chạy ở chế độ TEST trước.

## Đợt mới (2026-10-02, bổ sung) - 🛠 Setup LDPlayer: chọn ldconsole + màn hình 1280x720 + bật Gỡ lỗi ADB

Yêu cầu: ở khu Setup cho người/máy mới, có công cụ chọn ldconsole, tự chỉnh màn hình LD về 1280x720, bật gỡ lỗi ADB.
- Nút '🛠 Setup LDPlayer' (nhóm TÁC VỤ NHANH, cạnh '🆕 Setup Người Mới' - nút cũ vẫn chạy kịch bản `setup_nguoi_moi` y như trước).
- `ld_setup.py` (mới, không import tkinter): `set_resolution` = `ldconsole modify --index N --resolution 1280,720,240` rồi ĐỌC LẠI `vms/config/leidianN.config` để xác nhận;
  `set_adb_debug` = ghi khoá `basicSettings.adbDebug`=1 (bật local) vào file đó (sao lưu 1 lần `.bak_ldsetup`, ghi tạm rồi đổi tên, đọc lại xác nhận); `read_settings`/`describe_settings` hiển thị hiện trạng.
- `dashboard_ld_setup.py` (mới, `LdSetupMixin`, thêm vào `DashboardApp`): cửa sổ chọn/dò ldconsole (dùng lại `choose_ldconsole_path`/`_detect_ldconsole`), tick giả lập + tuỳ chọn;
  giả lập đang chạy được TẮT (`quit_and_wait_stopped`) rồi áp dụng, tuỳ chọn bật lại; bỏ qua/chặn giả lập đang bận (`_busy_emulator_indexes`).
- Test (sandbox, ldconsole giả + file cấu hình giả): đổi 960x540/160 + ADB tắt -> 1280x720/240 + ADB local, giữ nguyên khoá khác, chạy lại idempotent, index không có file -> báo lỗi.
  CHƯA thử trên LDPlayer 9 thật: tên khoá `basicSettings.adbDebug`/`basicSettings.resolution(Dpi)` và lệnh `modify --resolution` lấy theo hiểu biết về LDPlayer 9, chương trình tự đọc lại để báo nếu không khớp.
  CHƯA thử Tkinter thật: mở cửa sổ, Áp Dụng trên 1 giả lập thử trước khi dùng cho tất cả.

## Đợt mới (2026-10-02) - 🔀 Sắp Xếp Hành Động: đổi tên Hoạt Động đổi LUÔN tên file .json + cập nhật mọi nơi dùng

Yêu cầu: đổi tên ở '🔀 Sắp Xếp Hành Động' trước chỉ đổi Tên hiển thị, file ngoài `tasks/` giữ nguyên.
- ID Hoạt Động = tên file (không đuôi) nên đổi tên file = đổi ID. Khi bấm '💾 Lưu', Hoạt Động nào có Tên hiển thị khác lúc mở cửa sổ
  sẽ được đổi file thành `<tên mới>.json` (cùng thư mục; bỏ ký tự cấm của Windows, khoảng trắng -> `_`, giữ chữ có dấu) rồi cập nhật ID cũ -> mới ở:
  Lịch Hẹn Giờ (`hoat_dong_ids` + `hanh_dong_cuoi_ids`, lưu `schedules.json`), Nhóm Hành Động (`activity_groups.json`),
  Hành Động Cuối + Sự Kiện theo giả lập (`dashboard_settings.json`), `run_state_today.json` (mọi ngày), `task_registry.json`.
  Kịch bản trong `tasks/` KHÔNG tham chiếu chéo Hoạt Động khác (chỉ tham chiếu `groups/` + ảnh) nên không cần sửa.
- `task_registry.py`: thêm `RESERVED_TASK_IDS` (auto_login, account_login, account_logout, cai_dat_shop, setup_nguoi_moi, quet_xe, uid_like -
  code tìm theo tên file nên CHỈ đổi tên hiển thị, giữ file), `slugify_task_stem`, `rename_task_file` (chịu được đổi HOA/thường trên Windows), `replace_ids`.
- `run_state.py::rename_task_ids`, `activity_groups.py::rename_task_ids`: đổi khoá/id ở file dữ liệu tương ứng.
- `dashboard_tasks.py`: `_task_rename_blocker` + `_apply_task_file_renames`; `_save_and_close` chốt tên các ô đang gõ dở trước khi lưu rồi áp đổi tên file.
  Từ chối đổi (hoàn tác tên hiển thị, báo lý do) nếu đang chạy/giả lập bận/Sự Kiện chạy nền/Hàng Chờ còn job. Trùng tên Hoạt Động khác hoặc lỗi đổi file -> báo, giữ tên file cũ.
- Test (sandbox, stub tkinter): đổi tên có dấu + nằm trong thư mục con, trùng tên, ID hệ thống, đổi HOA/thường, giả lập bận; kiểm tra schedules/nhóm/post-run/event/run_state đổi đúng.
  CHƯA thử Tkinter thật trên Windows: mở '🔀 Sắp Xếp Hành Động' -> đổi tên -> Lưu -> xem thông báo + file trong tasks/.
- Lưu ý: nếu LD Macro Studio đang mở đúng kịch bản vừa đổi tên, Lưu lại sẽ tạo lại file tên cũ - đóng/mở lại bằng tên mới. Tên Mục (thư mục con) vẫn chỉ là tên hiển thị.

## Đợt mới (2026-10-02) - Quét OCR: thêm tuỳ chọn kiểu ký tự nhận (cả chữ và số / chỉ số / chỉ chữ)

Yêu cầu: bước quét OCR có thêm lựa chọn chỉ nhận số, chỉ nhận chữ, hoặc cả 2.
- Field mới `charset` ("all" | "digits" | "letters"; THIẾU field = "all" = hành vi cũ, kịch bản cũ chạy y nguyên) trên bước `ocr_text`, `if_ocr` và lá `ocr` của `if_group`.
- `adb_helper.py`: hàm module `filter_ocr_charset(text, charset)`; `ocr_text_in_box(..., charset="all")` (tham số mới đặt CUỐI, mặc định giữ nguyên chữ ký cũ).
  digits -> Tesseract `tessedit_char_whitelist=0123456789` + lọc lại chỉ giữ 0-9 (ghép liền, bỏ dấu phẩy/chấm/khoảng trắng);
  letters -> `tessedit_char_blacklist=0123456789` + lọc lại chỉ giữ chữ cái (có dấu tiếng Việt) và khoảng trắng. Lọc áp dụng cho TỪNG biến thể ảnh trước khi chọn kết quả dài nhất.
- `logic_engine.py`: 3 chỗ gọi OCR (`_eval_condition_node` lá ocr, `if_ocr`, `ocr_text`) truyền `charset`; log `OCR: cắt vùng...` ghi thêm kiểu nhận (`_OCR_CHARSET_VN`).
- `gui_dialogs.py`: `OCR_CHARSET_LABELS`/`ocr_charset_label`/`ocr_charset_key`; `IfOcrDialog` thêm ô chọn kiểu ký tự (tham số `initial_charset`, `result["charset"]`);
  thêm `OcrVarDialog` (tên biến + kiểu ký tự) thay `simpledialog.askstring` cho bước Quét OCR.
- `gui_canvas.py`: thêm bước `ocr_text`/`if_ocr` mới lưu `charset`. `gui_step_edit.py`: sửa `ocr_var` (nay mở `OcrVarDialog`) và `if_ocr_config` đọc/ghi `charset`.
- `gui_dialogs_ifgroup.py`: `IfGroupOcrLeafDialog` thêm ô chọn + mô tả lá hiện `, chỉ số`/`, chỉ chữ`. `gui_steplist_ops.py`: dòng bước hiện `[chỉ số]`/`[chỉ chữ]`. `gui_ui_build.py`: đổi nhãn menu chuột phải thành "Sửa Tên Biến / Kiểu Ký Tự OCR".
- Test (sandbox Linux, Tesseract 5.3 thật): ảnh "Gold 12345 Mana" -> all `Gold 12545 Ma` / digits `12545` / letters `Gold Z Ma`; test `filter_ocr_charset` các ca dấu phẩy, tiếng Việt, xuống dòng, rỗng, giá trị lạ. `py_compile` 8 file OK.
  CHƯA thử Tkinter thật trên Windows: mở hộp thoại Quét OCR / IF OCR / lá OCR của IF Nhóm, kiểm tra combobox + bước lưu ra .json.
- Lưu ý: chế độ "chỉ chữ" dùng blacklist số nên chữ số trong vùng đôi khi bị Tesseract đọc thành chữ giống hình (vd `5` -> `S`); vùng quét nên chỉ chứa phần cần đọc.

## Đợt mới (2026-10-01, sửa lại) - Gọn bộ lọc dòng `list2`, cửa sổ chẩn đoán đúng theme, kiểm tra máy mới chọn ldconsole

- `emulator_manager.py`: `_parse_list2_line` viết lại gọn, đọc cột số từ PHẢI (8/5/4 cột cuối, `android_started` chỉ 0/1) nên tên có dấu phẩy kể cả dạng `Nick A,5` không còn
  bị tách sai cột (trước đây báo sai hwnd/pid -> sai trạng thái chạy); dòng rác toàn số (`1,2,3,4,5,6`) bị loại. Thêm `_parse_list2_output` (dùng trong `query_list2`, bỏ dòng trùng index).
  Thêm `_dedupe_names`: 2 giả lập trùng tên -> thêm ` (#index)` (trước đây `emu_vars` đánh khoá theo tên nên 2 ô tick dùng chung 1 biến, thiếu/lệch chọn); tên không trùng giữ nguyên.
  Thêm `EmulatorManager.set_console_path(path)`: đặt ldconsole + trỏ adb.exe về cùng thư mục LDPlayer.
- `adb_helper.py`: thêm `ADBHelper.adb_dir_hint`; `detect_adb()` ưu tiên adb.exe ở thư mục đó (sau bản portable, trước dò tiến trình). Máy mới chưa mở giả lập / không cài C:,D:\leidian trước đây rơi về `adb` trần
  (không thấy serial thật, mọi `ADBHelper()` tạo riêng ở từng luồng cũng vậy).
- `dashboard_emulators.py`: `choose_ldconsole_path` gọi `set_console_path`; lỗi list2 hiện bằng cửa sổ chẩn đoán mới `_show_console_diag` (ThemedToplevel, nền COL_PANEL, ô nội dung COL_ENTRY,
  nút Sao chép/Đóng, KHÔNG tự tắt) thay cho thông báo tự tắt 5s. `dashboard.py`: nạp `ldconsole_path` từ cài đặt cũng qua `set_console_path`.
- Test (ldconsole giả trên sandbox, KHÔNG phải Windows thật): 10 cột/tên có phẩy/`pid -1`/dòng rác/tên trùng/list2 rỗng + `vms/config`/adb cạnh ldconsole. CHƯA thử Tkinter thật: mở cửa sổ chẩn đoán.
- Chưa sửa (ghi nhận): `kill_emulator_process` vẫn tự tách `list2` theo cột cố định (sai nếu tên có dấu phẩy).

## Đợt mới (2026-10-01, bổ sung) - Nhóm Hành Động + Xoay Vòng Tài Khoản; giả lập hiện đủ + có tên khi list2 hỏng

- **Xoay Vòng Tài Khoản không cho chọn tài khoản khi bấm Nhóm**: nút Nhóm ở 'Chọn Hành Động Để Chạy' (và ▶ Chạy ở
  cửa sổ Nhóm) gọi thẳng `_start_run_group`, bỏ qua ô 'Xoay Vòng Tài Khoản'. Nay qua `dashboard_run._run_group_from_ui`:
  đang tick xoay vòng -> popup chọn Tài khoản từng giả lập, Nhóm được bọc thành entry ảo (`__group_ids__`) đi qua
  luồng xoay vòng sẵn có (đăng xuất -> đăng nhập -> chạy Nhóm với `tk_user`/`tk_pass`/biến preset). Không tick ->
  chạy thẳng như cũ. Hàng chờ/Hẹn Giờ vẫn gọi `_start_run_group` (không bật lại popup). `_run_post_run_steps` có
  thêm tham số tuỳ chọn `preset_vars`/`context_label` (mặc định giữ nguyên hành vi cũ). Entry ảo không vào bảng
  tiến độ (`dashboard_accounts._launch_run_with_accounts`, `dashboard_schedule._run_queued_manual_accounts_job`).
- **Danh sách giả lập không đủ/không tên khi `ldconsole list2` không dùng được** (`emulator_manager.py`): fallback
  nay GHÉP tên + cả giả lập đang tắt từ file cấu hình LDPlayer (`vms/config/leidianN.config`, khoá
  `statusSettings.playerName`) với trạng thái từ `adb devices`; `refresh()` vẫn chỉ trả giả lập đang chạy.
  `query_list2` thử thêm cách gọi chạy trong thư mục LDPlayer, nhận UTF-16/BOM, diag kèm byte thô để chẩn đoán.

## Đợt mới (2026-10-01) - Sửa: chọn đường dẫn ldconsole nhưng Dashboard vẫn không nhận giả lập (Macro Studio nhận)

Nguyên nhân: Macro Studio lấy thiết bị thẳng từ `adb devices`; Dashboard lấy TOÀN BỘ từ `ldconsole list2`
(`list_configured`) và khi `list2` không ra dòng hợp lệ (sai file/bản LDPlayer khác/định dạng lạ) thì trả về
DANH SÁCH RỖNG, không fallback sang adb như `refresh()`.
- `emulator_manager.py`: `query_list2()` (chạy list2, trả (rows, lý do) và lưu `last_console_diag`);
  `list_configured()` giờ fallback sang `adb devices` khi list2 không dùng được; `_parse_list2_line` chịu được
  tên giả lập có dấu phẩy + giải mã UTF-8/code page/GBK; coi giả lập là ĐANG CHẠY nếu pid>0 HOẶC serial của nó
  có trong `adb devices` (list2 báo pid -1 trên 1 số máy); dò thêm `dnconsole.exe`; `normalize_console_path()`
  (chọn nhầm dnplayer.exe/thư mục -> tự quy về ldconsole.exe/dnconsole.exe cùng chỗ).
- `dashboard_emulators.py`: '📁 Chọn ldconsole.exe' chạy thử `list2` NGAY và báo kết quả thật (thấy N giả lập
  / hộp thoại nêu lý do + nội dung list2 nhận được); `refresh_emulators` ghi lý do khi đang dùng tạm adb.
- Đã test bằng ldconsole giả: 10 cột/7 cột, tên có phẩy, list2 rỗng/in rác, pid -1, GBK, file không tồn tại.

## Đợt mới (2026-10-01) - Làm nốt "đổi ảnh nhiều nơi": sửa ảnh ở LÁ ẢNH trong IF Nhóm Điều Kiện (if_group) cũng hỏi đổi hàng loạt

Yêu cầu: pack "đổi ảnh nhiều nơi" trước còn sót phần IF ảnh / IF nhóm ảnh chưa đổi theo; kiểm tra lại và làm nốt.
Kiểm tra lại: `template_replace.py` đã QUÉT/ĐỔI đủ mọi chỗ lưu tên ảnh (`template`, `templates`, lá `image` trong cây `tree` của if_group, cả tasks/ + groups/ + kịch bản đang mở);
các đường đổi ảnh của bước thường đã có hỏi (🔄 Đổi Ảnh Khác, chụp lại ảnh, Quản Lý Ảnh Trong Nhóm). Chỗ còn thiếu duy nhất đúng như ghi chú "Chưa phủ" bên dưới:
sửa lá Ảnh trong hộp thoại cây điều kiện (`IfGroupDialog` -> `IfGroupImageLeafDialog`) thì chỉ đổi lá đó, không hỏi.
- `gui_dialogs_ifgroup.py`: `IfGroupDialog.image_changes` ({ảnh gốc: ảnh cuối}) + `_note_image_change(old, new)`; `_on_edit_selected` gọi khi sửa lá Ảnh đổi sang ảnh khác
  (A->B rồi B->C gộp thành A->C; đổi về lại A thì bỏ). Xoá lá rồi thêm lá mới KHÔNG tính là đổi ảnh.
- `gui_manual_steps.py` (`_arm_if_group_recapture`): SAU khi cây được lưu vào bước, với từng cặp trong `dlg.image_changes` gọi `_offer_replace_image_everywhere(cũ, mới)`;
  bỏ qua ảnh cũ vẫn còn ở lá khác trong chính cây này; bấm Hủy hộp thoại thì không hỏi. Thêm `import template_replace`.
- Lưu ý còn tồn tại từ trước (chưa đổi): `IfGroupDialog` sửa TRỰC TIẾP lên cây của bước, nên bấm Hủy sau khi đã sửa lá thì thay đổi vẫn còn trong bộ nhớ (chưa Lưu file). Nếu muốn Hủy là hoàn tác hẳn thì báo để bọc `copy.deepcopy(initial_tree)`.
- Test (tkinter/win32 giả): chuỗi đổi A->B->C/A->B->A, luồng `_arm_if_group_recapture` (hỏi / bỏ qua khi ảnh cũ còn trong cây / Hủy), quét+đổi cả task, nhóm ngoài, lá trong cây if_group và bước đang mở.
  CHƯA thử Tkinter thật trên Windows: mở IF Nhóm -> sửa 1 lá Ảnh -> chọn ảnh khác -> Lưu -> xem hộp Có/Không.

## Đợt mới (2026-10-01) - Tin Telegram "Xong toàn bộ phiên" nêu rõ chạy gì / giả lập nào / tài khoản nào / mất bao lâu

Yêu cầu: tin "🏁 Đã chạy xong toàn bộ phiên." trống trơn; cần hiển thị rõ phiên đó chạy cái gì, tài khoản nào, chạy bao lâu.
- `session_report.py` (MỚI): `REPORT` (SessionReport) ghi từng lượt chạy {giả lập, tài khoản, tên Hoạt Động, giờ bắt đầu/xong, trạng thái done/error/stopped, ghi chú};
  `format_report(rows)` dựng tin: tổng giờ + số lượt ✅/⚠️/⏹, rồi nhóm 🖥 giả lập -> 👤 tài khoản -> từng lượt (giờ, thời lượng, ghi chú treo/lỗi/bị dừng).
  Tin dài quá 3500 ký tự thì rút gọn (mỗi tài khoản 1 dòng tổng, chỉ liệt kê lượt lỗi/dừng). Phiên không chạy được gì -> tin giải thích thay vì chỉ 1 dòng.
  Tên tài khoản lấy theo thứ tự: `account_label` (nơi gọi truyền) > `context_label` ("... Tài khoản thứ i/n - Tên") > tài khoản app đăng nhập THÀNH CÔNG gần nhất trên giả lập đó
  (ghi chú "đăng nhập gần nhất qua app" vì app không đọc được tài khoản thật trong game).
- `dashboard_run.py`: `_exec_entry` thêm tham số tuỳ chọn cuối `account_label=None`; ghi nhận kết quả ở MỌI lối ra (xong/lỗi/không thấy file/bỏ cuộc vì treo/bị dừng/break-continue),
  KHÔNG ghi khi `event=True` (🎁 Sự Kiện chạy lặp suốt ngày). Tin "Bắt đầu"/"Hoàn thành" thêm dòng "👤 Tài khoản: ..." khi không có context_label mà biết tài khoản.
  `_on_emulator_thread_done` -> `REPORT.close(idx)`; `_on_finish_all` gửi `format_report(REPORT.drain())` với `force=True` (trước đây 2 phiên sát nhau bị chống-ngập nuốt mất tin).
  `_worker_run_emulator`/`_worker_run_group`: ghi chú lý do khi giả lập không bật được / không thấy trong adb devices.
- `dashboard_schedule.py` (`_on_schedule_thread_done`) và `dashboard_accounts.py` (`_finish_quick_login`): `REPORT.discard(idx)` - Hẹn Giờ/Log Nhanh có tin riêng, không lẫn vào tin phiên chạy tay.
  `dashboard_accounts.py`: Log Nhanh truyền `account_label=ten` cho Tự Login/Đăng Xuất/Đăng Nhập; luồng Xoay Vòng khi giả lập không bật được cũng ghi chú.
- `notifier.py`: chỉ đổi nhãn sự kiện `all_done` ở màn hình Cài Đặt Telegram (logic giữ nguyên). Sự kiện này vẫn MẶC ĐỊNH TẮT như cũ.
- Lưu ý: Hẹn Giờ không gọi `_on_finish_all` nên vẫn KHÔNG có tin "xong phiên" riêng (chỉ có tin từng Hoạt Động) - giữ nguyên hành vi cũ.
- Test (sandbox, tkinter/win32 giả): `session_report` (nhóm, rút gọn khi dài, phiên rỗng, discard/close) + `_exec_entry` thật với engine giả (xong/lỗi/mất file/event/tài khoản gần nhất).
  CHƯA thử trên Windows thật với LDPlayer - cần chạy 1 phiên tay vài Hoạt Động + 1 phiên Xoay Vòng và xem tin Telegram.

## Đợt mới (2026-10-01) - Đổi ảnh mẫu: ảnh cũ còn dùng ở nơi khác thì HỎI có đổi luôn không (cả tasks/ lẫn groups/)

Yêu cầu: khi thay ảnh ở 1 hành động mà ảnh cũ còn dùng nhiều nơi thì hỏi có đổi tất cả không, gồm cả Nhóm Ngoài trong `groups/`.
Trước đây mỗi bước chỉ lưu TÊN file ảnh nên đổi 1 bước không kéo theo các bước/task/nhóm khác.
- `template_replace.py` (MỚI): `find_usages(old, current_steps, current_path)` quét `tasks/*.json` + `groups/*.json` + kịch bản đang mở (bản trong bộ nhớ) và đếm số chỗ dùng ảnh cũ
  (field `template`, danh sách `templates`, lá `image` trong cây `tree` của if_group); `apply_replace(old, new, usages, current_steps)` thay tên ảnh. File khác ghi bằng `paths.save_json` (có .bak);
  kịch bản ĐANG MỞ chỉ sửa trong bộ nhớ (không ghi đè file, người dùng tự Lưu - tránh lưu luôn phần đang sửa dở). Comment dạng "Ảnh: <cũ>" tự đổi theo, comment tuỳ chỉnh giữ nguyên.
  File JSON hỏng/không phải list bị bỏ qua, lỗi ghi từng file được gom lại báo cho người dùng.
- `gui_inspector.py`: `_offer_replace_image_everywhere(old, new, parent=None)` - nếu ảnh cũ còn dùng nơi khác thì hiện hộp Có/Không liệt kê nơi dùng (📋 Task / 📦 Nhóm) rồi đổi hàng loạt,
  sau đó báo kết quả; không còn nơi nào dùng thì im lặng. `change_step_image` ("🔄 Đổi Ảnh Khác") nhớ ảnh cũ (kể cả ảnh đang xem trong nhóm ◀/▶) rồi gọi hàm này.
  `_compute_template_usage` nay quét CẢ `groups/` và ảnh trong cây if_group (trước đây bỏ sót -> "Xoá ảnh chưa dùng" ở Thư Viện Ảnh có thể xoá nhầm ảnh chỉ dùng trong Nhóm Ngoài).
- `gui_canvas.py` (`_do_crop`, `_do_crop_custom`, nhánh chọn lại ảnh cho bước đã có - `edit_idx`): gọi hàm trên sau khi gán ảnh mới.
- `gui_step_edit.py` (`manage_group_templates`, "Quản Lý Ảnh Trong Nhóm"): ghi nhận các lần "🔄 Đổi" (A->B rồi B->C gộp thành A->C), SAU khi bấm Xong mới hỏi; bỏ qua ảnh cũ vẫn còn trong nhóm.
- (Đã làm nốt ở đợt 2026-10-01 phía trên) đổi ảnh lá trong cây if_group ở `gui_dialogs_ifgroup.py` nay đã hỏi đổi hàng loạt.
- Test (tkinter giả, thư mục tạm): quét/đổi tasks + groups + cây if_group + kịch bản đang mở, file đang mở không bị ghi đè, comment, file hỏng bị bỏ qua; luồng hỏi Không/Có/hết chỗ dùng.
  CHƯA thử Tkinter thật trên Windows (cần xem hộp Có/Không hiển thị đủ dòng, đổi ảnh bằng 🔄, chụp lại ảnh, Quản Lý Ảnh Trong Nhóm).

## Đợt mới (2026-10-01) - Sửa lăn chuột giữa không dùng được ở nhiều cửa sổ (Quản Lý Biến, Quản Lý Tài Khoản...)

Lỗi: một số cửa sổ (Quản Lý Biến, Quản Lý Tài Khoản, Quản Lý Ảnh Trong Nhóm...) không lăn chuột giữa được.
Nguyên nhân: (1) các file `dashboard_misc.py`, `dashboard_accounts.py` (3 cửa sổ), `gui_inspector.py` có Canvas + Scrollbar nhưng KHÔNG bind `<MouseWheel>`;
(2) 6 chỗ khác dùng `canvas.bind_all("<MouseWheel>")` + `unbind_all("<MouseWheel>")` khi đóng - bind_all chỉ giữ được 1 hàm cho cả chương trình nên cửa sổ mở sau đè cửa sổ trước,
đóng 1 cửa sổ là gỡ luôn lăn chuột của cửa sổ chính/cửa sổ còn lại; (3) trên Windows Tk 8.6 sự kiện lăn chuột gửi tới widget đang có FOCUS chứ không phải widget dưới con trỏ.
- `wheel_scroll.py` (MỚI): `install_wheel_scroll(root)` đăng ký `bind_class(..., "<MouseWheel>", add="+")` cho các lớp widget phổ biến (Toplevel/Frame/Label/Canvas/Button/... + bản ttk) nên
  KHÔNG bị bind_all/unbind_all của cửa sổ nào đè. Handler lấy widget DƯỚI CON TRỎ (`winfo_containing`), đi ngược lên cha tới widget cuộn được gần nhất (Canvas/Listbox/Text/Treeview có
  `yscrollcommand` và nội dung dài hơn vùng nhìn) rồi `yview_scroll`, trả "break" để handler bind_all cũ không cuộn đôi. Bỏ qua khi giữ Shift/Ctrl, khi widget nhận sự kiện đã tự có binding
  `<MouseWheel>` riêng, hoặc không tìm thấy widget cuộn được (handler cũ vẫn chạy như trước). Không bind Combobox/Spinbox (có binding đổi giá trị riêng của ttk).
- `dashboard_widgets.py`: `apply_global_theme()` gọi `install_wheel_scroll(root)` ở cuối (hàm này chạy 1 lần ở cả Dashboard và LD Macro Studio nên cả 2 chương trình được áp dụng).
- Các `bind_all/unbind_all` cũ ở từng cửa sổ GIỮ NGUYÊN (không xoá chức năng) - vẫn là phương án dự phòng khi handler mới không tìm thấy gì để cuộn.
- Test (widget giả, sandbox không có tkinter): cuộn qua label/nút nằm trong canvas, nội dung ngắn không cuộn, widget có binding riêng bị bỏ qua, Ctrl/Shift bỏ qua, canvas lồng nhau
  cuộn canvas ngoài, Treeview, delta nhỏ của touchpad, cài đặt đúng 1 lần. CHƯA thử Tkinter thật trên Windows - cần thử lăn chuột ở Quản Lý Biến, Quản Lý Tài Khoản, Quản Lý Ảnh Trong
  Nhóm (Studio), Hẹn Giờ, Chọn Hành Động; và xem cửa sổ nào vẫn không cuộn (nếu có thì báo tên cửa sổ).

## Đợt mới (2026-10-01) - Popup nhỏ "🪟 Popup Dừng/Tạm Dừng" theo từng giả lập

Yêu cầu: nút mở 1 popup tối giản, mỗi giả lập đang chạy 1 dòng (chỉ tên giả lập) + nút Tạm dừng/Tiếp tục + nút Dừng; có 1 ô tích nhỏ luôn hiện trên đầu.
- `dashboard_popup_ctl.py` (MỚI): `RunControlPopupMixin` - `open_run_control_popup()`. Popup `ThemedToplevel` nhỏ, không co giãn; hàng đầu là ô tích
  "📌 Luôn trên cùng" (mặc định BẬT, bỏ tích = hết `-topmost`). Mỗi giả lập trong `_busy_emulator_indexes` có 1 dòng: tên + "⏸ Tạm dừng"
  (bấm xong đổi thành "▶ Tiếp tục", màu xanh) + "⏹ Dừng". Tự cập nhật mỗi 400ms (dòng tự thêm/bớt khi giả lập bận/rảnh; không có gì chạy -> hiện "Không có giả lập nào đang chạy").
  Nhớ VỊ TRÍ popup (không ép kích thước) qua `window_geometry` (tên `run_control_popup`).
- KHÔNG tạo cơ chế dừng mới: dùng lại đúng cờ cũ ở `dashboard_run.py` - giả lập chạy tay/Hẹn Giờ/Nhóm/Xoay Vòng/Log Nhanh -> `stop_flags[idx]`/`pause_flags[idx]`
  (= chọn "Áp dụng cho" 1 giả lập rồi bấm Dừng/Tạm Dừng); giả lập đang chạy 1 lượt 🎁 Sự Kiện -> cờ RIÊNG `_event_stop_flags`/`_event_pause_flags` (dòng có biểu tượng 🎁;
  lưu ý Dừng ở dòng này = dừng hẳn Sự Kiện của giả lập đó giống nút "Dừng Sự Kiện").
- Đang "Tạm Dừng TẤT CẢ" (cờ tổng `pause_flag`) mà bấm "Tiếp tục" ở 1 dòng -> gỡ cờ tổng, các giả lập còn lại GIỮ tạm dừng (đặt `pause_flags` riêng), chỉ giả lập đó chạy tiếp.
  Sau mỗi lần bấm popup, nút "Tạm Dừng" ở thanh chính được đồng bộ lại nhãn (`_ctl_sync_main_pause_button`).
- `dashboard.py`: import + thêm `RunControlPopupMixin` vào bases `DashboardApp`; khởi tạo `self._event_cycle_indexes = set()`; cập nhật docstring.
- `dashboard_event.py` (`_worker_event_action`): thêm/bỏ idx vào `_event_cycle_indexes` quanh `_run_one_event_cycle` (cùng chỗ add/discard `_busy_emulator_indexes`).
- `dashboard_ui.py`: nút "🪟 Popup Dừng/Tạm Dừng" ở hàng 2 của thanh điều khiển, ngay sau ô "Áp dụng cho".
- Test (stub tkinter/widget giả, sandbox không có tkinter): tạm dừng/tiếp tục/dừng riêng 1 giả lập, tạm dừng tất cả rồi tiếp tục riêng 1 giả lập, dòng biến mất khi giả lập rảnh, dòng Sự Kiện
  dùng cờ riêng (không đụng `stop_flags`), đổi loại dòng thường <-> Sự Kiện. CHƯA thử giao diện Tkinter thật trên Windows (cần xem: popup nổi trên cùng, ô tích, kích thước dòng).

## Đợt mới (2026-10-01) - Watchdog: đứng hình / văng khỏi game / ANR -> tự mở lại game hoặc khởi động lại giả lập

Yêu cầu: game thỉnh thoảng văng ra ngoài, thỉnh thoảng đứng hình im (adb vẫn trả lời nên cơ chế timeout adb không bắt được).
- `health_watchdog.py` (MỚI): luồng nền `HealthWatchdog` chạy song song kịch bản. (1) `frozen`: khung hình thu nhỏ y hệt nhau liên tục `freeze_seconds`
  (180s) - sai khác TB <= `STILL_DIFF`=0.8/255; (2) `left_game`: `dumpsys window` -> `mCurrentFocus` là launcher suốt `left_game_seconds` (25s);
  (3) `anr`: hộp thoại "Application Not Responding/Error" suốt `anr_seconds` (15s). Phát hiện -> `adb.mark_hung(lý_do, kind)`. Tự học package game
  (app foreground không phải launcher/hệ thống, thấy 2 mẫu liên tiếp). Không bao giờ ném lỗi; có `pause()/resume()/reset()`, bỏ qua khi người dùng Tạm Dừng.
- `adb_helper.py`: thêm `hung_kind` ("adb"/"dead"/"frozen"/"left_game"/"anr"); `mark_hung(reason, kind="dead")`; `reset_health()` xoá cả `hung_kind`.
- `dashboard_run.py`: `_exec_entry()` tạo watchdog cho mỗi Hoạt Động (KHÔNG cho id `auto_login`/`account_login`/`account_logout` - ở launcher là bình thường; khi
  chạy lồng trong Hoạt Động khác thì chỉ `pause()` watchdog đang có) và tạm ngưng nó trong lúc phục hồi. Thêm `_watchdog_cfg()`, `_game_pkg_for()`, `_learn_game_pkg()`,
  `_soft_recover_game()` (adb còn sống -> `am force-stop` + `monkey -p <pkg>` mở lại game, KHÔNG khởi động lại giả lập). `_recover_hung_emulator()`: lỗi phía game ở
  lần 1 thử soft trước; soft thất bại (không biết package / adb chết / mở game lỗi) hoặc từ lần 2 -> tắt hẳn + bật lại giả lập.
- `emulator_manager.py`: `quit_and_wait_stopped()` nếu `ldconsole quit` không tắt nổi giả lập đơ -> `kill_emulator_process()` GIẾT CỨNG (psutil: pid + vbox_pid từ list2, kèm tiến trình con).
- `dashboard.py`: `_save_settings()` ghi thêm khoá `"watchdog"` (hàm dựng lại cả dict nên khoá lạ sẽ mất). Chỉnh ngưỡng/`game_package` bằng cách sửa
  `data/dashboard_settings.json` -> `watchdog` KHI ĐÃ ĐÓNG Dashboard; `"enabled": false` để tắt hẳn.
- Lưu ý: watchdog chỉ giám sát trong `_exec_entry` (không phủ Macro Studio). Kịch bản có `sleep`/chờ tĩnh > `freeze_seconds` sẽ bị báo đứng hình oan -> tăng `freeze_seconds`.
- Đã test bằng adb/giả lập GIẢ (parse focus, 7 ca phát hiện, 6 ca quyết định soft/hard); CHƯA thử trên LDPlayer thật.

## Đợt mới (2026-10-01) - Giả lập bị TẮT giữa lúc chạy -> tự bật lại + chạy lại tác vụ

Lỗi: đang chạy mà giả lập bị tắt/đóng thì tác vụ dừng luôn (thậm chí báo "Hoàn thành"), không bật lại. Nguyên nhân: cờ `hung` chỉ bật sau >=4 lần
adb lỗi LIÊN TIẾP và >=30s; trong lúc đó `wait_image` chỉ báo "không thấy ảnh" rồi kịch bản chạy hết bình thường.
- `logic_engine.py`: thêm `alive_checker` (mặc định None = Macro Studio không đổi) + `ALIVE_CHECK_INTERVAL`=4s; `_should_stop()` định kỳ gọi nó, nếu False
  -> `adb.mark_hung(...)` ngay rồi đi tiếp nhánh `hung` cũ.
- `adb_helper.py`: thêm `mark_hung(reason)` (đặt cờ treo ngay, không chờ ngưỡng).
- `dashboard_run.py`: `_exec_entry()` gắn `engine.alive_checker` (hỏi `_emulator_process_alive(index)` = ldconsole list2 báo pid<=0; không có ldconsole/lỗi/không tra được
  -> coi như còn sống) và kiểm tra lại ngay sau `execute_steps` (giả lập tắt đúng lúc cuối kịch bản thì không báo "Hoàn thành" oan) -> dùng lại toàn bộ luồng
  `_recover_hung_emulator` (bật lại -> Tự Login -> chạy lại từ đầu, tối đa `MAX_HANG_RETRIES`=2).
- `dashboard_run.py::_recover_hung_emulator`: `reset_health()` đặt TRƯỚC `turbo_reset()` và mỗi bước gắn lại ADB bọc `try` riêng (trước đây 1 bước lỗi làm `hung` còn True -> chạy lại dừng ngay).
- Lưu ý: kịch bản CỐ TÌNH tắt giả lập ở cuối (vd shell poweroff) sẽ bị coi là bị tắt giữa chừng và chạy lại tối đa 2 lần; "Hành Động Cuối"/hệ thống tắt giả lập thì KHÔNG ảnh hưởng (chạy ngoài engine).
- Chưa làm: giết cứng `dnplayer.exe` khi `ldconsole quit` không tắt nổi giả lập đơ (chưa test được ca treo thật); Macro Studio vẫn chưa tự phục hồi.

## Đợt mới (2026-10-01) - Timeout ADB + tự phục hồi giả lập treo + thông báo Telegram

- `adb_helper.py`: `run_cmd`/`run_cmd_full`/`screencap_fast` có TIMEOUT (`ADB_CMD_TIMEOUT`=20s, `ADB_SCREENCAP_TIMEOUT`=15s; vuốt cộng thêm `duration_ms`).
  Trước đây adb kẹt là luồng đứng vĩnh viễn. Thêm theo dõi sức khoẻ: `_note_ok/_note_fail/reset_health`, cờ `hung` đặt khi `HUNG_FAIL_LIMIT`=4 lần thất bại
  LIÊN TIẾP (timeout, chụp rỗng/giải mã lỗi, adb báo device offline/not found) VÀ >= `HUNG_MIN_SECONDS`=30s chưa có lần thành công. Các đường Siêu Tốc
  (`_turbo_transact`, `screencap_turbo`, `tap_turbo_px`, `turbo_poll_*` khi tìm thấy) gọi `_note_ok` để không báo treo oan. Thêm `turbo_reset()`.
- `logic_engine.py`: `_should_stop()` trả True khi `adb.hung` (log 1 lần) -> kịch bản dừng ngay thay vì quét ảnh vô ích.
- `dashboard_run.py`: `_exec_entry()` (lõi dùng chung chạy tay/hẹn giờ/xoay vòng/hành động cuối) nay lặp: chạy -> nếu `hung` thì
  `_recover_hung_emulator()` (lần 1: nếu adb còn trả lời chỉ thử lại; từ lần 2 hoặc adb không trả lời: tắt hẳn + `ensure_running`, gắn lại adb, `turbo_reset`,
  `reset_health`) -> chạy lại Tự Login (nếu có, nhớ qua `_login_by_emu`) -> chạy lại Hoạt Động TỪ ĐẦU. Tối đa `MAX_HANG_RETRIES`=2 lần rồi bỏ cuộc (tác vụ = error).
- `notifier.py` (MỚI) + `dashboard_telegram.py` (MỚI, nút "📨 Telegram" cạnh nút Reset Bộ Nhớ ở `dashboard_ui.py`, ghép vào `DashboardApp`): sự kiện
  `task_error` (kèm ảnh chụp màn hình nếu bật), `emu_hung`, `emu_restarted`, `emu_recover_failed`, `all_done`. Chống ngập: cùng `key` tối đa 1 tin/`min_interval_sec`.
- Telegram bổ sung: sự kiện `task_start` ("▶️ Bắt đầu 'A' trên giả lập 'B' - lúc HH:MM:SS dd/mm") và `task_done` ("✅ Hoàn thành ... Bắt đầu/Xong/Mất"); tin lỗi
  `task_error` nay có giờ + thời gian đã chạy. `notifier.notify(..., force=True)` bỏ qua chống ngập cho tin bắt đầu/hoàn thành; thêm `fmt_time`/`fmt_duration`.
  `_exec_entry()` có tham số `notify_run` (mặc định = `tracked`); `dashboard_schedule.py` truyền `notify_run=True` cho Hoạt Động trong Hẹn Giờ. Tự Login/đăng nhập/đăng xuất KHÔNG gửi.
- `.gitignore` (MỚI): loại `data/telegram_config.json*` (chứa Bot Token), `__pycache__/`.
- Chưa phủ: Macro Studio (`gui_run.py`) vẫn chưa tự phục hồi giả lập treo; chưa gửi Telegram cho "lịch hẹn giờ bỏ lỡ".

## Đợt mới (2026-10-01) - Vá 2 lỗi từ đợt rà soát: thiếu hàm vị trí popup + race condition `run_state`

- `gui_manual_steps.py`: THÊM `_arm_popup_pos(idx)` và `_clear_popup_pos(idx)` - menu chuột phải của bước popup
  ("📍 Chọn Vị Trí Hiển Thị" / "↩️ Bỏ Vị Trí Tuỳ Chỉnh") gọi 2 hàm này (gui_ui_build.py) nhưng trước đây KHÔNG tồn tại -> bấm vào
  là `AttributeError`. `_arm_popup_pos` đặt `_popup_pos_edit_idx` rồi `_arm_capture("popup_pos")` (nhánh lưu `pos_box` đã có
  sẵn ở gui_canvas.py); `_clear_popup_pos` xoá `pos_box` về mặc định (dải trên).
- `gui_step_edit.py`: `_CAPTURE_HINTS` thêm dòng hướng dẫn cho "popup_pos"; `_is_editing_existing_step` nhận biết popup_pos;
  `_cancel_pending_action` nay reset cả `_popup_pos_edit_idx` (trước đây bấm ESC rồi kéo khung lần sau có thể ghi nhầm vào bước cũ).
- `run_state.py`: thêm `_state_lock` (RLock) bọc `mark_done()` và `reset_today()` (đọc-sửa-ghi cả file). Trước đây nhiều luồng giả
  lập xong cùng lúc ghi đè nhau làm mất bản ghi "đã chạy hôm nay" (thử 40 luồng: bản cũ còn 1/40, bản mới 40/40).
- Chưa sửa (đã ghi trong báo cáo rà soát): tên file tạm cố định `.tmp` ở `paths.save_json`, `run_state._load_raw` nuốt lỗi JSON.

## Đợt mới (2026-09-30) - Hẹn Giờ: sửa hộp thoại "🧩 Biến riêng của lịch" + Cài Đặt Shop THEO GIẢ LẬP

Yêu cầu: (1) hộp thoại biến riêng của lịch bị lỗi - không kéo/không có thanh trượt -> sửa dễ nhìn hơn, thêm nút chỉ hiện
biến theo hành động đã chọn. (2) Cài Đặt Shop khi hẹn giờ: hiện bảng giống Cài Đặt Shop để đặt số lượng mua cho TỪNG giả lập.
- `dashboard_schedule.py` (`_open_schedule_vars_dialog` viết lại): danh sách biến nằm trong Canvas + Scrollbar (lăn chuột được,
  cửa sổ co giãn), thanh nút Lưu/Đóng pack TRƯỚC nên luôn ở đáy không bị cắt; thanh công cụ dùng FlowBar tự xuống dòng khi hẹp;
  dòng thông tin "Đang hiện X/Y". Nút MỚI "🎯 Chỉ hiện biến của hành động đã chọn" (bật/tắt): lọc theo Hoạt Động + Hành Động
  Cuối đang chọn của lịch (kể cả trong Nhóm Hành Động); khi lọc bật thì "📥 Nạp Từ Quản Lý Biến" chỉ nạp biến liên quan.
  Thêm nút "Đóng". Tham số mới đều TUỲ CHỌN (`get_activity_ids`, `emulators`, `per_emu_vars`, `on_save_emu`) nên chỗ gọi cũ vẫn chạy.
  Hàm mới `_expand_activity_ids` (bung GROUP:<id> đệ quy, chống lặp vòng).
- Nút MỚI "🛍 Cài Đặt Shop Theo Giả Lập" trong hộp thoại đó (mở bảng ở `dashboard_shop.py`); nếu lịch chưa chọn Hoạt Động
  `cai_dat_shop` (kể cả trong Nhóm) thì hỏi xác nhận trước khi mở. Dòng lịch: nút 🧩 hiện "🧩N+🛍M" (M = số giả lập có số riêng),
  tooltip liệt kê biến riêng từng giả lập.
- `dashboard_shop.py`: `_open_shop_qty_per_emulator(parent, emulators, base_vars, per_emu, on_save)` - cùng giao diện Cài Đặt
  Shop (tab Shop, +/−, Tất cả=0/1) + hàng tab GIẢ LẬP; tab giả lập hiện "(N riêng)". Nút "↩ Giả lập này = giá trị chung",
  "📋 Chép sang mọi giả lập". Lưu CHỈ các biến KHÁC giá trị chung của lịch (chung = biến riêng của lịch đè Quản Lý Biến).
  Cài Đặt Shop gốc (`_open_shop_qty_settings`) KHÔNG đổi.
- `scheduler.py`: khoá dữ liệu MỚI tuỳ chọn `bien_theo_gia_lap` = {"<index giả lập>": {biến: số}}; hàm `get_emulator_vars(entry, idx)`
  (lịch cũ/dữ liệu hỏng -> {}). Lịch cũ không cần migrate.
- `dashboard_schedule.py::_trigger_schedule`: với mỗi giả lập, biến chạy = biến chung của lịch + `get_emulator_vars` (riêng
  giả lập đè lên), truyền cho cả luồng chạy ngay lẫn job xếp hàng chờ; có log "🛍 biến RIÊNG giả lập". Lưu vào entry ở `_save_row`
  (khoá `bien_theo_gia_lap`), lịch mới có sẵn khoá rỗng. Thứ tự ưu tiên: biến riêng giả lập > biến riêng lịch > Quản Lý Biến.
- `dashboard_misc.py`: `_scan_variables_for_activity_ids(ids)` - quét {biến} trong file Hoạt Động (+ Nhóm Ngoài trong groups/,
  + Nhóm Hành Động đệ quy); bỏ `{rand:a-b}`. Chỉ để lọc hiển thị.
- Test (stub tkinter/widget giả): quét biến (đệ quy nhóm, chống lặp vòng, nhóm ngoài), merge riêng giả lập > riêng lịch, bảng Shop
  (giá trị khởi tạo, chỉ lưu biến khác chung, số sai không lưu), hộp thoại (bật/tắt lọc, mở shop truyền đúng base + trạng thái,
  Lưu gọi cả 2 callback). Test bắt được 1 lỗi thoát ký tự `\t` (tên biến chứa chữ "t" bị báo sai) - đã sửa.
  CHƯA thử giao diện Tkinter thật (sandbox không có tkinter) - cần mở thử trên Windows: cuộn danh sách biến, nút 🎯, nút 🛍,
  bố cục hai hàng tab giả lập/shop.

## Đợt mới (2026-09-30) - Studio: sửa HÀNG LOẠT nhiều bước + Ctrl+Z hoàn tác

Yêu cầu: ở trình tạo macro, chọn nhiều hành động rồi sửa delay / timeout / số lần lặp... thì sửa hết các hành động đó;
thêm Ctrl+Z hoàn tác.
- `gui_ui_build.py` (`open_step_edit_menu_at`): trước đây menu chuột phải luôn `selection_set` về 1 dòng nên mất vùng
  bôi đen -> nay chỉ chọn lại khi dòng đó CHƯA nằm trong vùng bôi đen; nhiều dòng thì menu có dòng tiêu đề xám
  "Đang chọn N bước ... áp cho TẤT CẢ". Thêm mục "↩️ Hoàn Tác (Ctrl+Z)" (+ "Làm Lại") vào menu chuột phải.
  `bind_all` Ctrl+Z / Ctrl+Y (và Ctrl+Shift+Z = làm lại), cả chữ hoa/thường.
- `gui_step_edit.py`: bảng `_BULK_FIELD_ACTIONS` + hàm `_bulk_targets(idx, field_type)`. `_edit_step_field` áp giá trị
  mới cho MỌI bước đang bôi đen mà field đó áp dụng được (bước không hỗ trợ field bị BỎ QUA, không bị thêm field thừa;
  vd chọn lẫn tap + wait_image rồi sửa Timeout thì chỉ wait_image đổi). Field hỗ trợ: repeat, delay (kể cả khoảng
  10-30), timeout, conf, scan_interval, on_fail_config, click/turbo/click_all/wait_for (các nút bật-tắt: đặt TẤT CẢ theo
  giá trị MỚI của bước vừa chuột phải), click_offset, click_delay_after_found, click_jitter, tap_hold_ms, swipe_duration,
  swipe_hold_ms, popup_duration. Field riêng từng bước (ghi chú, gõ chữ, biến, nhãn...) vẫn sửa 1 bước như cũ.
  Tiêu đề hộp thoại thêm "[áp cho N bước]"; sau khi sửa GIỮ NGUYÊN vùng bôi đen (trước đây thu về 1 dòng).
- `gui_steplist_ops.py`: Hoàn tác/Làm lại dựa trên bản chụp: `refresh_tree()` gọi `_undo_track_changes()` đầu tiên,
  so `self.steps` với bản chụp lần trước, khác thì đẩy bản cũ vào ngăn xếp (tối đa `_UNDO_MAX` = 100). Nhờ vậy MỌI thao
  tác (thêm/xoá/dán/kéo-thả/sửa hàng loạt/áp cài đặt ảnh...) tự hoàn tác được mà không phải rải code từng chỗ. Hàm mới:
  `undo_steps`, `redo_steps`, `_undo_reset`, `_undo_track_changes`, `_undo_restore` (sửa TẠI CHỖ `self.steps[:]`, bôi đen
  đúng đoạn vừa khôi phục), `_can_undo/_can_redo`, `_undo_key_allowed`, `_on_undo_key`, `_on_redo_key`.
  Ctrl+Z bị BỎ QUA khi focus ở ô nhập chữ (Entry/Text/Spinbox/Combobox) hoặc hộp thoại con; bị chặn khi đang chạy thử
  (`is_playing`). Nạp file (`load_macro_file`) / khôi phục bản nháp (`gui.py`) gọi `_undo_reset()` để Ctrl+Z không
  quay về kịch bản trước.
- Test (stub tkinter): sửa hàng loạt timeout/delay 10-30/lặp/conf đúng bước, bước không hỗ trợ không bị thêm field, hủy
  hộp thoại không đổi gì, không chọn nhiều = chỉ 1 bước; undo 5 bước rồi hết lịch sử, redo, thao tác mới xoá redo, giữ
  nguyên đối tượng list, chặn khi đang chạy, phím ở Entry/hộp thoại con bị bỏ qua, Ctrl+Shift+Z = redo. CHƯA thử giao diện
  Tkinter thật (sandbox không có tkinter) - cần thử trên Windows: bôi đen nhiều dòng (Ctrl/Shift+click) -> chuột phải ->
  Sửa Delay/Timeout/Lặp, rồi Ctrl+Z.
- Lưu ý: bước nằm trong khối IF/Nhóm đang THU GỌN không hiện trên cây nên không được bôi đen -> không bị sửa hàng loạt.
  Menu chuột phải vẫn dựng theo LOẠI của dòng vừa bấm chuột phải (chọn lẫn nhiều loại thì bấm vào dòng loại có mục cần sửa).

## Đợt mới (2026-09-30) - Bước "⏭ Nhảy Tới Nhãn (Skip to Label)" (goto_label)

Yêu cầu: nhãn (label) hiện chỉ dùng được khi KHÔNG thấy ảnh (on_fail=skip_to_label); thêm hành động
"skip to label" để chuyển thẳng tới nhãn đó.
- `logic_engine.py`: action MỚI `goto_label` (tên nhãn ở field `skip_to_label_name`, dùng chung tên với on_fail).
  Nhảy VÔ ĐIỀU KIỆN tới bước `label` cùng tên (`find_label_index`); nhảy ngược = tạo vòng lặp (nghỉ 0.05s/lượt
  chống ngốn CPU, vẫn Dừng được). Bước nhảy đặt TRONG Nhóm mà nhãn ở NGOÀI Nhóm: class MỚI `GotoLabelSignal`
  thoát Nhóm, cấp ngoài tìm nhãn (nhiều cấp lồng cũng được; nhóm ngoài file `action="group"` cũng cho tín hiệu đi qua).
  Không thấy nhãn / chưa chọn nhãn -> log lỗi, chạy tiếp bước kế tiếp (không dừng kịch bản).
- `gui_dialogs.py`: `GotoLabelDialog` MỚI - chọn nhãn từ DANH SÁCH nhãn đã có (vẫn gõ tay được).
- `gui_manual_steps.py`: `add_manual_goto_label`, `_get_existing_label_names`.
- `gui_ui_build.py`: nút "⏭ Nhảy Tới Nhãn (Skip to Label)" cạnh "🏷️ Thêm Nhãn"; menu chuột phải thêm "Thêm Nhãn" +
  "Thêm Nhảy Tới Nhãn"; menu bước goto_label có "⏭ Đổi Nhãn Đích".
- `gui_step_edit.py`: field `goto_label_name`; ô nhãn của on_fail=skip_to_label giờ CHỌN từ danh sách (thay vì gõ);
  ĐỔI TÊN nhãn tự cập nhật các bước goto_label / on_fail đang trỏ tới tên cũ.
- `gui_steplist_ops.py`: dòng `label` / `goto_label` hiển thị gọn trên cây (trước đây label rơi vào nhánh in dict thô).
- `script_validator.py`: "Kiểm Tra Kịch Bản" cũng báo thiếu nhãn cho bước goto_label.
- Test (LogicEngine + adb giả): nhảy xuôi, vòng lặp ngược đếm tới 5, thoát Nhóm, thoát 2 cấp Nhóm lồng, nhãn nằm
  trong cùng Nhóm, nhãn không tồn tại, tên rỗng - đều đúng. py_compile/pyflakes sạch lỗi mới.
  CHƯA thử giao diện Tkinter thật (sandbox không có tkinter) - cần mở thử hộp "Nhảy Tới Nhãn" trên Windows.
- Lưu ý: nhãn tìm trong danh sách bước phẳng của cấp đang chạy (hành vi cũ của `find_label_index`), nên nhảy từ
  ngoài vào giữa thân 1 Nhóm sẽ chạy thân Nhóm đúng 1 lần, không lặp.

## Đợt mới (2026-09-30) - Sửa: lưu Hẹn Giờ (💾) xong lịch tự chạy ngay

Yêu cầu: kiểm tra lại, hình như lưu hành động hẹn giờ thì nó tự chạy luôn, mở lại chương trình cũng vậy.
- Nguyên nhân: `_save_row` (dashboard_schedule.py) khi đổi Giờ hẹn / Lặp lại (hoặc tick Bật lại lịch
  đã tắt lâu) KHÔNG cập nhật `lan_chay_luc`. Lưới giờ mới có mốc đã qua mà mới hơn `lan_chay_luc`
  -> `scheduler.is_due()` = True -> `_check_schedules` (20s/lần) tự chạy; app tắt/mở lại thì lịch còn
  nợ mốc đó nên bị coi là bỏ lỡ / chạy lại. (`_add_new` đã có xử lý này từ trước, `_save_row` thì chưa.)
- Sửa: `_save_row` nhớ `bat/gio_hen/interval_hours` cũ; nếu giờ hẹn hoặc chu kỳ đổi, hoặc Bật từ tắt
  sang bật -> `scheduler.mark_triggered(entry)` (chỉ ghi `lan_chay_luc` = bây giờ, KHÔNG chạy) rồi
  mới lưu; lịch chỉ chạy ở mốc lưới TIẾP THEO. Chỉ đổi Hoạt Động / Gán GL/TK / biến thì không đụng
  `lan_chay_luc`. Không đổi tên hàm/biến nào; `scheduler.py` không đổi.
- Test (mô phỏng scheduler): 07:00 -> đổi 14:00 lúc 15:00: trước sửa is_due=True, sau sửa False,
  mốc kế 01/10 14:00. py_compile OK. CHƯA thử giao diện Tkinter thật trên Windows.

## Đợt mới (2026-09-30) - Hành Động Sự Kiện: ô NGHỈ RIÊNG theo từng giả lập (ưu tiên)

Yêu cầu: "hành động theo sự kiện thêm ô nghỉ theo từng giả lập (ưu tiên)".
- `dashboard_event.py`:
  - Trong "🎁 Soạn Hành Động Sự Kiện Theo Giả Lập": mỗi dòng giả lập thêm ô "Nghỉ (p)" (phút, cho
    phép thập phân, kẹp 0.5-240; sai -> chữ đỏ, không lưu). Thanh mới "⏱ Nghỉ riêng (phút)" + nút
    "Áp Cho Đã Tick" đặt cùng lúc cho các giả lập đã tick ở cột ☑ (để trống = xoá nghỉ riêng).
    Tự lưu khi gõ/Enter/rời ô/đóng cửa sổ.
  - `_get_event_interval_seconds(emulator_index=None)`: THÊM tham số tuỳ chọn; giả lập có nghỉ RIÊNG
    -> dùng số riêng (ƯU TIÊN), không có -> dùng ô "Nghỉ chung" như cũ. Gọi không tham số = y hệt cũ.
    Hàm mới: `_parse_event_rest_text`, `_get_event_rest_override_minutes`, `_event_rest_text`.
  - `_worker_event_action` dùng nghỉ riêng của đúng giả lập (log "nghỉ X phút (nghỉ RIÊNG...)").
  - XEM LẠI nghỉ riêng: dòng tóm tắt màu cam trong cửa sổ soạn ("Nghỉ riêng: LD1 2p, LD3 0.5p · còn lại
    dùng nghỉ chung 5p", tự cập nhật mỗi khi gõ/áp), hộp thông báo sau "Áp Cho Đã Tick", và nhãn chính
    ở thanh Hành Động Sự Kiện thêm "- nghỉ riêng N giả lập" (hàm `_event_rest_summary_text`).
- `dashboard.py` lưu / `dashboard_ui.py` nạp key MỚI `event_interval_by_emulator` ({"<index>": phút});
  ô ở thanh chính đổi nhãn "Nghỉ (phút)" -> "Nghỉ chung (phút)" (biến `event_interval_var` giữ nguyên).
- Test (stub tkinter): parse "", "2", "2,5", "0.1"->0.5, "999"->240, sai/0/âm/nan bị từ chối; riêng thắng
  chung, trống/sai -> chung; worker chạy 1 lượt rồi nghỉ đúng số riêng, Dừng giữa lúc nghỉ thoát ngay.
  pyflakes sạch lỗi mới. CHƯA thử giao diện Tkinter thật (sandbox không có tkinter) - cần mở thử
  cửa sổ "Soạn Hành Động Sự Kiện" trên Windows để kiểm tra bố cục ô Nghỉ/thanh Nghỉ riêng.

## Đợt mới (2026-09-30) - Cập nhật File Map đầy đủ trong PROJECT_CONTEXT.md
- Bổ sung 28 file trước đây chưa có trong File Map (gui_*.py, dashboard_groups, activity_groups, variables_registry, paths, file_logger, auto_notify, popup_widget, turbo_engine, merge2048_bot, window_geometry, script_validator, data_groups, các công cụ phụ...), thêm mục tài liệu .md + danh sách Mixin của DashboardApp/MacroStudioApp. Chỉ sửa tài liệu, không đụng code.

## Đợt mới (2026-09-30) - Delay/Sleep NGẪU NHIÊN + biến random `{rand:a-b}`

Yêu cầu: thêm chức năng biến random, vd sleep hoặc delay sau hành động random trong khoảng 10-30s.
- `logic_engine.py`:
  - Field MỚI tuỳ chọn `delay_max` trên MỌI bước: `delay_max > delay` -> chờ ngẫu nhiên
    `uniform(delay, delay_max)` mỗi lần (log "🎲 Chờ ngẫu nhiên Xs"). Không có `delay_max` = y hệt cũ.
    Hàm mới `_get_step_delay(step)` thay cho `delay` cố định ở cuối vòng lặp repeat (vẫn ngắt được
    khi Dừng). `delay` giờ cũng có thể là chuỗi (vd `{rand:10-30}`, `{cho}*2`) qua `_resolve_step_number`.
  - Token BIẾN RANDOM `{rand:10-30}` (hoặc `{random:..}`) trong `_interpolate_vars`: 2 đầu nguyên ->
    số nguyên, có thập phân -> số thực 2 chữ số; đảo đầu tự sửa; nếu có biến trùng tên thì biến thắng.
    Dùng được ở mọi ô hỗ trợ biến (Sửa Lặp, Gõ Chữ, Popup, Sửa Delay...).
  - `set_var`: value chuỗi có `{..}` -> thay biến/random rồi ép số (vd biến `cho` = `{rand:10-30}`).
- `gui_manual_steps.py`: hàm mới `_format_delay_display`, `_parse_delay_input` ("2", "10-30", "10~30",
  "{rand:10-30}"); "⏳ Chờ (Sleep)" nay nhập được khoảng (vd 10-30).
- `gui_step_edit.py`: "⏱ Sửa Delay" đổi askfloat -> askstring (nhập 2 hoặc 10-30).
- `gui_steplist_ops.py`: cột Delay + dòng sleep hiện "10-30" (sleep thêm 🎲); "Áp dụng hàng loạt"
  cho bước ảnh xoá `delay_max` cũ. `gui_ui_build.py`: nhãn menu chuột phải hiện khoảng.
- Test (adb giả): 300 lần `{rand:10-30}` trong 10..30; delay 10-30 ra 10..30; delay_max<=delay = cố
  định; sleep 0.2-0.5 chạy thật ~0.3s; Dừng giữa lúc chờ 10-30s thoát sau 0.3s; parse/format GUI OK.
  pyflakes: không thêm cảnh báo. CHƯA thử giao diện Tkinter thật trên Windows.

## Đợt mới (2026-09-30) - Đếm ảnh -> biến (`count_var`) cho Quét Đa Ảnh

Yêu cầu: tìm nhóm ảnh, đếm được bao nhiêu thì lặp nhóm hành động từng ấy lần.
- `logic_engine.py` (multi_image, nhánh click_all): field MỚI tuỳ chọn `count_var`
  -> lưu số vị trí khớp vào biến (không thấy = 0). Không đổi tên/hành vi cũ.
- `gui_step_edit.py` (field_type `count_var`) + `gui_ui_build.py` (menu chuột phải
  "🔢 Đếm Ảnh -> Biến") để đặt tên biến.
- Dùng: Quét Đa Ảnh (Click Tất Cả, tắt Click nếu chỉ đếm, count_var=so_anh)
  -> IF biến so_anh > 0 -> Nhóm Sửa Lặp = {so_anh} -> ... (IF để chặn trường hợp 0
  vì Nhóm luôn chạy tối thiểu 1 lượt: `max(1, ...)`).
- Đã test bằng adb giả: 0/1/3/5 ảnh -> lặp 0/1/3/5 lần.

## Current Task (2026-09-30, đợt 20 - LD Macro Studio (gui*.py): đồng bộ theme tối 3D với Dashboard)

Yêu cầu: "làm tương tự với gui, tôi muốn tất cả đồng bộ".

- Dùng CHUNG theme với Dashboard (import từ `dashboard_widgets.py` / `dashboard_theme.py`):
  - `gui_ui_build.py::_setup_styles` gọi `apply_global_theme(root)` + `install_themed_simpledialog()`
    (thay theme sáng "clam" cũ); Treeview giữ font Consolas, rowheight 26, chọn dòng = `COL_SELECT`.
  - 22 class dialog `(tk.Toplevel)` -> `(ThemedToplevel)` + 5 chỗ `tk.Toplevel(` (gui_dialogs*.py,
    gui_image_test.py, gui_inspector.py, gui_step_edit.py). `super().__init__(parent)` giữ nguyên.
  - 86 `ttk.Button(` + 3 `tk.Button(` -> `Btn3D(` (MỚI trong dashboard_widgets.py, kế thừa
    RoundedButton, API tương thích ttk/tk Button: text/command/width/state, `.config(text=/state=/
    bg=/command=)`, `.invoke()`, `.state([...])`; màu tự chọn theo nhãn: Xoá/Dừng đỏ, Chạy xanh lá,
    Lưu/Thêm/Chọn xanh dương, còn lại xám - hoặc truyền `bg=`). Nút LIVE / GHI LD đổi màu bằng
    `config(bg=...)` vẫn chạy.
  - Màu loại bước (STEP_BTN_COLORS + tree.tag_configure + chú thích) đổi từ pastel sáng sang
    nền tối + chữ sáng cùng tông (vẫn TRÙNG nhau giữa nút thêm bước, dòng danh sách, chú thích).
    Màu chữ đơn lẻ (gray/red/green/#555...) đổi sang màu sáng hợp nền tối.
  - Hàng nút "Thêm Bước Thủ Công" / "Biến Số" dùng `FlowBar` -> tự xuống dòng, không còn bị cắt
    nút ở panel hẹp (trước đây thanh trượt/khuất "Nhãn", "Khung IF/ELSE"...).
- `simpledialog.askstring/askinteger/askfloat` -> hộp nhập cùng theme (Enter=OK, Esc=Huỷ, số sai/
  ngoài min-max báo ngay dưới ô nhập; KHÔNG grab - giống auto_notify.py). Áp dụng cho cả 2 app.
- `auto_notify.py`: đổi giao diện sang theme tối 3D (dải màu theo loại, huy hiệu tròn 3D, nút
  RoundedButton). GIỮ NGUYÊN hành vi: thông báo tự tắt sau 5s + không chặn, câu hỏi không grab,
  thread nền -> root.after, lỗi -> rơi về hộp thoại gốc. (Import `dashboard_theme`/`dashboard_widgets`.)
- `RoundedButton` vẽ theo kích thước thật khi bị kéo giãn (pack fill/grid sticky) - cần cho nút
  "Lên/Xuống/Xoá bước/Clear" full-width của Macro Studio.
- `apply_global_theme` thêm style TCheckbutton/TRadiobutton (ô chọn tối), Sash, Scale, LabelFrame.
- Đã test trên Xvfb (mock win32*/pynput): dựng MacroStudioApp + DashboardApp thật, mở dialog
  (SetVar, IfVar, MatchMode, DataGroupManager), simpledialog (OK/sai số/min-max), showinfo tự tắt,
  gọi từ luồng nền, askyesno; pyflakes sạch lỗi mới. CHƯA thử trên Windows thật; các dialog gui_*
  còn lại (IfGroup, RegionPicker, ZoomStep...) chỉ kiểm tra qua import + cùng lớp ThemedToplevel.
- Còn lại (chưa đổi, có chủ ý): filedialog (hộp chọn file gốc của Windows), vùng Canvas xem trước
  màn hình LDPlayer (#181818), màu vẽ chọn vùng trên ảnh (#ba00ff, #00ff00) vì cần nổi trên ảnh.

---

## Current Task (2026-09-30, đợt 19 - Dashboard: giao diện 3D + gom nút + đồng bộ theme)

Yêu cầu người dùng: "Sắp xếp lại các nút ấn cho hợp lý, dễ nhìn, dễ thao tác; đồng bộ
lại theme tất cả các cửa sổ, popup, làm cho nó 3D hoặc đẹp, chuyên nghiệp hơn".

### Đã làm (đợt 19)

- `dashboard_theme.py`: THÊM màu `COL_ENTRY`, `COL_SHADOW`, `COL_HIGHLIGHT`, `COL_SELECT`
  (không đổi màu cũ).
- `dashboard_widgets.py` (viết lại, GIỮ NGUYÊN tên/API cũ của RoundedButton, FlowBar,
  DarkCheck, CategorySection, Tooltip, _bind_esc_close, _set_dpi_awareness):
  - `RoundedButton` thành nút 3D: nền chuyển màu dọc, viền, vệt sáng, "gờ" bóng dưới;
    rê chuột sáng lên; GIỮ chuột thì nút lún xuống; lệnh chạy khi NHẢ chuột trong nút
    (kéo ra ngoài rồi nhả = huỷ). `bg_color`/`_redraw()`/`set_text()`/`set_state()` vẫn
    dùng như cũ (dashboard_accounts.py đang đổi `bg_color` rồi `_redraw()`).
  - MỚI `ThemedToplevel` (thay `tk.Toplevel` ở MỌI popup dashboard_*.py): nền + viền theo
    theme, thanh tiêu đề tối (DWM, Windows 10/11; lỗi thì bỏ qua).
  - MỚI `apply_global_theme(root)`: style ttk (Scrollbar, Combobox, Spinbox, Entry,
    Treeview, Notebook, Progressbar...) + `option_add` mặc định cho Entry/Text/Listbox/
    Menu/Button... -> ô nhập, danh sách xổ xuống, thanh cuộn ở mọi popup ra đúng tông tối.
  - Hộp thoại thông báo/xác nhận (messagebox) do `auto_notify.py` đảm nhận (tự tắt 5s, không
    chặn cửa sổ khác) - đợt 20 đã đổi giao diện auto_notify sang theme tối 3D, GIỮ NGUYÊN
    hành vi. KHÔNG thêm lớp thay messagebox thứ hai (sẽ ghi đè auto_notify).
  - MỚI `ToolGroup` (khối gom nút có tiêu đề + màu nhấn + bóng đổ) và `make_separator`.
  - `DarkCheck` ô bo góc; `CategorySection` thêm dải màu nhấn; `Tooltip` đổi màu theo theme.
- `dashboard.py`: gọi `apply_global_theme(self.root)` + `install_themed_simpledialog()` ngay
  sau `root.configure(bg=COL_BG)`.
- 12 file `dashboard_*.py` có popup: `tk.Toplevel(` -> `ThemedToplevel(` (+ import).
- `dashboard_ui.py` sắp xếp lại nút (TÊN biến giữ nguyên: btn_create_activity, btn_queue,
  btn_view_errors, auto_login_var, boot_wait_var, account_rotate_var, lbl_post_run_action,
  lbl_event_action, event_interval_var, btn_event_pause, btn_run/btn_stop/btn_pause,
  stop_target_var, combo_stop_target, lbl_status...):
  - Hàng 1 theo nhóm: 🚀 TÁC VỤ NHANH (Mở Bảng Giả Lập, Setup Người Mới, Quét Xe, UID Like,
    Cài Đặt Shop) | 👤 TÀI KHOẢN (Quản Lý TK, Quản Lý Biến, Log Nhanh, Đăng Nhập 1 Acc,
    Xoay Vòng TK) | ⏰ LỊCH & HÀNG CHỜ (Hẹn Giờ, Nhóm Hành Động, Hàng Chờ, Xem Lỗi).
    "📖 Hướng Dẫn" chuyển lên cạnh "➕ Tạo Hoạt Động".
  - Hàng 2: 🏁 HÀNH ĐỘNG CUỐI | 🎁 HÀNH ĐỘNG SỰ KIỆN (gọn 2 dòng).
  - Thanh Giả lập: nút gom theo cụm (Bật/Tắt/Ghim/Thu nhỏ | Chọn/Bỏ chọn | Quét/Quét lại/
    Sắp xếp) có vạch ngăn; "📁 Chọn ldconsole.exe" đưa lên hàng nhãn "Giả lập:".
  - Thanh điều khiển dưới thành khối riêng, 2 hàng: CHẠY / Chọn Hành Động / DỪNG / Tạm Dừng
    và (hàng 2) 🔐 Tự Login + Chờ boot, Áp dụng cho, Reset Bộ Nhớ.
  - Nhật Ký + thanh điều khiển pack `side="bottom"` TRƯỚC vùng danh sách -> cửa sổ thấp
    thì DANH SÁCH co lại, Nhật Ký/nút điều khiển không còn bị đẩy khỏi màn hình.
- Đã kiểm tra: `pyflakes`; chạy DashboardApp THẬT trên Xvfb (mock win32*): dựng giao diện,
  chụp ảnh, hộp thoại themed (Enter/Esc/kết quả), nút 3D (click, kéo ra ngoài = huỷ,
  disabled), mở 12 popup (Hàng Chờ, Nhóm, Tài Khoản, Hẹn Giờ, Biến, Sắp Xếp, Chọn Hành
  Động, Hành Động Cuối/Sự Kiện, Lỗi, Log Nhanh, Đăng Nhập 1 Acc) không lỗi.
- Đợt 20 (bên dưới) đã làm nốt LD Macro Studio. Chưa thử trên Windows thật (thanh tiêu đề tối cần Windows 10 1809+/11).

---

## Current Task (2026-09-29, đợt 17)

Yêu cầu người dùng: "Log Nhanh khi giả lập bận báo 'đang bận' mà không xếp vào
hàng chờ - thêm vào hàng chờ, thêm quản lý hàng chờ (hiển thị hàng chờ và xoá,
thay đổi thứ tự được)".

### Đã làm (đợt 17)

- Nguyên nhân: `_start_quick_login()` (dashboard_accounts.py) cố ý KHÔNG xếp
  hàng (chỉ báo bận rồi huỷ) và `_after_emulator_freed()` không có nhánh cho
  Log Nhanh. Cả "⚡ Log Nhanh" lẫn "🔑 Đăng Nhập 1 Acc" đều đi qua hàm này.
- File MỚI `dashboard_queue.py` (QueueMixin, ghép vào DashboardApp ở
  dashboard.py):
  - `_enqueue_job(emulator_index, job)`: cách DUY NHẤT nên dùng để thêm job
    vào `_emulator_job_queue` - giữ `self._queue_lock`, đóng dấu
    `job["queued_at"]` (chỉ để hiển thị), trả về vị trí trong hàng, báo giao
    diện cập nhật (`_notify_queue_changed`, an toàn gọi từ luồng nền).
  - Nút MỚI "⏳ Hàng Chờ (N)" ở thanh nút chính (dashboard_ui.py,
    `self.btn_queue`, N tự cập nhật) mở cửa sổ QUẢN LÝ HÀNG CHỜ: liệt kê job
    theo từng giả lập (kèm việc giả lập đó đang chạy), chọn dòng (Ctrl/Shift
    chọn nhiều), nút ⬆ Lên / ⬇ Xuống / ⤒ Lên đầu / ⤓ Xuống cuối / 🗑 Xoá Đã
    Chọn (phím Delete) / 🧹 Xoá Tất Cả (có hỏi xác nhận). Tự làm mới mỗi 1s
    (chỉ dựng lại khi có thay đổi, giữ vị trí cuộn + lựa chọn). Đổi thứ tự
    chỉ trong PHẠM VI 1 giả lập (job không chuyển sang giả lập khác được).
  - `_queue_remove_jobs()` / `_queue_move_jobs()`: nhận diện job bằng `id()`
    của dict (không bằng chỉ số) nên job vừa bị lấy ra chạy giữa chừng tự bị
    bỏ qua, không nhầm sang job khác; xoá job ghi 1 dòng vào Nhật Ký.
- Job MỚI kind `"quick_login"` ({"account": <dict tài khoản>}):
  - `_start_quick_login()` giờ trả về `"started"` / `"queued"`; giả lập bận
    -> `_queue_job()` xếp hàng (KHÔNG xếp trùng nếu đã có lượt Log Nhanh cùng
    tài khoản đang chờ trên giả lập đó); phần chạy thật tách thành
    `_begin_quick_login()` (nội dung y như cũ, không đổi tên hàm cũ).
  - `_after_emulator_freed()` (dashboard_schedule.py) thêm nhánh `quick_login`
    -> `_run_queued_quick_login_job()`: giữ chỗ giả lập (bận) NGAY rồi bắt đầu
    ở luồng chính qua `root.after` (hàm này có thể được gọi từ luồng nền).
  - 2 nơi gọi (popup Log Nhanh nhiều giả lập + popup Đăng Nhập 1 Acc) đổi
    dòng trạng thái: "🕒 ... đã XẾP HÀNG CHỜ ..." thay vì "Đã bắt đầu ...".
- Thay đổi khác: `_queue_job()` (dashboard_run.py) và `_trigger_schedule()`
  (dashboard_schedule.py) dùng `_enqueue_job()` thay vì tự `append`;
  `_after_emulator_freed()` lấy job đầu hàng trong `self._queue_lock` (khoá
  `threading.RLock`, khởi tạo ở `dashboard.py`) vì hàm này chạy được ở luồng
  nền (luồng Sự Kiện, luồng bật giả lập) trong khi cửa sổ Hàng Chờ sửa hàng ở
  luồng giao diện. Hàng chờ vẫn CHỈ nằm trong bộ nhớ (tắt app là mất).
- LƯU Ý HÀNH VI:
  - Xoá job Hẹn Giờ khỏi hàng chờ chỉ bỏ lượt đó: lịch đã `mark_triggered` từ
    lúc tới giờ nên KHÔNG tự xếp lại, lần chạy kế tiếp theo mốc giờ như bình
    thường. Nếu lịch dùng "Chu kỳ xoay tài khoản" thì tài khoản xoay tới lượt
    đã được tính là dùng rồi, lượt bị xoá không được bù lại.
  - Nút "⏹ Dừng" KHÔNG xoá hàng chờ (như trước): job đang chờ vẫn tự chạy khi
    giả lập rảnh - muốn huỷ hẳn thì xoá ở '⏳ Hàng Chờ'.
  - Log Nhanh xếp hàng sau 1 lịch dài có thể đợi rất lâu mới đăng nhập; xem
    "xếp lúc" ở cửa sổ Hàng Chờ, xoá nếu không còn cần.
- Đã kiểm tra: `pyflakes`; test tự động trên DashboardApp THẬT (Xvfb, mock
  win32*): xếp hàng đủ 5 loại job, chống trùng Log Nhanh, đổi thứ tự (up/down/
  top/bottom, chọn nhiều), xoá, chạy đúng thứ tự khi giả lập rảnh, cửa sổ
  (chọn Ctrl/Shift, nút, tự làm mới, ca job bị chạy mất khi đang chọn, Xoá Tất
  Cả), stress đa luồng ~180k job (bảo toàn số lượng, không lỗi; tắt khoá thì
  test báo hỏng).

---

## Task song song (2026-09-29, đợt 18 - LD Macro Studio)

Yêu cầu người dùng (LD Macro Studio): (1) 🧪 Test Quét Ảnh mở chọn ảnh mặc định ở
thư mục `templates` (vẫn chuyển sang thư mục khác được); (2) phần test ảnh hiện VỊ
TRÍ tìm thấy ảnh trên Preview; (3) các thông số mặc định (Timeout, Độ khớp, Tốc độ
quét...) tắt chương trình vẫn lưu lại; (4) các ô tạo hành động thêm màu như hiển thị
các bước; (5) list hành động thêm thanh cuộn.

### Đã làm (đợt 18)

- `gui_image_test.py`: `filedialog.askopenfilename(initialdir=abspath("templates"),
  parent=win)` (không có thư mục -> thư mục hiện tại). Worker chụp 1 LẦN
  (`adb.screencap_fast()`) rồi quét trên đúng khung đó (truyền `screen=`), gọi hàm
  MỚI `_img_test_push_preview()` (root.after, chỉ giữ payload mới nhất) để vẽ lại
  Preview + khung vị trí tìm thấy; `_img_test_clear_overlay()` xoá khung khi dừng.
  Log "Tìm thấy" thêm toạ độ px. Cửa sổ Test đặt lệch sang PHẢI để không che Preview.
- `adb_helper.py`: `find_image_on_screen()` / `find_image_all_modes()` thêm tham số
  CUỐI `screen=None` (ảnh chụp sẵn; không truyền = tự chụp như cũ).
- `gui_capture.py::render_preview()`: vẽ `self._img_test_overlay` (khung trắng+đỏ,
  dấu cộng ở tâm, chữ "FOUND 0.87" - ASCII vì cv2.putText không có dấu tiếng Việt).
  Toạ độ 0..1 nên vẫn đúng khi zoom/đổi cỡ Preview, và không mất khi bật LIVE.
- `gui.py`: `_apply_saved_batch_defaults()` nạp `batch_timeout/batch_conf/batch_scan/
  default_delay` từ `data/config.json` sau `_build_ui()`; tự lưu (debounce 0.6s,
  `_save_config_soon`) khi đổi ô (▲▼/Enter/rời ô) + vẫn lưu khi đóng; ô gõ dở/hỏng
  thì giữ giá trị đã lưu. `_save_config()` vẫn ghi geometry/sash như cũ.
- `gui_ui_build.py`: bảng `STEP_BTN_COLORS` (trùng màu `tag_*` của danh sách bước) +
  `_step_btn()` (tk.Button có màu, viền cùng tông, hover đậm hơn) thay cho ttk.Button ở
  3 hàng "Thêm Bước Thủ Công", "Thêm Logic", "Biến Số & Điều Kiện" (27 nút, TÊN HÀM
  command giữ nguyên). Danh sách bước `self.tree` thêm `self.tree_vscroll` (thanh cuộn
  dọc).
- GIẢ ĐỊNH: "ô tạo hành động" = các nút Thêm Bước ở panel phải Macro Studio; "list
  hành động" = danh sách bước (`self.tree`, trước đây KHÔNG có thanh cuộn). Popup soạn
  "Hành Động Cuối/Sự Kiện" của Dashboard đã có thanh cuộn nên KHÔNG đụng tới.
- Lưu ý còn tồn: `gui_image_test.py` gọi `self._panel_match_mode()` nhưng hàm này
  không tồn tại ở đâu (được bọc try/except nên rơi về kiểu mặc định) - chưa sửa.
- Đã kiểm tra (Xvfb, stub win32): py_compile + pyflakes (không có tên undefined);
  nạp/lưu thông số config.json; thanh cuộn + 27 nút màu; Test Quét Ảnh: initialdir đúng,
  khung overlay khớp đúng vị trí ảnh mẫu (kể cả pixel viền đỏ), xoá khi Dừng.
  CHƯA test trên Windows + LDPlayer thật.

---

---

## Task trước (2026-09-28, đợt 16)

Yêu cầu người dùng: "thêm cài đặt biến cho từng hẹn giờ. sẽ ưu tiên dùng biến
cài đặt trong hẹn giờ trước".

### Đã làm (đợt 16b) - Sửa Lặp hỗ trợ phép tính với biến (vd `{sach}-1`)

- Lỗi: `{sach}-1` không dùng được vì (1) `_parse_repeat_input` (gui_manual_steps.py)
  chỉ nhận đúng `{biến}` hoặc `{biến}s/p/ms`, (2) `_resolve_step_number`
  (logic_engine.py) chỉ hiểu duy nhất 1 dấu `*`.
- File MỚI `safe_calc.py`: `safe_calc(text)` tính + - * / ( ) bằng `ast` (KHÔNG
  eval), từ chối mọi thứ khác (ValueError; chia 0 -> ZeroDivisionError).
- `logic_engine.py`: `_resolve_step_number` thử `float()` trước, không được thì
  `safe_calc()`; kiểu cũ `{so_phut}*60000` cho kết quả y hệt. Lỗi -> log + dùng
  default như cũ. Áp dụng cho repeat / repeat_ms / repeat_seconds / lặp nhóm.
- `gui_manual_steps.py`: `_parse_repeat_input` nhận biểu thức chứa `{biến}` +
  phép tính (kiểm tra cú pháp bằng cách thay mỗi `{biến}` = 1), hậu tố ms/s/p/m
  áp cho cả biểu thức (`{a}-1s` -> `({a}-1)*1000`). Các dạng cũ giữ nguyên.
- Lưu ý: lặp theo số lần luôn tối thiểu 1 (`max(1, ...)`), nên `{sach}-1` khi
  sach=1 vẫn chạy 1 lần chứ không 0.
- Chưa đổi: Gõ Chữ/Popup vẫn chỉ THAY biến thành chữ (`{sach}-1` -> `5-1`),
  set_var/inc_var/if_var chưa nội suy biến.
- Đã kiểm tra: pyflakes, test safe_calc (kể cả chuỗi độc hại), engine, parse.

### Đã làm (đợt 16)

- `scheduler.py`: thêm khoá tuỳ chọn `bien_cai_dat` ({tên biến: giá trị}) cho
  mỗi lịch + 2 hàm mới `get_schedule_vars(entry)` / `merge_preset_vars(base,
  entry)` (biến riêng của lịch GHI ĐÈ lên nền). Lịch cũ không có khoá này vẫn
  chạy bình thường, không cần migrate `schedules.json`.
- `dashboard_schedule.py`:
  - Hàm mới `_get_schedule_preset_vars(entry)` = giá trị "🧩 Quản Lý Biến"
    (`_get_registry_preset_vars()`) làm nền, biến riêng của lịch ưu tiên đè lên.
    `_trigger_schedule()` tính 1 lần lúc trigger, log các biến riêng (nếu có),
    và lưu vào job hàng chờ (`"schedule_vars"`) để lượt xếp hàng chờ giả lập
    cũng dùng đúng giá trị.
  - `_start_schedule_worker()` / `_worker_run_schedule()` thêm tham số CUỐI
    `schedule_vars=None` (mặc định = hành vi cũ, không đổi chữ ký gọi cũ).
    Nhánh chạy thẳng: truyền `schedule_vars` cho Hoạt Động. Nhánh xoay vòng
    tài khoản: Hoạt Động nhận `{schedule_vars, tk_user, tk_pass}` (tk_* luôn
    đè cuối); bước Đăng Nhập vẫn CHỈ nhận tk_user/tk_pass như cũ.
  - UI: mỗi dòng lịch có nút "🧩N" (N = số biến riêng, rê chuột xem chi tiết)
    mở hộp thoại `_open_schedule_vars_dialog()` (chọn tên biến từ Quản Lý Biến
    hoặc tự gõ, cột bên phải hiện giá trị chung để đối chiếu, nút "📥 Nạp Từ
    Quản Lý Biến", ép kiểu theo `var_type` của Quản Lý Biến, báo lỗi sai kiểu/
    trùng tên). `_save_row()` ghi `entry["bien_cai_dat"]`; lịch mới có sẵn
    `"bien_cai_dat": {}`. Thêm 1 câu hướng dẫn ở đầu cửa sổ Hẹn Giờ.
- LƯU Ý HÀNH VI: trước đây lượt chạy Hẹn Giờ KHÔNG áp dụng giá trị ở Quản Lý
  Biến (preset_vars = None / chỉ tk_user, tk_pass -> input_var dùng default
  của bước). Nay mọi lượt hẹn giờ dùng Quản Lý Biến làm nền + biến riêng đè
  lên. Muốn lịch không có biến riêng giữ hành vi cũ tuyệt đối: đổi
  `_get_schedule_preset_vars` chỉ trả `scheduler.get_schedule_vars(entry)`.
- Đã kiểm tra: `py_compile` + `pyflakes`; test không-GUI cho helper, trigger,
  hàng chờ, cả 2 nhánh worker; test GUI (Xvfb) cho hộp thoại và dòng lịch.

---

## Task trước (2026-09-27, đợt 15)

Yêu cầu người dùng: thêm "🎁 Hành Động Sự Kiện" - 1 hành động cho sự kiện
trong game chỉ diễn ra vài ngày (thỉnh thoảng hiện quà để nhận): tích chọn
thì chạy SUỐT CẢ NGÀY (lặp lại liên tục), nhưng nếu có hành động khác (chạy
tay hoặc hẹn giờ) thì phải DỪNG LẠI nhường ưu tiên cho hành động khác chạy
trước, xong lại tự chạy tiếp; có thể Dừng hoặc Tạm Dừng riêng hành động này.

### Đã làm (đợt 15)

- File MỚI `dashboard_event.py` (EventActionMixin, ghép vào DashboardApp ở
  dashboard.py):
  - Soạn 1 CHUỖI BƯỚC riêng theo TỪNG GIẢ LẬP (`_pick_event_actions`/
    `self._event_action_steps_by_emulator`) - TÁI DÙNG NGUYÊN XI popup
    `self._open_steps_editor()` đã có sẵn (y hệt cách soạn "🏁 Hành Động
    Cuối"), không viết lại UI chọn Hoạt Động/Hành động hệ thống.
  - `start_event_action()`: mở 1 luồng nền RIÊNG (`_worker_event_action`)
    cho MỖI giả lập đang được TICK ở thanh Giả Lập mà ĐÃ soạn chuỗi bước -
    luồng này tự LẶP LẠI vô hạn (chạy 1 lượt -> nghỉ N phút -> chạy lượt
    kế) tới khi bấm `stop_event_action()`.
  - `stop_event_action()`/`toggle_pause_event_action()`: áp dụng cho các
    giả lập đang TICK (nếu trùng với giả lập đang chạy Sự Kiện) hoặc TẤT CẢ
    giả lập đang chạy Sự Kiện (nếu không tick trúng cái nào) - dùng cờ
    RIÊNG `self._event_stop_flags`/`self._event_pause_flags` (theo
    emulator_index), HOÀN TOÀN ĐỘC LẬP với `self.stop_flag(s)`/
    `pause_flag(s)` của Chạy tay/Hẹn Giờ (bấm Dừng/Tạm Dừng bên nào không
    ảnh hưởng bên kia).
  - CƠ CHẾ NHƯỜNG ƯU TIÊN (phần quan trọng nhất, KHÔNG viết cơ chế mới mà
    tái dùng hàng chờ `self._emulator_job_queue`/`self._busy_emulator_indexes`
    đã có sẵn cho Chạy tay/Hẹn Giờ):
    - Trước khi chạy 1 lượt, `_worker_event_action` tự kiểm tra
      `emulator.index in self._busy_emulator_indexes` - nếu bận thì ĐỨNG
      CHỜ (không tự xếp hàng qua `_queue_job` vì Sự Kiện không phải job
      "phải chạy đúng 1 lần"), thử lại mỗi 2s.
    - Khi giả lập rảnh, tự nhận `_busy_emulator_indexes` rồi chạy 1 lượt
      qua `self._run_post_run_steps(engine, emulator, ids, tag="🎁 Sự
      Kiện", event=True)` (hàm LÕI dùng chung với "🏁 Hành Động Cuối",
      KHÔNG viết lại phần thực thi bước).
    - **Sửa `dashboard_run.py`**: `_is_stop_requested`/`_is_pause_requested`
      /`_make_stop_checker`/`_exec_entry`/`_run_post_run_steps`/
      `_wait_after_boot_for_autologin`/`_autologin_after_boot`/
      `_autologin_before_step` đều thêm tham số MỚI `event=False` (mặc
      định GIỮ NGUYÊN hành vi cũ, không đổi chữ ký gọi cũ ở bất kỳ đâu
      khác trong code - đúng quy tắc "không tự ý đổi tên biến/hàm/tham số
      đã có"). Khi `event=True`: `_is_stop_requested` chuyển sang đọc
      `self._event_stop_flags` THAY VÌ `self.stop_flag(s)`, VÀ coi như
      "cần dừng" NGAY nếu `self._emulator_job_queue` đang có job khác chờ
      đúng giả lập đó - đây chính là điểm mấu chốt khiến Sự Kiện tự NGẮT
      NGANG (không đợi hết cả chuỗi bước, chỉ tới điểm dừng an toàn kế
      tiếp - giữa 2 bước hoặc giữa 1 vòng lặp chờ ảnh, y hệt độ trễ của
      nút "⏸ Tạm Dừng" thường) ngay khi có Chạy tay/Hẹn Giờ/Nhóm Hành Động
      khác vừa bấm/vừa tới giờ nhưng bị chặn vì Sự Kiện đang giữ giả lập.
    - **Sửa `dashboard_schedule.py`**: `_exec_system_action` cũng thêm
      `event=False` và truyền xuyên suốt xuống các lời gọi
      `_exec_entry`/`_autologin_before_step`/`_autologin_after_boot` bên
      trong (để bước hệ thống Đăng Xuất/Đăng Nhập trong chuỗi Sự Kiện cũng
      nhường được, không chỉ Hoạt Động thường).
    - Sau khi 1 lượt Sự Kiện kết thúc (dù chạy xong hẳn hay bị ngắt ngang
      để nhường) -> `_busy_emulator_indexes.discard()` +
      `self._after_emulator_freed(idx)` NGAY LẬP TỨC - job đang xếp hàng
      chờ (nếu có) được chạy tiếp NGAY, không cần đợi vòng kiểm tra kế
      tiếp - rồi Sự Kiện tự lặp lại vòng ngoài để chờ giả lập rảnh lại.
  - Tự BẬT giả lập nếu đang tắt trước mỗi lượt (dùng `emu_manager.
    ensure_running`, giống Chạy tay/Xoay Vòng/Hẹn Giờ).
- `dashboard_ui.py`: thêm hàng nút MỚI "🎁 Hành Động Sự Kiện" (dưới hàng
  "🏁 Hành Động Cuối") - nút "🎁 Soạn Hành Động Sự Kiện Theo Giả Lập", ô
  "Nghỉ giữa lượt (phút)" (`event_interval_var`, mặc định 5 phút), nút
  "▶ Bắt Đầu Sự Kiện (Giả Lập Đã Tick)"/"⏸ Tạm Dừng Sự Kiện"/"⏹ Dừng Sự
  Kiện". Load `self._event_action_steps_by_emulator` từ settings ở đây,
  giống hệt cách `_post_run_steps_by_emulator` đang được load.
- `dashboard.py`: import + ghép `EventActionMixin` vào `DashboardApp`; khởi
  tạo `self._event_stop_flags`/`self._event_pause_flags`/
  `self._event_active_indexes` trong `__init__`; `_save_settings()` lưu
  thêm `event_action_steps_by_emulator` + `event_interval_minutes` (KHÔNG
  lưu trạng thái đang chạy/đang tạm dừng - mở lại app luôn coi Sự Kiện
  đang TẮT, người dùng tự bấm "▶ Bắt Đầu Sự Kiện" lại nếu muốn, tránh tự ý
  chạy nền ngay khi vừa mở app).
- Đã kiểm tra cú pháp (`py_compile` toàn bộ `*.py` + `pyflakes`) - không
  lỗi (các cảnh báo "may be undefined from star imports" của pyflakes là
  false-positive do `from dashboard_theme import *`, giống y hệt mọi file
  khác trong dự án, không phải lỗi mới).

### Cần người dùng tự kiểm tra trên máy thật

- Bấm "🎁 Soạn Hành Động Sự Kiện Theo Giả Lập" soạn 1 chuỗi bước ngắn (vd
  1 Hoạt Động "Nhận Quà Sự Kiện") cho 1 giả lập, tick giả lập đó, bấm
  "▶ Bắt Đầu Sự Kiện" - kiểm tra chuỗi bước tự chạy lặp lại đúng khoảng nghỉ
  đã đặt.
- Trong lúc Sự Kiện đang chạy 1 lượt, bấm "▶ CHẠY" (chạy tay 1 Hoạt Động
  khác) trên ĐÚNG giả lập đó - kiểm tra Sự Kiện có NGẮT NGANG NHANH (trong
  vòng vài giây, không phải đợi hết cả chuỗi bước) để nhường không, và sau
  khi lượt chạy tay xong, Sự Kiện có tự chạy lại không.
- Tương tự với 1 lịch "⏰ Hẹn Giờ" vừa tới giờ trong lúc Sự Kiện đang chạy.
- Bấm "⏸ Tạm Dừng Sự Kiện"/"⏹ Dừng Sự Kiện" - kiểm tra KHÔNG ảnh hưởng tới
  1 phiên Chạy tay khác đang chạy song song trên giả lập khác, và ngược lại
  bấm "⏹ DỪNG" ở thanh Chạy tay chính không làm tắt luôn Sự Kiện.
- Trường hợp giả lập đang TẮT lúc bấm "▶ Bắt Đầu Sự Kiện" - kiểm tra Sự
  Kiện có tự bật giả lập lên được không (timeout đang đặt 120s).

### Next Steps

- Nếu người dùng muốn Sự Kiện tự BẬT LẠI khi mở app (nhớ trạng thái đang
  chạy giữa các lần mở app) thay vì phải tự bấm lại mỗi lần, có thể thêm
  tuỳ chọn lưu `_event_active_indexes` vào settings và tự `start_event_action()`
  lại ở cuối `__init__` - hiện đang CỐ Ý không làm vậy để tránh tự ý chạy
  nền ngoài ý muốn người dùng.
- Cân nhắc thêm ngày hết hạn sự kiện (vd nhập "hết hạn 30/09") để tự động
  Dừng khi qua ngày đó, thay vì người dùng phải tự nhớ bấm "⏹ Dừng Sự
  Kiện" khi sự kiện trong game kết thúc - CHƯA làm ở đợt này vì người dùng
  chưa yêu cầu rõ, có thể hỏi lại nếu cần.

---

## Current Task (2026-09-26, đợt 14)

Yêu cầu người dùng: (1) thêm tuỳ chọn nhập biến TRƯỚC KHI CHẠY (vd số lượng
mua Shop) thay vì phải sửa cứng trong kịch bản; (2) thêm "ô lặp theo thời
gian" (chạy 1 hành động lặp đi lặp lại tới khi hết thời gian đã đặt).

### Đã làm (đợt 14)

- (2) **Lặp theo thời gian**: tính năng này ĐÃ CÓ SẴN trong code từ trước
  (`repeat_mode="time"` + `repeat_ms`, xem `_get_repeat_ms()` và vòng lặp
  action trong `logic_engine.py`, áp dụng cho MỌI bước kể cả `group_start`)
  - chỉ cần double-click "🔁 Sửa Lặp" trên 1 bước rồi gõ `30s`/`2p`/`500ms`
    thay vì số lần (xem `_parse_repeat_input`/`_format_repeat_display` trong
    `gui_manual_steps.py`). Không cần sửa gì thêm cho mục này.
- (1) **Biến Nhập Trước Khi Chạy** (action mới `input_var`):
  - `logic_engine.py`: xử lý `input_var` - nếu biến đã có sẵn trong
    `self.variables` (do Dashboard hỏi trước) thì giữ nguyên, chưa có thì
    dùng `default`.
  - `gui_dialogs.py`: thêm `InputVarDialog` (tên biến, câu hỏi hiển thị,
    kiểu dữ liệu int/float/text, giá trị mặc định).
  - `gui_manual_steps.py`/`gui_ui_build.py`/`gui_step_edit.py`: thêm nút
    "🧩 Biến Nhập Trước Khi Chạy" (Macro Studio) để thêm/sửa bước này, cùng
    menu chuột phải tương ứng.
  - `gui_steplist_ops.py`: hiển thị bước này trong cây danh sách bước.
  - `dashboard_misc.py`: thêm `_scan_input_vars_for_entries()` (quét PHẲNG
    file .json của các Hoạt Động sắp chạy để tìm bước `input_var`) và
    `_prompt_input_vars_for_entries()` (hộp thoại GỘP hỏi tất cả biến 1 lần,
    trả về `{}` nếu không có biến nào, `None` nếu bấm Hủy).
  - `dashboard_run.py`: `_start_run`/`_worker_run_emulator` nhận thêm tham
    số `preset_vars` (mặc định `None`, không phá vỡ chỗ gọi cũ); nối vào
    `_exec_entry(..., preset_vars=preset_vars, ...)`. `run_selected_tasks()`
    gọi `_prompt_input_vars_for_entries` trước khi chạy (hủy chạy nếu bấm
    Hủy) - CHỈ áp dụng nhánh KHÔNG Xoay Vòng Tài Khoản (Xoay Vòng không có
    người túc trực nên cứ để dùng giá trị mặc định).
  - `dashboard_tasks.py`: cả 2 nút chạy nhanh 1 Hoạt Động ("⚡ Nút Chức Năng
    Nhanh" và "Chọn Hành Động Để Chạy") cũng hỏi biến trước khi chạy.
  - `dashboard_schedule.py::_run_queued_manual_job`: giữ nguyên `preset_vars`
    đã hỏi khi job "manual_run" phải XẾP HÀNG CHỜ (giả lập đang bận) rồi mới
    chạy lại lúc giả lập rảnh.

### Đã làm thêm - Biến dùng cho SỐ LẦN/THỜI GIAN LẶP (đợt 14b, cùng ngày)

Người dùng hỏi: biến có điền được vào ô "số lần lặp"/"thời gian lặp" không -
TRƯỚC ĐÓ chưa được ("repeat"/"repeat_ms"/"repeat_seconds" luôn đọc như số cố
định qua `int()`/`float()` trực tiếp). Đã bổ sung để dùng được:

- `logic_engine.py`: thêm `_resolve_step_number(raw, default)` - đọc 1 giá
  trị số CÓ THỂ là biểu thức chứa biến `{ten_bien}` (dùng lại
  `_interpolate_vars`), hỗ trợ thêm 1 dấu `*` đơn giản (KHÔNG dùng eval())
  vd `{so_phut}*60000` để lặp theo phút. `_get_repeat_ms` đổi từ hàm rời
  thành METHOD của `LogicEngine` (dùng `self._resolve_step_number`) - đã sửa
  cả 2 chỗ gọi (`group_start` lặp theo Nhóm, và vòng lặp repeat của từng
  bước). Chỗ đọc `repeat` (số lần) ở cả bước thường và `group_start` cũng
  đổi qua `_resolve_step_number`.
- `gui_manual_steps.py`: `_parse_repeat_input` nhận thêm cú pháp gõ trực
  tiếp `{ten_bien}` (số lần), `{ten_bien}s`/`{ten_bien}p`/`{ten_bien}ms`
  (thời gian) ở hộp thoại "🔁 Sửa Lặp" - giữ NGUYÊN dạng chuỗi trong JSON,
  không ép về số ngay lúc soạn. `_format_repeat_display` hiện lại đúng
  chuỗi biểu thức nếu có, không còn crash khi giá trị là chuỗi.
- Đã tự viết script test độc lập (mock LogicEngine + test parse) xác nhận:
  số cố định cũ (`30s`, `5`...) vẫn hoạt động y hệt trước; cú pháp biến mới
  (`{so_luong}`, `{so_phut}p`...) parse/resolve đúng; biến chưa tồn tại thì
  fallback về default + log lỗi thay vì crash.

### Chưa làm / giới hạn phạm vi (đợt 14)

- KHÔNG hỏi biến ở: Xoay Vòng Tài Khoản, Hẹn Giờ Tự Động, "📦 Nhóm Hành Động"
  (`_start_run_group`), "🏁 Hành Động Cuối" (`_run_post_run_steps`) - các luồng
  này chạy không người túc trực nên cứ để `input_var` tự dùng `default` (đúng
  như thiết kế, xem comment trong `logic_engine.py`). Muốn mở rộng thêm thì
  làm tương tự `_prompt_input_vars_for_entries` ở các điểm gọi tương ứng.
- Chỉ quét `input_var` ở CẤP FILE CHÍNH của Hoạt Động, không đệ quy vào Nhóm
  Ngoài (`action="group"`, `group_file=...`).
- Chưa test trên Windows/LDPlayer thật (chỉ compile-check bằng `py_compile`
  trên Linux, không có Tkinter display để chạy GUI thật).

## Current Task (2026-09-24, đợt 13)

Yêu cầu người dùng: (1) bước hệ thống "Đăng Xuất"/"Đăng Nhập" (trong "🏁 Hành
Động Cuối" hoặc Hẹn Giờ) phải chạy `auto_login` ngay trước bước đó - trước đây
xếp "Bật giả lập" rồi "Đăng Xuất" liền nhau thì Đăng Xuất chạy khi chưa vào game
nên hỏng; (2) mỗi khi giả lập được KHỞI ĐỘNG (ở bất kỳ đâu, kể cả tắt rồi bật lại
giữa chuỗi bước) phải chờ boot xong hẳn (+ tuỳ chọn thời gian chờ) rồi chạy
`auto_login`; bình thường vẫn chạy `auto_login` trước khi chạy thao tác.

### Đã làm (đợt 13)

- `dashboard_run.py`: thêm `_get_boot_wait_seconds`, `_wait_after_boot_for_autologin`,
  `_autologin_after_boot`, `_autologin_before_step`. `_exec_entry` xoá cờ
  `_prev_sys_loai[emulator.index]` (bước liền trước là Đăng Xuất). `_worker_run_emulator`:
  vừa tự bật -> chờ boot-wait rồi vòng lặp sẵn có chạy auto_login.
- `dashboard_schedule.py` `_exec_system_action`: `dang_xuat` chạy auto_login trước;
  `dang_nhap` chạy auto_login trước, TRỪ khi ngay sau 1 bước Đăng Xuất (tránh vào lại
  game bằng TK cũ); `bat_gia_lap` dùng `find_by_index` mới, nếu THẬT SỰ vừa khởi động
  (`ensure_running` trả True) -> chờ boot-wait + auto_login, cập nhật hwnd/serial;
  `tat_gia_lap` chờ tắt hẳn (`wait_until_stopped`, tối đa 30s) để "tắt rồi bật" không
  bị coi là đã bật sẵn. `_worker_run_schedule`: vừa tự bật -> chờ boot-wait.
- `dashboard_emulators.py`: nút Bật giả lập chờ boot-wait trước Tự Login.
- `dashboard_accounts.py`: Xoay Vòng + Log Nhanh chờ boot-wait khi vừa tự bật.
- `emulator_manager.py`: thêm `wait_until_stopped()`.
- `dashboard_ui.py` + `dashboard.py`: ô "Chờ boot (s)" cạnh "Tự Login", lưu
  `boot_wait_seconds` (mặc định 10, 0-600) trong dashboard_settings.json.

### Lưu ý (đợt 13)

- Chỉ chờ boot-wait khi "Tự Login" đang bật.
- Chưa test trên Windows/LDPlayer thật (chỉ test giả lập bằng mock trên Linux).
- WindowFinder (chỉ dùng cho popup trong game) không tự gắn lại hwnd mới sau khi tắt-bật.

## Current Task (2026-09-21, đợt 12)

Yêu cầu người dùng: khi tắt Dashboard rồi bật lại, nó tự chạy bù các lịch hẹn
giờ đã bỏ lỡ. Thêm BẢNG liệt kê các lịch đã bỏ lỡ + tuỳ chọn chạy hay không
(nhiều lịch thì tick chọn lịch nào chạy, vẫn theo thứ tự); nếu chọn không chạy
thì đặt hết thành "vừa chạy xong".

### Đã làm (đợt 12)

- `scheduler.py`: thêm `last_due_time()` (mốc lưới giờ gần nhất đã qua),
  `next_due_time()` (mốc kế tiếp, chỉ để ghi log) và `missed_count()` (đã lỡ
  bao nhiêu mốc kể từ `lan_chay_luc`). KHÔNG đổi `is_due()`/`mark_triggered()`.
- `dashboard_missed.py` (FILE MỚI): `MissedSchedulesDialog` - bảng tối màu, mỗi
  dòng 1 lịch bị lỡ (tick chạy, tên, mốc bị lỡ + "cách đây", Hoạt Động theo thứ
  tự chạy, giả lập gán). Tick sẵn TẤT CẢ (giữ hành vi cũ nếu chỉ bấm Chạy).
  Nút: Tick/Bỏ tick tất cả, "Không chạy gì (coi như vừa chạy xong)", "Chạy N lịch
  đã tick". Nút X và ESC = "Không chạy". Chỉ lo giao diện, trả `result` (list
  chỉ số dòng tick theo thứ tự bảng / [] / None nếu cửa sổ bị huỷ khi app tắt).
- `dashboard.py`: thêm `self._app_start_time` (mốc mở app) và
  `self._missed_startup_checked` (+ `from datetime import datetime`).
- `dashboard_schedule.py`: `_check_schedules` - Ở LẦN KIỂM TRA ĐẦU TIÊN sau khi
  mở app, lịch đến hạn mà `last_due_time` < lúc mở app = "bỏ lỡ" -> KHÔNG tự
  chạy nữa mà đưa vào `_handle_missed_schedules`; lịch vừa tới giờ khi app đang
  mở (và mọi lần kiểm tra sau) chạy y như cũ. `_handle_missed_schedules`: sắp
  theo mốc lỡ (sớm chạy trước, bằng nhau theo thứ tự file), mở bảng chờ chọn,
  rồi `mark_triggered` cho TẤT CẢ lịch trong bảng + lưu TRƯỚC khi chạy, sau đó
  `_trigger_schedule` lần lượt các lịch được tick (giả lập bận vẫn tự xếp hàng
  chờ như mọi lượt lịch). Lịch không tick chỉ ghi log + đặt "vừa chạy xong".
  Bảng lỗi không mở được -> chạy bù TẤT CẢ như cũ; cửa sổ bị đóng do app tắt ->
  không đánh dấu gì (lần mở sau hỏi lại).
- `dashboard_theme.py` HELP_TEXT: thêm mục 7f giải thích bảng lịch bỏ lỡ.

### Kiểm tra (đợt 12)

- Dựng DashboardApp thật dưới Xvfb (stub win32*): tick 1 phần (chỉ lịch được tick
  chạy, đúng thứ tự, lịch bỏ tick được `lan_chay_luc` mới và không còn `is_due`);
  chạy tất cả; "Không chạy gì"; ESC; kiểm tra lần 2 không chạy/hỏi lại; lịch
  vừa tới giờ khi app mở (sau `_app_start_time`) vẫn tự chạy không qua bảng;
  không có lịch bỏ lỡ -> không mở bảng; bảng lỗi -> chạy bù tất cả; huỷ không
  chọn -> giữ nguyên. Bảng 8 dòng: cuộn, wrap, nút Chạy khoá khi 0 tick.

### Lưu ý / hạn chế

- Bảng chờ người dùng bấm: máy chạy không người trông (tự bật khi khởi động)
  sẽ KHÔNG tự chạy bù cho tới khi có người chọn (trước đây tự chạy hết). Muốn
  có thể thêm đếm ngược tự chạy sau N giây.
- Chỉ áp cho lịch bỏ lỡ LÚC MỞ APP; lịch trễ do máy ngủ/treo khi app vẫn mở vẫn
  tự chạy bù như cũ.
- Lịch lặp lại lỡ nhiều mốc vẫn chỉ chạy bù 1 lượt (như cũ) - bảng chỉ hiện số mốc lỡ.
- Chưa test trên Windows thật (chỉ Linux + Xvfb).

## Current Task (2026-09-21, đợt 11)

Yêu cầu người dùng: `dong_goi_dong_bo.py` thêm TUỲ CHỌN ĐỒNG BỘ GÌ (vd chỉ cần
đồng bộ Hoạt Động + Kịch bản, không cần đồng bộ Giờ Hẹn và Tài khoản).

### Đã làm (đợt 11)

- `dong_goi_dong_bo.py`: chia dữ liệu thành 7 NHÓM chọn được (`NHOM_DONG_BO`):
  `kich_ban` (tasks/*.json), `hoat_dong` (task_registry.json), `anh_mau`
  (templates/), `nhom_du_lieu` (data_groups.json), `tai_khoan` (accounts +
  account_groups + quick_login_groups), `lich_hen_gio` (schedules.json),
  `cai_dat_dashboard` (dashboard_settings.json). Map file: `DATA_FILES_BY_NHOM`.
- Chạy không tham số -> hộp thoại Tkinter (`HopThoaiChon`) tick chọn + 3 nút
  chọn nhanh (`PRESETS`: `day_du`, `hoat_dong_kich_ban`, `chi_kich_ban`). Không
  mở được Tkinter/không có màn hình -> tự chuyển sang menu chữ
  (`_hoi_chon_console`). Dòng lệnh không hỏi: `--chon a,b,c`, `--preset x`,
  `--console`, `--liet-ke`.
- `build_package(chon=None)`: `chon=None` = ĐÚNG hành vi cũ (`NHOM_MAC_DINH`).
  Giữ nguyên tên `PROJECT_ROOT/TASKS_DIR/TEMPLATES_DIR/DATA_DIR/OUTPUT_DIR/
  DATA_FILES_TO_INCLUDE/INCLUDE_DASHBOARD_SETTINGS/IMAGE_EXTS/SKIP_*/
  _iter_files/_build_readme` (`_build_readme` thêm 2 tham số cuối tuỳ chọn).
- Gói chọn một phần đặt tên `dong_bo_mot_phan_<ngày_giờ>.zip` (gói đầy đủ vẫn
  `dong_bo_<ngày_giờ>.zip`). README trong gói liệt kê nhóm đã/không đồng bộ.
- `_canh_bao_chon()` nhắc khi chọn tổ hợp dễ sai (Tuỳ chỉnh Hoạt Động không kèm
  Kịch bản; Kịch bản không kèm Ảnh mẫu; có Cài đặt Dashboard).

### Kiểm tra (đợt 11)

- Preset `day_du` cho danh sách file trong .zip GIỐNG HỆT bản cũ (so sánh trên
  dự án giả có .bak/__pycache__/file lạ/window_geometry/run_state).
- Từng preset và `--chon` tuỳ ý cho đúng file; nhóm sai/rỗng báo lỗi, exit 1.
- Hộp thoại dựng thật dưới Xvfb: preset, tick tay, bỏ hết -> cảnh báo không
  đóng, Huỷ -> None. Menu chữ và fallback khi không có DISPLAY chạy đúng.

### Lưu ý

- `data_groups.json` (Nhóm Dữ Liệu, bước "Lấy Dữ Liệu (Nhóm)") TRƯỚC ĐÂY chưa
  từng được đóng gói; nay có nhóm riêng nhưng để KHÔNG tick sẵn (giữ nguyên
  hành vi gói đầy đủ cũ). Kịch bản dùng bước đó nên tick kèm.
- Chưa test trên Windows thật (chỉ Linux + Xvfb).

## Current Task (2026-09-20, đợt 10)

Yêu cầu người dùng: thêm TUỲ CHỌN KIỂU QUÉT ẢNH ở MỌI chỗ tìm ảnh (kể cả 🧪 Test
Quét Ảnh), mỗi ảnh/bước chọn được 1 kiểu phù hợp, MẶC ĐỊNH vẫn là `_to_gray`
như cũ. Nguyên nhân gốc: `TM_CCOEFF_NORMED` trên ảnh xám bỏ qua độ sáng/tương
phản nên 2 ảnh cùng hình chỉ khác sáng/màu vẫn ra ~0.998 (log `.2f` làm tròn
thành "1.00").

### Đã làm (đợt 10)

- `adb_helper.py`: thêm `DEFAULT_MATCH_MODE`, `MATCH_MODES` (5 kiểu: `gray`
  mặc định = cách cũ, `color`, `gray_sqdiff`, `color_sqdiff`, `edge`),
  `normalize_match_mode`, `match_mode_label/short/from_label`,
  `_prep_for_mode`, `_match_map` (module-level). Điểm LUÔN "càng cao càng
  khớp" 0..1 (kiểu SQDIFF đảo thành 1 - sai_khác). `find_image_on_screen`,
  `find_any_image_on_screen`, `find_all_images_on_screen`,
  `find_all_matches_on_screen` thêm tham số CUỐI `mode=` (và `modes=` dict
  tên_ảnh->kiểu cho hàm nhiều ảnh) - KHÔNG đổi tên/thứ tự tham số cũ. Thêm
  `find_image_all_modes()` (1 lần chụp, điểm của mọi kiểu - cho Test Quét Ảnh).
- Dữ liệu bước: `step["match_mode"]` (str) + `step["template_modes"]`
  ({tên_file: kiểu}, chỉ bước nhiều ảnh). KHÔNG có field = "gray" => kịch bản
  cũ chạy y hệt. Chọn lại mặc định thì XOÁ key cho file JSON gọn.
- `logic_engine.py`: `_poll_single_template`/`_poll_any_template` thêm tham số
  cuối `mode`/`modes` (mặc định None); `check_condition` (if_image), `wait_image`,
  `wait_vanish`, `multi_image` (cả click_all) đều đọc và truyền kiểu quét.
- GUI: `gui_dialogs.MatchModeDialog` (kiểu chung + kiểu riêng từng ảnh);
  `gui_step_edit` nhánh `_edit_step_field(..., "match_mode")`, `_panel_match_mode`,
  và `_insert_step` áp kiểu đang chọn ở panel cho bước ảnh MỚI;
  `gui_ui_build` menu chuột phải "🧠 Sửa Kiểu Quét Ảnh" (kể cả wait_vanish),
  dòng riêng "🧠 Kiểu quét ảnh" dưới khung hàng loạt (hàng trên đã kín 1440px),
  cột Độ khớp rộng 100 và hiện nhãn kiểu khi khác mặc định (`*` = có ảnh dùng
  kiểu riêng); `gui_steplist_ops` áp hàng loạt ("Giữ nguyên" KHÔNG đụng kiểu
  đã đặt); `gui_image_test` thêm ô Kiểu quét + tick "So sánh điểm của MỌI kiểu",
  điểm log đổi `.2f` -> `.3f`.

### Kiểm tra (đợt 10)

- Kiểu mặc định so với bản cũ: 25 trial ngẫu nhiên x 8 phép gọi (4 hàm find_*,
  có/không region, mode=None/lạ) cho kết quả GIỐNG HỆT (repr bằng nhau).
- Ảnh thật icon_78x86_73490/73510 (cùng hình, khác sáng): gray 0.998, color
  0.993 (nhận nhầm) - gray_sqdiff 0.764, color_sqdiff 0.704, edge 0.488 (phân biệt).
- E2E qua LogicEngine (màn hình giả): wait_image/if_image/multi_image click_all/
  wait_vanish đều dùng đúng kiểu; click_all gray = 4 click (nhận nhầm), color_sqdiff = 3.
- GUI dựng thật dưới Xvfb: dialog, menu, cột conf, áp hàng loạt, cửa sổ Test.

### Lưu ý / hạn chế

- SQDIFF chuẩn hoá có thể vẫn cho điểm cao khi ảnh mẫu và nền cùng rất sáng;
  `edge` cần hạ Độ khớp (~0.6-0.75). Nên dùng 🧪 Test + "So sánh mọi kiểu" để chọn.
- Áp hàng loạt với kiểu cụ thể sẽ xoá `template_modes` của các bước nhiều ảnh.

## Current Task (2026-09-15, đợt 9)

Yêu cầu người dùng: "file dashboard đang dài quá, chia nhỏ ra để dễ chỉnh
sửa và quản lý" (dashboard.py đã tới 3020 dòng, 1 class DashboardApp với
~90 phương thức).

### Đã làm (đợt 9)

- CHỈ tổ chức lại code, KHÔNG đổi bất kỳ hành vi/logic nào (đã kiểm tra kỹ
  - xem bên dưới). Tách `dashboard.py` (3020 dòng) thành 12 file nhỏ hơn,
  dùng mô hình MIXIN (nhiều class kế thừa cùng lúc) để mọi phương thức vẫn
  thuộc về ĐÚNG 1 class/instance `DashboardApp` như trước - chỉ khác là
  ĐỊNH NGHĨA rải ở nhiều file:
    - `dashboard_theme.py`      - bảng màu COL_* + HELP_TEXT
    - `dashboard_widgets.py`    - RoundedButton/FlowBar/DarkCheck/
      CategorySection + `_set_dpi_awareness`/`_bind_esc_close`
    - `dashboard_ui.py`         - `UIBuildMixin` (dựng khung giao diện)
    - `dashboard_emulators.py`  - `EmulatorMixin` (quét/bật/tắt giả lập,
      Bảng Giả Lập, Chụp Thử)
    - `dashboard_tasks.py`      - `TaskMixin` (danh mục Hoạt Động, nút
      chức năng nhanh, Chọn Hành Động Để Chạy)
    - `dashboard_run.py`        - `RunMixin` (CHẠY tay/hàng chờ/tạm dừng/
      `_exec_entry`/2 tuỳ chọn hậu kỳ)
    - `dashboard_accounts.py`   - `AccountsMixin` (Xoay Vòng Tài Khoản,
      Quản Lý Tài Khoản)
    - `dashboard_schedule.py`   - `ScheduleMixin` (Hẹn Giờ Tự Động, Gán
      GL/TK)
    - `dashboard_dialogs.py`    - `DialogsMixin` (popup multi-select dùng
      chung giữa Task/Run/Schedule)
    - `dashboard_progress.py`   - `ProgressMixin` (tiến độ + Lỗi/Chưa
      Xong)
    - `dashboard_misc.py`       - `MiscMixin` (popup trong-game, Hướng
      Dẫn, Cài Đặt Shop, Reset Bộ Nhớ Task)
    - `dashboard_log.py`        - `LogMixin` (Nhật Ký)
  `dashboard.py` giờ chỉ còn ~185 dòng: docstring giải thích cách tổ chức
  mới, imports, `SETTINGS_PATH`, và `class DashboardApp(UIBuildMixin,
  EmulatorMixin, TaskMixin, RunMixin, AccountsMixin, ScheduleMixin,
  DialogsMixin, ProgressMixin, MiscMixin, LogMixin)` chứa `__init__` +
  `_load_settings`/`_save_settings`/`_on_close` + khối `if __name__`.
- QUY TRÌNH KIỂM TRA KHÔNG MẤT/ĐỔI CODE (làm bằng script, không gõ tay
  từng dòng để tránh sai sót khi di chuyển ~2550 dòng):
  1. Dò toàn bộ ranh giới `def` bằng `grep -n` để xác định chính xác từng
     phương thức bắt đầu ở dòng nào.
  2. Cắt file gốc thành các đoạn theo đúng ranh giới đó (script Python),
     kiểm chứng bằng cách cộng dồn số dòng của mọi đoạn = đúng số dòng gốc
     và mỗi dòng gốc (469-3014, toàn bộ thân class) xuất hiện ĐÚNG 1 LẦN
     duy nhất trong tổng các đoạn (không trùng, không thiếu).
  3. Đếm tên từng `def` ở gốc vs. tổng các file mới - khớp 100/100 (kể cả
     các `__init__` trùng tên của nhiều class khác nhau).
  4. So sánh nội dung ở mức "mỗi dòng code sau khi bỏ dòng trắng" giữa bản
     gốc và tổng các file mới - phần khác biệt DUY NHẤT là docstring đầu
     file, các dòng import được viết lại (gộp/tách `from tkinter import
     ...`), các dòng comment phân cách, và khai báo `class DashboardApp:`
     đổi thành `class DashboardApp(...Mixin...):` - không có dòng logic
     nào bị mất/đổi.
  5. `ast.parse` + `py_compile` toàn bộ 13 file - không lỗi cú pháp.
  6. Kiểm tra tĩnh (tự viết bằng `ast`) mọi tên được dùng (Name-Load) ở
     từng file đều được import/định nghĩa/là tham số hàm - phát hiện đủ
     import còn thiếu (vd `ADBHelper`, `WindowFinder`, `LogicEngine`,
     `datetime`, `run_state`, `scheduler`...) và đã thêm đủ vào từng file
     theo đúng nhu cầu thực tế của file đó (không import thừa tràn lan).
  7. Riêng bảng màu COL_*/HELP_TEXT: dùng `from dashboard_theme import *`
     ở các file cần nhiều màu (đây là theme module nội bộ, star-import ở
     đây chấp nhận được) - đã đối chiếu mọi `COL_*`/`HELP_TEXT` được dùng
     ở bất kỳ file nào đều có định nghĩa trong `dashboard_theme.py`.
- CHƯA thể `import` thật với `tkinter` để chạy GUI thử (môi trường code
  hiện tại không có `tkinter`/Windows/LDPlayer) - đã kiểm tra tĩnh kỹ như
  trên nhưng người dùng NÊN tự mở thử `python dashboard.py` trên máy thật
  trước khi dùng để chạy các tác vụ quan trọng, phòng trường hợp hiếm gặp
  ngoài phạm vi kiểm tra tĩnh (vd lỗi thứ tự khởi tạo MRO - dù đã xem qua
  và không thấy phương thức nào bị gọi đè lẫn nhau giữa các Mixin).

### Cần người dùng tự kiểm tra trên máy thật

- Mở `python dashboard.py`, xác nhận giao diện hiện lên y hệt trước đây
  (không thiếu nút/khung nào), thử qua các tính năng chính 1 lượt: CHẠY
  tay, Xoay Vòng Tài Khoản, Hẹn Giờ, Bảng Giả Lập, Hướng Dẫn, Nhật Ký.
- Nếu về sau cần SỬA 1 tính năng cụ thể, chỉ cần mở đúng file
  `dashboard_xxx.py` tương ứng (xem bảng trong docstring đầu
  `dashboard.py`) - không cần mở lại `dashboard.py` gốc nữa.

---

## Current Task (2026-09-14, đợt 8)

Theo yêu cầu người dùng (4 ý):
1. "Chạy ngay" (chạy tay/Chạy Ngay/Xoay Vòng Tài Khoản) cũng phải XẾP HÀNG
   CHỜ khi giả lập bận, giống lịch hẹn giờ (đợt 7 mới chỉ làm cho lịch hẹn
   giờ, chưa áp dụng cho các lượt CHẠY do người dùng bấm tay).
2. Danh sách lịch trong '⏰ Hẹn Giờ' sắp xếp theo THỜI GIAN CHẠY (giờ hẹn).
3. Nút 'Tự Login' (Hoạt Động 'auto_login') phải là 1 hành động RIÊNG (khác
   'account_login') để đưa giả lập vào game (script tự kiểm tra đã vào
   game chưa) - CHỈ SAU KHI thành công mới bắt đầu chạy kịch bản đã chọn
   (trước đây chạy nối tiếp vô điều kiện, không gate theo kết quả).
4. Thêm 2 tuỳ chọn HẬU KỲ: (a) tự TẮT GIẢ LẬP sau khi chạy xong, (b) tự
   ĐĂNG NHẬP vào 1 TÀI KHOẢN CHỈ ĐỊNH sau khi chạy xong.

### Đã làm (đợt 8)

- `dashboard.py`:
  - Đổi tên `self._emulator_schedule_queue` -> `self._emulator_job_queue`
    (dict `{emulator_index: [job, ...]}`), mỗi job có khoá `"kind"`:
    `"schedule"` (như đợt 7), `"manual_run"` (CHẠY tay/Chạy Ngay 1 tác vụ/
    Tự Login), `"manual_accounts"` (Xoay Vòng Tài Khoản).
  - Thêm `_split_busy_emulators()` (tách available/busy) và `_queue_job()`
    (đẩy 1 job vào hàng chờ + log rõ vị trí) dùng chung - thay thế hẳn
    `_filter_busy_emulators()` cũ (đã xoá, trước đây chỉ log cảnh báo rồi
    BỎ QUA giả lập bận).
  - `_start_run()`: giả lập bận -> `_queue_job(kind="manual_run")` thay vì
    bỏ qua; giả lập rảnh chạy như cũ.
  - `_start_run_with_accounts()` / `_launch_run_with_accounts()`: KHÔNG
    lọc bận trước khi mở popup gán Tài khoản nữa (vẫn cho gán Tài khoản
    cho MỌI giả lập đã tick kể cả đang bận) - tách available/busy SAU khi
    đã có `assignment`, giả lập bận -> `_queue_job(kind="manual_accounts")`
    kèm đúng `account_ids` đã gán cho giả lập đó.
  - `_trigger_schedule()`: đẩy job qua `_queue_job`/`_emulator_job_queue`
    chung (job `kind="schedule"`) thay vì hàng chờ riêng như đợt 7 - nhờ
    vậy "▶ Chạy Ngay" của 1 lịch (vốn gọi thẳng `_trigger_schedule`) TỰ
    ĐỘNG được xếp hàng chờ đúng như lịch tự động, không cần sửa thêm gì ở
    nút "▶ Chạy Ngay".
  - `_after_emulator_freed()`: đọc `kind` của job đầu hàng để dispatch đúng
    chỗ - `"schedule"` -> `_start_schedule_worker()` (như cũ); `"manual_run"`
    -> `_run_queued_manual_job()` (mới); `"manual_accounts"` ->
    `_run_queued_manual_accounts_job()` (mới). 2 hàm mới lấy lại
    `EmulatorInfo` MỚI NHẤT qua `emu_manager.find_by_index()` (phòng
    trường hợp giả lập vừa khởi động lại đổi hwnd/serial), rồi tăng
    `self.active_threads` + `task_progress[...]["total"]` THEO KIỂU CỘNG
    DỒN (không reset) qua `_begin_queue_replay_session()` - tránh phá vỡ
    đếm luồng/tiến độ của các giả lập khác đang chạy song song.
  - `scheduler.py`: thêm `sort_key(entry)` (khoá sắp xếp theo `gio_hen`
    tăng dần trong ngày). `_open_schedule_manager()` giờ hiển thị danh
    sách lịch theo `sorted(self.schedules, key=scheduler.sort_key)` thay
    vì đúng thứ tự lưu trong file - KHÔNG đổi thứ tự lưu trong
    `schedules.json`, chỉ đổi thứ tự HIỂN THỊ.
  - `_worker_run_emulator()` (lượt CHẠY tay thường, không xoay vòng): viết
    lại để dùng `_exec_entry()` thay vì code lặp riêng (giảm trùng lặp,
    đồng bộ với 2 worker kia). Nếu có `login_entry` ('Tự Login'): chạy
    TRƯỚC, lấy kết quả `ok_login` - THẤT BẠI (không vào được game) thì BỎ
    QUA hẳn các tác vụ đã chọn trên giả lập đó (log lỗi rõ ràng), KHÔNG
    còn chạy tiếp vô điều kiện như trước. Không gate trong trường hợp bấm
    DỪNG giữa chừng (kiểm tra `self.stop_flag` riêng để không log nhầm
    "thất bại" khi thực ra là do người dùng dừng).
  - Thêm `_apply_post_run_options(engine, emulator)`: áp dụng 2 tuỳ chọn
    HẬU KỲ mới sau khi 1 giả lập chạy xong hết việc của lượt hiện tại,
    dùng chung cho cả 3 worker (`_worker_run_emulator`,
    `_worker_run_emulator_with_accounts`, `_worker_run_schedule`) - BỎ
    QUA nếu `self.stop_flag` (đang dừng dở dang). Nếu bật CẢ 2 tuỳ chọn,
    ưu tiên TẮT GIẢ LẬP (log cảnh báo, bỏ qua đăng nhập).
  - Thêm `self.shutdown_after_var` (checkbox "🔌 Tắt Giả Lập Sau Khi Chạy
    Xong") và `self.post_login_after_var` (checkbox "🔑 Đăng Nhập TK Chỉ
    Định Sau Khi Chạy Xong") ở dòng `actions_bar2` mới (bên dưới dòng nút
    cũ, tránh chật). Thêm `_pick_post_login_account()` (popup chọn ĐÚNG 1
    Tài khoản, khác popup multi-select cũ) + `_get_post_run_account()` +
    `_post_login_account_label_text()`. Lưu `shutdown_after`,
    `post_login_after`, `post_login_account_id` vào `dashboard_settings.json`
    qua `_save_settings()` (đã có sẵn cơ chế persist từ trước) - tự nạp
    lại đúng lựa chọn cũ mỗi khi mở lại app.
  - `HELP_TEXT`: thêm mục 8 (Tự Login là hành động riêng, có gate theo kết
    quả), mục 9 (Chạy tay/Chạy Ngay cũng xếp hàng chờ), mục 10 (2 tuỳ chọn
    hậu kỳ mới).
- Đã `py_compile` + `ast.parse` cả `dashboard.py` + `scheduler.py` - không
  lỗi cú pháp. CHƯA test thật trên Windows/LDPlayer (môi trường code hiện
  tại không có Windows/LDPlayer).

### Cần người dùng tự kiểm tra trên máy thật

- Cho 2 giả lập CÙNG chạy 1 lượt tay dài, trong lúc đó bấm CHẠY thêm cho
  1 trong 2 giả lập đó (hoặc bấm "▶ Chạy Ngay" 1 lịch gán đúng giả lập
  đó) - xác nhận lượt mới XẾP HÀNG CHỜ (có log rõ) thay vì bị bỏ qua, và
  tự chạy tiếp đúng lúc giả lập đó rảnh, KHÔNG làm rối tiến độ (%) của
  giả lập kia đang chạy song song.
- Test 'Tự Login' với 1 `tasks/auto_login.json` cố tình cho THẤT BẠI (vd
  chờ 1 ảnh không tồn tại) - xác nhận các tác vụ đã tick trên giả lập đó
  bị BỎ QUA hẳn (không chạy nhầm khi màn hình chưa đúng), có log lỗi rõ.
  Sau đó test lại với `auto_login.json` chạy THÀNH CÔNG - xác nhận các
  tác vụ đã tick chạy bình thường như trước.
- Mở '⏰ Hẹn Giờ' với nhiều lịch có `gio_hen` khác nhau - xác nhận danh
  sách hiển thị đúng thứ tự giờ tăng dần.
- Bật '🔌 Tắt Giả Lập Sau Khi Chạy Xong', chạy xong 1 lượt - xác nhận giả
  lập tự tắt. Tắt tuỳ chọn đó, bật '🔑 Đăng Nhập TK Chỉ Định Sau Khi Chạy
  Xong', bấm '🎯 Chọn TK' chọn 1 tài khoản, chạy xong 1 lượt - xác nhận tự
  đăng nhập đúng tài khoản đã chọn (cần có sẵn Hoạt Động 'account_login').
  Bật cả 2 cùng lúc - xác nhận chỉ tắt giả lập, có log cảnh báo bỏ qua
  đăng nhập.
- Đóng/mở lại app - xác nhận 2 tuỳ chọn hậu kỳ + tài khoản đã chọn vẫn giữ
  nguyên (đọc từ `dashboard_settings.json`).

---

## Current Task (2026-09-13, đợt 7)

Báo lỗi: Hoạt Động A đang chạy dở trên 1 giả lập, tới giờ Hoạt Động B (1
lịch khác, hoặc cùng lịch tới kỳ lặp tiếp theo) cần chạy trên CÙNG giả lập
đó thì bị BỎ QUA LUÔN (chỉ ghi log cảnh báo rồi thôi) thay vì chờ A chạy
xong rồi chạy tiếp B.

### Đã làm (đợt 7)

- `dashboard.py`:
  - Thêm `self._emulator_schedule_queue` (dict `{emulator_index: [job, ...]}`)
    trong `__init__`.
  - `_trigger_schedule()`: khi giả lập đích đang có trong
    `_busy_emulator_indexes`, KHÔNG còn bỏ qua nữa - đẩy job (tên lịch +
    danh sách tài khoản + danh sách Hoạt Động) vào hàng chờ của đúng giả
    lập đó, log rõ "đã XẾP HÀNG CHỜ (vị trí N)".
  - Tách phần khởi chạy luồng ra hàm riêng `_start_schedule_worker(name,
    idx, accs, activities)` - dùng chung cho cả lượt chạy NGAY (giả lập
    đang rảnh) và lượt LẤY TỪ HÀNG CHỜ.
  - Thêm `_after_emulator_freed(emulator_index)`: gọi ngay khi 1 giả lập
    vừa hết bận (dù do chạy tay xong hay 1 lượt lịch chạy xong) - nếu hàng
    chờ của giả lập đó còn job, lấy job ĐẦU HÀNG ra chạy tiếp ngay lập tức
    (không cần đợi chu kỳ `_check_schedules()` 20s kế tiếp).
  - Gọi `_after_emulator_freed()` ở CẢ 2 nơi giải phóng "bận":
    `_on_emulator_thread_done()` (chạy tay/xoay vòng tài khoản xong) và
    `_on_schedule_thread_done()` (1 lượt lịch hẹn giờ xong).
  - Nút "▶ Chạy Ngay" (test thủ công 1 lịch) gọi thẳng `_trigger_schedule()`
    nên tự động thừa hưởng cơ chế hàng chờ này, không cần sửa riêng.
  - Cập nhật HELP_TEXT mục 7.e mô tả đúng hành vi mới (xếp hàng chờ thay vì
    bỏ qua).
  - **Lưu ý phạm vi sửa**: hàng chờ chỉ áp dụng cho LỊCH HẸN GIỜ khi gặp
    giả lập bận (dù bận do chạy tay hay do lịch khác). Nút CHẠY thủ công
    ('▶ CHẠY TẤT CẢ TÁC VỤ ĐANG CHỌN' / xoay vòng tài khoản) vẫn giữ hành
    vi CŨ (bỏ qua giả lập đang bận + cảnh báo, không tự xếp hàng) vì đó là
    hành động người dùng chủ động bấm ngay lúc đó, xếp hàng ngầm có thể gây
    hiểu nhầm "đã bấm mà không thấy chạy gì".
- Đã kiểm tra cú pháp (`py_compile`) - không lỗi. CHƯA test thật trên
  Windows/LDPlayer.

### Cần người dùng tự kiểm tra trên máy thật

- Đặt 2 lịch trên CÙNG 1 giả lập, giờ hẹn gần nhau (vd cách 2-3 phút, Hoạt
  Động A cố tình dài) - xác nhận lịch B bị "XẾP HÀNG CHỜ" (log), rồi tự
  chạy ngay khi A xong (không cần đợi tới chu kỳ 20s kế tiếp).
  Chờ nhiều Hoạt Động B, C cùng xếp hàng cho 1 giả lập - xác nhận chạy
  đúng thứ tự (FIFO) từng cái một, không chạy chồng lên nhau.
- Bấm DỪNG LẠI trong lúc có job đang nằm trong hàng chờ (chưa tới lượt
  chạy) - xác nhận job đó có bị bỏ dở giữa chừng đúng không, hay vẫn tự
  chạy sau đó (hiện tại: `_worker_run_schedule` tự kiểm tra `stop_flag`
  qua từng bước nên vẫn sẽ CHẠY nhưng dừng giữa chừng ngay khi
  `stop_flag` bật - nếu người dùng muốn hàng chờ cũng bị HUỶ HẲN khi bấm
  DỪNG thì cần báo lại để bổ sung).

---

## Current Task (2026-09-13, đợt 6)

Người dùng báo cáo 3 việc:
1. Hẹn Giờ đang THIẾU cách chọn thẳng Giả lập để chạy - lịch chỉ chạy được
   khi có gán Tài khoản (vì giả lập được suy ra từ `emulator_index` của
   tài khoản). Yêu cầu: nếu KHÔNG chọn Tài khoản nào thì chạy thẳng kịch
   bản trên giả lập đã chọn, không cần đổi tài khoản.
2. Thêm phân loại Nhóm tài khoản (vd "Clone", "Acc chính") để lọc/chọn
   nhanh.
3. Ở cửa sổ Hẹn Giờ, các nút (Hoạt Động/Tài khoản/Chạy Ngay/💾/🗑) nằm
   ngoài vùng nhìn thấy, phải kéo rộng cửa sổ mới thấy được.

### Đã làm (đợt 6)

- `scheduler.py`: KHÔNG đổi cấu trúc bắt buộc - lịch giờ có thêm field tuỳ
  chọn mới `may_ids` (list index giả lập chọn THẲNG cho lịch, độc lập với
  tài khoản). Không cần migrate vì field cũ dùng `.get(..., [])`.
- `dashboard.py`:
  - `_trigger_schedule`: tách 2 CHẾ ĐỘ rõ ràng - (a) CÓ `tai_khoan_ids`:
    xoay vòng như cũ (nhóm theo `emulator_index` của tài khoản); (b)
    KHÔNG có `tai_khoan_ids` nhưng CÓ `may_ids`: chạy thẳng trên đúng các
    giả lập đó, không đăng xuất/đăng nhập. Thiếu cả 2 -> log lỗi rõ ràng,
    bỏ qua lượt đó (trước đây bị "im lặng" nếu tài khoản rỗng vì vòng lặp
    for không chạy).
  - `_worker_run_schedule`: thêm nhánh `if not accounts:` chạy thẳng các
    Hoạt Động 1 lần trên giả lập (dùng đúng phiên đăng nhập sẵn có), y hệt
    kiểu fallback đã có sẵn ở `_worker_run_emulator_with_accounts`.
  - `_open_schedule_manager`: thêm nút chọn "🖥 GL (n)" (giả lập trực tiếp,
    dùng lại `_open_multi_select_dialog`), nhãn chế độ tự động (
    "→ xoay vòng tài khoản" / "→ chạy thẳng, không đổi tài khoản" /
    "→ chưa chọn..."). Sửa layout: mỗi dòng lịch tách thành 2 dòng con
    (line1: Bật/Tên/Giờ hẹn/Lặp lại/Chạy cuối; line2: 🎯 HĐ / 👤 TK / 🖥 GL
    + Chạy Ngay/💾/🗑) thay vì nhồi hết vào 1 dòng ngang - khắc phục lỗi
    phải kéo rộng cửa sổ mới thấy hết nút (line 2 tự đủ chỗ ở khổ cửa sổ
    bình thường, không phụ thuộc độ rộng cửa sổ). Cũng tăng kích thước cửa
    sổ mặc định lên 1150x620 (trước 1080x580) và thêm `minsize` để tránh
    thu quá nhỏ làm vỡ layout lần nữa.
  - `_open_multi_select_dialog`: thêm tham số tuỳ chọn `group_of` (dict
    item_id -> tên nhóm) - nếu có, hiện thêm hàng nút "chọn nhanh theo
    nhóm" phía trên danh sách checkbox (bấm 1 nút là tick hết các mục cùng
    nhóm). Dùng khi mở dialog chọn Tài khoản cho 1 lịch (group theo `nhom`
    của account_manager); không ảnh hưởng dialog chọn Hoạt Động (không
    truyền `group_of`).
  - `_open_account_manager`: thêm cột "Nhóm" (combobox gõ tự do, gợi ý sẵn
    "Acc chính"/"Clone" + các nhóm đã có), lưu vào field `nhom`. Thêm hàng
    "Lọc nhanh theo Nhóm" phía trên bảng - bấm 1 nút ẩn/hiện các dòng tài
    khoản theo đúng nhóm đó (ẩn bằng `pack_forget`, không xoá dữ liệu).
    Tăng kích thước cửa sổ mặc định lên 1060x560 (trước 920x520) + thêm
    `minsize` cho cùng lý do layout ở trên.
- `account_manager.py`: thêm field tài liệu hoá `"nhom"` (chuỗi tự do,
  mặc định rỗng, KHÔNG ảnh hưởng logic xoay vòng) vào docstring đầu file,
  và hàm tiện ích `list_groups(entries)`.
- Đã kiểm tra `py_compile` + `ast.parse` trên `dashboard.py`,
  `account_manager.py`, `scheduler.py` - không lỗi cú pháp. CHƯA test thật
  trên Windows/LDPlayer (môi trường code hiện tại không có Tkinter thật
  chạy giao diện lẫn LDPlayer) - cần người dùng tự mở app và xác nhận:
  1) 1 lịch không chọn Tài khoản, chỉ chọn Giả lập, chạy đúng giờ không
     đăng xuất/đăng nhập gì.
  2) Cột "Nhóm" gõ/lưu/tải lại đúng, nút lọc nhanh hoạt động, và nút
     "chọn nhanh theo nhóm" trong dialog chọn Tài khoản khi soạn lịch tick
     đúng các tài khoản cùng nhóm.
  3) Cửa sổ "Hẹn Giờ Tự Động" và "Quản Lý Tài Khoản" mở ra ở kích thước
     mặc định đã thấy đủ hết các nút mà không cần kéo giãn cửa sổ.

### Cần người dùng tự kiểm tra trên máy thật

- Test đầy đủ như 3 mục ở trên trên máy Windows thật với LDPlayer.
- Nếu màn hình nhỏ hơn 1150px chiều ngang, xác nhận cửa sổ Hẹn Giờ vẫn co
  giãn hợp lý nhờ `minsize` + layout 2 dòng (không còn phụ thuộc độ rộng
  cửa sổ như trước).

---

## Current Task (2026-09-13, đợt 5)

Người dùng báo cáo: lịch đang Bật, "▶ Chạy Ngay" chạy được, nhưng đến đúng
giờ hẹn thì Hoạt Động không tự chạy và KHÔNG có bất kỳ dòng log nào giải
thích. Kèm yêu cầu đổi ô "Lặp lại" từ số giờ thập phân sang định dạng hh:mm.

### Nguyên nhân (đợt 5)

`is_due()` (viết lại ở đợt 4) chỉ neo theo `gio_hen` (giờ hẹn) cho tới
TRƯỚC lần trigger đầu tiên. Ngay khi lịch trigger LẦN ĐẦU - kể cả chỉ do
bấm "▶ Chạy Ngay" để test - `lan_chay_luc` được ghi lại đúng giờ:phút bấm
nút đó, và mọi lần tính "đến giờ chưa" SAU ĐÓ chuyển hẳn sang công thức
`lan_chay_luc + interval_hours`, không còn dùng `gio_hen` nữa. Hậu quả:
bấm "Chạy Ngay" thử lúc 14:00 khiến lịch "hằng ngày lúc 07:00" âm thầm trôi
thành "hằng ngày lúc 14:00" mãi mãi - đúng 07:00 hôm sau `is_due()` trả về
False (chưa 24h kể từ 14:00 hôm trước) nên không chạy, không có gì để log
vì đơn giản là "chưa đến hạn" theo cách tính (sai) đó.

### Đã làm (đợt 5)

- `scheduler.py`:
  - Viết lại `is_due()`/`would_be_due_if_enabled()` theo **lưới giờ cố
    định** neo tại `gio_hen`, dùng mốc gốc cố định 2020-01-01 (không phụ
    thuộc ngày hôm nay hay lần trigger gần nhất) + bội số của
    `interval_hours` - nhờ vậy giờ hẹn hh:mm luôn được tôn trọng vĩnh viễn,
    kể cả sau khi bấm "▶ Chạy Ngay" test ở bất kỳ giờ nào. `lan_chay_luc`
    giờ CHỈ dùng để biết mốc lưới gần nhất đã xử lý hay chưa (chống trigger
    lặp lại nhiều lần cho cùng 1 mốc do Dashboard kiểm tra mỗi ~20s), không
    còn dùng để TÍNH mốc kế tiếp.
  - Thêm `hours_to_hhmm()` / `hhmm_to_hours()` để ô "Lặp lại" nhập/hiển thị
    theo định dạng hh:mm (vd `04:00` = mỗi 4 tiếng, `00:30` = mỗi 30 phút)
    thay vì số giờ thập phân (`4`, `0.5`) - `interval_hours` vẫn lưu nội bộ
    dạng giờ float như cũ (không vỡ `schedules.json` đã lưu). `describe()`
    cập nhật hiển thị theo hh:mm.
- `dashboard.py` (`_open_schedule_manager`): đổi nhãn cột "Lặp lại (giờ)"
  -> "Lặp lại (hh:mm)", ô nhập dùng `scheduler.hours_to_hhmm`/`hhmm_to_hours`
  để đọc/ghi, thông báo lỗi khi nhập sai định dạng cập nhật theo hh:mm.
- Đã viết test thủ công mô phỏng đúng kịch bản báo lỗi (Chạy Ngay lúc 14:00
  ngày 1, kiểm tra 07:00 ngày 2) - xác nhận `is_due()` mới trả về True đúng
  giờ hẹn, không còn bị trôi theo giờ Chạy Ngay. Đã `ast.parse` cả 2 file -
  không lỗi cú pháp. CHƯA test thật trên Windows/LDPlayer.

### Cần người dùng tự kiểm tra trên máy thật

- Mở lại app với `schedules.json` cũ - các lịch đã lưu trước đó (đợt 4) vẫn
  đọc được bình thường (không cần migrate gì thêm, chỉ đổi cách TÍNH đến
  hạn, không đổi định dạng file). Ô "Lặp lại" nay hiển thị hh:mm (vd lịch cũ
  `interval_hours: 24` sẽ hiện `24:00`) - bấm 💾 lại 1 lần để chắc chắn.
- Bấm "▶ Chạy Ngay" thử ở 1 giờ bất kỳ khác xa `gio_hen`, sau đó xác nhận
  lịch VẪN tự chạy đúng vào đúng `gio_hen` đã đặt ở lần kế tiếp (không bị
  trôi theo giờ vừa bấm Chạy Ngay như trước).
- Nhập thử ô "Lặp lại" sai định dạng (vd `4` thay vì `04:00`) - xác nhận có
  `messagebox` báo lỗi rõ ràng thay vì âm thầm nhận giá trị sai.

---

## Current Task (2026-09-13, đợt 4)

Sửa 4 vấn đề người dùng báo cáo về tính năng HẸN GIỜ TỰ ĐỘNG (đợt 3):
1. Popup "Chọn Hoạt Động" / "Chọn Tài Khoản" chọn không được / không có
   xác nhận.
2. Chưa chỉnh được giờ tuỳ chọn - chỉ cần "giờ hẹn" + "giờ lặp lại"
   (hằng ngày = 24h).
3. Thêm nút "Chạy Ngay" để test lịch mà không cần chờ tới giờ.
4. Các popup cần bấm ESC để tắt nhanh.

### Đã làm (đợt 4)

- `scheduler.py`: **Gộp mô hình lịch** - bỏ 2 loại "daily"/"interval"
  riêng biệt, thay bằng 2 trường duy nhất: `gio_hen` (hh:mm - mốc chạy LẦN
  ĐẦU) + `interval_hours` (lặp lại mỗi N giờ; hằng ngày = 24, mỗi 4 tiếng =
  4, có thể để số lẻ như 0.5 để test nhanh). `is_due()` viết lại theo mô
  hình mới: nếu chưa từng trigger thì so với mốc `gio_hen` hôm nay; nếu đã
  từng trigger thì so `now - lan_chay_luc >= interval_hours`. Thêm
  `_migrate_entry()` tự động chuyển các lịch đã lưu ở định dạng CŨ
  (`loai`/`gio`) sang định dạng mới ngay khi `load_schedules()` - lịch cũ
  không bị mất khi mở lại app với bản này. `describe()` cập nhật theo mô
  hình mới.
- `dashboard.py` (`_open_schedule_manager`):
  - Bảng lịch đổi cột "Loại" + "Giờ (hh:mm)" + "Mỗi (giờ)" thành 2 cột
    "Giờ hẹn (hh:mm)" + "Lặp lại (giờ)", có validate rõ ràng (báo lỗi bằng
    `messagebox` nếu nhập sai định dạng giờ hoặc số giờ lặp <= 0) thay vì
    âm thầm dùng giá trị mặc định như trước.
  - Thêm nút "▶ Chạy Ngay" ở mỗi dòng lịch: tự lưu lịch trước, kiểm tra đã
    chọn đủ Hoạt Động + Tài khoản chưa (báo rõ nếu thiếu), rồi gọi thẳng
    `mark_triggered()` + `_trigger_schedule()` để chạy thử ngay không cần
    chờ đến giờ hẹn - tiện để test mà không phải chỉnh giờ hệ thống.
  - `_open_multi_select_dialog` (popup chọn Hoạt Động / Tài khoản): thêm
    cuộn bằng con lăn chuột (`<MouseWheel>`) - trước đây chỉ kéo được
    thanh cuộn hẹp bên phải, khiến các mục nằm khuất bên dưới trông như
    "không chọn được". Thêm nhãn đếm "Đã chọn X/Y mục" cập nhật realtime
    khi tick, và sau khi bấm "💾 Lưu" hiện `messagebox` xác nhận đã chọn
    bao nhiêu mục (kèm nhắc bấm 💾 ở dòng lịch để lưu hẳn) - trước đây bấm
    Lưu xong đóng popup im lặng, không rõ đã ăn hay chưa.
  - Thêm hàm dùng chung `_bind_esc_close(win)`: gán phím ESC để đóng ngay
    1 cửa sổ Toplevel. Áp dụng cho TẤT CẢ popup cài đặt/chọn lựa: Chọn
    Hành Động Để Chạy, Hẹn Giờ Tự Động, popup Chọn Hoạt Động/Tài Khoản,
    Lỗi/Chưa Xong, Quản Lý Tài Khoản, Bảng Giả Lập, Hướng Dẫn, Cài Đặt Mua
    Shop. KHÔNG áp dụng cho overlay thông báo trong game (`_show_ingame_popup`)
    vì đó là cửa sổ `overrideredirect` đè lên giả lập, không phải dialog
    cài đặt.
- `gui.py`: thêm cùng hàm `_bind_esc_close()` và áp dụng cho 2 popup thật
  sự là dialog ("Quản Lý Ảnh Trong Nhóm", xem ảnh phóng to) - bỏ qua popup
  overlay trong game (giống dashboard.py, lý do tương tự).
- Đã kiểm tra cú pháp (`py_compile`) trên cả 3 file - không lỗi. CHƯA test
  thật trên Windows/LDPlayer.

### Cần người dùng tự kiểm tra trên máy thật

- Mở lại app với `schedules.json` cũ (định dạng "loai"/"gio") - xác nhận
  các lịch cũ vẫn hiện đúng tên/hoạt động/tài khoản và tự chuyển sang hiện
  "Giờ hẹn"/"Lặp lại (giờ)" hợp lý (lịch "daily" cũ -> lặp lại 24; lịch
  "interval" cũ giữ nguyên số giờ lặp).
  Bấm 💾 lại 1 lần cho từng lịch cũ để chốt định dạng mới vào file.
- Bấm "▶ Chạy Ngay" thử với 1 lịch đã chọn đủ Hoạt Động + Tài khoản, xác
  nhận chạy đúng luồng (đăng xuất - đăng nhập - chạy Hoạt Động) giống hệt
  khi tự động đến giờ, và giờ hẹn/lặp lại được tính lại từ mốc vừa chạy
  (không bị lịch tự trigger lại ngay lập tức ở lần kiểm tra 20s kế tiếp).
- Test popup Chọn Hoạt Động / Chọn Tài khoản với danh sách dài (nhiều hơn
  1 màn hình) - xác nhận cuộn được bằng con lăn chuột và tick chọn được
  mọi mục kể cả mục nằm khuất bên dưới.
- Bấm ESC ở từng popup xem có đóng đúng không (đặc biệt popup chọn nhiều -
  ESC sẽ đóng mà KHÔNG lưu lựa chọn, đúng ý nghĩa "huỷ/đóng nhanh").

---

## Current Task (2026-09-13, đợt 3)

Thêm tính năng HẸN GIỜ TỰ ĐỘNG theo yêu cầu người dùng: hẹn chạy 1 (hoặc
nhiều) Hoạt Động cho 1 nhóm Tài Khoản vào giờ cố định hằng ngày, hoặc lặp
lại mỗi N giờ - không cần bấm CHẠY thủ công. Ví dụ đúng use-case người
dùng nêu: "7h hằng ngày chạy HĐ A cho tài khoản 1,2,3", "mỗi 4 tiếng chạy
HĐ B cho tài khoản 4,5,6", "8h hằng ngày chạy A,B,C cho tài khoản 6,7,8" -
đều là 3 lịch riêng biệt, mỗi lịch có danh sách Hoạt Động + danh sách Tài
Khoản + kiểu lặp riêng.

### Đã làm (đợt 3)

- `scheduler.py` (MỚI): lưu/đọc `schedules.json` (danh sách lịch), mỗi lịch
  gồm `loai` ("daily" giờ cố định `gio` hh:mm, hoặc "interval" lặp mỗi
  `interval_hours` giờ), `hoat_dong_ids` (list id Hoạt Động), `tai_khoan_ids`
  (list id Tài Khoản), `bat` (bật/tắt lịch). `is_due(entry, now)` tính đã
  đến giờ chưa; `mark_triggered()` ghi lại NGAY KHI quyết định trigger
  (không chờ chạy xong) để tránh bị kích hoạt lặp lại nhiều lần trong lúc
  1 lượt chạy còn đang dở (có thể mất vài phút - vài chục phút).
- `dashboard.py`:
  - Nút "⏰ Hẹn Giờ" mở dialog `_open_schedule_manager()`: mỗi dòng = 1
    lịch, sửa tên/loại/giờ/số giờ trực tiếp, bấm "🎯 HĐ (n)" / "👤 TK (n)"
    mở popup checkbox multi-select (`_open_multi_select_dialog`) để chọn
    Hoạt Động / Tài khoản áp dụng, bấm 💾 lưu từng dòng, 🗑 xoá, "➕ Thêm
    Lịch Mới" thêm dòng trống.
  - `self.root.after(20000, self._check_schedules)` (đặt trong `__init__`,
    tự lặp lại) - mỗi 20s kiểm tra `scheduler.is_due()` cho từng lịch, nếu
    đến giờ thì `mark_triggered()` + lưu file NGAY rồi mới `_trigger_schedule()`.
  - `_trigger_schedule()`: nhóm các Tài khoản của lịch theo `emulator_index`
    được gán (xem account_manager.py) - mỗi giả lập 1 luồng riêng
    (`_worker_run_schedule`), y hệt cơ chế đa luồng của nút CHẠY thủ công.
    Bỏ qua (log warn) nếu giả lập đó ĐANG BẬN.
  - `_worker_run_schedule()`: `ensure_running()` (tự bật giả lập nếu tắt,
    tái dùng từ đợt 1) -> với từng tài khoản: Đăng Xuất (nếu có
    `account_logout`) -> Đăng Nhập (`account_login`, bơm `{tk_user}`/
    `{tk_pass}`) -> chạy đúng các Hoạt Động đã hẹn của lịch này (dùng lại
    `_exec_entry()` có sẵn, `tracked=False` vì không phải tick trong danh
    sách tác vụ chính) - logic giống hệt `_worker_run_emulator_with_accounts`
    nhưng scope theo TỪNG LỊCH thay vì "mọi tài khoản gán cho giả lập".
  - **Chống xung đột thủ công/lịch trên CÙNG 1 giả lập**: thêm
    `self._busy_emulator_indexes` (set index đang bận) - CHẠY THỦ CÔNG
    (`_start_run`/`_start_run_with_accounts`) giờ cũng đánh dấu bận/gỡ bận
    qua `_filter_busy_emulators()` (bỏ qua + log warn nếu giả lập đã bận do
    1 lịch đang chạy) và `_on_emulator_thread_done(emulator_index)`.
  - **Nút DỪNG / Tạm Dừng dùng chung cho cả lịch tự động**: thêm
    `_any_active_work()` (đang chạy tay HOẶC có lịch đang chạy nền) +
    `_refresh_run_control_buttons()` để bật/tắt 2 nút này đúng lúc kể cả
    khi việc đang chạy là do lịch tự kích hoạt (người dùng không bấm CHẠY).
    **Sửa 1 lỗi tiềm ẩn**: trước đây `stop_flag` chỉ được reset về False ở
    đầu `_start_run`/`_start_run_with_accounts` - nếu người dùng bấm DỪNG
    trong lúc CHỈ có lịch hẹn giờ đang chạy (không bấm CHẠY tay lần nào),
    `stop_flag` sẽ bị kẹt ở True mãi mãi và MỌI lịch sau đó sẽ tự thoát
    ngay lập tức mà không chạy gì (im lặng, khó phát hiện). Đã sửa:
    `_refresh_run_control_buttons()` tự reset `stop_flag`/`pause_flag` về
    False ngay khi không còn việc gì đang chạy (`_any_active_work()` ==
    False) - đảm bảo lượt lịch tiếp theo luôn bắt đầu "sạch".
  - Trạng thái (`_update_status_label`) hiển thị thêm số lịch đang chạy
    nền. HELP_TEXT thêm mục 7 hướng dẫn Hẹn Giờ.
- Đã kiểm tra cú pháp (`py_compile`) trên `dashboard.py` + `scheduler.py` -
  không lỗi. CHƯA test thật trên Windows/LDPlayer.

### Cần người dùng tự kiểm tra trên máy thật

- Đặt 1 lịch "Mỗi N giờ" nhỏ (vd 0.05 giờ ~ 3 phút) để xem có tự trigger
  đúng hạn không, và log ra đúng như mô tả.
- Đặt 2 lịch có tài khoản CÙNG gán 1 giả lập nhưng khác giờ chạy gần nhau,
  kiểm tra 1 lịch có bị bỏ qua đúng (do giả lập bận) và có log rõ ràng.
- Bấm DỪNG trong lúc 1 lịch đang chạy (không có phiên chạy tay nào), sau
  đó chờ lịch tiếp theo (hoặc lịch khác) tự trigger - xác nhận KHÔNG bị
  kẹt (đây là lỗi tiềm ẩn đã fix ở bản này, cần xác nhận lại trên máy
  thật vì môi trường code hiện tại không mô phỏng được đa luồng thật với
  Tkinter mainloop).
- Đóng/mở lại Dashboard giữa chừng: lịch "Hằng ngày" đã lỡ giờ trong lúc
  tắt app sẽ tự chạy ngay khi mở lại (vì `is_due()` chỉ so `lan_chay_ngay
  != hôm nay`, không quan tâm đã trễ bao lâu) - xác nhận đây là hành vi
  mong muốn (chạy bù) chứ không phải bug.

---



Theo yêu cầu người dùng:
1. Thêm nút "⏸ Tạm Dừng" khi đang chạy (bên cạnh nút DỪNG).
2. Dashboard trước đây chỉ quét được giả lập ĐANG CHẠY (dùng
   emu_manager.refresh()) - không nhận diện được giả lập đã tắt. Cần: (a)
   nút tự chọn đường dẫn ldconsole.exe thủ công, (b) quét đầy đủ danh sách
   giả lập kể cả đang tắt, (c) nút khởi động/tắt các giả lập đang được tick
   chọn.

### Đã làm (đợt 2)

- `dashboard.py`:
  - Thêm `self.pause_flag`, nút `self.btn_pause` ("⏸ Tạm Dừng" / "▶ Tiếp
    Tục") cạnh nút DỪNG, chỉ bật khi `is_running`.
  - `toggle_pause()` bật/tắt `pause_flag`. `_make_stop_checker()` trả về 1
    hàm `stop_checker` RIÊNG cho mỗi luồng giả lập: hàm này BUSY-WAIT (sleep
    0.15s) khi `pause_flag` đang bật (vẫn thoát ngay nếu `stop_flag` bật, để
    nút DỪNG luôn hoạt động kể cả đang tạm dừng), rồi trả về `stop_flag` như
    cũ. Tận dụng LUÔN các điểm gọi `stop_checker()` có sẵn trong
    `logic_engine.py` (giữa mỗi bước, trong vòng lặp chờ ảnh...) làm điểm
    tạm dừng -> **KHÔNG cần sửa gì trong `logic_engine.py`**, không đổi
    hành vi cũ khi không tạm dừng.
  - `_start_run()` / `_start_run_with_accounts()` reset `pause_flag=False`,
    bật nút Tạm Dừng; `stop_run()` và `_on_finish_all()` reset lại
    `pause_flag`/text nút.
  - `refresh_emulators()` đổi từ `emu_manager.refresh()` (chỉ thấy giả lập
    ĐANG CHẠY) sang `emu_manager.list_configured()` (thấy TẤT CẢ giả lập đã
    tạo trong LDPlayer, kể cả đang tắt - hàm này đã có sẵn từ đợt 1, dùng
    cho "Quản Lý Tài Khoản"). Giả lập đang tắt hiển thị mờ + nhãn "(đang
    tắt)", KHÔNG tự tick khi bấm "Tất cả giả lập" (tránh chạy nhầm ngay khi
    chưa bật) nhưng vẫn tick tay được để dùng với nút Bật Đã Chọn.
  - Thêm nút "📁 Chọn ldconsole.exe" (`choose_ldconsole_path`): mở hộp
    thoại chọn file, gán thẳng `self.emu_manager.ldconsole_path`, lưu vào
    `dashboard_settings.json` (key `ldconsole_path`) để không phải chọn lại
    mỗi lần mở app - áp dụng lại ở `__init__`.
  - Thêm nút "🟢 Bật Đã Chọn" / "🔴 Tắt Đã Chọn" (`launch_selected_emulators`
    / `quit_selected_emulators`): chạy trên thread nền, gọi
    `emu_manager.launch(index)` / `quit_emulator(index)` (đã có sẵn từ đợt
    1) cho từng giả lập ĐANG ĐƯỢC TICK, log kết quả, rồi tự `refresh_emulators()`
    lại sau 1.5s (giả lập vừa bật cần thêm 30-60s mới thấy "đang chạy" -
    người dùng cần tự bấm Quét Giả Lập lại sau khi Android boot xong, có
    ghi rõ trong log).
  - `emulator_manager.py`: KHÔNG cần sửa - `list_configured()`, `launch()`,
    `quit_emulator()`, thuộc tính public `ldconsole_path` đã có sẵn từ đợt
    1, chỉ cần gọi/gán từ dashboard.py.
- Đã kiểm tra cú pháp (`py_compile`) trên `dashboard.py` - không lỗi. CHƯA
  test thật trên Windows/LDPlayer (môi trường code hiện tại không có
  Windows/LDPlayer).

### Cần người dùng tự kiểm tra trên máy thật

- Tạm dừng/tiếp tục giữa 1 bước wait_image / swipe thật.
- Chọn tay đường dẫn ldconsole.exe khi máy không có sẵn giả lập nào đang
  bật (test trường hợp tự dò thất bại).
- Bật/Tắt giả lập qua nút mới, đối chiếu với `ldconsole.exe list2` xem
  index có đúng không sau khi bật lại.

---

## Current Task (đợt 1)

Thêm tính năng: tự nhận diện giả lập bật/tắt (tự khởi động nếu tắt) +
xoay vòng nhiều tài khoản trên cùng 1 giả lập (đăng xuất - đổi - đăng
nhập), theo yêu cầu người dùng ngày 2026-09-13.

## Completed

- Git repository initialized.
- `emulator_manager.py`: thêm `EmulatorInfo.running`, `list_configured()`
  (liệt kê TẤT CẢ giả lập kể cả đang tắt), `find_by_index()`, `launch()`,
  `quit_emulator()`, `reboot()`, `_boot_completed()`, `wait_until_ready()`,
  `ensure_running()` (tự kiểm tra bật/tắt, tự khởi động nếu tắt, chờ tới
  khi Android boot xong mới coi là sẵn sàng). Không đổi hành vi cũ của
  `refresh()`.
- `account_manager.py` (MỚI): quản lý `accounts.json` - danh sách tài
  khoản (username/password/ghi_chú), gán theo `emulator_index`, bật/tắt,
  `accounts_for_emulator()` để lấy hàng chờ xoay vòng của 1 giả lập.
- `dashboard.py`:
  - Nút "👥 Quản Lý Tài Khoản" (thêm/sửa/xoá tài khoản, gán giả lập, lưu
    vào accounts.json).
  - Tick "Xoay Vòng Tài Khoản" cạnh "Tự Login".
  - Khi bật tick này và bấm CHẠY: mỗi giả lập chạy trên 1 luồng riêng như
    cũ, nhưng qua `_worker_run_emulator_with_accounts()`: tự
    `ensure_running()` giả lập, rồi lặp qua từng tài khoản đã gán (đang
    bật): chạy Hoạt Động id `account_logout` (nếu có) -> `account_login`
    (bơm biến `{tk_user}`/`{tk_pass}`) -> các tác vụ đã tick -> tài khoản
    kế tiếp. Không có tài khoản nào gán cho giả lập -> fallback chạy 1 lần
    bình thường (không vỡ luồng chạy cũ).
  - Cập nhật HELP_TEXT (mục 6) hướng dẫn quy ước 2 Hoạt Động bắt buộc
    `account_login` / `account_logout`.
- Đã kiểm tra cú pháp (`py_compile`) và `pyflakes` trên cả 3 file - không
  lỗi. CHƯA kiểm thử thật trên Windows/LDPlayer thật (môi trường code hiện
  tại không có Windows/LDPlayer) - cần người dùng tự test lại trên máy
  thật, đặc biệt bước `ldconsole launch` + thời gian chờ boot.

## In Progress

- Chờ người dùng tự soạn 2 kịch bản `tasks/account_login.json` và
  `tasks/account_logout.json` (dùng {tk_user}/{tk_pass}) rồi test thực tế
  trên LDPlayer.

## Problems

- Chưa xác nhận được thời gian LDPlayer thật sự cần để khởi động xong
  (mặc định timeout 120s trong `ensure_running`) - có thể cần chỉnh tuỳ
  cấu hình máy.

## Next Steps

- Test `ldconsole launch/quit/reboot` thật trên máy Windows của người
  dùng, tinh chỉnh timeout nếu cần.
- Soạn `tasks/account_login.json` / `tasks/account_logout.json` mẫu.
- Cân nhắc thêm: chạy song song NHIỀU tài khoản trên NHIỀU giả lập khác
  nhau đã hoạt động sẵn (đã có qua chạy đa luồng theo giả lập) - nếu người
  dùng cần mở rộng thêm, có thể thêm bảng "gán nhóm giả lập" cho xoay vòng
  hàng loạt.
## 2026-10-08 - pig_bot: ghép lại bản sửa ổn định lên main mới (pig_stable_fix_v2.patch)
- Repo main bị force-push (5aeb391) nên pig_stable_fix.patch cũ không apply được; đã ghép lại, chỉ sửa pig_bot.py.
- Giữ nguyên phần của main (drop_mode tap, y0 thả theo độ cao thật, _dark_body, calibrate cắt đuôi, reset_params).
- Thêm: find_popups/_in_popup lọc băng điểm khỏi detect_pigs, chờ bàn cờ yên (_wait_stable), phạt heo nhỏ chen giữa 2 heo to (_block_wedge_penalty, w_block/w_wedge), think_min.
- CHƯA test trên LDPlayer thật.
- Sửa lỗi 'The truth value of an array ... is ambiguous' (v3): 2 chỗ `_wait_stable(...) or frame` trong run_auto_pig_step dùng `or` với mảng ảnh numpy -> đổi sang kiểm tra `is not None`. Patch dùng: pig_stable_fix_v3.patch (thay v2).

## 2026-10-08 - pig_bot: L1 thả thẳng, bớt lăn xa (pig_l1_direct.patch)
- Lỗi: L1 thả lên vai heo to rồi lăn xa tới L1 khác; mô phỏng thấy nhiều x cho cùng kết quả (hoà điểm) nên chọn x tuỳ ý -> L1 rải rác, dễ kẹt.
- simulate(..., info=) trả quãng lăn ngang của con vừa thả (info['travel']); choose_drop trừ w_travel x quãng lăn (EvalParams.w_travel=260, con cấp<=2 nặng hơn x1.5) và thưởng thêm khi con nhỏ thả thẳng chạm gộp ngay (travel<3% W).
- Sửa nhỏ: mô phỏng kiểm tra độ bền ±1.2% trước đây thiếu độ cao thả y0, nay đã truyền y0_for(r).
- Chỉnh bằng w_travel trong bước (0 = tắt). CHƯA test trên LDPlayer thật.

## 2026-10-08 - pig_bot: công cụ so sánh dự đoán vs thật (pig_cmp_tools.patch)
- Mục đích: tìm nguyên nhân chạy thật kém hơn mô phỏng: do ĐỌC (đọc sớm/nhầm), do THẢ lệch x, hay mô phỏng LĂN/NẢY khác thật.
- pig_bot.py: mỗi lượt lưu thêm debug_pig/pig_NNNN_cmp.png = ảnh THẬT sau khi heo nằm yên + vòng xanh (thật) + vòng tím (dự đoán) + nhãn số px lệch từng con + vạch cam (x đã thả). Dọn ảnh cũ tách riêng 2 nhóm (shots_keep mỗi nhóm).
- pig_report.py (file mới): `python pig_report.py debug_pig [--fit]` đọc pig_log.jsonl, in từng lượt: sai số, con lệch nhiều nhất, phân loại tốt/LĂN/ĐỌC, lệch ngang TB của con vừa thả; --fit chạy calibrate offline và ghi pig_params_fit.json.
- Trên log cũ (18 lượt): khi đọc sạch thì dự đoán khớp (sai số 0.003-0.04); lượt hỏng chủ yếu là lỗi ĐỌC. CHƯA có log chạy thật mới để kết luận.
- Lưu ý: pig_l1_direct.patch (w_travel) chưa áp được lên main hiện tại, chưa đưa vào.
