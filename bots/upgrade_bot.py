# -*- coding: utf-8 -*-
"""
>>> Bản 25 (28/12): 'Cách Nhận' -> đóng X, dừng riêng loại vé đó; số dư không bao giờ tăng khi đang nâng (mọi màn, sửa mất dấu chấm); kiểm giá theo công thức/giá đã biết trước khi lập kế hoạch;
>>>       chỉ so số vé khi mức trừ đủ lớn để hiện; đọc lại số dư trước khi tổng kết; file kết quả đặt tên theo phòng; thử mở lại cửa sổ (`open_taps`).
>>> Bản 24 (23/12): (1) SỐ DƯ GIẢM BẤT THƯỜNG so với vé vừa tiêu (~277tr đọc thành 2tr) -> đọc lại, không nhận (cả lúc kiểm giá x10); mất chữ số (còn < 20% mốc đã chốt) thì không bao giờ nhận.
>>>       (2) Không sang được ô kế (lúc nâng/quét xoay vòng) -> chờ, đọc lại, xác định vị trí rồi đi tiếp; vẫn lỗi -> báo CHƯA XONG (`UpgradeBot.unfinished`, engine đặt `ket_qua` = 0).
>>>       (3) Số dư đầu lượt mỗi loại vé phải đọc 2 lần khớp nhau. (4) Chạy THẬT cũng lưu + dùng lại mức tăng đã đo (`resume` mặc định True khi chạy thật; TEST vẫn đo lại), khớp ô theo KHOÁ nên không phụ thuộc ô bắt đầu.
>>>       (5) Giá hàng KHÁC đọc tụt không còn làm cả lần nâng bị coi là vô lý ('đã nâng 0'). (6) Hàng bị bỏ qua ghi lý do ra log.
>>> Bản 23 (09/12): (1) TEST = NÂNG THỬ 1 CẤP MỖI HÀNG rồi đọc chỉ số (giá, mức tăng, hiệu quả) và LƯU LẠI (trước đây TEST chỉ đọc, không bấm): quét từng ô, bấm 'Tăng cấp' đúng 1 lần ở mỗi hàng nâng được, KHÔNG nâng theo kế hoạch; kết quả ghi vào\n>>>       bots/upgrade_data/upgrade_state_<thiết bị>__<màn hình>.json + CSV cùng thư mục. (2) KHÔNG còn lưu file trong data/: CSV + file kết quả nằm ở bots/upgrade_data/ (file kiểu cũ data/upgrade_data_*.csv, data/upgrade_state_*.json tự chuyển sang). (3) Ảnh debug (bots/debug/upgrade/)\n>>>       chỉ lưu khi ô tick '📸 Bot chụp ảnh' ở Dashboard đang BẬT (`bots.debug_images_enabled()`).\n>>> Bản 21e (29/11): (1) Duyên Phận bấm Tăng cấp lúc thiếu xu -> hiện cửa sổ 'Cách Nhận' -> 'mất cửa sổ': chữ giá đỏ = thiếu xu (`_ink_red`, không bấm) + `_rescue_page` tự đóng cửa sổ phụ (`_popup_open`) bằng X; (2) Nuôi dưỡng tab Giọng Hát: kỹ năng đang chọn bị khoá (game nhớ biểu tượng 2/4) -> trang 'không rõ' -> dừng 'khoá ô lệch': `_rescue_page` chọn lại biểu tượng 1 (rồi 2); (3) vé: sai lệch <= ngưỡng+4 mà loại kia kém >= 8 vẫn nhận (số '+116' đè icon).\n>>> Bản 21d (29/11): SỐ DƯ VÉ '?' SAU 21c (log: 'vé xanh dương còn ?'): `_read_balance` đọc số dư có dự phòng - vùng cắt (icon/chữ đầu) -> hộp cố định cũ -> đọc kỹ cả hai; cắt sai không còn làm mất số dư.
>>> Bản 21c (29/11): ICON VÉ Ở VIÊN THUỐC SỐ DƯ KHÔNG KHỚP MẪU (log: 'icon vé KHÔNG khớp mẫu nào, sai lệch tốt nhất 10.9, ngưỡng 9'): icon ở viên thuốc nhỏ hơn + nghiêng + nền tối còn mẫu cắt từ icon ở hàng giá (ruong_do_1/ruong_xanh_1) nên lệch ~11.
>>>       (1) `match_ticket`: không khớp ở viên thuốc thì thử icon vé Ở Ô GIÁ của từng hàng (`_row_icon_scores`: khớp 0-5, cùng loại vé) - nhận đúng loại vé, hết cảnh báo; (2) `_num_crop` ô số dư: không thấy icon thì cắt từ chữ số ĐẦU TIÊN (`_text_left`, chữ xanh lá sáng) thay vì giữ cả icon trong hộp OCR;
>>>       (3) có mẫu mà không thấy icon cạnh số -> log cảnh báo 1 lần / (kiểu, ô). Không đổi tên hàm/field cũ.
>>> Bản 21b (29/11): ICON VÉ DỊCH TRÁI/PHẢI THEO ĐỘ DÀI SỐ, SỐ BẮT ĐẦU NGAY SAU ICON (`_num_crop`): hộp đọc số cố định hay cắt mất chữ số đầu/cuối. Nay tìm icon bằng ảnh mẫu trong hộp mở rộng (NUM_EXT_L/R) rồi cắt từ mép phải icon;
>>>       không thấy icon (hoặc kiểu màn hình chưa có mẫu) thì dùng hộp cũ. Áp cho số dư (pill), giá từng hàng. Thư mục mẫu mặc định `templates/upgrade`; tên mẫu `ruong_do_1`, `giong_hat_xanh_duong_1`, `nha_tam_1`, `duyen_phan_1` (Nhà tắm/Duyên Phận chỉ để tìm vị trí).
>>>       Delay chụp thu nhập: ngoài field `gain_delay` còn đọc được từ file `templates/upgrade/gain_delay.txt`. debug=True: lưu `num_crops.jpg` (vùng số đưa vào OCR; nhãn icon/box).
>>> Bản 21 (29/11): ĐỌC LOẠI VÉ BẰNG ẢNH MẪU + ĐỌC THU NHẬP CHỤP 1 LẦN:
>>>   (1) LOẠI VÉ THEO TEMPLATE (`match_ticket`, `_ticket_key`): so icon vé với ảnh mẫu trong thư mục `templates` (cạnh file này, hoặc field `tpl_dir`) bằng sai lệch màu Lab, thử vài tỉ lệ; khớp khi sai lệch <= `TPL_MAX_RMS` (12)
>>>       và hơn loại vé khác >= `TPL_MARGIN` (3). Tên file mẫu = '<màn hình> <màu>.png' (giọng hát đỏ/tím/xanh dương/xanh lá, ruộng vé đỏ/xanh; thêm số cuối = thêm ảnh mẫu cùng loại; 'icon_*.png' bỏ qua).
>>>       Khoá vé giữ quy ước cũ (Ruộng: pink=vé đỏ, blue=vé xanh; Nuôi dưỡng: 'nuoiduong:red|purple|blue|green') nên phần còn lại của bot không đổi. Icon KHÔNG khớp mẫu nào -> rơi về đếm màu cũ + cảnh báo 1 lần + lưu `ticket_unknown_*.png`.
>>>       Nhà tắm / Duyên Phận chỉ 1 loại vé -> vẫn không đọc icon (như bản 14b/17).
>>>   (2) THU NHẬP CHỤP ĐÚNG 1 LẦN (`AdbUI.press`): bấm 'Tăng cấp' xong chờ `gain_delay` giây (field của bước, mặc định 1.6s) rồi chụp 1 ảnh; '+tăng' và cả trang (giá/số dư/nút) đọc từ chính ảnh đó. Bỏ vòng chụp lặp chờ số đứng yên
>>>       (và chờ riêng 0.6s của Nhà tắm). Ảnh dùng để đọc luôn lưu ở thư mục debug `gain_last.jpg` (khung đỏ = vùng đọc, chữ = delay + số đọc được) để căn `gain_delay`; không đọc được thì log gợi ý + lưu `gain_fail_*.png`. `gain_wait`/`gain_poll` còn nhận nhưng không dùng.
>>> Bản 20 (29/11): ĐỌC ĐÚNG SỐ + CÔNG THỨC DUYÊN PHẬN MỚI + NÂNG NỬA RỒI ĐỌC LẠI (từ log 4 giả lập 02:03-02:43 và 5 ảnh người dùng gửi 29/11):
>>>   (1) Công thức giá Duyên Phận: ln(giá) = c0 + c1*L + c2*ln L + c3*(ln L)^2 (`DUYEN_PARAMS`), khớp 41 điểm thật (cấp 6-292; ảnh 29/11 + số liệu 27/11) sai <= 0.6% (làm tròn hiển thị), thay công thức cũ lệch -40% ở cấp 6-7 và +1.7% ở cấp 169.
>>>   (2) Duyên Phận NÂNG NỬA KẾ HOẠCH rồi đọc lại xu + giá rồi lập kế hoạch tiếp (`duyen_half`, `DUYEN_HALF_MIN`): công thức sai vài % cũng không làm lệch cả lượt. Mức tăng/hàng cố định nên KHÔNG đo lại.
>>>   (3) Số dư vé chỉ GIẢM khi nâng: số đọc TĂNG vô lý (348.8k -> 996.2k, 10 lần trong log) bị bỏ ở MỌI màn hình (trước đây chỉ Nhà tắm) - `_sanitize_balance`.
>>>   (4) Giá x10 đọc sai (11.24k đọc thành 2.4k): nghi ngờ thì ĐỌC LẠI (tối đa 3 lần, 2 lần giống nhau = số thật), giá x10 < 10 lần giá đơn là chắc chắn đọc sai -> bấm lẻ đủ số cấp (trước đây mất cả lô, `_X10Guard.fallback`).
>>>   (5) 'Mất cửa sổ sau khi nâng' (34 lần trong log): chờ + đọc lại tới 4 lần (`_recover_page`) thay vì đánh dấu hàng chết và bỏ phần còn lại của kế hoạch.
>>>   (6) Bớt lượt lặp: mặc định max_passes 5, dừng ngay khi lượt chính nâng đủ kế hoạch; Duyên Phận chừa dự phòng nhỏ (1%) vì đã đọc lại xu sau mỗi nửa kế hoạch.
>>> Bản 15 (27/11): SỬA LỖI ĐỌC MỨC TĂNG Ở NHÀ TẮM (gain_fail_*.png: banner có '+129.3k' / '+77.59k' nhưng OCR không ra số). Nguyên nhân: chữ xanh nhạt mờ trên nền ngọc sáng dần sang phải, tách bằng Otsu kênh R chỉ còn lại dấu '+'. Sửa: `_gain_segment_rb` tách bằng độ chênh R-B có lọc nền (top-hat), chỉ giữ nét chữ/số/chấm (bỏ vệt hoa văn nền), bỏ dấu '+'; `_ocr_gain` thử cách mới rồi cách cũ. Đã thử đúng trên 2 ảnh lỗi + 3 ảnh chuẩn. THÊM `gain_retry` (mặc định 2): đọc không ra mức tăng (hàng chưa có số) -> nâng thêm 1 cấp rồi đọc lại, tối đa 2 lần, hết lần mới bỏ hàng.
>>> Bản 19 (27/11): CHỐNG NÂNG NHẦM NGHỆ SĨ (log Nuôi dưỡng: bot tưởng ô 8/7/6 nhưng màn hình vẫn là ô khác -> nâng nhầm hàng, trừ nhầm túi vé). `_sync` đầu mỗi `_visit`: khoá trang phải khớp khoá ô lưu lúc quét; lệch thì chờ đọc lại, `_locate` rồi `_goto` đúng ô, không xác định được thì DỪNG. Cuối quét: `next_item` trả None (hết mũi tên) thì chờ 1.5s đọc lại - ô đổi trễ thì coi là chưa hết danh sách.
>>> Bản 18 (27/11): DUYÊN PHẬN NÂNG NGAY TỪNG NGHỆ SĨ: xu riêng từng nghệ sĩ nên không cần quét hết danh sách rồi lập kế hoạch chung. `_upgrade_here` (gọi trong `_scan` sau khi nâng thử): ở mỗi ô nâng thử hàng chưa đo, lập kế hoạch RIÊNG 2 hàng với xu của nghệ sĩ đó (chừa 5%), nâng luôn rồi sang nghệ sĩ kế; giá lệch giữa chừng thì lập lại tại chỗ (<= 3 lần). Tham số `per_item` (None = tự bật ở Duyên Phận, True/False = ép). Vòng nâng chung sau quét chỉ còn nhặt phần sót.
>>> Bản 17 (27/11): THÊM MÀN DUYÊN PHẬN (Nuôi dưỡng Nghệ Sĩ, tab 'Duyên Nhân Tài Phận'): `LAYOUT_D` - 2 hàng của cùng 1 nghệ sĩ, giá 'số dư/giá', KHÔNG có x10 (có nút cam 'Nâng cấp tất cả' - dùng để nhận nút 'Tăng cấp', bot chỉ bấm lẻ), xu RIÊNG từng nghệ sĩ (túi 'duyenphan:NS<ô>' nên chỉ so 2 hàng của cùng nghệ sĩ).
>>>   Công thức giá khớp 17 điểm người dùng gửi: giá = a·e^(b·L)·L^k (`DUYEN_PARAMS`, `CostModel('duyen')`), đảo giá -> cấp ra số nguyên (lệch <= 0.07), bot cảnh báo khi giá suy ra cấp lệch số nguyên > 0.3 và tự hiệu chỉnh nếu giá sau khi nâng lệch công thức. Số dư 2 hàng phải bằng nhau (đọc chéo). `detect_layout` chọn kiểu có nút GẦN vị trí mong đợi nhất (trước đây Duyên Phận bị nhận nhầm thành Ruộng Đồng).
>>> Bản 16 (27/11): HÀNG CÓ BƯỚC GIÁ KHÁC MẶC ĐỊNH (log Ô5-trên: giá 40 nhưng +185.8/cấp thay vì +8). Công thức x10 tự đo lại ĐÃ ĐÚNG (40 + 13×185.8 = 2455) - lỗi là SAU KHI đo lại bot chỉ co số cấp theo vé còn lại (49 -> 17), KHÔNG kiểm lại hiệu quả so với ngưỡng biên của lượt (244/vé) nên nâng tới giá 2.455k (hiệu quả 42/vé) và tốn 15.4k vé. Sửa: (1) `_n_by_cut`: sau khi đo lại, và ở đầu mỗi `_press_batch`, chỉ nâng các cấp có tăng/giá >= ngưỡng biên (`_X10Guard.cut`); (2) `_linear_untrusted`: giá < 500 hoặc số cấp suy ra <= 0 -> không ngoại suy, nâng 1 cấp đo bước giá thật (`st.d`) rồi tính lại; (3) vé tốn thật > dự tính 10% -> `_replan`: dừng lượt, lập kế hoạch lại với số vé thật.
>>> Bản 15b (27/11): SỬA 'SỐ DƯ VÉ VÔ LÝ' Ở NHÀ TẮM: `_sanitize_balance` nhận số đọc hợp lý nhưng KHÔNG cập nhật mốc theo dõi, nên lần kiểm thứ 2 ở `_absorb` (max_spent=0) gọi chính số đúng (114.8k = 116.1k - 1.34k) là 'vô lý', rồi vé tốn của hàng dưới bị tính gấp đôi (2.7k thay vì 1.44k -> 'đọc sai chữ số'). Nay cập nhật mốc ngay khi nhận.
>>> Bản 14 (27/11): NHÀ TẮM = GIÁ TUYẾN TÍNH (cộng, không nhân): hàng trên P(c) ~ 200 + 8*c (làm tròn chục), hàng dưới P(c) = 1000 + 40*c. `CostModel("linear")`: giá sau n cấp = P + d*n; tổng n cấp = n*P + d*n*(n-1)/2
>>>   (x10 = 10*P + 45*d = 10*P + 360 hàng trên / + 1800 hàng dưới); số cấp nâng được với ngân sách B = công thức đóng (nghiệm phương trình bậc 2); cấp hiện tại c = (P - 200)/8 hoặc (P - 1000)/40. Kiểu màn hình 'nhatam' tự dùng mô hình này (trước đây dùng hệ số nhân 1.01 nên tính sai số cấp + số vé).
>>> Bản 14b (27/11): NHÀ TẮM CHỈ CÓ 1 LOẠI VÉ (NHATAM_TICKET): mọi ô/hàng dùng chung 1 túi vé, không đọc loại vé từ icon nữa (icon đọc sai -> trang bị coi là vô lý / số dư rơi khỏi túi). SAU KHI NÂNG LIÊN TIẾP: banner 'Tăng Thu Nhập' đè viên thuốc số dư nên số dư đọc ra None và giá có thể chưa kịp cập nhật
>>>   (log cũ: 'vé 21.84k -> ?', nâng 7/9 rồi 3/8 rồi 0/..., thực ra vé đã hết nhưng bot vẫn tin còn 21.84k) -> `_settle_linear` chờ khung đứng yên đọc lại tới khi có CẢ số dư lẫn giá khớp nhau; số cấp THỰC đã nâng suy từ vé tốn (chính xác theo công thức tuyến tính), không có số dư thì ước từ giá;
>>>   đọc không được thì ƯỚC số dư = số dư trước - tổng giá các cấp đã nâng (không giữ số dư cũ). Giá đọc sai chữ số đầu (470 thay vì 1470, 210 thay vì 3210 ở lần nâng thử) được sửa theo vé tốn thật.
>>> Bản 14c (27/11): (1) SỐ DƯ NHÀ TẮM ĐỌC NHẦM CHỮ SỐ (log: 81.8k -> 381.8k làm bot tưởng còn 381.8k vé; 103.9k -> 108.9k): vé chỉ GIẢM khi chạy -> `_sanitize_balance` bỏ số đọc TĂNG > 0.5% so với số dư đang theo dõi
>>>   (hoặc giảm quá mức hợp lý), thay bằng số dư ước từ giá đã nâng; số tăng thật (đọc lặp lại ổn định 3 lần) mới nhận. (2) DỪNG GIỮA CHỪNG 'mất vị trí ô sau khi bấm liên tục': banner 'Tăng Thu Nhập' vừa hiện sau lần nâng thử cuối đè khoá nhận ô -> `_goto` chờ banner tắt rồi đọc lại (tối đa 4 lần) mới kết luận mất vị trí.
>>> Bản 14d (27/11): SỬA LỖI BỘ LỌC SỐ DƯ (bản 14c): số dư đầu lần chạy bị đọc sai (381.8k thay vì 81.8k) thành MỐC ĐÚNG, nên các số đọc đúng sau đó (81.8k, 80.22k, 21.22k) bị coi là 'vô lý' và bỏ hết; bot lập kế hoạch với 380k vé (155 cấp)
>>>   trong khi thật chỉ có ~80k (chỉ nâng được 26 cấp rồi hết vé). Nay `_sanitize_balance` KHÔNG tin tuyệt đối mốc cũ: số đọc lệch mốc mà lặp lại NHẤT QUÁN 2 lần liên tiếp (cùng giá trị / chênh đúng bằng vé đã tiêu) thì nhận làm mốc mới (và đặt lại số vé lúc bắt đầu để chừa 5% đúng);
>>>   số đọc lệch 1 lần rồi quay về mốc thì bỏ. Trang ô CHƯA MỞ (khoá, không có nút Tăng cấp) không dùng để cập nhật số dư (hay đọc nhầm).
Bot auto "Nâng Cấp Tối Ưu" (Hợp Tác Xã Nghiên Cứu Công Nghệ Sản Xuất: nâng cấp bằng VÉ để tăng thu nhập) - điều khiển qua ADB, dùng cho bước `auto_upgrade`.

>>> Bản 13 (25/11): (1) NHÃN VÉ 'vàng/trắng' CHỈ LÀ MÀU DỰ PHÒNG khi icon không rõ màu -> trước đây bị coi là 1 loại vé riêng (số dư 354.6k/189k/182k thực ra là vé xanh lá/xanh dương/đỏ-tím) nên cùng 1 túi vé bị tính 2 lần ngân sách, các ô đầu tiêu hết rồi ô sau không còn.
>>>   Giờ gộp về đúng loại vé: dùng loại vé đã đọc rõ của chính ô đó, không thì khớp số dư với loại vé đã biết (sai lệch < 2%, không nhập nhằng). (2) VÒNG ĐO TRƯỚC: còn hàng chưa biết mức tăng thì chỉ nâng thử 1 cấp các hàng đó (tối đa 3 vòng), CHƯA nâng thật, rồi mới lập kế hoạch (hàng rẻ chưa đo có thể hiệu quả cao nhất);
>>>   nâng thử được phép dùng cả phần chừa dự phòng. (3) Hàng nghệ sĩ chưa đo u: ước u theo giá (giá = a*u^3, a ~0.085 hàng trên / ~2.34 hàng dưới theo số liệu, tự cập nhật từ các hàng đã đo) thay vì u cố định 76 (ô giá 10-1k có u chỉ ~5-25).
>>> Bản 12 (25/11): SAU LẦN BẤM LIÊN TIẾP, KHÔNG TIN KHUNG ĐỌC NGAY NẾU VÔ LÝ (màn Nuôi dưỡng: hiệu ứng làm đọc ra giá 295 thay vì 24.7k, vé 'vàng' thay vì xanh dương): đổi vé / giá TỤT / số dư TĂNG -> chờ khung đứng yên đọc lại;
>>>   vẫn vô lý thì KHÔNG ghi đè giá/số dư, không tính là hàng hỏng, rồi tính lại từ trang đọc sạch (trước đây: 'nâng 0/7', kế hoạch hàng kế dùng giá rác 295).
>>> Bản 11 (24/11): KIỂM GIÁ x10 THẬT TRƯỚC KHI BẤM: tích x10 xong nút hiện đúng số vé cần cho 10 cấp -> đọc số đó (`AdbUI._peek_x10`), so với giá tính theo công thức (`_X10Guard`): lệch < 5% (`x10_tol`) thì bấm theo kế hoạch;
>>>   lệch >= 5% thì ĐO LẠI công thức từ giá x10 thật (`CostModel.fit_sum10`), tính lại số cấp trong ngân sách rồi mới bấm (không đủ thì bấm lẻ); kiểm lại trước MỖI lần bấm x10, giá thật vượt vé còn lại (sau khi chừa dự phòng) hoặc lệch giữa chừng thì dừng, bỏ tích, tính lại phần còn lại.
>>> Bản 10 (24/11): CÔNG THỨC GIÁ NGHỆ SĨ KHÁC RUỘNG (theo số liệu thật người dùng gửi). Ruộng: giá nhân đều r mỗi cấp (hình học, giữ nguyên). Nghệ sĩ: giá = a*(u+s)^3 (bậc 3 theo cấp):
>>>   hàng DƯỚI tăng giá MỖI cấp (r ~1.12 ở cấp ~20, ~1.057 ở cấp ~52, ~1.04 ở cấp >100: giảm dần, khớp tổng x10 17.5/12.8/12.4 thực tế), hàng TRÊN BẬC THANG: 2 cấp liền cùng giá rồi nhảy ~4%
>>>   (x10 = 10.6-11.0 giá đơn). `CostModel` (geo/cube/stair) thay `growth` cố định cho các hàng nhận ra là nghệ sĩ (`_is_artist`: thấy bấm xong giá KHÔNG đổi, hoặc 1 cấp tăng >= 2%) hoặc ép bằng field `cost_model`.
>>>   Sửa luôn lỗi cũ: hàng bậc thang bấm 1 cấp giá y nguyên -> đo ra hệ số 1.0 -> kế hoạch tưởng giá không tăng.
>>> Bản 2 (21/11): sửa 2 lỗi lộ ra khi xem VIDEO quay lúc nâng tay trên LDPlayer 720x1280 (đã chạy lại bằng khung hình video, chưa chạy bot thật):
>>>   (1) TỈ LỆ: giao diện thật to hơn toạ độ mẫu ~1.26 lần (nút 165x42, 2 hàng cách 156, mẫu 132x33/123) nên các vùng đọc (số dư vé, banner mức tăng, mũi tên đổi mục)
>>>       bị lệch -> số dư vé đọc ra None, mức tăng không đọc được. Nay `read_page` tự đo tỉ lệ từ 2 nút (`_scale_from_buttons`), `AdbUI` chốt tỉ lệ sau lần đọc đầu.
>>>   (2) MỨC TĂNG: banner "Tăng Thu Nhập" hiện số CHẠY LÊN từ +0 tới giá trị cuối (~1s) rồi đứng yên (vd +21k, +78k, +80.43k ... +151.7k); bản 1 nhận lần đọc đầu
>>>       nên ghi sai mức tăng (-> kế hoạch sai hiệu quả). Nay `AdbUI.press` đọc lặp tới khi 2 lần liền bằng nhau. Chữ '+tăng' xanh nhạt trên nền xanh ngọc nên đọc bằng kênh
>>>       ĐỎ + tách đoạn theo màu (tổng = chữ vàng, tăng = chữ xanh nhạt): `_gain_segment`.
>>> Bản 9 (23/11): theo ảnh Nhà tắm có banner + Nuôi dưỡng Nghệ Sĩ tab Giọng Hát: (a) banner 'Tăng Thu Nhập' ở VỊ TRÍ CỐ ĐỊNH trên màn hình (BANNER_ABS/GAIN_ABS, trùng nhau ở Ruộng Đồng và Nhà tắm; `_banner_fixed`
>>>   đo tỉ lệ màu xanh ngọc: không banner 0.00, có banner 0.37-0.69) thay cho tìm khối màu (hỏng khi nền cửa sổ có màu xanh ngọc); (b) Nhà tắm: loại vé lấy từ hình vé CỦA HÀNG (viên thuốc số dư bị banner đè -> đọc thành
>>>   'teal'), giá số nguyên luôn đọc đủ 9 lần (3/8 hay nhầm: 1430 từng đọc thành 1480); (c) Nuôi dưỡng: danh sách XOAY VÒNG (`Layout.circular`): không lùi về ô đầu (ô đang mở = ô 1), dừng khi quay lại ô 1,
>>>   `_goto` đi đường ngắn nhất qua đầu/cuối; (d) mỗi nghệ sĩ có 2 kỹ năng = 2 'hàng' (ô 1, 2): phải bấm biểu tượng mới hiện giá/nút (`Layout.slots`, `_slot_glow` nhận biểu tượng đang chọn qua vòng sáng,
>>>   `AdbUI._select_slot/_merge_slots/_carry_rows`, field bước `skills` mặc định 2); `press`/`press_many` tự chọn đúng kỹ năng trước khi bấm.
>>> Bản 8 (22/11): NHIỀU KIỂU MÀN HÌNH + TỰ NHẬN LOẠI VÉ trong 1 file (theo ảnh người dùng gửi): `Layout` + `LAYOUT_A` (Ruộng Đồng, kể cả tab Nghệ Sĩ vé xanh lá), `LAYOUT_B` (Nhà tắm: giá SỐ NGUYÊN
>>>   không đơn vị, số dư góc phải trên), `LAYOUT_C` (Nuôi dưỡng Nghệ Sĩ: 1 hàng, giá hiện 'số dư/giá', ô x10 bên TRÁI nút). `detect_layout` nhận kiểu theo vị trí nút 'Tăng cấp'; mọi toạ độ (giá, số dư, hình vé,
>>>   hình nhận ô, ô x10, mũi tên) theo kiểu. Loại vé: kiểu cũ giữ blue/pink/green; kiểu mới = '<kiểu>:<màu>' (`_hue_name`: đỏ/xanh lá/xanh ngọc/xanh dương/tím/hồng/vàng/trắng) - mỗi kiểu/vé là 1 ngân sách riêng.
>>>   Banner 'Tăng Thu Nhập' của kiểu mới tìm bằng màu (`_find_banner`, đo trên video: khớp hộp cũ). File lưu/CSV tách THEO MÀN HÌNH tự động (`{tab}` = kiểu + số thứ tự danh sách, chọn bằng khoá ô 1: `_tab_pick`),
>>>   file kiểu cũ (chưa có {tab}) tự chuyển tên nếu khớp.
>>> Bản 7 (21/11): theo công thức người dùng gửi (giá cấp N = P0*r^N; tổng vé N cấp = P0*(r^N-1)/(r-1); 10 cấp = 10.56*P0 với r=1.012, 10.41*P0 với r=1.009): đọc chỉ số -> TÍNH số cấp mỗi hàng
>>>   (`_levels_within` công thức đóng k = floor(ln(1+B*(r-1)/P0)/ln r), `_cost_sum`) với ngân sách = số dư - CHỪA 5% vé lúc bắt đầu (`reserve_pct`); hệ số giá mặc định theo hàng (GROWTH_PRIOR trên 1.009 / dưới 1.012),
>>>   hàng đã đo chính xác thì dùng số đo; cuối mỗi lượt log ĐÃ NÂNG / DỰ TÍNH (số cấp, vé tốn, thu nhập tăng) từng hàng + từng loại vé (còn lại, chừa lại). NHIỀU GIẢ LẬP/TÀI KHOẢN: file lưu, CSV, thư mục ảnh debug
>>>   riêng theo `_dev_tag` (device_id + tài khoản), ghi có khoá theo file (`_lock_for`), không biến toàn cục dùng chung giữa các lần chạy.
>>> Bản 6 (21/11): MỨC TĂNG MỖI HÀNG CỐ ĐỊNH (người dùng xác nhận) -> chỉ đo 1 lần (nâng thử lúc quét), các cấp sau bấm LIÊN TIẾP (`press_gap` 0.2s) KHÔNG đọc banner, nhiều cấp thì dùng ô x10
>>>   (`AdbUI.press_many`: tích x10 -> k10 lần bấm -> bỏ tích -> k1 lần bấm lẻ; x10 tự tắt nếu bật không được; nghi x10 còn bật -> dừng). Sau mỗi lô đọc lại giá + số dư 1 lần: kiểm tra tốn vé khớp
>>>   dự kiến (không khớp = chỉ nâng được 1 phần) và đo lại hệ số giá chính xác (qua >= 5 cấp; 1 cấp ở giá >= 1tr chỉ có 3 chữ số nên sai ~0.4%). Từ log thật: hệ số giá/cấp KHÔNG cố định 1.2%,
>>>   có 3 loại ~0.9% (hầu hết hàng trên), ~1.0% và ~1.2% (hầu hết hàng dưới, Ô19-trên) -> phải đo riêng từng hàng. CSV `data/upgrade_data_<thiết bị>.csv` thu thập dữ liệu để phân tích.
>>> Bản 5 (21/11): (a) LỖI 'tăng ?': OCR kỹ (~0.9s) mỗi lần chụp để chờ 2 lần đọc bằng nhau, mà banner chỉ sống ~2s -> chỉ đọc được 1 lần, chờ phí 4s/lần bấm (~8s/ô). Nay chụp liên tục +
>>>   so chữ ký vùng banner (không OCR), số đứng yên (độ lệch 0.0 so với >=1.1 khi đang chạy) thì OCR 1 lần (~0.2s) và đọc luôn trang từ khung đó, không đợi banner tắt: ~3.5s/lần bấm;
>>>   (b) nâng thử NGAY lúc quét (`probe_on_scan`); (c) lưu kết quả đo (mức tăng, hệ số giá, khoá ô) vào data/upgrade_state_<thiết bị>.json sau mỗi lần nâng; chạy lại/chạy tiếp thì ô nào còn khớp
>>>   (`_same_item`) dùng lại, khỏi nâng thử (`_load_state`, `_adopt`, `_save_state`).
>>> Bản 4 (21/11): (a) ĐỌC GIÁ SAI "338.7k" -> "8.7k": 2 chữ số dính nhau bị nhầm là hình tờ vé và bị cắt (`_text_mask` nay chỉ cắt thành phần cao >= 1.35 lần chữ số) - sửa đúng ~2/3 trang trong video
>>>   từng đọc sai giá (vd 439.5k -> 9.5k); (b) về ô đầu / nhảy nhiều ô: bấm mũi tên LIÊN TỤC mỗi 0.15s (`go_edge`, `jump`) rồi kiểm khoá trang, lệch thì tự xác định lại; (c) `next_item` đợi đổi ô bằng khoá rẻ (không OCR mỗi lần chụp).
>>> Bản 3 (21/11): theo ảnh người dùng gửi: danh sách ô TUYẾN TÍNH (không vòng), nút 'Kích hoạt' cũng xanh lá (không được bấm), quét hết danh sách để biết tổng số ô, ô định danh theo vị trí,
>>>   log rõ ô nào/nâng mấy lần/hiệu quả thấp nhất-cao nhất. Chi tiết ở mục 2.
>>> Bản 1 (16/10): CHƯA chạy thử trên LDPlayer thật. Viết dựa trên 5 ảnh người dùng gửi (toạ độ đo từ ảnh, neo theo nút "Tăng cấp" nên không phụ thuộc
>>> chỗ cắt ảnh) + bộ mô phỏng (`python bots/upgrade_bot.py --selftest`). LẦN ĐẦU hãy chạy chế độ TEST (chỉ đọc, KHÔNG bấm Tăng cấp) rồi xem log + ảnh `bots/debug/upgrade/`.

======================================================================================================
1) MỤC TIÊU
======================================================================================================
Có nhiều MỤC (kỹ thuật) để nâng, mỗi mục có 2 hàng nâng ("Cấp Nghiên Cứu Sơ Bộ" và "Đột Phá Chính Xác"), mỗi hàng tốn VÉ (có 3 loại vé: xanh dương / hồng /
xanh lá, mỗi mục dùng 1 loại) và khi nâng sẽ tăng thu nhập. Cần tiêu vé sao cho TỔNG thu nhập tăng nhiều nhất: luôn nâng hàng có
HIỆU QUẢ = (thu nhập tăng thêm) / (số vé tốn) cao nhất, nâng tới khi hiệu quả của nó tụt xuống bằng hàng khác thì chuyển sang hàng đó
(chi phí mỗi cấp tăng dần nên hiệu quả tự giảm dần -> các hàng tự "cân bằng" nhau). Mỗi LOẠI VÉ là 1 ngân sách riêng, cân đối giữa MỌI hàng dùng cùng loại vé.

======================================================================================================
2) CÁCH LÀM (người dùng xác nhận 16/10)
======================================================================================================
- Mức thu nhập tăng của 1 hàng CHỈ BIẾT SAU KHI NÂNG THỬ (hiện "+461.1k" ở đầu cửa sổ). Nên lượt đầu bot NÂNG THỬ mỗi hàng 1 cấp để đo (mất đúng 1 cấp vé của hàng đó,
  cấp đó vẫn được nâng thật nên không phí) rồi lập kế hoạch bằng `plan_upgrades` (tham lam theo hiệu quả, có mô hình chi phí tăng dần `growth` đo từ giá trước/sau khi nâng).
- Mỗi lần nâng đo lại mức tăng + giá mới của hàng đó; nâng tới khi hiệu quả đo được < ngưỡng cân bằng (`cutoff` của kế hoạch) thì bỏ hàng đó, lượt sau lập kế hoạch lại.
- Chỉ nâng TỪNG CẤP 1 (không tick "Nâng cấp x10" / "Nâng cấp đồng bộ" - hãy để 2 ô này KHÔNG tick). Hàng nút xám "Kích hoạt" (chưa mở) hoặc giá chữ ĐỎ (không đủ vé) thì bỏ qua.
- Đi qua các ô bằng 2 MŨI TÊN vàng hai bên cửa sổ. Danh sách là TUYẾN TÍNH, không vòng tròn (người dùng xác nhận 21/11): ô đầu KHÔNG có mũi tên trái, ô cuối KHÔNG có mũi tên phải;
  sau các ô nâng được thường có 3 ô 'Kích hoạt' (chưa mở). Ô được định danh bằng VỊ TRÍ (1 = ô đầu) chứ không bằng hình (vì có ô trùng hình minh hoạ). Bot lùi về ô đầu (`rewind`),
  đi sang phải đọc hết tới khi gặp `end_locked` (3) ô liên tiếp không còn nút 'Tăng cấp' hoặc hết mũi tên phải -> biết TỔNG số ô; các lượt nâng sau chỉ đi đúng khoảng ô có việc (tới/lui).
  Bot KHÔNG tự mở Hợp Tác Xã/chọn tab: hãy mở sẵn 1 ô bất kỳ của tab cần nâng (cửa sổ chi tiết có 2 hàng "Tăng cấp") rồi mới chạy bước; muốn nâng nhiều tab thì xếp nhiều bước + nhiều bước auto_upgrade.
- LOG (21/11): mỗi ô quét 1 dòng; bảng hàng (ô-hàng | vé | giá | tăng | hiệu quả); mỗi lượt in kế hoạch THEO LOẠI VÉ (dư bao nhiêu vé, hiệu quả THẤP NHẤT / CAO NHẤT hiện tại và ở hàng nào,
  ngưỡng biên, từng hàng nâng bao nhiêu lần); mỗi lần nâng 1 dòng (ô-hàng, nâng k/n, giá cũ -> mới, mức tăng, hiệu quả lần này/lần kế, vé còn, thấp nhất/cao nhất); cuối có TỔNG KẾT.
  Hiệu quả = thu nhập tăng thêm / số vé tốn (thu nhập trên mỗi vé); 'Ô3-dưới' = ô thứ 3 từ ô đầu, hàng dưới.

======================================================================================================
3) ĐỌC MÀN HÌNH (mọi toạ độ tính theo nút "Tăng cấp" HÀNG TRÊN, nhân tỉ lệ s = rộng_khung / 720)
======================================================================================================
- Nút: ô xanh lá 132x33 = "Tăng cấp" (bấm được), ô xám cùng cỡ = "Kích hoạt" (chưa bấm được). CẢNH BÁO (21/11): ô CHƯA MỞ nhưng đủ vé cũng hiện nút "Kích hoạt" MÀU XANH LÁ y hệt
  "Tăng cấp" (bấm là tốn vé kích hoạt, vd 69tr) -> chỉ coi là 'Tăng cấp' khi dưới nút có ô tích "Nâng cấp x10" (`_has_x10`); không có thì bot không bấm.
- Giá: số trên mỗi nút (khung `COST_BOX`), CHỮ XANH = đủ vé, CHỮ ĐỎ = thiếu vé. Số dư vé: viên thuốc tối phía trên hàng 1 (`PILL_BOX`), loại vé nhận bằng màu hình tờ vé trong viên thuốc.
- Số có đơn vị k / tr / tỷ ("630.8k", "1.3tr", "6.55tỷ"): tesseract hay RỚT dấu chấm hoặc chữ đơn vị với chữ nhỏ này, nên `read_amount` bỏ hình tờ vé, đọc nhiều biến thể rồi BỎ PHIẾU,
  chèn lại dấu chấm theo chấm nhỏ trên ảnh, và đơn vị lấy từ biến thể nào đọc ra được chữ. Đọc không chắc (thiếu đơn vị) -> trả None, bot KHÔNG đoán.
- Biết đã sang ô khác chưa: so khoá trang = dHash hình minh hoạ (`KEY_BOX`) + dải chân dung 'Đào Tạo Nhân Tài' (`STRIP_BOX`, so độ lệch xám) - `_same_item`; mũi tên có hiện không: `_arrow_visible` (đếm điểm vàng).
- Mức tăng thu nhập: đọc dòng "<tổng> +<tăng>" ở đầu cửa sổ (`GAIN_BOX`) SAU khi nâng. ĐOÁN: các trang Nhân Tài / Nghệ Sĩ chưa có ảnh sau-khi-nâng nên chưa chắc có dòng này; không đọc được
  thì mục đó coi là chưa đo (bot lưu ảnh `bots/debug/upgrade/gain_fail_*.png`, dừng nâng thử mục đó sau `gain_fail_limit` lần để không phí vé).

======================================================================================================
4) FIELD CỦA BƯỚC `auto_upgrade`
======================================================================================================
test (True = bản 23: nâng thử ĐÚNG 1 cấp mỗi hàng + đọc chỉ số + lưu lại, KHÔNG nâng theo kế hoạch; False = chạy thật), max_items (80), max_passes (5: bản 20, trước là 30), min_eff (0 = nâng tới hết vé; đơn vị thu nhập/vé), reserve (số vé giữ lại mỗi loại, 0),
max_seconds (0 = không giới hạn), cost_growth (không đặt = theo hàng: trên 1.009 / dưới 1.012 cho hàng chưa đo chính xác; đặt số thì ép dùng số đó), reserve_pct (5: chừa lại % số vé LÚC BẮT ĐẦU của từng loại vé làm sai số), account (nhãn tài khoản để tách file lưu/CSV riêng; hoặc dashboard gắn adb.account_key), gain_fail_limit (2), settle_wait (0.2s), gain_wait (4.0s: tối đa chờ số '+tăng' đứng yên),
gain_poll (0.3s: chu kỳ chụp khi chờ số đứng yên), scale (không đặt = tự đo từ nút; đặt tay thì dùng đúng số này),
skills (2: số biểu tượng kỹ năng dùng ở kiểu Nuôi dưỡng Nghệ Sĩ - tối đa 5), rewind (True: lùi về ô đầu trước khi quét; kiểu xoay vòng bỏ qua), end_locked (3: số ô liên tiếp không còn 'Tăng cấp' thì coi là hết danh sách),
probe_on_scan (True: nâng thử 1 cấp mỗi hàng NGAY khi quét tới ô đó, khỏi đi lại dò), resume (bản 24: mặc định True khi chạy thật = dùng lại mức tăng đã lưu, False khi TEST = đo lại), state_file (mặc định None = chạy thật và TEST đều tự lưu vào bots/upgrade_data/upgrade_state_<thiết bị>__<màn hình>.json; đặt đường dẫn thì lưu vào đó; "" = không lưu),
max_age_hours (0 = không giới hạn tuổi của kết quả đã lưu),
use_x10 (True: nâng >= x10_min cấp thì tích 'Nâng cấp x10', bấm k lần = +10k cấp rồi BỎ TÍCH bấm lẻ phần dư), x10_min (10), press_gap (0.2s: khoảng cách giữa 2 lần bấm 'Tăng cấp' liên tiếp),
data_file (mặc định bots/upgrade_data/upgrade_data_<thiết bị>__<màn hình>.csv: mỗi lần nâng 1 dòng - cấp, giá trước/sau, số dư, vé tốn, mức tăng, hệ số giá; "" = không ghi),
per_item (không đặt = tự bật ở Duyên Phận: nâng NGAY từng nghệ sĩ khi quét tới, vì mỗi nghệ sĩ có xu riêng; True/False = ép),
x10_tol (0.05: lệch giá x10 thật so với giá tính >= 5% thì đo lại công thức + tính lại số cấp trước khi bấm x10),
cost_model ("auto": tự nhận hàng nghệ sĩ; "ruong": ép công thức hình học cho mọi hàng; "nghesi": ép công thức nghệ sĩ - hàng trên bậc thang, hàng dưới bậc 3),
nav_gap (0.15s: khoảng cách giữa 2 lần bấm mũi tên khi bấm LIÊN TỤC - về ô đầu / nhảy nhiều ô; 0.1-0.2s là được), burst (4: số lần bấm liên tục giữa 2 lần kiểm tra còn mũi tên không),
gain_delay (1.6; bước > file templates/upgrade/gain_delay.txt > mặc định: bản 21 - giây từ lúc bấm xong 'Tăng cấp' đến lúc chụp ảnh DUY NHẤT để đọc '+tăng'; xem `gain_last.jpg` trong thư mục debug để căn), tpl_dir (bản 21: thư mục ảnh mẫu; mặc định <gốc dự án>/templates/upgrade), num_ext_l / num_ext_r (40 / 16: bản 21b - px khung 720 mở rộng vùng tìm icon vé sang trái/phải hộp đọc số),
tab (bản 25: tên phòng, vd "tam_nam_4" - đặt thì file kết quả mang tên đó), open_taps (bản 25: [[x, y], ...] ở khung 720x1280, chỉ bấm khi KHÔNG thấy cửa sổ chi tiết),
arrow_dx / arrow_dy (186 / -173: vị trí mũi tên PHẢI so với nút Tăng cấp hàng trên, ở khung 720 rộng; mũi tên trái = -345), debug (False).
"""

import os as _os
import sys as _sys
if __package__ in (None, ""):   # chạy trực tiếp `python bots/upgrade_bot.py`: thêm thư mục gốc để import được bots.* và module gốc
    _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from bots import debug_path, debug_images_enabled, upgrade_data_dir
import base64
import csv
import glob
import hashlib
import heapq
import json
import math
import os
import re
import sys
import threading
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

REF_W = 720

# ---- khung đọc, toạ độ (dx1, dy1, dx2, dy2) so với GÓC TRÁI-TRÊN nút "Tăng cấp" HÀNG TRÊN, ở khung rộng 720 (đo từ ảnh người dùng gửi) ----
BTN_W, BTN_H = 132, 33
ROW_GAP = 123                                   # khoảng cách dọc giữa nút hàng trên và nút hàng dưới
COST_BOX = (-30, -36, 142, -5)                  # giá, tính từ nút CỦA CHÍNH HÀNG ĐÓ
PILL_BOX = (16, -70, 124, -45)                  # số dư vé (viên thuốc tối), tính từ nút hàng TRÊN
ICON_BOX = (16, -70, 60, -45)                   # hình tờ vé trong viên thuốc
KEY_BOX = (-276, -420, -172, -336)              # hình minh hoạ của mục (để nhận biết đang ở mục nào)
GAIN_BOX = (-135, -469, 85, -440)               # dòng "<tổng thu nhập> +<tăng>" ở banner "Tăng Thu Nhập" đè lên đầu cửa sổ (bản 2: đo lại từ video quay thật)
STRIP_BOX = (-282, -248, 145, -85)              # dải chân dung \"Đào Tạo Nhân Tài\" (mỗi ô 1 bộ khác nhau) - dùng nhận biết ô, tránh banner đè lên tiêu đề
BANNER_BOX = (-120, -495, 100, -440)            # vùng banner xanh ngọc \"Tăng Thu Nhập\" (có banner = còn hoạt ảnh)
X10_BOX = (20, 8, 190, 38)                      # (dx1, dy1, dx2, dy2) so với GÓC TRÁI-DƯỚI nút: ô tích + chữ \"Nâng cấp x10\" (chỉ có ở hàng 'Tăng cấp', KHÔNG có ở 'Kích hoạt')
ARROW_R = (186, -173)                           # tâm mũi tên phải (so với góc trái-trên nút hàng trên)
ARROW_L = (-345, -173)


@dataclass(frozen=True)
class Layout:
    """Một KIỂU màn hình nâng cấp. Mọi toạ độ (dx, dy...) tính từ GÓC TRÁI-TRÊN nút 'Tăng cấp' HÀNG TRÊN, ở khung rộng 720 (riêng cost_box: từ nút CỦA HÀNG ĐÓ;
    x10_box / x10_tap: từ nút của hàng đó). Bot tự nhận kiểu màn hình theo vị trí các nút 'Tăng cấp' (`detect_layout`) - 1 file bot dùng cho mọi kiểu."""
    id: str
    label: str
    auto_scale: bool                                    # True: tỉ lệ lấy từ cỡ nút (kiểu Ruộng Đồng cũ); False: tỉ lệ = rộng khung / 720
    expect: Tuple[Tuple[int, int], ...]                 # góc trái-trên các nút 'Tăng cấp' mong đợi (px, khung 720) - dùng nhận kiểu + gán hàng
    cost_box: Tuple[float, float, float, float]
    pill_box: Optional[Tuple[float, float, float, float]]   # số dư vé; None = số dư nằm cùng dòng giá ('số dư/giá')
    icon_box: Tuple[float, float, float, float]         # hình vé (để nhận LOẠI vé)
    key_box: Tuple[float, float, float, float]          # hình nhận ô (chân dung/hình minh hoạ)
    strip_box: Tuple[float, float, float, float]        # dải chân dung nhân tài/nghệ sĩ (mỗi ô khác nhau)
    x10_box: Tuple[float, float, float, float]          # ô tích + chữ 'x10' (chỉ nút 'Tăng cấp' mới có)
    x10_tap: Tuple[float, float]                        # tâm ô tích x10
    arrow_r: Tuple[float, float]
    arrow_l: Tuple[float, float]
    row_gap: float = 0.0
    slash: bool = False                                 # giá hiện dạng 'số dư/giá' (vd 17.99tr/45.15k)
    plain_cost: bool = False                            # giá có thể là số nguyên không đơn vị (vd 2200)
    pill_light: bool = True                             # chữ số dư sáng trên nền tối
    banner_box: Optional[Tuple[float, float, float, float]] = None   # kiểu cũ: banner theo nút; None = dùng vị trí CỐ ĐỊNH trên màn hình (BANNER_ABS/GAIN_ABS)
    circular: bool = False                              # danh sách ô XOAY VÒNG (ô cuối bấm tiếp = về ô đầu, mũi tên luôn hiện): không lùi về ô đầu, phát hiện quay vòng để dừng
    slots: Tuple[Tuple[float, float], ...] = ()         # tâm các biểu tượng kỹ năng (ô 1, 2...) so với góc trái-trên nút: phải bấm chọn mới hiện giá/nút của ô đó
    slot_ring: Tuple[float, float] = (50.0, 62.0)       # vòng sáng quanh biểu tượng ĐANG CHỌN (bán kính trong/ngoài) để biết ô nào đang được chọn
    has_x10: bool = True                                # False: màn KHÔNG có ô x10 (Duyên Phận: có nút cam 'Nâng cấp tất cả') -> chỉ bấm lẻ, không tích/bỏ tích x10
    marker_box: Optional[Tuple[float, float, float, float]] = None   # kiểu không có x10: vùng (so với góc trái-trên nút) phải có nút CAM 'Nâng cấp tất cả' thì nút xanh mới là 'Tăng cấp' (không có = 'Kích hoạt')
    tol: float = 20.0                                   # sai số px (khung 720) khi khớp nút 'Tăng cấp' mong đợi để nhận kiểu
    btn_w: Optional[float] = None                       # bề rộng nút 'Tăng cấp' (px khung 720) - có thì dùng để loại kiểu khác có vị trí nút gần giống
    icon_hsv: Optional[Tuple[int, int, int, int]] = None   # bản 22: (H min, H max, S min, V min) màu icon xu/vé ngay trước số -> tìm icon bằng MÀU (không cần ảnh mẫu) để cắt số bắt đầu ngay sau icon, dù số dài/ngắn


# Kiểu 1 - Ruộng Đồng (Hợp Tác Xã): giấy da, 2 hàng, số dư ở viên thuốc phía trên (đo trên video + ảnh người dùng).
LAYOUT_A = Layout(
    id="ruong", label="Ruộng Đồng", auto_scale=True, expect=((453, 786), (453, 940)),
    cost_box=COST_BOX, pill_box=PILL_BOX, icon_box=ICON_BOX, key_box=KEY_BOX, strip_box=STRIP_BOX,
    x10_box=(20, 41, 190, 71), x10_tap=(29.6, 51.4), arrow_r=ARROW_R, arrow_l=ARROW_L, row_gap=ROW_GAP, banner_box=BANNER_BOX)
# Kiểu 2 - Nhà tắm: khung hồng, 2 hàng, giá là SỐ NGUYÊN (vd 2200), số dư ở góc phải trên (đo trên ảnh 720x1280 người dùng gửi 22/11).
LAYOUT_B = Layout(
    id="nhatam", label="Nhà tắm", auto_scale=False, expect=((480, 769), (480, 928)),
    cost_box=(25, -47, 145, -1), pill_box=(70, -601, 182, -581), icon_box=(30, -42, 72, -5),
    key_box=(-400, -569, -210, -319), strip_box=(-420, -229, 175, -69),
    x10_box=(2, 49, 168, 79), x10_tap=(25, 63), arrow_r=(194, -249), arrow_l=(-442, -249), row_gap=159, plain_cost=True)
# Kiểu 3 - Nuôi dưỡng Nghệ Sĩ: sổ tay, 1 hàng (kỹ năng đang chọn), giá hiện 'số dư/giá', ô x10 nằm BÊN TRÁI nút.
LAYOUT_C = Layout(
    id="nuoiduong", label="Nuôi dưỡng Nghệ Sĩ", auto_scale=False, expect=((504, 950),),
    cost_box=(-52, -44, 136, -8), pill_box=None, icon_box=(-51, -42, -20, -9),
    key_box=(-129, -505, -19, -395), strip_box=(-424, -630, 146, -260),
    x10_box=(-152, 10, -18, 38), x10_tap=(-136, 24), arrow_r=(174, -358), arrow_l=(-467, -358), slash=True, plain_cost=True,
    circular=True, slots=((-358, -175), (-240, -175), (-124, -175), (-9, -175), (106, -175)))
# Kiểu 4 - Duyên Phận (Nuôi dưỡng Nghệ Sĩ, tab 'Duyên Nhân Tài Phận'): 2 hàng (trên/dưới) của CÙNG 1 nghệ sĩ, giá 'số dư/giá' (số dư = xu RIÊNG của nghệ sĩ đó),
# KHÔNG có ô x10 mà có nút cam 'Nâng cấp tất cả' bên trái nút 'Tăng cấp'. Tọa độ đo trên ảnh 720x1280 (27/11): nút (473,794) và (473,933), cỡ 111x36.
LAYOUT_D = Layout(
    id="duyenphan", label="Duyên Phận (Nuôi dưỡng Nghệ Sĩ)", auto_scale=False, expect=((473, 794), (473, 933)),
    cost_box=(-8, -36, 128, -6), pill_box=None, icon_box=(-37, -34, -8, -6),
    key_box=(-98, -379, 12, -269), strip_box=(-210, -472, 150, -372),
    x10_box=(0, 0, 1, 1), x10_tap=(0, 0), arrow_r=(217, -200), arrow_l=(-441, -204), row_gap=139, slash=True,
    circular=True, has_x10=False, marker_box=(-126, 2, -12, 34), tol=12.0, btn_w=111.0, icon_hsv=(85, 110, 60, 150))
LAYOUTS: Tuple[Layout, ...] = (LAYOUT_A, LAYOUT_B, LAYOUT_C, LAYOUT_D)
LAYOUT_BY_ID = {l.id: l for l in LAYOUTS}


def _slot_glow(frame, top, s, lay) -> List[float]:
    """Với mỗi biểu tượng kỹ năng: tỉ lệ điểm vàng sáng trong vòng quanh nó. Biểu tượng ĐANG CHỌN có vòng sáng (đo: 0.51-0.52), không chọn <= 0.03."""
    H, W = frame.shape[:2]
    r0, r1 = lay.slot_ring[0] * s, lay.slot_ring[1] * s
    out = []
    for sx, sy in lay.slots:
        cx, cy = int(top[0] + sx * s), int(top[1] + sy * s)
        R = int(r1) + 2
        ya, yb, xa, xb = max(0, cy - R), min(H, cy + R), max(0, cx - R), min(W, cx + R)
        if yb <= ya or xb <= xa:
            out.append(0.0)
            continue
        yy, xx = np.mgrid[ya:yb, xa:xb]
        ring = (np.hypot(xx - cx, yy - cy) >= r0) & (np.hypot(xx - cx, yy - cy) <= r1)
        hsv = cv2.cvtColor(frame[ya:yb, xa:xb], cv2.COLOR_BGR2HSV)
        gold = (hsv[..., 0] >= 12) & (hsv[..., 0] <= 32) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 200)
        out.append(float((gold & ring).sum()) / max(1, int(ring.sum())))
    return out


def _selected_slot(frame, top, s, lay, n=None) -> Optional[int]:
    g = _slot_glow(frame, top, s, lay)
    if n:
        g = g[:n]
    if not g or max(g) < 0.25:
        return None
    return int(np.argmax(g))


def _popup_open(frame) -> bool:
    """Bản 21e: có cửa sổ phụ tối (vd 'Cách Nhận' khi bấm Tăng cấp lúc thiếu xu) đè lên sổ tay? Vùng giữa sổ tay (x130-590, y300-330 và y990-1000 ở khung 720x1280) sáng giấy kem (V ~ 230) bình thường, bị cửa sổ phụ làm tối (V ~ 70-90)."""
    H, W = frame.shape[:2]
    k = W / REF_W
    v = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)[..., 2]
    def med(x1, y1, x2, y2):
        a = v[int(y1 * k):int(y2 * k), int(x1 * k):int(x2 * k)]
        return float(np.median(a)) if a.size else 255.0
    return med(130, 300, 590, 330) < 130 and med(100, 990, 620, 1000) < 130


def _ink_red(crop) -> bool:
    """Bản 21e: chữ 'số dư/giá' ĐỎ rõ rệt (thiếu xu)? Chặt hơn `_ink_green`: cần nhiều điểm đỏ và ít nhất gấp 3 lần điểm xanh (đọc sai chữ số nhưng chữ đỏ -> vẫn coi thiếu xu, không bấm)."""
    if crop is None or crop.size == 0:
        return False
    w = crop.shape[1]
    hsv = cv2.cvtColor(crop[:, int(w * 0.30):], cv2.COLOR_BGR2HSV)
    m = (hsv[..., 1] > 60) & (hsv[..., 2] < 235)
    h = hsv[..., 0][m]
    red = int(((h < 12) | (h >= 160)).sum())
    green = int(((h >= 45) & (h < 100)).sum())
    return red >= 12 and red >= 3 * green


def detect_layout(frame) -> Optional[Layout]:
    """Nhận kiểu màn hình theo vị trí các nút 'Tăng cấp' (xanh lá) đo được: kiểu nào khớp nhiều nút mong đợi nhất. Không thấy nút nào khớp -> None."""
    k = frame.shape[1] / REF_W
    btns = find_buttons(frame, k)
    best, best_key = None, (0, 0.0)
    for lay in LAYOUTS:
        tol = lay.tol * k
        sc, dist = 0, 0.0
        for ex, ey in lay.expect:
            ds = [abs(b[0] - ex * k) + abs(b[1] - ey * k) for b in btns
                  if abs(b[0] - ex * k) <= tol and abs(b[1] - ey * k) <= tol and (lay.btn_w is None or abs(b[2] - lay.btn_w * k) <= 12 * k)]
            if ds:
                sc += 1
                dist += min(ds)
        key = (sc, -dist)                                    # bản 17: nhiều nút khớp hơn thắng; hoà thì kiểu có nút GẦN vị trí mong đợi hơn (Duyên Phận ~ Ruộng Đồng chỉ cách 20px)
        if sc > 0 and (best is None or key > best_key):
            best, best_key = lay, key
    return best


_UNIT = {"k": 1e3, "tr": 1e6, "ty": 1e9}
_UNIT_NAME = {"k": "k", "tr": "tr", "ty": "tỷ"}
_ALLOW = "0123456789.+ktrỷy"
S_UP = 4                                        # phóng to khi tách chữ


# ----------------------------------------------------------------------------
# 1) Số có đơn vị
# ----------------------------------------------------------------------------
def parse_amount(text) -> Optional[float]:
    """'630.8k' -> 630800, '1.3tr' -> 1.3e6, '6.55tỷ' -> 6.55e9, '650000' -> 650000, '+461.1k' -> 461100. Không hiểu -> None."""
    if text is None:
        return None
    t = str(text).strip().lower().replace(",", ".").replace(" ", "").replace("đ", "")
    t = t.lstrip("+")
    t = t.replace("tỷ", "ty").replace("tỉ", "ty").replace("ỷ", "y")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(k|tr|ty)?", t)
    if not m:
        return None
    v = float(m.group(1))
    if m.group(2):
        v *= _UNIT[m.group(2)]
    return v


def format_amount(v: Optional[float]) -> str:
    if v is None:
        return "?"
    a = abs(v)
    for unit, mul in (("tỷ", 1e9), ("tr", 1e6), ("k", 1e3)):
        if a >= mul:
            return f"{v / mul:.4g}" + unit
    return f"{v:.0f}"


# ----------------------------------------------------------------------------
# 2) Đọc số bằng tesseract (bỏ hình vé, bỏ phiếu, chèn lại dấu chấm)
# ----------------------------------------------------------------------------
@dataclass
class Amount:
    raw: str = ""
    mant: str = ""
    unit: Optional[str] = None                  # 'k' | 'tr' | 'ty' | None
    value: Optional[float] = None
    green: Optional[bool] = None                # màu chữ: True = xanh (đủ vé), False = đỏ (thiếu), None = không rõ


def _tess(img, psm=7, allow=_ALLOW):
    try:
        import pytesseract
        return pytesseract.image_to_string(img, config=f"--psm {psm} -c tessedit_char_whitelist={allow}").strip().rstrip(".")      # dấu chấm cuối là nhiễu (vd '+50.58k.')
    except Exception:
        return ""


def _text_mask(crop, light_on_dark=False, s_up=S_UP, drop_icon=True):
    """Mặt nạ chữ (255 = mực) đã phóng s_up lần, bỏ hình tờ vé (thành phần lớn nhất bên trái) + đường viền; None nếu không có chữ."""
    if crop is None or crop.size == 0:
        return None
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, None, fx=s_up, fy=s_up, interpolation=cv2.INTER_CUBIC)
    flag = cv2.THRESH_BINARY if light_on_dark else cv2.THRESH_BINARY_INV
    _, b = cv2.threshold(g, 0, 255, flag + cv2.THRESH_OTSU)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(b)
    cut = 0
    if drop_icon:
        # chiều cao chữ số điển hình (trung vị các thành phần cao >= 10*s_up) -> hình tờ vé cao hơn hẳn (~1.7 lần). Chỉ xét thành phần cao >= 1.35 lần chữ số:
        # 2 chữ số DÍNH nhau (vd "33" rộng 90 ở s_up=4) từng bị nhầm là hình tờ vé -> cắt mất "33" của "338.7k" thành "8.7k" (lỗi 21/11)
        hs = sorted(int(st[i][3]) for i in range(1, nl) if st[i][3] >= 10 * s_up and st[i][4] >= 30 * s_up)
        typ = hs[len(hs) // 2] if len(hs) >= 3 else 0
        for i in range(1, nl):
            x, y, w, h, a = st[i]
            if w >= 18 * s_up and h >= 14 * s_up and a > 150 * s_up * s_up / 4 and (h >= (1.35 * typ if typ else 20 * s_up)):     # bản 26: ít hơn 3 thành phần thì chỉ coi là tờ vé khi CAO >= 20px (chữ số ~15px) - '34' dính nhau từng bị xoá trắng cả số 3400
                cut = max(cut, x + w)
        b[:, :cut] = 0
        nl, lab, st, _ = cv2.connectedComponentsWithStats(b)
    for i in range(1, nl):
        x, y, w, h, a = st[i]
        if h > 26 * s_up or w > 40 * s_up or a < 6 * s_up or (h <= 2 * s_up and w >= 8 * s_up):
            b[lab == i] = 0
    ys, xs = np.where(b > 0)
    if len(xs) == 0:
        return None
    return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _dot_digits_left(mask, s_up=S_UP) -> Optional[int]:
    """Tìm CHẤM THẬP PHÂN (blob nhỏ ~2x2 sát đường chân chữ); trả số chữ số bên trái chấm, None nếu không thấy."""
    nl, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    bottom = mask.shape[0]
    for i in range(1, nl):
        x, y, w, h, a = st[i]
        if w <= 4 * s_up and h <= 4 * s_up and a >= 2 * s_up and y + h >= bottom - 3 * s_up and x > 3 * s_up:
            return max(1, int(round((x / s_up) / 8.5)))
    return None


def _split(cand: str):
    m = re.match(r"^(\+?)(\d[\d.]*)([a-zỷ]*)$", cand)
    if not m:
        return None
    mant = m.group(2).strip(".")
    suf = m.group(3)
    unit = None
    if "k" in suf:
        unit = "k"
    elif "y" in suf or "ỷ" in suf:
        unit = "ty"
    elif "t" in suf or "r" in suf:
        unit = "tr"
    return mant, unit


def _vote(cands: List[str], dot_left: Optional[int]) -> Tuple[str, Optional[str]]:
    """Gộp nhiều lần đọc: chữ số = chuỗi phổ biến nhất (hoà thì ngắn hơn), đơn vị = đơn vị đọc ra được nhiều nhất, dấu chấm = từ ảnh nếu OCR rớt."""
    sp = [x for x in (_split(c) for c in cands) if x]
    if not sp:
        return "", None
    digs: Dict[str, int] = {}
    dotpos: Dict[Tuple[str, int], int] = {}
    units: Dict[str, int] = {}
    for mant, unit in sp:
        d = mant.replace(".", "")
        if not d:
            continue
        digs[d] = digs.get(d, 0) + 1
        if "." in mant:
            k = (d, mant.index("."))
            dotpos[k] = dotpos.get(k, 0) + 1
        if unit:
            units[unit] = units.get(unit, 0) + 1
    if not digs:
        return "", None
    best = sorted(digs.items(), key=lambda kv: (-kv[1], len(kv[0])))[0][0]
    pos = None
    for (d, p), n in sorted(dotpos.items(), key=lambda kv: -kv[1]):
        if d == best:
            pos = p
            break
    if pos is None and dot_left is not None and 0 < dot_left < len(best):
        pos = dot_left
    mant = best if pos is None else best[:pos] + "." + best[pos:]
    unit = sorted(units.items(), key=lambda kv: -kv[1])[0][0] if units else None
    return mant, unit


def _ink_green(crop, light_on_dark) -> Optional[bool]:
    """Chữ xanh (đủ vé) hay đỏ (thiếu vé)? Lấy hue các điểm chữ bão hoà ở nửa PHẢI khung (tránh hình tờ vé bên trái)."""
    if light_on_dark:
        return True
    w = crop.shape[1]
    hsv = cv2.cvtColor(crop[:, int(w * 0.42):], cv2.COLOR_BGR2HSV)
    m = (hsv[..., 1] > 60) & (hsv[..., 2] < 215)
    h = hsv[..., 0][m]
    if len(h) < 8:
        return None
    red = int(((h < 12) | (h >= 160)).sum())
    green = int(((h >= 45) & (h < 100)).sum())
    if max(red, green) < 8:
        return None
    return green > red


_OCR_CACHE: Dict[tuple, object] = {}


def _cached(fn, crop, *args):
    """Ảnh ô số y hệt lần trước -> trả kết quả cũ, khỏi gọi tesseract lại."""
    if crop is None or crop.size == 0:
        return fn(crop, *args)
    key = (fn.__name__, crop.shape, hashlib.md5(crop.tobytes()).digest()) + args
    if key not in _OCR_CACHE:
        if len(_OCR_CACHE) >= 500:
            _OCR_CACHE.clear()
        _OCR_CACHE[key] = fn(crop, *args)
    return _OCR_CACHE[key]


def read_amount(crop, light_on_dark=False, thorough=False, plain=False) -> Amount:
    """Đọc 1 số có đơn vị trong khung `crop` (BGR). `thorough` = nhiều biến thể hơn (dùng cho dòng mức tăng khó đọc)."""
    out = Amount()
    variants = [(4, 0, 7), (5, 1, 7), (5, 0, 8), (4, 1, 7)] if not thorough else \
        [(4, 0, 7), (5, 1, 7), (5, 0, 8), (4, 1, 7), (6, 1, 7), (3, 0, 7), (5, 1, 13), (6, 0, 8), (4, 0, 13)]
    cands: List[str] = []
    dot_left = None
    for s_up, blur, psm in variants:
        mask = _text_mask(crop, light_on_dark, s_up)
        if mask is None:
            continue
        if dot_left is None:
            dot_left = _dot_digits_left(mask, s_up)
        img = 255 - mask
        if blur:
            img = cv2.GaussianBlur(img, (0, 0), 1.0)
        img = cv2.copyMakeBorder(img, 16, 16, 24, 24, cv2.BORDER_CONSTANT, value=255)
        c = _tess(img, psm).replace(" ", "")
        if c:
            cands.append(c)
        if cands and cands.count(cands[-1]) >= 5:        # đa số 5/9 đã rõ -> khỏi chạy nốt
            break
        if not thorough and len(cands) >= 2:
            a, b = _vote(cands[:1], dot_left), _vote(cands[1:2], dot_left)
            if a[1] and a == b:                 # 2 lần đọc đầu giống hệt và có đơn vị -> chắc
                break
    out.raw = "|".join(cands)
    if plain and cands:                                     # giá số nguyên không đơn vị (Nhà tắm): chuỗi toàn chữ số phổ biến nhất; không phục hồi 'dấu chấm' (dễ nhầm nhiễu thành 22.00)
        best = max(set(cands), key=cands.count)
        if re.fullmatch(r"\d{1,6}", best) and cands.count(best) >= max(2, len(cands) // 2):
            out.mant, out.unit, out.value = best, None, float(best)
            out.green = _ink_green(crop, light_on_dark)
            return out
    mant, unit = _vote(cands, dot_left)
    if plain and not unit:
        mant = mant.replace(".", "")                        # số nguyên: 'chấm' là nhiễu ('34.00' làm giá thành '?')
    out.mant, out.unit = mant, unit
    if mant and unit and mant.isdigit() and len(mant) > 3 and not plain:
        # Bản 17: game luôn hiện tối đa 3 chữ số trước dấu chấm (444.6k, 4.446tr). '4446k' = RỚT DẤU CHẤM (444.6k bị đọc thành 4.446tr, gấp 10 lần) -> KHÔNG tin,
        # trả value=None để người gọi đọc kỹ lại (thorough) / đọc lại ở lần bấm sau.
        out.value = None
        out.green = _ink_green(crop, light_on_dark)
        return out
    if mant and unit:
        out.value = parse_amount(mant + unit)
    elif plain and mant and mant.isdigit() and not unit:
        out.value = float(mant)                             # giá số nguyên không đơn vị (vd 2200 ở Nhà tắm)
    out.green = _ink_green(crop, light_on_dark)
    return out


def _int_digits(crop) -> Optional[np.ndarray]:
    """Bản 26: ảnh chỉ còn các CHỮ SỐ của giá (chữ xanh lá hoặc đỏ, cao 12-28px), bỏ tờ vé / đường kẻ / nền."""
    if crop is None or crop.size == 0:
        return None
    g = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    hsv = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2HSV), (b.shape[1], b.shape[0]), interpolation=cv2.INTER_NEAREST)
    green, red = [], []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not 48 <= h <= 112:
            continue
        m = lab == i
        hue, sat = hsv[..., 0][m], hsv[..., 1][m]
        if np.mean((hue >= 45) & (hue <= 90) & (sat >= 30)) > 0.5:
            green.append(i)
        elif np.mean(((hue <= 8) | (hue >= 170)) & (sat >= 60)) > 0.5:
            red.append(i)
    ids = green if len(green) >= len(red) else red
    if not ids:
        return None
    keep = np.where(np.isin(lab, ids), 255, 0).astype(np.uint8)
    ys, xs = np.where(keep > 0)
    return keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def read_int_price(crop) -> Optional[float]:
    """Bản 26: giá SỐ NGUYÊN (Nhà tắm: 750, 3400). 2 cỡ chữ phải ra CÙNG một số; có chữ 'k' hoặc không chắc -> None (người gọi đọc theo cách cũ)."""
    t = _int_digits(crop)
    if t is None:
        return None
    got = []
    for size in (32, 48):
        f = size / float(t.shape[0])
        im = cv2.resize(t, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        im = cv2.copyMakeBorder(255 - im, 14, 14, 20, 20, cv2.BORDER_CONSTANT, value=255)
        got.append(_tess(im, 7, "0123456789.ktr"))
    if got[0] != got[1] or not re.fullmatch(r"[1-9]\d{1,3}", got[0]):
        return None
    return float(got[0])


_ALLOW_SLASH = _ALLOW + "/"


def _parse_pair(c: str):
    """'17.99tr/45.15k' (hoặc '17.99tr45.15k' khi OCR rớt dấu /) -> (số dư, giá). Không hiểu -> None."""
    c = c.replace(" ", "")
    parts = c.split("/") if "/" in c else None
    if parts is None:
        m = re.match(r"^(\d[\d.]*(?:tr|ty|k))(\d[\d.]*(?:tr|ty|k|)?)$", c)
        parts = [m.group(1), m.group(2)] if m else None
    if not parts or len(parts) != 2:
        return None
    out = []
    for part in parts:
        sp = _split(part)
        if not sp:
            return None
        mant, unit = sp
        v = parse_amount(mant + (unit or "")) if (unit or mant.isdigit()) else None
        if v is None:
            return None
        out.append(v)
    return out[0], out[1]


def read_pair(crop, thorough=False):
    """Đọc dòng 'số dư/giá' (kiểu Nuôi dưỡng Nghệ Sĩ). Trả (số dư, giá) hoặc (None, None)."""
    variants = [(4, 0, 7), (5, 1, 7), (5, 0, 8), (4, 1, 7)] if not thorough else \
        [(4, 0, 7), (5, 1, 7), (5, 0, 8), (4, 1, 7), (6, 1, 7), (3, 0, 7), (6, 0, 8)]
    got: List[Tuple[float, float]] = []
    with_unit: List[Tuple[float, float]] = []       # các lần đọc mà GIÁ còn đơn vị k/tr/tỷ
    for s_up, blur, psm in variants:
        mask = _text_mask(crop, False, s_up)
        if mask is None:
            continue
        img = 255 - mask
        if blur:
            img = cv2.GaussianBlur(img, (0, 0), 1.0)
        img = cv2.copyMakeBorder(img, 16, 16, 24, 24, cv2.BORDER_CONSTANT, value=255)
        txt = _tess(img, psm, _ALLOW_SLASH).replace(" ", "")
        pr = _parse_pair(txt)
        if pr:
            got.append(pr)
            if re.search(r"(k|tr|ty)$", txt):
                with_unit.append(pr)
                if not thorough and with_unit.count(pr) >= 2:       # giá không đơn vị KHÔNG được chốt sớm ('1tr' rớt 'tr' thành 1)
                    return pr
    if not got:
        return None, None
    pool = with_unit or got
    return max(set(pool), key=pool.count)


def _gain_of(c: str):
    m = re.match(r"^.*?\+(\d[\d.]*)([a-zỷ]*)$", c)
    if not m:
        return None
    mant, unit = _split(m.group(1) + m.group(2)) or (None, None)
    return (mant, unit) if mant else None


def _gain_segment_r(box):
    """Cắt riêng phần '+<tăng>' (chữ xanh nhạt) khỏi dòng '<tổng> +<tăng>' của banner \"Tăng Thu Nhập\" (tổng = chữ VÀNG, nền xanh ngọc).
    Banner nền xanh ngọc, chữ nhạt -> kênh ĐỎ (R) tách chữ rõ nhất (nền R thấp, chữ R cao), xám/Otsu thì chữ xanh nhạt chìm vào nền.
    Trả ảnh 3 kênh (kênh R nhân 3) đã cắt đúng đoạn '+<tăng>', hoặc None nếu không thấy."""
    if box is None or box.size == 0:
        return None
    up = 3
    big = cv2.resize(box, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    _, b = cv2.threshold(big[..., 2], 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(b)
    yellow, other = [], []
    gain_boxes = []
    for i in range(1, nl):
        x, y, w, h, a = [int(v) for v in st[i]]
        if h < 10 * up or h > 36 * up or w > 40 * up or a < 25 * up:
            continue
        hue = float(np.median(hsv[..., 0][lab == i]))
        (yellow if hue < 40 else other).append((x, w))
        gain_boxes.append((x, w, y, h))
    if not other:
        return None
    left = max((x + w for x, w in yellow), default=0)
    gain = [(x, w) for x, w in other if x >= left - 3]
    if not gain:
        return None
    x0 = max(0, min(x for x, _ in gain) // up - 3)
    x1 = min(box.shape[1], max(x + w for x, w in gain) // up + 4)
    if x1 - x0 < 8:
        return None
    # cắt SÁT dòng chữ theo chiều dọc: mảnh chữ trắng của tiêu đề 'Tăng Thu Nhập' nằm sát mép trên hộp, có nền tối (Nuôi dưỡng) thì Otsu bị kéo lên cao
    # làm chữ xám của '+50.58k' mất nét (OCR chỉ ra '+50.5.', lỗi 24/11)
    gy = [(y, h) for (x, _w, y, h) in gain_boxes if x >= left - 3]
    y0 = max(0, min(y for y, _ in gy) // up - 2)
    y1 = min(box.shape[0], max(y + h for y, h in gy) // up + 3)
    if y1 - y0 < 8:
        y0, y1 = 0, box.shape[0]
    r = box[y0:y1, x0:x1, 2]
    return cv2.merge([r, r, r])


def _gain_segment_rb(box):
    """Bản 15: tách '+<tăng>' bằng độ chênh R-B có LỌC NỀN (top-hat) thay vì Otsu trên kênh R.
    Lỗi 27/11 (Nhà tắm): chữ '+129.3k' / '+77.59k' xanh nhạt mờ trên nền ngọc sáng dần sang phải -> kênh R chữ ~ nền, Otsu chỉ giữ lại '+' (gain_fail_*.png).
    Chữ (vàng = tổng, xanh nhạt = tăng) luôn có R-B CAO HƠN nền ngọc (R thấp, B cao) cả khi mờ; trừ nền cục bộ (opening) -> chữ sáng, nền ~0.
    Trả ảnh 3 kênh (chữ sáng/nền tối, kích thước 1x) đã cắt đúng đoạn '+<tăng>', hoặc None."""
    if box is None or box.size == 0:
        return None
    up = 3
    big = cv2.resize(box, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    f = big[..., 2].astype(np.float32) - big[..., 0].astype(np.float32)
    bg = cv2.morphologyEx(f, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    th = np.clip(f - bg, 0, 255)
    if float(th.max()) < 40:
        return None
    b = (th > max(30.0, 0.18 * float(np.percentile(th, 99.5)))).astype(np.uint8)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(b)
    comps = []
    for i in range(1, nl):
        x, y, w, h, a = [int(v) for v in st[i]]
        if h < 10 * up or h > 36 * up or w > 40 * up or a < 20 * up:
            continue
        comps.append((x, y, w, h, float(th[lab == i].mean()), i))
    if len(comps) < 2:
        return None
    # tổng (vàng) sáng nhất; phần '+<tăng>' = các thành phần nằm bên phải thành phần vàng cuối cùng
    top = max(c[4] for c in comps)
    yellow = [c for c in comps if c[4] >= 0.72 * top]
    left = max((c[0] + c[2] for c in yellow), default=0)
    gain = [c for c in comps if c[0] >= left - 3 and c not in yellow]
    if not gain:
        return None
    gain.sort(key=lambda c: c[0])
    if len(gain) >= 3:                                           # bỏ dấu '+' (thấp hơn chữ số): '+' mờ dính vào số '1' -> OCR đọc '+1' thành '4' (129.3k -> 429.3k, lỗi 27/11)
        hs = sorted(c[3] for c in gain[1:])
        if gain[0][3] < 0.85 * hs[len(hs) // 2]:
            gain = gain[1:]
    x0 = max(0, min(c[0] for c in gain) // up - 3)
    x1 = min(box.shape[1], max(c[0] + c[2] for c in gain) // up + 4)
    y0 = max(0, min(c[1] for c in gain) // up - 2)
    y1 = min(box.shape[0], max(c[1] + c[3] for c in gain) // up + 3)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    ids = [c[5] for c in gain]
    gx0, gx1 = min(c[0] for c in gain), max(c[0] + c[2] for c in gain)
    base = sorted(c[1] + c[3] for c in gain)[len(gain) // 2]
    for i in range(1, nl):                                       # giữ thêm CHẤM THẬP PHÂN (blob nhỏ sát đường chân chữ, nằm giữa các chữ)
        x, y, w, h, a = [int(v) for v in st[i]]
        if i not in ids and gx0 <= x <= gx1 and w <= 10 * up and h <= 10 * up and a >= 3 * up and y + h >= base - 3 * up and y + h <= base + 3 * up:
            ids.append(i)
    keep = np.isin(lab, ids)                                     # chỉ giữ nét chữ/số/chấm: vệt hoa văn nền ở mép trái bị OCR đọc thành chữ số thừa ('1' -> '41')
    th = np.where(keep, th, 0)
    sub = th[y0 * up:y1 * up, x0 * up:x1 * up]
    sub = np.clip(sub * (255.0 / max(1.0, float(np.percentile(sub, 99.5)))), 0, 255).astype(np.uint8)
    sub = cv2.resize(sub, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    return cv2.merge([sub, sub, sub])


def _gain_segments(box):
    """Các cách tách '+<tăng>' để thử lần lượt: bản 15 (R-B lọc nền) trước, bản cũ (Otsu kênh R) sau."""
    out = []
    for fn in (_gain_segment_rb, _gain_segment_r):
        try:
            sg = fn(box)
        except Exception:
            sg = None
        if sg is not None:
            out.append(sg)
    return out


def _gain_segment(box):
    sg = _gain_segments(box)
    return sg[0] if sg else None


def read_gain(crop) -> Tuple[Optional[float], Optional[float], str]:
    """Đọc dòng '<tổng> +<tăng>' của banner 'Tăng Thu Nhập'. Trả (mức tăng, tổng, chuỗi thô). Không có đơn vị của mức tăng -> (None, ...).
    Bản 2: chỉ đọc đoạn '+<tăng>' (tách bằng màu, kênh R) bằng `read_amount`, tổng không còn đọc (không dùng) nên trả None.
    LƯU Ý: số này CHẠY LÊN từ +0 tới giá trị cuối trong ~1 giây - phải đọc lặp tới khi 2 lần liền bằng nhau (xem `AdbUI.press`)."""
    seg = _gain_segment(crop)
    if seg is None:
        return None, None, ""
    a = read_amount(seg, True, True)
    return a.value, None, a.raw


# ----------------------------------------------------------------------------
# 3) Nhận diện bố cục cửa sổ chi tiết
# ----------------------------------------------------------------------------
@dataclass
class RowInfo:
    idx: int                                    # 0 = hàng trên (Sơ Bộ), 1 = hàng dưới (Đột Phá)
    x: int
    y: int
    w: int
    h: int
    active: bool                                # nút xanh "Tăng cấp" (True) / xám "Kích hoạt" (False)
    cost: Optional[float] = None
    affordable: Optional[bool] = None           # chữ giá xanh = đủ vé


@dataclass
class Page:
    ok: bool = False
    key: str = ""
    ticket: str = "?"
    balance: Optional[float] = None
    rows: List[RowInfo] = field(default_factory=list)
    top: Optional[Tuple[int, int]] = None       # góc trái-trên nút hàng trên (đã suy ra kể cả khi chỉ thấy 1 nút)
    scale: float = 1.0
    layout: Optional["Layout"] = None            # kiểu màn hình đã nhận (None = kiểu Ruộng Đồng)

    def row(self, idx) -> Optional[RowInfo]:
        for r in self.rows:
            if r.idx == idx:
                return r
        return None


def _box(frame, anchor, box, s):
    ax, ay = anchor
    x1, y1, x2, y2 = box
    H, W = frame.shape[:2]
    a, b = max(0, int(ax + x1 * s)), max(0, int(ay + y1 * s))
    c, d = min(W, int(ax + x2 * s)), min(H, int(ay + y2 * s))
    if c <= a or d <= b:
        return None
    return frame[b:d, a:c]


def _blobs(mask, s):
    k = max(3, int(5 * s)) | 1
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    nl, _, st, _ = cv2.connectedComponentsWithStats(mask)
    out = []
    for i in range(1, nl):
        x, y, w, h, a = [int(v) for v in st[i]]
        if 100 * s <= w <= 230 * s and 22 * s <= h <= 64 * s and 3.0 <= w / max(h, 1) <= 5.0:
            out.append((x, y, w, h))
    return out


def find_buttons(frame, s) -> List[Tuple[int, int, int, int, bool]]:
    """Các nút nâng: (x, y, w, h, active). active = xanh lá 'Tăng cấp'; xám = 'Kích hoạt'. Sắp xếp từ trên xuống."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    green = ((hsv[..., 0] >= 55) & (hsv[..., 0] <= 95) & (hsv[..., 1] >= 70) & (hsv[..., 2] >= 80)).astype(np.uint8) * 255
    grey = ((hsv[..., 1] <= 20) & (hsv[..., 2] >= 100) & (hsv[..., 2] <= 150)).astype(np.uint8) * 255
    res = [(x, y, w, h, True) for x, y, w, h in _blobs(green, s)] + [(x, y, w, h, False) for x, y, w, h in _blobs(grey, s)]
    res.sort(key=lambda r: (r[1], r[0]))
    # gộp nút trùng nhau (cùng chỗ)
    uniq = []
    for r in res:
        if not any(abs(r[0] - u[0]) < 10 * s and abs(r[1] - u[1]) < 10 * s for u in uniq):
            uniq.append(r)
    return uniq


def _ticket_type(icon) -> str:
    """Loại vé theo màu hình tờ vé: blue / pink / green (đếm điểm ảnh bão hoà theo dải hue)."""
    if icon is None or icon.size == 0:
        return "?"
    hsv = cv2.cvtColor(icon, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 1] > 45) & (hsv[..., 2] > 90)
    h = hsv[..., 0][m]
    blue = int(((h >= 85) & (h < 130)).sum())
    pink = int(((h < 8) | (h >= 150)).sum())
    green = int(((h >= 30) & (h < 85)).sum())
    best = max((blue, "blue"), (pink, "pink"), (green, "green"))
    return best[1] if best[0] >= 15 else "?"


def _hue_name(icon) -> str:
    """Tên MÀU của hình vé cho các kiểu màn hình mới (đỏ/xanh lá/xanh ngọc/xanh dương/tím/hồng/vàng/trắng) - tự nhận loại vé lạ.
    Bỏ dải hue 8-35 (màu giấy/nền cam) trừ khi không còn màu nào khác."""
    if icon is None or icon.size == 0:
        return "?"
    hsv = cv2.cvtColor(icon, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 1] > 45) & (hsv[..., 2] > 90)
    h = hsv[..., 0][m]
    cnt = {
        "red": int(((h < 8) | (h >= 165)).sum()),
        "green": int(((h >= 35) & (h < 80)).sum()),
        "teal": int(((h >= 80) & (h < 95)).sum()),
        "blue": int(((h >= 95) & (h < 130)).sum()),
        "purple": int(((h >= 130) & (h < 150)).sum()),
        "pink": int(((h >= 150) & (h < 165)).sum()),
    }
    name, n = max(cnt.items(), key=lambda kv: kv[1])
    if n >= 40:
        return name
    if int(((h >= 8) & (h < 35)).sum()) >= 150:
        return "gold"
    return "white"


# ----------------------------------------------------------------------------
# Bản 21: ĐỌC LOẠI VÉ BẰNG ẢNH MẪU (template) - thay cho đếm màu hue (hay nhầm vé nhạt: ruộng đỏ/xanh)
# ----------------------------------------------------------------------------
# Thư mục mẫu: step['tpl_dir'] > <thư mục file này>/templates > <thư mục cha>/templates > ./templates. Mỗi ảnh là 1 tờ vé cắt sát (như bộ templates.zip).
# TÊN FILE = '<màn hình> <màu> [số]' (có dấu hay không đều được, '#U00e0' của zip lỗi font cũng được): vd 'giọng hát đỏ.png', 'ruộng vé xanh.png', 'giọng hát tím 2.png'
#   (số cuối = thêm 1 ảnh mẫu khác của CÙNG loại vé). File 'icon_*.png' là bản trùng -> bỏ qua. Nhà tắm / Duyên Phận chỉ 1 loại vé -> không đọc icon.
# Khoá vé trả về GIỮ NGUYÊN quy ước cũ để phần còn lại của bot không đổi: Ruộng Đồng 'pink' (vé đỏ) / 'blue' (vé xanh) / 'green'; Nuôi dưỡng 'nuoiduong:red|purple|blue|green'.
TPL_MAX_RMS = 9.0                                # sai lệch màu (RMS trong Lab) tối đa để nhận LOẠI VÉ (đúng mẫu ~1-3; nền trơn vs mẫu vé nhạt ruộng ~12.5; nhầm loại vé >= 8.3 nên còn có TPL_MARGIN)
TPL_MARGIN = 3.0                                 # mẫu tốt nhất phải hơn mẫu loại khác ít nhất ngần này (RMS)
TPL_LOC_RMS = 7.0                                # sai lệch tối đa để tin VỊ TRÍ icon vé (cắt số sau icon) - chặt hơn vì nền trơn/chữ cho 12-30
TPL_SCALES = (0.9, 0.95, 1.0, 1.05, 1.1)         # thử vài tỉ lệ quanh tỉ lệ (rộng khung / 720) phòng lệch cỡ
TPL_LOC_SCALES = (0.95, 1.0, 1.05)
NUM_EXT_L = 40.0                                 # bản 21b: icon vé DỊCH TRÁI/PHẢI theo độ dài số -> vùng tìm icon rộng thêm bấy nhiêu px (khung 720) bên trái hộp đọc số
NUM_EXT_R = 16.0                                 # ... và bên phải (số dài hơn bình thường lấn ra phải); field bước `num_ext_l` / `num_ext_r`
_TPL_COLORS = (("xanh duong", "blue"), ("xanh la", "green"), ("xanh ngoc", "teal"), ("xanh", "blue"), ("do", "red"), ("tim", "purple"), ("hong", "pink"), ("vang", "gold"), ("trang", "white"))
_TPL_CACHE: Dict[str, Dict[str, Dict[str, List[np.ndarray]]]] = {}
_TPL_WARNED: set = set()
TPL_DIR: Optional[str] = None                    # `run_auto_upgrade_step` gán từ step['tpl_dir']
_TPL_HOOK: Dict[str, object] = {"log": None, "save": None, "debug": False}       # `AdbUI.__init__` gán: ghi log + lưu ảnh debug (read_page là hàm module, không có ui)
_NUM_DBG: Dict[str, Tuple[np.ndarray, bool]] = {}                                 # tên vùng -> (ảnh cắt đưa vào OCR, có tìm thấy icon không) - để lưu `num_crops.png` khi debug


def _plain(name: str) -> str:
    """'Giọng hát xanh dương 2.png' / 'ruong_do_1.png' / 'gi#U1ecdng h#U00e1t...' -> 'giong hat xanh duong 2' (bỏ dấu, bỏ đuôi, chỉ chữ + số)."""
    import unicodedata
    n = re.sub(r"#U([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), os.path.splitext(name)[0])
    n = unicodedata.normalize("NFD", n.replace("đ", "d").replace("Đ", "D"))
    n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", n).strip()


def _tpl_key(name: str) -> Optional[Tuple[str, str]]:
    """Tên file mẫu -> (id kiểu màn hình, khoá vé) hoặc None nếu không hiểu.
    ruong_<màu>_<số> (Ruộng Đồng), giong_hat_<màu>_<số> (Nuôi dưỡng), nha_tam_<số> (Nhà tắm), duyen_phan_<số> (Duyên Phận). Nhà tắm / Duyên Phận chỉ 1 loại vé nên mẫu chỉ dùng để TÌM VỊ TRÍ icon."""
    n = _plain(name)
    if n.startswith("icon "):
        return None
    n = re.sub(r" \d+$", "", n)
    if "nha tam" in n:
        return LAYOUT_B.id, NHATAM_TICKET
    if "duyen" in n:
        return LAYOUT_D.id, DUYEN_TICKET
    if "ruong" in n:
        lay_id = LAYOUT_A.id
    elif "giong hat" in n or "nuoi duong" in n:
        lay_id = LAYOUT_C.id
    else:
        return None
    color = next((c for w, c in _TPL_COLORS if re.search(r"(^| )" + w + r"( |$)", n)), None)
    if color is None:
        return None
    if lay_id == LAYOUT_A.id:
        return lay_id, {"red": "pink", "pink": "pink", "blue": "blue", "green": "green"}.get(color, color)    # khoá cũ của Ruộng Đồng
    return lay_id, f"{lay_id}:{color}"


def _tpl_dirs() -> List[str]:
    """Thư mục mẫu: step['tpl_dir'] > <gốc dự án>/templates/upgrade (gốc = thư mục cha của thư mục chứa file này) > ./templates/upgrade > <thư mục file>/templates/upgrade, rồi các tên cũ (templates)."""
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    out = [TPL_DIR] if TPL_DIR else []
    out += [os.path.join(root, "templates", "upgrade"), os.path.join(os.getcwd(), "templates", "upgrade"), os.path.join(here, "templates", "upgrade"),
            os.path.join(here, "templates"), os.path.join(root, "templates"), os.path.join(os.getcwd(), "templates")]
    return out


def _load_templates() -> Dict[str, Dict[str, List[np.ndarray]]]:
    """{id kiểu: {khoá vé: [ảnh mẫu...]}} - đọc 1 lần cho mỗi thư mục."""
    for d in _tpl_dirs():
        if not d or not os.path.isdir(d):
            continue
        if d in _TPL_CACHE:
            if _TPL_CACHE[d]:
                return _TPL_CACHE[d]
            continue
        res: Dict[str, Dict[str, List[np.ndarray]]] = {}
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                continue
            k = _tpl_key(f)
            if k is None:
                continue
            try:
                im = cv2.imdecode(np.fromfile(os.path.join(d, f), dtype=np.uint8), cv2.IMREAD_COLOR)
            except Exception:
                im = None
            if im is not None and im.size:
                res.setdefault(k[0], {}).setdefault(k[1], []).append(im)
        _TPL_CACHE[d] = res
        if res:
            return res
    return {}


_LAB_W = np.array([0.5, 1.0, 1.0], np.float32)


def _lab_w(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32) * _LAB_W


def _tpl_best(scene_lab, tpl_bgr, scale: float):
    """Trượt mẫu (đã đổi tỉ lệ) trên vùng ảnh: (sai lệch màu RMS Lab nhỏ nhất, x, y, w, h) trong toạ độ vùng. Vùng nhỏ hơn mẫu -> (1e9, 0, 0, 0, 0)."""
    t = cv2.resize(tpl_bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    if t.shape[0] > scene_lab.shape[0] or t.shape[1] > scene_lab.shape[1] or t.shape[0] < 6 or t.shape[1] < 6:
        return 1e9, 0, 0, 0, 0
    tl = _lab_w(t)
    r = cv2.matchTemplate(scene_lab, tl, cv2.TM_SQDIFF) / float(tl.shape[0] * tl.shape[1] * 3)
    y, x = np.unravel_index(int(np.argmin(r)), r.shape)
    return float(np.sqrt(max(0.0, float(r[y, x])))), int(x), int(y), t.shape[1], t.shape[0]


def _find_icon(frame, region, tpls, k: float, scales=TPL_SCALES) -> Dict[str, Tuple[float, int, int, int, int]]:
    """Tìm icon vé trong vùng tuyệt đối region=(xa, ya, xb, yb). Trả {khoá vé: (RMS, x, y, w, h)} (toạ độ TUYỆT ĐỐI trên khung) - mẫu/tỉ lệ tốt nhất của từng khoá."""
    xa, ya, xb, yb = region
    scene = _lab_w(frame[ya:yb, xa:xb])
    out = {}
    for key, lst in tpls.items():
        best = (1e9, 0, 0, 0, 0)
        for t in lst:
            for sc in scales:
                r = _tpl_best(scene, t, k * sc)
                if r[0] < best[0]:
                    best = (r[0], r[1] + xa, r[2] + ya, r[3], r[4])
        out[key] = best
    return out


def _tpl_region(frame, tpls, k, cx, cy, half_w, half_h):
    """Vùng tìm (tuyệt đối): tâm (cx, cy), nửa rộng/cao tối thiểu half_w/half_h nhưng luôn đủ chứa mẫu to nhất (+lề)."""
    H, W = frame.shape[:2]
    mx = max(t.shape[1] for v in tpls.values() for t in v) * k * 1.1
    my = max(t.shape[0] for v in tpls.values() for t in v) * k * 1.1
    hw, hh = max(half_w, mx / 2 + 4 * k), max(half_h, my / 2 + 4 * k)
    return max(0, int(cx - hw)), max(0, int(cy - hh)), min(W, int(cx + hw)), min(H, int(cy + hh))


def match_ticket(frame, top, s, lay) -> Tuple[Optional[str], float, float]:
    """Loại vé theo ảnh mẫu. Trả (khoá vé | None, sai lệch của mẫu tốt nhất, sai lệch của loại vé tốt thứ 2). None = không có mẫu / không khớp mẫu nào.
    Vùng tìm = hộp icon của kiểu mở rộng sang TRÁI/PHẢI (icon dịch theo độ dài số, bản 21b); tỉ lệ mẫu = rộng khung / 720 (mẫu cắt từ giả lập 720x1280)."""
    tpls = _load_templates().get(lay.id)
    if not tpls or len(tpls) < 1:
        return None, 1e9, 1e9
    H, W = frame.shape[:2]
    k = W / REF_W
    x1, y1, x2, y2 = lay.icon_box
    cx, cy = top[0] + (x1 + x2) / 2 * s, top[1] + (y1 + y2) / 2 * s
    reg = _tpl_region(frame, tpls, k, cx + (NUM_EXT_R - NUM_EXT_L) / 2 * s, cy, (x2 - x1) / 2 * s + (NUM_EXT_L + NUM_EXT_R) / 2 * s + 4 * k, (y2 - y1) / 2 * s + 8 * k)
    if reg[2] - reg[0] < 10 or reg[3] - reg[1] < 10:
        return None, 1e9, 1e9
    per = {kk: v[0] for kk, v in _find_icon(frame, reg, tpls, k).items()}
    order = sorted(per.items(), key=lambda kv: kv[1])
    best = order[0]
    second = order[1][1] if len(order) > 1 else 1e9
    near = best[1] <= TPL_MAX_RMS + 4.0 and second - best[1] >= 8.0         # bản 21e: số '+116' bay đè icon làm sai lệch 9.9 (> 9) nhưng loại kia 19.3 -> vẫn nhận
    if (best[1] > TPL_MAX_RMS and not near) or second - best[1] < TPL_MARGIN:
        # bản 21c: icon ở viên thuốc số dư NHỎ HƠN + NGHIÊNG + nền tối nên không khớp mẫu cắt từ icon ở hàng giá (sai lệch ~11) -> thử icon vé Ở CÁC HÀNG GIÁ (cùng loại vé, đúng cỡ mẫu, khớp 0-5)
        try:
            per2 = _row_icon_scores(frame, top, s, lay, tpls, k)
        except Exception:
            per2 = {}
        if per2:
            order2 = sorted(per2.items(), key=lambda kv: kv[1])
            b2 = order2[0]
            s2 = order2[1][1] if len(order2) > 1 else 1e9
            if b2[1] <= TPL_MAX_RMS and s2 - b2[1] >= TPL_MARGIN:
                return b2[0], b2[1], s2
            if b2[1] < best[1]:
                best, second = b2, s2
        return None, best[1], second
    return best[0], best[1], second


def _row_icon_scores(frame, top, s, lay, tpls, k) -> Dict[str, float]:
    """Bản 21c: sai lệch mẫu của icon vé nằm ở ô GIÁ của từng hàng (hộp `cost_box` của hàng đó, mở sang trái/phải vì icon dịch theo độ dài số). Trả {khoá vé: sai lệch nhỏ nhất qua các hàng}."""
    out: Dict[str, float] = {}
    H, W = frame.shape[:2]
    x1, y1, x2, y2 = lay.cost_box
    for i in range(2 if lay.row_gap else 1):
        ax, ay = top[0], top[1] + i * lay.row_gap * s
        cx, cy = ax + (x1 + x2) / 2 * s, ay + (y1 + y2) / 2 * s
        reg = _tpl_region(frame, tpls, k, cx, cy, (x2 - x1) / 2 * s + 4 * k, (y2 - y1) / 2 * s + 6 * k)
        if reg[2] - reg[0] < 10 or reg[3] - reg[1] < 10:
            continue
        for kk, v in _find_icon(frame, reg, tpls, k).items():
            if v[0] < out.get(kk, 1e9):
                out[kk] = v[0]
    return out


def _cut_after_color_icon(frame, anchor, box, s, lay):
    """Bản 22: cắt vùng SỐ bắt đầu NGAY SAU icon xu, tìm icon bằng MÀU (lay.icon_hsv) thay vì ảnh mẫu.
    Duyên Phận: số 'số dư/giá' canh PHẢI, icon xu xanh dương nằm sát bên trái số nên icon dịch theo độ dài số (đo 720x1280: icon x=428..455 với '68.82k/171.7k', x=462..490 với '168k/379k').
    Hộp cố định bắt đầu x=465 nên số dài bị mất chữ số đầu, số ngắn dính icon. Chọn mảng màu icon to nhất, vuông, cỡ ~27px (khung 720); không thấy -> None (người gọi giữ hộp cũ)."""
    H, W = frame.shape[:2]
    k = W / REF_W
    ax, ay = anchor
    bx1, by1, bx2, by2 = ax + box[0] * s, ay + box[1] * s, ax + box[2] * s, ay + box[3] * s
    y1, y2 = max(0, int(by1)), min(H, int(by2))
    xl, xr = max(0, int(bx1 - 70 * s)), min(W, int(bx2 + NUM_EXT_R * s))
    if y2 - y1 < 8 or xr - xl < 20:
        return None
    h0, h1, s0, v0 = lay.icon_hsv
    hsv = cv2.cvtColor(frame[y1:y2, xl:xr], cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= h0) & (hsv[..., 0] <= h1) & (hsv[..., 1] >= s0) & (hsv[..., 2] >= v0)).astype(np.uint8)
    nl, _, st, _ = cv2.connectedComponentsWithStats(m)
    best = None
    for i in range(1, nl):
        x, y, w, h, a = [int(v) for v in st[i]]
        if not (14 * k <= w <= 44 * k and 14 * k <= h <= 44 * k) or not (0.7 <= w / float(h) <= 1.4) or a < 120 * k * k:
            continue
        if best is None or a > best[4]:
            best = (x, y, w, h, a)
    if best is None:
        return None
    x0 = xl + best[0] + best[2] + max(1, int(round(2 * k)))
    if xr - x0 < 12 * k:
        return None
    return frame[y1:y2, x0:xr]


def _num_crop(frame, anchor, box, s, lay, tag: str = ""):
    """Bản 21b: cắt vùng SỐ (số dư / giá) cho OCR. Icon vé nằm ngay trước số nhưng DỊCH TRÁI/PHẢI theo độ dài số -> hộp cố định hay cắt mất chữ số đầu/cuối.
    Cách làm: tìm icon bằng ảnh mẫu trong hộp mở rộng sang trái (NUM_EXT_L) và phải (NUM_EXT_R); thấy icon thì cắt từ MÉP PHẢI icon tới mép phải hộp (+NUM_EXT_R).
    Không có mẫu cho kiểu này / không thấy icon (sai lệch > TPL_LOC_RMS) -> trả đúng hộp cũ (như bản 20)."""
    base = _box(frame, anchor, box, s)
    found = False
    out = base
    try:
        tpls = _load_templates().get(lay.id)
        if tpls and base is not None:
            H, W = frame.shape[:2]
            k = W / REF_W
            ax, ay = anchor
            bx1, by1, bx2, by2 = ax + box[0] * s, ay + box[1] * s, ax + box[2] * s, ay + box[3] * s
            xr = min(W, int(bx2 + NUM_EXT_R * s))
            reg = _tpl_region(frame, tpls, k, (bx1 - NUM_EXT_L * s + xr) / 2, (by1 + by2) / 2, (xr - (bx1 - NUM_EXT_L * s)) / 2, (by2 - by1) / 2 + 6 * k)
            res = _find_icon(frame, reg, tpls, k, TPL_LOC_SCALES)
            rms, x, y, w, h = min(res.values(), key=lambda v: v[0])
            if rms <= TPL_LOC_RMS:
                x0 = x + w + max(1, int(round(2 * k)))
                y1, y2 = max(0, int(by1)), min(H, int(by2))
                if xr - x0 >= 12 * k and y2 > y1:
                    out, found = frame[y1:y2, x0:xr], True
    except Exception:
        out, found = base, False
    if not found and base is not None and getattr(lay, "icon_hsv", None):
        try:
            cut_ = _cut_after_color_icon(frame, anchor, box, s, lay)        # bản 22: không có ảnh mẫu icon -> tìm icon xu bằng màu, số bắt đầu ngay sau icon
            if cut_ is not None:
                out, found = cut_, True
        except Exception:
            pass
    if not found and tag == "pill" and out is not None:
        cut = _text_left(out, frame.shape[1] / REF_W)         # bản 21c: icon ở viên thuốc nhỏ/nghiêng không khớp mẫu -> cắt từ chữ số ĐẦU TIÊN (chữ xanh lá sáng) thay vì giữ cả icon
        if cut is not None:
            out, found = cut, True
    if not found and tag and _load_templates().get(lay.id):          # bản 21c: có mẫu cho kiểu này mà không thấy icon cạnh số -> báo 1 lần / (kiểu, loại ô) để biết bot đang cắt số bằng hộp cố định (dễ mất chữ số đầu/cuối)
        wk = (lay.id, "num:" + ("pill" if tag == "pill" else "cost"))
        if wk not in _TPL_WARNED:
            _TPL_WARNED.add(wk)
            lg = _TPL_HOOK.get("log")
            if lg is not None:
                lg("warn", f"Nâng cấp tối ưu: không tìm thấy icon vé cạnh số '{tag}' ({lay.label}) -> cắt số bằng hộp cố định. Nếu số đọc sai/thiếu chữ số: cắt thêm ảnh mẫu icon vé ở đúng chỗ đó (ví dụ icon ở viên thuốc số dư) đặt vào templates/upgrade")
    if _TPL_HOOK.get("debug") and out is not None and tag:
        _NUM_DBG[tag] = (out, found)
    return out


def _read_balance(frame, top, box, s, lay, light: bool, thorough: bool) -> Optional[float]:
    """Bản 21d: đọc SỐ DƯ ở viên thuốc. Thứ tự: vùng cắt sau icon/chữ đầu (`_num_crop`) nhanh -> hộp cố định cũ (như bản 20) nhanh -> cả hai đọc kỹ. Cắt sai (vd mất chữ số/đơn vị) thì vẫn còn hộp cũ, không để số dư '?'."""
    cut = _num_crop(frame, top, box, s, lay, "pill")
    base = _box(frame, top, box, s)
    tries = []
    for im in (cut, base):
        if im is not None and not any(im is x for x in tries):
            tries.append(im)
    for deep in ((thorough,) if thorough else (False, True)):
        for im in tries:
            v = read_amount(im, light, deep).value
            if v is not None:
                return v
    if lay.plain_cost:                                  # Nhà tắm: số dư < 10000 hiện dạng số nguyên (vd 6162), không có đơn vị
        for im in tries:
            a = read_amount(im, light, True, plain=True)
            if a.value is not None and a.unit is None and 100 <= a.value < 10000 and not re.search(r"[a-z]", a.raw):
                return a.value
    return None


def _text_left(crop, k: float):
    """Bản 21c: cắt vùng số dư từ MÉP TRÁI chữ số đầu tiên (bỏ icon vé). Chữ số dư là chữ XANH LÁ sáng trên nền tối, icon vé hồng/xanh nhạt/trắng nên không dính mặt nạ.
    Chỉ tin khi có >= 3 thành phần cao như chữ số (và nằm sát nhau); không chắc -> None (người gọi giữ hộp cũ)."""
    if crop is None or crop.size == 0:
        return None
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 40) & (hsv[..., 0] <= 90) & (hsv[..., 1] >= 70) & (hsv[..., 2] >= 140)).astype(np.uint8)
    nl, _, st, _ = cv2.connectedComponentsWithStats(m)
    H = crop.shape[0]
    comps = []
    for i in range(1, nl):
        x, y, w, h, a = [int(v) for v in st[i]]
        if h >= max(6, 0.30 * H) and a >= 6:
            comps.append((x, y, w, h))
    if len(comps) < 3:
        return None
    comps.sort()
    x0 = comps[0][0]
    if x0 > crop.shape[1] * 0.6:                  # chữ đầu tiên nằm quá xa bên phải = không phải số dư
        return None
    x0 = max(0, x0 - max(2, int(round(3 * k))))
    if crop.shape[1] - x0 < 12 * k:
        return None
    return crop[:, x0:]


def _ticket_key(frame, top, s, lay=None) -> str:
    """Khoá loại vé của trang. Bản 21: ĐỌC THEO ẢNH MẪU (`match_ticket`); không có mẫu / không khớp thì dùng đếm màu cũ (và ghi cảnh báo + lưu ảnh icon để thêm mẫu).
    Ruộng Đồng giữ tên cũ (blue/pink/green); kiểu khác = '<id kiểu>:<màu>' vì mỗi kiểu/vé là 1 loại tiền riêng."""
    lay = lay or LAYOUT_A
    try:
        key, d1, d2 = match_ticket(frame, top, s, lay)
    except Exception:
        key, d1, d2 = None, 1e9, 1e9
    if key is not None:
        return key
    icon = _box(frame, top, lay.icon_box, s)
    if lay.id == LAYOUT_A.id:
        old = _ticket_type(icon)
    else:
        nm = _hue_name(icon)
        old = "?" if nm == "?" else f"{lay.id}:{nm}"
    if _load_templates().get(lay.id) and (lay.id, old) not in _TPL_WARNED:                 # có mẫu mà không khớp: báo 1 lần / loại, lưu ảnh để thêm mẫu
        _TPL_WARNED.add((lay.id, old))
        lg, sv = _TPL_HOOK.get("log"), _TPL_HOOK.get("save")
        if lg is not None:
            lg("warn", f"Nâng cấp tối ưu: icon vé KHÔNG khớp mẫu nào (sai lệch tốt nhất {d1:.1f}, loại thứ 2 {d2:.1f}; ngưỡng {TPL_MAX_RMS:g}) -> dùng màu '{old}'. "
                       f"Ảnh icon lưu ở thư mục debug 'ticket_unknown_*.png' - cắt sát tờ vé, đặt tên '<màn hình> <màu>.png' vào thư mục templates để thêm mẫu")
        if sv is not None:
            sv(_box(frame, top, (lay.icon_box[0] - 12, lay.icon_box[1] - 12, lay.icon_box[2] + 12, lay.icon_box[3] + 12), s), f"ticket_unknown_{int(time.time()) % 10 ** 6}")
    return old


def _dhash(img, w=9, h=8) -> str:
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return "".join("1" if b else "0" for b in bits)


def _hamming(a, b):
    return sum(x != y for x, y in zip(a, b))


KEY_PIC_BITS = 64
STRIP_W, STRIP_H = 24, 12
STRIP_SAME_MAD = 5.0                            # độ lệch xám trung bình tối đa (0-255) để coi 2 dải chân dung là cùng ô (đo trên video: cùng ô <= 1.9, khác ô >= 8.3)


def _strip_sig(img) -> str:
    """Dải chân dung thu nhỏ 24x12 xám, mỗi điểm 4 bit -> chuỗi hex (so bằng độ lệch trung bình, không dùng dHash vì các ô có nền giống nhau)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, (STRIP_W, STRIP_H), interpolation=cv2.INTER_AREA)
    return "".join(f"{int(v) >> 4:x}" for v in g.flatten())


def _strip_diff(a: str, b: str) -> float:
    if len(a) != len(b) or not a:
        return 255.0
    return sum(abs(int(x, 16) - int(y, 16)) for x, y in zip(a, b)) * 16.0 / len(a)


def _same_item(a: str, b: str) -> bool:
    """2 khoá trang (hình minh hoạ 64 bit + dải chân dung 'Đào Tạo Nhân Tài') là CÙNG 1 ô? Nhiễu nhẹ / số 'Năng Lực +x' đổi sau khi nâng vẫn là cùng ô;
    2 ô có hình minh hoạ giống nhau (vd 'Bảo Quản Thịt' và 'Kỹ Thuật Phơi Khô') vẫn phân biệt được nhờ dải chân dung."""
    if not a or not b or len(a) != len(b):
        return False
    return _hamming(a[:KEY_PIC_BITS], b[:KEY_PIC_BITS]) <= 6 and _strip_diff(a[KEY_PIC_BITS:], b[KEY_PIC_BITS:]) <= STRIP_SAME_MAD


def _page_key(frame, top, s, lay=None) -> str:
    """Khoá nhận ô (rẻ, KHÔNG OCR): dHash hình minh hoạ + dải chân dung. Dùng để biết đã sang ô khác chưa khi bấm mũi tên."""
    lay = lay or LAYOUT_A
    key_img = _box(frame, top, lay.key_box, s)
    if key_img is None:
        return ""
    strip_img = _box(frame, top, lay.strip_box, s)
    return _dhash(key_img) + (_strip_sig(strip_img) if strip_img is not None else "0" * (STRIP_W * STRIP_H))


def _has_marker(frame, btn, s, lay) -> bool:
    """Kiểu không có x10 (Duyên Phận): nút xanh là 'Tăng cấp' khi bên trái nó có nút CAM 'Nâng cấp tất cả' (đo 0.81 so với 0.00 ở vùng không có nút)."""
    if lay.marker_box is None:
        return True
    x, y = btn[0], btn[1]
    H, W = frame.shape[:2]
    a, b = max(0, int(x + lay.marker_box[0] * s)), max(0, int(y + lay.marker_box[1] * s))
    c, d = min(W, int(x + lay.marker_box[2] * s)), min(H, int(y + lay.marker_box[3] * s))
    if c <= a or d <= b:
        return False
    hsv = cv2.cvtColor(frame[b:d, a:c], cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 8) & (hsv[..., 0] <= 22) & (hsv[..., 1] >= 110) & (hsv[..., 2] >= 170)
    return float(m.mean()) >= 0.25


def _has_x10(frame, btn, s, lay=None) -> bool:
    """Gần nút có ô tích + chữ 'x10' không? Có = nút là 'Tăng cấp'; không = nút 'Kích hoạt' (cùng màu xanh lá nhưng KHÔNG phải nâng cấp,
    bấm vào sẽ tốn vé kích hoạt ô) -> bot không bấm. Đếm điểm ảnh xám đậm (ô tích / nền ô) + xanh lá đậm (chữ)."""
    lay = lay or LAYOUT_A
    x, y, w, h = btn[:4]
    H, W = frame.shape[:2]
    a, b = max(0, int(x + lay.x10_box[0] * s)), max(0, int(y + lay.x10_box[1] * s))
    c, d = min(W, int(x + lay.x10_box[2] * s)), min(H, int(y + lay.x10_box[3] * s))
    if c <= a or d <= b:
        return False
    hsv = cv2.cvtColor(frame[b:d, a:c], cv2.COLOR_BGR2HSV)
    dark = (hsv[..., 1] <= 70) & (hsv[..., 2] <= 110)
    text = (hsv[..., 0] >= 45) & (hsv[..., 0] <= 90) & (hsv[..., 1] >= 70) & (hsv[..., 2] <= 150)
    return int(dark.sum()) >= 40 * s * s or int(text.sum()) >= 60 * s * s


def _banner_visible(frame, top, s) -> bool:
    """Banner xanh ngọc 'Tăng Thu Nhập' đang hiện (đè lên tiêu đề cửa sổ)? Bình thường vùng này là giấy/chữ nâu, không có màu xanh ngọc bão hoà."""
    box = _box(frame, top, BANNER_BOX, s)
    if box is None or box.size == 0:
        return False
    hsv = cv2.cvtColor(box, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 78) & (hsv[..., 0] <= 100) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 110)
    return float(m.mean()) > 0.18


GAIN_DELAY = 2.1                                # bản 21: mặc định giây từ lúc bấm xong đến lúc chụp ảnh đọc '+tăng' (số chạy lên ~1.3s rồi đứng yên ~1s; chỉnh bằng field `gain_delay` của bước)
GAIN_STILL_MAD = 0.5                            # độ lệch xám trung bình (0-255) giữa 2 lần chụp vùng banner để coi là 'số đã đứng yên' (đo trên video: đứng yên = 0.0, đang chạy >= 1.1)


def _gain_sig(frame, top, s):
    """Chữ ký rẻ (không OCR) của vùng dòng '<tổng> +<tăng>' - so 2 lần chụp liên tiếp để biết số '+tăng' đã ngừng chạy lên chưa."""
    box = _box(frame, top, GAIN_BOX, s)
    if box is None or box.size == 0:
        return None
    return cv2.resize(cv2.cvtColor(box, cv2.COLOR_BGR2GRAY), (48, 8), interpolation=cv2.INTER_AREA).astype(np.float32)


BANNER_ABS = (146, 132, 580, 250)               # vùng banner 'Tăng Thu Nhập' trên màn hình (px @720): CỐ ĐỊNH, không phụ thuộc cửa sổ (đo: Ruộng Đồng và Nhà tắm trùng nhau)
GAIN_ABS = (279, 194, 560, 231)                 # dòng '<tổng> +<tăng>' trong banner
BANNER_MIN_FRAC = 0.25                          # tỉ lệ điểm xanh ngọc trong BANNER_ABS để coi là banner đang hiện (đo: không banner = 0.00, banner = 0.37-0.69)


def _banner_fixed(frame):
    """Banner đang hiện ở vị trí cố định? Trả hộp dòng '<tổng> +<tăng>' (tuyệt đối) hoặc None. Rẻ + chắc hơn tìm khối màu (khối màu hỏng khi nền cửa sổ có màu xanh ngọc)."""
    k = frame.shape[1] / REF_W
    x1, y1, x2, y2 = [int(v * k) for v in BANNER_ABS]
    sub = frame[y1:y2, x1:x2]
    if sub.size == 0:
        return None
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 78) & (hsv[..., 0] <= 100) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 110)
    if float(m.mean()) < BANNER_MIN_FRAC:
        return None
    return tuple(int(v * k) for v in GAIN_ABS)


def _find_banner(frame):
    """Tìm banner xanh ngọc 'Tăng Thu Nhập' ở nửa trên màn hình bằng MÀU (không phụ thuộc kiểu cửa sổ). Trả hộp (x1,y1,x2,y2) tuyệt đối của dòng
    '<tổng> +<tăng>' (tỉ lệ hộp banner đo trên video: x 0.31-0.96, y 0.53-0.84) hoặc None nếu không có."""
    H, W = frame.shape[:2]
    k = W / REF_W
    sub = frame[:int(450 * k)]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 78) & (hsv[..., 0] <= 100) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 110)).astype(np.uint8)
    m[:int(80 * k)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((int(9 * k) | 1, int(25 * k) | 1), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    best = None
    for i in range(1, n):
        x, y, w, h, a = [int(v) for v in st[i]]
        if w >= 300 * k and 60 * k <= h <= 170 * k and a >= 0.45 * w * h and (best is None or a > best[4]):
            best = (x, y, w, h, a)
    if best is None:
        return None
    x, y, w, h, _a = best
    return int(x + 0.31 * w), int(y + 0.53 * h), int(x + 0.96 * w), int(y + 0.84 * h)


def _crop_abs(frame, box):
    if box is None:
        return None
    H, W = frame.shape[:2]
    x1, y1, x2, y2 = box
    x1, y1, x2, y2 = max(0, x1), max(0, y1), min(W, x2), min(H, y2)
    if x2 <= x1 or y2 <= y1:
        return None
    return frame[y1:y2, x1:x2]


def _gain_sig_box(frame, box):
    c = _crop_abs(frame, box)
    if c is None or c.size == 0:
        return None
    return cv2.resize(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), (48, 8), interpolation=cv2.INTER_AREA).astype(np.float32)


def _sig_diff(a, b) -> float:
    if a is None or b is None or a.shape != b.shape:
        return 255.0
    return float(np.abs(a - b).mean())


X10_TAP = (29.6, 18.4)                          # tâm ô tích 'Nâng cấp x10' so với GÓC TRÁI-DƯỚI nút 'Tăng cấp' (đơn vị mẫu; đo trên ảnh 720x1280: (490,851) khi nút ở (453,786) cỡ 165x42)
X10_HALF = 7                                    # nửa cạnh vùng ô tích dùng để so hình (đơn vị mẫu)


def _x10_square(frame, btn, s, lay=None):
    lay = lay or LAYOUT_A
    x, y = btn[0], btn[1]
    cx, cy, r = int(x + lay.x10_tap[0] * s), int(y + lay.x10_tap[1] * s), max(3, int(X10_HALF * s))
    H, W = frame.shape[:2]
    return frame[max(0, cy - r):min(H, cy + r), max(0, cx - r):min(W, cx + r)]


def _x10_dark(frame, btn, s, lay=None) -> float:
    """Tỉ lệ điểm ảnh xám đậm trong ô tích. Ô BỎ TÍCH = hình vuông xám đậm phẳng (đo = 1.0); ô đã tích sẽ có dấu/màu khác nên tỉ lệ thấp hơn."""
    sq = _x10_square(frame, btn, s, lay)
    if sq.size == 0:
        return 0.0
    hsv = cv2.cvtColor(sq, cv2.COLOR_BGR2HSV)
    return float(((hsv[..., 1] <= 70) & (hsv[..., 2] <= 110)).mean())


def _x10_sig(frame, btn, s, lay=None):
    sq = _x10_square(frame, btn, s, lay)
    if sq.size == 0:
        return None
    return cv2.resize(cv2.cvtColor(sq, cv2.COLOR_BGR2GRAY), (8, 8), interpolation=cv2.INTER_AREA).astype(np.float32)


X10_CHECK_PX = 40                                # số điểm xanh (dấu ✓) tối thiểu quanh ô tích ở khung 720 để coi là ĐÃ TÍCH (đo 24/11: bỏ tích = 0, đã tích = ~158, cả Nhà tắm lẫn Nuôi dưỡng)


def _x10_green(frame, btn, s, lay=None) -> int:
    """Số điểm xanh lá (dấu ✓ của ô tích) trong vùng quanh ô tích x10. Dấu ✓ lòi ra ngoài ô vuông nên lấy vùng rộng hơn ô."""
    lay = lay or LAYOUT_A
    cx, cy = int(btn[0] + lay.x10_tap[0] * s), int(btn[1] + lay.x10_tap[1] * s)
    R = max(6, int(14 * s))
    H, W = frame.shape[:2]
    sub = frame[max(0, cy - R):min(H, cy + R), max(0, cx - R):min(W, cx + R)]
    if sub.size == 0:
        return 0
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    return int(((hsv[..., 0] >= 45) & (hsv[..., 0] <= 90) & (hsv[..., 1] >= 80) & (hsv[..., 2] >= 110)).sum())


X10_TPL_THRESH = 0.85                            # bản 22: ô tích x10 nhận bằng ảnh mẫu (tick_box.png = đã tích, box.png = bỏ tích): điểm khớp (TM_CCOEFF_NORMED) >= ngưỡng này; field bước `x10_thresh`
X10_TPL_R = 18.0                                 # bản 22: chỉ tìm ảnh mẫu trong ô vuông nửa cạnh ngần này (px khung 720) QUANH tâm ô tích - không quét cả màn hình (Nuôi dưỡng còn ô 'Tặng quà x10' ở dưới, Nhà tắm còn ô 'Nâng cấp đồng bộ')
X10_TPL_SCALES = (0.9, 1.0, 1.1)                 # nhân với tỉ lệ trang
_X10_B64 = {
    "tick": "iVBORw0KGgoAAAANSUhEUgAAABUAAAAVCAIAAAAmdTLBAAACyUlEQVQ4EY3BsWskVRzA8e/AK34Dd/AeXGAHTDHggZsqGxDcYHMLObiRFAamuIDVlAeCpLaxNX/BCdeZwkOEO0iKQK64Y1MEdoSAU5wwhcVbOGEGNvB+4BRudqNGMcbPJ9r5eCDOxSIsGW4VOm01NAb3QRrtbo8w6EXQTvl/9DfCirhBantJVOSjpg3tTOmU2wRQcKu29+Ea9yyqUZFn3ntV5TahQ43K/V463HDW0lGfllGRZ957VeU/BVDgvu0/2IitiEp9XuuPVVTkmfdeVblZ4JI6SfNN6Vk69Odp/WqSdERFnnnvVZWbhY72Dv2Hm7LeY06pXp5INU1WelGRZ957VeUGAdq7JFuDdH0NAxc05U/+TRkHrLNRkWf1Lz50GvMvArRC/8HADdcwAsiFVi/H4byODdbZaLg1aFEalQ4xEvOXAAqunwwfZ1PDUv167I/LpBMM1tlo96vC3bN0jL875AIxxFwKoJ3ibPZFgdGpYS5MfXU05m3rAIN1Nto73VcWzpuTZwdWBYgNAVqjo88LUqFDgEaro4k/KwWJAYN1Nto73VcW3jYoJ08PLAIourGbyXsJq0KHgC/r+ocxM41ZMFhno73X+2qYEyMg5YvD5rikww3SQT7CoLEwN9P6eOJflQ5hyWCdjXafPkn6KQaMsDB+cTJ9U+58+YQFvSuoNmVVHU3kncb8wWCdjbLHo/72UFYTFZbaWRt+bZI0ZUGMtPW0+ub78E5jrjFYZ6Nse8j7bvBoU53FcKVTrgjgz6rq4ESUmGsM1tlo59Nh1U77W8PkozW5azEsKEsdOmPy/FDPaofwJ8OcdTYq8lHtfROTPtpM1vvihDnDFdW29JPnh9IQc41hzjobFfmoaRs/UzdMB9sjVphThKVWq2eH/rx2Rvg7MWKdi3a3Rxjai6bpyeZnn0giXLIstH46+fpbhwjCP5hY7vA75QVBD4Z1pagAAAAASUVORK5CYII=",
    "box": "iVBORw0KGgoAAAANSUhEUgAAABUAAAAVCAIAAAAmdTLBAAABDklEQVQ4EZXBIWpdURQF0H3giP0h4gRqOr4rK6suJe4SFaqiSmwm0QF0Gt8EUqjYWwTeEU80Q/h3rfjz+/n9zdc39dFA42a88OuXitdfP65XH2fjPHBiQ14uZDw/fntX2+punLgdySrGehjyYRsntjDBO8aaQ5bd2JUoMtYcsuzGrkSRseaQZTd2JYqMNYcsu7ErUWSsOWTZjV2JImPNIctu7EoUGWsOWXZjV6LIWHPIshu7EkXGmkOW3diVKDLWHLLsxq5EkbHmkGU3diVIxppDlt3YlSgy1hyy7MauRJGx5pBlN3Yliow1hyy7sStRZDw9DPnwh3GicSsCSH6Kl5/f//6zrO7GDrLu7y7/ATTnqKipio5XAAAAAElFTkSuQmCC",
}
_X10_IMG: Dict[Tuple[str, ...], Dict[str, np.ndarray]] = {}
_X10_SRC: Dict[str, str] = {}


def _x10_templates() -> Dict[str, np.ndarray]:
    """Ảnh mẫu ô tích x10 (21x21, cắt từ giả lập 720x1280): ưu tiên file `tick_box.png` / `box.png` trong thư mục templates (cùng chỗ ảnh mẫu vé; tên này bị bộ nạp mẫu vé bỏ qua nên không lẫn),
    không có thì dùng bản nhúng sẵn trong file này."""
    dirs = tuple(d for d in _tpl_dirs() if d)
    if dirs in _X10_IMG:
        return _X10_IMG[dirs]
    out: Dict[str, np.ndarray] = {}
    for key, fname in (("tick", "tick_box.png"), ("box", "box.png")):
        im = None
        for d in dirs:
            fp = os.path.join(d, fname)
            if os.path.isfile(fp):
                try:
                    im = cv2.imdecode(np.fromfile(fp, dtype=np.uint8), cv2.IMREAD_COLOR)
                except Exception:
                    im = None
                if im is not None and im.size:
                    _X10_SRC[key] = fp
                    break
                im = None
        if im is None:
            im = cv2.imdecode(np.frombuffer(base64.b64decode(_X10_B64[key]), np.uint8), cv2.IMREAD_COLOR)
            _X10_SRC[key] = "nhúng sẵn"
        out[key] = im
    _X10_IMG[dirs] = out
    return out


def _x10_scores(frame, btn, s, lay=None) -> Tuple[float, float]:
    """(điểm khớp ảnh 'đã tích', điểm khớp ảnh 'bỏ tích') trong ô vuông nhỏ QUANH tâm ô tích x10 của hàng btn (chỉ vùng này, không nhìn chỗ khác trên màn hình)."""
    lay = lay or LAYOUT_A
    cx, cy = btn[0] + lay.x10_tap[0] * s, btn[1] + lay.x10_tap[1] * s
    R = max(12, int(round(X10_TPL_R * s)))
    H, W = frame.shape[:2]
    sub = frame[max(0, int(cy - R)):min(H, int(cy + R)), max(0, int(cx - R)):min(W, int(cx + R))]
    if sub.size == 0:
        return 0.0, 0.0
    tpls = _x10_templates()
    res = []
    for key in ("tick", "box"):
        t, best = tpls[key], 0.0
        for sc in X10_TPL_SCALES:
            f = s * sc
            tt = cv2.resize(t, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
            if tt.shape[0] > sub.shape[0] or tt.shape[1] > sub.shape[1] or min(tt.shape[:2]) < 6:
                continue
            r = cv2.matchTemplate(sub, tt, cv2.TM_CCOEFF_NORMED)
            v = float(np.nanmax(r)) if r.size and not np.isnan(r).all() else 0.0
            best = max(best, v)
        res.append(best)
    return res[0], res[1]


def _x10_checked(frame, btn, s, lay=None) -> Optional[bool]:
    """Ô x10 đang TÍCH (True) / BỎ TÍCH (False) / chưa rõ (None, vd đang chạy hiệu ứng).
    Bản 22: so ảnh mẫu `tick_box.png` (đã tích) và `box.png` (bỏ tích) trong ô vuông QUANH ô tích; điểm >= X10_TPL_THRESH (0.85) và cao hơn ảnh kia thì nhận, không thì None.
    Riêng Ruộng Đồng (chưa có ảnh mẫu đúng cỡ) nếu cả hai ảnh đều không đạt ngưỡng thì dùng cách cũ (ô xám đậm phẳng = bỏ tích)."""
    lay = lay or LAYOUT_A
    tk, bx = _x10_scores(frame, btn, s, lay)
    if tk >= X10_TPL_THRESH and tk > bx:
        return True
    if bx >= X10_TPL_THRESH and bx > tk:
        return False
    if lay.id == LAYOUT_A.id:
        return _x10_dark(frame, btn, s, lay) < 0.8
    return None


def _arrow_visible(frame, top, s, step=1, arrow=None) -> bool:
    """Mũi tên vàng đổi ô (phải: step>0, trái: step<0) có hiện không? Ô đầu không có mũi tên trái, ô cuối không có mũi tên phải."""
    dx, dy = arrow if arrow else (ARROW_R if step > 0 else ARROW_L)
    cx, cy, r = int(top[0] + dx * s), int(top[1] + dy * s), int(32 * s)
    H, W = frame.shape[:2]
    sub = frame[max(0, cy - r):min(H, cy + r), max(0, cx - r):min(W, cx + r)]
    if sub.size == 0:
        return False
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 15) & (hsv[..., 0] <= 32) & (hsv[..., 1] >= 110) & (hsv[..., 2] >= 170)
    return int(m.sum()) >= 150


def _scale_from_buttons(btns, s0: float) -> float:
    """Tỉ lệ thật của giao diện so với toạ độ mẫu (nút 'Tăng cấp' mẫu 132x33, 2 hàng cách nhau 123).
    Đo thực tế trên LDPlayer 720x1280: nút 165x42, 2 hàng cách 156 -> 1.26 (không phải 1.0 như rộng_khung/720). Không đo được -> giữ s0."""
    ests = [b[2] / BTN_W for b in btns] + [b[3] / BTN_H for b in btns]
    if len(btns) >= 2 and 0.8 * ROW_GAP * s0 <= btns[1][1] - btns[0][1] <= 2.2 * ROW_GAP * s0:
        gap = (btns[1][1] - btns[0][1]) / ROW_GAP
        ests += [gap, gap]                          # khoảng cách 2 hàng chính xác hơn bề rộng nút -> tính 2 lần
    ests.sort()
    s = ests[len(ests) // 2]
    return s if 0.6 <= s <= 2.5 else s0


def read_page(frame, scale=None, thorough=False, layout=None) -> Page:
    """Đọc cửa sổ chi tiết 1 mục: nút, giá, số dư vé + loại vé, khoá nhận mục. Tự nhận KIỂU màn hình (`detect_layout`) nếu không chỉ định `layout`.
    scale mặc định = rộng khung / 720 (kiểu Ruộng Đồng tự đo lại từ cỡ nút)."""
    lay = layout or detect_layout(frame) or LAYOUT_A
    pg = _read_page_a(frame, scale, thorough) if lay.id == LAYOUT_A.id else _read_page_generic(frame, scale, thorough, lay)
    pg.layout = lay
    return pg


def _read_page_generic(frame, scale, thorough, lay: Layout) -> Page:
    """Đọc trang cho các kiểu màn hình mới (Nhà tắm, Nuôi dưỡng Nghệ Sĩ...): nút gán hàng theo vị trí mong đợi của kiểu, giá/số dư/loại vé theo hộp của kiểu."""
    h, w = frame.shape[:2]
    k = w / REF_W
    s = float(scale) if scale else k
    pg = Page(scale=s)
    btns = find_buttons(frame, s)
    rows: List[RowInfo] = []
    for i, (ex, ey) in enumerate(lay.expect):
        cand = [b for b in btns if abs(b[0] - ex * k) <= (lay.tol + 2) * k and abs(b[1] - ey * k) <= (lay.tol + 2) * k and (lay.btn_w is None or abs(b[2] - lay.btn_w * k) <= 14 * k)]
        if cand:
            b = min(cand, key=lambda b: abs(b[0] - ex * k) + abs(b[1] - ey * k))
            rows.append(RowInfo(i, *b[:4], b[4]))
    if not rows:
        return pg
    top = (rows[0].x, rows[0].y) if rows[0].idx == 0 else (int(lay.expect[0][0] * k), int(lay.expect[0][1] * k))
    pg.top = top
    bal: Optional[float] = None
    pairs: Dict[int, Tuple[Optional[float], Optional[float]]] = {}
    for r in rows:
        if r.active and not (_has_x10(frame, (r.x, r.y, r.w, r.h), s, lay) if lay.has_x10 else _has_marker(frame, (r.x, r.y, r.w, r.h), s, lay)):
            r.active = False
        crop = _num_crop(frame, (r.x, r.y), lay.cost_box, s, lay, f"cost{r.idx}")           # bản 21b: số bắt đầu ngay sau icon vé (icon dịch theo độ dài số)
        if crop is None:
            continue
        if lay.slash:
            b_, c_ = _cached(read_pair, crop, thorough)
            r.cost = c_
            pairs[r.idx] = (b_, c_)
            if b_ is not None:
                bal = b_
            r.affordable = (b_ >= c_) if (b_ is not None and c_ is not None) else None
            if not lay.has_x10 and _ink_red(crop):                      # bản 21e: Duyên Phận - chữ đỏ = thiếu xu dù số đọc ra chưa chắc (log: bấm Ô27 thiếu xu 16.36k/20.2k -> hiện 'Cách Nhận')
                r.affordable = False
        else:
            v_int = _cached(read_int_price, crop) if lay.plain_cost else None               # bản 26: giá số nguyên đọc riêng từ đúng các chữ số
            if v_int is not None:
                r.cost, r.affordable = v_int, _ink_green(crop, False)
            else:
                a = _cached(read_amount, crop, False, thorough or lay.plain_cost, lay.plain_cost)      # chữ số nhỏ dễ nhầm 3/8: giá số nguyên luôn đọc đủ lần (đo 8/8 đúng, đọc nhanh 7/8)
                r.cost, r.affordable = a.value, a.green
    if lay.slash and not lay.has_x10 and len(rows) >= 2:         # Duyên Phận: 2 hàng cùng 1 nghệ sĩ -> CÙNG số dư; lệch = 1 hàng đọc rớt/nhầm chữ số (15.16tr -> 5.16tr)
        bs = {v[0] for v in pairs.values() if v[0] is not None}
        if len(bs) > 1 and not thorough:
            for r in rows:
                cr = _num_crop(frame, (r.x, r.y), lay.cost_box, s, lay, f"cost{r.idx}")
                if cr is not None:
                    pairs[r.idx] = read_pair(cr, True)
                    r.cost = pairs[r.idx][1] if pairs[r.idx][1] is not None else r.cost
            bs = {v[0] for v in pairs.values() if v[0] is not None}
        if len(bs) > 1:
            bal = None                                           # vẫn lệch: không tin số dư đọc (bot dùng số dư theo dõi)
            for r in rows:
                if r.affordable is not False:                      # bản 21e: chữ đỏ vẫn là thiếu xu
                    r.affordable = None
        elif len(bs) == 1:
            bal = next(iter(bs))
            for r in rows:
                if r.affordable is not False:                      # bản 21e: giữ nhận định 'chữ đỏ = thiếu xu'
                    r.affordable = (bal >= r.cost) if r.cost is not None else None
    if lay.slots and rows:                                        # kiểu có biểu tượng kỹ năng: trang chỉ hiện giá/nút của kỹ năng ĐANG CHỌN
        sel = _selected_slot(frame, top, s, lay)
        rows[0].idx = sel if sel is not None else 0
    pg.rows = rows
    if lay.slash:
        pg.balance = bal
    elif lay.pill_box is not None:
        pg.balance = _read_balance(frame, top, lay.pill_box, s, lay, lay.pill_light, thorough)      # nền viên thuốc không đều: đọc kỹ hơn nếu lần nhanh hỏng (bản 21d: + dự phòng hộp cũ)
        for r in rows:                                           # có cả số dư và giá -> đủ vé khi số dư >= giá (chính xác hơn đoán màu chữ)
            if pg.balance is not None and r.cost is not None:
                r.affordable = pg.balance >= r.cost
    pg.ticket = NHATAM_TICKET if lay.id == "nhatam" else (DUYEN_TICKET if lay.id == "duyenphan" else _ticket_key(frame, top, s, lay))     # Nhà tắm: 1 loại vé duy nhất, khỏi đọc icon; Duyên Phận: túi xu RIÊNG từng nghệ sĩ (bot gán theo vị trí ô trong `_canon_ticket`)
    pg.key = _page_key(frame, top, s, lay)
    pg.ok = pg.key != "" and any(r.cost is not None for r in rows)
    return pg


def _read_page_a(frame, scale=None, thorough=False) -> Page:
    """(Kiểu Ruộng Đồng) Đọc cửa sổ chi tiết 1 mục. scale mặc định = rộng khung / 720, rồi tự đo lại từ cỡ nút."""
    h, w = frame.shape[:2]
    s = float(scale) if scale else w / REF_W
    pg = Page(scale=s)
    btns = find_buttons(frame, s)
    if not btns:
        return pg
    if not scale:
        s = _scale_from_buttons(btns, s)            # bản 2: giao diện thật to hơn ảnh mẫu ~1.26 lần -> lấy tỉ lệ từ chính nút đo được
        pg.scale = s
    if len(btns) == 1:
        # chỉ thấy 1 nút: có viên thuốc số dư phía trên thì là hàng trên, không thì là hàng dưới
        x, y = btns[0][0], btns[0][1]
        pill = _box(frame, (x, y), PILL_BOX, s)
        top_is_this = pill is not None and float(cv2.cvtColor(pill, cv2.COLOR_BGR2GRAY).mean()) < 110
        top = (x, y) if top_is_this else (x, int(y - ROW_GAP * s))
        rows = [RowInfo(0 if top_is_this else 1, *btns[0][:4], btns[0][4])]
    else:
        top = (btns[0][0], btns[0][1])
        rows = [RowInfo(i, *b[:4], b[4]) for i, b in enumerate(btns[:2])]
    pg.top = top
    for r in rows:
        if r.active and not _has_x10(frame, (r.x, r.y, r.w, r.h), s):
            r.active = False                        # nút xanh nhưng là 'Kích hoạt' (không có ô 'Nâng cấp x10') -> không phải nâng cấp
        crop = _num_crop(frame, (r.x, r.y), COST_BOX, s, LAYOUT_A, f"cost{r.idx}")       # bản 21b: số bắt đầu ngay sau icon vé (icon dịch theo độ dài số)
        if crop is None:
            continue
        a = read_amount(crop, False, thorough)
        r.cost, r.affordable = a.value, a.green
    pg.rows = rows
    pg.balance = _read_balance(frame, top, PILL_BOX, s, LAYOUT_A, True, thorough)       # bản 21d: đọc số dư có dự phòng (cắt theo icon/chữ -> hộp cũ -> đọc kỹ)
    pg.ticket = _ticket_key(frame, top, s, LAYOUT_A)                 # bản 21: loại vé đọc theo ảnh mẫu (rơi về đếm màu nếu không khớp)
    pg.key = _page_key(frame, top, s)
    pg.ok = pg.key != "" and any(r.cost is not None for r in rows)
    return pg


# ----------------------------------------------------------------------------
# 4) Bộ tối ưu (thuần Python, không phụ thuộc ảnh/ADB)
# ----------------------------------------------------------------------------
# Công thức giá (người dùng gửi số liệu thật):
#  - RUỘNG (geo): giá cấp N = P0*r^N, r cố định theo hàng.
#  - NGHỆ SĨ hàng dưới (cube): giá = a*(u+j)^3 (j = số cấp đã nâng thêm) -> tỉ lệ 1 cấp r=((u+1)/u)^3 giảm dần theo cấp (u~23: 1.13; u~54: 1.057; u~100: 1.03).
#    Kiểm với số liệu: tổng 10 cấp / giá đơn = 17.65 (thực 17.47, cấp 21), 12.75 (12.78, cấp 53), 12.41 (12.44, cấp 60).
#  - NGHỆ SĨ hàng trên (stair): như cube nhưng cứ 2 cấp liền mới nhảy 1 bậc (2 cấp cùng giá). x10 ~ 10.6-11.0 lần giá đơn tuỳ chẵn/lẻ cấp.
# Với r nhỏ (~1.01) cube trùng geo tới ~0.1% nên không lệch khi dùng nhầm.
# NHÀ TẮM (linear): giá cộng thêm CỐ ĐỊNH mỗi cấp. (hàng trên, hàng dưới): P(c) = BASE + STEP*c ; x10 = 10*P + 45*STEP (360 / 1800).
NHATAM_TICKET = "nhatam:pink"                    # Nhà tắm chỉ có 1 loại vé (hiện 'Nhà tắm/hồng') cho mọi ô và mọi hàng
NHATAM_STEP = (8.0, 40.0)
NHATAM_BASE = (200.0, 1000.0)
DUYEN_TICKET = "duyenphan:NS"                    # tiền tố túi xu của Duyên Phận: 'duyenphan:NS<vị trí ô>' - MỖI NGHỆ SĨ 1 túi xu riêng, chỉ 2 hàng của cùng nghệ sĩ so sánh với nhau
# Giá Duyên Phận = a * e^(b*L) * L^k (L = cấp hiện tại). Khớp 17 điểm người dùng gửi (27/11): hàng trên cấp 171-292 sai <= 0.06%, hàng dưới cấp 40-131 sai <= 0.26%;
# đảo giá -> cấp ra đúng số nguyên (lệch <= 0.07 cấp). (a, b, k) theo hàng: 0 = trên, 1 = dưới.
DUYEN_PARAMS = ((6.069195, 0.011267, 0.495629, 0.083415), (8.615018, 0.00887, -0.050201, 0.169386))   # bản 20: (c0, c1, c2, c3) theo hàng, ln(giá) = c0 + c1*L + c2*ln L + c3*(ln L)^2
X10_PEEK_EVERY = 3                               # hàng trên, công thức đã khớp: bấm 3 lần x10 rồi mới kiểm lại (giá + số dư)
X10_BAL_TOL = 0.10                               # vé tốn thật lệch dự tính quá mức này -> dừng x10, tính lại
MIN_PASS_SHARE = 0.01                            # CỐ ĐỊNH theo số vé lúc đầu: từ lượt 2, loại vé chỉ còn dùng dưới mức này thì không đi vét
MIN_ROW_SHARE = 0.01                             # hàng lẻ tốn dưới mức này và hiệu quả không hơn ngưỡng 10% -> bỏ (tổng bỏ tối đa 2% mỗi loại vé)
X10_EXACT_TOL = 0.01
DUYEN_EXACT_TOL = 0.005                          # vé tốn lệch dự tính <= mức này -> vòng Duyên Phận kế nâng hết kế hoạch, không chia nửa
DUYEN_HALF_MIN = 4                               # bản 20: kế hoạch > số này thì chỉ nâng NỬA rồi đọc lại xu/giá; <= số này nâng hết
DUYEN_MAX_ROUNDS = 8                             # số vòng 'nâng nửa -> đọc lại -> lập kế hoạch lại' tối đa ở mỗi nghệ sĩ
DUYEN_RESERVE_PCT = 1.0                          # Duyên Phận: đọc lại xu sau mỗi nửa kế hoạch nên chỉ cần chừa ~1% xu lúc bắt đầu


def _duyen_price(row: int, level: float) -> float:
    c0, c1, c2, c3 = DUYEN_PARAMS[min(max(row, 0), 1)]
    lv = max(float(level), 1.0)
    ln_ = math.log(lv)
    return math.exp(c0 + c1 * lv + c2 * ln_ + c3 * ln_ * ln_)


def _duyen_level(row: int, price: float) -> float:
    """Đảo giá -> cấp (số thực, chia đôi). Giá nằm ngoài khoảng 1..3000 cấp thì chặn ở biên."""
    lo, hi = 1.0, 3000.0
    if not price or price <= _duyen_price(row, lo):
        return lo
    if price >= _duyen_price(row, hi):
        return hi
    for _ in range(80):
        mid = (lo + hi) / 2.0
        if _duyen_price(row, mid) < price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0
ARTIST_MIN_G = 1.02                              # 1 cấp (giá < 1tr) tăng >= 2% thì chắc chắn không phải ruộng (ruộng <= ~1.2%)
ARTIST_A_PRIOR = {"cube": 2.34, "stair": 0.085}   # giá = a*u^3 (hàng dưới: 28.5k@u=23, 389.5k@u=55; hàng trên: 17.4k@u~60, 21.4k@u=60, 1.46k@u=25)
# Bản 20 (số liệu người dùng 29/11): giá nghệ sĩ giọng hát theo cấp L:
#   hàng trên (stair, 2 cấp liền chung giá, k = ceil(L/2)): giá = exp(-2.74544) * (k + 3.20)^3.0780   (sai <= 1.6% cấp 30-502; tổng 10 cấp từ 242 = 1.907tr so với thật 1.89tr)
#   hàng dưới (cube):                                        giá = exp(0.70351)  * (L + 1.95)^3.0376  (sai <= 0.2% cấp 44-159; cấp rất thấp có sàn giá riêng nên không áp dụng)
# Đạo hàm log tại điểm hiện tại cho u tương đương của mô hình bậc 3: u = (3/e) * (giá/A)^(1/e)  -> không phụ thuộc số đọc giá 2 lần liền (nhiễu làm tròn 3-4 chữ số làm u lệch vài %).
ARTIST_FORMULA = {"stair": (math.exp(-2.74544), 3.0780, 450.0), "cube": (math.exp(0.70351), 3.0376, 20000.0)}   # (A, e, giá tối thiểu để áp dụng)
ARTIST_U_PRIOR = {"cube": 55.0, "stair": 76.0}  # u dự phòng khi chưa đo (r ~1.058 / bước ~1.04, mốc cấp ~50 và ~150 trong số liệu)


def _u_from_ratio(ratio: float, steps: int) -> Optional[float]:
    """Từ tỉ lệ giá sau/trước `steps` bậc: ratio = ((u+steps)/u)^3 -> u (tại giá trước)."""
    if ratio is None or ratio <= 1.0 or steps <= 0:
        return None
    d = ratio ** (1.0 / 3.0) - 1.0
    return steps / d if d > 1e-9 else None


@dataclass
class CostModel:
    kind: str = "geo"                           # geo (ruộng) | cube (nghệ sĩ hàng dưới) | stair (nghệ sĩ hàng trên)
    g: float = 1.0                              # geo: hệ số giá mỗi cấp
    u: float = 55.0                             # cube/stair: chỉ số bậc hiện tại (giá ~ (u+bậc)^3)
    same_left: Optional[int] = None             # stair: 1 = lần bấm kế KHÔNG đổi giá, 0 = lần bấm kế đổi giá, None = chưa biết (lấy trung bình 2 trường hợp)
    d: float = 0.0                              # linear (Nhà tắm): số vé cộng thêm mỗi cấp (hàng trên 8, hàng dưới 40)
    c0: float = 0.0                             # linear: giá hiện tại lúc lập mô hình (để factor(j) = giá lần j / giá hiện tại)
    base: float = 0.0                           # linear: giá gốc P(0) (200 hàng trên, 1000 hàng dưới) - chỉ để suy ra số cấp hiện tại khi log
    row: int = 0                                # duyen: 0 = hàng trên, 1 = hàng dưới (u = cấp hiện tại suy từ giá)
    db: float = 0.0                             # duyen: hiệu chỉnh hệ số tăng giá (cộng vào b) khi đo thực tế lệch công thức

    def _fs(self, j: int, s: int) -> float:
        return ((self.u + (j + 1 - s) // 2) / self.u) ** 3

    def factor(self, j: int) -> float:
        """Giá lần bấm thứ j (0 = lần kế tiếp) / giá hiện tại. factor(n) cũng là giá hiện ra SAU n lần nâng."""
        if j <= 0:
            return 1.0
        if self.kind == "duyen":
            return _duyen_price(self.row, self.u + j) / _duyen_price(self.row, self.u) * math.exp(self.db * j)
        if self.kind == "linear":
            return 1.0 + self.d * j / self.c0 if self.c0 > 0 else 1.0
        if self.kind == "geo":
            return max(1.0, self.g) ** j
        if self.kind == "cube":
            return ((self.u + j) / self.u) ** 3
        if self.same_left is None:
            return 0.5 * (self._fs(j, 0) + self._fs(j, 1))
        return self._fs(j, self.same_left)

    def after(self, c: float, n: int) -> float:
        if self.kind == "linear":
            return c + self.d * max(0, n)                    # giá hiện ra sau n cấp = giá + d*n
        return c * self.factor(n)

    def sum(self, c: float, n: int) -> float:
        if n <= 0:
            return 0.0
        if self.kind == "linear":
            return n * c + self.d * n * (n - 1) / 2.0        # P + (P+d) + ... + (P+(n-1)d)
        if self.kind == "geo":
            return UpgradeBot._cost_sum(c, max(1.0, self.g), n)
        return c * sum(self.factor(j) for j in range(n))

    def within(self, c: float, budget: float, nmax: int) -> int:
        """Số cấp lớn nhất (<= nmax) nâng được với ngân sách `budget`."""
        if budget <= 0 or c <= 0 or nmax <= 0:
            return 0
        if self.kind == "linear":                            # n*c + d*n(n-1)/2 <= B  =>  n = floor((-(2c-d) + sqrt((2c-d)^2 + 8*d*B)) / (2d))
            if self.d <= 1e-12:
                k = int(budget // c)
            else:
                b_ = 2.0 * c - self.d
                k = int(math.floor((-b_ + math.sqrt(b_ * b_ + 8.0 * self.d * budget)) / (2.0 * self.d)))
            k = max(0, min(nmax, k))
            while k > 0 and self.sum(c, k) > budget:         # hiệu chỉnh sai số số thực
                k -= 1
            while k < nmax and self.sum(c, k + 1) <= budget:
                k += 1
            return k
        if self.kind == "geo":
            return UpgradeBot._levels_within(c, max(1.0, self.g), budget, nmax)
        tot, k = 0.0, 0
        while k < nmax:
            nc = c * self.factor(k)
            if tot + nc > budget:
                break
            tot += nc
            k += 1
        return k

    def levels_for(self, c0: float, c1: float, nmax: int) -> int:
        """Số cấp đã nâng ước lượng khi giá đi từ c0 tới c1."""
        if c0 <= 0 or c1 <= 0:
            return 0
        if self.kind == "linear":
            return max(0, min(nmax, int(round((c1 - c0) / self.d)))) if self.d > 1e-12 else 0
        return min(range(0, nmax + 1), key=lambda j: (abs(math.log(c0 * self.factor(j) / c1)), -j))

    def fit_sum10(self, c: float, p10: float) -> Optional["CostModel"]:
        """Mô hình cùng loại nhưng tham số (g hoặc u) chỉnh để tổng 10 cấp từ giá đơn c đúng bằng giá x10 thật p10 (chia đôi). None nếu không khớp được."""
        if self.kind == "duyen" or c <= 0 or not p10 or p10 < 10.0 * c * 0.999:      # Duyên Phận không có x10
            return None
        if self.kind == "linear":                            # x10 = 10*c + 45*d  =>  d = (x10 - 10*c)/45
            return CostModel("linear", d=max(0.0, (p10 - 10.0 * c) / 45.0), c0=c, base=self.base)
        geo = self.kind == "geo"
        lo, hi = (1.0, 3.0) if geo else (2.0, 1e6)

        def mk(x):
            return CostModel("geo", g=x) if geo else CostModel(self.kind, u=x, same_left=self.same_left)

        f_lo, f_hi = mk(lo).sum(c, 10), mk(hi).sum(c, 10)
        if not (min(f_lo, f_hi) - 1e-9 <= p10 <= max(f_lo, f_hi) + 1e-9):
            return None
        for _ in range(90):
            mid = (lo + hi) / 2.0
            if (mk(mid).sum(c, 10) < p10) == (f_lo < f_hi):
                lo = mid
            else:
                hi = mid
        return mk((lo + hi) / 2.0)

    def level(self, price: Optional[float] = None) -> Optional[float]:
        """Linear (Nhà tắm): số cấp hiện tại c = (P - base)/d. Kiểu khác: None."""
        if self.kind == "duyen":
            return self.u if price is None else _duyen_level(self.row, price)
        p = self.c0 if price is None else price
        if self.kind != "linear" or self.d <= 1e-12 or not self.base or not p:
            return None
        return (p - self.base) / self.d

    def per_level(self) -> float:
        if self.kind == "duyen":
            return self.factor(1)
        if self.kind == "linear":
            return 1.0 + self.d / self.c0 if self.c0 > 0 else 1.0
        if self.kind == "geo":
            return max(1.0, self.g)
        r = ((self.u + 1.0) / self.u) ** 3
        return r ** 0.5 if self.kind == "stair" else r

    def describe(self) -> str:
        if self.kind == "duyen":
            return f"duyên phận hàng {'trên' if self.row == 0 else 'dưới'} cấp ~{self.u:.1f} (x{self.factor(1):.4f}/cấp, hiệu chỉnh b {self.db:+.5f})"
        if self.kind == "linear":
            lv = self.level()
            return f"nhà tắm tuyến tính +{self.d:g} vé/cấp (x10 = 10×giá + {45 * self.d:g})" + ("" if lv is None else f", cấp ~{lv:.0f}")
        if self.kind == "geo":
            return f"ruộng x{self.g:.4f}/cấp"
        r = ((self.u + 1.0) / self.u) ** 3
        if self.kind == "cube":
            return f"nghệ sĩ bậc 3 (u={self.u:.0f}, x{r:.4f}/cấp)"
        return f"nghệ sĩ bậc thang 2 cấp (u={self.u:.0f}, x{r:.4f}/bước)"


@dataclass
class PlanRow:
    key: str
    ticket: str
    cost: float                                 # giá lần nâng kế tiếp
    gain: Optional[float]                       # thu nhập tăng mỗi lần nâng (đã đo), None = chưa đo
    growth: float = 1.02                        # hệ số giá mỗi cấp
    can: bool = True                            # nút bấm được (xanh)
    model: Optional[CostModel] = None           # công thức giá theo cấp (None = nhân `growth` mỗi cấp)
    maxn: Optional[int] = None                  # còn nâng được tối đa bao nhiêu cấp (trần cấp), None = không giới hạn


def plan_upgrades(rows: List[PlanRow], balances: Dict[str, float], reserve: float = 0.0, min_eff: float = 0.0,
                  max_total: int = 5000) -> Tuple[Dict[str, int], Dict[str, float]]:
    """Chọn số lần nâng mỗi hàng để TỔNG thu nhập tăng lớn nhất với số vé hiện có, theo từng LOẠI VÉ (mỗi loại 1 ngân sách riêng).

    Tham lam theo hiệu quả gain/cost: luôn nâng hàng có hiệu quả cao nhất, giá nhân `growth` sau mỗi cấp (hiệu quả giảm dần nên tối ưu), dừng khi hết vé
    hoặc hiệu quả < min_eff. Trả (số lần mỗi hàng, ngưỡng hiệu quả biên mỗi loại vé = hiệu quả thấp nhất trong các lần được chọn)."""
    counts: Dict[str, int] = {}
    cutoff: Dict[str, float] = {}
    by_ticket: Dict[str, List[PlanRow]] = {}
    for r in rows:
        if r.can and r.gain is not None and r.gain > 0 and r.cost and r.cost > 0:
            by_ticket.setdefault(r.ticket, []).append(r)
    for tk, rs in by_ticket.items():
        budget = float(balances.get(tk, 0.0)) - float(reserve)
        heap = [(-(r.gain / r.cost), i, r.cost) for i, r in enumerate(rs)]
        heapq.heapify(heap)
        total = 0
        low = None
        while heap and total < max_total:
            neg, i, c = heapq.heappop(heap)
            eff = -neg
            if eff < min_eff:
                break
            if c > budget:
                continue                        # hàng này không đủ vé nữa (giá chỉ tăng), thử hàng khác rẻ hơn
            r = rs[i]
            budget -= c
            counts[r.key] = counts.get(r.key, 0) + 1
            total += 1
            low = eff if low is None else min(low, eff)
            if r.maxn is not None and counts[r.key] >= r.maxn:
                continue
            nc = (r.cost * r.model.factor(counts[r.key])) if r.model is not None else c * max(1.0, r.growth)
            heapq.heappush(heap, (-(r.gain / nc), i, nc))
        if low is not None:
            cutoff[tk] = low
    return counts, cutoff


# ----------------------------------------------------------------------------
# 5) Trạng thái + vòng chạy (dùng giao diện UI trừu tượng để test được không cần ADB)
# ----------------------------------------------------------------------------
# Hệ số giá mỗi cấp mặc định theo hàng (người dùng cung cấp + khớp log thật: hàng trên ~0.9%, hàng dưới ~1.2%; một số hàng dưới ~1.0%) - chỉ dùng khi hàng CHƯA đo được chính xác.
# Công thức: giá cấp thứ N = P0*r^N; tổng vé để nâng N cấp liên tiếp = P0*(r^N-1)/(r-1); số cấp nâng được với ngân sách B = floor(ln(1+B*(r-1)/P0)/ln r).
GROWTH_PRIOR = (1.009, 1.012)
RESERVE_PCT = 5.0                               # chừa lại % số vé (tính theo số vé LÚC BẮT ĐẦU của từng loại vé) để dự phòng sai số công thức/đọc số

_FILE_LOCKS: Dict[str, "threading.Lock"] = {}
_FILE_LOCKS_G = threading.Lock()


def _lock_for(path: str):
    """Khoá theo đường dẫn file: nhiều luồng (nhiều giả lập chạy cùng lúc trong 1 tiến trình) không ghi chồng lên cùng 1 file."""
    with _FILE_LOCKS_G:
        return _FILE_LOCKS.setdefault(os.path.abspath(path), threading.Lock())


def _dev_tag(adb, step=None) -> str:
    """Nhãn thiết bị (+ tài khoản nếu biết) dùng đặt tên file lưu/CSV/thư mục debug riêng cho TỪNG giả lập (và từng tài khoản):
    nhiều giả lập chạy cùng lúc không ghi đè file của nhau. Tài khoản lấy từ step['account'] hoặc adb.account_key / adb.account (nếu dashboard gắn)."""
    step = step or {}
    dev = str(getattr(adb, "device_id", None) or "default")
    acc = step.get("account") or getattr(adb, "account_key", None) or getattr(adb, "account", None)
    tag = dev + (f"__{acc}" if acc else "")
    return re.sub(r"[^0-9A-Za-z._-]+", "_", tag)[:80]


TICKET_NAME = {"blue": "xanh dương", "pink": "hồng", "green": "xanh lá", "red": "đỏ", "teal": "xanh ngọc", "purple": "tím", "gold": "vàng", "white": "trắng", "?": "?"}
LAYOUT_SHORT = {"ruong": "Ruộng Đồng", "nhatam": "Nhà tắm", "nuoiduong": "Nuôi dưỡng", "duyenphan": "Duyên Phận"}


def _tk(t: str) -> str:
    """Tên hiển thị của loại vé; khoá dạng '<kiểu>:<màu>' (kiểu màn hình mới) hiện là 'Kiểu/màu', vd 'Nuôi dưỡng/tím'."""
    if ":" in t:
        lid, nm = t.split(":", 1)
        return f"{LAYOUT_SHORT.get(lid, lid)}/{TICKET_NAME.get(nm, nm)}"
    return TICKET_NAME.get(t, t)


@dataclass
class RowState:
    key: str
    item: str
    idx: int
    ticket: str = "?"
    cost: Optional[float] = None
    gain: Optional[float] = None
    growth: Optional[float] = None
    active: bool = False
    affordable: Optional[bool] = None
    presses: int = 0
    gain_fail: int = 0
    dead: bool = False                          # bấm không ăn / không đọc được mức tăng quá nhiều lần -> bỏ
    pos: int = 0                                # vị trí ô trong danh sách (1 = ô đầu)
    gain_sum: float = 0.0                       # tổng thu nhập tăng thêm nhờ các lần nâng của hàng này (theo mức tăng đo được)
    growth_precise: bool = False                # hệ số giá đo đủ chính xác (giá < 1tr hiện 4 chữ số, hoặc đo qua >= 5 cấp liền)
    growth_L: int = 0                           # số cấp dùng để đo hệ số giá (càng lớn càng chính xác)
    batch_fail: int = 0
    artist: bool = False                        # nhận ra là hàng nghệ sĩ (công thức bậc 3 / bậc thang) - đã nhận thì giữ
    stair: bool = False                         # đã thấy bấm xong giá KHÔNG đổi (bậc thang 2 cấp)
    u: Optional[float] = None                   # chỉ số bậc tại giá u_cost (giá ~ u^3 nên quy đổi theo giá hiện tại)
    u_cost: Optional[float] = None
    u_L: int = 0                                # độ chính xác của u (số cấp dùng để đo; 0 = thô)
    same_left: Optional[int] = None             # bậc thang: 1 = lần bấm kế không đổi giá, 0 = lần kế đổi giá
    dk: Optional[float] = None                  # Duyên Phận: hiệu chỉnh hệ số tăng giá đã đo thực tế (cộng vào b của công thức)
    was_active: bool = False                    # đã từng thấy nút 'Tăng cấp' (để không ghi nhầm hàng thiếu vé thành 'chưa mở')
    d: Optional[float] = None                   # Nhà tắm (linear): số vé cộng thêm mỗi cấp đã đo lại từ giá x10 thật (None = dùng NHATAM_STEP)

    def eff(self):
        if self.gain and self.cost:
            return self.gain / self.cost
        return None

    @property
    def name(self) -> str:
        return f"Ô{self.pos}-{'trên' if self.idx == 0 else 'dưới'}"


def _is_fallback_ticket(t: Optional[str]) -> bool:
    """'gold'/'white' = màu DỰ PHÒNG của _hue_name khi icon không rõ màu nào (không phải loại vé thật)."""
    return bool(t) and t.rsplit(":", 1)[-1] in ("gold", "white")


def _page_implausible(old: Optional[Page], new: Optional[Page], idx: Optional[int] = None) -> bool:
    """Khung đọc ngay sau khi bấm liên tiếp có vô lý không (hiệu ứng làm OCR sai): đổi loại vé, giá TỤT (giá chỉ tăng), số dư TĂNG (chỉ giảm khi nâng)."""
    if old is None or new is None or not new.ok:
        return False
    if (old.ticket not in ("?", "") and new.ticket not in ("?", "") and old.ticket != new.ticket
            and not _is_fallback_ticket(old.ticket) and not _is_fallback_ticket(new.ticket)):
        return True
    if old.balance is not None and new.balance is not None and new.balance > old.balance * 1.001 + 1:
        return True
    for r in new.rows:
        o = old.row(r.idx)
        if o is not None and o.cost and r.cost and r.cost < o.cost * 0.98:
            return True
    return False


def _keep_old_costs(old: Optional[Page], new: Optional[Page], idx: int):
    """Bản 24: giá chỉ TĂNG, hàng KHÔNG bấm mà đọc ra giá tụt = đọc sai -> giữ giá cũ (không để nó làm cả lần nâng bị coi là vô lý)."""
    if old is None or new is None:
        return
    for r in new.rows:
        o = old.row(r.idx)
        if r.idx != idx and o is not None and o.cost and r.cost and r.cost < o.cost * 0.98:
            r.cost, r.affordable = o.cost, o.affordable


def _step_ok(idx: int, d: float) -> bool:
    """Bước giá Nhà tắm (vé/cấp) chỉ hợp lý quanh mặc định (+8 / +40); ngoài khoảng này là đọc sai giá."""
    base = NHATAM_STEP[min(max(idx, 0), 1)]
    return 0.5 * base <= d <= 1.5 * base


def _disp_step(v: Optional[float]) -> float:
    """Bước nhỏ nhất NHÌN THẤY của số vé hiển thị: dưới 10k là số nguyên, từ 10k chỉ còn 4 chữ số (47.54tr -> 10k; 1.35tỷ -> 10tr)."""
    if not v or v < 10000:
        return 1.0
    return 10.0 ** (math.floor(math.log10(v)) - 3)


def _spend_visible(spent_expected: float, bal: Optional[float]) -> bool:
    """Mức trừ dự tính có đủ lớn để đo được bằng 2 lần đọc số dư không (sai số làm tròn <= ~5%)."""
    step = _disp_step(bal)
    return step <= 1.0 or spent_expected >= 20.0 * step


class _X10Guard:
    """Kiểm giá x10 THẬT (hiện trên nút khi đã tích x10) với giá tính theo công thức, TRƯỚC mỗi lần bấm x10. UI gọi `check(j, giá_x10, số_dư)` với j = số lần x10 đã bấm.
    Lệch < tol: bấm tiếp theo kế hoạch. Lệch >= tol ở lần đầu: đo lại công thức từ giá x10 thật, tính lại số cấp (`k10`, `k1` mới) rồi mới bấm.
    Giữa chừng lệch / giá thật vượt vé còn lại (sau chừa dự phòng) / không đọc được: dừng (`stopped`), UI bỏ tích, bot tính lại phần còn lại."""

    def __init__(self, bot, st, m: CostModel, c0: float, bal0: Optional[float], n: int, k10: int, k1: int, tol: float, cut: Optional[float] = None):
        self.bot, self.st, self.m, self.c0, self.bal0, self.n, self.tol = bot, st, m, c0, bal0, n, max(0.0, tol)
        self.cut = cut                          # bản 16: ngưỡng hiệu quả biên của lượt - sau khi đo lại công thức giá không nâng cấp nào hiệu quả thấp hơn ngưỡng
        self.k10, self.k1 = k10, k1
        self.fallback = False                   # bản 20: x10 bị bỏ ngay từ đầu -> bấm lẻ ĐỦ số cấp (k1 đã cộng 10*k10)
        self.j = 0                              # số lần x10 đã bấm
        self.k1_done = 0                        # số lần bấm lẻ đã bấm
        self.stopped = False
        self.refit = False
        self.exact = False                      # giá x10 lần đầu khớp công thức (lệch < X10_EXACT_TOL)

    def _stop(self, j: int, why: str) -> bool:
        self.bot.log("warn", f"  {self.st.name}: {why} -> dừng x10 sau {j} lần, tính lại phần còn lại")
        self.stopped, self.k10, self.k1 = True, j, 0
        return False

    def need_peek(self, j: int) -> bool:
        """Có phải đọc giá x10 trước lần bấm này không. Hàng dưới (bậc nghệ sĩ hay nhảy giá), công thức vừa đo lại hoặc chưa khớp: đọc MỌI lần."""
        return j >= self.k10 or not self.exact or self.refit or self.st.idx != 0 or j % X10_PEEK_EVERY == 0

    def exp_of(self, j: int) -> float:
        return self.m.sum(self.c0, 10 * (j + 1)) - self.m.sum(self.c0, 10 * j)

    def impossible(self, j: int, p10: Optional[float]) -> bool:
        """Giá x10 (tổng 10 cấp, giá chỉ tăng) KHÔNG thể nhỏ hơn 10 lần giá đơn lúc đầu (11.24k bị đọc thành 2.4k) -> chắc chắn đọc sai."""
        return p10 is not None and j == 0 and self.c0 > 0 and (p10 < 9.99 * self.c0 or p10 > 3.0 * self.m.sum(self.c0, 10))     # quá lớn (16k đọc thành 896k) cũng là đọc sai

    def suspect(self, j: int, p10: Optional[float]) -> bool:
        """Số đọc đáng ngờ (lệch công thức >= tol hoặc vô lý) -> UI đọc lại trước khi tin."""
        if p10 is None or j >= self.k10:
            return False
        if self.impossible(j, p10):
            return True
        exp = self.exp_of(j)
        return exp > 0 and abs(p10 / exp - 1.0) >= self.tol

    def _bal_expected(self, j: int) -> Optional[float]:
        base = self.bal0 if self.bal0 is not None else self.bot.balances.get(self.st.ticket)
        return None if base is None else base - self.m.sum(self.c0, 10 * j)

    def bal_suspect(self, j: int, bal_now: Optional[float]) -> bool:
        """Bản 24: số dư đọc lúc kiểm giá x10 lệch bất thường so với (số dư trước - vé vừa tiêu) -> phải đọc lại."""
        exp = self._bal_expected(j)
        if bal_now is None or exp is None or exp <= 0:
            return False
        low = exp - (0.1 * self.m.sum(self.c0, 10 * j) + 0.01 * exp + 50.0)
        return bal_now < low or bal_now > exp * 1.01 + 50.0

    def check(self, j: int, p10: Optional[float], bal_now: Optional[float]) -> bool:
        self.j = j
        if j >= self.k10:
            return False
        bot, st = self.bot, self.st
        if p10 is None:
            if j == 0:
                bot.log("warn", f"  {st.name}: không đọc được giá x10 trên nút -> không bấm x10 mù, chuyển sang bấm lẻ")
                self.k1 += 10 * self.k10
                self.k10 = 0
                self.fallback = True
                return False
            return self._stop(j, "không đọc được giá x10 trên nút")
        if j > 0 and self.exact and not self.refit and self.st.idx == 0 and p10 < 0.5 * (self.m.sum(self.c0, 10 * (j + 1)) - self.m.sum(self.c0, 10 * j)):
            bot.log("info", f"  {st.name}: giá x10 đọc {format_amount(p10)} quá nhỏ trong khi công thức đã khớp -> đọc hỏng, bỏ qua")
            return True
        if self.impossible(j, p10):
            bot.log("warn", f"  {st.name}: giá x10 đọc {format_amount(p10)} vô lý so với giá đơn {format_amount(self.c0)} sau khi đã đọc lại -> coi là đọc sai, không dùng x10, bấm lẻ đủ {self.n} cấp")
            self.k1 += 10 * self.k10
            self.k10 = 0
            self.fallback = True
            return False
        exp = self.m.sum(self.c0, 10 * (j + 1)) - self.m.sum(self.c0, 10 * j)
        dev = (p10 / exp - 1.0) if exp > 0 else 0.0
        if self.bal_suspect(j, bal_now):
            want = self._bal_expected(j)
            if bal_now < 0.2 * want or bal_now > want:          # mất chữ số / số dư tăng = đọc sai; tụt vừa phải thì tin (thận trọng)
                bot.log("warn", f"  {st.name}: số dư đọc lúc kiểm giá x10 {format_amount(bal_now)} vô lý (dự tính ~{format_amount(want)}) -> bỏ số đọc này, dùng số dự tính")
                bal_now = None
        bal = bal_now if bal_now is not None else ((self.bal0 - self.m.sum(self.c0, 10 * j)) if self.bal0 is not None else None)
        left = (bal - bot._reserve_of(st.ticket)) if bal is not None else None
        if j > 0 and bal_now is not None and self.bal0 is not None:
            want_sp = self.m.sum(self.c0, 10 * j)
            if want_sp > 0 and _spend_visible(want_sp, self.bal0) and abs((self.bal0 - bal_now) / want_sp - 1.0) > X10_BAL_TOL:
                return self._stop(j, f"vé tốn thật {format_amount(self.bal0 - bal_now)} lệch dự tính {format_amount(want_sp)} quá {X10_BAL_TOL:.0%}")
        if abs(dev) < self.tol:
            if left is not None and p10 > left:
                return self._stop(j, f"giá x10 thật {format_amount(p10)} > vé dùng được còn {format_amount(max(left, 0.0))}")
            if j == 0:
                self.exact = abs(dev) < X10_EXACT_TOL
                bot.log("info", f"  {st.name}: giá x10 thật {format_amount(p10)} / tính {format_amount(exp)} (lệch {dev:+.1%} < {self.tol:.0%}) -> bấm theo kế hoạch")
            return True
        if j > 0:
            return self._stop(j, f"giá x10 thật {format_amount(p10)} / tính {format_amount(exp)} (lệch {dev:+.1%})")
        m2 = self.m.fit_sum10(self.c0, p10)
        if m2 is None:
            return self._stop(j, f"giá x10 thật {format_amount(p10)} / tính {format_amount(exp)} (lệch {dev:+.1%}) không khớp công thức nào")
        bot._apply_refit(st, m2, self.c0)
        n2 = m2.within(self.c0, left, self.n) if left is not None else self.n
        n_b = n2
        n2 = bot._n_by_cut(m2, self.c0, st.gain, self.cut, n2)             # bản 16: công thức mới đắt hơn -> chỉ nâng các cấp còn đạt ngưỡng hiệu quả biên (trước đây chỉ co theo vé: 49 -> 17 cấp)
        if n2 < n_b:
            bot.log("warn", f"  {st.name}: công thức đo lại khiến hiệu quả cấp thứ {n2 + 1} chỉ {st.gain / (self.c0 * m2.factor(n2)):.3g}/vé < ngưỡng biên {self.cut:.3g}/vé -> chỉ nâng {n2} cấp (không nâng thêm {n_b - n2} cấp theo vé còn lại)")
        k10n, k1n = bot._split10(n2)
        bot.log("warn", f"  {st.name}: giá x10 thật {format_amount(p10)} / tính {format_amount(exp)} (lệch {dev:+.1%} >= {self.tol:.0%}) -> TÍNH LẠI trước khi bấm: "
                        f"{self.m.describe()} => {m2.describe()}; nâng {self.n} -> {n2} cấp ({k10n}×x10 + {k1n}×1)")
        self.m, self.refit, self.k10, self.k1 = m2, True, k10n, k1n
        return j < self.k10


class _Stop(Exception):
    pass


class UpgradeBot:
    """ui cần có: page() -> Page | None, press(page, idx) -> (Page | None, gain | None),
    next_item(page, step=1) -> Page | None (sang ô kế: step=+1 phải / -1 trái; trả trang mới đã đọc, None = không đổi được/hết danh sách);
    tuỳ chọn (nhanh): go_edge(page, step) -> (Page, số lần bấm) bấm liên tục tới ô đầu/cuối; jump(page, step, n) -> Page bấm liên tục n lần.

    Danh sách ô là TUYẾN TÍNH (ô đầu không có mũi tên trái, ô cuối không có mũi tên phải), KHÔNG vòng tròn. Ô được định danh bằng VỊ TRÍ (1 = ô đầu):
    bot lùi về ô đầu rồi đi sang phải đọc hết (`_scan`) tới khi gặp `end_locked` (3) ô liên tiếp không còn nút 'Tăng cấp' (chưa mở / 'Kích hoạt')
    hoặc hết mũi tên phải; các lượt nâng sau đi tới lui đúng khoảng có việc."""

    def __init__(self, ui, log=None, should_stop=None, test=False, max_items=80, max_passes=5, min_eff=0.0, reserve=0.0,
                 max_seconds=0, cost_growth=None, gain_fail_limit=2, gain_retry=3, now=time.time, rewind=True, end_locked=3,
                 probe_on_scan=True, state_file=None, resume=True, max_age_hours=0, use_x10=True, x10_min=10, data_file=None, reserve_pct=RESERVE_PCT, cost_model="auto", x10_tol=0.05, per_item=None, tab=""):
        self.ui = ui
        self.tab_name = str(tab or "")
        self.per_item = per_item                        # bản 18: nâng NGAY từng ô ngay khi quét tới (mỗi ô có xu riêng). None = tự bật ở Duyên Phận; True/False = ép
        self.log = log or (lambda level, msg: print(f"[{level}] {msg}"))
        self.should_stop = should_stop or (lambda: False)
        self.test = bool(test)
        self.max_items, self.max_passes = int(max_items), int(max_passes)
        self.min_eff, self.reserve = float(min_eff), float(reserve)
        self.max_seconds = float(max_seconds or 0)
        self.cost_growth = float(cost_growth) if cost_growth else None     # ép 1 hệ số giá cho mọi hàng chưa đo chính xác; None = theo hàng (GROWTH_PRIOR)
        self.reserve_pct = max(0.0, float(reserve_pct))
        self._alias_logged: set = set()
        self._probe_tries = 0                           # số vòng đo-trước đã chạy
        self._probe_only_last = False
        self.x10_tol = max(0.0, float(x10_tol))        # lệch giá x10 thật so với giá tính >= số này thì tính lại trước khi bấm
        self.cost_model = cost_model if cost_model in ("auto", "ruong", "nghesi") else "auto"   # công thức giá: auto / ruong / nghesi
        self.gain_fail_limit = int(gain_fail_limit)
        self._small_pass = False
        self._no_effect = 0                                # số lô bấm liền nhau không có tác dụng
        self._replan = False                               # bản 16: vé tốn thật vượt dự tính > 10% -> dừng lượt, lập kế hoạch lại
        self.gain_retry = max(0, int(gain_retry))          # bản 15: không đọc được mức tăng sau khi nâng -> nâng thêm 1 cấp rồi đọc lại, tối đa gain_retry lần (mặc định 2)
        self.rewind, self.end_locked = bool(rewind), max(1, int(end_locked))
        self.probe_on_scan = bool(probe_on_scan)        # nâng thử mỗi hàng 1 cấp NGAY khi quét tới ô đó (khỏi đi lại lần nữa để dò)
        self.state_file = state_file or None            # file JSON lưu kết quả đo (mức tăng/hệ số giá từng hàng) để chạy lại / chạy tiếp
        self.resume = bool(resume)
        self.max_age_hours = float(max_age_hours or 0)
        self.use_x10 = bool(use_x10)                    # nâng nhiều cấp thì tích 'Nâng cấp x10' (mỗi lần bấm +10 cấp) cho nhanh
        self.x10_min = max(2, int(x10_min))             # chỉ dùng x10 khi cần nâng >= số cấp này
        self.data_file = data_file or None              # CSV thu thập dữ liệu (cấp, giá, vé, mức tăng) để phân tích
        self._saved: Dict = {}                          # kết quả đã nạp từ file lưu
        self.mismatch = 0                               # số ô không khớp ô đã lưu (khác tài khoản / danh sách đổi)
        self.layout: Optional[Layout] = None            # kiểu màn hình nhận được (đọc từ trang đầu tiên)
        self._bal_rej_map: Dict[str, Tuple[Optional[float], Optional[float], int]] = {}   # bản 20: như _bal_rej nhưng theo từng loại vé (màn hình khác Nhà tắm)
        self._maybe_spent: Dict[str, float] = {}   # vé CÓ THỂ đã trừ ở lần bấm chưa xác nhận được
        self._last_gap = 0                              # bản 20: số cấp THIẾU của lượt vừa báo cáo (0 = nâng đủ kế hoạch)
        self._pass_replan = False
        self.duyen_half = True                          # bản 20: Duyên Phận nâng nửa kế hoạch rồi đọc lại
        self._bal_rej: Tuple[Optional[float], Optional[float], int] = (None, None, 0)      # Nhà tắm: số dư đọc lệch mốc gần nhất, số đọc lệch đầu tiên, số lần lặp lại nhất quán
        self._pass_stat: Dict[str, Dict] = {}           # đã nâng / dự tính của lượt đang chạy (theo hàng)
        self.plan_total = 0                             # tổng số cấp DỰ TÍNH qua các lượt
        self.done_total = 0                             # tổng số cấp ĐÃ nâng theo kế hoạch qua các lượt
        self.adopted = 0                                # số hàng dùng lại mức tăng đã lưu
        self.prev_presses = 0                           # tổng số lần nâng của các lần chạy trước (từ file lưu)
        self._save_err = False
        self.now = now
        self.t0 = now()
        self.rows: Dict[str, RowState] = {}
        self.balances: Dict[str, float] = {}
        self.start_balances: Dict[str, float] = {}
        self.items: List[str] = []
        self.keys: Dict[int, str] = {}          # khoá trang (`Page.key`) của từng ô theo vị trí - để kiểm tra có tới đúng ô sau khi nhảy nhiều ô
        self.presses = 0
        self.pos = 1                            # vị trí ô hiện tại
        self.n_total = 0                        # số ô đã xem khi quét (kể cả ô chưa mở ở cuối)
        self.n_items = 0                        # vị trí ô CUỐI CÙNG còn nâng được
        self.gain_total = 0.0                   # tổng thu nhập tăng thêm (cộng mức tăng đo được ở mỗi lần nâng)
        self._bal_confirmed: set = set()        # bản 24: loại vé đã chốt số dư đầu bằng 2 lần đọc khớp nhau
        self._skip_why: Dict[str, str] = {}     # bản 24: lý do bỏ qua gần nhất của từng hàng
        self.short_tickets: set = set()         # bản 25: loại vé game đã báo THIẾU (cửa sổ 'Cách Nhận') -> không bấm nữa, loại khác vẫn làm
        self._spent_tk: set = set()             # bản 25: loại vé đã bấm nâng -> từ đây số dư KHÔNG BAO GIỜ tăng
        self.unfinished = ""                    # bản 24: khác rỗng = dừng khi CHƯA XONG (không phải do người dùng bấm dừng)

    # ---- tiện ích
    def _check(self):
        if self.should_stop():
            raise _Stop("stop")
        if self.max_seconds and self.now() - self.t0 > self.max_seconds:
            raise _Stop("timeout")

    def _canon(self, key: str) -> str:
        """(Cũ, không còn dùng để định danh ô - nay dùng vị trí.) Khoá mục chuẩn hoá theo dHash."""
        for k in self.items:
            if k == key or (len(k) == len(key) and _hamming(k, key) <= 6):
                return k
        return key

    def _canon_ticket(self, pg: Page, pos: int) -> str:
        """Loại vé thật của trang. Màu dự phòng ('vàng'/'trắng') -> (1) loại vé đã đọc rõ của chính ô này, (2) loại vé đã biết có số dư khớp (< 2%, không nhập nhằng), (3) giữ nguyên."""
        if self._is_nhatam():
            return NHATAM_TICKET
        if self._is_duyen():
            return f"{DUYEN_TICKET}{pos}"                         # mỗi nghệ sĩ (vị trí ô) 1 túi xu riêng
        t = pg.ticket
        if t == "?" or not _is_fallback_ticket(t):
            return t
        for st in self.rows.values():
            if st.pos == pos and st.ticket not in ("?", "") and not _is_fallback_ticket(st.ticket):
                return st.ticket
        if pg.balance is not None and pg.balance > 0:
            cand = sorted((abs(pg.balance - b) / b, tk) for tk, b in self.balances.items() if b and b > 0 and not _is_fallback_ticket(tk))
            if cand and cand[0][0] < 0.02 and (len(cand) == 1 or cand[1][0] > 2 * cand[0][0] + 0.003):
                key = (pos, cand[0][1])
                if key not in self._alias_logged:
                    self._alias_logged.add(key)
                    self.log("info", f"  Ô{pos}: icon vé không rõ màu ('{_tk(t)}'), số dư {format_amount(pg.balance)} khớp vé {_tk(cand[0][1])} -> tính chung túi vé đó")
                return cand[0][1]
        return t

    def _sleep(self, seconds: float):
        sl = getattr(self.ui, "sleep", None)
        if sl is not None:
            sl(seconds)

    @staticmethod
    def _spend_slack(max_spent: float) -> float:
        return 1.3 * max_spent + 100.0 if max_spent > 0 else 0.0

    def _balance_abnormal(self, tk: str, v: Optional[float], max_spent: float) -> bool:
        """Số dư đọc TĂNG, hoặc GIẢM nhiều hơn số vé vừa tiêu (tối đa `max_spent`) + sai số làm tròn hiển thị."""
        prev = self.balances.get(tk)
        if v is None or not prev or prev <= 0:
            return False
        return v > prev * 1.005 + 50 or v < prev - self._spend_slack(max_spent) - 0.01 * prev - 50

    def _below_green_price(self, pg: Page, v: Optional[float]) -> bool:
        """Bản 24 (Ruộng Đồng): giá chữ XANH (đủ vé, đọc từ màu - độc lập với số dư) mà số dư đọc lại nhỏ hơn giá = số dư đọc sai (277tr thành 2tr)."""
        if v is None or (self.layout is not None and self.layout.id != LAYOUT_A.id):
            return False
        return any(r.active and r.affordable is True and r.cost and v < 0.98 * r.cost for r in pg.rows)

    @staticmethod
    def _bal_match(read: Optional[float], exp: Optional[float], spent: float = 0.0) -> bool:
        """Số dư đọc có khớp số dư TÍNH không. Game hiện 4 chữ số (219.7tr -> sai tới 0.1tr); `spent` = vé vừa tiêu theo công thức (sai tới 3%)."""
        if read is None or exp is None or exp <= 0:
            return False
        step = 10.0 ** (math.floor(math.log10(exp)) - 3)
        return abs(read - exp) <= max(2.0 * step, 0.03 * spent, 50.0)

    def _ticket_by_balance(self, tk: str, v: Optional[float]) -> str:
        """Cùng loại vé = cùng 1 kho: số dư không khớp túi `tk` mà khớp ĐÚNG 1 túi khác -> icon bị nhận nhầm, lấy theo số dư."""
        if tk == "?" or v is None or self._is_nhatam() or self._is_duyen() or tk not in self.balances or self._bal_match(v, self.balances[tk]):
            return tk
        same = [t for t, b in self.balances.items() if t != tk and self._bal_match(v, b)]
        if len(same) != 1:
            return tk
        self.log("warn", f"  Số dư {format_amount(v)} khớp kho vé {_tk(same[0])} chứ không phải {_tk(tk)} -> tính theo {_tk(same[0])}")
        return same[0]

    def _reread_unchanged(self, pg: Optional[Page], idx: int, old_cost: Optional[float], old_bal: Optional[float]) -> Optional[Page]:
        """Sau khi bấm mà giá và số dư chưa đổi (hoặc không đọc được) -> màn hình có thể chưa cập nhật, đọc lại tối đa 3 lần."""
        for i in range(3):
            if pg is None or not pg.ok:
                break
            r = pg.row(idx)
            if (r is not None and r.cost is not None and r.cost != old_cost) or (pg.balance is not None and old_bal is not None and pg.balance < old_bal):
                break
            self._sleep(0.5 + 0.4 * i)
            re_ = self.ui.page()
            if re_ is not None and re_.ok and _same_item(re_.key, pg.key):
                pg = re_
        return pg

    def _reread_balance(self, pg: Page, tk: str, max_spent: float) -> Optional[float]:
        """Bản 24: số dư bất thường -> chờ rồi đọc lại tối đa 3 lần cùng ô. Trả số hợp lý nếu có, không thì số đọc cuối (để `_sanitize_balance` xét)."""
        last = pg.balance
        self.log("info", f"  Số dư vé {_tk(tk)} đọc {format_amount(last)} bất thường (đang theo dõi {format_amount(self.balances.get(tk))}, vừa tiêu tối đa ~{format_amount(max_spent)}) -> đọc lại")
        for i in range(3):
            self._sleep(0.5 + 0.3 * i)
            re_ = self.ui.page()
            if re_ is None or not re_.ok or re_.balance is None or not _same_item(re_.key, pg.key):
                continue
            last = re_.balance
            if not self._balance_abnormal(tk, last, max_spent):
                self.log("info", f"  Đọc lại được số dư {format_amount(last)}")
                break
        return last

    def _confirm_balance(self, pg: Page) -> Optional[float]:
        """Bản 24: số dư ĐẦU LƯỢT của 1 loại vé phải được 2 lần chụp đọc khớp nhau (102.4tr từng bị đọc thành 402.4tr làm sai phần chừa 5%). None = chưa khớp."""
        reads = [b for b in [pg.balance] if b is not None]
        for _ in range(3):
            self._sleep(0.3)
            re_ = self.ui.page()
            if re_ is None or not re_.ok or re_.balance is None or not _same_item(re_.key, pg.key):
                continue
            if any(abs(x - re_.balance) <= 0.001 * max(x, re_.balance) for x in reads):
                return re_.balance
            reads.append(re_.balance)
        return None

    def _sanitize_balance(self, pg: Optional[Page], max_spent: float = 0.0, tk: Optional[str] = None, strict_drop: bool = False):
        """Số dư vé chỉ GIẢM khi bot chạy. Số đọc TĂNG vô lý (OCR nhầm chữ số: 81.8k -> 381.8k, 348.8k -> 996.2k) bị bỏ (pg.balance = None, bot dùng số dư theo dõi/ước tính).
        Nhà tắm (1 túi vé chung): còn chặn giảm quá `max_spent` (vé đã tiêu hợp lý). Màn hình khác (bản 20): theo từng loại vé `tk`, chỉ chặn số TĂNG (giảm do nâng là bình thường).
        Mốc theo dõi cũng có thể là số đọc sai: nếu các số lệch mốc lặp lại NHẤT QUÁN 2 lần liên tiếp thì nhận làm mốc mới và đặt lại số vé lúc bắt đầu."""
        if pg is None or pg.balance is None:
            return
        tol = 0.005
        if self._is_nhatam():
            tk, ms = NHATAM_TICKET, max(0.0, max_spent)
        else:
            if not tk or tk == "?":
                return
            ms = float("inf")
            if strict_drop:                                      # bản 24: giảm quá số vé vừa tiêu cũng là bất thường
                ms, tol = self._spend_slack(max_spent), 0.01
        prev = self.balances.get(tk)
        if prev is None or prev <= 0:
            return
        v = pg.balance
        if v > 2.0 * prev and prev - self._spend_slack(max_spent) - 0.02 * prev <= v / 10.0 <= prev * 1.005 + 50:     # bản 25: MỌI màn (147.9tr -> 1.479tỷ)
            self.log("warn", f"  Số dư vé {_tk(tk)} đọc {format_amount(v)} = mất dấu chấm -> lấy {format_amount(v / 10.0)} (đang theo dõi {format_amount(prev)})")
            v = pg.balance = v / 10.0
        maybe = getattr(self, "_maybe_spent", {}).get(tk)
        if maybe and v < prev and self._bal_match(v, prev - maybe, maybe):      # lần bấm trước thực ra ĐÃ ăn
            self.log("info", f"  Số dư vé {_tk(tk)} {format_amount(v)} = {format_amount(prev)} - {format_amount(maybe)} -> lần bấm trước đã ăn, cập nhật sổ vé")
            self.balances[tk] = v
            del self._maybe_spent[tk]
            return
        rej = self._bal_rej if self._is_nhatam() else self._bal_rej_map.get(tk, (None, None, 0))

        def _save_rej(t):
            if self._is_nhatam():
                self._bal_rej = t
            else:
                self._bal_rej_map[tk] = t

        if prev - ms - tol * prev - 50 <= v <= prev * 1.005 + 50:
            _save_rej((None, None, 0))
            self.balances[tk] = v                                 # số đọc hợp lý -> cập nhật mốc theo dõi NGAY
            return
        if v > prev * 1.005 + 50 and tk in getattr(self, "_spent_tk", ()):        # bản 25: đã nâng rồi thì vé không thể tăng, đọc lặp lại bao nhiêu lần cũng không nhận
            self.log("warn", f"  Số dư vé {_tk(tk)} đọc {format_amount(v)} > đang theo dõi {format_amount(prev)} trong lúc đang nâng -> đọc sai, không nhận")
            pg.balance = None
            return
        av, first, cnt = rej
        if av is not None and av - ms - tol * av - 50 <= v <= av * 1.005 + 50:
            cnt += 1
        else:
            cnt, first = 1, v
        _save_rej((v, first, cnt))
        lost_digits = v < 0.2 * prev and tk in getattr(self, "_bal_confirmed", ())    # ~277tr đọc thành 2tr / 27tr: đọc lại bao nhiêu lần cũng không nhận
        dot_error = tk not in getattr(self, "_spent_tk", ()) and abs(prev / max(v, 1.0) - 10.0) <= 0.01     # mốc ĐẦU bị mất dấu chấm (to đúng 10 lần)
        if cnt >= 2 and (not lost_digits or dot_error):
            self.log("info", f"  Số dư vé {_tk(tk)} đọc ổn định {format_amount(v)} (lặp lại {cnt} lần) khác số dư đang theo dõi {format_amount(prev)} -> coi số theo dõi là đọc sai ban đầu, nhận {format_amount(v)} làm mốc")
            self.balances[tk] = v
            if first is not None:
                self.start_balances[tk] = first                   # số vé lúc bắt đầu thật (để chừa dự phòng đúng)
            _save_rej((None, None, 0))
            return
        self.log("warn", f"  Số dư vé {_tk(tk)} đọc {format_amount(v)} vô lý (đang theo dõi {format_amount(prev)}, vé chỉ giảm khi nâng) -> bỏ số đọc này, dùng số dư theo dõi/ước tính")
        pg.balance = None

    def _absorb(self, pg: Page, pos: Optional[int] = None, max_spent: float = 0.0):
        """Cập nhật trạng thái các hàng + số dư vé từ 1 trang vừa đọc (ô ở vị trí pos). `max_spent` = vé tối đa vừa tiêu kể từ lần đọc trước."""
        pos = self.pos if pos is None else pos
        seen = pg.balance
        if self._is_nhatam() and self._locked(pg):
            pg.balance = None                                     # trang ô chưa mở: viên thuốc số dư hay bị đọc nhầm -> không dùng
        if self._is_nhatam():
            if self._balance_abnormal(NHATAM_TICKET, pg.balance, max_spent):
                pg.balance = self._reread_balance(pg, NHATAM_TICKET, max_spent)
            self._sanitize_balance(pg, max_spent)
        tkt = self._ticket_by_balance(self._canon_ticket(pg, pos), pg.balance)
        if self._below_green_price(pg, pg.balance):
            bad = pg.balance
            for i in range(3):
                self._sleep(0.5 + 0.3 * i)
                re_ = self.ui.page()
                if re_ is not None and re_.ok and _same_item(re_.key, pg.key) and re_.balance is not None and not self._below_green_price(pg, re_.balance):
                    pg.balance = re_.balance
                    break
            else:
                pg.balance = None
            self.log("warn", f"  Số dư vé {_tk(tkt)} đọc {format_amount(bad)} nhỏ hơn giá đang báo đủ vé -> đọc lại được {format_amount(pg.balance)}")
        if not self._is_nhatam():
            if tkt != "?" and tkt not in self._bal_confirmed and self._balance_abnormal(tkt, pg.balance, max_spent):
                pg.balance = self._reread_balance(pg, tkt, max_spent)
            self._sanitize_balance(pg, max_spent, tk=tkt, strict_drop=True)
        if tkt != "?" and pg.balance is not None and tkt not in self.start_balances:
            v = self._confirm_balance(pg)
            if v is None:
                self.log("warn", f"  Số dư vé {_tk(tkt)} đầu lượt ({format_amount(pg.balance)}) không đọc được 2 lần khớp nhau -> chưa chốt, sẽ đọc lại ở lần sau")
                pg.balance = None
            else:
                pg.balance = v
                self._bal_confirmed.add(tkt)
        if tkt != "?" and pg.balance is not None:
            self.balances[tkt] = pg.balance
            self.start_balances.setdefault(tkt, pg.balance)
        if seen != pg.balance and self.layout is not None and self.layout.id != LAYOUT_A.id:     # 'đủ vé' đã tính từ số dư sai -> tính lại
            bal = pg.balance if pg.balance is not None else self.balances.get(tkt)
            for r in pg.rows:
                if bal is not None and r.cost is not None:
                    r.affordable = bal >= r.cost
        for r in pg.rows:
            k = f"{pos}#{r.idx}"
            st = self.rows.get(k)
            if st is None:
                st = self.rows[k] = RowState(k, str(pos), r.idx, pos=pos)
            if tkt != "?" and not (_is_fallback_ticket(tkt) and st.ticket not in ("?", "") and not _is_fallback_ticket(st.ticket)):
                st.ticket = tkt
            if r.cost is not None:
                self._check_price(pg, r, st, st.cost, max_spent)
                st.cost = r.cost
            st.active, st.affordable = r.active, r.affordable
            st.was_active = st.was_active or r.active

    @staticmethod
    def _locked(pg: Page) -> bool:
        """Trang không còn nút 'Tăng cấp' nào (chưa mở / 'Kích hoạt')."""
        return not any(r.active for r in pg.rows)

    def _skip(self, st: RowState, why: str):
        """Bản 24: mọi hàng bị bỏ qua phải ghi lý do ra log (và giữ để in ở bảng ĐÃ NÂNG / DỰ TÍNH + TỔNG KẾT)."""
        ps = self._pass_stat.get(st.key)
        if ps is not None:
            ps["why"] = why
        if self._skip_why.get(st.key) != why:
            self.log("info", f"  {st.name}: BỎ QUA, không nâng - {why}")
        self._skip_why[st.key] = why

    def _take_shortage(self, st: RowState) -> bool:
        """Bản 25: UI vừa phải đóng cửa sổ 'Cách Nhận' = game báo thiếu vé -> ngừng RIÊNG loại vé này."""
        if not getattr(self.ui, "shortage", False):
            return False
        self.ui.shortage = False
        self.short_tickets.add(st.ticket)
        self.log("warn", f"  {st.name}: game báo THIẾU vé {_tk(st.ticket)} ('Cách Nhận', đã đóng) -> dừng riêng loại vé này, làm tiếp loại khác")
        return True

    def _price_suspect(self, st: RowState, cost: float, last: Optional[float], max_spent: float = 0.0) -> Optional[str]:
        """Bản 25: giá vừa đọc có trái công thức / trái giá đã biết không? Trả lý do, None = hợp lý."""
        if self._is_nhatam():
            i_ = min(max(st.idx, 0), 1)
            if i_ == 1 and NHATAM_BASE[1] <= cost < 10000 and not st.d and abs((cost - NHATAM_BASE[1]) % NHATAM_STEP[1]) > 0.5:
                return "không đúng dạng 1000 + 40×cấp"
        if last:
            if cost < 0.98 * last:
                return f"thấp hơn giá đã biết {format_amount(last)} (giá chỉ tăng)"
            if last >= 1000 and cost > 2.0 * last + 0.5 * max_spent:
                return f"cao vô lý so với giá đã biết {format_amount(last)}"
        return None

    def _reread_price(self, pg: Page, st: RowState, last: Optional[float], max_spent: float = 0.0) -> Optional[float]:
        for i in range(3):
            self._sleep(0.4 + 0.3 * i)
            re_ = self.ui.page()
            if re_ is None or not re_.ok or not _same_item(re_.key, pg.key):
                continue
            r = re_.row(st.idx)
            if r is not None and r.cost and not self._price_suspect(st, r.cost, last, max_spent):
                return r.cost
        return None

    def _check_price(self, pg: Page, r, st: RowState, last: Optional[float], max_spent: float = 0.0, saved: bool = False):
        """Kiểm giá TRƯỚC khi đưa vào kế hoạch: nghi sai thì đọc lại 3 lần; vẫn sai thì giữ giá đã biết nếu đọc TỤT, còn lại bỏ giá (không nâng sai)."""
        if r.cost is None:
            return
        why = self._price_suspect(st, r.cost, last, max_spent)
        if not why:
            return
        bad = r.cost
        if saved and why.startswith("cao vô lý"):                  # bản 26: giá lưu lần trước có thể đã cũ (người chơi nâng tay) - đọc lại ra đúng số đó thì tin
            self._sleep(0.5)
            re_ = self.ui.page()
            row_ = re_.row(st.idx) if re_ is not None and re_.ok and _same_item(re_.key, pg.key) else None
            if row_ is not None and row_.cost == bad:
                self.log("info", f"  {st.name}: giá {format_amount(bad)} cao hơn giá đã lưu {format_amount(last)} nhưng đọc lại vẫn vậy -> dùng giá mới")
                return
        new = self._reread_price(pg, st, last, max_spent)
        if new is None and last and bad < last and not saved:        # giá đã LƯU có thể chính là số sai -> không chép lại, bỏ giá (lần sau tự lành)
            new = last
        r.cost = new
        bal = pg.balance if pg.balance is not None else self.balances.get(st.ticket)
        r.affordable = None if (new is None or bal is None) else bal >= new
        self.log("warn", f"  {st.name}: giá đọc {format_amount(bad)} {why} -> dùng {format_amount(new)}")

    def _plan_rows(self) -> List[PlanRow]:
        out = []
        for st in self.rows.values():
            if st.dead or st.cost is None or not st.active or st.ticket in self.short_tickets:
                continue
            out.append(PlanRow(st.key, st.ticket, st.cost, st.gain, self._growth_of(st),
                               can=(st.affordable is not False) and self._room(st) != 0, model=self._model_of(st), maxn=self._room(st)))
        return out

    def _room(self, st: RowState) -> Optional[int]:
        """Nhà tắm: hàng dưới có trần cấp = 100 × (cấp hàng trên // 100), vd trên cấp 171 -> dưới tối đa 100 (giá 5k). Trả số cấp còn nâng được, None = không biết/không giới hạn."""
        if not self._is_nhatam() or st.idx != 1 or not st.cost:
            return None
        up = self.rows.get(f"{st.pos}#0")
        if up is None or not up.cost or up.cost < NHATAM_BASE[0] - 5:
            return None
        l_up = int((up.cost - NHATAM_BASE[0] + 5) // NHATAM_STEP[0])
        l_low = int(round((st.cost - NHATAM_BASE[1]) / NHATAM_STEP[1]))
        return max(0, 100 * (l_up // 100) - l_low)

    def _gain_outlier(self, st: RowState, gain: float, cost: float) -> bool:
        """Bản 17: hiệu quả (tăng/vé) của lần đo > 5 lần trung vị các hàng CÙNG loại vé đã đo (>= 3 hàng) -> nghi đọc sai (vd 444.6k đọc thành 4.446tr)."""
        if any(o is not st and o.gain and abs(o.gain - gain) <= 0.002 * gain for o in self.rows.values()):
            return False                                            # mức tăng cố định theo hàng: trùng số đã đo ở hàng khác = đọc đúng
        effs = sorted(o.gain / o.cost for o in self.rows.values()
                      if o is not st and o.ticket == st.ticket and o.gain and o.cost)
        if len(effs) < 3 or not cost or cost < 500.0:                 # giá < 500: vùng công thức giá không đáng tin, hiệu quả vốn lệch nhiều -> không coi là bất thường
            return False
        return (gain / cost) > 5.0 * effs[len(effs) // 2]

    def _growth_prior(self, idx: int) -> float:
        """Hệ số giá dự phòng cho hàng trên (idx 0) / hàng dưới (idx 1): trung vị các hàng CÙNG vị trí đã đo chính xác (>= 3 hàng), không thì GROWTH_PRIOR."""
        if self.cost_growth:
            return self.cost_growth
        gs = sorted(st.growth for st in self.rows.values() if st.idx == idx and st.growth and st.growth_precise and not self._is_artist(st)
                    and not self._growth_too_low(st, st.growth))
        if len(gs) >= 3:
            return gs[len(gs) // 2]
        if self.layout is not None and self.layout.id != LAYOUT_A.id:
            return 1.01                         # kiểu màn hình mới: chưa có số liệu hệ số giá -> dùng 1.01 cho tới khi đo được (giá nhỏ nên đo 1 cấp đã chính xác)
        return GROWTH_PRIOR[min(idx, 1)]

    def _growth_of(self, st: RowState) -> float:
        """Hệ số giá mỗi cấp của hàng: đo chính xác (giá < 1tr hiện 4 chữ số, hoặc qua >= 5 cấp liền) thì dùng số đo; chưa thì dùng mặc định theo hàng.
        (Đo 1 cấp ở giá >= 1tr chỉ có 3 chữ số, sai ~0.4% - lớn hơn cả chênh lệch giữa 0.9% và 1.2%.)"""
        if st.growth and st.growth_precise and not self._growth_too_low(st, st.growth):
            return max(1.0, st.growth)
        return max(1.0, self._growth_prior(st.idx))

    def _growth_too_low(self, st: RowState, g: float) -> bool:
        """Bản 26: Ruộng Đồng tăng giá ~0.9-1.2%/cấp; số đo dưới 0.85%/cấp là đọc/đo sai (log: x10 tính 11.53tr, thật 12.87tr)."""
        return (not self.cost_growth and self.layout is not None and self.layout.id == LAYOUT_A.id
                and not self._is_artist(st) and g < 1.0085)

    def _is_artist(self, st: RowState) -> bool:
        if self.cost_model == "ruong":
            return False
        return (self.cost_model == "nghesi" or st.artist or st.stair
                or bool(st.growth and st.growth_precise and st.growth >= ARTIST_MIN_G))     # mức giá đã lưu từ lần chạy trước (chưa có cờ artist): >= 2%/cấp không phải ruộng

    def _is_duyen(self) -> bool:
        """Kiểu màn hình Duyên Phận (giá a·e^(bL)·L^k, không x10, xu riêng từng nghệ sĩ), trừ khi người dùng ép cost_model='ruong'."""
        return self.cost_model != "ruong" and self.layout is not None and self.layout.id == "duyenphan"

    def _is_nhatam(self) -> bool:
        """Kiểu màn hình Nhà tắm (giá tuyến tính), trừ khi người dùng ép cost_model='ruong'."""
        return self.cost_model != "ruong" and self.layout is not None and self.layout.id == "nhatam"

    def _kind_of(self, st: RowState) -> str:
        """geo (ruộng) | stair (nghệ sĩ hàng trên, hoặc đã thấy giá đứng yên sau khi bấm) | cube (nghệ sĩ hàng dưới) | linear (Nhà tắm: giá cộng thêm cố định mỗi cấp)."""
        if self._is_duyen():
            return "duyen"
        if self._is_nhatam():
            return "linear"
        if not self._is_artist(st):
            return "geo"
        return "stair" if (st.stair or st.idx == 0) else "cube"

    def _u_prior(self, kind: str, c: Optional[float]) -> float:
        """u dự phòng của hàng nghệ sĩ chưa đo: giá = a*u^3 với a gần như chung cho cùng loại hàng (số liệu: hàng dưới a~2.34, hàng trên bậc thang a~0.085);
        a lấy theo trung vị các hàng ĐÃ đo u (nếu có), không thì hằng số. Không biết giá thì dùng u cố định."""
        if not c or c <= 0:
            return ARTIST_U_PRIOR[kind]
        aa = []
        for o in self.rows.values():
            if o.u and o.u_cost and o.cost and o.u_L >= 1 and self._kind_of(o) == kind:
                un = o.u * (o.cost / o.u_cost) ** (1.0 / 3.0)
                aa.append(o.cost / un ** 3)
        a = sorted(aa)[len(aa) // 2] if len(aa) >= 2 else ARTIST_A_PRIOR[kind]
        return (c / a) ** (1.0 / 3.0)

    @staticmethod
    def _artist_formula_u(kind: str, c: Optional[float]) -> Optional[float]:
        """Bản 20: u (mô hình bậc 3) suy thẳng từ GIÁ bằng công thức đo từ ảnh; None nếu giá quá thấp / không phải nghệ sĩ."""
        f = ARTIST_FORMULA.get(kind)
        if not f or not c or c < f[2]:
            return None
        A, e, _lo = f
        return max(2.0, (3.0 / e) * (c / A) ** (1.0 / e))

    def _model_of(self, st: RowState, cost: Optional[float] = None) -> CostModel:
        kind = self._kind_of(st)
        if kind == "geo":
            return CostModel("geo", g=self._growth_of(st))
        c = cost if cost is not None else st.cost
        if kind == "duyen":
            i_ = min(max(st.idx, 0), 1)
            return CostModel("duyen", u=_duyen_level(i_, float(c or 0.0)), row=i_, db=float(st.dk or 0.0), c0=float(c or 0.0))
        if kind == "linear":
            i_ = min(max(st.idx, 0), 1)
            return CostModel("linear", d=(st.d if st.d else NHATAM_STEP[i_]), c0=float(c or 0.0), base=NHATAM_BASE[i_])
        uf = self._artist_formula_u(kind, c)
        if uf is not None and not (st.u and st.u_cost and st.u_L >= 5):
            u = uf                                               # bản 20: công thức tuyệt đối theo giá; chỉ nhường cho u đã đo qua >= 5 cấp (chính xác hơn 1 bước làm tròn)
        elif st.u and st.u_cost and c:
            u = st.u * (c / st.u_cost) ** (1.0 / 3.0)            # giá ~ u^3 -> quy đổi u theo giá hiện tại (đúng cả khi giá đổi ngoài bot)
        elif st.growth and st.growth_precise and st.growth > 1.0 and st.growth_L >= 1:
            u = _u_from_ratio(st.growth ** st.growth_L, st.growth_L) or ARTIST_U_PRIOR[kind]      # suy u từ hệ số giá đã đo/đã lưu
            if kind == "stair":
                u = _u_from_ratio(st.growth ** 2, 1) or ARTIST_U_PRIOR[kind]                          # hệ số/cấp = căn của hệ số/bước
        else:
            u = self._u_prior(kind, c)
        return CostModel(kind, u=max(2.0, u), same_left=st.same_left if kind == "stair" else None)

    def _apply_refit(self, st: RowState, m2: CostModel, c0: float):
        """Ghi công thức đã đo lại từ giá x10 thật (chính xác: tổng 10 cấp) vào trạng thái hàng."""
        if m2.kind == "linear" and self._is_nhatam() and not _step_ok(st.idx, m2.d):
            return
        if m2.kind == "linear":
            st.d = m2.d
        elif m2.kind == "geo":
            st.growth, st.growth_precise, st.growth_L = m2.g, True, max(st.growth_L, 10)
        else:
            st.u, st.u_cost, st.u_L = m2.u, c0, max(st.u_L, 10)

    def _learn_single(self, st: RowState, c0: Optional[float], c1: Optional[float], pressed: bool):
        """Học công thức giá từ 1 lần bấm: giá y nguyên -> bậc thang; tăng >= 2% -> nghệ sĩ; đo u (chỉ số bậc)."""
        if not c0 or not c1 or self.cost_model == "ruong" or self._is_nhatam() or self._is_duyen():
            return                                                    # Nhà tắm: giá cộng cố định (+8 / +40), hàng trên làm tròn chục nên "giá đứng yên" KHÔNG có nghĩa là bậc thang
        rel = c1 / c0
        if abs(rel - 1.0) < 5e-4:
            if pressed and c0 < 1e6:                                  # >= 1tr chỉ 3 chữ số nên giá có thể trông như đứng yên
                st.artist = st.stair = True
                st.same_left = 0                                      # vừa ở cấp thứ 2 của cặp -> lần kế đổi giá
            return
        if rel < 1.0 or rel > 2.0:
            return
        if rel >= ARTIST_MIN_G and c0 < 1e6:
            st.artist = True
        if self._kind_of(st) == "geo":
            return
        u0 = _u_from_ratio(rel, 1)
        L = 1 if c0 < 1e6 else 0
        if u0 and (st.u is None or L >= st.u_L):
            st.u, st.u_cost, st.u_L = u0 + 1.0, c1, L                 # neo tại giá mới
        if self._kind_of(st) == "stair":
            st.same_left = 1                                          # vừa nhảy bậc -> lần kế giá y nguyên

    def _learn_batch(self, st: RowState, c0: float, c1: Optional[float], n: int, full: bool):
        """Sau khi nâng n cấp (full = giá + vé tốn khớp, đã nâng đủ): đo lại u chính xác hơn qua nhiều cấp, theo dõi chẵn/lẻ của bậc thang."""
        kind = self._kind_of(st)
        if kind in ("geo", "linear", "duyen"):
            return
        s = st.same_left if kind == "stair" else None
        if not full or not c1:
            if kind == "stair":
                st.same_left = None
            return
        if c1 > c0 * 1.0005:
            if kind == "cube":
                k = n
            else:
                k = (n + 1 - s) // 2 if s is not None else (n // 2 if n % 2 == 0 else None)
            if k and n >= 5 and n >= st.u_L:
                u0 = _u_from_ratio(c1 / c0, k)
                if u0:
                    st.u, st.u_cost, st.u_L = u0 + k, c1, n
        if kind == "stair" and s is not None:
            st.same_left = (s + n) % 2

    def _reserve_of(self, tk: str) -> float:
        """Số vé phải chừa lại của loại vé tk = reserve tuyệt đối + reserve_pct % số vé LÚC BẮT ĐẦU (cố định, không co lại sau mỗi lượt)."""
        base = self.start_balances.get(tk, self.balances.get(tk, 0.0)) or 0.0
        pct = min(self.reserve_pct, DUYEN_RESERVE_PCT) if (self.duyen_half and self._is_duyen()) else self.reserve_pct      # bản 20: Duyên Phận đọc lại xu sau mỗi nửa kế hoạch -> chừa ít hơn
        return self.reserve + base * pct / 100.0

    @staticmethod
    def _cost_sum(c: float, g: float, n: int) -> float:
        return c * n if g <= 1.0000001 else c * (g ** n - 1.0) / (g - 1.0)

    @staticmethod
    def _levels_within(c: float, g: float, budget: float, nmax: int) -> int:
        """Số cấp lớn nhất (<= nmax) nâng được với ngân sách `budget` khi giá cấp kế = c, nhân g mỗi cấp:
        tổng = c*(g^k-1)/(g-1) <= budget  =>  k = floor(ln(1 + budget*(g-1)/c) / ln g)  (công thức của người dùng), rồi hiệu chỉnh sai số số thực."""
        if budget <= 0 or c <= 0 or nmax <= 0:
            return 0
        if g <= 1.0000001:
            k = int(budget // c)
        else:
            k = int(math.floor(math.log(1.0 + budget * (g - 1.0) / c) / math.log(g)))
        k = max(0, min(nmax, k))
        cs = UpgradeBot._cost_sum
        while k > 0 and cs(c, g, k) > budget:
            k -= 1
        while k < nmax and cs(c, g, k + 1) <= budget:
            k += 1
        return k

    def _split10(self, n: int):
        no_x10 = self.layout is not None and not self.layout.has_x10     # Duyên Phận: không có ô x10 -> bấm lẻ hết
        k10 = n // 10 if (self.use_x10 and not no_x10 and n >= self.x10_min) else 0
        return k10, n - 10 * k10

    def _eff_range(self, ticket: Optional[str] = None):
        """(thấp nhất, hàng, cao nhất, hàng) của hiệu quả = tăng thu nhập / vé của lần nâng KẾ TIẾP, trong các hàng đã đo (theo loại vé nếu có)."""
        es = [(st.eff(), st) for st in self.rows.values()
              if st.active and not st.dead and st.eff() is not None and (ticket is None or st.ticket == ticket)]
        if not es:
            return None
        lo = min(es, key=lambda t: t[0])
        hi = max(es, key=lambda t: t[0])
        return lo[0], lo[1], hi[0], hi[1]

    def _eff_text(self, ticket: Optional[str] = None) -> str:
        r = self._eff_range(ticket)
        if r is None:
            return "chưa đo hàng nào"
        lo, lst, hi, hst = r
        return f"thấp nhất {lo:.3g}/vé ({lst.name}), cao nhất {hi:.3g}/vé ({hst.name})"

    # ---- lưu / nạp kết quả đo
    def _tab_pick(self, key1: str) -> str:
        """Chọn id 'tab' (kiểu màn hình + danh sách ô) để đặt tên file lưu/CSV: tìm file đã lưu có khoá ô 1 KHỚP ô 1 hiện tại -> dùng lại id đó, không có thì lấy id mới.
        Nhờ vậy nhiều màn hình nâng cấp khác nhau (Ruộng Đồng, Nghệ Sĩ, Nhà tắm, Nuôi dưỡng...) trên cùng 1 giả lập có file riêng, không ghi đè nhau, KHÔNG cần cấu hình."""
        lid = self.layout.id if self.layout else "ruong"
        if self.tab_name:                                       # bản 25: field bước `tab` = tên phòng, không phụ thuộc thứ tự chạy
            return f"{lid}_{re.sub(r'[^0-9A-Za-z-]+', '-', self.tab_name)}"
        tmpl = self.state_file if (self.state_file and "{tab}" in self.state_file) else None
        if tmpl is None:
            return f"{lid}_1"
        for f in sorted(glob.glob(tmpl.replace("{tab}", f"{lid}_*"))):
            m = re.search(re.escape(lid) + r"_([0-9a-f]+)\.json$", os.path.basename(f))
            if not m:
                continue
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    saved_keys = json.load(fh).get("keys", {})
                k1 = saved_keys.get("1")
                if self.layout is not None and self.layout.circular and not (k1 and _same_item(key1, k1)):     # bản 24: danh sách xoay vòng mở ở ô khác lần trước -> khớp ô bất kỳ
                    k1 = next((k for k in saved_keys.values() if _same_item(key1, k)), k1)
            except Exception:
                continue
            if k1 and _same_item(key1, k1):
                return f"{lid}_{m.group(1)}"
        tab = f"{lid}_{hashlib.md5(key1.encode()).hexdigest()[:8]}"     # bản 25: tên theo hình ô 1 của phòng, không theo thứ tự chạy (tra lại vẫn bằng khoá)
        legacy = tmpl.replace("__{tab}", "")                    # file lưu KIỂU CŨ (chưa có {tab}): nếu khớp ô 1 thì chuyển sang tên mới (giữ kết quả đã đo)
        if legacy != tmpl and os.path.exists(legacy):
            try:
                with open(legacy, "r", encoding="utf-8") as fh:
                    k1 = json.load(fh).get("keys", {}).get("1")
                if k1 and _same_item(key1, k1):
                    os.replace(legacy, tmpl.replace("{tab}", tab))
                    if self.data_file and "{tab}" in self.data_file:
                        old_csv = self.data_file.replace("__{tab}", "")
                        if os.path.exists(old_csv):
                            os.replace(old_csv, self.data_file.replace("{tab}", tab))
            except Exception:
                pass
        return tab

    def _load_state(self):
        """Nạp kết quả đo của các lần chạy trước (mức tăng + hệ số giá từng hàng, khoá nhận ô) để khỏi nâng thử lại. Lỗi/không có file = chạy như lần đầu."""
        self._saved = {}
        if not self.state_file or not self.resume or not os.path.exists(self.state_file):
            return
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                d = json.load(f)
            assert isinstance(d, dict) and isinstance(d.get("rows"), dict) and isinstance(d.get("keys"), dict)
        except Exception as e:
            self.log("warn", f"Nâng cấp tối ưu: không đọc được file kết quả đã lưu ({self.state_file}): {e} -> bỏ qua")
            return
        age_h = (time.time() - float(d.get("saved_at", 0))) / 3600.0 if d.get("saved_at") else None
        if self.max_age_hours and age_h is not None and age_h > self.max_age_hours:
            self.log("info", f"Nâng cấp tối ưu: kết quả đã lưu quá cũ ({age_h:.1f}h > {self.max_age_hours:g}h) -> đo lại từ đầu")
            return
        self._saved = d
        self.prev_presses = int(d.get("totals", {}).get("presses", 0) or 0)
        self.log("info", f"Nâng cấp tối ưu: có kết quả đã lưu ({len(d['rows'])} hàng, {len(d['keys'])} ô"
                         + (f", lưu {age_h:.1f}h trước" if age_h is not None else "") + f") - ô nào vẫn khớp thì dùng lại mức tăng, KHÔNG nâng thử lại [{self.state_file}]")

    def _adopt(self, pos: int, pg: Page):
        """Ô ở vị trí pos khớp ô đã lưu (cùng khoá trang) -> lấy lại mức tăng + hệ số giá đã đo cho các hàng của ô."""
        saved_keys = self._saved.get("keys", {})
        sk = saved_keys.get(str(pos))
        if sk is None or not _same_item(pg.key, sk):                 # bản 24: ô đổi vị trí (mở ở ô khác) -> tìm theo khoá, chỉ nhận khi khớp DUY NHẤT
            hit = [p for p, k in saved_keys.items() if _same_item(pg.key, k)]
            sp = int(hit[0]) if len(hit) == 1 else None
        else:
            sp = pos
        if sp is None:
            if sk is None:
                return
            self.mismatch += 1
            self.log("warn", f"Nâng cấp tối ưu: ô {pos} KHÁC ô đã lưu (danh sách ô đã đổi / tài khoản khác?) -> không dùng kết quả cũ của ô này")
            return
        for idx in (0, 1):
            sr = self._saved["rows"].get(f"{sp}#{idx}")
            st = self.rows.get(f"{pos}#{idx}")
            if not sr or st is None or st.gain is not None:
                continue
            if sr.get("cost") and st.cost:                         # bản 25: đối chiếu giá vừa đọc với giá đã lưu
                r_ = pg.row(idx)
                if r_ is not None and r_.cost:
                    self._check_price(pg, r_, st, float(sr["cost"]), saved=True)
                    st.cost, st.affordable = r_.cost, r_.affordable
            if sr.get("gain"):
                st.gain = float(sr["gain"])
                self.adopted += 1
            if sr.get("growth"):
                st.growth = float(sr["growth"])
                st.growth_precise = bool(sr.get("growth_precise", False))
                st.growth_L = int(sr.get("growth_L", 0) or 0)
            if sr.get("artist") or sr.get("stair"):
                st.artist, st.stair = True, bool(sr.get("stair"))
            if sr.get("d") and (not self._is_nhatam() or _step_ok(st.idx, float(sr["d"]))):
                st.d = float(sr["d"])
            if sr.get("dk"):
                st.dk = float(sr["dk"])
            if sr.get("u") and sr.get("u_cost"):
                st.u, st.u_cost, st.u_L = float(sr["u"]), float(sr["u_cost"]), int(sr.get("u_L", 0) or 0)

    def _save_state(self):
        if not self.state_file:                          # bản 23: chế độ TEST cũng lưu (đo 1 cấp mỗi hàng rồi lưu lại)
            return
        try:
            rows = {k: {"pos": st.pos, "idx": st.idx, "ticket": st.ticket, "gain": st.gain, "growth": st.growth, "growth_precise": st.growth_precise,
                                  "growth_L": st.growth_L, "cost": st.cost, "presses": st.presses,
                                  "artist": st.artist, "stair": st.stair, "u": st.u, "u_cost": st.u_cost, "u_L": st.u_L, "d": st.d, "dk": st.dk}
                    for k, st in self.rows.items() if st.gain is not None or st.presses}
            old_rows = self._saved.get("rows", {})
            keys = {str(p): k for p, k in self.keys.items()}
            free = max([0] + [int(p) for p in keys] + [int(p) for p in self._saved.get("keys", {})])
            for p, k in self._saved.get("keys", {}).items():    # ô chưa tới lần này giữ nguyên kết quả cũ; khớp theo KHOÁ (bản 24), vị trí đã bị ô khác chiếm thì dời ra cuối
                if any(_same_item(k, cur) for cur in self.keys.values()):
                    continue
                q = p
                if q in keys:
                    free += 1
                    q = str(free)
                keys[q] = k
                for idx in (0, 1):
                    v = old_rows.get(f"{p}#{idx}")
                    if v:
                        rows[f"{q}#{idx}"] = dict(v, pos=int(q))
            for k, v in old_rows.items():                        # ô đã tới nhưng hàng chưa đo lại: lấy của đúng ô đó (theo khoá)
                cur_key = self._saved.get("keys", {}).get(str(v.get("pos")))
                hit = [p for p, ck in self.keys.items() if cur_key and _same_item(cur_key, ck)]
                if len(hit) == 1:
                    rows.setdefault(f"{hit[0]}#{v.get('idx')}", dict(v, pos=hit[0]))
            d = {"version": 1, "saved_at": time.time(), "saved_text": time.strftime("%Y-%m-%d %H:%M:%S"), "n_total": self.n_total, "n_items": self.n_items,
                 "totals": {"presses": self.prev_presses + self.presses, "gain": float(self._saved.get("totals", {}).get("gain", 0) or 0) + self.gain_total},
                 "keys": keys, "rows": rows}
            with _lock_for(self.state_file):                    # nhiều luồng/giả lập không ghi chồng lên cùng 1 file (mỗi giả lập đã có file riêng - xem _dev_tag)
                try:
                    import paths
                    paths.save_json(self.state_file, d, backup=False)
                except ImportError:
                    os.makedirs(os.path.dirname(self.state_file) or ".", exist_ok=True)
                    tmp = self.state_file + ".tmp"
                    with open(tmp, "w", encoding="utf-8") as f:
                        json.dump(d, f, ensure_ascii=False)
                    os.replace(tmp, self.state_file)
        except Exception as e:
            if not self._save_err:
                self._save_err = True
                self.log("warn", f"Nâng cấp tối ưu: không lưu được kết quả ({e})")

    def _csv(self, st: RowState, kind: str, levels: int, c0, c1, b0, b1, gain):
        """Ghi 1 dòng dữ liệu (để phân tích giá theo cấp / mức tăng từng hàng). Mở bằng Excel/Google Sheets được. Mỗi giả lập/tài khoản 1 file riêng."""
        if not self.data_file:
            return
        try:
            spent = (b0 - b1) if (b0 is not None and b1 is not None) else ""
            row = [time.strftime("%Y-%m-%d %H:%M:%S"), st.pos, "tren" if st.idx == 0 else "duoi", st.ticket, kind, levels,
                   "" if c0 is None else c0, "" if c1 is None else c1, "" if b0 is None else b0, "" if b1 is None else b1, spent,
                   "" if gain is None else gain, "" if not st.growth else round(st.growth, 5), st.presses]
            with _lock_for(self.data_file):
                new = not os.path.exists(self.data_file)
                os.makedirs(os.path.dirname(self.data_file) or ".", exist_ok=True)
                with open(self.data_file, "a", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f)
                    if new:
                        w.writerow(["thoi_gian", "o", "hang", "ve", "loai", "so_cap", "gia_truoc", "gia_sau", "so_du_truoc", "so_du_sau", "ve_ton",
                                    "tang_moi_cap", "he_so_gia", "tong_cap_da_nang"])
                    w.writerow(row)
        except Exception:
            pass

    # ---- điều hướng
    def _locate(self, pg: Optional[Page]) -> Optional[int]:
        """Trang pg đang ở ô vị trí nào (theo khoá đã lưu khi quét)? None nếu không khớp ô nào hoặc khớp nhiều ô."""
        if pg is None or not pg.ok:
            return None
        hit = [p for p, k in self.keys.items() if _same_item(pg.key, k)]
        return hit[0] if len(hit) == 1 else None

    @property
    def circular(self) -> bool:
        return bool(self.layout is not None and self.layout.circular and self.n_total > 1)

    def _plan_move(self, target: int):
        """(bước +1/-1, số bước) ngắn nhất để từ ô hiện tại tới target; danh sách xoay vòng thì được đi vòng qua đầu/cuối."""
        d = target - self.pos
        if not self.circular:
            return (1 if d > 0 else -1), abs(d)
        n = self.n_total
        fwd, back = d % n, (-d) % n
        return (1, fwd) if fwd <= back else (-1, back)

    def _advance(self, step: int):
        self.pos = (self.pos - 1 + step) % self.n_total + 1 if self.circular else self.pos + step

    def _dist(self, a: int, b: int) -> int:
        d = abs(a - b)
        return min(d, self.n_total - d) if self.circular else d

    def _goto(self, pg: Page, target: int) -> Page:
        """Tới ô `target`: nhiều ô thì bấm LIÊN TỤC mũi tên (`ui.jump`, nhanh) rồi kiểm khoá trang; lệch thì xác định lại vị trí và đi nốt từng ô."""
        jump = getattr(self.ui, "jump", None)
        step, n = self._plan_move(target)
        if jump is not None and n >= 2 and target in self.keys:
            self._check()
            npg = jump(pg, step, n)
            for i in range(4):                                  # bản 24: trang chưa đọc được -> chờ đọc lại
                if npg is not None and npg.ok:
                    break
                self._sleep(1.0 + 0.5 * i)
                npg = self.ui.page()
            if npg is not None and npg.ok:
                pg = npg
                if _same_item(npg.key, self.keys[target]):
                    self.pos = target
                    return pg
                found = self._locate(npg)
                if found is None:                                        # banner 'Tăng Thu Nhập' (vừa nâng thử) đè khoá nhận ô: chờ banner tắt rồi đọc lại
                    sl_ = getattr(self.ui, "sleep", None)
                    for _try in range(4):
                        if sl_ is not None:
                            sl_(1.2)
                        re_ = self.ui.page()
                        if re_ is None or not re_.ok:
                            continue
                        pg = re_
                        if _same_item(re_.key, self.keys[target]):
                            self.pos = target
                            self.log("info", f"Nâng cấp tối ưu: đã tới ô {target} sau khi chờ banner tắt (đọc lại lần {_try + 1})")
                            return pg
                        found = self._locate(re_)
                        if found is not None:
                            break
                if found is None:
                    raise _Stop(f"mất vị trí ô sau khi bấm liên tục {n} lần (cần tới ô {target}) - xem ảnh bots/debug/upgrade/")
                self.log("warn", f"Nâng cấp tối ưu: bấm liên tục lệch (tới ô {found}, cần ô {target}) -> đi nốt từng ô")
                self.pos = found
            else:
                raise _Stop(f"không đọc được trang sau khi bấm liên tục {n} lần")
        while self.pos != target:
            self._check()
            step, _n = self._plan_move(target)
            npg = self._step_to(pg, step)
            if npg is None:
                self._save_nav_fail()
                raise _Stop(f"CHƯA XONG: không sang được ô kế (đang ở ô {self.pos}, cần tới ô {target})")
            pg = npg
        return pg

    def _save_nav_fail(self):
        """Bản 26: kẹt không chuyển được ô -> lưu ảnh màn hình để soi nguyên nhân."""
        sv, fr = getattr(self.ui, "_save", None), getattr(self.ui, "_frame", None)
        if sv is not None and fr is not None:
            im = fr()
            if im is not None:
                sv(im, f"nav_fail_{int(time.time() * 1000) % 10 ** 9}")

    def _step_to(self, pg: Page, step: int, tries: int = 4) -> Optional[Page]:
        """Bản 24: sang ô kế (cập nhật `self.pos`). `next_item` không đổi được thì CHỜ, ĐỌC LẠI, XÁC ĐỊNH VỊ TRÍ theo khoá rồi đi tiếp. None = chịu thua."""
        npg = self.ui.next_item(pg, step)
        if npg is not None:
            self._advance(step)
            return npg
        want = (self.pos - 1 + step) % self.n_total + 1 if self.circular else self.pos + step
        for i in range(tries):
            self._check()
            self.log("warn", f"Nâng cấp tối ưu: chưa sang được ô {want} (đang ở ô {self.pos}) -> chờ rồi đọc lại (lần {i + 1}/{tries})")
            self._sleep(1.0 + 0.8 * i)
            cur = self.ui.page()
            if cur is None or not cur.ok:
                continue
            want_key, here_key = self.keys.get(want), self.keys.get(self.pos)
            at_want = bool(want_key) and _same_item(cur.key, want_key)
            at_here = bool(here_key) and _same_item(cur.key, here_key)
            if at_want and not at_here:                          # màn hình đổi chậm: thực ra đã sang
                self._advance(step)
                return cur
            if at_want and at_here:                              # 2 ô liền nhau trông giống hệt: không phân biệt được -> không bấm mù
                continue
            if at_here and not at_want and i >= 1:                # bản 26: chắc chắn vẫn đứng ô cũ -> bấm mũi tên lại
                npg = self.ui.next_item(cur, step)
                if npg is not None:
                    self._advance(step)
                    return npg
            if not at_here:
                found = self._locate(cur)
                if found is None:
                    continue                                     # không biết đang ở đâu: không bấm mũi tên mù
                self.log("warn", f"Nâng cấp tối ưu: xác định lại: đang ở ô {found}")
                self.pos = found
                if found == want:
                    return cur
                step = self._plan_move(want)[0]
            npg = self.ui.next_item(cur, step)
            if npg is not None:
                self._advance(step)
                if self.pos == want:
                    return npg
                step = self._plan_move(want)[0]
        return None

    def _sync(self, pg: Page) -> Page:
        """Bản 19: TRƯỚC KHI BẤM, trang đang hiện PHẢI là ô `self.pos` (khoá khớp khoá lưu lúc quét). Log thật 27/11: bấm mũi tên 'không đổi ô' (hoặc đổi trễ) làm bot tưởng đang ở ô 8, 7, 6
        trong khi màn hình vẫn là nghệ sĩ khác -> nâng nhầm nghệ sĩ + tính vé nhầm túi. Lệch thì: chờ đứng yên đọc lại (banner/hiệu ứng), xác định lại ô theo khoá (`_locate`) rồi đi tới đúng ô;
        không xác định được thì DỪNG (không bấm nhầm)."""
        want = self.keys.get(self.pos)
        if not want or pg is None:
            return pg
        sl_ = getattr(self.ui, "sleep", None)
        for attempt in range(4):
            if pg is not None and pg.ok and _same_item(pg.key, want):
                return pg
            found = self._locate(pg) if (pg is not None and pg.ok) else None
            if found is not None and found != self.pos:
                target = self.pos
                self.log("warn", f"Nâng cấp tối ưu: màn hình đang ở ô {found} nhưng bot tưởng ô {target} -> đi tới đúng ô {target} rồi mới nâng")
                self.pos = found
                pg = self._goto(pg, target)
                continue
            if attempt < 3:
                if sl_ is not None:
                    sl_(1.2)
                re_ = self.ui.page()
                if re_ is not None and re_.ok:
                    pg = re_
        raise _Stop(f"màn hình không khớp ô {self.pos} (khoá ô lệch, không xác định được ô nào) - dừng để không nâng nhầm nghệ sĩ, xem ảnh bots/debug/upgrade/")

    def _per_item_on(self) -> bool:
        if self.test:
            return False
        return bool(self.per_item) if self.per_item is not None else self._is_duyen()

    def _upgrade_here(self, pg: Page) -> Page:
        """Bản 18 (Duyên Phận): mỗi nghệ sĩ có xu riêng và chỉ so 2 hàng trên/dưới của CHÍNH nghệ sĩ đó -> không cần quét hết danh sách rồi mới lập kế hoạch chung.
        Ở ô đang đứng: nâng thử hàng chưa đo mức tăng (1 cấp), lập kế hoạch riêng 2 hàng với xu của nghệ sĩ này (chừa 5%), nâng luôn. Giá/xu lệch công thức
        giữa chừng (`_replan`) thì lập kế hoạch lại tại chỗ (tối đa 3 lần)."""
        def here():
            return [r for r in self._plan_rows() if self.rows[r.key].pos == self.pos]
        probes = [r.key for r in here() if r.gain is None and r.can]
        if probes:
            self._replan = False
            pg = self._visit(pg, {k: 1 for k in probes}, {})
        exact = False                                              # vòng trước tốn vé đúng như dự tính
        for attempt in range(DUYEN_MAX_ROUNDS if self.duyen_half else 3):
            rows = [r for r in here() if r.gain is not None]
            if not rows:
                break
            usable = {tk: max(0.0, b - self._reserve_of(tk)) for tk, b in self.balances.items()}
            counts, cutoff = plan_upgrades(rows, usable, 0.0, self.min_eff)
            counts = {k: n for k, n in counts.items() if n > 0 and not self.rows[k].dead}
            if not counts:
                if attempt == 0:
                    self.log("info", f"  Ô {self.pos}: xu còn lại không đủ để nâng thêm (đã chừa {self.reserve_pct:g}%)")
                break
            self._log_plan(f"Ô {self.pos}", rows, counts, cutoff, set())
            run = counts
            if self.duyen_half and not exact:                      # bản 20: công thức giá khó -> chỉ nâng NỬA, đọc lại xu + giá thật rồi lập kế hoạch tiếp (mức tăng/hàng cố định, không đo lại)
                run = {k: (n if n <= DUYEN_HALF_MIN else (n + 1) // 2) for k, n in counts.items()}
                if run != counts:
                    self.log("info", f"  Ô {self.pos}: nâng NỬA kế hoạch ({sum(run.values())}/{sum(counts.values())} cấp) rồi đọc lại xu + giá, lập kế hoạch tiếp (vòng {attempt + 1})")
            partial = run != counts
            plan_cost = {k: self._model_of(self.rows[k]).sum(self.rows[k].cost, n) for k, n in run.items()}
            plan_gain = {k: n * (self.rows[k].gain or 0.0) for k, n in run.items()}
            bal0 = dict(self.balances)
            self._pass_stat = {k: {"n": n, "done": 0, "spent": 0.0, "gain": 0.0} for k, n in run.items()}
            self._replan = False
            before = self.presses
            pg = self._visit(pg, run, cutoff)
            want = sum(plan_cost.values())
            spent = sum(a["spent"] for a in self._pass_stat.values())
            exact = not self._replan and want > 0 and abs(spent / want - 1.0) <= DUYEN_EXACT_TOL
            self._pass_report(f"Ô {self.pos}", plan_cost, plan_gain, bal0)
            if not self._replan and not partial:
                break
            if self.presses == before:
                break                                              # vòng này không nâng thêm được gì -> thôi, tránh lặp vô nghĩa
            self.log("info", f"  Ô {self.pos}: đọc lại xu thật rồi lập kế hoạch tiếp")
        self._replan = False
        return pg

    def _scan(self) -> Optional[Page]:
        """Lùi về ô đầu, rồi đi sang phải đọc từng ô tới khi hết danh sách. Trả trang cuối (đang đứng), None nếu không đọc được cửa sổ."""
        pg = self.ui.page()
        opener = getattr(self.ui, "open_window", None)
        for i in range(3):                                       # bản 25: đứng sai trang -> đóng cửa sổ che / mở lại, kiểm rồi mới đọc
            if pg is not None and pg.ok:
                break
            self._check()
            self.log("warn", f"Nâng cấp tối ưu: chưa thấy cửa sổ chi tiết có nút 'Tăng cấp' -> thử lại (lần {i + 1}/3)")
            if opener is not None:
                pg = opener()
            else:
                self._sleep(1.0)
                pg = self.ui.page()
        if pg is None or not pg.ok:
            return None
        circ = bool(pg.layout is not None and pg.layout.circular)
        if circ:
            self.log("info", "Nâng cấp tối ưu: danh sách XOAY VÒNG (ô cuối bấm tiếp = về ô đầu) -> coi ô đang mở là ô 1, đi sang phải tới khi quay lại ô 1")
        if self.rewind and not circ:
            edge = getattr(self.ui, "go_edge", None)
            if edge is not None:
                npg, taps = edge(pg, -1)                # bấm liên tục mũi tên trái tới khi hết mũi tên (nhanh, không đọc từng ô)
                if npg is not None and npg.ok:
                    pg = npg
                if taps:
                    self.log("info", f"Nâng cấp tối ưu: đã bấm mũi tên trái liên tục {taps} lần về ô đầu")
            else:
                back = 0
                while back < self.max_items:
                    self._check()
                    npg = self.ui.next_item(pg, -1)
                    if npg is None:
                        break
                    pg = npg
                    back += 1
                if back:
                    self.log("info", f"Nâng cấp tối ưu: đang đứng giữa danh sách, đã lùi {back} ô về ô đầu")
        self.pos = 1
        self.layout = pg.layout or LAYOUT_A
        ensure = getattr(self.ui, "ensure_x10_off", None)
        if ensure is not None:                          # bản 23: TEST cũng bấm (nâng thử) nên x10 phải đang tắt
            pg = ensure(pg) or pg
            if getattr(self.ui, "x10_dirty", False):
                raise _Stop("ô 'Nâng cấp x10' đang tích mà không bỏ tích được - hãy bỏ tích bằng tay rồi chạy lại")
        if (self.state_file and "{tab}" in self.state_file) or (self.data_file and "{tab}" in self.data_file):
            tab = self._tab_pick(pg.key)
            if self.state_file:
                self.state_file = self.state_file.replace("{tab}", tab)
            if self.data_file:
                self.data_file = self.data_file.replace("{tab}", tab)
            self.log("info", f"Nâng cấp tối ưu: màn hình '{self.layout.label}' - file kết quả: {os.path.basename(self.state_file or self.data_file or '')}")
        self._load_state()
        streak, last_open = 0, 0
        reason = ""
        wrapped = False
        while True:
            self._check()
            self._absorb(pg, self.pos)
            self.keys[self.pos] = pg.key
            self._adopt(self.pos, pg)
            states = []
            for r in sorted(pg.rows, key=lambda r: r.idx):
                if not r.active:
                    states.append("chưa mở/Kích hoạt")
                else:
                    states.append(f"giá {format_amount(r.cost)} " + ("thiếu vé" if r.affordable is False else "bấm được"))
            names = ["trên", "dưới"]
            self.log("info", f"  Ô {self.pos}: " + " | ".join(f"{names[min(r.idx, 1)]}: {t}" for r, t in zip(sorted(pg.rows, key=lambda r: r.idx), states)))
            if self.probe_on_scan or self.test:                # TEST luôn nâng thử 1 cấp mỗi hàng (bản 23)
                for r in sorted(pg.rows, key=lambda r: r.idx):     # nâng thử 1 cấp NGAY tại đây để đo mức tăng (khỏi quay lại dò sau)
                    st = self.rows.get(f"{self.pos}#{r.idx}")
                    if st is not None and st.active and st.gain is None and not st.dead and st.affordable is not False:
                        pg = self._press_row(pg, st, 1, None)
                    elif st is not None and st.active and st.gain is None and not st.dead:
                        self._skip(st, f"thiếu vé cho giá {format_amount(st.cost)} (số dư {format_amount(self.balances.get(st.ticket))}) nên chưa nâng thử")
            if self._per_item_on() and not self._locked(pg):
                pg = self._upgrade_here(pg)                    # bản 18: xu RIÊNG từng nghệ sĩ -> nâng hết xu của nghệ sĩ này luôn, rồi mới sang nghệ sĩ kế
            if self._locked(pg):
                streak += 1
            else:
                streak, last_open = 0, self.pos
            if streak >= self.end_locked:
                reason = f"gặp {streak} ô liên tiếp không còn nút 'Tăng cấp'"
                break
            if self.pos >= self.max_items:
                reason = f"đủ max_items={self.max_items}"
                break
            npg = self.ui.next_item(pg, 1)
            if npg is None:
                sl_ = getattr(self.ui, "sleep", None)
                if sl_ is not None:
                    sl_(1.5)
                re_ = self.ui.page()
                if re_ is not None and re_.ok and not _same_item(re_.key, pg.key):
                    npg = re_                                    # bản 19: ô đổi TRỄ sau khi hết thời gian chờ (animation chậm) -> không phải ô cuối, đừng coi là hết danh sách
                    self.log("warn", f"Nâng cấp tối ưu: sau ô {self.pos} màn hình đổi ô chậm (mũi tên bấm được) -> tiếp tục quét")
            if npg is None and circ:                             # bản 24: xoay vòng không có "ô cuối" -> đây là lỗi chuyển ô
                for i in range(4):
                    self._check()
                    self.log("warn", f"Nâng cấp tối ưu: chưa sang được ô {self.pos + 1} khi quét -> chờ rồi thử lại (lần {i + 1}/4)")
                    self._sleep(1.0 + 0.8 * i)
                    cur = self.ui.page()
                    if cur is None or not cur.ok:
                        continue
                    npg = cur if not _same_item(cur.key, pg.key) else self.ui.next_item(cur, 1)
                    if npg is not None:
                        break
                if npg is None:
                    self._save_nav_fail()
                    self.unfinished = f"quét chưa hết danh sách (kẹt ở ô {self.pos})"
                    reason = "CHƯA XONG: " + self.unfinished
                    break
            if npg is None:
                reason = "hết mũi tên phải (ô cuối)"
                break
            if circ and self.pos >= 2 and _same_item(npg.key, self.keys.get(1, "")):
                reason = "đã quay lại ô 1 (danh sách xoay vòng)"
                wrapped = True
                pg = npg
                break
            pg = npg
            self.pos += 1
        self.n_total, self.n_items = self.pos, last_open
        if wrapped:
            self.pos = 1                                        # thực tế đang đứng ở ô 1 (vừa quay vòng)
        locked = sum(1 for p in range(1, self.n_total + 1) if not any(st.active for st in self.rows.values() if st.pos == p))
        nrows = sum(1 for st in self.rows.values() if st.active)
        self.log("info", f"Nâng cấp tối ưu: QUÉT XONG ({reason}) - đã xem {self.n_total} ô; ô cuối còn nâng được là ô {last_open}; "
                         f"{self.n_total - locked} ô có nút 'Tăng cấp', {locked} ô chưa mở; {nrows} hàng nâng được; vé: "
                 + (", ".join(f"{_tk(k)}={format_amount(v)}" for k, v in sorted(self.balances.items())) or "?")
                 + (f"; dùng lại mức tăng đã lưu của {self.adopted} hàng" if self.adopted else "")
                 + f"; nâng thử trong lúc quét: {self.presses} lần")
        self._save_state()
        return pg

    # ---- chạy
    def run(self) -> bool:
        try:
            return self._run()
        except _Stop as e:
            self.log("info", f"Nâng cấp tối ưu: dừng ({e}) sau {self.presses} lần nâng")
            if str(e) != "stop":                                 # người dùng / màn hình kết thúc bảo dừng thì không phải lỗi
                self.unfinished = str(e).replace("CHƯA XONG: ", "")
            self._summary()
            return False

    def _run(self) -> bool:
        pg = self._scan()
        if pg is None:
            self.log("warn", "Nâng cấp tối ưu: không đọc được cửa sổ chi tiết (hãy MỞ SẴN 1 ô có 2 hàng 'Tăng cấp'). Xem ảnh bots/debug/upgrade/")
            self.unfinished = "không đọc được cửa sổ chi tiết"
            return False
        if self.n_items <= 0:
            self.log("warn", "Nâng cấp tối ưu: không có ô nào còn nút 'Tăng cấp'")
            return True
        self._table("Bảng hàng sau khi quét")
        if self.test:
            rows_done = [st for st in self.rows.values() if st.presses]
            self.log("info", f"Nâng cấp tối ưu [TEST]: đã nâng thử 1 cấp mỗi hàng ({len(rows_done)} hàng, {self.presses} lần bấm) và đọc chỉ số (giá, mức tăng, hiệu quả); KHÔNG nâng theo kế hoạch.")
            self._table("Kết quả đo ở chế độ TEST")
            self._save_state()
            self._summary()
            return True
        for ps in range(1, self.max_passes + 1):
            self._check()
            before = self.presses
            pg = self._do_pass(ps, pg)
            if self._small_pass:
                break
            if self.presses == before:
                if self._probe_only_last and self._probe_tries < 3:
                    continue                                    # vòng đo không nâng được gì: thử lại (tối đa 3 vòng) rồi mới nâng theo hàng đã đo
                break
            if not self._probe_only_last and self._last_gap == 0 and not self._pass_replan and not self._worth_another_pass():
                self.log("info", f"  Lượt {ps}: đã nâng ĐỦ kế hoạch, vé còn lại không đủ cho thêm vài cấp đáng kể -> dừng, không đi lượt nữa")
                break                                           # bản 20: một lượt là đủ khi không còn gì đáng nâng
        self._table("Bảng hàng sau khi nâng")
        self._save_state()
        self._summary()
        return not self.unfinished

    def _worth_another_pass(self) -> bool:
        """Bản 20: còn vé dùng được cho >= max(3, 2% số cấp đã nâng) cấp ở các hàng đã đo mức tăng thì mới đáng đi thêm 1 lượt (đi lượt chỉ để nâng 1-2 cấp lẻ là phí thời gian)."""
        rows = [r for r in self._plan_rows() if r.gain is not None]
        usable = {tk: max(0.0, b - self._reserve_of(tk)) for tk, b in self.balances.items()}
        counts, _cut = plan_upgrades(rows, usable, 0.0, self.min_eff)
        left = sum(n for k, n in counts.items() if n > 0 and not self.rows[k].dead)
        return left >= max(3, int(0.02 * max(self.done_total, 1)))

    def _table(self, title: str = ""):
        self.log("info", f"--- {title} (ô-hàng | vé | giá lần kế | tăng/lần | hiệu quả = tăng/vé) ---")
        for st in sorted(self.rows.values(), key=lambda r: (r.pos, r.idx)):
            e = st.eff()
            state = ("thiếu vé" if st.affordable is False else "bấm được") if st.active else \
                    ("thiếu vé" if (st.affordable is False and (st.was_active or st.gain is not None)) else "chưa mở")
            if st.dead:
                state += ", BỎ"
            self.log("info", f"  {st.name:<10} vé {_tk(st.ticket):<10} giá {format_amount(st.cost):>8} {state:<18} "
                             f"tăng {format_amount(st.gain):>8} hiệu quả {'?' if e is None else f'{e:.3g}'}"
                             + (f"  (đã nâng {st.presses} lần)" if st.presses else ""))
        for tk in sorted(self.balances):
            self.log("info", f"  Hiệu quả vé {_tk(tk)}: {self._eff_text(tk)}")

    def _refresh_balance(self) -> set:
        """Bản 25: đọc lại số vé THẬT trước khi báo cáo (chỉ nhận số không lớn hơn sổ). Trả các loại vé đã kiểm được."""
        ok: set = set()
        if not self.presses:
            return ok
        for i in range(3):
            try:
                pg = self.ui.page()
            except Exception:
                pg = None
            if pg is not None and pg.ok and pg.balance is not None:
                tk = self._canon_ticket(pg, self.pos)
                prev = self.balances.get(tk)
                if prev is not None:
                    v = pg.balance
                    if v > 2.0 * prev and v / 10.0 <= prev * 1.005 + 50:
                        v /= 10.0
                    if v <= prev * 1.005 + 50 and v >= 0.2 * prev:
                        self.balances[tk] = v
                        ok.add(tk)
                        break
            self._sleep(0.8 + 0.4 * i)
        return ok

    def _summary(self):
        checked = self._refresh_balance()
        done = sorted((st for st in self.rows.values() if st.presses), key=lambda r: (r.pos, r.idx))
        self.log("info", f"=== TỔNG KẾT: {self.presses} lần nâng ở {len(done)} hàng, thu nhập tăng thêm ~{format_amount(self.gain_total)} (cộng mức tăng đo ở từng lần nâng) ===")
        if self.plan_total:
            self.log("info", f"  Theo kế hoạch (công thức): đã nâng {self.done_total} / dự tính {self.plan_total} cấp")
        if self.prev_presses:
            self.log("info", f"  Cộng cả các lần chạy trước: {self.prev_presses + self.presses} lần nâng")
        if self.state_file:
            self.log("info", f"  Đã lưu kết quả đo vào {self.state_file} (lần sau chạy lại/chạy tiếp sẽ dùng, khỏi nâng thử lại)")
        for tk in sorted(self.balances):
            a, b = self.start_balances.get(tk), self.balances.get(tk)
            if a is not None and b is not None:
                self.log("info", f"  Vé {_tk(tk)} ({'vừa đọc lại' if tk in checked else 'theo sổ, chưa đọc lại'}{', game báo thiếu' if tk in self.short_tickets else ''}): {format_amount(a)} -> {format_amount(b)} (tiêu {format_amount(max(0.0, a - b))}); hiệu quả: {self._eff_text(tk)}")
        if done:
            self.log("info", "  Đã nâng: " + "; ".join(f"{st.name} ×{st.presses}" for st in done))
        for tk in sorted(self.balances):
            rows = [st for st in self.rows.values() if st.ticket == tk and st.active and not st.dead and st.eff() is not None]
            cuts = [st.eff() for st in rows if st.presses > 1]
            if not cuts or tk in self.short_tickets:
                continue
            thr, spare = min(cuts), self.balances[tk] - self._reserve_of(tk)
            missed = [f"{st.name} ({st.eff():.3g}/vé)" for st in rows if st.eff() > 1.1 * thr and st.cost and st.cost <= spare and self._room(st) != 0]
            self.log("warn" if missed else "info", f"  Chia vé {_tk(tk)}: dừng quanh {thr:.3g}/vé; " + (f"CÒN SÓT: {', '.join(missed)}" if missed else "không sót hàng nào đủ vé mà hiệu quả cao hơn"))
        unknown = [st.name for st in self.rows.values() if st.active and st.gain is None]
        if unknown:
            self.log("warn", f"  Chưa đo được mức tăng (chưa được chia vé): {', '.join(unknown)}")
        groups: Dict[str, List[str]] = {}
        for k, why in self._skip_why.items():
            st = self.rows.get(k)
            if st is not None and not st.presses:
                groups.setdefault(why, []).append(st.name)
        for why, names in groups.items():
            self.log("info", f"  Không nâng {', '.join(names)}: {why}")
        if self.unfinished:
            left = ", ".join(f"{_tk(t)}={format_amount(v)}" for t, v in sorted(self.balances.items())) or "?"
            self.log("warn", f"*** Nâng cấp tối ưu CHƯA XONG: {self.unfinished}. Vé chưa dùng: {left}. Hãy chạy lại bước này. ***")

    def _log_plan(self, ps: int, rows: List[PlanRow], counts: Dict[str, int], cutoff: Dict[str, float], probes: set):
        self.log("info", f"--- LƯỢT {ps}: kế hoạch nâng ---")
        tickets = sorted({self.rows[r.key].ticket for r in rows})
        for tk in tickets:
            cnt = {k: n for k, n in counts.items() if self.rows[k].ticket == tk}
            line = (f"  Vé {_tk(tk)}: dư {format_amount(self.balances.get(tk))}, chừa lại {format_amount(self._reserve_of(tk))} ({self.reserve_pct:g}%) dự phòng sai số "
                    f"-> dùng được {format_amount(max(0.0, (self.balances.get(tk) or 0.0) - self._reserve_of(tk)))}; hiệu quả hiện tại: {self._eff_text(tk)}")
            if cnt:
                tot_cost = sum(self._model_of(self.rows[k]).sum(self.rows[k].cost, n) for k, n in cnt.items())
                tot_gain = sum(n * (self.rows[k].gain or 0.0) for k, n in cnt.items())
                line += (f"; kế hoạch: nâng {sum(cnt.values())} cấp ở {len(cnt)} hàng, tốn ~{format_amount(tot_cost)}, thu nhập tăng ~{format_amount(tot_gain)}"
                         f" (~{(tot_gain / tot_cost if tot_cost else 0):.3g}/vé), ngưỡng biên (hiệu quả thấp nhất vẫn nâng) = {cutoff.get(tk, 0):.3g}/vé")
            else:
                line += "; không nâng hàng nào đã đo"
                usable_ = max(0.0, (self.balances.get(tk) or 0.0) - self._reserve_of(tk))
                known_ = [self.rows[r.key] for r in rows if r.gain is not None and self.rows[r.key].ticket == tk]
                if probes:
                    line += " (đang ở vòng đo)" if not counts else ""
                elif tk not in self.balances:
                    line += " (lý do: chưa đọc chắc số dư)"
                elif known_ and min(x.cost for x in known_) > usable_:
                    line += f" (lý do: vé dùng được {format_amount(usable_)} < giá rẻ nhất {format_amount(min(x.cost for x in known_))})"
                elif known_:
                    line += f" (lý do: hiệu quả mọi hàng thấp hơn min_eff {self.min_eff:g}, hoặc kế hoạch ra 0 cấp)"
            self.log("info", line)
            for k, n in sorted(cnt.items(), key=lambda kv: -(self.rows[kv[0]].eff() or 0))[:14]:
                st = self.rows[k]
                m = self._model_of(st)
                last = (st.gain / (st.cost * m.factor(n - 1))) if (st.gain and st.cost) else None
                k10, k1 = self._split10(n)
                self.log("info", f"     {st.name}: nâng {n} cấp ({k10}×x10 + {k1}×1): giá {format_amount(st.cost)} -> {format_amount(m.after(st.cost, n))}, "
                                 f"tốn ~{format_amount(m.sum(st.cost, n))}, tăng ~{format_amount(n * (st.gain or 0.0))} "
                                 f"({format_amount(st.gain)}/cấp; hiệu quả {(st.eff() or 0):.3g} -> {'?' if last is None else f'{last:.3g}'}/vé, công thức giá: {m.describe()})")
            if len(cnt) > 14:
                self.log("info", f"     ... và {len(cnt) - 14} hàng nữa")
        if probes:
            self.log("info", "  Nâng thử 1 cấp để đo mức tăng (chưa biết): " + ", ".join(sorted((self.rows[k].name for k in probes), key=lambda n: (int(n[1:].split('-')[0]), n))))
        for st in self.rows.values():
            if st.dead:
                self._skip(st, self._skip_why.get(st.key) or "hàng đã bị bỏ trước đó (bấm không ăn / không đọc được mức tăng / mất cửa sổ)")
            elif st.active and st.cost is None:
                self._skip(st, "không đọc được giá")
        for k, st in self.rows.items():
            if st.active and st.affordable is False and not st.dead and not counts.get(k) and k not in self._skip_why:
                self._skip(st, f"thiếu vé cho giá {format_amount(st.cost)} (số dư {format_amount(self.balances.get(st.ticket))})")
        skipped = [st.name for st in self.rows.values() if st.active and st.affordable is False and not st.dead]
        if skipped:
            self.log("info", f"  Bỏ qua vì thiếu vé: {', '.join(sorted(skipped))}")

    def _do_pass(self, ps: int, pg: Page) -> Page:
        rows = self._plan_rows()
        known = [r for r in rows if r.gain is not None]
        usable = {tk: max(0.0, b - self._reserve_of(tk)) for tk, b in self.balances.items()}      # vé dùng được = số dư - phần chừa dự phòng
        if ps >= 3:                                              # vé lẻ < 0.5% lúc đầu: không đáng đi cả danh sách chỉ để nâng 1-2 cấp
            usable = {tk: (v if v >= 0.005 * self.start_balances.get(tk, 0.0) else 0.0) for tk, v in usable.items()}
        counts, cutoff = plan_upgrades(known, usable, 0.0, self.min_eff)
        probes = {r.key for r in rows if r.gain is None and r.can}
        self._probe_only_last = False
        if probes and self._probe_tries < 3:                       # VÒNG ĐO TRƯỚC: chưa biết mức tăng thì chỉ nâng thử, chưa nâng thật (hàng rẻ chưa đo có thể hiệu quả cao nhất)
            self._probe_tries += 1
            self._probe_only_last = True
            counts, cutoff = {}, {}
            self.log("info", f"--- LƯỢT {ps}: VÒNG ĐO (lần {self._probe_tries}/3): nâng thử 1 cấp {len(probes)} hàng chưa biết mức tăng, CHƯA nâng thật ---")
        self._log_plan(ps, rows, counts, cutoff, probes)
        self._small_pass = False
        if not probes and counts:
            cost_of = {k: self._model_of(self.rows[k]).sum(self.rows[k].cost, n) for k, n in counts.items()}
            used: Dict[str, float] = {}
            for k, v in cost_of.items():
                used[self.rows[k].ticket] = used.get(self.rows[k].ticket, 0.0) + v
            small = {t for t, v in used.items() if ps > 1 and v < MIN_PASS_SHARE * (self.start_balances.get(t) or 0.0)}
            dropped: Dict[str, float] = {}
            skip = [k for k in counts if self.rows[k].ticket in small]
            for k in sorted(cost_of, key=cost_of.get):
                st_ = self.rows[k]
                base = self.start_balances.get(st_.ticket) or 0.0
                e_ = st_.eff()
                if k in skip or cost_of[k] >= MIN_ROW_SHARE * base or e_ is None or e_ >= 1.1 * cutoff.get(st_.ticket, 0.0):
                    continue
                if dropped.get(st_.ticket, 0.0) + cost_of[k] <= 2 * MIN_ROW_SHARE * base:
                    dropped[st_.ticket] = dropped.get(st_.ticket, 0.0) + cost_of[k]
                    skip.append(k)
            if skip:
                self.log("info", f"  Bỏ {len(skip)} hàng lẻ (tốn ít, hiệu quả không hơn ngưỡng) cho nhanh: {', '.join(self.rows[k].name for k in skip)}")
                for k in skip:
                    counts.pop(k)
            if not counts:
                self._small_pass = True
                return pg
        plan_cost = {k: self._model_of(self.rows[k]).sum(self.rows[k].cost, n) for k, n in counts.items()}
        plan_gain = {k: n * (self.rows[k].gain or 0.0) for k, n in counts.items()}
        bal0 = dict(self.balances)
        self._pass_stat = {k: {"n": n, "done": 0, "spent": 0.0, "gain": 0.0} for k, n in counts.items()}
        work = {k: counts.get(k, 0) + (1 if k in probes else 0) for k in set(counts) | probes}
        work = {k: n for k, n in work.items() if n > 0 and not self.rows[k].dead}
        if not work:
            self.log("info", f"  Lượt {ps}: không còn hàng nào để nâng")
            return pg
        poss = sorted({self.rows[k].pos for k in work})
        lo, hi = poss[0], poss[-1]
        if self._dist(self.pos, lo) <= self._dist(self.pos, hi):
            first, last, step = lo, hi, 1
        else:
            first, last, step = hi, lo, -1
        self.log("info", f"  Lượt {ps}: đi từ ô {first} tới ô {last} ({len(work)} hàng cần nâng, tổng {sum(work.values())} lần)")
        pg = self._goto(pg, first)
        self._replan = False
        self._ticket_moved = getattr(self, "_ticket_moved", set())
        while True:
            self._check()
            pg = self._visit(pg, work, cutoff)
            if self._replan:
                self.log("info", f"  Lượt {ps}: dừng sớm, các hàng còn lại sẽ được lập kế hoạch lại ở lượt sau với số vé thật")
                break
            if self.pos == last:
                break
            want = self.pos + step
            npg = self._step_to(pg, step)
            if npg is None:
                raise _Stop(f"CHƯA XONG: không sang được ô {want} khi đang nâng (đã chờ và đọc lại nhiều lần)")
            pg = npg
        self._pass_replan = self._replan
        self._pass_report(ps, plan_cost, plan_gain, bal0)
        return pg

    def _pass_report(self, ps: int, plan_cost: Dict[str, float], plan_gain: Dict[str, float], bal0: Dict[str, float]):
        """Cuối mỗi lượt: ĐÃ NÂNG / DỰ TÍNH của từng hàng (số cấp, vé tốn, thu nhập tăng) và từng loại vé (còn lại bao nhiêu, chừa lại bao nhiêu)."""
        if not self._pass_stat:
            return
        self.log("info", f"--- LƯỢT {ps}: ĐÃ NÂNG / DỰ TÍNH ---")
        tot_n = tot_d = 0
        per_tk: Dict[str, List[float]] = {}
        for k in sorted(self._pass_stat, key=lambda k: (self.rows[k].pos, self.rows[k].idx)):
            st, ss = self.rows[k], self._pass_stat[k]
            flag = "" if ss["done"] >= ss["n"] else f"  <-- THIẾU {ss['n'] - ss['done']} cấp (lý do: {ss.get('why') or 'xem dòng log của hàng ở trên'})"
            self.log("info", f"  {st.name}: đã nâng {ss['done']} / dự tính {ss['n']} cấp | vé tốn {format_amount(ss['spent'])} / dự tính {format_amount(plan_cost.get(k))} | "
                             f"thu nhập tăng ~{format_amount(ss['gain'])} / dự tính ~{format_amount(plan_gain.get(k))}{flag}")
            tot_n += ss["done"]
            tot_d += ss["n"]
            a = per_tk.setdefault(st.ticket, [0.0, 0.0, 0.0, 0.0])
            a[0] += ss["spent"]
            a[1] += plan_cost.get(k, 0.0)
            a[2] += ss["gain"]
            a[3] += plan_gain.get(k, 0.0)
        for tk, a in sorted(per_tk.items()):
            self.log("info", f"  Vé {_tk(tk)}: tốn {format_amount(a[0])} / dự tính {format_amount(a[1])}; số dư {format_amount(bal0.get(tk))} -> {format_amount(self.balances.get(tk))}; "
                             f"chừa lại {format_amount(self._reserve_of(tk))} ({self.reserve_pct:g}% vé lúc bắt đầu) làm sai số; thu nhập tăng ~{format_amount(a[2])} / dự tính ~{format_amount(a[3])}")
        self.log("info", f"  Tổng lượt {ps}: đã nâng {tot_n} / dự tính {tot_d} cấp")
        self.plan_total += tot_d
        self.done_total += tot_n
        self._last_gap = tot_d - tot_n
        self._pass_stat = {}

    def _visit(self, pg: Page, work: Dict[str, int], cutoff: Dict[str, float]) -> Page:
        pg = self._sync(pg)                                      # bản 19: đúng ô rồi mới bấm
        here = [k for k, n in work.items() if n > 0 and k in self.rows and self.rows[k].pos == self.pos]
        if here:
            planned = {k: self.rows[k].ticket for k in here}
            self._absorb(pg, self.pos)                           # bản 24: kiểm số dư của trang vừa tới TRƯỚC khi dùng nó để tính số cấp
            moved = [k for k in here if planned[k] not in ("?", "") and self.rows[k].ticket != planned[k] and k not in self._ticket_moved]
            if moved:                                            # kế hoạch trừ nhầm túi vé -> hàng khác sẽ bị thiếu vé
                self._ticket_moved.update(moved)
                self._replan = True
                self.log("warn", f"  {self.rows[moved[0]].name}: loại vé thật ({_tk(self.rows[moved[0]].ticket)}) khác lúc lập kế hoạch ({_tk(planned[moved[0]])}) -> lập lại kế hoạch")
            seen = {f"{self.pos}#{r.idx}" for r in pg.rows}
            for k in here:
                if k not in seen:
                    self._skip(self.rows[k], "không đọc được hàng này trên trang")
                elif self.rows[k].dead:
                    self._skip(self.rows[k], self._skip_why.get(k) or "hàng đã bị bỏ trước đó")
        for r in list(pg.rows):
            k = f"{self.pos}#{r.idx}"
            st = self.rows.get(k)
            if st is None or st.dead:
                continue
            n = work.get(k, 0)
            if n <= 0:
                continue
            if self._replan:
                self._skip(st, "dừng lượt để lập kế hoạch lại với số vé thật")
                break
            cut = cutoff.get(st.ticket)
            for i in range(3):                                   # không đọc được giá -> đọc lại tối đa 3 lần rồi mới bỏ
                cur = pg.row(st.idx)
                if cur is None or not cur.active or cur.cost is not None:
                    break
                self._sleep(0.5 + 0.4 * i)
                re_ = self.ui.page()
                if re_ is not None and re_.ok and _same_item(re_.key, pg.key):
                    pg = re_
            if st.gain is None:
                pg = self._press_row(pg, st, 1, None)           # lần đầu của hàng: nâng 1 cấp + đọc mức tăng (cố định cho hàng này, chỉ đo 1 lần)
                if n > 1 and st.gain is not None and not st.dead:
                    pg = self._press_batch(pg, st, n - 1, 0, cut)
            else:
                pg = self._press_batch(pg, st, n, 0, cut)               # đã biết mức tăng: bấm liên tiếp (x10 nếu nhiều), KHÔNG đọc banner
        return pg

    def _settle_linear(self, pg: Page, st: RowState, m: CostModel, c0: float, b0: Optional[float], n: int) -> Page:
        """Nhà tắm: sau khi bấm liên tiếp, banner đè viên thuốc số dư (đọc ra None) và giá có thể chưa cập nhật. Chờ khung đứng yên đọc lại (tối đa 4 lần)
        tới khi CÓ số dư + giá và 2 số khớp nhau (số vé tốn ~ tổng giá k cấp, k suy từ giá)."""
        if n <= 0 or pg is None or not pg.ok:
            return pg
        for i in range(4):
            self._sanitize_balance(pg, m.sum(c0, n) * 1.2 + 300.0)
            r = pg.row(st.idx)
            c1, b1 = (r.cost if r is not None else None), pg.balance
            if c1 is not None and b1 is None and m.levels_for(c0, c1, n) == n:
                return pg                                        # giá đã đủ n cấp, số dư bị banner che -> dùng số dự tính, khỏi chờ
            if c1 is not None and b1 is not None:
                k = m.levels_for(c0, c1, n)
                sp = (b0 - b1) if b0 is not None else None
                if sp is None or abs(m.sum(c0, k) - sp) <= max(40.0, 0.03 * max(sp, 0.0)):
                    return pg
            if i < 3:
                re_ = self.ui.page()
                if re_ is not None and re_.ok:
                    pg = re_
        return pg

    @staticmethod
    def _linear_outcome(m: CostModel, c0: float, b0: Optional[float], c1: Optional[float], b1: Optional[float], n: int):
        """Nhà tắm: (số cấp thực đã nâng, giá sau, số dư sau, ước tính?) từ giá + số dư đọc được. Vé tốn là số liệu chắc nhất (giá có thể chưa cập nhật);
        không có số dư thì dùng giá; thiếu cái nào thì ước theo công thức (không giữ số cũ)."""
        k_p = m.levels_for(c0, c1, n) if (c1 is not None and c1 > c0 - 1.0) else None
        k_b = None
        sp = (b0 - b1) if (b0 is not None and b1 is not None) else None
        if sp is not None and sp > 0:
            k_b = min(range(0, n + 1), key=lambda k: abs(m.sum(c0, k) - sp))
        done = k_b if k_b is not None else (k_p if k_p is not None else 0)
        est = False
        c_exp = m.after(c0, done)
        if c1 is None or abs(c1 - c_exp) > max(15.0, 0.02 * c_exp):
            c1, est = c_exp, True                              # giá đọc chưa cập nhật / vô lý -> dùng giá theo công thức
        if b1 is None and b0 is not None:
            b1, est = b0 - m.sum(c0, done), True               # không đọc được số dư -> ước, KHÔNG giữ số dư cũ
        return done, c1, b1, est, k_p, k_b

    def _n_by_cut(self, m: CostModel, c: Optional[float], gain: Optional[float], cut: Optional[float], n: int) -> int:
        """Số cấp liên tiếp (<= n) mà hiệu quả từng cấp = tăng / giá cấp đó vẫn >= ngưỡng biên `cut` (dùng khi công thức giá vừa đổi nên kế hoạch cũ không còn đúng)."""
        if not cut or cut <= 0 or not gain or not c or c <= 0 or n <= 0:
            return n
        k = 0
        while k < n and gain / (c * m.factor(k)) >= cut * 0.98:
            k += 1
        return k

    def _recover_page(self, st: RowState) -> Optional[Page]:
        """Bản 20: sau khi bấm liên tiếp trang đọc không ra (banner/hoạt ảnh đè) -> chờ rồi đọc lại tối đa 4 lần (chờ 0.6s, 1s, 1.4s, 1.8s).
        Log cũ: 34 lần 'mất cửa sổ sau khi nâng' đều làm mất cả phần còn lại của kế hoạch (vd 'đã nâng 0 / dự tính 23 cấp') dù các cấp đã được bấm."""
        sl = getattr(self.ui, "sleep", None) or time.sleep
        for i in range(4):
            sl(0.6 + 0.4 * i)
            try:
                p = self.ui.page()
            except _Stop:
                raise
            except Exception:
                p = None
            if p is not None and p.ok and p.row(st.idx) is not None:
                self.log("info", f"  {st.name}: đọc lại được trang sau {i + 1} lần chờ (hiệu ứng sau khi nâng) -> tiếp tục, không bỏ hàng")
                return p
        return None

    def _settle_duyen(self, pg: Page, st: RowState, old: Optional[Page] = None) -> Page:
        """Duyên Phận: sau khi bấm liên tiếp, giá/xu có thể chưa cập nhật. Đọc lại tới khi 2 lần liền cho cùng (giá hàng này, số dư), tối đa 3 lần."""
        if pg is None or not pg.ok:
            return pg
        for _ in range(3):
            re_ = self.ui.page()
            if re_ is None or not re_.ok:
                break
            _keep_old_costs(old, re_, st.idx)
            if old is not None and _page_implausible(old, re_, st.idx):       # bản 20: số dư TĂNG / giá TỤT so với trước khi nâng = đọc sai -> không nhận, đọc lại
                continue
            a, b = pg.row(st.idx), re_.row(st.idx)
            same = a is not None and b is not None and a.cost == b.cost and pg.balance == re_.balance
            pg = re_
            if same:
                break
        return pg

    def _linear_untrusted(self, st: RowState, c: Optional[float]) -> bool:
        """Nhà tắm: giá hiện tại KHÔNG khớp công thức mặc định (giá < 500, hoặc suy ra số cấp <= 0, vd giá 40 ở hàng trên 'cấp ~-20') và hàng chưa đo được bước giá thật."""
        if not self._is_nhatam() or st.d or not c or c <= 0:
            return False
        i_ = min(max(st.idx, 0), 1)
        return c < 500.0 or (c - NHATAM_BASE[i_]) / NHATAM_STEP[i_] <= 0.0

    def _press_batch(self, pg: Page, st: RowState, n: int, depth: int = 0, cut: Optional[float] = None) -> Page:
        """Nâng n cấp 1 hàng đã biết mức tăng: bấm liên tiếp (tích x10 khi n >= x10_min), không đọc banner, rồi đọc lại giá + số dư MỘT lần để kiểm tra."""
        r = pg.row(st.idx)
        if n <= 0:
            return pg
        if st.ticket in self.short_tickets:
            self._skip(st, "loại vé này game đã báo thiếu")
            return pg
        if r is None or not r.active or r.cost is None:
            self._skip(st, "không thấy hàng trên trang" if r is None else ("nút không còn là 'Tăng cấp'" if not r.active else "không đọc được giá"))
            return pg
        bal = pg.balance if pg.balance is not None else self.balances.get(st.ticket)
        m = self._model_of(st, r.cost)
        if m.kind == "duyen":
            lv_ = m.level()
            if lv_ is not None and abs(lv_ - round(lv_)) > 0.3 and not getattr(st, "lv_warned", False):
                st.lv_warned = True                                           # giá đọc ra không ứng với cấp nguyên nào -> nghi đọc sai giá hoặc công thức lệch ở cấp này
                self.log("warn", f"  {st.name}: giá {format_amount(r.cost)} suy ra cấp {lv_:.2f} (lệch số nguyên > 0.3) -> nghi đọc sai giá hoặc công thức giá lệch ở dải cấp này")
        if bal is not None:
            n = m.within(r.cost, bal - self._reserve_of(st.ticket), n)       # không bấm quá số vé còn lại SAU KHI chừa dự phòng
            if n <= 0:
                self._skip(st, f"vé còn {format_amount(bal)} trừ phần chừa {format_amount(self._reserve_of(st.ticket))} không đủ giá {format_amount(r.cost)}")
        n0 = n
        n = self._n_by_cut(m, r.cost, st.gain, cut, n)                       # bản 16: không bấm cấp nào hiệu quả thấp hơn ngưỡng biên của lượt
        if n < n0:
            self.log("info", f"  {st.name}: chỉ nâng {n}/{n0} cấp - cấp kế hiệu quả {st.gain / (r.cost * m.factor(n)):.3g}/vé < ngưỡng biên {cut:.3g}/vé")
        if n <= 0:
            if n0 > 0:
                self._skip(st, f"hiệu quả cấp kế thấp hơn ngưỡng biên {cut:.3g}/vé")
            return pg
        if n > 1 and not getattr(st, "d_probed", False) and self._linear_untrusted(st, r.cost):
            st.d_probed = True                                                # bản 16 (Price Threshold Guard): không ngoại suy công thức x10 cho giá thấp bất thường
            self.log("warn", f"  {st.name}: giá {format_amount(r.cost)} không khớp công thức mặc định (giá gốc {NHATAM_BASE[min(max(st.idx, 0), 1)]:g} + {NHATAM_STEP[min(max(st.idx, 0), 1)]:g}/cấp) -> nâng 1 cấp đo bước giá thật rồi tính lại, không tin kế hoạch {n} cấp")
            pg1 = self._press_batch(pg, st, 1, depth, cut)
            if st.dead or pg1 is None or not pg1.ok or self._replan:
                return pg1
            return self._press_batch(pg1, st, n - 1, depth, cut)
        k10, k1 = self._split10(n)
        plan_cost0 = m.sum(r.cost, n)                                         # vé dự tính tốn (để so với vé tốn thật)
        c0, b0 = r.cost, bal
        many = getattr(self.ui, "press_many", None)
        guard = None
        self._spent_tk.add(st.ticket)
        if hasattr(self.ui, "shortage"):
            self.ui.shortage = False
        if many is not None:
            if k10 > 0 and getattr(self.ui, "supports_guard", False):
                guard = _X10Guard(self, st, m, c0, bal, n, k10, k1, self.x10_tol, cut)       # kiểm giá x10 thật trước khi bấm
                new_pg = many(pg, st.idx, k10, k1, guard)
            else:
                new_pg = many(pg, st.idx, k10, k1)
        else:                                                                # giao diện cũ: bấm lẻ từng cấp
            new_pg = pg
            for _ in range(n):
                new_pg, _g = self.ui.press(new_pg, st.idx)
                if new_pg is None:
                    break
        if getattr(self.ui, "x10_dirty", False):
            raise _Stop("không chắc đã bỏ tích 'Nâng cấp x10' - hãy kiểm tra/bỏ tích bằng tay rồi chạy lại")
        if new_pg is None or not new_pg.ok:
            new_pg = self._recover_page(st)                                   # bản 20: hiệu ứng sau khi nâng làm trang đọc hỏng tạm thời -> chờ đọc lại, KHÔNG bỏ hàng ngay
        if new_pg is None or not new_pg.ok:
            st.dead = True
            self.log("warn", f"Nâng cấp tối ưu: mất cửa sổ sau khi nâng {st.name}")
            self._skip(st, "mất cửa sổ sau khi nâng")
            if b0 is not None:
                self.balances[st.ticket] = max(0.0, b0 - m.sum(c0, n))
            return pg
        if self._take_shortage(st):
            return self._settle_shortage(new_pg, st, m, c0, b0, n)
        n_hit = 10 * guard.j + guard.k1_done if guard is not None else n       # số cấp đã bấm thật
        m_hit = self._model_of(st, c0) if guard is not None else m
        _keep_old_costs(pg, new_pg, st.idx)
        if n_hit > 0 and b0 is not None and m_hit.kind not in ("linear", "duyen"):
            rr, spend_ = new_pg.row(st.idx), m_hit.sum(c0, n_hit)
            if (rr is not None and rr.cost is not None and rr.cost > c0 * 1.0005 and abs(rr.cost / m_hit.after(c0, n_hit) - 1.0) <= 0.008
                    and not self._bal_match(new_pg.balance, b0 - spend_, min(5.0 * spend_, 8.0 * (b0 - spend_)))  # ghi đè khi lệch > 15% vé vừa tiêu hoặc > 24% số còn lại
                    ) or (rr is not None and rr.cost is not None and rr.cost > c0 * 1.0005 and abs(rr.cost / m_hit.after(c0, n_hit) - 1.0) <= 0.008
                          and new_pg.balance is not None and new_pg.balance >= b0 and not self._bal_match(b0 - spend_, b0)):
                self.log("info", f"  {st.name}: số dư đọc {format_amount(new_pg.balance)} lệch sổ vé -> lấy số tính {format_amount(b0 - spend_)} (giá sau nâng đúng công thức)")
                new_pg.balance = b0 - spend_
        if n_hit > 0 and _page_implausible(pg, new_pg):
            # bản 24: số dư giảm ĐÚNG dự tính (hoặc giá hàng vừa bấm tăng đúng công thức) là bằng chứng đã nâng -> không vứt cả lần nâng
            rr, b1_ = new_pg.row(st.idx), new_pg.balance
            exp_ = m_hit.sum(c0, n_hit)
            bal_ok = b0 is not None and b1_ is not None and b1_ < b0 and abs((b0 - b1_) - exp_) <= max(0.05 * exp_, 100.0)
            price_ok = rr is not None and rr.cost is not None and rr.cost > c0 * 1.0005 and abs(rr.cost / m_hit.after(c0, n_hit) - 1.0) <= 0.02
            if (bal_ok or price_ok) and (pg.ticket == new_pg.ticket or _is_fallback_ticket(pg.ticket) or _is_fallback_ticket(new_pg.ticket) or "?" in (pg.ticket, new_pg.ticket)):
                if rr is not None and (rr.cost is None or rr.cost < c0 * 0.98):
                    rr.cost = m_hit.after(c0, n_hit)
                if not bal_ok and b1_ is not None and b0 is not None and b1_ > b0:
                    b0, new_pg.balance = None, None                  # mốc trước khi bấm sai: không tính vé tốn từ nó
                self.log("info", f"  {st.name}: trang sau khi nâng có số lạ nhưng {'số dư giảm đúng dự tính' if bal_ok else 'giá tăng đúng công thức'} -> vẫn tính là đã nâng")
                pg = Page(ok=True, scale=pg.scale, top=pg.top, key=pg.key, ticket=new_pg.ticket, layout=pg.layout, rows=[])
        if _page_implausible(pg, new_pg):                                     # hiệu ứng làm đọc sai (vé đổi / giá tụt / số dư tăng): chờ đứng yên đọc lại
            re_pg, confirmed = None, False
            exp_ = m_hit.sum(c0, n_hit)
            for i_ in range(3):
                self._sleep(0.5 + 0.3 * i_)
                re_pg = self.ui.page()
                if re_pg is None or not re_pg.ok:
                    continue
                if not _page_implausible(pg, re_pg):
                    confirmed = True
                    break
                rr_, b_ = re_pg.row(st.idx), re_pg.balance
                # giá đọc hỏng (rớt đơn vị) nhưng số dư giảm ĐÚNG dự tính = đã nâng -> lấy giá theo công thức
                if rr_ is not None and b0 is not None and b_ is not None and b_ < b0 and abs((b0 - b_) - exp_) <= max(0.05 * exp_, 100.0):
                    if rr_.cost is None or rr_.cost < c0 * 0.98:
                        rr_.cost = m_hit.after(c0, n_hit)
                        rr_.affordable = b_ >= rr_.cost
                        self.log("info", f"  {st.name}: số dư giảm đúng dự tính, giá đọc hỏng -> tính là đã nâng, giá theo công thức ~{format_amount(rr_.cost)}")
                    confirmed = True
                    break
            if confirmed:
                new_pg = re_pg
            else:
                self.log("warn", f"  {st.name}: đọc lại sau khi nâng vẫn vô lý (vé {_tk(new_pg.ticket)}, giá {format_amount(new_pg.row(st.idx).cost if new_pg.row(st.idx) else None)}, "
                                 f"số dư {format_amount(new_pg.balance)}) -> KHÔNG ghi nhận, đọc lại trang rồi tính lại")
                clean = re_pg if (re_pg is not None and re_pg.ok) else None
                self._skip(st, "đọc sau khi bấm vẫn vô lý nên không ghi nhận (có thể đã tốn vé)")
                if clean is not None:
                    self._absorb(clean, st.pos, m_hit.sum(c0, n_hit))
                    nr_ = clean.row(st.idx)
                    if nr_ is not None:
                        st.active = nr_.active
                        if nr_.cost is not None and nr_.cost >= c0 * 0.98:
                            st.cost, st.affordable = nr_.cost, nr_.affordable
                        else:                                   # không biết giá thật -> bỏ hàng, KHÔNG lập kế hoạch từ giá rác
                            st.dead = True
                return clean if clean is not None else pg
        n_plan = n
        if guard is not None:
            n = 10 * guard.j + guard.k1_done                                  # số cấp THỰC SỰ đã bấm (guard có thể đã tính lại / dừng giữa chừng)
            k10, k1 = guard.j, guard.k1_done
            m = self._model_of(st, c0)                                        # công thức có thể vừa được đo lại
        if m.kind == "linear" and n > 0:
            new_pg = self._settle_linear(new_pg, st, m, c0, b0, n)
        if m.kind == "duyen" and n > 0:
            new_pg = self._settle_duyen(new_pg, st, pg)
            if _page_implausible(pg, new_pg, st.idx):                         # vẫn vô lý sau 3 lần đọc: số dư = số dư cũ - vé tốn theo công thức
                est_b = (b0 - m.sum(c0, n)) if b0 is not None else None
                self.log("warn", f"  {st.name}: số dư/giá đọc sau khi nâng vẫn vô lý -> dùng số dư ước tính {format_amount(est_b)}")
                new_pg.balance = est_b
        nr = new_pg.row(st.idx)
        c1 = nr.cost if nr is not None else None
        c1_raw = c1                                                           # giá ĐỌC thật (`_linear_outcome` có thể thay bằng giá theo công thức)
        b1 = new_pg.balance
        if b0 is not None and b1 is not None and n > 0 and b1 <= b0 * 1.005 + 50 and not _spend_visible(m.sum(c0, n), b0):
            b1 = new_pg.balance = None                                        # bản 25: mức trừ quá nhỏ so với số hiển thị (47.54tr) -> kiểm bằng giá trên nút
        spent = (b0 - b1) if (b0 is not None and b1 is not None) else None
        if m.kind != "linear" and n > 0 and spent is not None and c1 is not None:
            exp_sp = m.sum(c0, n)
            exp_c1 = m.after(c0, n)
            tol_p = 0.03 if c1 < 1e6 else 0.05
            price_ok = abs(c1 / exp_c1 - 1.0) <= tol_p
            if not price_ok and c1 > c0 and c0 > 0:                          # công thức chưa chắc (ruộng/nghệ sĩ chưa đo): lấy vé tính từ giá TRƯỚC/SAU thật (nội suy nhân đều) làm chuẩn
                exp_sp = self._cost_sum(c0, (c1 / c0) ** (1.0 / n), n)
                price_ok = True
            if exp_sp > 0 and spent > 1.3 * exp_sp + 100.0 + (0.0 if price_ok else 0.01 * b0):
                # Bản 20: giá sau nâng KHỚP công thức nhưng số dư tụt nhiều hơn hẳn số vé tính ra -> số dư bị ĐỌC SAI (log 29/11: 882.2k đọc thành 382.2k, ~790k đọc thành 97.6k),
                # không phải vé tốn thật. Trước đây bot tin số sai, tưởng hết vé và bỏ phí vé còn thừa. Đọc lại tối đa 3 lần; không được thì dùng số dư ước tính.
                fixed = None
                sl = getattr(self.ui, "sleep", None) or time.sleep
                for _i in range(3):
                    sl(0.4)
                    p_ = self.ui.page()
                    if p_ is not None and p_.ok and p_.balance is not None and 0 <= b0 - p_.balance <= 1.3 * exp_sp + 100.0:
                        fixed = p_.balance
                        break
                how = "đọc lại" if fixed is not None else "ước tính theo công thức"
                if fixed is None:
                    fixed = b0 - exp_sp
                self.log("warn", f"  {st.name}: số dư sau khi nâng đọc {format_amount(b1)} (tốn {format_amount(spent)}) nhưng {'giá sau nâng khớp công thức và ' if price_ok else ''}vé tính ra chỉ ~{format_amount(exp_sp)} -> coi là đọc sai, dùng số dư {format_amount(fixed)} ({how})")
                new_pg.balance = fixed
                b1 = fixed
                spent = b0 - b1
        lin = None
        if m.kind == "linear" and n > 0:
            lin = self._linear_outcome(m, c0, b0, c1, b1, n)
            if lin[3] or (lin[4] is not None and lin[5] is not None and lin[4] != lin[5]):
                self.log("warn", f"  {st.name}: đọc sau khi nâng chưa khớp (giá {format_amount(c1)}, số dư {format_amount(b1)}) -> theo vé tốn/công thức: đã nâng {lin[0]}/{n}, "
                                 f"giá {format_amount(lin[1])}, số dư ~{format_amount(lin[2])}")
            _d, c1, b1 = lin[0], lin[1], lin[2]
            i_ = min(max(st.idx, 0), 1)
            sp_ = (b0 - new_pg.balance) if (b0 is not None and new_pg.balance is not None) else None
            if n == 1 and c1_raw and c0 >= NHATAM_BASE[i_] and c1_raw - c0 > 2.5 * NHATAM_STEP[i_] + 40 and not (sp_ and abs(sp_ - c0) <= 0.05 * c0):
                self.log("warn", f"  {st.name}: sau 1 cấp giá {format_amount(c0)} -> {format_amount(c1_raw)} (+{c1_raw - c0:g}) trái bước giá -> giá trước đọc sai, lấy {format_amount(c1_raw)}")
                real_ = c1_raw - NHATAM_STEP[i_]
                c1, b1 = c1_raw, (new_pg.balance if new_pg.balance is not None else (None if b0 is None else b0 - real_))
                lin = (1, c1, b1) + tuple(lin[3:])
            elif n == 1 and sp_ is not None and c0 < NHATAM_BASE[i_] <= sp_ and sp_ >= 3.0 * c0:       # giá < giá gốc = đọc rớt chữ số
                done, c1, b1 = 1, sp_ + NHATAM_STEP[i_], new_pg.balance
                lin = (1, c1, b1) + tuple(lin[3:])
                self.log("warn", f"  {st.name}: giá đọc {format_amount(c0)} sai (vé tốn thật {format_amount(sp_)}) -> giá kế ~{format_amount(c1)}")
            spent = (b0 - b1) if (b0 is not None and b1 is not None) else None
            if b1 is not None:
                self.balances[st.ticket] = b1
        if guard is not None and n <= 0:                                      # chưa bấm gì (tính lại ra 0 cấp / dừng ngay): cập nhật giá rồi tính lại
            self._absorb(new_pg, st.pos)
            if nr is not None:
                st.cost, st.active, st.affordable = nr.cost, nr.active, nr.affordable
            self._skip(st, "giá x10 thật vượt vé dùng được / không kiểm được giá x10")
            changed = nr is not None and nr.cost is not None and abs(nr.cost / c0 - 1.0) > 1e-3
            if (guard.refit or (guard.stopped and changed)) and depth < 3:      # giá y nguyên, công thức y nguyên -> thử lại chỉ tốn thời gian
                return self._press_batch(new_pg, st, n_plan, depth + 1, cut)
            return new_pg
        done, g_new = n, None
        if c1 and c0 and c1 > c0 and m.kind == "linear":
            # Nhà tắm: đã nâng đủ n cấp khi giá mới ~ giá + d*n (hàng trên làm tròn chục: sai <= 5 vé) và vé tốn ~ n*giá + d*n(n-1)/2
            if abs(c1 - m.after(c0, n)) <= max(10.0, 0.03 * c1) and (spent is None or (spent > 0 and abs(m.sum(c0, n) / spent - 1.0) < 0.06)):
                g_new = (c1 / c0) ** (1.0 / n)                               # chỉ để đánh dấu 'đủ n cấp' (không ghi vào st.growth)
        elif c1 and c0 and c1 > c0 and m.kind == "duyen":
            exp_c = m.after(c0, n)
            tol_c = 0.006 if c1 < 1e6 else 0.015                           # giá >= 1tr chỉ hiện 3 chữ số
            spent_ok = spent is None or (spent > 0 and abs(m.sum(c0, n) / spent - 1.0) < 0.06)
            if spent_ok and abs(c1 / exp_c - 1.0) <= tol_c:
                g_new = (c1 / c0) ** (1.0 / n)                               # giá + vé tốn khớp công thức -> đã nâng đủ n cấp
            elif spent_ok and spent is not None and n >= 3 and c1 < 1e6:
                dd = max(-0.005, min(0.005, math.log(c1 / exp_c) / n))       # vé tốn khớp nhưng giá lệch công thức: đo lại hệ số tăng giá của hàng này
                st.dk = float(st.dk or 0.0) + dd
                g_new = (c1 / c0) ** (1.0 / n)
                self.log("info", f"  {st.name}: giá sau {n} cấp {format_amount(c1)} lệch công thức {format_amount(exp_c)} ({c1 / exp_c - 1:+.2%}) -> hiệu chỉnh hệ số giá {dd:+.5f}/cấp")
        elif c1 and c0 and c1 > c0:
            gg = (c1 / c0) ** (1.0 / n)
            if 1.0005 <= gg <= 1.5 and (spent is None or (spent > 0 and abs(self._cost_sum(c0, gg, n) / spent - 1.0) < 0.06)):
                g_new = gg                                                   # giá + vé tốn khớp nhau -> đã nâng đủ n cấp, và biết hệ số giá chính xác hơn
        if g_new is None:                                                    # không khớp: chỉ nâng được 1 phần (thiếu vé / bấm hụt) hoặc không ăn
            if spent is not None and spent > 0:
                done = m.within(c0, spent * 1.02, n)
            elif c1 is not None and c1 != c0:
                done = max(1, m.levels_for(c0, c1, n)) if c1 > c0 else 1
            else:
                done = 0
        if lin is not None:
            done = lin[0]
        if (self._is_nhatam() and n == 1 and done == 1 and not st.d and c0 and c1_raw and (_step_ok(st.idx, c1_raw - c0) or (c0 < 500.0 and spent is not None and abs(spent - c0) <= max(10.0, 0.05 * c0))) and c1_raw - c0 >= 30.0
                and (spent is None or abs(spent - c0) <= max(40.0, 0.05 * c0))):      # đúng 1 cấp (vé tốn ~ giá cũ): bước giá thật = giá mới - giá cũ
            st.d = float(c1_raw - c0)
            self.log("info", f"  {st.name}: đo bước giá thật sau 1 cấp: {format_amount(c0)} -> {format_amount(c1_raw)} => +{st.d:g} vé/cấp (mặc định +{NHATAM_STEP[min(max(st.idx, 0), 1)]:g}) -> dùng số đo")
        if g_new is not None and n >= 5 and n >= st.growth_L and m.kind not in ("linear", "duyen"):
            st.growth, st.growth_precise, st.growth_L = g_new, True, n
        if n == 1 and done == 1:
            self._learn_single(st, c0, c1, spent is not None and spent > 0)
        else:
            self._learn_batch(st, c0, c1, n, g_new is not None)
        self._absorb(new_pg, st.pos, m.sum(c0, n))
        if new_pg.balance is None and lin is None and b0 is not None and done > 0:
            self.balances[st.ticket] = max(0.0, b0 - m.sum(c0, done))        # không đọc được số dư -> trừ theo công thức để mốc theo dõi không cũ
        if nr is not None:
            st.cost, st.active, st.affordable = nr.cost, nr.active, nr.affordable
        if lin is not None:                                                   # Nhà tắm: giá/số dư theo kết quả đã đối chiếu (đọc có thể chưa cập nhật)
            st.cost = c1
            if b1 is not None:
                self.balances[st.ticket] = b1
                st.affordable = b1 >= (c1 or 0.0)
        inc = done * st.gain if st.gain else 0.0
        st.presses += done
        self.presses += done
        st.gain_sum += inc
        self.gain_total += inc
        ps_ = self._pass_stat.get(st.key)
        if ps_ is not None:
            ps_["done"] += done
            ps_["spent"] += spent if (spent and spent > 0) else 0.0
            ps_["gain"] += inc
        if done == 0:
            self._skip(st, "đã bấm nhưng giá và số dư không đổi")
            st.batch_fail += 1
            self._no_effect += 1
            if st.batch_fail >= 2:
                st.dead = True
        else:
            st.batch_fail = self._no_effect = 0
        self._csv(st, "x10" if k10 else "batch", done, c0, c1, b0, b1, st.gain)
        self._save_state()
        if spent is not None and spent > 0 and plan_cost0 > 0 and spent > 1.10 * plan_cost0 and spent - plan_cost0 > 100.0:
            self._replan = True                                               # bản 16 (Dynamic Budget Rebalance): vé tốn vượt dự tính > 10% -> kế hoạch các hàng còn lại sai
            self.log("warn", f"  {st.name}: vé tốn thật {format_amount(spent)} vượt dự tính {format_amount(plan_cost0)} (+{spent / plan_cost0 - 1:.0%} > 10%) -> huỷ phần còn lại của lượt, lập kế hoạch lại với số vé thật")
        if done == 0 and self._is_nhatam() and self._no_effect >= 2:
            raise _Stop("bấm 2 lô liền mà giá và số dư không đổi - nhiều khả năng ĐÃ HẾT VÉ (số dư đang theo dõi bị đọc sai) hoặc nút không nhận bấm")
        e = st.eff()
        self.log("info", f"  {st.name}: nâng {done}/{n} cấp ({k10}×x10 + {k1}×1) | giá {format_amount(c0)} -> {format_amount(c1)} | "
                         f"vé {_tk(st.ticket)} {format_amount(b0)} -> {format_amount(b1)} (tốn {format_amount(spent)}) | "
                         f"thu nhập tăng ~{format_amount(inc)} ({format_amount(st.gain)}/cấp, cố định) | hiệu quả lần kế {'?' if e is None else f'{e:.3g}'}/vé"
                         + ("" if done == n else f" | CHỈ NÂNG ĐƯỢC {done}/{n}" + (" -> bỏ hàng" if st.dead else "")))
        if guard is not None and guard.stopped and n_plan - done > 0 and depth < 3 and not st.dead:
            return self._press_batch(new_pg, st, n_plan - done, depth + 1, cut)           # x10 bị dừng giữa chừng: tính lại phần còn lại với giá thật
        if self._is_nhatam() and lin is not None and 0 < done < n and lin[4] == done and depth < 2 and not st.dead and not self._replan:
            self.log("info", f"  {st.name}: bấm hụt {n - done} cấp (giá trên nút xác nhận) -> bấm bù ngay")
            return self._press_batch(new_pg, st, n - done, depth + 1, cut)
        return new_pg

    def _settle_shortage(self, pg: Page, st: RowState, m: CostModel, c0: float, b0: Optional[float], n: int) -> Page:
        """Bản 25: lô bấm bị dừng vì thiếu vé: số cấp đã ăn suy từ giá trên nút, số dư lấy số vừa đọc."""
        nr = pg.row(st.idx)
        c1 = nr.cost if nr is not None and nr.cost else c0
        done = m.levels_for(c0, c1, n) if c1 > c0 * 1.0005 else 0
        if pg.balance is not None and (b0 is None or pg.balance <= b0 * 1.005 + 50):
            self.balances[st.ticket] = pg.balance
        elif b0 is not None:
            self.balances[st.ticket] = max(0.0, b0 - m.sum(c0, done))
        st.cost = c1
        inc = done * (st.gain or 0.0)
        st.presses += done
        self.presses += done
        st.gain_sum += inc
        self.gain_total += inc
        ps_ = self._pass_stat.get(st.key)
        if ps_ is not None:
            ps_["done"] += done
            ps_["spent"] += m.sum(c0, done) if done else 0.0
            ps_["gain"] += inc
        self._skip(st, f"thiếu vé (đã nâng {done}/{n})")
        self._save_state()
        return pg

    def _press_blind(self, pg: Page, st: RowState) -> Page:
        """Không đọc được GIÁ: vẫn bấm 1 cấp (bấm lại nếu chưa đọc được mức tăng), giá suy từ số vé bị trừ."""
        for attempt in range(1 + max(0, self.gain_retry)):
            self._check()
            old_bal = pg.balance if pg.balance is not None else self.balances.get(st.ticket)
            if old_bal is None:
                re_ = self.ui.page()
                if re_ is not None and re_.ok and _same_item(re_.key, pg.key):
                    old_bal = re_.balance
            if old_bal is not None and old_bal <= self._reserve_of(st.ticket):
                self._skip(st, "không đọc được giá và không còn số dư để bấm thử")
                return pg
            new_pg, gain = self.ui.press(pg, st.idx)
            new_pg = self._reread_unchanged(new_pg, st.idx, None if new_pg is None or new_pg.row(st.idx) is None else new_pg.row(st.idx).cost, old_bal)
            if new_pg is None or not new_pg.ok:
                st.dead = True
                self._skip(st, "mất cửa sổ sau khi bấm")
                return pg
            nr = new_pg.row(st.idx)
            price = nr.cost if nr is not None else None
            b1 = new_pg.balance
            spent = old_bal - b1 if (old_bal is not None and b1 is not None and 0 < old_bal - b1 <= 0.3 * old_bal) else None
            if gain is None and spent is None:
                self._skip(st, "không đọc được giá; bấm thử không thấy vé trừ hay mức tăng")
                return new_pg
            if spent is None and price and old_bal is not None:
                spent = price
                new_pg.balance = max(0.0, old_bal - spent)
            self.presses += 1
            st.presses += 1
            if price is None and spent:                      # giá cấp kế ~ vé vừa trừ + bước giá
                price = spent + (NHATAM_STEP[min(max(st.idx, 0), 1)] if self._is_nhatam() else 0.0)
            self._absorb(new_pg, st.pos, spent or 0.0)
            st.cost = price
            if spent:
                self.balances[st.ticket] = max(0.0, old_bal - spent)
            pg = new_pg
            if gain is not None:
                st.gain = gain
                st.gain_sum += gain
                self.gain_total += gain
            self.log("info", f"  {st.name}: không đọc được giá -> bấm 1 cấp để đọc | vé trừ {format_amount(spent)} | giá lần kế ~{format_amount(price)} | tăng {format_amount(gain)}")
            self._csv(st, "probe", 1, spent, price, old_bal, self.balances.get(st.ticket), gain)
            self._save_state()
            if gain is not None:
                break
        return pg

    def _press_row(self, pg: Page, st: RowState, n: int, cut: Optional[float]) -> Page:
        done_n = 0
        if st.ticket in self.short_tickets:
            self._skip(st, "loại vé này game đã báo thiếu")
            return pg
        retries_left, limit, it = self.gain_retry, n, 0
        suspect = None                                                  # bản 17: mức tăng nghi sai đang chờ đo lại
        while it < limit:
            it += 1
            self._check()
            r = pg.row(st.idx)
            if r is not None and r.active and r.cost is None and r.affordable is not False and st.gain is None and not done_n:
                return self._press_blind(pg, st)
            if r is None or not r.active or r.cost is None or r.affordable is False:
                if not done_n:
                    self._skip(st, "không thấy hàng trên trang" if r is None else ("nút không còn là 'Tăng cấp'" if not r.active else
                                   ("không đọc được giá" if r.cost is None else f"thiếu vé cho giá {format_amount(r.cost)}")))
                break
            bal = pg.balance if pg.balance is not None else self.balances.get(st.ticket)
            if bal is not None and r.cost > bal - (0.0 if st.gain is None else self._reserve_of(st.ticket)):      # nâng thử (giá đã biết đúng) được dùng cả phần chừa dự phòng
                if not done_n:
                    self._skip(st, f"vé còn {format_amount(bal)} không đủ giá {format_amount(r.cost)} (sau phần chừa)")
                break
            old_cost, old_bal = r.cost, bal
            self.ui.gain_extra = 0.1 * min(3, limit - n)      # mỗi lần thử lại chụp banner trễ thêm 0.1s
            self._spent_tk.add(st.ticket)
            if hasattr(self.ui, "shortage"):
                self.ui.shortage = False
            new_pg, gain = self.ui.press(pg, st.idx)
            self.ui.gain_extra = 0.0
            if self._take_shortage(st):
                self._skip(st, "thiếu vé (game hiện 'Cách Nhận')")
                if new_pg is not None and new_pg.ok:
                    if new_pg.balance is not None and (old_bal is None or new_pg.balance <= old_bal):
                        self.balances[st.ticket] = new_pg.balance
                    pg = new_pg
                break
            new_pg = self._reread_unchanged(new_pg, st.idx, old_cost, old_bal)
            if gain is not None and new_pg is not None and new_pg.ok and old_bal is not None and old_cost:
                nr_ = new_pg.row(st.idx)
                if (nr_ is None or nr_.cost is None or nr_.cost == old_cost) and (new_pg.balance is None or new_pg.balance >= old_bal):
                    new_pg.balance = max(0.0, old_bal - old_cost)     # có banner tăng thu nhập = đã nâng -> trừ sổ vé
            if self._is_nhatam() and new_pg is not None and new_pg.ok:
                self.balances.setdefault(NHATAM_TICKET, old_bal) if old_bal is not None else None
                self._sanitize_balance(new_pg, max(3.0 * (old_cost or 0.0), (old_cost or 0.0) + 1600.0))        # 1 cấp: giá đọc có thể rớt chữ số (470 thay vì 1470)
            if self._is_nhatam() and new_pg is not None and new_pg.ok and old_bal is not None and new_pg.balance is not None:
                sp_ = old_bal - new_pg.balance                           # Nhà tắm: giá đọc rớt chữ số đầu (470 thay vì 1470) -> lấy theo vé tốn thật
                if sp_ > 0 and old_cost and _spend_visible(old_cost, old_bal) and abs(sp_ - old_cost) > max(25.0, 0.1 * sp_):
                    self.log("warn", f"  {st.name}: giá đọc {format_amount(old_cost)} nhưng vé tốn thật {format_amount(sp_)} -> đọc sai chữ số, lấy theo vé tốn")
                    old_cost = sp_
            if new_pg is None or not new_pg.ok:
                st.dead = True
                self.log("warn", f"Nâng cấp tối ưu: mất cửa sổ sau khi bấm {st.name}")
                self._skip(st, "mất cửa sổ sau khi bấm")
                break
            nr = new_pg.row(st.idx)
            done = gain is not None or (nr is not None and nr.cost is not None and nr.cost != old_cost) or \
                   (new_pg.balance is not None and old_bal is not None and new_pg.balance < old_bal)
            if not done:
                self._maybe_spent[st.ticket] = old_cost
                st.gain_fail += 1
                self._skip(st, "bấm không ăn (giá và số dư không đổi)")
                if st.gain_fail >= 2:
                    st.dead = True
                    self.log("warn", f"Nâng cấp tối ưu: bấm {st.name} 2 lần không ăn -> bỏ hàng này")
                break
            if self._is_nhatam() and new_pg.balance is None and old_bal is not None and old_cost:
                self.balances[st.ticket] = max(0.0, old_bal - old_cost)          # số dư đọc bị bỏ/không đọc được -> ước = số dư trước - giá vừa nâng
            self.presses += 1
            st.presses += 1
            done_n += 1
            if nr is not None and nr.cost and old_cost and nr.cost > 5.0 * old_cost and not self._is_nhatam():
                sp_ = (old_bal - new_pg.balance) if (old_bal is not None and new_pg.balance is not None) else None
                real = sp_ if (sp_ is not None and 0.7 * nr.cost <= sp_ <= 1.05 * nr.cost) else nr.cost
                self.log("warn", f"  {st.name}: giá đọc {format_amount(old_cost)} sai (giá sau 1 cấp là {format_amount(nr.cost)}) -> giá thật ~{format_amount(real)} theo sổ vé")
                old_cost = real
                if old_bal is not None and not self._bal_match(new_pg.balance, old_bal - real, real):
                    new_pg.balance = old_bal - real
            if nr is not None and nr.cost is None and old_cost:          # bản 25: MỌI màn (Ruộng Ô4-trên giá '?' sau nâng thử bị bỏ)
                nr.cost = self._model_of(st, old_cost).after(old_cost, 1)
                self.log("info", f"  {st.name}: không đọc được giá sau nâng -> tính theo công thức ~{format_amount(nr.cost)}")
            if nr is not None and nr.cost and old_cost and nr.cost < old_cost / 10.0 and old_bal is not None and new_pg.balance is not None \
                    and 0.7 * nr.cost <= old_bal - new_pg.balance <= 1.05 * nr.cost:
                self.log("warn", f"  {st.name}: giá đọc trước {format_amount(old_cost)} sai (mất dấu chấm), vé tốn thật {format_amount(old_bal - new_pg.balance)} -> tin giá sau {format_amount(nr.cost)}")
                old_cost = old_bal - new_pg.balance
            if nr is not None and nr.cost is not None and old_cost and nr.cost < old_cost and not self._is_duyen():
                fixed_ = self._model_of(st, old_cost).after(old_cost, 1)
                self.log("warn", f"  {st.name}: giá sau nâng đọc {format_amount(nr.cost)} thấp hơn giá trước {format_amount(old_cost)} (giá chỉ tăng) -> dùng ~{format_amount(fixed_)}")
                nr.cost = fixed_
            if nr is not None and nr.cost is not None and old_cost:
                g = nr.cost / old_cost
                bal_dropped = new_pg.balance is not None and old_bal is not None and new_pg.balance < old_bal
                self._learn_single(st, old_cost, nr.cost, bal_dropped)
                if 1.0 <= g <= 2.0 and st.growth_L < 5 and not self._is_nhatam() and not self._is_duyen() and not (g < 1.0005 and self._is_artist(st)):    # bậc thang: giá y nguyên KHÔNG phải hệ số 1.0
                    st.growth, st.growth_precise, st.growth_L = g, old_cost < 1e6, 1     # 1 cấp ở giá >= 1tr (3 chữ số) chưa chính xác
            suspect_now = False
            if gain is not None and suspect is None and old_cost and self._gain_outlier(st, gain, old_cost):
                suspect, suspect_now = gain, True
                limit += 1
                self.log("warn", f"  {st.name}: mức tăng {format_amount(gain)} (hiệu quả {gain / old_cost:.3g}/vé) cao bất thường so với các hàng khác -> chưa nhận, nâng thêm 1 cấp để đo lại")
            elif gain is not None and suspect is not None:
                if abs(gain - suspect) > 0.03 * max(gain, suspect):
                    self.log("warn", f"  {st.name}: đo lại ra {format_amount(gain)} khác lần trước {format_amount(suspect)} -> lấy lần đo sau (chụp trễ hơn), trừ khi nó cũng cao bất thường")
                    if self._gain_outlier(st, gain, old_cost):
                        gain = min(gain, suspect)
                suspect = None
            if suspect_now:
                pass
            elif gain is not None:
                st.gain, st.gain_fail = gain, 0
                st.gain_sum += gain
                self.gain_total += gain
            elif st.gain is None and retries_left > 0:                  # chưa có mức tăng nào mà lần này đọc hỏng: nâng thêm 1 cấp rồi đọc lại (tối đa gain_retry lần)
                st.gain_fail += 1
                retries_left -= 1
                limit += 1
                self.log("warn", f"  {st.name}: không đọc được mức tăng -> nâng thêm 1 cấp và đọc lại (còn {retries_left} lần thử lại)")
            else:
                st.gain_fail += 1
                if st.gain_fail >= self.gain_fail_limit and st.gain is None:      # đã có mức tăng cũ (đo/lưu trước đó) thì chịu được vài lần đọc hỏng
                    st.dead = True
                    self.log("warn", f"Nâng cấp tối ưu: không đọc được mức tăng của {st.name} {st.gain_fail} lần -> bỏ (xem bots/debug/upgrade/gain_fail_*.png)")
            self._absorb(new_pg, st.pos, old_cost or 0.0)
            if new_pg.balance is None and old_bal is not None and old_cost and not self._is_nhatam():
                self.balances[st.ticket] = max(0.0, old_bal - old_cost)
            pg = new_pg
            nr = pg.row(st.idx)
            if nr is not None:
                st.cost, st.active, st.affordable = nr.cost, nr.active, nr.affordable
            this_eff = (gain / old_cost) if (gain is not None and old_cost) else None
            self.log("info", f"  {st.name}: nâng {done_n}/{n} (tổng {st.presses} lần) | giá {format_amount(old_cost)} -> {format_amount(st.cost)} | "
                             f"tăng {format_amount(gain)} | hiệu quả lần này {'?' if this_eff is None else f'{this_eff:.3g}'}/vé, lần kế "
                             f"{'?' if st.eff() is None else f'{st.eff():.3g}'}/vé | vé {_tk(st.ticket)} còn {format_amount(self.balances.get(st.ticket))} | "
                             f"{self._eff_text(st.ticket)}")
            self._csv(st, "probe", 1, old_cost, st.cost, old_bal, self.balances.get(st.ticket), gain)
            self._save_state()
            if st.dead:
                break
            if cut is not None and st.eff() is not None and st.eff() < cut * 0.999:
                self.log("info", f"  {st.name}: hiệu quả lần kế {st.eff():.3g}/vé đã tụt dưới ngưỡng biên {cut:.3g}/vé -> nhường hàng khác")
                break                           # hiệu quả đo được đã tụt dưới ngưỡng cân bằng -> nhường hàng khác
        return pg


# ----------------------------------------------------------------------------
# 6) UI thật qua ADB
# ----------------------------------------------------------------------------
class AdbUI:
    def __init__(self, adb, log=None, sleep=time.sleep, settle_wait=0.2, gain_wait=4.0, arrow_dx=None, arrow_dy=None,
                 debug=False, scale=None, gain_poll=0.3, nav_gap=0.15, burst=4, press_gap=0.2, skills=2, gain_delay=GAIN_DELAY):
        self.adb = adb
        self.log = log or (lambda level, msg: print(f"[{level}] {msg}"))
        self.sleep = sleep
        self.settle_wait, self.gain_wait = float(settle_wait), float(gain_wait)      # gain_wait / gain_poll: GIỮ để file cấu hình cũ không lỗi, bản 21 không còn dùng (chụp 1 lần)
        self.gain_extra = 0.0
        self.gain_delay = max(0.0, float(gain_delay))  # bản 21: từ lúc bấm 'Tăng cấp' xong đến lúc chụp ảnh đọc mức tăng (giây) - người dùng căn chỉnh
        self.gain_poll = max(0.15, float(gain_poll))   # chu kỳ chụp khi chờ số '+tăng' ngừng chạy lên
        self.nav_gap = max(0.05, float(nav_gap))       # khoảng cách giữa 2 lần bấm mũi tên khi bấm liên tục (người dùng xác nhận 0.1-0.2s là được)
        self.burst = max(1, int(burst))                # số lần bấm liên tục giữa 2 lần kiểm tra 'còn mũi tên không'
        self.press_gap = max(0.05, float(press_gap))   # khoảng cách giữa 2 lần bấm 'Tăng cấp' khi bấm LIÊN TIẾP không đọc mức tăng (`press_many`)
        self._layout: Optional[Layout] = None          # kiểu màn hình đã nhận (chốt sau trang đọc được đầu tiên)
        self.skills = max(1, int(skills))              # số biểu tượng kỹ năng (ô 1, 2...) dùng ở kiểu có chọn kỹ năng (Nuôi dưỡng Nghệ Sĩ)
        self.x10_ok = True                             # còn dùng được ô 'Nâng cấp x10' (tự tắt nếu bật không được)
        self.x10_fails = 0                             # số lần chỉnh ô x10 hỏng (>= 3 thì thôi không dùng x10)
        self.shortage = False                          # bản 25: vừa phải đóng cửa sổ 'Cách Nhận'
        self.open_taps: list = []                      # bản 25: field bước `open_taps` [[x, y], ...] (khung 720x1280)
        self.x10_dirty = False                         # nghi ô x10 đang BẬT mà không bỏ tích được -> bot phải dừng
        self.arrow_r = (float(arrow_dx) if arrow_dx is not None else ARROW_R[0], float(arrow_dy) if arrow_dy is not None else ARROW_R[1])
        self.debug, self.scale = bool(debug), scale
        self._shots = 0
        self._dbg_dir = os.path.join(debug_path("upgrade"), _dev_tag(adb))   # ảnh debug theo từng giả lập (chạy nhiều giả lập cùng lúc không lẫn ảnh)
        _TPL_HOOK["log"], _TPL_HOOK["save"], _TPL_HOOK["debug"] = self.log, self._save, bool(debug)          # cảnh báo icon vé không khớp mẫu + lưu ảnh icon
        self._plateau_t = 0.0                       # thời điểm lần đọc mức tăng gần nhất (banner còn hiện ~1-2s sau đó)
        self._last_gain: Optional[float] = None     # mức tăng đọc được ở lần nâng trước (để biết dòng đầu cửa sổ đã cập nhật chưa)
        self._auto_scale: Optional[float] = None   # tỉ lệ giao diện đo từ 2 nút ở lần đọc đầu thành công (scale không đặt tay) - giữ cố định cho các lần sau

    def _frame(self):
        for _ in range(3):
            fr = self.adb.screencap_fast()
            if fr is not None:
                return fr
            self.sleep(0.3)
        return None

    def _save(self, frame, name):
        if not debug_images_enabled():          # ô tick Dashboard 'bot chụp ảnh' tắt -> không lưu ảnh debug
            return
        try:
            os.makedirs(self._dbg_dir, exist_ok=True)
            self._shots += 1
            if self._shots > 200:
                return
            cv2.imencode(".png", frame)[1].tofile(os.path.join(self._dbg_dir, f"{name}.png"))
        except Exception:
            pass

    @staticmethod
    def _still(a, b) -> bool:
        """2 khung chụp liên tiếp gần như giống nhau (hết hoạt ảnh/chuyển mục)?"""
        if a is None or b is None or a.shape != b.shape:
            return False
        sa = cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (96, 160), interpolation=cv2.INTER_AREA).astype(np.int16)
        sb = cv2.resize(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), (96, 160), interpolation=cv2.INTER_AREA).astype(np.int16)
        return float(np.abs(sa - sb).mean()) < 1.5

    def page(self) -> Optional[Page]:
        """Đọc trang. Nhà tắm: trong 3s sau lần bấm, banner đè viên thuốc số dư -> bỏ số dư (không đứng chờ)."""
        npg = self._fix_prices(self._page_raw())
        if npg is not None and npg.ok and npg.layout is not None and npg.layout.id == "nhatam" and any(r.active and r.cost is None for r in npg.rows):
            fr = None
            for _try in range(3):                                   # bản 25: thử lại tối đa 3 lần
                if not any(r.active and r.cost is None for r in npg.rows):
                    break
                self.sleep(0.6 + 0.3 * _try)
                fr = self._frame()
                if fr is None:
                    break
                again = self._fix_prices(read_page(fr, thorough=True))
                if again.ok:
                    got = {r.idx: r for r in again.rows}
                    for r in npg.rows:
                        if r.cost is None and r.idx in got and got[r.idx].cost is not None:
                            r.cost, r.affordable = got[r.idx].cost, got[r.idx].affordable
            if fr is not None and any(r.active and r.cost is None for r in npg.rows):
                self._save(fr, f"price_fail_{int(time.time() * 1000) % 10 ** 9}")
        if npg is not None and npg.ok and npg.layout is not None and npg.layout.id != "nhatam" and any(r.active and r.cost is None for r in npg.rows):
            seen = self.__dict__.setdefault("_pf_saved", set())
            if npg.key not in seen and len(seen) < 10:                  # bản 26: mỗi ô 1 ảnh, tối đa 10
                seen.add(npg.key)
                fr_ = self._frame()
                if fr_ is not None:
                    self._save(fr_, f"price_fail_{int(time.time() * 1000) % 10 ** 9}")
        return self._no_pill_balance(npg) if time.time() - self._plateau_t < 3.0 else npg

    def _fix_prices(self, pg: Optional[Page]) -> Optional[Page]:
        if pg is not None and pg.ok and getattr(pg, "layout", None) is not None and pg.layout.id == "nhatam":
            for r in pg.rows:
                if r.cost is not None and r.cost < NHATAM_BASE[min(r.idx, 1)] - 5:     # vd 1.57k đọc thành 170
                    r.cost = r.affordable = None
                elif r.cost is not None and r.idx == 1 and NHATAM_BASE[1] <= r.cost < 10000:
                    near = NHATAM_BASE[1] + NHATAM_STEP[1] * round((r.cost - NHATAM_BASE[1]) / NHATAM_STEP[1])
                    if 0 < abs(r.cost - near) <= 1.0:                      # bản 26: nhầm chữ số cuối 0 -> 1 (3160 đọc thành 3161)
                        r.cost = near
        return pg

    def _page_raw(self) -> Optional[Page]:
        """Chờ khung ĐỨNG YÊN (2 lần chụp giống nhau) rồi đọc 1 lần."""
        prev = None
        fr = None
        for _ in range(6):
            fr = self._frame()
            if fr is None:
                return None
            if self._still(prev, fr):
                break
            prev = fr
            self.sleep(self.settle_wait)
        pg = self._read(fr)
        if not pg.ok:
            fr2 = self._rescue_page(fr)                              # bản 21e: cửa sổ phụ 'Cách Nhận' / kỹ năng đang chọn bị khoá -> đưa về trang đọc được
            if fr2 is not None:
                fr = fr2
                pg = self._read(fr)
        if self.debug or not pg.ok:
            self._save(fr, f"page_{'ok' if pg.ok else 'unclear'}_{int(time.time() * 1000) % 10 ** 9}")
        if pg.ok and pg.layout is not None and pg.layout.slots:
            pg = self._merge_slots(pg)                              # kiểu có chọn kỹ năng: bấm lần lượt từng biểu tượng để đọc đủ ô 1, 2...
        return pg

    def _close_popup(self, fr):
        """Bản 25: cửa sổ phụ 'Cách Nhận' đang che (tối nền VÀ không còn thấy nút 'Tăng cấp') -> đóng bằng X, ghi `shortage`. Trả (khung mới, có đóng không)."""
        closed = False
        for _ in range(2):
            if fr is None or not _popup_open(fr) or detect_layout(fr) is not None:
                break
            H, W = fr.shape[:2]
            self.log("info", "Nâng cấp tối ưu: có cửa sổ phụ che trang (vd 'Cách Nhận': thiếu vé) -> đóng bằng dấu X")
            self._save(fr, f"popup_{int(time.time() * 1000) % 10 ** 9}")
            self.adb.tap_px(663 * W / REF_W, 252 * H / 1280.0)
            self.sleep(0.7)
            fr = self._frame()
            closed = True
        if closed:
            self.shortage = True
        return fr, closed

    def open_window(self) -> Optional[Page]:
        """Bản 25: không thấy cửa sổ chi tiết -> đóng cửa sổ che; vẫn không thấy và bước có `open_taps` thì bấm lần lượt các điểm đó; đọc lại."""
        fr, _ = self._close_popup(self._frame())
        if fr is not None and detect_layout(fr) is None and self.open_taps:
            H, W = fr.shape[:2]
            for x, y in self.open_taps:
                self.log("info", f"Nâng cấp tối ưu: chưa ở cửa sổ chi tiết -> bấm ({x}, {y}) để mở")
                self.adb.tap_px(x * W / REF_W, y * H / 1280.0)
                self.sleep(1.2)
        self.sleep(0.8)
        return self.page()

    def _rescue_page(self, fr):
        """Bản 21e: trang không đọc được -> thử 2 việc rồi chụp lại (trả khung mới, hoặc None nếu không làm gì):
        (1) cửa sổ phụ tối đè lên (vd 'Cách Nhận' hiện khi bấm Tăng cấp lúc thiếu xu): bấm dấu X của cửa sổ phụ (cùng vị trí X sổ tay nhưng chỉ đóng cửa sổ trên cùng) - tối đa 2 lần;
        (2) Nuôi dưỡng Nghệ Sĩ: kỹ năng đang chọn của nghệ sĩ này là kỹ năng BỊ KHOÁ (không có nút Tăng cấp; game nhớ kỹ năng chọn lần trước, vd biểu tượng 2 hoặc 4) -> chọn lại biểu tượng 1 (rồi 2 nếu vẫn không đọc được)."""
        cur, done = self._close_popup(fr)
        if cur is None:
            return None
        lay = self._layout
        if lay is not None and lay.slots and not _popup_open(cur):
            H, W = cur.shape[:2]
            k = W / REF_W
            top = (lay.expect[0][0] * k, lay.expect[0][1] * k)
            if max(_slot_glow(cur, top, k, lay)) >= 0.25 and not self._read(cur).ok:      # thấy sổ tay + biểu tượng đang chọn nhưng không có giá/nút
                for idx in range(min(2, len(lay.slots))):
                    sx, sy = lay.slots[idx]
                    self.adb.tap_px(top[0] + sx * k, top[1] + sy * k)
                    self.sleep(0.4)
                    nf = self._frame()
                    if nf is None:
                        break
                    cur, done = nf, True
                    if self._read(cur).ok:
                        self.log("info", f"Nâng cấp tối ưu: kỹ năng đang chọn bị khoá/không nâng được -> chọn lại biểu tượng {idx + 1}")
                        break
        return cur if done else None

    # ---- kiểu có chọn kỹ năng (Nuôi dưỡng Nghệ Sĩ): mỗi biểu tượng = 1 'hàng'; chỉ hiện giá/nút của biểu tượng đang chọn
    def _n_slots(self, lay: Layout) -> int:
        return min(len(lay.slots), self.skills)

    def _select_slot(self, pg: Page, idx: int) -> bool:
        """Chọn biểu tượng kỹ năng idx (bấm nếu chưa chọn) và kiểm tra vòng sáng đã chuyển sang nó."""
        lay = pg.layout
        if lay is None or not lay.slots or idx >= len(lay.slots):
            return True
        s, n = pg.scale, self._n_slots(lay)
        for attempt in range(2):
            fr = self._frame()
            if fr is None:
                return False
            if _selected_slot(fr, pg.top, s, lay, n) == idx:
                return True
            sx, sy = lay.slots[idx]
            self.adb.tap_px(pg.top[0] + sx * s, pg.top[1] + sy * s)
            self.sleep(0.35)
        fr = self._frame()
        return fr is not None and _selected_slot(fr, pg.top, s, lay, n) == idx

    def _merge_slots(self, pg: Page) -> Page:
        """Đọc đủ các hàng (kỹ năng) của trang: hàng đang chọn đã có; bấm chọn từng biểu tượng còn lại rồi đọc. Cuối cùng chọn lại biểu tượng 1."""
        lay = pg.layout
        rows = {r.idx: r for r in pg.rows}
        for idx in range(self._n_slots(lay)):
            if idx in rows:
                continue
            if not self._select_slot(pg, idx):
                continue                                            # biểu tượng bị khoá / không chọn được -> không có hàng này
            self.sleep(0.15)
            fr = self._frame()
            if fr is None:
                continue
            p = self._read(fr)
            if p.ok and p.rows and p.rows[0].idx == idx:
                rows[idx] = p.rows[0]
        self._select_slot(pg, 0)
        pg.rows = [rows[i] for i in sorted(rows)]
        for r in pg.rows:                                           # cùng 1 số dư -> đủ vé khi số dư >= giá
            if pg.balance is not None and r.cost is not None:
                r.affordable = pg.balance >= r.cost
        return pg

    def _carry_rows(self, old: Page, new: Page) -> Page:
        """Sau khi bấm: trang mới chỉ có hàng đang chọn -> ghép lại các hàng khác của trang cũ (giá không đổi), cập nhật 'đủ vé' theo số dư mới."""
        if old is None or new is None or old.layout is None or not old.layout.slots:
            return new
        have = {r.idx for r in new.rows}
        for r in old.rows:
            if r.idx not in have:
                new.rows.append(r)
        new.rows.sort(key=lambda r: r.idx)
        for r in new.rows:
            if new.balance is not None and r.cost is not None:
                r.affordable = new.balance >= r.cost
        return new

    def _read(self, fr) -> Page:
        """read_page với tỉ lệ: đặt tay (`scale`) > tỉ lệ đã đo ổn định > tự đo từ nút. Chỉ chốt tỉ lệ khi thấy đủ 2 hàng nút."""
        sc = self.scale or self._auto_scale
        pg = read_page(fr, sc, layout=self._layout)
        if pg.rows and any(r.active and r.cost is None for r in pg.rows):
            pg2 = read_page(fr, sc or pg.scale, thorough=True, layout=pg.layout)      # nút bấm được mà không đọc được giá -> đọc kỹ hơn 1 lần
            if pg2.ok:
                pg = pg2
        if pg.ok and self._layout is None:
            self._layout = pg.layout                                # chốt kiểu màn hình cho cả lần chạy
            self.log("info", f"Nâng cấp tối ưu: nhận diện kiểu màn hình '{pg.layout.label}' ({pg.layout.id})")
        if not sc and pg.ok and len(pg.rows) >= 2 and pg.layout.auto_scale:
            self._auto_scale = pg.scale
        if (self.debug or any(r.active and r.cost is None for r in pg.rows)) and _NUM_DBG:
            self._dump_num_crops()
        return pg

    def _dump_num_crops(self):
        """debug=True: ghi `num_crops.jpg` (ghi đè) = các vùng số (pill, cost0, cost1) đưa vào OCR của lần đọc trang gần nhất; nhãn 'icon' = đã tìm thấy icon vé và cắt sau nó, 'box' = dùng hộp cố định."""
        if not debug_images_enabled():
            return
        try:
            tiles = []
            for tag, (im, found) in sorted(_NUM_DBG.items()):
                big = cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
                cv2.putText(big, f"{tag}:{'icon' if found else 'box'}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
                tiles.append(big)
            if tiles:
                w = max(t.shape[1] for t in tiles)
                tiles = [cv2.copyMakeBorder(t, 0, 4, 0, w - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
                os.makedirs(self._dbg_dir, exist_ok=True)
                cv2.imencode(".jpg", np.vstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(os.path.join(self._dbg_dir, "num_crops.jpg"))
        except Exception:
            pass

    def _banner(self, fr, pg: Page):
        """Hộp (tuyệt đối) của dòng '<tổng> +<tăng>' nếu banner 'Tăng Thu Nhập' đang hiện, không thì None. Kiểu Ruộng Đồng: so với nút (đã chuẩn); kiểu khác / không thấy: tìm bằng màu."""
        lay = pg.layout or LAYOUT_A
        if lay.banner_box is not None and _banner_visible(fr, pg.top, pg.scale):
            x1, y1, x2, y2 = GAIN_BOX
            return (int(pg.top[0] + x1 * pg.scale), int(pg.top[1] + y1 * pg.scale), int(pg.top[0] + x2 * pg.scale), int(pg.top[1] + y2 * pg.scale))
        return _banner_fixed(fr) or _find_banner(fr)

    def _ocr_gain(self, fr, gb) -> Optional[float]:
        """Đọc '+tăng' từ 1 khung hình (gb = hộp dòng '<tổng> +<tăng>'): nhanh (<=4 lần thử, ~0.2s) trước, không ra mới đọc kỹ (~0.9s)."""
        crop = _crop_abs(fr, gb)
        for seg in _gain_segments(crop):                         # bản 15: thử cách tách mới (R-B) rồi cách cũ; mỗi cách đọc nhanh rồi đọc kỹ
            a = read_amount(seg, True, False)
            if a.value is None:
                a = read_amount(seg, True, True)
            if a.value is not None:
                return a.value
        return None

    def _save_gain_shot(self, fr, gb, gain, failed=False):
        """Ảnh dùng để đọc '+tăng' của lần bấm gần nhất -> `gain_last.jpg` (ghi đè, khung đỏ = vùng đọc, chữ = số đọc được) để người dùng xem ảnh chụp rơi đúng lúc nào và chỉnh `gain_delay`.
        Đọc hỏng thì lưu thêm bản gốc `gain_fail_*.png`."""
        if not debug_images_enabled():
            return
        try:
            os.makedirs(self._dbg_dir, exist_ok=True)
            img = fr.copy()
            if gb is not None:
                cv2.rectangle(img, (int(gb[0]), int(gb[1])), (int(gb[2]), int(gb[3])), (0, 0, 255), 2)
            cv2.putText(img, f"delay={self.gain_delay:g}s gain={'?' if gain is None else format_amount(gain)}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
            cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(os.path.join(self._dbg_dir, "gain_last.jpg"))
        except Exception:
            pass
        if failed:
            self._save(fr, f"gain_fail_{int(time.time() * 1000) % 10 ** 9}")

    @staticmethod
    def _no_pill_balance(npg):
        """Bản 22 (Nhà tắm): banner 'Tăng Thu Nhập' + số '+90.13k' bay đè viên thuốc số dư ngay sau khi bấm -> số dư đọc từ ảnh SAU khi bấm không đáng tin.
        Bỏ số dư đó (None): bot dùng số dư đọc TRƯỚC khi bấm (trang chưa có banner) trừ giá vừa nâng; số dư thật được đọc lại ở trang sạch kế tiếp (ô khác / `_settle_linear` chờ khung đứng yên)."""
        if npg is not None and getattr(npg, "layout", None) is not None and npg.layout.id == "nhatam":
            npg.balance = None
        return npg

    def press(self, pg: Page, idx: int):
        npg, gain = self._press_impl(pg, idx)
        return self._no_pill_balance(npg), gain

    def press_many(self, pg: Page, idx: int, k10: int = 0, k1: int = 0, guard=None) -> Optional[Page]:
        return self._no_pill_balance(self._press_many_impl(pg, idx, k10, k1, guard))

    def _press_impl(self, pg: Page, idx: int):
        """Bấm 'Tăng cấp' hàng idx; đọc mức tăng ở banner 'Tăng Thu Nhập'; trả (trang mới, mức tăng | None).
        BẢN 21: CHỤP ĐÚNG 1 LẦN. Bấm xong chờ `gain_delay` giây (field của bước, mặc định GAIN_DELAY) rồi chụp 1 ảnh; mức tăng đọc từ chính ảnh đó và trang (giá/số dư/nút)
        cũng đọc từ ảnh đó (banner chỉ đè tiêu đề, không che giá/nút). Không chụp lặp, không chờ số đứng yên (bản 5-20 chụp liên tục + so chữ ký banner dễ chụp phải số đang chạy).
        Không đọc được -> trả mức tăng None (bot xử lý theo `gain_retry`) + log gợi ý chỉnh `gain_delay`; ảnh cuối cùng luôn ở `gain_last.jpg` trong thư mục debug để căn chỉnh."""
        r = pg.row(idx)
        if pg.layout is not None and pg.layout.slots:
            self._select_slot(pg, idx)                               # kiểu có chọn kỹ năng: chọn đúng biểu tượng trước khi bấm
        self.adb.tap_px(r.x + r.w / 2, r.y + r.h / 2)
        t0 = time.time()
        self.sleep(self.gain_delay + self.gain_extra)
        fr = self._frame()                                           # ẢNH DUY NHẤT của lần bấm này
        if fr is None:
            return None, None
        t_shot = time.time() - t0
        fr, short = self._close_popup(fr)
        if fr is None:
            return None, None
        if short:
            npg = self._read(fr)
            return (self._carry_rows(pg, npg) if npg.ok else npg), None
        gb = self._banner(fr, pg)
        gain = self._ocr_gain(fr, gb) if gb is not None else None
        self._save_gain_shot(fr, gb, gain, failed=gain is None)
        if gain is None:
            self.log("warn", "Nâng cấp tối ưu: không đọc được mức tăng (ảnh chụp sau " + f"{t_shot:.2f}s kể từ lúc bấm xong) - " + (
                "THẤY banner nhưng OCR không ra số" if gb is not None else "KHÔNG thấy banner 'Tăng Thu Nhập' trong ảnh")
                     + f". Xem {os.path.join(self._dbg_dir, 'gain_last.jpg')}: banner chưa hiện / đã tắt / số còn đang chạy thì chỉnh `gain_delay` (hiện {self.gain_delay:g}s)")
        self._plateau_t = time.time()
        npg = self._read(fr)                                         # banner không che giá/nút -> đọc luôn trang từ ảnh này
        if npg.ok:
            return self._carry_rows(pg, npg), gain
        # ảnh đó không đọc được trang (hiếm: hoạt ảnh che nút): chờ hết hoạt ảnh rồi đọc trang (KHÔNG đọc lại mức tăng)
        prev = fr
        for _ in range(10):
            self.sleep(0.2)
            fr2 = self._frame()
            if fr2 is None:
                break
            ok = self._still(prev, fr2)
            prev = fr2
            if ok:
                break
        return self._carry_rows(pg, self._read(prev)), gain

    # ---- bấm liên tiếp (không đọc mức tăng) + ô 'Nâng cấp x10'
    def _tap_x10(self, r, s, lay=None):
        lay = lay or self._layout or LAYOUT_A
        self.adb.tap_px(r.x + lay.x10_tap[0] * s, r.y + lay.x10_tap[1] * s)

    def _x10_fail(self, fr, why):
        self.x10_fails += 1
        if self.x10_fails >= 3:
            self.x10_ok = False
        self.log("warn", f"Nâng cấp tối ưu: không chỉnh được ô 'Nâng cấp x10' ({why})" + (" -> bấm lẻ từng cấp, không dùng x10 nữa" if not self.x10_ok else " -> lượt này bấm lẻ từng cấp"))
        if fr is not None:
            self._save(fr, f"x10_fail_{int(time.time() * 1000) % 10 ** 9}")

    def _x10_state(self, pg: Page, r):
        fr, _ = self._close_popup(self._frame())                # bản 25: ảnh mẫu vẫn khớp ✓ = 0.86 XUYÊN QUA cửa sổ 'Cách Nhận' mà bấm không ăn
        if fr is None:
            return None, None
        return _x10_checked(fr, (r.x, r.y, r.w, r.h), pg.scale, pg.layout or LAYOUT_A), fr

    def _x10_set(self, pg: Page, r, want: bool) -> bool:
        """Đưa ô x10 của hàng r về trạng thái `want` (True = tích). Nhìn trạng thái thật (dấu ✓), bấm, rồi CHỜ tới ~1.5s cho hiệu ứng hiện; chưa đổi thì thử lại
        (lần 3 bấm vào chữ 'x10' bên cạnh). Không phụ thuộc ô đang tích sẵn hay chưa (game nhớ trạng thái tích)."""
        lay = pg.layout or LAYOUT_A
        s = pg.scale
        label = ((lay.x10_box[0] + lay.x10_box[2]) / 2.0, (lay.x10_box[1] + lay.x10_box[3]) / 2.0)
        spots = [lay.x10_tap, lay.x10_tap, label]
        for dx, dy in spots:
            st, fr = self._x10_state(pg, r)
            if st is want:
                return True
            if st is None:                                          # đang chạy hiệu ứng: đợi thêm rồi xem lại, chưa bấm
                self.sleep(0.4)
                st, fr = self._x10_state(pg, r)
                if st is want:
                    return True
                if st is None:
                    continue
            self.adb.tap_px(r.x + dx * s, r.y + dy * s)
            for _ in range(6):
                self.sleep(0.25)
                st, fr = self._x10_state(pg, r)
                if st is want:
                    return True
        st, fr = self._x10_state(pg, r)
        if st is want:
            return True
        if fr is not None:
            btn = (r.x, r.y, r.w, r.h)
            self.log("warn", f"Nâng cấp tối ưu: ô x10 cần {'TÍCH' if want else 'BỎ TÍCH'} nhưng đang {st} (khớp ảnh ✓={_x10_scores(fr, btn, s, lay)[0]:.2f}, khớp ô trống={_x10_scores(fr, btn, s, lay)[1]:.2f}, ngưỡng {X10_TPL_THRESH:g})")
            self._save(fr, f"x10_state_{int(time.time() * 1000) % 10 ** 9}")
        return False

    def _x10_on(self, pg: Page, r):
        """Tích ô x10 của hàng r (ô đã tích sẵn thì dùng luôn). Trả True nếu đã tích, None nếu không tích được."""
        if not self.x10_ok:
            return None
        if not self._x10_set(pg, r, True):
            self._x10_fail(None, "bấm ô x10 mà dấu ✓ không hiện")
            return None
        return True

    def _x10_off(self, pg: Page, r, ref=None) -> bool:
        """Bỏ tích x10 và kiểm tra dấu ✓ đã mất. Không chắc đã tắt -> x10_dirty (bot dừng, tránh bấm lẻ mà thành x10)."""
        for i in range(3):                                   # hiệu ứng/banner có thể che ô tích -> chờ rồi thử lại
            if self._x10_set(pg, r, False):
                return True
            self.sleep(0.8 + 0.6 * i)
        self.x10_dirty = True
        self.log("error", "Nâng cấp tối ưu: KHÔNG chắc đã bỏ tích 'Nâng cấp x10' - hãy kiểm tra bằng mắt")
        return False

    def ensure_x10_off(self, pg: Page) -> Page:
        """Game NHỚ trạng thái tích x10: ô đang tích sẵn thì giá hiện ra là giá x10 (~10.8 lần) và bot sẽ đọc sai giá/kế hoạch. Trước khi quét, bỏ tích mọi ô x10 đang tích."""
        if pg.layout is not None and not pg.layout.has_x10:
            return pg                                               # Duyên Phận: không có ô x10
        rows = [r for r in pg.rows if r.active]
        if pg.layout is not None and pg.layout.slots:
            rows = rows[:1]                                         # kiểu Nuôi dưỡng: chỉ 1 ô x10 dùng chung
        changed = False
        for r in rows:
            st, _fr = self._x10_state(pg, r)
            if st is True:
                self.log("info", f"Nâng cấp tối ưu: ô 'Nâng cấp x10' đang tích sẵn ở hàng {r.idx + 1} -> bỏ tích trước khi đọc giá")
                if self._x10_set(pg, r, False):
                    changed = True
                else:
                    self.x10_dirty = True
        return (self.page() or pg) if changed else pg

    supports_guard = True                       # press_many nhận `guard` (kiểm giá x10 thật trước mỗi lần bấm x10)

    def _peek_x10(self, pg: Page, idx: int):
        """Khi đã tích x10 nút hiện đúng số vé cần cho 10 cấp: đọc (giá x10, số dư) từ màn hình hiện tại. (None, ...) nếu đọc không được."""
        self.sleep(0.15)
        fr = self._frame()
        if fr is None:
            return None, None
        npg = self._read(fr)
        if not npg.ok:
            return None, None
        rr = npg.row(idx)
        return (rr.cost if rr is not None else None), self._no_pill_balance(npg).balance

    def _peek_x10_checked(self, pg: Page, idx: int, j: int, guard):
        """Bản 20: đọc giá x10 trên nút; số đáng ngờ (lệch công thức >= tol hoặc nhỏ hơn 10 lần giá đơn, vd 11.24k bị đọc thành 2.4k) thì ĐỌC LẠI tối đa 3 lần.
        Đọc lại ra số khác -> lấy số mới rồi xét tiếp; 2 lần liền giống nhau -> coi là số thật (công thức lệch thật, để guard đo lại công thức)."""
        p10, bal_now = self._peek_x10(pg, idx)
        for _rd in range(3):
            if not guard.suspect(j, p10) and not guard.bal_suspect(j, bal_now):
                break
            self.sleep(0.3)
            p2, b2 = self._peek_x10(pg, idx)
            if p2 is None:
                continue
            if p2 == p10 and not guard.bal_suspect(j, b2 if b2 is not None else bal_now):
                bal_now = b2 if b2 is not None else bal_now
                break
            p10, bal_now = p2, (b2 if b2 is not None else bal_now)
        if p10 is not None and guard.impossible(j, p10):     # vẫn vô lý: chờ banner tắt hẳn rồi đọc 1 lần nữa (rẻ hơn nhiều so với bấm lẻ cả trăm lần)
            self.sleep(2.5)
            p2, b2 = self._peek_x10(pg, idx)
            if p2 is not None:
                p10, bal_now = p2, (b2 if b2 is not None else bal_now)
        return p10, bal_now

    def _press_many_impl(self, pg: Page, idx: int, k10: int = 0, k1: int = 0, guard=None) -> Optional[Page]:
        """Bấm 'Tăng cấp' hàng idx LIÊN TIẾP (cách nhau `press_gap`s), KHÔNG đọc mức tăng (mức tăng mỗi hàng cố định, đã đo ở lần nâng thử đầu).
        k10 lần bấm khi đã TÍCH 'Nâng cấp x10' (mỗi lần +10 cấp) rồi bỏ tích, sau đó k1 lần bấm lẻ. Không bật được x10 thì bấm lẻ hết (k1 += 10*k10).
        Trả trang đã đọc lại (giá + số dư mới) hoặc None nếu mất khung hình."""
        r = pg.row(idx)
        if r is None:
            return None
        cx, cy = r.x + r.w / 2, r.y + r.h / 2
        nhatam = pg.layout is not None and pg.layout.id == "nhatam"
        gap = max(self.press_gap, 0.3) if nhatam else self.press_gap      # Nhà tắm hay nuốt lần bấm: chờ cửa sổ yên rồi mới bấm, bấm chậm hơn
        if nhatam:
            self.sleep(0.5)
        if pg.layout is not None and pg.layout.slots:
            self._select_slot(pg, idx)                               # kiểu có chọn kỹ năng: chọn đúng biểu tượng trước khi bấm
        if k10 > 0:
            ref = self._x10_on(pg, r)
            if ref is None:
                k1, k10 = k1 + 10 * k10, 0
                if guard is not None:
                    guard.k10 = 0
            else:
                j = 0
                while True:
                    if guard is not None:
                        guard.j = j
                        if j >= guard.k10:
                            break
                        if guard.need_peek(j):
                            p10, bal_now = self._peek_x10_checked(pg, idx, j, guard)   # giá x10 THẬT trên nút (đã đọc lại nếu đáng ngờ) -> so với giá tính, lệch thì tính lại trước khi bấm
                            if not guard.check(j, p10, bal_now):
                                break
                    elif j >= k10:
                        break
                    self.adb.tap_px(cx, cy)
                    self.sleep(gap)
                    j += 1
                if guard is not None:
                    guard.j = j
                self.sleep(0.2)
                if not self._x10_off(pg, r, ref):
                    return self.page()          # nghi x10 còn bật: KHÔNG bấm lẻ nữa (sẽ thành x10), bot sẽ dừng
        if self.shortage:                       # bản 25: đã hiện 'Cách Nhận' -> không bấm lẻ tiếp
            k1 = 0
            if guard is not None:
                guard.stopped = True
        if guard is not None:
            k1 = 0 if guard.stopped else (guard.k1 if guard.k10 or not k10 or guard.refit or guard.fallback else k1)
            guard.k1_done = k1
        for _ in range(k1):
            self.adb.tap_px(cx, cy)
            self.sleep(gap)
        self._plateau_t = time.time()
        self.sleep(0.35)
        fr, _ = self._close_popup(self._frame())
        if fr is None:
            return None
        npg = self._read(fr)                    # banner chỉ đè tiêu đề, giá/số dư đã cập nhật ngay -> đọc luôn, hỏng mới chờ đứng yên
        if not npg.ok or any(rr.active and rr.cost is None for rr in npg.rows) or _page_implausible(pg, npg, idx):
            npg = self.page() or npg
        return self._carry_rows(pg, npg)

    def _arrow(self, pg: Page, step: int):
        lay = pg.layout or LAYOUT_A
        if lay.id != LAYOUT_A.id:
            return lay.arrow_r if step > 0 else lay.arrow_l       # kiểu mới: toạ độ đo riêng cho từng kiểu
        ax, ay = self.arrow_r if step > 0 else (-159.0 - self.arrow_r[0], self.arrow_r[1])
        return ax, ay

    def _tap_arrow(self, pg: Page, step: int):
        ax, ay = self._arrow(pg, step)
        self.adb.tap_px(pg.top[0] + ax * pg.scale, pg.top[1] + ay * pg.scale)

    def _key_at(self, fr, pg: Page) -> str:
        return _page_key(fr, pg.top, pg.scale, pg.layout)

    def next_item(self, pg: Page, step: int = 1) -> Optional[Page]:
        """Bấm mũi tên vàng sang ô kế (step=+1 phải, -1 trái). Trả trang mới (đã đứng yên, khác ô cũ) hoặc None nếu không đổi được
        (ô đầu không có mũi tên trái, ô cuối không có mũi tên phải). Bản 3: đợi đổi ô bằng khoá RẺ (`_page_key`, không OCR), chỉ OCR 1 lần khi trang đã đứng yên;
        sau khi bấm chỉ chờ `nav_gap` (0.15s) rồi chụp liên tục - nhanh hơn nhiều so với bản cũ (OCR mỗi lần chụp)."""
        arrow = self._arrow(pg, step)
        for attempt in range(2):
            fr0, _ = self._close_popup(self._frame())
            if fr0 is None:
                return None
            if not _arrow_visible(fr0, pg.top, pg.scale, step, arrow):
                self.sleep(0.25)
                fr0 = self._frame()
                if fr0 is None or not _arrow_visible(fr0, pg.top, pg.scale, step, arrow):
                    return None                 # không có mũi tên = hết danh sách ở phía đó
            if attempt == 0 or _same_item(self._key_at(fr0, pg), pg.key):       # bản 24: ô đổi trễ thì KHÔNG bấm lần 2 (sẽ nhảy 2 ô)
                self._tap_arrow(pg, step)
            t0 = time.time()
            self.sleep(self.nav_gap)
            prev = None
            while time.time() - t0 < 2.5:
                fr = self._frame()
                if fr is None:
                    return None
                if not _same_item(self._key_at(fr, pg), pg.key):
                    if prev is not None and self._still(prev, fr):      # đã đổi ô + đã hết trượt -> đọc 1 lần
                        npg = self._read(fr)
                        if npg.ok and not _same_item(npg.key, pg.key):
                            if npg.layout is not None and npg.layout.slots:
                                npg = self._merge_slots(npg)        # kiểu có chọn kỹ năng: đọc đủ các hàng (kỹ năng) của ô mới
                            return npg
                    prev = fr
                else:
                    prev = None
                self.sleep(0.05)
        return None

    def go_edge(self, pg: Page, step: int = -1, max_taps: int = 150):
        """Bấm LIÊN TỤC mũi tên (mỗi `nav_gap`s, `burst` lần rồi kiểm tra) tới khi mũi tên biến mất = tới ô đầu (step<0) / ô cuối (step>0).
        Không đọc từng ô nên rất nhanh. Trả (trang tại ô đó đã đọc, số lần bấm) hoặc (None, taps) nếu mất khung hình."""
        arrow = self._arrow(pg, step)
        taps, absent = 0, 0
        while taps < max_taps:
            fr = self._frame()
            if fr is None:
                return None, taps
            if not _arrow_visible(fr, pg.top, pg.scale, step, arrow):
                absent += 1
                if absent >= 2:
                    break
                self.sleep(0.2)
                continue
            absent = 0
            for _ in range(self.burst):
                self._tap_arrow(pg, step)
                taps += 1
                self.sleep(self.nav_gap)
            self.sleep(0.2)
        return self.page(), taps

    def jump(self, pg: Page, step: int, n: int) -> Optional[Page]:
        """Bấm n lần liên tục mũi tên (cách nhau `nav_gap`s) rồi đọc trang đứng yên. Người gọi tự kiểm tra có đúng ô cần tới không."""
        for _ in range(max(0, int(n))):
            self._tap_arrow(pg, step)
            self.sleep(self.nav_gap)
        self.sleep(0.3)
        return self.page()


_OLD_DATA_MIGRATED = False


def _migrate_old_data_files():
    """Bản 23: file kết quả/CSV KIỂU CŨ ở data/ (upgrade_data_*.csv, upgrade_state_*.json) -> chuyển vào bots/upgrade_data/ (1 lần mỗi lần mở app;
    đích đã có thì giữ nguyên bản cũ). Không bao giờ ném lỗi."""
    global _OLD_DATA_MIGRATED
    if _OLD_DATA_MIGRATED:
        return
    _OLD_DATA_MIGRATED = True
    try:
        old_dir = "data"
        new_dir = upgrade_data_dir()
        if not os.path.isdir(old_dir):
            return
        for f in sorted(os.listdir(old_dir)):
            if not ((f.startswith("upgrade_data_") and f.endswith(".csv")) or (f.startswith("upgrade_state_") and f.endswith(".json"))):
                continue
            src, dst = os.path.join(old_dir, f), os.path.join(new_dir, f)
            try:
                if os.path.isfile(src) and not os.path.exists(dst):
                    os.makedirs(new_dir, exist_ok=True)
                    os.replace(src, dst)
            except OSError:
                pass
    except Exception:
        pass


def _state_path(adb, step) -> Optional[str]:
    """Bản 24: chạy THẬT cũng lưu + dùng lại mức tăng đã đo (mức tăng mỗi hàng cố định).
    Bản 23: chế độ TEST (nâng thử 1 cấp mỗi hàng + đọc chỉ số) LƯU kết quả vào bots/upgrade_data/upgrade_state_<thiết bị>__<màn hình>.json.
    Bước có `state_file` = đường dẫn cụ thể thì dùng đường dẫn đó (và còn phải `resume`: True mới nạp lại); `state_file` = "" thì không lưu."""
    p = step.get("state_file")
    if p:
        return str(p)
    if p == "":
        return None
    _migrate_old_data_files()                                    # bản 24: chạy THẬT cũng lưu mức tăng đã đo
    return os.path.join(upgrade_data_dir(), f"upgrade_state_{_dev_tag(adb, step)}__{{tab}}.json")


def _data_path(adb, step) -> Optional[str]:
    """CSV thu thập dữ liệu (cấp, giá, vé, mức tăng từng lần nâng): bots/upgrade_data/upgrade_data_<thiết bị>[__<tài khoản>]__<màn hình>.csv
    (bản 23: không còn lưu trong data/). step['data_file'] = "" thì không ghi."""
    p = step.get("data_file")
    if p == "":
        return None
    if p:
        return str(p)
    _migrate_old_data_files()
    return os.path.join(upgrade_data_dir(), f"upgrade_data_{_dev_tag(adb, step)}__{{tab}}.csv")


def _gain_delay_for(step: dict, log) -> float:
    """Delay (giây) từ lúc bấm xong đến lúc chụp ảnh đọc '+tăng': field `gain_delay` của bước > file `gain_delay.txt` (1 số, trong thư mục mẫu templates/upgrade) > GAIN_DELAY.
    File là đường chỉnh nhanh khi menu chuột phải của bước chưa có ô `gain_delay`; log cho biết đang dùng nguồn nào."""
    v = step.get("gain_delay")
    if v not in (None, ""):
        try:
            log("info", f"Nâng cấp tối ưu: gain_delay = {float(v):g}s (field của bước)")
            return float(v)
        except Exception:
            pass
    for d in _tpl_dirs():
        fp = os.path.join(d, "gain_delay.txt") if d else ""
        if fp and os.path.isfile(fp):
            try:
                x = float(open(fp, encoding="utf-8-sig").read().strip().replace(",", "."))
                log("info", f"Nâng cấp tối ưu: gain_delay = {x:g}s (file {fp})")
                return x
            except Exception:
                log("warn", f"Nâng cấp tối ưu: file {fp} không đọc được thành số -> dùng mặc định {GAIN_DELAY:g}s")
                break
    log("info", f"Nâng cấp tối ưu: gain_delay = {GAIN_DELAY:g}s (mặc định)")
    return GAIN_DELAY


def run_auto_upgrade_step(adb, step: dict, should_stop=None, log=None) -> bool:
    """Chạy 1 bước `auto_upgrade` (field xem mục 4 ở docstring đầu file)."""
    log = log or (lambda level, msg: print(f"[{level}] {msg}"))
    global TPL_DIR, NUM_EXT_L, NUM_EXT_R, X10_TPL_THRESH
    TPL_DIR = str(step["tpl_dir"]) if step.get("tpl_dir") else None      # bản 21: thư mục ảnh mẫu (mặc định: <gốc dự án>/templates/upgrade)
    NUM_EXT_L = float(step.get("num_ext_l", NUM_EXT_L))                  # bản 21b: vùng tìm icon vé mở rộng sang trái/phải hộp đọc số (px khung 720)
    NUM_EXT_R = float(step.get("num_ext_r", NUM_EXT_R))
    X10_TPL_THRESH = float(step.get("x10_thresh", X10_TPL_THRESH))        # bản 22: ngưỡng khớp ảnh ô tích x10 (mặc định 0.85)
    _tl = _load_templates()
    log("info", f"Nâng cấp tối ưu: ảnh mẫu vé: " + (", ".join(f"{lid}={sum(len(v) for v in d.values())}" for lid, d in _tl.items()) if _tl else f"KHÔNG tìm thấy (tìm trong: {', '.join(x for x in _tpl_dirs()[:3] if x)}) -> đọc vé bằng màu, số đọc theo hộp cố định"))
    ui = AdbUI(adb, log=log, settle_wait=step.get("settle_wait", 0.2), nav_gap=step.get("nav_gap", 0.15), burst=step.get("burst", 4), press_gap=step.get("press_gap", 0.2), skills=step.get("skills", 2), gain_wait=step.get("gain_wait", 4.0), scale=step.get("scale"), gain_poll=step.get("gain_poll", 0.3), gain_delay=_gain_delay_for(step, log),
               arrow_dx=step.get("arrow_dx"), arrow_dy=step.get("arrow_dy"), debug=bool(step.get("debug", False)))
    bot = UpgradeBot(ui, log=log, should_stop=should_stop, test=step.get("test", True), max_items=step.get("max_items", 80),
                     max_passes=step.get("max_passes", 5), min_eff=step.get("min_eff", 0.0), reserve=step.get("reserve", 0.0),
                     max_seconds=step.get("max_seconds", 0), cost_growth=step.get("cost_growth"), reserve_pct=step.get("reserve_pct", RESERVE_PCT),
                     gain_fail_limit=step.get("gain_fail_limit", 2), gain_retry=step.get("gain_retry", 3), rewind=bool(step.get("rewind", True)),
                     end_locked=step.get("end_locked", 3), probe_on_scan=bool(step.get("probe_on_scan", True)),
                     state_file=_state_path(adb, step), resume=bool(step.get("resume", not step.get("test", True))), max_age_hours=step.get("max_age_hours", 0),
                     use_x10=bool(step.get("use_x10", True)), x10_min=step.get("x10_min", 10), data_file=_data_path(adb, step),
                     cost_model=step.get("cost_model", "auto"), x10_tol=step.get("x10_tol", 0.05), per_item=step.get("per_item"), tab=step.get("tab", ""))
    ui.open_taps = list(step.get("open_taps") or [])
    adb.upgrade_unfinished = ""                                   # bản 24: logic_engine đọc để không ghi "Hoàn thành" khi còn dở
    ok = bot.run()
    adb.upgrade_unfinished = bot.unfinished
    return ok


# ----------------------------------------------------------------------------
# 7) Tự kiểm tra
# ----------------------------------------------------------------------------
def _imread(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def _UB(*a, **k):
    """Bot cho test giả (giá geo, hệ số 1.01-1.10 không giống ruộng thật): ép công thức ruộng."""
    k.setdefault("cost_model", "ruong")
    return UpgradeBot(*a, **k)


def _selftest():
    """Kiểm tra parse số, bộ tối ưu so với vét cạn, và vòng chạy với game giả (không cần ADB/ảnh)."""
    import itertools
    import tempfile
    assert parse_amount("630.8k") == 630800 and parse_amount("1.3tr") == 1.3e6 and parse_amount("6.55tỷ") == 6.55e9
    assert parse_amount("+461.1k") == 461100 and parse_amount("650000") == 650000 and parse_amount("abc") is None
    assert format_amount(630800) == "630.8k" and format_amount(1.3e6) == "1.3tr" and format_amount(6.55e9) == "6.55tỷ"

    # (a) tham lam == vét cạn khi hiệu quả giảm dần
    import random
    rnd = random.Random(7)
    for trial in range(200):
        rows = [PlanRow(f"r{i}", "blue", rnd.uniform(50, 500), rnd.uniform(10, 400), rnd.uniform(1.0, 1.3)) for i in range(3)]
        budget = rnd.uniform(500, 3000)
        counts, _ = plan_upgrades(rows, {"blue": budget})
        got = sum(counts.get(r.key, 0) * r.gain for r in rows)
        best = 0.0
        for ns in itertools.product(range(0, 25), repeat=3):
            cost = 0.0
            ok = True
            for r, n in zip(rows, ns):
                for j in range(n):
                    cost += r.cost * r.growth ** j
            if cost <= budget:
                best = max(best, sum(n * r.gain for r, n in zip(rows, ns)))
        assert got >= best * 0.999 - 1e-9 or got >= best - 0.5 * max(r.gain for r in rows), (trial, got, best)
    # (b) mỗi loại vé 1 ngân sách riêng
    rows = [PlanRow("a", "blue", 100, 100, 1.0), PlanRow("b", "pink", 100, 1, 1.0)]
    c, _ = plan_upgrades(rows, {"blue": 250, "pink": 250})
    assert c == {"a": 2, "b": 2}, c
    # (c) vòng chạy với game giả (bắt đầu GIỮA danh sách -> phải lùi về ô đầu; cuối có 3 ô chưa mở)
    games = _FakeGame(start=2)
    log = []
    bot = _UB(games, log=lambda l, m: log.append(m), test=False, max_passes=20, now=lambda: 0.0)
    assert bot.run()
    assert bot.n_items == 4 and bot.n_total == 7, (bot.n_items, bot.n_total)       # 4 ô nâng được + 3 ô chưa mở mới dừng
    text = "\n".join(log)
    assert "QUÉT XONG" in text and "thấp nhất" in text and "cao nhất" in text and "TỔNG KẾT" in text and "Ô1-trên" in text
    assert "liên tục" in text and "về ô đầu" in text, text[:400]
    spent = games.spent
    assert games.presses > 10, games.presses
    start_bal = _FakeGame().balance
    for tk in games.balance:
        assert games.balance[tk] >= 0.05 * start_bal[tk] - 1e-6, (tk, games.balance[tk])      # luôn chừa lại >= 5% vé lúc bắt đầu
    assert "ĐÃ NÂNG / DỰ TÍNH" in "\n".join(log) and "chừa lại" in "\n".join(log) and "Tổng lượt" in "\n".join(log)
    assert bot.done_total == bot.plan_total and bot.plan_total > 0, (bot.done_total, bot.plan_total)
    # tổng thu nhập tăng được phải gần bằng kế hoạch lý tưởng (biết trước mọi mức tăng ngay từ đầu), chỉ chênh phần nâng thử
    ideal = _FakeGame()
    ideal_rows = [PlanRow(k, g.ticket, g.cost, g.gain, g.growth) for k, g in ideal.rows.items()]
    ic, _ = plan_upgrades(ideal_rows, {tk: b * 0.95 for tk, b in ideal.balance.items()})        # chừa lại 5% vé làm sai số
    ideal_gain = sum(n * ideal.rows[k].gain for k, n in ic.items())
    got_gain = sum(g.n * g.gain for g in games.rows.values())
    assert got_gain >= 0.95 * ideal_gain, (got_gain, ideal_gain)
    # các hàng được nâng nhiều lần thì hiệu quả biên cuối phải cân bằng nhau (cùng loại vé)
    for tk in ("blue", "pink"):
        effs = [g.gain / g.cost for g in games.rows.values() if g.ticket == tk and g.n >= 2]
        if len(effs) >= 2:
            assert max(effs) / min(effs) < 2.5, (tk, effs)
    # (L) nhiều kiểu màn hình nâng cấp: tự nhận kiểu theo vị trí nút, đọc 'số dư/giá', tự nhận loại vé theo màu, banner theo màu, tách file theo màn hình
    def fake_frame(btns):
        fr_ = np.full((1280, 720, 3), (200, 235, 253), np.uint8)
        for x_, y_, w_, h_ in btns:
            fr_[y_:y_ + h_, x_:x_ + w_] = (60, 160, 60)
        return fr_
    assert detect_layout(fake_frame([(453, 786, 165, 42), (453, 940, 165, 42)])).id == "ruong"
    assert detect_layout(fake_frame([(480, 769, 165, 42), (480, 928, 165, 42)])).id == "nhatam"
    assert detect_layout(fake_frame([(504, 950, 111, 36)])).id == "nuoiduong"
    assert detect_layout(fake_frame([(473, 794, 111, 36), (473, 933, 111, 36)])).id == "duyenphan"                # bản 17: Duyên Phận (trước đây bị nhận nhầm Ruộng Đồng)
    assert detect_layout(fake_frame([(460, 790, 165, 42), (460, 936, 165, 42)])).id == "ruong"                    # Ruộng Đồng lệch ~13px vẫn là Ruộng Đồng (nút to 165 khác 111)
    _mdu = CostModel("duyen", u=_duyen_level(1, 65410.0), row=1, c0=65410.0)                                      # giá dưới cấp 40 -> 131 theo số liệu người dùng
    assert round(_mdu.level()) == 40 and abs(_mdu.after(65410.0, 91) / 773200.0 - 1.0) < 0.01, (_mdu.level(), _mdu.after(65410.0, 91))
    assert all(round(_duyen_level(0, c_)) == l_ for l_, c_ in ((171, 344700.0), (200, 590700.0), (217, 800800.0), (291, 2.81e6), (292, 2.86e6)))
    assert all(round(_duyen_level(1, c_)) == l_ for l_, c_ in ((40, 65410.0), (47, 84920.0), (81, 239000.0), (92, 317200.0), (131, 773200.0)))
    assert _mdu.fit_sum10(65410.0, 700000.0) is None and _tk("duyenphan:NS3") == "Duyên Phận/NS3"
    assert detect_layout(fake_frame([(100, 100, 165, 42)])) is None
    assert _parse_pair("17.99tr/45.15k") == (17.99e6, 45150.0) and _parse_pair("17.98tr105k") == (17.98e6, 105000.0)
    assert _parse_pair("212.7tr/1.32tr") == (212.7e6, 1.32e6) and _parse_pair("abc") is None
    for nm_, bgr_ in [("red", (30, 30, 200)), ("green", (60, 200, 60)), ("blue", (200, 110, 40)), ("purple", (170, 60, 130)), ("pink", (160, 60, 220)), ("white", (235, 235, 235))]:
        ic_ = np.full((30, 30, 3), bgr_, np.uint8)
        assert _hue_name(ic_) == nm_, (nm_, _hue_name(ic_))
    assert _tk("nuoiduong:purple") == "Nuôi dưỡng/tím" and _tk("blue") == "xanh dương" and _tk("nhatam:white") == "Nhà tắm/trắng"
    bn_ = np.full((1280, 720, 3), (200, 235, 253), np.uint8)
    assert _find_banner(bn_) is None
    bn_[132:250, 146:578] = (150, 170, 40)                          # BGR xanh ngọc (H~88)
    gb_ = _find_banner(bn_)
    assert gb_ is not None and abs(gb_[0] - 279) <= 3 and abs(gb_[1] - 194) <= 3 and abs(gb_[2] - 560) <= 3 and abs(gb_[3] - 231) <= 3, gb_
    # tách file lưu theo màn hình (khoá ô 1): cùng màn hình -> cùng id, màn hình khác -> id mới, file KIỂU CŨ được chuyển sang tên mới
    td_ = tempfile.mkdtemp()
    tm_ = os.path.join(td_, "upgrade_state_dev__{tab}.json")
    b_ = _UB(_FakeGame(), state_file=tm_, now=lambda: 0.0)
    b_.layout = LAYOUT_B
    k_a, k_b = "0" * 64 + "1" * (STRIP_W * STRIP_H), "1" * 64 + "9" * (STRIP_W * STRIP_H)
    n_a = b_._tab_pick(k_a)
    assert n_a.startswith("nhatam_") and n_a != b_._tab_pick(k_b)          # bản 25: tên theo hình ô 1, không theo thứ tự chạy
    json.dump({"keys": {"1": k_a}, "rows": {}}, open(tm_.replace("{tab}", "nhatam_1"), "w"))
    assert b_._tab_pick(k_a) == "nhatam_1" and b_._tab_pick(k_b) not in ("nhatam_1", n_a)      # file số cũ vẫn dùng lại theo khoá
    b_.layout = LAYOUT_A
    json.dump({"keys": {"1": k_a}, "rows": {}}, open(os.path.join(td_, "upgrade_state_dev.json"), "w"))     # file kiểu cũ
    n_r = b_._tab_pick(k_a)
    assert n_r.startswith("ruong_") and os.path.exists(tm_.replace("{tab}", n_r)) and not os.path.exists(os.path.join(td_, "upgrade_state_dev.json"))
    # (S) biểu tượng kỹ năng (ô 1/2) + banner vị trí cố định + danh sách XOAY VÒNG
    def ring_frame(sel):
        fr_ = np.full((1280, 720, 3), (200, 235, 253), np.uint8)
        if sel is not None:
            sx_, sy_ = LAYOUT_C.slots[sel]
            cv2.circle(fr_, (504 + int(sx_), 950 + int(sy_)), 56, (40, 150, 240), 8)       # BGR cam vàng sáng
        return fr_
    assert _selected_slot(ring_frame(0), (504, 950), 1.0, LAYOUT_C, 2) == 0 and _selected_slot(ring_frame(1), (504, 950), 1.0, LAYOUT_C, 2) == 1
    assert _selected_slot(ring_frame(None), (504, 950), 1.0, LAYOUT_C, 2) is None
    bf_ = np.full((1280, 720, 3), (200, 235, 253), np.uint8)
    assert _banner_fixed(bf_) is None
    bf_[132:250, 146:578] = (150, 170, 40)
    assert _banner_fixed(bf_) == tuple(GAIN_ABS)
    gc_ = _FakeGame(start=1, n_locked=0, circular=True)                  # 4 ô nâng được, xoay vòng, đang đứng giữa danh sách
    logc_ = []
    bc_ = _UB(gc_, log=lambda l, m: logc_.append(m), state_file=None, max_passes=20, now=lambda: 0.0)
    assert bc_.run()
    assert bc_.n_total == 4 and "xoay vòng" in "\n".join(logc_) and "quay lại ô 1" in "\n".join(logc_), (bc_.n_total, logc_[:6])
    assert bc_.layout.id == "nuoiduong" and bc_.circular
    bc_.pos = 1
    assert bc_._plan_move(4) == (-1, 1) and bc_._plan_move(3) == (1, 2) or bc_._plan_move(3) == (-1, 2)        # vòng: 1 -> 4 đi lùi 1 bước
    assert bc_._dist(1, 4) == 1 and bc_._dist(2, 4) == 2
    for tk_ in gc_.balance:
        assert gc_.balance[tk_] >= 0.05 * _FakeGame().balance[tk_] - 1e-6
    assert bc_.presses > 10 and gc_.presses > 10
    # (c00) công thức: tổng vé nâng N cấp liên tiếp = P0*(r^N-1)/(r-1); hệ số nhân nhanh 10 cấp (ảnh người dùng gửi): r=1.012 -> 10.56, r=1.009 -> 10.41
    assert abs(UpgradeBot._cost_sum(1.0, 1.012, 10) - 10.56) < 0.01 and abs(UpgradeBot._cost_sum(1.0, 1.009, 10) - 10.41) < 0.01
    for c_, g_, b_ in [(100.0, 1.012, 5000.0), (37640.0, 1.012, 15e6), (829900.0, 1.009, 3e6), (50.0, 1.0, 333.0)]:
        k_ = UpgradeBot._levels_within(c_, g_, b_, 10 ** 6)
        assert UpgradeBot._cost_sum(c_, g_, k_) <= b_ < UpgradeBot._cost_sum(c_, g_, k_ + 1), (c_, g_, b_, k_)
    assert UpgradeBot._levels_within(100.0, 1.012, 5000.0, 7) == 7 and UpgradeBot._levels_within(100.0, 1.012, 50.0, 7) == 0
    # (c01) nhiều giả lập/tài khoản chạy cùng lúc: file lưu/CSV/ảnh debug riêng theo thiết bị(+tài khoản); chạy song song nhiều luồng không đụng nhau
    class _A:
        def __init__(self, d, acc=None):
            self.device_id, self.account_key = d, acc
    assert _dev_tag(_A("127.0.0.1:5555")) == "127.0.0.1_5555" and _dev_tag(_A("emulator-5554", "tk 1")) == "emulator-5554__tk_1"
    assert _dev_tag(_A("a"), {"account": "x"}) == "a__x" and _dev_tag(_A(None)) == "default"
    assert _state_path(_A("emu-1"), {"test": False}).startswith(upgrade_data_dir()) and _state_path(_A("emu-1"), {"state_file": ""}) is None and _state_path(_A("emu-1"), {"state_file": "x.json"}) == "x.json"      # bản 24: chạy thật cũng lưu mức tăng đã đo (thay bản 17)
    assert _state_path(_A("emu-1"), {}).replace("\\", "/") == "bots/upgrade_data/upgrade_state_emu-1__{tab}.json" and _data_path(_A("emu-1"), {}).replace("\\", "/") == "bots/upgrade_data/upgrade_data_emu-1__{tab}.csv"      # bản 23: TEST lưu kết quả, mọi file trong bots/upgrade_data/ (không còn data/)
    tmp2 = tempfile.mkdtemp()
    results = {}

    def worker(i):
        g_ = _FakeGame(start=i % 3)
        lg_ = []
        b_ = _UB(g_, log=lambda l, m: lg_.append(m), state_file=os.path.join(tmp2, f"s{i}.json"), data_file=os.path.join(tmp2, f"d{i}.csv"),
                        max_passes=20, now=lambda: 0.0)
        ok_ = b_.run()
        results[i] = (ok_, g_.presses, b_.presses, g_.balance["blue"], g_.balance["pink"])

    ths = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
    for t_ in ths:
        t_.start()
    for t_ in ths:
        t_.join()
    assert len(results) == 6 and all(r[0] for r in results.values()), results
    assert len({r[1:] for r in results.values()}) == 1, results             # cùng kịch bản -> cùng kết quả dù chạy song song
    for i in range(6):
        d_ = json.load(open(os.path.join(tmp2, f"s{i}.json"), encoding="utf-8"))
        assert d_["rows"] and os.path.getsize(os.path.join(tmp2, f"d{i}.csv")) > 100
    # (c0) mức tăng chỉ đo 1 lần/hàng (nâng thử), các cấp sau bấm liên tiếp bằng press_many (có x10), hệ số giá được đo chính xác lại sau các lần nâng nhiều cấp
    assert games.singles == 8 and games.batch_calls > 0 and games.x10_calls > 0, (games.singles, games.batch_calls, games.x10_calls)
    for k, st in bot.rows.items():
        if st.pos > games.n_open:
            continue
        tg = games.rows[f"it{st.pos - 1}#{st.idx}"].growth
        if st.growth_L >= 5:
            assert abs(st.growth / tg - 1) < 1e-6, (k, st.growth, tg)
    assert "×x10" in text and "cố định" in text
    # (c1) nâng thử NGAY lúc quét + lưu kết quả; chạy lại thì dùng kết quả đã lưu, khỏi nâng thử
    tmpd = tempfile.mkdtemp()
    sf = os.path.join(tmpd, "state.json")
    marks = {}

    def mk(tag, g):
        def lg(l, m):
            if "QUÉT XONG" in m:
                marks[tag] = g.presses                      # số lần nâng đã xảy ra NGAY TRONG lúc quét
        return lg
    gA = _FakeGame(start=0)
    bA = _UB(gA, log=mk("A", gA), state_file=sf, max_passes=20, now=lambda: 0.0)
    assert bA.run() and marks["A"] == 8, marks                 # 8 hàng, mỗi hàng nâng thử 1 cấp ngay khi quét
    assert os.path.exists(sf) and bA.presses >= 8
    gB = _FakeGame(start=0)                                    # game mới (vé/giá lại như ban đầu), cùng danh sách ô
    bB = _UB(gB, log=mk("B", gB), state_file=sf, max_passes=20, now=lambda: 0.0)
    assert bB.run() and marks["B"] == 0 and bB.adopted == 8, (marks, bB.adopted)    # dùng lại kết quả: quét KHÔNG nâng thử
    assert bB.prev_presses == bA.presses
    gC = _FakeGame(start=0, salt="khac")                       # danh sách ô đã đổi -> bỏ kết quả cũ
    lgC = []
    bC = _UB(gC, log=lambda l, m: lgC.append(m), state_file=sf, max_passes=20, now=lambda: 0.0)
    assert bC.run() and bC.adopted == 0 and any("KHÁC ô đã lưu" in m for m in lgC)
    gD = _FakeGame(start=0)                                    # resume=False -> đo lại từ đầu
    bD = _UB(gD, log=mk("D", gD), state_file=sf, resume=False, max_passes=20, now=lambda: 0.0)
    assert bD.run() and marks["D"] == 8 and bD.adopted == 0
    # (c2) bấm liên tục bị nuốt 1 lần bấm -> bot phải tự xác định lại vị trí và vẫn chạy đúng
    g3 = _FakeGame(start=3, drop_next_jump=True)
    log3 = []
    b3 = _UB(g3, log=lambda l, m: log3.append(m), test=False, max_passes=20, now=lambda: 0.0)
    assert b3.run() and g3.presses > 10
    assert any("lệch" in m for m in log3), log3[:5]
    # (d) bản 23: TEST nâng thử ĐÚNG 1 cấp mỗi hàng nâng được (không nâng theo kế hoạch), đọc mức tăng, lưu file kết quả + CSV
    g2 = _FakeGame()
    td_t = tempfile.mkdtemp()
    sf_t, df_t = os.path.join(td_t, "t_state.json"), os.path.join(td_t, "t_data.csv")
    bt = _UB(g2, log=lambda l, m: None, test=True, state_file=sf_t, data_file=df_t, now=lambda: 0.0)
    assert bt.run()
    act_t = [st for st in bt.rows.values() if st.active or st.presses]
    assert act_t and g2.presses == len(act_t) and all(st.presses == 1 and st.gain for st in act_t), (g2.presses, len(act_t))
    sd_t = json.load(open(sf_t, encoding="utf-8"))
    assert len(sd_t["rows"]) == len(act_t) and all(v.get("gain") for v in sd_t["rows"].values()) and sd_t["totals"]["presses"] == g2.presses
    assert len(open(df_t, encoding="utf-8-sig").read().strip().splitlines()) == 1 + len(act_t)     # 1 dòng tiêu đề + 1 dòng mỗi lần nâng thử
    import shutil as _sh_t
    _sh_t.rmtree(td_t, ignore_errors=True)
    # (e) tỉ lệ tự đo từ 2 nút (giao diện thật to 1.26 lần mẫu: nút 165x42, 2 hàng cách 156)
    fake = np.zeros((1280, 720, 3), np.uint8)
    for y in (790, 946):
        fake[y:y + 42, 452:452 + 165] = (60, 160, 60)           # BGR xanh lá
    pgx = read_page(fake)
    assert pgx.top == (452, 790) and 1.22 <= pgx.scale <= 1.30, (pgx.top, pgx.scale)
    assert read_page(fake, 1.0).scale == 1.0                    # đặt tay thì giữ nguyên
    # (f) 2 chữ số DÍNH nhau không bị nhầm là hình tờ vé (lỗi "338.7k" -> "8.7k")
    crop = np.full((40, 215, 3), (200, 235, 253), np.uint8)
    crop[6:32, 20:56] = (150, 120, 220)                           # hình tờ vé (cao 26)
    crop[12:27, 70:81] = (80, 130, 60)
    crop[12:27, 81:92] = (80, 130, 60)                            # "33" dính nhau (rộng 22, cao 15)
    crop[12:27, 100:111] = (80, 130, 60)                          # chữ số thứ 3
    crop[12:27, 125:136] = (80, 130, 60)
    mk = _text_mask(crop, False, 4)
    assert mk is not None and mk.shape[1] >= (136 - 70) * 4 - 8, None if mk is None else mk.shape
    # (N) công thức NGHỆ SĨ: khớp số liệu thật (tổng 10 cấp / giá đơn) và bot chi đúng ngân sách
    for u_, want in ((23.0, 17.47), (55.0, 12.78), (62.0, 12.44)):
        got_ = CostModel("cube", u=u_).sum(1.0, 10)
        assert abs(got_ / want - 1) < 0.015, (u_, got_, want)
    for u_, sl, want in ((120.0, 0, 10.61), (78.5, 0, 10.97)):                 # hàng trên bậc thang (cấp 238 / 156)
        got_ = CostModel("stair", u=u_, same_left=sl).sum(1.0, 10)
        assert abs(got_ / want - 1) < 0.02, (u_, got_, want)
    ms = CostModel("stair", u=76.0, same_left=1)
    assert ms.factor(1) == 1.0 and ms.factor(2) > 1.03 and ms.factor(3) == ms.factor(2)
    assert CostModel("stair", u=76.0, same_left=0).factor(1) > 1.03
    for kind_ in ("cube", "stair"):
        mm = CostModel(kind_, u=40.0, same_left=0 if kind_ == "stair" else None)
        for bud_ in (5.0, 33.3, 250.0):
            k_ = mm.within(1.0, bud_, 10 ** 4)
            assert mm.sum(1.0, k_) <= bud_ < mm.sum(1.0, k_ + 1), (kind_, bud_, k_)
    ga = _FakeGame(start=1, artist=True)
    la = []
    ba = _UB(ga, log=lambda l, m_: la.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert ba.run()
    start_ = _FakeGame().balance
    ta = "\n".join(la)
    assert "bậc thang" in ta and "bậc 3" in ta, ta[:300]
    for tk in ga.balance:
        assert ga.balance[tk] >= 0.05 * start_[tk] - 1e-6, (tk, ga.balance[tk])
    gr = _FakeGame(start=1, artist=True)                                        # so sánh: công thức ruộng áp nhầm cho nghệ sĩ
    br = _UB(gr, log=lambda l, m_: None, test=False, max_passes=20, now=lambda: 0.0, cost_model="ruong")
    br.run()
    print("nghệ sĩ: vé còn", {k: round(v) for k, v in ga.balance.items()}, "| nếu áp công thức ruộng:", {k: round(v) for k, v in gr.balance.items()},
          "| thu nhập", round(sum(g_.n * g_.gain for g_ in ga.rows.values())), "vs", round(sum(g_.n * g_.gain for g_ in gr.rows.values())))
    # (H) NHÀ TẮM: giá cộng tuyến tính (hàng trên +8, hàng dưới +40): x10 = 10*giá + 360 / + 1800; số cấp theo công thức bậc 2; bot chi đúng ngân sách
    mt_, mb_ = CostModel("linear", d=8.0, c0=2200.0, base=200.0), CostModel("linear", d=40.0, c0=3000.0, base=1000.0)
    assert abs(mt_.sum(2200.0, 10) - (10 * 2200.0 + 360.0)) < 1e-9 and abs(mb_.sum(3000.0, 10) - (10 * 3000.0 + 1800.0)) < 1e-9
    assert mt_.after(2200.0, 10) == 2280.0 and mb_.after(3000.0, 5) == 3200.0 and mt_.level() == 250.0 and mb_.level() == 50.0
    for mm_, c_ in ((mt_, 2200.0), (mb_, 3000.0)):
        for bud_ in (1.0, c_, 5000.0, 123456.0):
            k_ = mm_.within(c_, bud_, 10 ** 6)
            assert mm_.sum(c_, k_) <= bud_ and (bud_ < c_ or bud_ < mm_.sum(c_, k_ + 1)), (c_, bud_, k_)
    fl_ = mt_.fit_sum10(2200.0, 10 * 2200.0 + 450.0)
    assert fl_ is not None and abs(fl_.d - 10.0) < 1e-9
    gn = _FakeGame(start=1, nhatam=True)
    ln = []
    bn = _UB(gn, log=lambda l, m_: ln.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bn.run()
    tn = "\n".join(ln)
    assert "nhà tắm tuyến tính" in tn and "TÍNH LẠI" not in tn, tn[:400]
    for tk in gn.balance:
        assert gn.balance[tk] >= 0.05 * gn.start_bal[tk] - 1e-6, (tk, gn.balance[tk])      # chừa >= 5% vé
        assert gn.balance[tk] <= 0.12 * gn.start_bal[tk], (tk, gn.balance[tk])             # và tiêu gần hết phần còn lại (1 túi vé chung)
    assert gn.x10_over <= 1e-6, gn.x10_over
    print("nhà tắm: vé còn", {k: round(v) for k, v in gn.balance.items()}, "| số cấp", {k: g_.n for k, g_ in gn.rows.items()})
    # (H2) Nhà tắm: banner đè số dư (None) + giá chưa cập nhật sau khi nâng liên tiếp -> chờ đọc lại, bot không tin số dư cũ
    gb = _FakeGame(start=1, nhatam=True, bad_reads=2)
    lb = []
    bb = _UB(gb, log=lambda l, m_: lb.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bb.run()
    for tk in gb.balance:
        assert gb.balance[tk] >= 0.05 * gb.start_bal[tk] - 1e-6, (tk, gb.balance[tk])
        assert gb.balance[tk] <= 0.12 * gb.start_bal[tk], (tk, gb.balance[tk])
    assert "CHỈ NÂNG ĐƯỢC" not in "\n".join(lb), "\n".join(lb)[:600]
    gb2 = _FakeGame(start=1, nhatam=True, bad_reads=40)                         # đọc hỏng mãi: ước số dư/giá theo công thức, vẫn không vượt vé
    bb2 = _UB(gb2, log=lambda l, m_: None, test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bb2.run()
    assert all(v >= 0 for v in gb2.balance.values()), gb2.balance
    gi = _FakeGame(start=1, nhatam=True, inflate_every=3)                       # số dư hay bị đọc nhầm thành +300k: bot không được tưởng còn nhiều vé
    li = []
    bi = _UB(gi, log=lambda l, m_: li.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bi.run()
    assert 0.0 <= gi.balance["pink"] <= 0.15 * gi.start_bal["pink"], gi.balance
    assert any("vô lý" in x for x in li)
    gp = _FakeGame(start=1, nhatam=True, poison_first=True)                     # mốc số dư đầu bị đọc sai (+300k): các số đọc đúng sau đó phải được nhận, không lập kế hoạch với 360k vé ma
    lp = []
    bp = _UB(gp, log=lambda l, m_: lp.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bp.run()
    assert 0.0 <= gp.balance["pink"] <= 0.15 * gp.start_bal["pink"], gp.balance
    assert not any("vô lý" in x for x in lp), "\n".join(lp)[:500]              # bản 15: số đọc ĐÚNG (vé giảm đúng bằng giá vừa nâng) không được gọi là 'vô lý' (lỗi 27/11: kiểm số dư lần 2 với max_spent=0)
    _o = UpgradeBot.__new__(UpgradeBot)                                         # mốc theo dõi THẬT SỰ sai (360k) -> 2 lần đọc KHÁC NHAU, nhất quán thì nhận làm mốc mới
    _lo = []
    _o.log = lambda l, m_: _lo.append(m_)
    _o.balances, _o.start_balances, _o._bal_rej = {NHATAM_TICKET: 360000.0}, {}, (None, None, 0)
    _o._is_nhatam = lambda: True
    class _P:
        pass
    _p1, _p2 = _P(), _P()
    _p1.balance, _p2.balance = 57800.0, 54800.0
    _o._sanitize_balance(_p1, 4000.0)
    assert _p1.balance is None and _o.balances[NHATAM_TICKET] == 360000.0, (_p1.balance, _o.balances)      # lần đầu lệch mốc: chưa tin
    _o._sanitize_balance(_p2, 4000.0)
    assert _p2.balance == 54800.0 and _o.balances[NHATAM_TICKET] == 54800.0 and any("đọc sai ban đầu" in x for x in _lo), (_p2.balance, _o.balances, _lo)
    _o2 = UpgradeBot.__new__(UpgradeBot)                                        # đọc đúng (114.8k sau khi nâng 1.34k từ 116.1k): qua cả 2 lần kiểm, không cảnh báo
    _l2 = []
    _o2.log = lambda l, m_: _l2.append(m_)
    _o2.balances, _o2.start_balances, _o2._bal_rej = {NHATAM_TICKET: 116100.0}, {}, (None, None, 0)
    _o2._is_nhatam = lambda: True
    _p3 = _P()
    _p3.balance = 114800.0
    _o2._sanitize_balance(_p3, 4020.0)
    _o2._sanitize_balance(_p3)
    assert _p3.balance == 114800.0 and not _l2, (_p3.balance, _l2)
    gk = _FakeGame(start=1, nhatam=True, bad_key=1)                             # banner đè khoá nhận ô sau khi bấm liên tục: chờ đọc lại, không dừng
    lk = []
    bk = _UB(gk, log=lambda l, m_: lk.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bk.run()
    assert gk.balance["pink"] <= 0.15 * gk.start_bal["pink"], gk.balance
    print("nhà tắm (đọc hỏng): vé còn", {k: round(v) for k, v in gb.balance.items()}, "| đọc hỏng mãi:", {k: round(v) for k, v in gb2.balance.items()})
    # (X) kiểm giá x10 thật trước khi bấm: lệch < 5% bấm theo kế hoạch, lệch >= 5% tính lại rồi mới bấm
    for kind_, u_ in (("cube", 40.0), ("stair", 76.0)):
        mt = CostModel(kind_, u=u_, same_left=0 if kind_ == "stair" else None)
        p_ = mt.sum(123.0, 10)
        mf = CostModel(kind_, u=u_ * 1.7, same_left=0 if kind_ == "stair" else None).fit_sum10(123.0, p_)
        assert mf is not None and abs(mf.u / u_ - 1) < 1e-6, (kind_, mf)
    gf = CostModel("geo", g=1.0).fit_sum10(100.0, CostModel("geo", g=1.034).sum(100.0, 10))
    assert gf is not None and abs(gf.g - 1.034) < 1e-9 and CostModel("geo", g=1.01).fit_sum10(100.0, 500.0) is None
    gx = _FakeGame(start=1)
    lx = []
    bx = _UB(gx, log=lambda l, m_: lx.append(m_), test=False, max_passes=20, now=lambda: 0.0)
    assert bx.run()
    tx = "\n".join(lx)
    assert "bấm theo kế hoạch" in tx and "TÍNH LẠI" not in tx, tx[:200]
    gy = _FakeGame(start=1, drift=1.04)                                         # giá thật tăng nhanh hơn số đo lúc nâng thử -> giá x10 thật lệch -> phải tính lại
    ly = []
    by = _UB(gy, log=lambda l, m_: ly.append(m_), test=False, max_passes=20, now=lambda: 0.0)
    assert by.run()
    ty = "\n".join(ly)
    assert "TÍNH LẠI trước khi bấm" in ty, ty[:300]
    assert gy.x10_over <= 1e-6, gy.x10_over                                     # không khối x10 nào đắt hơn vé dùng được (sau chừa dự phòng)
    print("x10 kiểm giá:", ty.count("TÍNH LẠI trước khi bấm"), "lần tính lại; vé còn", {k: round(v) for k, v in gy.balance.items()})
    # (Y) khung đọc ngay sau khi bấm liên tiếp bị hiệu ứng làm sai (vé 'vàng', giá 295): không được coi là hàng hỏng / ghi đè giá rác
    gz = _FakeGame(start=1)
    gz.glitch = 3
    lz = []
    bz = _UB(gz, log=lambda l, m_: lz.append(m_), test=False, max_passes=20, now=lambda: 0.0)
    assert bz.run()
    assert all(not st_.dead for st_ in bz.rows.values()), [(k_, st_.dead) for k_, st_ in bz.rows.items()]
    assert gz.presses >= 38, gz.presses
    # (Z) nhãn vé dự phòng 'vàng' gộp về đúng túi vé (theo ô, rồi theo số dư khớp); u dự phòng theo giá
    gq = _FakeGame(start=1)
    bq = _UB(gq, log=lambda l, m_: None, test=False, max_passes=1, now=lambda: 0.0)
    bq.balances = {"nuoiduong:blue": 189400.0, "nuoiduong:green": 354600.0, "nuoiduong:red": 181100.0, "nuoiduong:purple": 183000.0}
    for bal_, want_ in ((189100.0, "nuoiduong:blue"), (354600.0, "nuoiduong:green"), (182600.0, "nuoiduong:purple"), (8752.0, "nuoiduong:gold")):
        pg_ = Page(ok=True, ticket="nuoiduong:gold", balance=bal_)
        assert bq._canon_ticket(pg_, 9) == want_, (bal_, bq._canon_ticket(pg_, 9))
    bq.rows["7#0"] = RowState("7#0", "7", 0, pos=7, ticket="nuoiduong:blue")
    assert bq._canon_ticket(Page(ok=True, ticket="nuoiduong:gold", balance=8752.0), 7) == "nuoiduong:blue"      # ô này đã đọc rõ là xanh dương
    assert not _page_implausible(Page(ok=True, ticket="nuoiduong:blue", balance=100.0), Page(ok=True, ticket="nuoiduong:gold", balance=90.0))
    for c_, want_u in ((17370.0, 59.0), (1460.0, 25.8), (295.0, 15.1)):
        assert abs(bq._u_prior("stair", c_) / want_u - 1) < 0.06, (c_, bq._u_prior("stair", c_))
    assert abs(bq._u_prior("cube", 28500.0) / 23.0 - 1) < 0.06
    # vòng đo trước: hàng chưa biết mức tăng chỉ được nâng thử 1 cấp trước khi nâng thật
    gp = _FakeGame(start=1)
    lp = []
    bp = _UB(gp, log=lambda l, m_: lp.append(m_), test=False, max_passes=20, now=lambda: 0.0, probe_on_scan=False)
    assert bp.run()
    tp = "\n".join(lp)
    assert "VÒNG ĐO" in tp, tp[:300]
    first_plan = tp.index("VÒNG ĐO")
    assert "nâng " in tp and tp.index("LƯỢT 2") > first_plan                       # lượt 1 chỉ đo, lượt sau mới nâng thật
    assert gp.presses > 8 and all(st_.gain is not None for st_ in bp.rows.values() if st_.active and not st_.dead), gp.presses
    # (B16) log 27/11: Ô5-trên giá 40 nhưng bước giá thật +185.8 (bot tin +8 -> lên kế hoạch 49 cấp, đo lại x10 xong chỉ co theo vé còn 17 cấp, tốn 15.4k, hiệu quả tụt 42/vé)
    _bo = UpgradeBot.__new__(UpgradeBot)
    assert _bo._n_by_cut(CostModel("linear", d=185.778, c0=40.0, base=200.0), 40.0, 103400.0, 244.0, 49) == 3     # chỉ 3 cấp đạt ngưỡng 244/vé (giá 40, 226, 412), không phải 17
    assert _bo._n_by_cut(CostModel("linear", d=8.0, c0=40.0, base=200.0), 40.0, 103400.0, 244.0, 49) == 49        # công thức +8 thì cả 49 cấp đều đạt (đúng là kế hoạch sai ban đầu)
    gw = _FakeGame(start=1, nhatam=True)
    gw.balance = {"pink": 60000.0}
    gw.start_bal = dict(gw.balance)
    for k_, r_ in gw.rows.items():
        r_.gain = 0.5 * 2200.0 / 100.0 if k_.endswith("#0") else 0.9 * 3000.0 / 100.0
    ww = gw.rows["it2#0"]
    ww.set_linear(185.778)
    ww.cost, ww.gain = 40.0, 103.4
    lw = []
    bw = _UB(gw, log=lambda l, m_: lw.append(m_), test=False, max_passes=20, now=lambda: 0.0, cost_model="auto")
    assert bw.run()
    tw = "\n".join(lw)
    assert "đo bước giá thật sau 1 cấp" in tw and "+185.778 vé/cấp" in tw, tw[:800]                                # guard giá thấp: nâng 1 cấp đo d thật thay vì ngoại suy +8
    assert "ngưỡng biên" in tw and "chỉ nâng 3/" in tw, tw[:800]                                                  # sau khi đo, cắt theo hiệu quả biên
    assert 0.0 <= gw.balance["pink"] <= 0.15 * gw.start_bal["pink"], gw.balance
    print("B16: hàng giá-40 (bước +185.8): đo d thật, cắt theo ngưỡng biên; vé còn", round(gw.balance["pink"]))
    print("selftest OK: nâng", games.presses, "lần, tăng", round(got_gain), "/ lý tưởng", round(ideal_gain), "; vé còn:", {k: round(v) for k, v in games.balance.items()})


class _FakeRow:
    def __init__(self, ticket, cost, gain, growth):
        self.ticket, self.cost, self.gain, self.growth = ticket, cost, gain, growth
        self.n = 0                              # số lần đã nâng
        self.kind, self.u0, self.a, self.h, self._lv, self.drift = None, 0.0, 0.0, 0, 0, 1.0     # công thức nghệ sĩ: cube / stair (kind None = nhân growth)

    def set_linear(self, step):
        self.kind, self.step = "linear", float(step)

    def set_artist(self, kind, u0, h=0):
        self.kind, self.u0, self.h = kind, float(u0), h
        self.a = self.cost / (u0 ** 3)

    def advance(self):
        if self.kind == "linear":                # Nhà tắm: giá cộng thêm cố định mỗi cấp
            self._lv += 1
            self.cost += self.step
            return
        if self.kind is None:
            self.cost *= self.growth * (self.drift if self.n >= 2 else 1.0)       # drift: giá thật tăng nhanh hơn số đo lúc nâng thử (test lệch x10)
            return
        self._lv += 1
        bac = self._lv if self.kind == "cube" else (self._lv + self.h) // 2
        self.cost = self.a * (self.u0 + bac) ** 3


class _FakeGame:
    """Game giả: danh sách TUYẾN TÍNH 4 ô nâng được x 2 hàng + 3 ô chưa mở ở cuối, 2 loại vé, giá tăng theo cấp, mức tăng cố định mỗi hàng. Chỉ dùng cho --selftest."""

    def __init__(self, start=0, n_locked=3, drop_next_jump=False, salt="", circular=False, artist=False, drift=1.0, nhatam=False, bad_reads=0, inflate_every=0, bad_key=0, poison_first=False):
        self.salt = salt
        self.poison_first = bool(poison_first)  # Nhà tắm: lần đọc ĐẦU TIÊN số dư bị nhầm chữ số (+300k) -> mốc theo dõi sai
        self.inflate_every, self._pg_calls = int(inflate_every), 0      # Nhà tắm: cứ mỗi k lần đọc, số dư bị đọc nhầm chữ số (cộng thêm 300k)
        self.bad_key = int(bad_key)             # số lần đọc đầu tiên sau jump() trả khoá ô lạ (banner đè khoá nhận ô)
        self.bad_reads = int(bad_reads)         # Nhà tắm: số lần đọc ngay sau khi nâng liên tiếp bị banner đè (số dư None + giá chưa cập nhật)
        self.nhatam = bool(nhatam)
        self.circular = circular                # danh sách xoay vòng (như Nuôi dưỡng Nghệ Sĩ): mũi tên luôn hiện, ô cuối bấm tiếp = về ô đầu
        self.drop_next_jump = bool(drop_next_jump)
        self.balance = {"blue": 9000.0, "pink": 3000.0}
        spec = [("blue", 100, 50, 1.05), ("blue", 200, 150, 1.08), ("blue", 60, 20, 1.03), ("blue", 300, 400, 1.10),
                ("pink", 80, 30, 1.04), ("pink", 150, 90, 1.07), ("pink", 500, 100, 1.02), ("blue", 90, 10, 1.01)]
        self.rows = {f"it{i // 2}#{i % 2}": _FakeRow(*s) for i, s in enumerate(spec)}
        for g_ in self.rows.values():
            g_.drift = drift
        if nhatam:                              # Nhà tắm: hàng trên 200+8c (giá ~2200 => cấp 250), hàng dưới 1000+40c (giá ~3000 => cấp 50)
            self.balance = {"pink": 60000.0}    # Nhà tắm chỉ có 1 loại vé
            for i, g_ in enumerate(self.rows.values()):
                g_.ticket = "pink"
                g_.set_linear(8.0 if i % 2 == 0 else 40.0)
                g_.cost = 2200.0 if i % 2 == 0 else 3000.0
        if artist:
            for i, g_ in enumerate(self.rows.values()):
                g_.set_artist("stair" if i % 2 == 0 else "cube", 70 + 3 * i if i % 2 == 0 else 22 + 9 * i, h=(i // 2) % 2)
        self.start_bal = dict(self.balance)
        self.n_open = 4
        self.n_items = self.n_open + n_locked
        self.cur = start
        self.presses = 0
        self.spent = 0.0
        self.taps = 0
        self.singles = 0                        # số lần gọi press() lẻ (nâng thử + đọc mức tăng)
        self.batch_calls = 0                    # số lần gọi press_many()
        self.x10_calls = 0                      # tổng số lần bấm x10
        self.x10_over = -1e18                   # lớn nhất của (giá x10 thật - vé dùng được) trên các khối x10 đã bấm; phải <= 0

    def _page(self):
        pg = Page(ok=True, layout=(LAYOUT_C if self.circular else (LAYOUT_B if self.nhatam else None)), key=f"{int(hashlib.md5((str(self.cur) + self.salt).encode()).hexdigest(), 16):0128b}"[:64] + "0" * (STRIP_W * STRIP_H), scale=1.0, top=(0, 0))
        if self.cur >= self.n_open:
            _tk0 = "pink" if self.nhatam else "blue"
            pg.ticket, pg.balance = _tk0, self.balance[_tk0]
            for i in (0, 1):
                pg.rows.append(RowInfo(i, 0, 0, 1, 1, False, 69e6, None))
            return pg
        pg.ticket = self.rows[f"it{self.cur}#0"].ticket
        pg.balance = self.balance[pg.ticket]
        bad = self.nhatam and self.bad_reads > 0
        if bad:
            self.bad_reads -= 1
            pg.balance = None
        self._pg_calls += 1
        if self.nhatam and self.poison_first and self._pg_calls == 1 and pg.balance is not None:
            pg.balance += 300000.0
        if self.nhatam and self.inflate_every and self._pg_calls % self.inflate_every == 0 and pg.balance is not None:
            pg.balance += 300000.0
        for i in (0, 1):
            g = self.rows[f"it{self.cur}#{i}"]
            pg.rows.append(RowInfo(i, 0, 0, 1, 1, True, (g.cost - 2 * g.step) if bad else g.cost, g.cost <= self.balance[g.ticket]))
        return pg

    def page(self):
        return self._page()

    def next_item(self, pg, step=1):
        self.taps += 1
        n = self.cur + step
        if self.circular:
            self.cur = n % self.n_items
            return self._page()
        if n < 0 or n >= self.n_items:
            return None
        self.cur = n
        return self._page()

    def go_edge(self, pg, step=-1):
        taps = (self.cur if step < 0 else self.n_items - 1 - self.cur)
        self.cur = 0 if step < 0 else self.n_items - 1
        self.taps += taps
        return self._page(), taps

    def jump(self, pg, step, n):
        if self.drop_next_jump:                 # mô phỏng bấm liên tục bị nuốt 1 lần bấm
            self.drop_next_jump = False
            n -= 1
        self.taps += n
        self.cur = (self.cur + step * n) % self.n_items if self.circular else max(0, min(self.n_items - 1, self.cur + step * n))
        pg_ = self._page()
        if self.bad_key > 0:
            self.bad_key -= 1
            pg_.key = f"{int(hashlib.md5(('banner' + str(self.cur)).encode()).hexdigest(), 16):0128b}"[:64] + "0" * (STRIP_W * STRIP_H)
        return pg_

    def _peek10(self, g):
        cost0, lv0, n0, tot = g.cost, g._lv, g.n, 0.0
        for _ in range(10):
            tot += g.cost
            g.advance()
            g.n += 1
        g.cost, g._lv, g.n = cost0, lv0, n0
        return tot

    supports_guard = True
    glitch = 0                                  # số lần press_many trả khung đọc sai (vé 'vàng', giá 295) rồi mới đúng

    def press_many(self, pg, idx, k10=0, k1=0, guard=None):
        self.batch_calls += 1
        g = self.rows[f"it{self.cur}#{idx}"]
        if guard is not None and k10 > 0:
            j = 0
            while True:
                guard.j = j
                if j >= guard.k10:
                    break
                p10_ = self._peek10(g)
                if not guard.check(j, p10_, self.balance[g.ticket]):
                    break
                self.x10_over = max(self.x10_over, p10_ - (self.balance[g.ticket] - 0.05 * self.start_bal[g.ticket]))    # khối x10 sắp bấm vượt phần vé dùng được bao nhiêu
                for _ in range(10):
                    if g.cost > self.balance[g.ticket]:
                        break
                    self.balance[g.ticket] -= g.cost
                    self.spent += g.cost
                    g.advance()
                    g.n += 1
                    self.presses += 1
                j += 1
                self.x10_calls += 1
            guard.j = j
            k1 = 0 if guard.stopped else guard.k1
            guard.k1_done = k1
            k10 = 0
        self.x10_calls += k10
        res = self._press_many_core(g, k10, k1)
        if self.glitch > 0:
            self.glitch -= 1
            bad = self._page()
            bad.ticket = "vàng"
            for r_ in bad.rows:
                r_.cost = 295.0
            return bad
        return res

    def _press_many_core(self, g, k10, k1):
        for _ in range(10 * k10 + k1):
            if g.cost > self.balance[g.ticket]:
                break
            self.balance[g.ticket] -= g.cost
            self.spent += g.cost
            g.advance()
            g.n += 1
            self.presses += 1
        return self._page()

    def press(self, pg, idx):
        self.singles += 1
        g = self.rows[f"it{self.cur}#{idx}"]
        if g.cost > self.balance[g.ticket]:
            return self._page(), None
        self.balance[g.ticket] -= g.cost
        self.spent += g.cost
        g.advance()
        g.n += 1
        self.presses += 1
        return self._page(), g.gain


class _DuyenGame:
    """Game giả màn Duyên Phận: 3 nghệ sĩ xoay vòng, mỗi người 2 hàng + xu RIÊNG, không x10, giá theo công thức (lệch `eps`), hiện 4 chữ số có nghĩa. Chỉ dùng cho --selftest."""
    supports_guard = False

    class _Row:
        def __init__(self, row, level, gain, eps):
            self.row, self.level, self.gain, self.eps, self.n = row, level, gain, eps, 0
            self.cost = self._c()

        def _c(self):
            return float(f"{_duyen_price(self.row, self.level) * (1 + self.eps):.4g}")

        def advance(self):
            self.level += 1
            self.cost = self._c()

    def __init__(self, eps=0.0):
        spec = [(171, 47, 291.9e3, 156.1e3, 1.74e6), (291, 131, 1.0e6, 0.5e6, 15.16e6), (200, 80, 420e3, 260e3, 4.0e6)]
        self.art = [{"rows": [self._Row(0, lu, gu, eps), self._Row(1, ld, gd, eps)], "bal": bal, "bal0": bal} for lu, ld, gu, gd, bal in spec]
        self.cur, self.n_items, self.x10_calls, self.presses, self.spent = 0, len(spec), 0, 0, [0.0] * len(spec)

    def _page(self):
        a = self.art[self.cur]
        pg = Page(ok=True, layout=LAYOUT_D, scale=1.0, key=f"{int(hashlib.md5(str(self.cur).encode()).hexdigest(), 16):0128b}"[:64] + "0" * (STRIP_W * STRIP_H))
        pg.ticket, pg.balance = DUYEN_TICKET, a["bal"]
        for i, g in enumerate(a["rows"]):
            pg.rows.append(RowInfo(i, 0, 0, 1, 1, True, g.cost, g.cost <= a["bal"]))
        return pg

    def page(self):
        return self._page()

    def next_item(self, pg, step=1):
        self.cur = (self.cur + step) % self.n_items
        return self._page()

    def go_edge(self, pg, step=-1):
        self.cur = 0 if step < 0 else self.n_items - 1
        return self._page(), 1

    def jump(self, pg, step, n):
        self.cur = (self.cur + step * n) % self.n_items
        return self._page()

    def _tap(self, idx):
        a = self.art[self.cur]
        g = a["rows"][idx]
        if g.cost > a["bal"]:
            return False
        a["bal"] -= g.cost
        self.spent[self.cur] += g.cost
        g.advance()
        g.n += 1
        self.presses += 1
        return True

    def press(self, pg, idx):
        g = self.art[self.cur]["rows"][idx]
        ok = self._tap(idx)
        return self._page(), (g.gain if ok else None)

    def press_many(self, pg, idx, k10=0, k1=0, guard=None):
        self.x10_calls += k10
        for _ in range(10 * k10 + k1):
            if not self._tap(idx):
                break
        return self._page()


class _SlipDuyenGame(_DuyenGame):
    """Game giả Duyên Phận làm hỏng điều hướng: `late` = lần bấm mũi tên đầu tiên báo 'không đổi ô' (None) nhưng ô thật đổi trễ;
    `overshoot` = lần bấm mũi tên đầu tiên SAU khi đã nâng >= 6 lần nhảy 2 ô thay vì 1 (bot tưởng sang ô kế nhưng màn hình ở ô khác)."""

    def __init__(self, late=False, overshoot=False):
        super().__init__(0.0)
        self.late, self.overshoot, self._slipped, self._late_done = late, overshoot, False, False

    def next_item(self, pg, step=1):
        if self.late and not self._late_done:
            self._late_done = True
            self.cur = (self.cur + step) % self.n_items
            return None
        if self.overshoot and not self._slipped and self.presses >= 6:
            self._slipped = True
            self.cur = (self.cur + step) % self.n_items
        return super().next_item(pg, step)


def _selftest_slip():
    """Bản 19: điều hướng hỏng (ô đổi trễ / nhảy quá 1 ô) thì bot KHÔNG nâng nhầm nghệ sĩ: mỗi nghệ sĩ chỉ tiêu xu của chính họ (<= 95%), và có cảnh báo."""
    for kw, need in (({"late": True}, "đổi ô chậm"), ({"overshoot": True}, "đi tới đúng ô")):
        g = _SlipDuyenGame(**kw)
        lg: List[str] = []
        b = UpgradeBot(g, log=lambda l, m: lg.append(m), test=False, max_passes=20, now=lambda: 0.0, probe_on_scan=True, resume=False, per_item=False)
        ok = b.run()
        txt = "\n".join(lg)
        assert need in txt, (kw, txt[-800:])
        for i, a in enumerate(g.art):
            assert a["bal"] >= 0 and g.spent[i] <= 0.9999 * a["bal0"], (kw, i, g.spent[i], a["bal0"])
        if kw.get("overshoot"):
            assert g._slipped
        assert ok or "dừng" in txt
    print("selftest điều hướng hỏng OK (không nâng nhầm nghệ sĩ)")


def _selftest_duyen():
    """Duyên Phận chạy trọn: không bấm x10, xu từng nghệ sĩ không bị tiêu quá (chừa 5%), thu nhập >= 97% mức tối ưu tính riêng từng nghệ sĩ, chịu được giá lệch công thức."""
    for eps in (0.0, 0.0015, -0.004):
        g = _DuyenGame(eps)
        lg: List[str] = []
        b = UpgradeBot(g, log=lambda l, m: lg.append(m), test=False, max_passes=20, now=lambda: 0.0, probe_on_scan=True, resume=False)
        assert b.run(), "\n".join(lg)[-600:]
        assert g.x10_calls == 0
        assert sum(1 for m in lg if "kế hoạch nâng" in m and "LƯỢT Ô" in m) >= len(g.art), "bản 18: mỗi nghệ sĩ phải được nâng NGAY lúc quét tới"
        assert not any(m.startswith("--- LƯỢT 1:") for m in lg) or g.presses > 0
        ideal = got = 0.0
        for i, a in enumerate(g.art):
            assert a["bal"] >= 0 and g.spent[i] <= 0.9999 * a["bal0"], (i, g.spent[i], a["bal0"])
            a2 = _DuyenGame(eps).art[i]
            rows = [PlanRow(f"{i}#{j}", "t", r.cost, r.gain, 1.0, True, CostModel("duyen", u=_duyen_level(j, r.cost), row=j, c0=r.cost)) for j, r in enumerate(a2["rows"])]
            cnt, _cut = plan_upgrades(rows, {"t": a2["bal0"] * 0.95})
            ideal += sum(cnt.get(f"{i}#{j}", 0) * r.gain for j, r in enumerate(a2["rows"]))
            got += sum(r.n * r.gain for r in a["rows"])
        assert got >= 0.97 * ideal, (eps, got, ideal)
    g2 = _DuyenGame(0.0)
    lg2: List[str] = []
    b2 = UpgradeBot(g2, log=lambda l, m: lg2.append(m), test=False, max_passes=20, now=lambda: 0.0, probe_on_scan=True, resume=False, per_item=False)
    assert b2.run() and not any("LƯỢT Ô" in m for m in lg2)                  # per_item=False: kiểu cũ (quét hết rồi lập kế hoạch chung)
    g1 = _DuyenGame(0.0)
    b1 = UpgradeBot(g1, log=lambda l, m: None, test=False, max_passes=20, now=lambda: 0.0, probe_on_scan=True, resume=False)
    assert b1.run()
    inc1 = sum(r.n * r.gain for a in g1.art for r in a["rows"])
    inc2 = sum(r.n * r.gain for a in g2.art for r in a["rows"])
    assert inc1 >= 0.99 * inc2, (inc1, inc2)                                   # nâng ngay từng nghệ sĩ không kém kiểu cũ
    print(f"selftest Duyên Phận OK: {g.presses} lần nâng, thu nhập {got / ideal:.1%} mức tối ưu")


def _selftest_v20():
    """Bản 20: công thức Duyên Phận mới khớp ảnh; đọc lại giá x10 khi nghi sai; x10 vô lý -> bấm lẻ; phục hồi khi mất cửa sổ; số dư tăng vô lý bị bỏ; Duyên Phận nâng nửa."""
    import types
    # (1) công thức Duyên Phận khớp điểm thật (ảnh 29/11 + số liệu 27/11), sai <= 1%
    tren = [(27, 7440), (47, 16980), (61, 27000), (151, 233300), (173, 358100), (214, 759300), (244, 1.28e6), (261, 1.7e6), (291, 2.81e6)]
    duoi = [(6, 9160), (7, 10100), (40, 65410), (58, 122800), (82, 245400), (105, 434100), (131, 773200), (151, 1.16e6), (169, 1.65e6)]
    for r_, pts in ((0, tren), (1, duoi)):
        for L_, p_ in pts:
            assert abs(_duyen_price(r_, L_) / p_ - 1.0) <= 0.01, (r_, L_, p_, _duyen_price(r_, L_))
            assert abs(_duyen_level(r_, p_) - L_) < 0.6, (r_, L_, _duyen_level(r_, p_))
    assert all(_duyen_price(r_, L_ + 1) > _duyen_price(r_, L_) for r_ in (0, 1) for L_ in range(1, 600))
    # (2) giá x10 đọc sai: đọc lại ra số đúng -> bấm theo kế hoạch; đọc sai mãi + vô lý -> bấm lẻ đủ số cấp
    lg: List[str] = []
    bot = UpgradeBot(_FakeGame(), log=lambda l, m: lg.append(m), test=False, now=lambda: 0.0)
    st = RowState("1#0", "1", 0, ticket="blue", pos=1)
    m = CostModel("geo", g=1.009)
    p_ok = m.sum(1100.0, 10)                                                     # ~11.5k
    gd = _X10Guard(bot, st, m, 1100.0, 1e6, 30, 3, 0, 0.05)
    seq = [(2400.0, 1e6), (p_ok, 1e6)]
    fake = types.SimpleNamespace(sleep=lambda s: None, _peek_x10=lambda pg, idx: seq.pop(0) if seq else (p_ok, 1e6))
    p10, b_ = AdbUI._peek_x10_checked(fake, None, 0, 0, gd)
    assert abs(p10 / p_ok - 1) < 1e-9 and gd.check(0, p10, b_) and not gd.stopped and gd.k10 == 3, (p10, gd.k10, lg[-2:])
    gd2 = _X10Guard(bot, st, m, 1100.0, 1e6, 30, 3, 0, 0.05)
    fake2 = types.SimpleNamespace(sleep=lambda s: None, _peek_x10=lambda pg, idx: (2400.0, 1e6))
    p10, b_ = AdbUI._peek_x10_checked(fake2, None, 0, 0, gd2)
    assert p10 == 2400.0 and gd2.check(0, p10, b_) is False and gd2.fallback and gd2.k10 == 0 and gd2.k1 == 30 and not gd2.stopped, (gd2.k10, gd2.k1)
    # (3) mất cửa sổ sau khi nâng: chờ đọc lại, không bỏ hàng
    class _Lost(_FakeGame):
        lost = 1
        sleep = staticmethod(lambda s: None)

        def press_many(self, pg, idx, k10=0, k1=0, guard=None):
            res = super().press_many(pg, idx, k10, k1, guard)
            if self.lost > 0:
                self.lost -= 1
                bad = self._page()
                bad.ok = False
                return bad
            return res
    gl, gn = _Lost(start=1), _FakeGame(start=1)
    ll: List[str] = []
    bl = UpgradeBot(gl, log=lambda l, m_: ll.append(m_), test=False, max_passes=20, now=lambda: 0.0)
    bn = UpgradeBot(gn, log=lambda l, m_: None, test=False, max_passes=20, now=lambda: 0.0)
    assert bl.run() and bn.run()
    assert any("đọc lại được trang" in x for x in ll), "\n".join(ll)[-500:]
    assert not any(s_.dead for s_ in bl.rows.values()) and gl.presses >= 0.97 * gn.presses, (gl.presses, gn.presses)
    # (4) số dư vé TĂNG vô lý bị bỏ ở màn hình không phải Nhà tắm; giảm thì nhận; số lệch lặp lại nhất quán 2 lần thì nhận làm mốc mới
    lb: List[str] = []
    b4 = UpgradeBot(_FakeGame(), log=lambda l, m_: lb.append(m_), test=False, now=lambda: 0.0)
    b4.balances["blue"] = 1000.0
    pg_ = Page(ok=True)
    pg_.balance = 9000.0
    b4._sanitize_balance(pg_, tk="blue")
    assert pg_.balance is None and b4.balances["blue"] == 1000.0
    pg_.balance = 700.0
    b4._sanitize_balance(pg_, tk="blue")
    assert pg_.balance == 700.0 and b4.balances["blue"] == 700.0
    for _ in range(2):
        pg_.balance = 5000.0
        b4._sanitize_balance(pg_, tk="blue")
    assert b4.balances["blue"] == 5000.0
    # (5) Duyên Phận nâng nửa rồi đọc lại xu/giá (mức tăng không đo lại)
    for eps in (0.0, 0.004, -0.004):
        gdu = _DuyenGame(eps)
        ld: List[str] = []
        bd = UpgradeBot(gdu, log=lambda l, m_: ld.append(m_), test=False, max_passes=20, now=lambda: 0.0, probe_on_scan=True, resume=False)
        assert bd.run()
        assert any("nâng NỬA kế hoạch" in x for x in ld), eps
        assert all(gdu.spent[i] <= 0.9999 * a["bal0"] for i, a in enumerate(gdu.art)), eps
    # (7) số dư SAU khi nâng bị đọc sai (tụt vô lý) trong khi giá sau nâng vẫn khớp: đọc lại, không tin số sai
    class _BadBal(_FakeGame):
        bad = 2

        def press_many(self, pg, idx, k10=0, k1=0, guard=None):
            res = super().press_many(pg, idx, k10, k1, guard)
            if self.bad > 0 and res is not None and res.balance and (10 * k10 + k1) >= 3:
                self.bad -= 1
                res.balance = res.balance * 0.3
            return res
    gb, gc = _BadBal(start=1), _FakeGame(start=1)
    lb2: List[str] = []
    bb = UpgradeBot(gb, log=lambda l, m_: lb2.append(m_), test=False, max_passes=20, now=lambda: 0.0)
    bc = UpgradeBot(gc, log=lambda l, m_: None, test=False, max_passes=20, now=lambda: 0.0)
    assert bb.run() and bc.run()
    assert any("coi là đọc sai" in x for x in lb2), "\n".join(lb2)[-600:]
    assert not any("huỷ phần còn lại" in x for x in lb2[:40]) and gb.presses >= 0.95 * gc.presses, (gb.presses, gc.presses)
    # (6) giọng hát: công thức nghệ sĩ tuyệt đối (số liệu 29/11): tổng 10 cấp từ cấp 242 (giá 180.2k, cấp kế đổi giá) = 1.89tr; hàng dưới x10 từ cấp 102 = 30.85tr
    uf = UpgradeBot._artist_formula_u("stair", 180200.0)
    assert uf is not None and abs(CostModel("stair", u=uf, same_left=0).sum(180200.0, 10) / 1.89e6 - 1.0) < 0.03, uf
    ud = UpgradeBot._artist_formula_u("cube", 2.7e6)
    assert ud is not None and abs(CostModel("cube", u=ud).sum(2.7e6, 10) / 30.85e6 - 1.0) < 0.03, ud
    assert UpgradeBot._artist_formula_u("cube", 300.0) is None and UpgradeBot._artist_formula_u("stair", 200.0) is None   # giá quá thấp: không áp dụng
    print("selftest bản 20 OK: công thức Duyên Phận, đọc lại giá x10, bấm lẻ khi x10 vô lý, phục hồi cửa sổ, số dư vô lý, Duyên Phận nâng nửa")


def _selftest_v24():
    """Bản 24: tái hiện 6 lỗi từ log 23/12 (mỗi ca đều hỏng trên bản 23)."""
    import shutil
    import tempfile
    quiet = lambda l, m: None

    def mkbot(game, **kw):
        lg: List[str] = []
        kw.setdefault("max_passes", 20)
        b = _UB(game, log=lambda l, m: lg.append(m), test=False, now=lambda: 0.0, **kw)
        return b, lg

    # (1) ~277tr bị đọc thành 2tr: đọc lại, không nhận, vẫn nâng vé hồng
    class _Tiny(_FakeGame):
        first_bad, bad_after, calls = 0, 10 ** 9, 0      # lỗi ngay lần đầu thấy vé hồng / lỗi MÃI sau k lần đọc đúng

        def _page(self):
            pg = super()._page()
            if pg.ticket == "pink" and self.cur == 2:           # ô 3: cả 2 hàng cùng vé hồng
                self.calls += 1
                if self.calls <= self.first_bad or self.calls > self.bad_after:
                    pg.balance = 2.0
            return pg
    ref, _ = mkbot(_FakeGame(start=1))
    assert ref.run()
    for first_bad, bad_after in ((3, 10 ** 9), (0, 4)):
        g = _Tiny(start=1)
        g.first_bad, g.bad_after = first_bad, bad_after
        b, lg = mkbot(g)
        assert b.run()
        assert b.balances["pink"] > 2.0 and g.presses == ref.presses, ("số dư 2 bị nhận", first_bad, bad_after, b.balances, g.presses, ref.presses)
        assert any("đọc lại" in x for x in lg)
    #     ... và ở bước kiểm giá x10
    b, lg = mkbot(_FakeGame())
    st = RowState("1#0", "1", 0, ticket="blue", pos=1, gain=50.0)
    m = CostModel("geo", g=1.009)
    gd = _X10Guard(b, st, m, 100.0, 277000.0, 20, 2, 0, 0.05)
    b.balances["blue"] = b.start_balances["blue"] = 277000.0
    assert gd.bal_suspect(0, 2.0) and not gd.bal_suspect(0, 277000.0)
    assert gd.check(0, m.sum(100.0, 10), 2.0) and not gd.stopped, lg
    reads = [(m.sum(100.0, 10), 2.0), (m.sum(100.0, 10), 277000.0)]
    import types
    fake = types.SimpleNamespace(sleep=lambda s: None, _peek_x10=lambda pg, idx: reads.pop(0))
    assert AdbUI._peek_x10_checked(fake, None, 0, 0, gd)[1] == 277000.0

    # (2) không sang được ô khi đang nâng / đo
    class _Stuck(_FakeGame):
        fail = 0
        late = False                                     # True: thực ra đã sang nhưng trả None (đổi ô chậm)

        def next_item(self, pg, step=1):
            if self.fail > 0 and self.presses > 0 and self.cur == 1 and step > 0:
                self.fail -= 1
                if self.late:
                    super().next_item(pg, step)
                return None
            return super().next_item(pg, step)
    for late in (False, True):
        g = _Stuck(start=0)
        g.fail, g.late = (1 if late else 3), late
        b, lg = mkbot(g, probe_on_scan=False)
        assert b.run() and not b.unfinished and g.presses == ref.presses, (late, b.unfinished, g.presses)

    class _Dead(_FakeGame):
        def next_item(self, pg, step=1):
            if step > 0 and self.cur == 1 and self.dead_now:
                return None
            return super().next_item(pg, step)
        dead_now = False
    g = _Dead(start=0)
    lg = []

    def lg_(l, m_):
        lg.append(m_)
        if "QUÉT XONG" in m_:
            g.dead_now = True
    b = _UB(g, log=lg_, test=False, probe_on_scan=False, now=lambda: 0.0)
    assert b.run() is False and "không sang được ô" in b.unfinished and any("CHƯA XONG" in x and "Vé chưa dùng" in x for x in lg), lg[-4:]

    # (3) số dư đầu lượt đọc sai 1 lần (102.4tr thành 402.4tr) -> phải 2 lần khớp mới chốt
    class _BadStart(_FakeGame):
        calls = 0

        def _page(self):
            pg = super()._page()
            self.calls += 1
            if self.calls == 2:                                  # đúng trang đầu tiên bot dùng làm mốc (sau khi về ô đầu)
                pg.balance += 300000.0
            return pg
    b, lg = mkbot(_BadStart(start=0))
    assert b.run() and b.start_balances["blue"] == 9000.0, b.start_balances

    # (4) chạy thật lưu mức tăng; lần sau (kể cả mở ở ô khác, danh sách xoay vòng) không nâng thử lại
    td = tempfile.mkdtemp()
    try:
        sf = os.path.join(td, "state__{tab}.json")
        for start in (0, 2):
            g = _FakeGame(start=start, circular=True, n_locked=0)
            b, lg = mkbot(g, state_file=sf)
            assert b.run()
            if start:
                assert g.singles == 0 and b.adopted == 8, (g.singles, b.adopted)
        assert len(glob.glob(os.path.join(td, "*.json"))) == 1, os.listdir(td)

        class _A:
            device_id = "emu-1"
        assert _state_path(_A(), {"test": False}) and _state_path(_A(), {"test": False, "state_file": ""}) is None
    finally:
        shutil.rmtree(td, ignore_errors=True)

    # (5) Duyên Phận: xu giảm đúng dự tính nhưng hàng KHÔNG bấm đọc tụt giá -> vẫn phải tính là đã nâng
    class _OtherRowLow(_DuyenGame):
        other, low = None, False

        def _lower(self, pg):
            if self.low and pg is not None:
                r = pg.row(self.other)
                r.cost = r.cost * 0.5
            return pg

        def press_many(self, pg, idx, k10=0, k1=0, guard=None):
            res = super().press_many(pg, idx, k10, k1, guard)
            self.other, self.low = 1 - idx, True
            return self._lower(res)

        def page(self):
            return self._lower(super().page())

        def next_item(self, pg, step=1):
            self.low = False
            return super().next_item(pg, step)
    g = _OtherRowLow()
    lg = []
    b = UpgradeBot(g, log=lambda l, m_: lg.append(m_), test=False, max_passes=20, now=lambda: 0.0, resume=False)
    assert b.run()
    assert not any(re.search(r"nâng 0/[1-9]", x) or "vẫn vô lý" in x for x in lg), [x for x in lg if "vô lý" in x or "nâng 0" in x][:3]

    # (6) hàng bị bỏ qua phải có lý do
    g = _FakeGame(start=0, nhatam=True)
    g.balance = {"pink": 100.0}
    b, lg = mkbot(g, cost_model="auto")
    b.run()
    assert any("BỎ QUA, không nâng - " in x for x in lg) and any(x.strip().startswith("Không nâng Ô") for x in lg), lg[-8:]
    b, lg = mkbot(_FakeGame(), cost_model="ruong")
    st = RowState("1#0", "1", 0, ticket="blue", pos=1, gain=50.0, cost=100.0, active=True)
    b.rows[st.key], b.balances["blue"], b._pass_stat = st, 10.0, {st.key: {"n": 3, "done": 0, "spent": 0.0, "gain": 0.0}}
    b._press_batch(Page(ok=True, ticket="blue", balance=10.0, rows=[RowInfo(0, 0, 0, 1, 1, True, 100.0, False)]), st, 3)
    assert "không đủ giá" in b._pass_stat[st.key]["why"], lg
    print("selftest bản 24 OK: số dư tụt bất thường, không sang được ô, số dư đầu lượt, lưu mức tăng, Duyên Phận, lý do bỏ qua")


def _selftest_v26():
    """Bản 26: số từ log 28/12."""
    def img(text, icon=False):
        im = np.full((46, 120, 3), (215, 238, 250), np.uint8)
        cv2.putText(im, text, (20, 31), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (90, 125, 60), 2, cv2.LINE_AA)
        return im
    for v in ("750", "860", "1000", "1560", "3400"):
        assert read_int_price(img(v)) == float(v), (v, read_int_price(img(v)))
    assert read_int_price(img("23.8k")) is None
    ui = AdbUI.__new__(AdbUI)
    pg = Page(rows=[RowInfo(1, 0, 0, 1, 1, True, 3161.0, True)])
    pg.ok, pg.layout = True, LAYOUT_B
    assert ui._fix_prices(pg).rows[0].cost == 3160.0                  # 0 đọc thành 1
    bot = UpgradeBot.__new__(UpgradeBot)
    bot.cost_growth, bot.layout, bot.cost_model, bot.rows = None, LAYOUT_A, "auto", {}
    st = RowState.__new__(RowState)
    st.idx, st.growth, st.growth_precise, st.artist, st.stair = 1, 1.0026, True, False, False
    assert bot._growth_of(st) >= 1.0085
    st.growth = 1.0103
    assert abs(bot._growth_of(st) - 1.0103) < 1e-12
    print("selftest bản 26 OK: giá số nguyên Nhà tắm, 3161->3160, hệ số ruộng đo sai")


def _selftest_v25():
    """Bản 25: mỗi lỗi trong danh sách 28/12 1 ca, dùng số trong log."""
    import shutil
    import tempfile
    lg: List[str] = []
    log = lambda l, m: lg.append(m)

    def bot(game=None, **kw):
        return UpgradeBot(game or _FakeGame(), log=log, test=False, now=lambda: 0.0, **kw)

    dark = np.full((1280, 720, 3), 80, np.uint8)
    light = np.full((1280, 720, 3), 230, np.uint8)

    class _Adb:
        def __init__(self, frames):
            self.frames, self.taps = list(frames), []

        def screencap_fast(self):
            return self.frames.pop(0) if len(self.frames) > 1 else self.frames[0]

        def tap_px(self, x, y):
            self.taps.append((round(x), round(y)))

    # (1) sai cửa sổ: thử mở lại bằng open_taps rồi mới đọc; không cấu hình thì KHÔNG bấm bừa
    for taps, want in (([], []), ([[100, 200]], [(100, 200)])):
        adb = _Adb([light])
        ui = AdbUI(adb, log=log, sleep=lambda s: None)
        ui.open_taps = taps
        ui.open_window()
        assert adb.taps == want, (taps, adb.taps)

    class _Wrong(_FakeGame):
        opened = False

        def page(self):
            return super().page() if self.opened else None

        def open_window(self):
            self.opened = True
            return self.page()
    assert bot(_Wrong()).run()

    # (2)+(6) 'Cách Nhận': đóng X trước khi xét ô x10; dừng riêng loại vé đó, loại khác vẫn nâng
    adb = _Adb([dark, light])
    ui = AdbUI(adb, log=log, sleep=lambda s: None)
    _fr, closed = ui._close_popup(adb.screencap_fast())
    assert closed and ui.shortage and adb.taps == [(663, 252)], adb.taps

    class _Short(_FakeGame):
        shortage = False

        def press_many(self, pg, idx, k10=0, k1=0, guard=None):
            if self.rows[f"it{self.cur}#{idx}"].ticket == "blue":
                self.shortage = True
                return self._page()
            return super().press_many(pg, idx, k10, k1, guard)
    g = _Short()
    b = bot(g, cost_model="ruong")
    assert b.run() and b.short_tickets == {"blue"}, b.short_tickets
    assert g.balance["pink"] < 0.3 * 3000 and g.balance["blue"] > 5000, g.balance

    # (3) 147.9tr đọc thành 1.479tỷ
    for layout, tk in ((LAYOUT_A, "blue"), (LAYOUT_B, NHATAM_TICKET), (LAYOUT_C, "nuoiduong:green"), (LAYOUT_D, DUYEN_TICKET + "1")):
        b = bot()
        b.layout = layout
        b.balances[tk] = 147.9e6
        b._spent_tk.add(tk)
        for v, want in ((1.479e9, 147.9e6), (900e6, None), (900e6, None), (900e6, None)):
            pg = Page(ok=True, balance=v)
            b._sanitize_balance(pg, 0.0, tk=tk, strict_drop=True)
            assert pg.balance == want and b.balances[tk] == 147.9e6, (layout.id, v, pg.balance, b.balances[tk])
    b = bot()                                              # mốc ĐẦU bị mất dấu chấm: 2 lần đọc đúng liền thì sửa
    b.balances["blue"] = 1.479e9
    b._bal_confirmed.add("blue")
    for _ in range(2):
        b._sanitize_balance(Page(ok=True, balance=147.9e6), 0.0, tk="blue")
    assert b.balances["blue"] == 147.9e6

    # (4) giá đọc sai theo log
    for good, bad, layout in ((1570, 170, LAYOUT_B), (580, 380, LAYOUT_A), (16000, 896000, LAYOUT_A), (44600, 446000, LAYOUT_A),
                              (2.52e6, 252e6, LAYOUT_A), (1.6e6, 16, LAYOUT_A), (49400, 29400, LAYOUT_A), (580, 70, LAYOUT_B), (580, 40, LAYOUT_B)):
        b = bot()
        b.layout = layout
        st = RowState("1#0", "1", 0, ticket="blue", pos=1)
        assert b._price_suspect(st, bad, good), (good, bad)
        assert not b._price_suspect(st, good, good), good
    for idx_, bad in ((0, 170.0), (0, 70.0), (0, 40.0), (1, 580.0)):     # nhỏ hơn giá gốc: bỏ ngay ở lớp đọc màn hình
        fp = Page(ok=True, layout=LAYOUT_B, rows=[RowInfo(idx_, 0, 0, 1, 1, True, bad, True)])
        assert AdbUI._fix_prices(None, fp).rows[0].cost is None, bad

    # (4b) Nhà tắm 380 (thật 580): sau 1 cấp giá thành 588 (+208 thay vì +8) -> không học bước giá giả
    class _Low(_FakeGame):
        first = True

        def _page(self):
            pg = super()._page()
            if self.cur == 0 and self.first:
                pg.rows[0].cost = 380.0
            return pg

        def press(self, pg, idx):
            if self.cur == 0 and idx == 0:
                self.first = False
            return super().press(pg, idx)
    g = _Low(nhatam=True)
    g.rows["it0#0"].cost = 580.0
    b = bot(g)
    assert b.run()
    assert not b.rows["1#0"].d or _step_ok(0, b.rows["1#0"].d), b.rows["1#0"].d
    assert b.rows["1#0"].cost >= 588.0, b.rows["1#0"].cost
    b = bot()                                              # đọc lại được thì dùng số đúng; không được thì không lấy số cao vô lý
    pg = b.ui.page()
    st = RowState("1#0", "1", 0, ticket="blue", pos=1)
    r = pg.row(0)
    r.cost = 896000.0
    b._check_price(pg, r, st, 100.0 * 160)
    assert r.cost is None, r.cost
    r.cost = 896000.0
    b._check_price(pg, r, st, 16000.0, saved=True)
    assert r.cost is None
    r.cost = 16000.0                                       # giá LƯU sai (896k) không được chép đè số đang đọc
    b._check_price(pg, r, st, 896000.0, saved=True)
    assert r.cost is None
    r.cost = 40.0
    b._check_price(pg, r, st, 100.0)
    assert r.cost == 100.0, r.cost

    # (5) số dư 47.54tr, mức trừ nhỏ không hiện -> không dừng x10
    b = bot()
    b.balances["blue"] = b.start_balances["blue"] = 47.54e6
    st = RowState("1#0", "1", 0, ticket="blue", pos=1, gain=50.0)
    m = CostModel("geo", g=1.009)
    gd = _X10Guard(b, st, m, 2000.0, 47.54e6, 30, 3, 0, 0.05)
    assert gd.check(0, m.sum(2000.0, 10), 47.54e6)
    assert gd.check(1, m.sum(2000.0, 20) - m.sum(2000.0, 10), 47.54e6) and not gd.stopped
    gd = _X10Guard(b, st, m, 2000.0, 100000.0, 30, 3, 0, 0.05)      # số dư nhỏ: vẫn phải bắt được
    b.balances["blue"] = 100000.0
    gd.exact = True
    assert not gd.check(1, m.sum(2000.0, 20) - m.sum(2000.0, 10), 100000.0) and gd.stopped

    # (7) file kết quả không đánh số theo thứ tự chạy
    td = tempfile.mkdtemp()
    try:
        b = bot(state_file=os.path.join(td, "s__{tab}.json"))
        b.layout = LAYOUT_B
        k4, k1 = "1" * 64 + "a" * (STRIP_W * STRIP_H), "0" * 64 + "2" * (STRIP_W * STRIP_H)
        assert b._tab_pick(k4) != b._tab_pick(k1) and b._tab_pick(k4) == b._tab_pick(k4)
        b.tab_name = "tam nam 4"
        assert b._tab_pick(k4) == "nhatam_tam-nam-4"
    finally:
        shutil.rmtree(td, ignore_errors=True)

    # (9) hàng từng mở mà thiếu vé không ghi 'chưa mở'
    lg.clear()
    b = bot()
    b.rows["1#0"] = RowState("1#0", "1", 0, ticket="blue", pos=1, cost=100.0, affordable=False, was_active=True)
    b._table()
    assert any("thiếu vé" in x for x in lg) and not any("chưa mở" in x for x in lg), lg

    # (11) tổng kết đọc lại số thật
    lg.clear()
    g = _FakeGame()
    b = bot(g)
    b.presses, b.balances["blue"], b.start_balances["blue"] = 1, 500000.0, 500000.0
    g.balance["blue"] = 120000.0
    b._summary()
    assert b.balances["blue"] == 120000.0 and any("vừa đọc lại" in x for x in lg), lg
    print("selftest bản 25 OK: mở lại cửa sổ, 'Cách Nhận', số dư tăng, giá sai, vé 47.54tr, tên file phòng, bảng thiếu vé, tổng kết")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    if sys.argv[1] == "--selftest":
        _selftest()
        _selftest_duyen()
        _selftest_slip()
        _selftest_v20()
        _selftest_v24()
        _selftest_v25()
        _selftest_v26()
        sys.exit(0)
    scale = 1.0 if "--crop" in sys.argv else None            # ảnh bị cắt (không phải khung đầy đủ) thì nút vẫn đúng cỡ gốc -> scale 1
    img = _imread(sys.argv[1])
    pg = read_page(img, scale)
    print(f"ok={pg.ok} khoá={pg.key[:12]} vé={pg.ticket} số dư={format_amount(pg.balance)}")
    for r in pg.rows:
        print(f"  hàng {r.idx}: nút ({r.x},{r.y}) {'XANH-bấm được' if r.active else 'XÁM'} giá={format_amount(r.cost)} "
              f"{'đủ vé' if r.affordable else ('THIẾU vé' if r.affordable is False else '?')}")
    if pg.top:
        box = _box(img, pg.top, GAIN_BOX, pg.scale)
        if box is not None:
            g, t, raw = read_gain(box)
            print(f"  dòng mức tăng: tăng={format_amount(g)} tổng={format_amount(t)} thô={raw[:60]}")
