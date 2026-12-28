# -*- coding: utf-8 -*-
"""
Bot auto "Dũng Sĩ Ném Ném" (sự kiện: gieo/gieo lại xúc xắc tạo BỘ, kết hợp kỹ năng Truy Kích/Độc/...) - bước `auto_dungsi`.

>>> Bản 12 (21/12): còn lượt thì viên CHƯA vào bộ (mặt < 6) được gieo lại (người dùng), viên thấp nhất trước. Log in "BẢN 12" mỗi lượt.
>>> Bản 11 (21/12): thêm mẫu Trái Tim (huy hiệu 2 xúc xắc) + số lượt 0/3, 1/3, 3/3; Ý Niệm ra 6 KHÔNG gieo lại (kể cả có "?"); Trái Tim chưa vào bộ thì LUÔN gieo lại;
>>> bỏ luật "xúc xắc kẹt"; bộ đếm lượt lấy theo số đọc trên màn (bỏ luật chỉ giảm, từng làm bỏ phí lượt).
>>> Bản 10 (21/12): (1) "9/30" bị khớp nhầm mẫu "0/30" -> đọc lại hình chữ số (`read_stamina_zero`). (2) Thêm mẫu huy hiệu Ý Niệm / "?" cắt từ ảnh thật.
>>> (3) Gắn thẻ: Điểm Cao Nhất được gắn vào viên Ý Niệm (trước bị chặn vì viên đó "đã có kỹ năng"). (4) Gieo lại viên Ý Niệm: <4 gieo lại; 4-5 đã vào bộ và 6 thì giữ.
>>> Bản 9 (21/12): (1) HẾT KẸT "màn lạ" khi bàn tay hướng dẫn che nút Tiến Lên (mọi xúc xắc "+0"): nhận thêm bằng chữ "Tiêu hao Thể Lực" (mẫu `tieu_hao`).
>>> (2) Lượt gieo lại chỉ GIẢM, không bao giờ tăng theo ảnh đọc (tránh đọc "1/3" thành "2/3" rồi bấm quá 3 lần ra bảng vật phẩm); popup "Gợi ý" lạ -> HỦY.
>>> (3) Xúc xắc "?" = VÒNG QUAY TRUY KÍCH (người dùng): mặt tính như xúc xắc thường; mỗi lần gieo lại bất kỳ viên nào được thêm Truy Kích (`q_bonus`, ước lượng 2 tầng).
>>> (4) Đổi Điểm: nhớ kỹ năng từng ô cả ải (`skill_slots`); thứ tự Ý Niệm > Trái Tim > xúc xắc xanh dương chưa nhận ra > thường.
>>> Bản 8 (21/12): SỬA KẸT GIEO LẠI: xúc xắc "?" (ra 1 mãi) bị bấm lại 3 lượt/vòng, vòng nào cũng vậy. Nay bot ghi mặt ra sau mỗi lần gieo lại (`reroll_hist`); ô nào 3 lần liền ra cùng
>>> 1 mặt <6 thì coi là KẸT (`stuck_slots`, reset mỗi ải) và `choose_reroll(..., skip=)` bỏ qua, dồn lượt cho ô khác.
>>> Bản 7 (21/12): SỬA LỖI "Đổi Điểm gắn nhầm xúc xắc trắng": bot giờ đọc kỹ năng từng xúc xắc từ KHAY (`read_tray_specs`: y_niem / tim / "?" lạ / xanh lá Độc) thay vì nhớ từ bàn đấu
>>> (bàn đấu bị tối ở màn chọn nên nhớ sai). Đổi Điểm CHỈ gắn Ý Niệm rồi Trái Tim, mỗi xúc xắc tối đa 2 thẻ (4 mặt), bỏ qua xúc xắc có Điểm Cao Nhất; hết đích thì thẻ tụt bậc 8
>>> (cfg `has_target`, đọc khay ở màn Chọn Kỹ Năng, dy=166). Xúc xắc "?" (huy hiệu 2 xúc xắc + dấu ?, chưa rõ kỹ năng) coi là kỹ năng lạ, KHÔNG làm đích.
>>> Bản 6 (21/12): LUẬT THẺ "ĐỔI ĐIỂM" (người dùng): gắn vào 1 xúc xắc, đổi 2 MẶT NGẪU NHIÊN thành 6 (popup Chỉnh Xúc Xắc: Chỉnh Sửa -> Hoàn Thành -> popup "Xúc Xắc"
>>> + nút "Xác Nhận"). Nếu CHƯA có xúc xắc "Điểm Cao Nhất" (luôn ra 6) thì đáng chọn (bậc 4, có thể chọn 2 lần): gắn vào xúc xắc Ý Niệm (tối đa tầng Truy Kích),
>>> không có thì xúc xắc tạo bộ (Trái Tim). Có Điểm Cao Nhất rồi thì tụt bậc 8. Bot nhớ số lần đổi mỗi ô (`edits`, P(6)=(1+2*lần)/6) khi tính gieo lại.
>>> GIEO LẠI (`choose_reroll`): Ý Niệm+Điểm Cao Nhất đang <4 mà chưa có bộ -> gieo lại nó; đã tạo bộ mà 5-6 -> không gieo; rồi ưu tiên gieo xúc xắc Trái Tim chưa vào bộ.
>>> Bản 5 (21/12, từ 34 ảnh chụp thật): thêm 3 popup mới (xem mục 1.i-k): "Gợi ý" LÀM MỚI TỐN 100 KIM CƯƠNG -> luôn HỦY (và không làm mới nữa),
>>> "Gợi ý" THAY KỸ NĂNG ("Cấp kỹ năng cũ sẽ không được kế thừa") -> HỦY rồi chọn xúc xắc khác (đọc màu khay để biết ô đã có kỹ năng), hết ô trống mới Xác nhận,
>>> "Chỉnh Xúc Xắc" (thẻ "Đổi Điểm") -> CHƯA rõ luật, chỉ bấm nút hiện có để thoát. Mẫu mới NHÚNG SẴN trong `bots/dungsi_templates_data.py`
>>> (file trong templates/dungsi/ cùng tên được ưu tiên). Thêm thẻ "Búa Lớn Xúc Phong" (vũ khí khác -> bỏ) và "Đổi Điểm" (bậc 8).
>>> Bản 4 (21/12): ĐÃ CÓ phần nhận diện ảnh + bấm (`DungSiBot`): nhận màn, đọc 3 thẻ (khớp tên thẻ + màu độ hiếm), đọc mặt xúc xắc ("+N"), chọn thẻ,
>>> làm mới, gắn xúc xắc, gieo lại từng viên, Tấn Công, đóng popup, dừng khi hết Thể Lực/về sảnh. Kiểm OFFLINE trên 30 ảnh thật (nhận đúng 100% màn, thẻ,
>>> mặt xúc xắc, thẻ nâng cấp) - CHƯA chạy trên LDPlayer thật => LẦN ĐẦU CHẠY CHẾ ĐỘ TEST (chỉ chạy 1 vòng, log việc sẽ làm, KHÔNG bấm).
>>> Kiểm nhanh 1 ảnh: `python bots/dungsi_bot.py --check anh.png` | logic thuần: `python bots/dungsi_bot.py --selftest`
>>> Bước đã nối vào LD Macro Studio / Dashboard (menu "🎮 Mini Game ▾" -> "🎲 Auto Dũng Sĩ Ném Ném"), đã có ảnh mẫu `templates/dungsi/`.
>>> ĐỌC MỤC 1-6 TRƯỚC KHI SỬA: ghi lại mọi điều đã biết/chưa biết về game để các lượt sau làm tiếp.
>>> HẠN CHẾ BIẾT TRƯỚC: (1) cấp ·N của Ý Niệm/Trái Tim KHÔNG theo dõi (coi là cấp 1 khi tính điểm gieo lại); (2) "Điểm Cao Nhất" không hiện trên bàn
>>> nên bot NHỚ ô đã gắn (mất nhớ nếu bắt đầu giữa ải); (3) khay gắn xúc xắc: giả định thứ tự khay = thứ tự trên bàn, căn giữa cách nhau 117px;
>>> (4) sảnh khu vực: bot DỪNG (chưa tự vào ải kế); (5) chưa có màn THẤT BẠI; (6) 1 lượt = 1 lần bấm 1 xúc xắc (đã thấy 3/3 -> 2/3).

======================================================================================================
1) GIAO DIỆN GAME (ảnh 720x1280; toạ độ pixel xấp xỉ đo từ ảnh, xem `UI_XY`)
======================================================================================================
  Thanh trên trái: "Điểm: N" + "XH: hạng"; "Lv.N" + thanh EXP (cuối thanh có biểu tượng thẻ: lên cấp thì được CHỌN KỸ NĂNG); "Đợt: a/20"
  (mỗi ải 20 đợt); nút "x2" (tốc độ?); 2 nút tròn góc phải trên (quái / danh sách thẻ-kỹ năng đã có). Dưới cùng: nút "Bộ Xúc Xắc" (trái),
  "Túi Xúc Xắc" (phải), nút quay lại (mũi tên, góc trái dưới), dòng chat công hội (bỏ qua).
  Hàng 5 ô xúc xắc trên bàn (x ~ 95,225,357,488,618; y ~ 870): ô khoá (ổ khoá xám) = chưa mở, dưới mỗi xúc xắc là "+điểm". Giữa là số
  "3/3" (lượt gieo lại còn/tối đa - "3 lượt đổi xúc xắc" mỗi lượt đánh) và "x/1 (Giới hạn: 5)" (người dùng: BỎ QUA - phải dùng vật phẩm/nạp tiền).
  GIEO LẠI: BẤM VÀO XÚC XẮC NÀO thì CHỈ xúc xắc đó được gieo lại (ô 1-5). (GIẢ ĐỊNH mỗi lần bấm trừ 1 lượt "3/3" - xác nhận bằng ảnh sau 1 lần bấm.)
  Giữa bàn: số kiếm chéo (vd 13) = sức tấn công tạm tính; cạnh đó là TÊN BỘ + HỆ SỐ (vd "6 Điểm x1.2", "Một Đôi x1.5"). Quanh nhân vật:
  số tầng TRUY KÍCH (biểu tượng lông vũ, vd "5"); quái có thanh máu + tên kỹ năng (vd "Trị Liệu", "Ném Ớt").
  Các MÀN (nhận bằng ảnh mẫu):
    a. BẮT ĐẦU ĐỢT: nút xanh lá "Tiến Lên" (360,1090), kèm "30/30+" và "Tiêu hao Thể Lực: 1" (tốn 1 Thể Lực/đợt; hồi 1 điểm sau ~10 phút).
    b. TRONG TRẬN: nút đỏ "Tấn Công" (360,1090) thay chỗ "Tiến Lên"; quái ở trên, 3-5 xúc xắc ở dưới.
    c. CHỌN KỸ NĂNG: tiêu đề "Chọn Kỹ Năng" + 3 thẻ dọc (tâm y ~ 413/616/820, x 360, rộng 35..683), nút "Làm mới" (359,997) kèm "Lượt miễn phí: 1/1";
       khay xúc xắc trắng ở dưới (y ~ 1156). Thẻ có thể có biểu tượng ngón tay cái vàng (góc phải) = game gợi ý.
    d. CHỌN XÚC XẮC ĐỂ GẮN: sau khi chọn thẻ kỹ năng gắn vào xúc xắc (Ý Niệm/Trái Tim Truy Kích, Độc, Điểm Cao Nhất...) còn LẠI 1 THẺ + tiêu đề
       "Chọn Kỹ Năng" giữa màn + khay xúc xắc (y ~ 990, x ~ 125,240,357,473,593) -> bấm 1 xúc xắc để gắn. Xúc xắc đã có kỹ năng đổi sang MÀU XANH
       DƯƠNG (Truy Kích: ký hiệu "NxN"/mặt trái tim) hoặc XANH LÁ (Độc), nhãn "Lv.N" bên dưới.
       => Kỹ năng ĐÃ có trên 1 xúc xắc mà chọn lại thì TỰ TĂNG CẤP, KHÔNG phải chọn xúc xắc nữa (người dùng xác nhận).
    e. PHÁT HIỆN RƯƠNG: biểu ngữ "Phát Hiện Rương" + nút "Mở rương" (360,1034) -> sau đó ra màn CHỌN KỸ NĂNG.
    f. "Thử Vận May": vòng quay 6 ô (Kỹ Năng Truyền Thuyết, HP tối đa +10%, Mất 15% HP, Hồi HP 20%, EXP +12, EXP +24); nút "Thử Vận May"
       (360,1034). Quay xong CÓ THỂ ra bảng Chọn Kỹ Năng hoặc KHÔNG (người dùng) -> bot sau khi quay phải nhận màn kế tiếp bình thường.
       Còn chưa rõ: có cần bấm quay hay tự quay (cần thêm ảnh).
    g. BẢNG "Bộ Xúc Xắc" (bấm nút dưới trái): bảng các bộ + hệ số (mục 3), nút X đóng (637,204).
    h. POPUP QUẢNG CÁO "Siêu Ưu Đãi" (gói nạp): nút X (605,508) - phải ĐÓNG; xuất hiện bất ngờ ở màn "Tiến Lên". Banner "Chơi quá 180 phút
       một ngày sẽ ảnh hưởng..." chỉ là thông báo, bỏ qua.
    i. POPUP "Gợi ý" LÀM MỚI (hết lượt miễn phí: nút Làm mới hiện "34550/100" thay vì "Lượt miễn phí: 1/1"): "Xác nhận tiêu hao 100 kim cương để làm mới?",
       ô tích "Không nhắc lại", nút Hủy (217,710) / Xác nhận (510,710). Bot LUÔN bấm Hủy (`goi_y_lam_moi`) và đặt `refresh_ok=False`.
    j. POPUP "Gợi ý" THAY KỸ NĂNG: "Cấp kỹ năng cũ sẽ không được kế thừa, xác nhận thay?" (cùng nút Hủy/Xác nhận) khi gắn thẻ vào xúc xắc ĐÃ có kỹ năng
       (vd xúc xắc Độc xanh lá mà bàn đấu bot không nhận ra). Bot Hủy + ghi nhớ ô (`attach_blocked`) + gắn lại vào ô khác; hết ô trống mới Xác nhận.
       Khay màn gắn (`read_tray`): hue ~20 = xúc xắc thường (nâu), ~103 = xanh dương (Truy Kích), ~50 = xanh lá (Độc).
    k. THẺ "Đổi Điểm" (gắn vào 1 xúc xắc) -> popup "Chỉnh Xúc Xắc": 6 mặt 1..6 + nút "Chỉnh Sửa"; sau khi người chơi chỉnh (ảnh mẫu: mặt 1 và mặt 4 đổi thành 6)
       nút thành "Hoàn Thành". Bot CHƯA biết cách chỉnh (số mặt được đổi? bấm mặt nào?) -> (bản 6 ĐÃ BIẾT LUẬT: 2 mặt ngẫu nhiên -> 6, xem đầu file); popup 3 là "Xúc Xắc" + nút "Xác Nhận" (mẫu cắt từ ảnh thu nhỏ nên điểm khớp có thể thấp - chưa kiểm trên máy thật).
  Thể Lực hiện ở màn "Tiến Lên" ("20/30+", dòng "Tiêu hao Thể Lực: 1"). HẾT THỂ LỰC (người dùng xác nhận): bấm "Tiến Lên" HOẶC "Tấn Công" thì hiện popup
  "Siêu Ưu Đãi" y hệt popup quảng cáo (nút X (605,508), có mũi tên trái/phải đổi gói) và dòng Thể Lực là "0/30+" -> thấy popup + mẫu `het_the_luc` => DỪNG
  (đóng popup rồi dừng). Popup "Siêu Ưu Đãi" mà Thể Lực CÒN thì chỉ là quảng cáo bất ngờ -> bấm X rồi chơi tiếp. MỌI cửa sổ lạ như vậy phải đóng.
  SAU KHI GIEO LẠI: bấm 1 xúc xắc -> số "3/3" đổi thành "2/3" và CHỈ mặt xúc xắc đó đổi (xác nhận bằng ảnh 105316). Dưới Tấn Công có bàn tay chỉ dẫn (tutorial).
  SAU MỞ RƯƠNG / QUAY VẬN MAY (người dùng): bấm xong hiện bảng NÂNG CẤP/chọn kỹ năng (màn Chọn Kỹ Năng) để chọn, hoặc KHÔNG hiện gì.
  HẾT 20 ĐỢT: màn "Khiêu chiến thành công" (tên ải, vd "Lòng Đất Dung Nham 1", 4 phần thưởng) + nút "Đã hiểu" (360,823) -> bấm = nhận thưởng thường -> về SẢNH khu vực
  (tiêu đề "Lòng Đất", danh sách ải Dung Nham 1-4 kèm "(a/20)", ải khoá có ổ khoá, nút "Đổi Trang Bị" góc dưới phải, "Tăng Cấp" ở dưới). Chưa rõ cách vào ải kế (bấm thẻ ải?).

======================================================================================================
2) THẺ KỸ NĂNG (màn "Chọn Kỹ Năng")
======================================================================================================
  ĐỘ HIẾM theo MÀU TIÊU ĐỀ THẺ, và CẢ 3 THẺ CỦA 1 LẦN CHỌN CÙNG 1 ĐỘ HIẾM (may rủi): "trắng" (tiêu đề XANH NHẠT) < "vàng" (CAM) < "đỏ" (ĐỎ).
  Màu tiêu đề (RGB đo thật, lấy tại x=60 trong dải tiêu đề thẻ, `RARITY_RGB`/`rarity_from_rgb`): trắng (99,142,214) | vàng (231,154,66) | đỏ (214,77,74).
  => KHÔNG so sánh độ hiếm giữa các thẻ cùng màn; chỉ chọn theo NỘI DUNG thẻ. Độ hiếm chỉ để bot biết thẻ mạnh cỡ nào (ghi log).
  Nhãn nhỏ góc trên-trái thẻ: "Truy Kích" (lông vũ xanh) / "Độc" (đầu lâu xanh lá) = loại kỹ năng.
  Thẻ ĐÃ THẤY (tên - tác dụng - độ hiếm đã gặp):
    Ý Niệm Truy Kích ·N   - xúc xắc gắn: nhận số tầng Truy Kích = ĐIỂM của xúc xắc này x N (mỗi tầng gây sát thương 10% tấn công) - trắng ·1, vàng ·2
    Trái Tim Truy Kích ·N - xúc xắc gắn: khi xúc xắc này TẠO THÀNH BỘ thì nhận 3 tầng Truy Kích - trắng ·1
    Điểm Cao Nhất         - xúc xắc gắn: khi gieo lại CHỈ RA điểm cao nhất (6) - vàng
    Điểm Cao Hơn          - gieo lại ngẫu nhiên ra điểm cao hơn hiện tại - vàng
    Ngẫu Nhiên 1 Hoặc 6   - gieo lại chỉ ra điểm cao nhất/thấp nhất - vàng
    Mở Khóa Xúc Xắc      - "Xúc xắc ra trận +1" (mở thêm 1 ô; khởi đầu 3 xúc xắc, mở tối đa 2 lần = 5) - trắng, thường ở Ô ĐẦU TIÊN
    Tăng Hệ Số            - hệ số của MỌI bộ xúc xắc +0.5 (trắng) / +2 (đỏ)
    Công Thủ Toàn Diện    - HP tối đa +20%, hệ số xúc xắc +1 - đỏ
    Truy Kích Gấp Đôi     - mỗi khi nhận tầng Truy Kích có 50% nhận thêm 1 tầng - đỏ
    Bậc Thầy Truy Kích    - sát thương Truy Kích +50% - đỏ
    Khiên Mỗi Hiệp / HP Tối Đa +40% / Trị Liệu Liên Tục - phòng thủ/hồi máu - đỏ/trắng
    Cuồng Chiến Sĩ        - sau khi đợt bắt đầu, hệ số bộ +0.2 mỗi lượt, xóa khi kết thúc đợt - trắng (hệ số)
    Cường Hóa Đầu Trận    - ở lượt 1, hệ số mọi bộ +0.7 - trắng (hệ số)
    Kích Hoạt Truy Kích   - xúc xắc gắn KHÔNG RA TRẬN, đầu lượt nhận 2 tầng Truy Kích - trắng (CHƯA có chỉ định của người dùng -> đang xếp bậc 7)
    Ám Huyết (hạ địch hồi 2% HP, vàng) | Nghỉ Ngơi Dưỡng Sức | Buff Hồi Máu | HP Tối Đa +10% | Khiên Mỗi Hiệp - phòng thủ/hồi máu
    Vũ khí khác: Búa Lớn Tiên Cơ, Súng Săn Xúc Phong, Súng Săn Càn Quét -> bỏ (chỉ dùng Gậy Gỗ)
    THẺ NÂNG CẤP kỹ năng ĐÃ CÓ: tên kèm "cấp +N" và nhãn "Lv.a→Lv.b" (vd "Ý Niệm Truy Kích ·1 cấp +1", "Trái Tim Truy Kích ·2 cấp +2": +2 cấp, 6 tầng) -> chọn là
      TỰ nâng cấp xúc xắc đó, KHÔNG phải chọn xúc xắc (`is_level_up`). Trên khay xúc xắc, xúc xắc sẽ được nâng có mũi tên vàng nhỏ.
    ĐỘC (xúc xắc XANH LÁ, "độc rất yếu"): Tán Xạ Độc ·N, Dấu Ấn Độc ·N, Gieo Lại Gây Độc ·N, Trúng Độc Hiện Hình (xúc xắc đó KHÔNG RA TRẬN!)
    Vũ khí khác Gậy Gỗ: "Súng Săn Càn Quét" (chỉ dùng Gậy Gỗ -> bỏ)
  Nút "Làm mới" (người dùng xác nhận): CHỈ DÙNG ĐƯỢC 1 LẦN ("Lượt miễn phí: 1/1"), KHÔNG đổi độ hiếm. Nên dùng cho thẻ ĐỎ khi không có thẻ đỏ ngon
  (+2 hệ số, +% máu...) hoặc khi cả 3 thẻ toàn xúc xắc xanh lá (Độc) - xem `should_refresh` (cần đọc màu độ hiếm của màn).

======================================================================================================
3) XÚC XẮC + BỘ (bảng "Bộ Xúc Xắc" của game; hệ số nhân sát thương)
======================================================================================================
  Ngũ Quý (5 giống) x10 | Tứ Quý (4 giống) x5 | Cù Lũ (3+2) x3.5 | Sảnh (1-2-3-4-5) x3 | Liên Ba (3 giống) x2.5 | Hai Đôi x2 | Một Đôi x1.5 |
  "6 Điểm" (không có bộ nào) x1.2.  Bộ tính trên các xúc xắc ĐANG RA TRẬN (3-5 viên).  Sảnh tính cả 1-2-3-4-5 và 2-3-4-5-6 (người dùng xác nhận).
  Hệ số tăng bằng thẻ Tăng Hệ Số / Công Thủ Toàn Diện.
  Mỗi lượt đánh có 3 LƯỢT GIEO LẠI (3/3), mỗi lần bấm 1 xúc xắc để gieo lại riêng nó (mục 1). Xúc xắc có "Điểm Cao Nhất" gieo lại LUÔN ra 6:
  nếu đang thấp thì bấm để lên 6 (nhất là xúc xắc mang Ý Niệm Truy Kích: tầng Truy Kích = điểm x cấp). Bot bấm xúc xắc NGẪU NHIÊN trước, xúc xắc
  chắc ra 6 để SAU (kết quả như nhau, nhưng biết kết quả ngẫu nhiên rồi mới quyết).
  Điểm Cao Nhất và Ý Niệm nên CHUNG 1 xúc xắc: chọn Điểm Cao Nhất trước (gắn vào 1 xúc xắc rồi sau gắn Ý Niệm vào đó) hoặc ngược lại đều được.
  Xúc xắc khởi đầu: 3 viên mở, 2 ô khoá.

======================================================================================================
4) THỨ TỰ ƯU TIÊN CHỌN THẺ (người dùng định; số nhỏ = chọn trước) - `classify_card` + `card_tier`
======================================================================================================
   1  Ý Niệm Truy Kích            (ưu tiên nhất; hay đi kèm xúc xắc "Điểm Cao Nhất": điểm x số tầng Truy Kích)
   2  Mở Khóa Xúc Xắc (khi < 5 xúc xắc; đủ 5 rồi thì tụt xuống bậc 7)   [thẻ trắng ô đầu tiên; xúc xắc khởi đầu 3 -> mở rộng 2 lần trước]
   3  Điểm Cao Nhất                (người dùng xếp ngay sau Ý Niệm; vàng, không bao giờ cùng màn với Mở Khóa trắng)
   4  xúc xắc XANH DƯƠNG về Truy Kích (Trái Tim Truy Kích: tạo bộ -> +3 tầng)
   5  hệ số xúc xắc               (Tăng Hệ Số, Công Thủ Toàn Diện)
   6  các thẻ trắng/đỏ/vàng tăng chỉ số Truy Kích hoặc tăng sát thương (Truy Kích Gấp Đôi, Bậc Thầy Truy Kích, ...)
   7  thẻ khác (HP, khiên, hồi máu, Điểm Cao Hơn...)
   8  Ngẫu Nhiên 1 Hoặc 6
   9  xúc xắc XANH LÁ (Độc) và VŨ KHÍ khác Gậy Gỗ (mặc định chỉ dùng Gậy Gỗ)
  10  Trúng Độc Hiện Hình (làm xúc xắc rời trận - tệ nhất)
  Cùng bậc: thẻ bên TRÁI trước.  Gắn thẻ vào xúc xắc (`choose_attach`): thẻ Điểm Cao Nhất/Trái Tim/Ý Niệm -> ưu tiên xúc xắc ĐÃ có Ý Niệm
  Truy Kích (Điểm Cao Nhất) hoặc xúc xắc thường bên TRÁI nhất chưa có kỹ năng (GIẢ ĐỊNH, người dùng chưa chỉ định).

======================================================================================================
5) CHƯA BIẾT / CẦN HỎI NGƯỜI DÙNG hoặc CHỤP THÊM ẢNH
======================================================================================================
  - (ĐÃ TRẢ LỜI) cách gieo lại = bấm từng xúc xắc, mỗi lần "3/3"->"2/3" và chỉ xúc xắc đó đổi; ô "x/1 (Giới hạn: 5)" bỏ qua; Sảnh 2-6 có tính; làm mới 1 lần
    không đổi độ hiếm; hết Thể Lực = popup Siêu Ưu Đãi khi bấm Tiến Lên/Tấn Công; mở rương/quay -> có thể ra bảng chọn thẻ; xong ải -> nhận thưởng.
  - Slot "Túi Xúc Xắc" dùng làm gì (xúc xắc dự bị?).
  - "Kích Hoạt Truy Kích" (xúc xắc không ra trận, +2 tầng Truy Kích đầu lượt) có đáng chọn không? (đang bậc 7).
  - Sảnh khu vực: bấm đâu để vào ải kế (chưa có ảnh sau khi bấm thẻ ải), chọn Gậy Gỗ ở đâu ("Đổi Trang Bị"). Vòng quay: tự quay hay phải bấm.
  - Màn THẤT BẠI (chết/hết lượt) chưa có ảnh.
  - (ĐÃ TRẢ LỜI bản 6) THẺ "Đổi Điểm": 2 mặt ngẫu nhiên -> 6, bấm Chỉnh Sửa rồi Hoàn Thành rồi Xác Nhận; CÒN CHƯA BIẾT: số lần chọn tối đa trên 1 xúc xắc, có hiện popup thay kỹ năng không.
  - Popup làm mới khi hết lượt miễn phí: có cần xác nhận lần nào không (hiện bot luôn Hủy, không bao giờ tiêu kim cương).
  - Công thức sát thương (13 = ?). "6 Điểm" có phụ thuộc điểm cao nhất không.

======================================================================================================
6) ẢNH MẪU (ĐÃ CẮT, thư mục templates/dungsi/, tên dungsi_<loại>_N.png, cắt từ ảnh 720x1280 bằng 1 script; ảnh MẪU không nằm trong git - đồng bộ bằng "Đóng gói đồng bộ")
======================================================================================================
  Giao diện (kèm vùng cắt x1,y1,x2,y2 trên ảnh 720x1280):
    tien_len (270,1010,450,1160) nút xanh | tan_cong (270,1000,450,1165) nút đỏ | chon_ky_nang (150,170,570,265) biểu ngữ | lam_moi (250,965,470,1030)
    phat_hien_ruong (140,205,580,325) | mo_ruong (225,998,500,1072) | van_may (225,998,500,1072) nút "Thử Vận May" | bang_bo (245,183,475,226) tiêu đề "Bộ Xúc Xắc"
    x_bang_bo (600,170,672,238) | qc_title (80,462,365,525) biểu ngữ "Siêu Ưu Đãi" | x_qc (570,478,640,545) nút X popup | het_the_luc (300,1158,405,1196) chữ "0/30+"
    ket_qua (125,325,590,395) "Khiêu chiến thành công" | da_hieu (255,790,468,852) nút | sanh (5,5,240,65) tiêu đề "Lòng Đất" | lock (505,795,555,850) ổ khoá ô xúc xắc
  Xúc xắc trên bàn (phần huy hiệu phía trên, mỗi ô x ~ 95,225,357,488,618; y 808-868): die_y_niem (NxN) | die_tim (mặt có icon xúc xắc) | die_plain (thường).
    ĐIỂM mặt xúc xắc: đếm chấm (không có mẫu) hoặc đọc số "+N" dưới xúc xắc. Xúc xắc xanh lá (Độc) chưa thấy trên bàn -> chưa có mẫu.
  Thẻ kỹ năng: card_<khoá>_icon_N (biểu tượng, vùng (78, y0+50, 182, y0+125)) và card_<khoá>_title_N (CHỈ TÊN thẻ, bỏ phần ·N/cấp+N và nhãn góc),
    y0 = đầu dải tiêu đề thẻ (331, 534, 738 cho thẻ 1-3). Khoá mẫu -> loại thẻ của bot: `TEMPLATE_CARD_KEY`. Nhận thẻ bằng ICON (không đổi theo cấp) hoặc TITLE.
  Độ hiếm: không có mẫu, đo màu `rarity_from_rgb`.
  Mẫu thêm (bản 4): attach (260,740,470,785) tiêu đề "Chọn Kỹ Năng" giữa màn của bước gắn xúc xắc | rr_3 / rr_2 (285,955,340,985) chữ "3/3", "2/3" |
    (bản 5, NHÚNG SẴN trong dungsi_templates_data.py) goi_y_title (318,300,404,338) | goi_y_lam_moi (255,445,475,520) | goi_y_thay (130,458,590,525) |
    btn_huy (115,682,320,738) | btn_xac_nhan (410,682,614,738) | chinh_xuc_xac (240,632,485,665) | btn_chinh_sua / btn_hoan_thanh (275,822,444,868) |
    card_bua_lon_title_2 (300,344,540,374 của thẻ 1) + card_bua_lon_icon_2 (78,381,182,456) = "Búa Lớn Xúc Phong".
    face_<0..6>_N = nhãn "+N" dưới xúc xắc (vàng, cắt sát chữ; 0 = ô khoá) - đọc bằng mặt nạ màu vàng nên không phụ thuộc nền.

======================================================================================================
7) FIELD CỦA BƯỚC `auto_dungsi` (đều tuỳ chọn)
======================================================================================================
test (True = chỉ nhận diện 1 vòng + log, KHÔNG bấm), weapon ("gay_go"), max_levels (0 = vô hạn; đếm số lần "Khiêu chiến thành công"), max_seconds,
thr (0.80 ngưỡng khớp mẫu giao diện), loop_s (0.6), reroll_wait_s (1.0 chờ sau mỗi lần gieo), attack_wait_s (3.0 chờ sau Tấn Công), same_act_max (8: lặp
cùng 1 việc mà màn không đổi thì dừng), unknown_max_s (40: màn lạ quá lâu thì dừng + lưu ảnh bots/debug/dungsi/), stop_at_lobby (True), tpl_dir, refresh_if_tier_ge (1 = bật làm mới theo `should_refresh`; 0 = tắt),
truy_w (1.0: trọng số Truy Kích khi chấm điểm gieo lại), q_bonus (2.0: tầng Truy Kích ước lượng mỗi lần gieo lại khi có xúc xắc "?"; 0 = tắt), max_dice (5).
"""
from __future__ import annotations

import os
import re
import sys
import time
import unicodedata
from collections import Counter
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

try:
    import cv2
    import numpy as np
except Exception:   # phần logic thuần vẫn dùng được khi thiếu opencv
    cv2 = None
    np = None

# ---------------------------------------------------------------------------------------------------------------------------------------
# Hằng số game
# ---------------------------------------------------------------------------------------------------------------------------------------
RARITIES = ("trang", "vang", "do")          # độ hiếm tăng dần (màu tiêu đề: xanh nhạt / cam / đỏ) - cả 3 thẻ 1 màn CÙNG độ hiếm
MAX_DICE = 5
START_DICE = 3
REROLLS_PER_TURN = 3
WAVES_PER_LEVEL = 20

# Toạ độ (x, y) trên ảnh 720x1280 (đo từ ảnh chụp, chưa kiểm bằng bấm thật)
UI_XY = {
    "tien_len": (360, 1090), "tan_cong": (360, 1090),
    "card_y": (413, 616, 820), "card_x": 360, "lam_moi": (359, 997),
    "board_dice_x": (95, 225, 357, 488, 618), "board_dice_y": 870,
    "tray_dice_y_pick": 1156,       # khay xúc xắc ở màn chọn thẻ
    "tray_dice_y_attach": 990,      # khay xúc xắc ở màn chọn xúc xắc để gắn
    "tray_dice_x_5": (125, 240, 357, 473, 593),
    "reroll_icon": (273, 970), "bo_xuc_xac": (62, 1085), "tui_xuc_xac": (658, 1085), "back": (53, 1225),
    "mo_ruong": (360, 1034), "van_may": (360, 1034), "x_bang_bo": (637, 204), "x_qc": (605, 508), "da_hieu": (360, 823),
}

# Bảng bộ: (tên, hệ số)
SET_COEF = {"Ngũ Quý": 10.0, "Tứ Quý": 5.0, "Cù Lũ": 3.5, "Sảnh": 3.0, "Liên Ba": 2.5, "Hai Đôi": 2.0, "Một Đôi": 1.5, "6 Điểm": 1.2}


def eval_set(faces: Sequence[int]) -> Tuple[str, float]:
    """Bộ xúc xắc của các mặt đang ra trận (3-5 viên) -> (tên bộ, hệ số gốc)."""
    n = len(faces)
    cnt = sorted(Counter(faces).values(), reverse=True)
    if n >= 5 and cnt == [5]:
        name = "Ngũ Quý"
    elif n >= 4 and cnt[0] == 4:
        name = "Tứ Quý"
    elif n >= 5 and cnt == [3, 2]:
        name = "Cù Lũ"
    elif n >= 5 and sorted(faces) in ([1, 2, 3, 4, 5], [2, 3, 4, 5, 6]):
        name = "Sảnh"
    elif cnt[0] == 3:
        name = "Liên Ba"
    elif cnt[:2] == [2, 2]:
        name = "Hai Đôi"
    elif cnt[0] == 2:
        name = "Một Đôi"
    else:
        name = "6 Điểm"
    return name, SET_COEF[name]


# ---------------------------------------------------------------------------------------------------------------------------------------
# Thẻ kỹ năng
# ---------------------------------------------------------------------------------------------------------------------------------------
def norm(s: str) -> str:
    """Chữ thường, bỏ dấu tiếng Việt, gộp khoảng trắng (để khớp kết quả OCR/mẫu)."""
    s = unicodedata.normalize("NFD", (s or "").lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9+*.% ]+", " ", s).strip()


# (khoá, mẫu regex trên chữ đã norm, ghi chú) - kiểm theo thứ tự, cái đầu khớp thắng
CARD_PATTERNS: List[Tuple[str, str]] = [
    ("trung_doc", r"trung doc hien hinh"),
    ("weapon_other", r"sung san|bua lon"),
    ("y_niem", r"y niem truy kich"),
    ("tim_truy_kich", r"trai tim truy kich"),
    ("diem_cao_nhat", r"diem cao nhat"),
    ("diem_cao_hon", r"diem cao hon"),
    ("ngau_nhien_1_6", r"ngau nhien 1 hoac 6"),
    ("doi_diem", r"doi diem"),
    ("mo_khoa", r"mo khoa xuc xac"),
    ("kich_hoat", r"kich hoat truy kich"),
    ("he_so", r"tang he so|cong thu toan dien|cuong chien si|cuong hoa dau tran"),
    ("hp", r"hp toi da|khien moi hiep|tri lieu|am huyet|nghi ngoi duong suc|buff hoi mau"),
    ("truy_kich_stat", r"truy kich gap doi|bac thay truy kich|truy kich"),
    ("poison", r"tan xa doc|dau an doc|gieo lai gay doc|\bdoc\b"),
    ("damage", r"sat thuong|tan cong"),
]


def classify_card(text: str) -> str:
    """Chữ trên thẻ (tên hoặc cả thẻ, OCR hay khoá mẫu ảnh) -> khoá loại thẻ ("other" nếu không biết)."""
    t = norm(text)
    for key, pat in CARD_PATTERNS:
        if re.search(pat, t):
            return key
    return "other"


RARITY_RGB = {"trang": (99, 142, 214), "vang": (231, 154, 66), "do": (214, 77, 74)}   # màu tiêu đề thẻ (đo từ ảnh thật)
HEAD_Y = (331, 534, 738)   # y đầu dải tiêu đề của thẻ 1, 2, 3 (ảnh 720x1280); đọc màu tại (x=60, y=HEAD_Y[i]+14)

# khoá trong tên file mẫu card_<khoá>_icon/title_N -> loại thẻ của `classify_card`
TEMPLATE_CARD_KEY = {
    "y_niem": "y_niem", "tim_truy_kich": "tim_truy_kich", "diem_cao_nhat": "diem_cao_nhat", "diem_cao_hon": "diem_cao_hon",
    "ngau_nhien_1_6": "ngau_nhien_1_6", "doi_diem": "doi_diem", "mo_khoa": "mo_khoa", "trung_doc": "trung_doc", "kich_hoat_truy_kich": "kich_hoat",
    "tang_he_so": "he_so", "cong_thu": "he_so", "cuong_chien_si": "he_so", "cuong_hoa_dau_tran": "he_so",
    "gap_doi": "truy_kich_stat", "bac_thay": "truy_kich_stat", "hp": "hp", "am_huyet": "hp", "buff_hoi_mau": "hp",
    "tan_xa_doc": "poison", "dau_an_doc": "poison", "gieo_lai_doc": "poison", "sung_san": "weapon_other", "bua_lon": "weapon_other",
}


def rarity_from_rgb(rgb) -> str:
    """Độ hiếm của màn chọn thẻ từ màu (R,G,B) tại dải tiêu đề thẻ -> "trang" | "vang" | "do" ("" nếu không khớp, sai số tổng > 90)."""
    best, bd = "", 91
    for k, ref in RARITY_RGB.items():
        d = sum(abs(int(a) - b) for a, b in zip(rgb, ref))
        if d < bd:
            best, bd = k, d
    return best


def is_level_up(text: str) -> bool:
    """Thẻ NÂNG CẤP kỹ năng đã có (tên kèm "cấp +N"): chọn là tự nâng cấp, KHÔNG phải chọn xúc xắc để gắn."""
    return bool(re.search(r"cap \+\d", norm(text)))


DEFAULT_CFG = {"weapon": "gay_go", "max_dice": MAX_DICE, "refresh_if_tier_ge": 1, "truy_w": 1.0}  # refresh_if_tier_ge: khác 0 = bật làm mới, 0 = tắt
TIER = {"y_niem": 1, "mo_khoa": 2, "diem_cao_nhat": 3, "tim_truy_kich": 4, "he_so": 5, "truy_kich_stat": 6, "damage": 6,
        "other": 7, "hp": 7, "kich_hoat": 7, "diem_cao_hon": 7, "ngau_nhien_1_6": 8, "doi_diem": 8, "poison": 9, "weapon_other": 9, "trung_doc": 10}


def card_tier(key: str, dice_count: int = START_DICE, cfg: Optional[dict] = None) -> int:
    """Bậc ưu tiên (nhỏ = chọn trước). Mở Khóa Xúc Xắc khi đã đủ xúc xắc tối đa thì vô ích -> bậc 7."""
    c = dict(DEFAULT_CFG)
    c.update(cfg or {})
    if key == "mo_khoa" and dice_count >= c["max_dice"]:
        return 7
    if key == "doi_diem":      # người dùng: đổi 2 mặt ngẫu nhiên thành 6 - đáng chọn (có thể 2 lần) khi CHƯA có xúc xắc "Điểm Cao Nhất"; có rồi thì tụt
        return 8 if (c.get("has_max") or not c.get("has_target", True)) else 4
    return TIER.get(key, 7)


def pick_card(cards: Sequence[str], dice_count: int = START_DICE, cfg: Optional[dict] = None,
              keys: Optional[Sequence[str]] = None) -> Tuple[Optional[int], str]:
    """`cards` = chữ trên các thẻ từ trái sang phải (hoặc truyền thẳng `keys` = khoá loại thẻ đã nhận bằng ảnh mẫu). Trả (vị trí thẻ nên bấm, lý do log)."""
    if not (cards or keys):
        return None, ""
    keys = list(keys) if keys else [classify_card(x) for x in cards]
    cards = keys
    best = min(range(len(cards)), key=lambda i: (card_tier(keys[i], dice_count, cfg), i))
    return best, f"bậc {card_tier(keys[best], dice_count, cfg)} {keys[best]}"


GOOD_RED = ("y_niem", "tim_truy_kich", "diem_cao_nhat", "doi_diem", "mo_khoa", "he_so", "truy_kich_stat", "damage", "hp")
BAD_KEYS = ("poison", "trung_doc", "weapon_other")


def should_refresh(cards: Sequence[str], free_left: int, rarity: str = "", dice_count: int = START_DICE, cfg: Optional[dict] = None,
                   keys: Optional[Sequence[str]] = None) -> bool:
    """Có bấm "Làm mới" không. Người dùng: chỉ được làm mới 1 lần, KHÔNG đổi độ hiếm; nên dành cho:
      (1) màn thẻ ĐỎ mà không có thẻ đỏ ngon (ngon = Ý Niệm/Trái Tim Truy Kích, Điểm Cao Nhất, Tăng Hệ Số/Công Thủ +hệ số, Truy Kích/sát thương, +% HP...);
      (2) bất kỳ độ hiếm nào mà CẢ 3 thẻ đều là xúc xắc xanh lá (Độc)/vũ khí lạ.
    rarity: "trang" | "vang" | "do" | "" (chưa đọc được -> chỉ áp dụng (2)). `refresh_if_tier_ge` = 0 tắt hẳn."""
    c = dict(DEFAULT_CFG)
    c.update(cfg or {})
    if free_left <= 0 or not (cards or keys) or not c["refresh_if_tier_ge"]:
        return False
    keys = list(keys) if keys else [classify_card(x) for x in cards]
    if all(k in BAD_KEYS for k in keys):
        return True
    if rarity == "do":
        return not any(k in GOOD_RED and not (k == "mo_khoa" and dice_count >= c["max_dice"]) for k in keys)
    return False


class DieSpec:
    """Kỹ năng đang gắn trên 1 xúc xắc. kind: "plain" | "y_niem" | "tim" | "max" (Điểm Cao Nhất) | "poison"; level: cấp (·N)."""
    __slots__ = ("kind", "level", "max_face", "y", "tim", "e")

    def __init__(self, kind: str = "plain", level: int = 1, max_face: bool = False, y: int = 0, tim: int = 0, e: int = 0):
        self.kind, self.level = kind, level
        self.e = max(0, min(4, int(e)))          # số mặt đã được thẻ "Đổi Điểm" đổi thành 6 (mỗi thẻ 2 mặt ngẫu nhiên): P(ra 6) = (1+e)/6
        self.max_face = max_face or kind == "max"      # gieo lại luôn ra 6
        self.y = y or (level if kind == "y_niem" else 0)  # Ý Niệm: tầng Truy Kích = điểm x y
        self.tim = tim or (level if kind == "tim" else 0)  # Trái Tim: tạo bộ -> +3 tầng x tim

    def cls(self) -> Tuple[int, int, int, int]:
        return (self.y, self.tim, 1 if self.max_face else 0, self.e)


def choose_attach(card_key: str, specs: Sequence[DieSpec], blocked: Sequence[int] = ()) -> Optional[int]:
    """Gắn thẻ kỹ năng vào xúc xắc nào (vị trí trái->phải trong khay). Kỹ năng ĐÃ có trên 1 xúc xắc thì game tự tăng cấp (không gọi hàm này).
    Người dùng: Điểm Cao Nhất và Ý Niệm Truy Kích nên nằm CHUNG 1 xúc xắc, chọn thứ nào trước cũng được:
    Điểm Cao Nhất -> xúc xắc đã có Ý Niệm (chưa có Điểm Cao Nhất), không có thì xúc xắc thường trái nhất (để Ý Niệm gắn vào đó sau);
    Ý Niệm -> xúc xắc đã có Điểm Cao Nhất (chưa có Ý Niệm), không có thì xúc xắc thường trái nhất. Thẻ khác: xúc xắc thường trái nhất.
    `blocked` = các ô game đã báo "Cấp kỹ năng cũ sẽ không được kế thừa" (ô ĐÃ có kỹ năng mà bot tưởng là thường) -> bỏ qua; hết ô khác thì
    chọn ô không phải Ý Niệm/Trái Tim/Điểm Cao Nhất (thay kỹ năng ít giá trị nhất), cuối cùng là ô phải nhất."""
    bl = set(blocked)
    if card_key == "doi_diem":          # không dính popup thay kỹ năng -> bỏ qua `blocked`. Người dùng: Ý Niệm (nhiều tầng Truy Kích) > xúc xắc tạo bộ (Trái Tim) > xúc xắc thường
        for pred in (lambda s: s.y, lambda s: s.tim, lambda s: s.kind == "other", lambda s: s.kind == "plain"):
            found = [i for i, s in enumerate(specs) if pred(s) and not s.max_face and s.e < 4]
            if found:
                return max(found, key=lambda i: (specs[i].e, -i))     # dồn đủ 2 lần vào 1 viên trước rồi mới sang viên khác
        return 0 if specs else None
    if card_key == "diem_cao_nhat":
        for i, s in enumerate(specs):
            if i not in bl and s.y and not s.max_face:
                return i
    if card_key == "y_niem":
        for i, s in enumerate(specs):
            if i not in bl and s.max_face and not s.y:
                return i
    for i, s in enumerate(specs):
        if i not in bl and s.kind == "plain" and not s.max_face and not s.y:
            return i
    if not specs:
        return None
    if not bl:
        return 0
    for i in range(len(specs) - 1, -1, -1):      # hết ô thường: thay kỹ năng ít giá trị (không đụng Ý Niệm/Trái Tim/Điểm Cao Nhất)
        s = specs[i]
        if not (s.y or s.tim or s.max_face):
            return i
    return len(specs) - 1


# ---------------------------------------------------------------------------------------------------------------------------------------
# Gieo lại: tối ưu giữ/gieo theo bảng bộ thật
# ---------------------------------------------------------------------------------------------------------------------------------------
def turn_score(faces: Sequence[int], specs: Optional[Sequence[DieSpec]] = None, truy_w: float = 1.0) -> float:
    """Điểm 1 lượt = hệ số bộ x (tổng điểm + truy_w x tầng Truy Kích). Tầng Truy Kích: Ý Niệm = điểm x cấp; Trái Tim = 3 x cấp nếu xúc xắc đó thuộc bộ."""
    name, coef = eval_set(faces)
    base = float(sum(faces))
    truy = 0.0
    if specs:
        cnt = Counter(faces)
        for f, s in zip(faces, specs):
            truy += s.y * f
            if s.tim and name != "6 Điểm" and (cnt[f] >= 2 or name == "Sảnh"):
                truy += 3 * s.tim
    return coef * (base + truy_w * truy)


def choose_reroll(faces: Sequence[int], taps_left: int, specs: Optional[Sequence[DieSpec]] = None,
                  truy_w: float = 1.0, skip: Sequence[int] = (), tap_bonus: float = 0.0) -> Optional[int]:
    """Bấm vào xúc xắc nào để gieo lại TIẾP (vị trí 0-based) hoặc None = dừng, bấm "Tấn Công".
    Luật (người dùng xác nhận): bấm 1 xúc xắc = chỉ xúc xắc đó được gieo lại. GIẢ ĐỊNH mỗi lần bấm trừ 1 trong 3 lượt ("3/3" -> "2/3");
    nếu thực tế 1 lượt = nhiều xúc xắc thì sửa hàm này. Tối ưu kỳ vọng `turn_score` sau tối đa `taps_left` lần gieo (từng viên một, nhìn
    kết quả rồi mới quyết lần kế). Xúc xắc có "Điểm Cao Nhất" gieo lại luôn ra 6; xúc xắc đã qua "Đổi Điểm" ra 6 với xác suất (1+e)/6.
    LUẬT NGƯỜI DÙNG đè lên kết quả tối ưu (bản 6): (1) xúc xắc Ý Niệm + Điểm Cao Nhất (luôn ra 6) đang < 4 mà CHƯA tạo được bộ -> gieo lại nó;
    (2) đã tạo bộ mà xúc xắc đó 5-6 -> KHÔNG gieo lại nó; (3) sau đó ƯU TIÊN gieo lại xúc xắc "tạo bộ" (Trái Tim Truy Kích) chưa nằm trong bộ
    để được +3 tầng Truy Kích (chọn nó nếu kỳ vọng không thua lựa chọn tốt nhất quá 5%)."""
    n = len(faces)
    if taps_left <= 0 or n == 0:
        return None
    specs = list(specs) if specs else [DieSpec() for _ in faces]
    cls = [sp.cls() for sp in specs]

    def sc(state, t):
        faces_ = [f for _, f in state]
        v = turn_score(faces_, [DieSpec(y=c[0], tim=c[1], max_face=bool(c[2]), e=c[3]) for c, _ in state], truy_w)
        if tap_bonus:      # xúc xắc "?": mỗi lần đã gieo lại (kể cả các lần trước trong lượt) được thêm Truy Kích
            v += eval_set(faces_)[1] * truy_w * tap_bonus * max(0, REROLLS_PER_TURN - t)
        return v

    @lru_cache(maxsize=None)
    def value(state, t):
        best = sc(state, t)
        if t > 0:
            for i in range(len(state)):
                best = max(best, expect(state, i, t))
        return best

    def expect(state, i, t):
        c, _ = state[i]
        rest = state[:i] + state[i + 1:]
        if c[2]:
            return value(tuple(sorted(rest + ((c, 6),))), t - 1)
        if c[3]:      # đã đổi c[3] mặt thành 6
            p6 = (1 + c[3]) / 6.0
            po = (1.0 - p6) / 5.0
            return p6 * value(tuple(sorted(rest + ((c, 6),))), t - 1) + po * sum(
                value(tuple(sorted(rest + ((c, f),))), t - 1) for f in range(1, 6))
        return sum(value(tuple(sorted(rest + ((c, f),))), t - 1) for f in range(1, 7)) / 6.0

    state = tuple(sorted(zip(cls, faces)))
    cur = sc(state, taps_left)
    cands = []                       # (kỳ vọng, ô) - mỗi loại (kỹ năng, mặt) 1 lần
    seen = set()
    skip = set(skip)           # xúc xắc "kẹt" (gieo lại nhiều lần vẫn ra cùng 1 mặt) -> không bấm nữa
    for i in range(n):
        if i in skip:
            continue
        key = (cls[i], faces[i])
        if key in seen:
            continue
        seen.add(key)
        cands.append((expect(state, state.index(key), taps_left), i))
    best_v, best_i = max(cands, default=(cur, None))
    if best_v <= cur + 1e-9:
        best_i, best_v = None, cur + 1e-9
    cnt = Counter(faces)
    name = eval_set(faces)[0]
    in_set = lambda i: cnt[faces[i]] >= 2 or name == "Sảnh"
    # (1)/(2) xúc xắc Ý Niệm (người dùng): < 4 -> gieo lại; 4-5 đã vào bộ, hoặc 6 -> giữ
    yn = [i for i, sp in enumerate(specs) if sp.y]
    low = [i for i in yn if i not in skip and faces[i] < 4]
    if low:
        return min(low, key=lambda i: faces[i])
    banned = {i for i in yn if faces[i] == 6 or (faces[i] >= 4 and name != "6 Điểm" and in_set(i))}
    if best_i in banned:
        alt = [(v, i) for v, i in cands if i not in banned and v > cur + 1e-9]
        best_v, best_i = max(alt) if alt else (cur, None)
    # (3) Trái Tim Truy Kích chưa nằm trong bộ -> gieo nó trước (vào bộ mới được thêm tầng Truy Kích)
    lone = [i for i, sp in enumerate(specs) if sp.tim and not sp.y and not in_set(i) and not sp.max_face and i not in skip]
    if lone:
        return lone[0]
    # (4) còn lượt mà vẫn có viên chưa vào bộ -> gieo lại viên thấp nhất (người dùng)
    if best_i is None:
        rest = [i for i in range(n) if not in_set(i) and faces[i] < 6 and not specs[i].max_face and i not in banned]
        if rest:
            return min(rest, key=lambda i: faces[i])
    return best_i


# ---------------------------------------------------------------------------------------------------------------------------------------
# Máy trạng thái
# ---------------------------------------------------------------------------------------------------------------------------------------
def next_state(screen: str, ctx: dict) -> str:
    """Việc kế tiếp theo MÀN đang thấy. screen: popup_qc | goi_y_lam_moi | goi_y_thay | chinh_xuc_xac | bang_bo | chon_xuc_xac | chon_ky_nang | ruong | van_may | ket_qua | sanh | tan_cong | tien_len.
    ctx: limit_reached (đủ max_levels/max_seconds), no_stamina (thấy mẫu `het_the_luc` = Thể Lực 0).
    Trả: 'stop' | 'cancel_refresh' | 'cancel_replace' | 'edit_dice' | 'close_qc' | 'close_qc_stop' (đóng popup rồi dừng) | 'close_bang' | 'attach' | 'pick_card' | 'open_chest' | 'spin' | 'battle' |
    'advance' | 'claim' (bấm Đã hiểu) | 'enter_level' (sảnh: vào ải, CHƯA làm) | 'wait'."""
    if ctx.get("limit_reached"):
        return "stop"
    if screen == "popup_qc":
        return "close_qc_stop" if ctx.get("no_stamina") else "close_qc"
    if screen == "goi_y_lam_moi":
        return "cancel_refresh"          # game đòi 100 kim cương để làm mới: LUÔN Hủy
    if screen == "goi_y_thay":
        return "cancel_replace"          # "Cấp kỹ năng cũ sẽ không được kế thừa": Hủy rồi chọn xúc xắc khác
    if screen == "chinh_xuc_xac":
        return "edit_dice"
    if ctx.get("no_stamina") and screen in ("tien_len", "tan_cong"):
        return "stop"
    return {
        "bang_bo": "close_bang", "chon_xuc_xac": "attach", "chon_ky_nang": "pick_card", "ruong": "open_chest", "van_may": "spin",
        "tan_cong": "battle", "tien_len": "advance", "ket_qua": "claim", "sanh": "enter_level",
    }.get(screen, "wait")


# ---------------------------------------------------------------------------------------------------------------------------------------
# Nhận diện ảnh + bấm (ảnh 720x1280, mẫu ở templates/dungsi/)
# ---------------------------------------------------------------------------------------------------------------------------------------
# Vùng tìm mỗi mẫu giao diện (x1, y1, x2, y2) và ngưỡng khớp riêng (mặc định cfg["thr"])
REGION = {
    "tien_len": (230, 980, 490, 1200), "tan_cong": (230, 980, 490, 1200), "chon_ky_nang": (100, 140, 620, 290),
    "lam_moi": (220, 950, 500, 1050), "phat_hien_ruong": (100, 180, 620, 350), "mo_ruong": (190, 980, 530, 1090),
    "van_may": (190, 980, 530, 1090), "bang_bo": (200, 160, 520, 250), "x_bang_bo": (570, 150, 700, 260),
    "qc_title": (40, 430, 420, 560), "x_qc": (540, 440, 700, 580), "het_the_luc": (270, 1140, 440, 1215),
    "ket_qua": (90, 300, 630, 420), "da_hieu": (220, 770, 500, 870), "sanh": (0, 0, 270, 85), "attach": (220, 720, 500, 805),
    "tieu_hao": (240, 1180, 450, 1235), "goi_y_title": (240, 280, 480, 360), "goi_y_lam_moi": (200, 430, 520, 540), "goi_y_thay": (100, 440, 620, 540),
    "btn_huy": (90, 660, 340, 760), "btn_xac_nhan": (390, 660, 640, 760), "chinh_xuc_xac": (200, 610, 520, 690),
    "btn_chinh_sua": (240, 800, 480, 890), "btn_hoan_thanh": (240, 800, 480, 890),
    "xuc_xac_popup": (200, 610, 520, 690), "btn_xac_nhan_xx": (240, 800, 480, 890),
}
THR = {"qc_title": 0.75, "het_the_luc": 0.85, "attach": 0.75, "goi_y_title": 0.8, "goi_y_lam_moi": 0.8, "goi_y_thay": 0.8, "chinh_xuc_xac": 0.8,
       "btn_huy": 0.8, "btn_xac_nhan": 0.8, "btn_chinh_sua": 0.85, "btn_hoan_thanh": 0.85}
DICE_CX = (95, 225, 357, 488, 618)        # tâm xúc xắc trên bàn
LABEL_CX = (100, 231, 362, 493, 624)      # tâm nhãn "+N" dưới xúc xắc
CARD_CY = (413, 616, 820)                 # tâm 3 thẻ kỹ năng
ATTACH_NEEDS = ("y_niem", "tim_truy_kich", "diem_cao_nhat", "kich_hoat", "trung_doc", "poison", "diem_cao_hon", "ngau_nhien_1_6", "doi_diem")
BTN_XY = {"huy": (217, 710), "xac_nhan": (510, 710), "chinh_sua": (360, 845), "hoan_thanh": (360, 845), "xac_nhan_xx": (360, 845)}   # nút popup "Gợi ý" / "Chỉnh Xúc Xắc"


def _tpl_dir_default() -> str:
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "dungsi")
    return here if os.path.isdir(here) else os.path.join("templates", "dungsi")


def _imread(path):
    try:
        data = np.fromfile(path, dtype=np.uint8)
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except Exception:
        return None


def _cream(img):
    """Mặt nạ chữ kem/trắng của tiêu đề thẻ (không phụ thuộc màu nền xanh/cam/đỏ). img BGR."""
    b, g, r = img[..., 0], img[..., 1], img[..., 2]
    return (((r > 235) & (g > 200) & (b > 170)) * 255).astype(np.uint8)


def _warm(img):
    """Mặt nạ chữ kem (đỏ cao hơn xanh dương rõ) của dòng "Tiêu hao Thể Lực" - không phụ thuộc nền."""
    b, r = img[..., 0].astype(int), img[..., 2].astype(int)
    return (((r > 190) & (r - b > 15)) * 255).astype(np.uint8)


def _gold(img):
    """Mặt nạ chữ vàng của nhãn "+N" dưới xúc xắc."""
    b, g, r = img[..., 0], img[..., 1], img[..., 2]
    return (((r > 200) & (g > 160) & (b < 200)) * 255).astype(np.uint8)


def read_stamina_zero(scr) -> Optional[bool]:
    """Số Thể Lực cạnh biểu tượng tia sét có đúng là "0/.." không. True/False; None = không đọc được (vd màn bị popup làm tối)."""
    reg = scr[1160:1198, 260:460]
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV)
    bolt = (hsv[..., 0] >= 12) & (hsv[..., 0] <= 35) & (hsv[..., 1] > 180) & (hsv[..., 2] > 150)
    cols = np.where(bolt.sum(axis=0) >= 3)[0]
    cols = cols[cols < 110]
    if len(cols) < 5:
        return None
    x0 = int(cols.max()) + 3
    txt = cv2.resize(reg[:, x0:x0 + 45], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    b, r = txt[..., 0].astype(int), txt[..., 2].astype(int)
    mask = (((r > 185) & (r - b > 12)) * 255).astype(np.uint8)
    cnts, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hier is None:
        return None
    glyphs = sorted((cv2.boundingRect(c) + (i,) for i, c in enumerate(cnts)
                     if hier[0][i][3] < 0 and cv2.boundingRect(c)[3] >= 40), key=lambda g: g[0])
    if not glyphs:
        return None
    x, y, w, h, i = glyphs[0]
    holes = [cv2.boundingRect(c) for j, c in enumerate(cnts) if hier[0][j][3] == i and cv2.contourArea(c) > 30]
    return len(holes) == 1 and holes[0][3] >= 0.6 * h      # "0" = 1 lỗ cao gần hết chữ (9/6/4 lỗ thấp, 8 hai lỗ, 1/2/3 không lỗ)


class Templates:
    """Mọi mẫu của bot, nạp 1 lần: ui[loại] (xám), title[khoá] (mặt nạ chữ), icon[khoá] (xám), face[giá trị] (mặt nạ), rr[n] (xám), die[loại] (BGR)."""

    def __init__(self, tpl_dir: str):
        self.dir = tpl_dir
        self.ui: Dict[str, list] = {}
        self.title: Dict[str, list] = {}
        self.icon: Dict[str, list] = {}
        self.face: Dict[int, list] = {}
        self.rr: Dict[int, list] = {}
        self.die: Dict[str, list] = {}
        names = sorted(os.listdir(tpl_dir)) if os.path.isdir(tpl_dir) else []
        for name in names:
            self._add(name, _imread(os.path.join(tpl_dir, name)))
        try:      # mẫu NHÚNG SẴN (bản 5): chỉ nạp mẫu mà thư mục templates/dungsi chưa có file cùng tên
            from bots.dungsi_templates_data import EXTRA_TEMPLATES
        except Exception:
            try:      # chạy trực tiếp file này (không có gói `bots`): nạp theo đường dẫn cạnh file
                import importlib.util
                _sp = importlib.util.spec_from_file_location("dungsi_templates_data", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungsi_templates_data.py"))
                _mod = importlib.util.module_from_spec(_sp)
                _sp.loader.exec_module(_mod)
                EXTRA_TEMPLATES = _mod.EXTRA_TEMPLATES
            except Exception:
                EXTRA_TEMPLATES = {}
        have = set(names)
        for name, b64 in EXTRA_TEMPLATES.items():
            if name in have:
                continue
            try:
                import base64
                img = cv2.imdecode(np.frombuffer(base64.b64decode(b64), dtype=np.uint8), cv2.IMREAD_COLOR)
            except Exception:
                img = None
            self._add(name, img)

    def _add(self, name, img):
        m = re.match(r"^dungsi_(.+)_(\d+)\.(png|jpg|jpeg|bmp)$", name, re.I)
        if not m or img is None or img.shape[0] < 6 or img.shape[1] < 6:
            return
        stem = m.group(1)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        mc = re.match(r"^card_(.+)_(title|icon)$", stem)
        if mc:
            (self.title if mc.group(2) == "title" else self.icon).setdefault(mc.group(1), []).append(_cream(img) if mc.group(2) == "title" else gray)
        elif re.match(r"^face_\d$", stem):
            self.face.setdefault(int(stem[-1]), []).append(_gold(img))
        elif stem == "tieu_hao":
            self.ui.setdefault(stem, []).append(_warm(img))
        elif re.match(r"^rr_\d$", stem):
            self.rr.setdefault(int(stem[-1]), []).append(gray)
        elif stem.startswith("die_"):
            self.die.setdefault(stem[4:], []).append(img)
        else:
            self.ui.setdefault(stem, []).append(gray)

    def ready(self) -> bool:
        return all(k in self.ui for k in ("tien_len", "tan_cong", "chon_ky_nang")) and bool(self.face) and bool(self.title)


_TPL_CACHE: Dict[str, Templates] = {}


def load_templates(tpl_dir: Optional[str] = None) -> Templates:
    tpl_dir = tpl_dir or _tpl_dir_default()
    if tpl_dir not in _TPL_CACHE:
        _TPL_CACHE[tpl_dir] = Templates(tpl_dir)
    return _TPL_CACHE[tpl_dir]


def _match(img, tpl, region=None):
    """Điểm khớp cao nhất (TM_CCOEFF_NORMED) của `tpl` trong `img` (cùng loại ảnh) + tâm. region = (x1,y1,x2,y2)."""
    x0 = y0 = 0
    if region:
        x0, y0, x1, y1 = region
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        img = img[y0:int(y1), x0:int(x1)]
    if img.shape[0] < tpl.shape[0] or img.shape[1] < tpl.shape[1]:
        return 0.0, None
    if tpl.std() < 1e-6:
        return 0.0, None
    res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if mx != mx:     # NaN
        return 0.0, None
    return float(mx), (x0 + loc[0] + tpl.shape[1] // 2, y0 + loc[1] + tpl.shape[0] // 2)


class DungSiBot:
    def __init__(self, adb, tpls: Templates, log=None, should_stop=None, now=time.time, sleep=time.sleep, **cfg):
        self.adb, self.t = adb, tpls
        self.log = log or (lambda level, msg: print(f"[{level}] {msg}"))
        self.should_stop = should_stop or (lambda: False)
        self.now, self.sleep = now, sleep
        c = {"test": False, "thr": 0.80, "max_levels": 0, "max_seconds": 0, "loop_s": 0.6, "reroll_wait_s": 1.0, "attack_wait_s": 3.0,
             "same_act_max": 8, "unknown_max_s": 40, "stop_at_lobby": True, "truy_w": 1.0, "q_bonus": 2.0, "debug": True, "weapon": "gay_go"}
        c.update({k: v for k, v in cfg.items() if v is not None})
        self.c = c
        # --- bộ nhớ (reset mỗi ải) ---
        self.n_dice = START_DICE
        self.last_kinds = ["plain"] * MAX_DICE
        self.max_slots = set()            # ô xúc xắc đã gắn "Điểm Cao Nhất" (bàn không hiện nên phải nhớ)
        self.skill_slots: Dict[int, str] = {}      # ô -> "y_niem" | "tim" đã biết (giữ cả ải, ảnh đọc hụt cũng không quên)
        self.skill_undo = None                      # để hoàn tác nếu Hủy popup thay kỹ năng
        self.q_slots: set = set()                   # ô có xúc xắc "?" (vòng quay truy kích)
        self.pending_attach: Optional[str] = None
        self.taps_left: Optional[int] = None
        self.last_attack_t = 0.0
        self.just_refreshed = False
        self.pending_refresh_keys: Optional[list] = None
        self.refresh_ok = True
        self.attach_blocked: set = set()    # ô game báo "Cấp kỹ năng cũ sẽ không được kế thừa" (ô đã có kỹ năng)
        self.attach_slot: Optional[int] = None
        self._last_attach_key: Optional[str] = None
        self.edits: Dict[int, int] = {}      # ô -> số lần đã dùng thẻ "Đổi Điểm" (mỗi lần 2 mặt ngẫu nhiên -> 6)
        self.sua_taps = 0                    # số lần bấm "Chỉnh Sửa" trong popup hiện tại
        self.attach_forced = False          # đã hết ô trống: chủ động thay kỹ năng cũ -> popup Gợi ý thì bấm Xác nhận
        self.levels_done = 0
        self.spin_taps = 0
        self.stop_reason = ""

    # ---------------- tiện ích ----------------
    def _L(self, msg, level="info"):
        self.log(level, f"[auto_dungsi] {msg}")

    def _shot(self):
        try:
            return self.adb.screencap_fast()
        except Exception:
            return None

    def _find(self, scr, kind, thr=None):
        """(điểm, (x, y)) nếu mẫu loại `kind` khớp >= ngưỡng, ngược lại None."""
        thr = thr if thr is not None else THR.get(kind, self.c["thr"])
        gray = cv2.cvtColor(scr, cv2.COLOR_BGR2GRAY)
        best = (0.0, None)
        for tpl in self.t.ui.get(kind, []):
            sc, pos = _match(gray, tpl, REGION.get(kind))
            if sc > best[0]:
                best = (sc, pos)
        return best if best[0] >= thr and best[1] else None

    def _tap(self, x, y, why):
        if self.c["test"]:
            self._L(f"[TEST] sẽ bấm {why} tại ({int(x)},{int(y)})")
            return
        self._L(f"bấm {why} ({int(x)},{int(y)})")
        self.adb.tap_px(x, y)

    def _wait(self, s):
        end = self.now() + s
        while self.now() < end and not self.should_stop():
            self.sleep(min(0.2, max(0.0, end - self.now())))

    def _debug(self, scr, tag):
        try:
            from bots import debug_images_enabled, debug_path
            if not (self.c["debug"] and debug_images_enabled()):
                return
            d = debug_path("dungsi")
            os.makedirs(d, exist_ok=True)
            cv2.imwrite(os.path.join(d, f"{tag}_{int(self.now())}.png"), scr)
        except Exception:
            pass

    # ---------------- nhận diện ----------------
    def classify(self, scr) -> str:
        """Tên MÀN đang thấy (xem `next_state`); "?" nếu không nhận ra."""
        if self._find(scr, "goi_y_title"):          # popup "Gợi ý" (chồng lên màn Chọn Kỹ Năng): xem nội dung để biết loại
            lm, th = self._find(scr, "goi_y_lam_moi"), self._find(scr, "goi_y_thay")
            if lm and (not th or lm[0] >= th[0]):
                return "goi_y_lam_moi"
            if th:
                return "goi_y_thay"
            if self._find(scr, "btn_huy"):
                return "goi_y_lam_moi"      # popup "Gợi ý" lạ: không tiêu gì -> Hủy
        if self._find(scr, "chinh_xuc_xac") or self._find(scr, "xuc_xac_popup", 0.7):
            return "chinh_xuc_xac"
        for kind, name in (("qc_title", "popup_qc"), ("bang_bo", "bang_bo"), ("ket_qua", "ket_qua"), ("sanh", "sanh"),
                           ("attach", "chon_xuc_xac"), ("chon_ky_nang", "chon_ky_nang")):   # attach TRƯỚC: màn gắn xúc xắc cũng khớp biểu ngữ chọn kỹ năng
            if self._find(scr, kind):
                return name
        if self._find(scr, "phat_hien_ruong"):
            return "ruong"
        mr, vm = self._find(scr, "mo_ruong", 0.8), self._find(scr, "van_may", 0.8)   # 2 nút giống nhau -> lấy nút khớp hơn
        if mr or vm:
            return "ruong" if (mr and (not vm or mr[0] > vm[0])) else "van_may"
        if self._find(scr, "tan_cong"):
            return "tan_cong"
        if self._find(scr, "tien_len"):
            return "tien_len"
        faces, _ = self.read_board(scr)       # tutorial/bàn tay che nút Tấn Công: vẫn nhận ra trận đấu nhờ nhãn "+N" dưới xúc xắc
        if sum(1 for f in faces if f > 0) >= 3 and all(f >= 0 for f in faces):
            return "tan_cong"
        x0, y0, x1, y1 = REGION["tieu_hao"]      # tutorial/bàn tay che nút Tiến Lên (xúc xắc "+0"): nhận bằng dòng chữ Thể Lực
        region = _warm(scr[y0:y1, x0:x1])
        if any(_match(region, tp)[0] >= 0.75 for tp in self.t.ui.get("tieu_hao", [])):
            return "tien_len"
        return "?"

    def read_cards(self, scr, slots=(0, 1, 2)) -> list:
        """Các thẻ trên màn Chọn Kỹ Năng: [{slot, key (loại thẻ của bot), tkey (khoá mẫu), score, level_up}] (thẻ không có tiêu đề bị bỏ)."""
        out = []
        gray = cv2.cvtColor(scr, cv2.COLOR_BGR2GRAY)
        for i in slots:
            y0 = HEAD_Y[i]
            reg = scr[y0 + 3:y0 + 51, 240:690]
            if reg.size == 0:
                continue
            mask = _cream(reg)
            cols = np.where(mask.any(axis=0))[0]
            if len(cols) < 15:
                continue
            width = int(cols.max() - cols.min())
            best = (0.0, None, 0)
            for tkey, tpls in self.t.title.items():
                for tp in tpls:
                    sc, _ = _match(mask, tp)
                    if sc > best[0]:
                        best = (sc, tkey, tp.shape[1])
            sc, tkey, tw = best
            if sc < 0.55:     # dự phòng: biểu tượng
                tkey, sc, tw = None, 0.0, 0
                icon_reg = gray[y0 + 40:y0 + 135, 60:200]
                for k, tpls in self.t.icon.items():
                    for tp in tpls:
                        s2, _ = _match(icon_reg, tp)
                        if s2 > sc:
                            sc, tkey = s2, k
                if sc < 0.70:
                    tkey = None
            key = TEMPLATE_CARD_KEY.get(tkey, "other") if tkey else "other"
            level_up = bool(tw) and width - tw > 70       # đuôi "·1 cấp +1" dài hơn nhiều so với "·1"
            out.append({"slot": i, "key": key, "tkey": tkey, "score": round(sc, 2), "level_up": level_up})
        return out

    def rarity(self, scr) -> str:
        b, g, r = (int(v) for v in scr[HEAD_Y[0] + 14, 60])
        return rarity_from_rgb((r, g, b))

    def read_taps(self, scr) -> Optional[int]:
        """Số lượt gieo lại còn ("3/3" hoặc "2/3" có mẫu; còn lại None)."""
        gray = cv2.cvtColor(scr, cv2.COLOR_BGR2GRAY)
        best, val = 0.0, None
        for n, tpls in self.t.rr.items():
            for tp in tpls:
                sc, _ = _match(gray, tp, (270, 945, 360, 995))
                if sc > best:
                    best, val = sc, n
        self.rr_score = best
        return val if best >= 0.85 else None

    def read_board(self, scr):
        """(faces[5], kinds[5]): mặt mỗi ô (0 = ô khoá, -1 = không đọc được); kinds = plain|y_niem|tim."""
        faces, kinds = [], []
        for lx, cx in zip(LABEL_CX, DICE_CX):
            reg = _gold(scr[926:953, lx - 30:lx + 30])
            best, val = 0.0, -1
            if reg.any():
                for v, tpls in self.t.face.items():
                    for tp in tpls:
                        sc, _ = _match(reg, tp)
                        if sc > best:
                            best, val = sc, v
            faces.append(val if best >= 0.6 else -1)
            top = scr[802:874, max(0, cx - 50):cx + 50]
            kb, kv, qb = 0.0, "plain", 0.0
            for k, tpls in self.t.die.items():
                for tp in tpls:
                    sc, _ = _match(top, tp)
                    if k == "q":
                        qb = max(qb, sc)
                    elif sc > kb:
                        kb, kv = sc, k
            if qb >= 0.85 and qb > kb + 0.05:       # xúc xắc "?" (vòng quay truy kích): ngưỡng chặt để khỏi nhầm
                kinds.append("q")
            else:
                kinds.append(kv if kb >= 0.6 else "plain")
        return faces, kinds

    def read_tray(self, scr, n):
        """Màu từng xúc xắc trong khay ở màn gắn kỹ năng (n viên, căn giữa cách nhau 117px): "plain" (nâu/kem, CHƯA có kỹ năng) | "blue" (Truy Kích) |
        "green" (Độc). Đo theo sắc độ (hue) nên không cần ảnh mẫu."""
        hsv = cv2.cvtColor(scr, cv2.COLOR_BGR2HSV)
        out = []
        for i in range(n):
            cx = int(round(360 + (i - (n - 1) / 2.0) * 117))
            reg = hsv[950:1030, max(0, cx - 35):cx + 35]
            h, sat = reg[..., 0].astype(int), reg[..., 1].astype(int)
            m = sat > 60
            hue = int(np.median(h[m])) if m.any() else 20
            out.append("blue" if 90 <= hue <= 125 else "green" if 35 <= hue <= 80 else "plain")
        return out

    def read_tray_specs(self, scr, n, dy=0):
        """Kỹ năng THẬT của từng xúc xắc đọc từ KHAY (n viên, căn giữa cách nhau 117px): dy = 0 ở màn gắn xúc xắc (khay y~990), 166 ở màn Chọn Kỹ Năng (y~1156).
        Ảnh mẫu `die_*` khớp huy hiệu trên đầu xúc xắc (y_niem / tim / q = xúc xắc "?" lạ); không khớp mà xanh dương = kỹ năng lạ ("other"), xanh lá = Độc.
        Ô nhớ `max_slots` (Điểm Cao Nhất) và `edits` (Đổi Điểm) lấy từ bộ nhớ của bot. Trả list DieSpec."""
        specs = []
        for i in range(n):
            cx = int(round(360 + (i - (n - 1) / 2.0) * 117))
            reg = scr[900 + dy:1000 + dy, max(0, cx - 60):cx + 60]
            sc_by = {}
            for k, tpls in self.t.die.items():
                for tp in tpls:
                    sc, _ = _match(reg, tp)
                    sc_by[k] = max(sc_by.get(k, 0.0), sc)
            best = max(sc_by, key=sc_by.get) if sc_by else "plain"
            if best == "q" and not (sc_by["q"] >= 0.9 and sc_by["q"] > sc_by.get("tim", 0.0) + 0.08):
                best = max((k for k in sc_by if k != "q"), key=sc_by.get, default="plain")
            kind = best if sc_by.get(best, 0.0) >= 0.6 else "plain"
            if kind == "plain":     # huy hiệu không khớp: xem màu thân xúc xắc (khay màn Chọn Kỹ Năng thấp hơn 166px)
                hsv = cv2.cvtColor(scr[950 + dy:1030 + dy, max(0, cx - 35):cx + 35], cv2.COLOR_BGR2HSV)
                h, sat = hsv[..., 0].astype(int), hsv[..., 1].astype(int)
                m = sat > 60
                hue = int(np.median(h[m])) if m.any() else 20
                kind = "poison" if 35 <= hue <= 80 else "other" if 90 <= hue <= 125 else "plain"
            if kind == "q" or (kind == "other" and i in self.q_slots):
                kind = "q"
                self.q_slots.add(i)
            elif kind in ("plain", "other") and i in self.skill_slots:     # khay không nhận ra nhưng bot đã biết ô này
                kind = self.skill_slots[i]
            sp = DieSpec("y_niem", 1) if kind == "y_niem" else DieSpec("tim", 1) if kind == "tim" else DieSpec(kind if kind == "q" else kind if kind in ("poison", "other") else "plain")
            if i in self.max_slots:
                sp.max_face = True
            sp.e = min(4, 2 * self.edits.get(i, 0))
            specs.append(sp)
        return specs

    def _remember(self, kinds):
        for i, k in enumerate(kinds):
            if k in ("y_niem", "tim"):
                self.skill_slots[i] = k
            elif k == "q":
                self.q_slots.add(i)

    # ---------------- xử lý từng màn ----------------
    def _specs_for(self, slots, kinds):
        specs = []
        for i in slots:
            k = self.skill_slots.get(i, kinds[i])
            sp = DieSpec("y_niem", 1) if k == "y_niem" else DieSpec("tim", 1) if k == "tim" else DieSpec()
            if i in self.max_slots:
                sp.max_face = True
            sp.e = min(4, 2 * self.edits.get(i, 0))
            specs.append(sp)
        return specs

    def _battle(self, scr):
        wait = self.c["attack_wait_s"] - (self.now() - self.last_attack_t)
        if wait > 0:
            self._wait(wait)
            scr = self._shot()
            if scr is None:
                return "wait"
        faces, kinds = self.read_board(scr)
        active = [i for i, f in enumerate(faces) if f > 0]
        if not active or any(f < 0 for f in faces):
            self._L(f"chưa đọc được xúc xắc {faces} - chờ")
            return "wait"
        self.n_dice = len(active)
        self.last_kinds = list(kinds)
        self._remember(kinds)
        rt = self.read_taps(scr)
        if self.taps_left is None:
            self.taps_left = REROLLS_PER_TURN if rt is None else rt
        elif rt is not None and (rt <= self.taps_left or self.rr_score >= 0.95):   # tăng lại (bấm hụt) chỉ khi khớp rất chắc
            self.taps_left = rt
        fs = [faces[i] for i in active]
        specs = self._specs_for(active, kinds)
        bonus = float(self.c.get("q_bonus", 2.0)) if self.q_slots & set(active) else 0.0
        idx = choose_reroll(fs, self.taps_left, specs, self.c["truy_w"], tap_bonus=bonus)
        name, coef = eval_set(fs)
        if idx is None:
            self._L(f"[BẢN 12] kỹ năng {[sp.cls()[:2] for sp in specs]} | TẤN CÔNG: mặt {fs} -> {name} x{coef} (còn {self.taps_left} lượt gieo, không gieo thêm)")
            x, y = (self._find(scr, "tan_cong") or (None, UI_XY["tan_cong"]))[1]
            self._tap(x, y, "Tấn Công")
            self.taps_left = None
            self.last_attack_t = self.now()
            return "attack"
        slot = active[idx]
        self._L(f"[BẢN 12] kỹ năng {[sp.cls()[:2] for sp in specs]} | gieo lại ô {slot + 1} (mặt {fs}, {name} x{coef}, còn {self.taps_left} lượt)")
        self._tap(DICE_CX[slot], UI_XY["board_dice_y"], f"xúc xắc ô {slot + 1}")
        self.taps_left -= 1
        self._wait(self.c["reroll_wait_s"])
        return "reroll"

    def _pick(self, scr):
        cards = self.read_cards(scr)
        if not cards:
            self._L("màn chọn thẻ nhưng không đọc được thẻ - chờ")
            return "wait"
        keys = [c["key"] for c in cards]
        rar = self.rarity(scr)
        desc = ", ".join(f"{c['tkey'] or '?'}({c['score']}){'↑' if c['level_up'] else ''}" for c in cards)
        # làm mới có đổi thẻ không?
        if self.pending_refresh_keys is not None:
            if keys == self.pending_refresh_keys:
                self.refresh_ok = False
                self._L("làm mới không đổi thẻ -> không làm mới nữa")
            self.pending_refresh_keys = None
        if (not self.just_refreshed and self.refresh_ok and
                should_refresh([], 1, rar, self.n_dice, self.c, keys=keys)):
            hit = self._find(scr, "lam_moi")
            x, y = hit[1] if hit else UI_XY["lam_moi"]
            self._L(f"thẻ {rar or '?'}: {desc} -> LÀM MỚI")
            self._tap(x, y, "Làm mới")
            self.just_refreshed = True
            self.pending_refresh_keys = keys
            self._wait(1.2)
            return "refresh"
        cfg = dict(self.c)
        cfg["has_max"] = bool(self.max_slots)
        try:      # Đổi Điểm chỉ đáng chọn khi còn xúc xắc Ý Niệm / Trái Tim chưa đủ 2 lần đổi (và chưa có Điểm Cao Nhất)
            cfg["has_target"] = any((sp.y or sp.tim) and not sp.max_face and sp.e < 4 for sp in self.read_tray_specs(scr, max(1, min(MAX_DICE, self.n_dice)), 166))
        except Exception:
            cfg["has_target"] = True
        idx, why = pick_card([], self.n_dice, cfg, keys=keys)
        card = cards[idx]
        self._L(f"thẻ {rar or '?'}: {desc} -> chọn thẻ {card['slot'] + 1} ({why}){' [nâng cấp]' if card['level_up'] else ''}")
        self._tap(UI_XY["card_x"], CARD_CY[card["slot"]], f"thẻ {card['slot'] + 1}")
        self.just_refreshed = False
        self.pending_attach = None if card["level_up"] else card["key"]
        if card["key"] == "mo_khoa" and not card["level_up"]:
            self.n_dice = min(MAX_DICE, self.n_dice + 1)
            self.pending_attach = None
        self._wait(1.5)
        return "pick"

    def _attach(self, scr):
        key = self.pending_attach
        if key is None:
            cs = self.read_cards(scr, slots=(1,))
            key = cs[0]["key"] if cs else "other"
        self._last_attach_key = key
        n = max(1, min(MAX_DICE, self.n_dice))
        specs = self._specs_for(range(n), self.last_kinds)
        blocked = set(self.attach_blocked)     # ô game đã từ chối (popup thay kỹ năng) - luôn chặn
        try:      # KHAY là nguồn đúng nhất (bàn đấu bị tối + bot có thể nhớ sai): đọc kỹ năng từng ô, ô đã có kỹ năng -> chặn (tránh popup "thay kỹ năng")
            specs = self.read_tray_specs(scr, n)
            for i, sp in enumerate(specs):
                share = (key == "diem_cao_nhat" and sp.y and not sp.max_face) or (key == "y_niem" and sp.max_face and not sp.y)
                if sp.kind != "plain" and not share:      # Điểm Cao Nhất + Ý Niệm được chung 1 viên
                    blocked.add(i)
        except Exception:
            pass
        slot = choose_attach(key, specs, blocked)
        slot = 0 if slot is None else slot
        self.attach_slot = slot
        self.attach_forced = slot in blocked and key != "doi_diem"      # Đổi Điểm không dính popup thay kỹ năng
        x = 360 + (slot - (n - 1) / 2.0) * 117
        self._L(f"gắn thẻ '{key}' vào xúc xắc ô {slot + 1}/{n}" + (" (hết ô trống: thay kỹ năng cũ)" if self.attach_forced else ""))
        self._tap(x, UI_XY["tray_dice_y_attach"], f"xúc xắc {slot + 1} trong khay")
        if key == "doi_diem":
            self.edits[slot] = self.edits.get(slot, 0) + 1
        self.skill_undo = (slot, self.skill_slots.get(slot))
        if key == "diem_cao_nhat":
            self.max_slots.add(slot)
        elif key == "y_niem":
            self.last_kinds[slot] = self.skill_slots[slot] = "y_niem"
        elif key == "tim_truy_kich":
            self.last_kinds[slot] = self.skill_slots[slot] = "tim"
        self.pending_attach = None
        self._wait(1.5)
        return "attach"

    def _popup_btn(self, scr, kind, why):
        hit = self._find(scr, "btn_" + kind, 0.75)
        x, y = hit[1] if hit else BTN_XY[kind]
        self._tap(x, y, why)

    def _reset_level(self):
        self.attach_blocked = set()
        self.attach_slot = None
        self.attach_forced = False
        self.edits = {}
        self.n_dice = START_DICE
        self.last_kinds = ["plain"] * MAX_DICE
        self.max_slots = set()
        self.skill_slots = {}
        self.skill_undo = None
        self.q_slots = set()
        self.pending_attach = None
        self.taps_left = None

    def step(self, scr) -> str:
        """Xử lý 1 ảnh: trả hành động đã làm ('stop' = kết thúc)."""
        screen = self.classify(scr)
        if screen != "chinh_xuc_xac":
            self.sua_taps = 0
        no_st = bool(self._find(scr, "het_the_luc")) and read_stamina_zero(scr) is not False
        if screen == "popup_qc":
            hit = self._find(scr, "x_qc")
            x, y = hit[1] if hit else UI_XY["x_qc"]
            self._L("popup Siêu Ưu Đãi" + (" + Thể Lực 0 -> đóng rồi DỪNG" if no_st else " -> đóng"))
            self._tap(x, y, "X popup")
            self._wait(1.0)
            if no_st:
                self.stop_reason = "hết Thể Lực"
                return "stop"
            return "close_qc"
        if screen == "goi_y_lam_moi":
            self._L("popup 'Gợi ý': làm mới tốn 100 kim cương (hết lượt miễn phí) -> HỦY, không làm mới nữa", "warn")
            self._popup_btn(scr, "huy", "Hủy")
            self.refresh_ok = False
            self.pending_refresh_keys = None
            self.just_refreshed = False
            self._wait(1.0)
            return "cancel_refresh"
        if screen == "goi_y_thay":
            if self.attach_forced or self.attach_slot is None:
                self._L("popup 'Gợi ý': thay kỹ năng cũ (không còn ô trống) -> Xác nhận")
                self._popup_btn(scr, "xac_nhan", "Xác nhận")
                self.attach_forced = False
                self._wait(1.0)
                return "confirm_replace"
            self._L(f"popup 'Gợi ý': ô {self.attach_slot + 1} đã có kỹ năng (cấp cũ mất) -> HỦY, chọn xúc xắc khác")
            self.attach_blocked.add(self.attach_slot)
            if self.skill_undo and self.skill_undo[0] == self.attach_slot:      # thẻ không được gắn -> trả lại trí nhớ cũ
                old = self.skill_undo[1]
                if old:
                    self.skill_slots[self.attach_slot] = old
                else:
                    self.skill_slots.pop(self.attach_slot, None)
                if self._last_attach_key == "diem_cao_nhat":
                    self.max_slots.discard(self.attach_slot)
            self._popup_btn(scr, "huy", "Hủy")
            self.pending_attach = self.pending_attach or self._last_attach_key
            self._wait(1.0)
            return "cancel_replace"
        if screen == "chinh_xuc_xac":
            # Thẻ "Đổi Điểm": popup chỉnh mặt xúc xắc. CHƯA rõ luật chỉnh (xem docstring mục 5) -> chỉ bấm nút đang hiện để thoát, KHÔNG chỉnh mặt nào.
            self._L("popup thẻ Đổi Điểm (2 mặt ngẫu nhiên -> 6): Chỉnh Sửa -> Hoàn Thành -> Xác Nhận")
            if self._find(scr, "btn_xac_nhan_xx", 0.7):
                self._popup_btn(scr, "xac_nhan_xx", "Xác Nhận")
            elif self._find(scr, "btn_hoan_thanh"):
                self._popup_btn(scr, "hoan_thanh", "Hoàn Thành")
            elif self.sua_taps < 2:
                self.sua_taps += 1
                self._popup_btn(scr, "chinh_sua", "Chỉnh Sửa")
            else:
                self._L("đã bấm Chỉnh Sửa nhiều lần mà popup không đổi", "warn")
                return "wait"
            self._wait(1.2)
            return "edit_dice"
        if screen == "bang_bo":
            hit = self._find(scr, "x_bang_bo")
            x, y = hit[1] if hit else UI_XY["x_bang_bo"]
            self._tap(x, y, "X bảng Bộ Xúc Xắc")
            self._wait(0.8)
            return "close_bang"
        if screen == "ket_qua":
            hit = self._find(scr, "da_hieu")
            x, y = hit[1] if hit else UI_XY["da_hieu"]
            self.levels_done += 1
            self._L(f"KHIÊU CHIẾN THÀNH CÔNG (ải thứ {self.levels_done}) -> Đã hiểu")
            self._tap(x, y, "Đã hiểu")
            self._reset_level()
            self._wait(2.0)
            if self.c["max_levels"] and self.levels_done >= self.c["max_levels"]:
                self.stop_reason = f"đủ {self.c['max_levels']} ải"
                return "stop"
            return "claim"
        if screen == "sanh":
            if self.c["stop_at_lobby"]:
                self.stop_reason = "đã về sảnh khu vực (bot chưa tự vào ải kế)"
                return "stop"
            return "wait"
        if screen == "chon_ky_nang":
            return self._pick(scr)
        if screen == "chon_xuc_xac":
            return self._attach(scr)
        if screen == "ruong":
            hit = self._find(scr, "mo_ruong")
            x, y = hit[1] if hit else UI_XY["mo_ruong"]
            self._L("mở rương")
            self._tap(x, y, "Mở rương")
            self._wait(1.5)
            return "open_chest"
        if screen == "van_may":
            self.spin_taps += 1
            if self.spin_taps > 4:
                self._L("đã bấm Thử Vận May nhiều lần mà chưa đổi màn", "warn")
                return "wait"
            hit = self._find(scr, "van_may")
            x, y = hit[1] if hit else UI_XY["van_may"]
            self._L("quay Thử Vận May")
            self._tap(x, y, "Thử Vận May")
            self._wait(2.5)
            return "spin"
        self.spin_taps = 0
        if screen == "tan_cong":
            return self._battle(scr)
        if screen == "tien_len":
            if no_st:
                self.stop_reason = "hết Thể Lực (0/30)"
                return "stop"
            faces, kinds = self.read_board(scr)      # màn Tiến Lên cũng thấy huy hiệu xúc xắc -> ghi nhớ sớm
            self._remember(kinds)
            if any(f > 0 for f in faces):
                self.n_dice = sum(1 for f in faces if f > 0)
                self.last_kinds = list(kinds)
            hit = self._find(scr, "tien_len")
            x, y = hit[1] if hit else UI_XY["tien_len"]
            self._L("Tiến Lên")
            self._tap(x, y, "Tiến Lên")
            self._wait(2.0)
            return "advance"
        # màn lạ: thử đóng popup bằng nút X đã biết
        for kind in ("x_qc", "x_bang_bo"):
            hit = self._find(scr, kind, 0.85)
            if hit:
                self._L(f"màn lạ nhưng thấy nút {kind} -> bấm đóng")
                self._tap(hit[1][0], hit[1][1], kind)
                self._wait(1.0)
                return "close_unknown"
        return "unknown"

    def run(self) -> bool:
        if not self.t.ready():
            self._L(f"Thiếu ảnh mẫu trong {self.t.dir} (cần tien_len, tan_cong, chon_ky_nang, face_*, card_*) - giải nén dungsi_templates.zip", "error")
            return False
        t0 = self.now()
        self._L("bắt đầu" + (" (TEST - không bấm)" if self.c["test"] else ""))
        last_sig, same, unknown_since = None, 0, None
        while True:
            if self.should_stop():
                self._L("người dùng dừng")
                return True
            if self.c["max_seconds"] and self.now() - t0 > self.c["max_seconds"]:
                self._L("hết thời gian max_seconds - dừng")
                return True
            scr = self._shot()
            if scr is None or scr.size == 0:
                self._wait(1.0)
                continue
            act = self.step(scr)
            if act == "stop":
                self._L(f"DỪNG: {self.stop_reason}")
                return True
            if self.c["test"]:
                self._L(f"[TEST] màn: {self.classify(scr)} -> {act} (chế độ TEST chỉ chạy 1 vòng)")
                return True
            if act == "unknown":
                unknown_since = unknown_since or self.now()
                if self.now() - unknown_since > self.c["unknown_max_s"]:
                    self._debug(scr, "unknown")
                    self._L(f"màn lạ quá {self.c['unknown_max_s']}s -> dừng (kiểm ảnh trong bots/debug/dungsi/)", "warn")
                    return True
            else:
                unknown_since = None
            sig = (act, cv2.resize(cv2.cvtColor(scr, cv2.COLOR_BGR2GRAY), (24, 40)).tobytes())
            same = same + 1 if sig == last_sig and act not in ("wait", "unknown") else 0
            last_sig = sig
            if same >= self.c["same_act_max"]:
                self._debug(scr, "stuck")
                self._L(f"lặp '{act}' {same} lần mà màn không đổi -> dừng", "warn")
                return True
            self._wait(self.c["loop_s"])


_CFG_KEYS = ("test", "thr", "max_levels", "max_seconds", "loop_s", "reroll_wait_s", "attack_wait_s", "same_act_max", "unknown_max_s",
             "stop_at_lobby", "truy_w", "q_bonus", "debug", "weapon", "refresh_if_tier_ge", "max_dice")


def run_auto_dungsi_step(adb, step: dict, should_stop=None, log=None) -> bool:
    """Chạy 1 bước `auto_dungsi` (field xem mục 7 ở docstring đầu file)."""
    log = log or (lambda level, msg: print(f"[{level}] {msg}"))
    if cv2 is None:
        log("error", "[auto_dungsi] thiếu opencv (cv2)")
        return False
    tpls = load_templates(step.get("tpl_dir") or None)
    bot = DungSiBot(adb, tpls, log=log, should_stop=should_stop, **{k: step.get(k) for k in _CFG_KEYS})
    return bot.run()


def _cli_check(path: str):
    img = _imread(path)
    if img is None:
        print("không đọc được", path)
        return
    if img.shape[:2] != (1280, 720):
        print("CẢNH BÁO: ảnh", img.shape[1], "x", img.shape[0], "- bot cần 720x1280")
    bot = DungSiBot(None, load_templates(), log=lambda lv, m: print(lv, m), test=True)
    print("màn:", bot.classify(img))
    print("thẻ:", bot.read_cards(img), "độ hiếm:", bot.rarity(img))
    print("bàn:", bot.read_board(img), "lượt gieo:", bot.read_taps(img), "hết Thể Lực:", bool(bot._find(img, "het_the_luc")))


# ---------------------------------------------------------------------------------------------------------------------------------------
def _selftest() -> int:
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok &= good
        print(("OK  " if good else "LỖI"), name, "->", got, "" if good else f"(muốn {want})")

    # ---- phân loại thẻ (tên thật từ ảnh) ----
    for txt, want in [("Ý Niệm Truy Kích ·2", "y_niem"), ("Trái Tim Truy Kích ·1", "tim_truy_kich"), ("Điểm Cao Nhất", "diem_cao_nhat"),
                      ("Mở Khóa Xúc Xắc", "mo_khoa"), ("Tăng Hệ Số", "he_so"), ("Công Thủ Toàn Diện", "he_so"), ("Truy Kích Gấp Đôi", "truy_kich_stat"),
                      ("Bậc Thầy Truy Kích", "truy_kich_stat"), ("Tán Xạ Độc ·2", "poison"), ("Trúng Độc Hiện Hình", "trung_doc"),
                      ("Súng Săn Càn Quét", "weapon_other"), ("Khiên Mỗi Hiệp", "hp"), ("Điểm Cao Hơn", "diem_cao_hon"),
                      ("Ngẫu Nhiên 1 Hoặc 6", "ngau_nhien_1_6"), ("Gieo Lại Gây Độc ·1", "poison"), ("HP Tối Đa", "hp")]:
        check("thẻ " + txt, classify_card(txt), want)
    # ---- chọn thẻ theo các màn thật ----
    check("màn 100548 (đỏ): Gấp Đôi/Bậc Thầy/HP -> Truy Kích Gấp Đôi (trái nhất bậc 6)", pick_card(["Truy Kích Gấp Đôi", "Bậc Thầy Truy Kích", "HP Tối Đa"])[0], 0)
    check("màn 100319 (đỏ): Khiên/Công Thủ/Tăng Hệ Số -> Công Thủ (hệ số, trái trước)", pick_card(["Khiên Mỗi Hiệp", "Công Thủ Toàn Diện", "Tăng Hệ Số"])[0], 1)
    check("màn 100838 (trắng, 3 xúc xắc): Mở Khóa trước Trái Tim", pick_card(["Mở Khóa Xúc Xắc", "Trúng Độc Hiện Hình", "Trái Tim Truy Kích ·1"])[0], 0)
    check("màn 100842 (vàng): Ý Niệm thắng Điểm Cao Nhất", pick_card(["Tán Xạ Độc ·2", "Ý Niệm Truy Kích ·2", "Điểm Cao Nhất"])[0], 1)
    check("màn 100922 (trắng): Mở Khóa thắng Ý Niệm? KHÔNG - Ý Niệm trước", pick_card(["Mở Khóa Xúc Xắc", "Ý Niệm Truy Kích ·1", "Tán Xạ Độc ·1"])[0], 1)
    check("màn 101048 (trắng, đủ 5 xúc xắc): Ý Niệm thắng Tăng Hệ Số", pick_card(["Tăng Hệ Số", "Ý Niệm Truy Kích ·1", "Gieo Lại Gây Độc ·1"], 5)[0], 1)
    check("màn 101157 (vàng): Điểm Cao Hơn thắng Độc/Ngẫu nhiên", pick_card(["Điểm Cao Hơn", "Dấu Ấn Độc ·2", "Ngẫu Nhiên 1 Hoặc 6"])[0], 0)
    check("màn 101339 (trắng): Trị Liệu > Độc > Súng", pick_card(["Trị Liệu Liên Tục", "Gieo Lại Gây Độc ·1", "Súng Săn Càn Quét"])[0], 0)
    check("Mở Khóa khi đã đủ 5 xúc xắc bị tụt bậc", pick_card(["Mở Khóa Xúc Xắc", "Tăng Hệ Số"], 5)[0], 1)
    check("làm mới khi cả 3 thẻ độc/vũ khí (trắng)", should_refresh(["Tán Xạ Độc ·1", "Súng Săn Càn Quét", "Gieo Lại Gây Độc ·1"], 1, "trang"), True)
    check("không làm mới khi hết lượt miễn phí", should_refresh(["Tán Xạ Độc ·1"], 0), False)
    check("không làm mới màn trắng có thẻ thường", should_refresh(["Trị Liệu Liên Tục", "Gieo Lại Gây Độc ·1", "Súng Săn Càn Quét"], 1, "trang"), False)
    check("đỏ có Tăng Hệ Số: không làm mới", should_refresh(["Khiên Mỗi Hiệp", "Công Thủ Toàn Diện", "Tăng Hệ Số"], 1, "do"), False)
    check("đỏ có +% HP: không làm mới", should_refresh(["Khiên Mỗi Hiệp", "HP Tối Đa", "Tán Xạ Độc ·1"], 1, "do"), False)
    check("đỏ toàn thẻ vô dụng: làm mới", should_refresh(["Điểm Cao Hơn", "Ngẫu Nhiên 1 Hoặc 6", "Dấu Ấn Độc ·2"], 1, "do"), True)
    # ---- bộ xúc xắc ----
    for fs, want in [([4, 4, 4, 4, 4], "Ngũ Quý"), ([2, 2, 2, 2, 5], "Tứ Quý"), ([3, 3, 3, 1, 1], "Cù Lũ"), ([5, 3, 1, 2, 4], "Sảnh"),
                     ([6, 6, 6, 1, 2], "Liên Ba"), ([6, 6, 1, 1, 3], "Hai Đôi"), ([6, 6, 1, 2, 3], "Một Đôi"), ([6, 3, 1], "6 Điểm"),
                     ([2, 2, 5], "Một Đôi"), ([4, 4, 4], "Liên Ba"), ([3, 3, 5, 5], "Hai Đôi")]:
        check(f"bộ {fs}", eval_set(fs)[0], want)
    # ---- gắn xúc xắc ----
    sp = [DieSpec(), DieSpec("y_niem", 1), DieSpec()]
    check("Điểm Cao Nhất gắn vào xúc xắc Ý Niệm", choose_attach("diem_cao_nhat", sp), 1)
    check("Ý Niệm khi chưa có Điểm Cao Nhất: xúc xắc thường trái nhất", choose_attach("y_niem", [DieSpec(), DieSpec(), DieSpec()]), 0)
    sp2 = [DieSpec(), DieSpec("max", 1), DieSpec()]
    check("Ý Niệm gắn vào xúc xắc đã có Điểm Cao Nhất", choose_attach("y_niem", sp2), 1)
    check("Điểm Cao Nhất khi chưa có Ý Niệm: xúc xắc thường trái nhất", choose_attach("diem_cao_nhat", [DieSpec(), DieSpec(), DieSpec()]), 0)
    # ---- gieo lại ----
    t0 = time.time()
    check("chưa có bộ, còn 3 lượt: gieo lại 1 viên lẻ (không gieo viên trong đôi)", choose_reroll([6, 6, 2, 3, 1], 3) in (2, 3, 4), True)
    check("Ngũ Quý: dừng", choose_reroll([6, 6, 6, 6, 6], 3), None)
    check("hết lượt: dừng", choose_reroll([1, 2, 3], 0), None)
    check("Tứ Quý 4 + 1 lẻ thấp còn 1 lượt: gieo viên lẻ", choose_reroll([4, 4, 4, 4, 1], 1), 4)
    check("Tứ Quý 6 + lẻ 5: giữ (còn 1 lượt, Ngũ Quý 1/6 nhưng bỏ x5 sum cao)", choose_reroll([6, 6, 6, 6, 5], 1), 4)
    sp3 = [DieSpec("y_niem", 2, max_face=True), DieSpec(), DieSpec()]
    check("xúc xắc Ý Niệm + Điểm Cao Nhất đang 3 -> bấm nó (ra 6)", choose_reroll([3, 2, 5], 1, sp3), 0)
    check("xúc xắc Ý Niệm + Điểm Cao Nhất đã 6 -> không bấm lại nó", choose_reroll([6, 5, 5], 1, sp3) != 0, True)
    check("Ý Niệm + Điểm Cao Nhất điểm 3, 3 lượt: còn gieo (viên ngẫu nhiên trước, viên chắc ra 6 để sau)", choose_reroll([3, 1, 2], 3, sp3) is not None, True)
    dt = time.time() - t0
    print(f"     (thời gian các ca gieo lại: {dt:.2f}s)")
    for txt, want in [("Cuồng Chiến Sĩ", "he_so"), ("Cường Hóa Đầu Trận", "he_so"), ("Kích Hoạt Truy Kích", "kich_hoat"), ("Ám Huyết", "hp"),
                      ("Nghỉ Ngơi Dưỡng Sức", "hp"), ("Buff Hồi Máu", "hp"), ("Búa Lớn Tiên Cơ", "weapon_other"), ("Súng Săn Xúc Phong", "weapon_other"),
                      ("Ý Niệm Truy Kích ·1 cấp +1", "y_niem"), ("Trái Tim Truy Kích ·2 cấp +2", "tim_truy_kich")]:
        check("thẻ mới " + txt, classify_card(txt), want)
    check("nâng cấp thẻ có chữ cấp +1", is_level_up("Ý Niệm Truy Kích ·1 cấp +1"), True)
    check("thẻ thường không phải nâng cấp", is_level_up("Ý Niệm Truy Kích ·1"), False)
    check("độ hiếm đỏ", rarity_from_rgb((214, 77, 74)), "do")
    check("độ hiếm vàng", rarity_from_rgb((222, 146, 66)), "vang")
    check("độ hiếm trắng", rarity_from_rgb((90, 134, 214)), "trang")
    check("màu lạ không có độ hiếm", rarity_from_rgb((10, 10, 10)), "")
    check("màn 105504: Ý Niệm nâng cấp thắng Tăng Hệ Số/Kích Hoạt", pick_card(["Tăng Hệ Số", "Kích Hoạt Truy Kích", "Ý Niệm Truy Kích ·1 cấp +1"], 5)[0], 2)
    check("màn 105345: Ý Niệm cấp +1 thắng Súng Săn/Nghỉ Ngơi", pick_card(["Súng Săn Càn Quét", "Ý Niệm Truy Kích ·1 cấp +1", "Nghỉ Ngơi Dưỡng Sức"], 5)[0], 1)
    check("màn 105342: Cuồng Chiến Sĩ (hệ số) thắng độc/súng", pick_card(["Cuồng Chiến Sĩ", "Gieo Lại Gây Độc ·1", "Súng Săn Càn Quét"], 5)[0], 0)
    check("màn 105600 (trắng): Búa/Độc/Độc -> cả 3 xấu -> làm mới", should_refresh(["Búa Lớn Tiên Cơ", "Tán Xạ Độc ·1", "Gieo Lại Gây Độc ·1"], 1, "trang"), True)
    check("thẻ Đổi Điểm", classify_card("Đổi Điểm"), "doi_diem")
    check("Búa Lớn Xúc Phong là vũ khí khác", classify_card("Búa Lớn Xúc Phong"), "weapon_other")
    check("Đổi Điểm (chưa có Điểm Cao Nhất) thắng Điểm Cao Hơn", pick_card(["Đổi Điểm", "Điểm Cao Hơn", "Gieo Lại Gây Độc ·1"])[0], 0)
    check("Đổi Điểm khi ĐÃ có Điểm Cao Nhất: tụt bậc", pick_card(["Đổi Điểm", "Điểm Cao Hơn"], cfg={"has_max": True})[0], 1)
    check("Ý Niệm vẫn thắng Đổi Điểm", pick_card(["Đổi Điểm", "Ý Niệm Truy Kích ·1"])[0], 1)
    check("Đổi Điểm gắn vào xúc xắc Ý Niệm", choose_attach("doi_diem", [DieSpec(), DieSpec("y_niem", 1), DieSpec("tim", 1)]), 1)
    check("Đổi Điểm: Ý Niệm đã đổi đủ 2 lần -> sang Trái Tim", choose_attach("doi_diem", [DieSpec("y_niem", 1, e=4), DieSpec("tim", 1), DieSpec()]), 1)
    check("Đổi Điểm: Ý Niệm có Điểm Cao Nhất -> bỏ qua, sang Trái Tim", choose_attach("doi_diem", [DieSpec("y_niem", 1, max_face=True), DieSpec("tim", 1), DieSpec()]), 1)
    check("Đổi Điểm không còn xúc xắc đích: tụt bậc 8", pick_card(["Đổi Điểm", "Điểm Cao Hơn"], cfg={"has_target": False})[0], 1)
    check("Đổi Điểm không có Ý Niệm: xúc xắc tạo bộ (Trái Tim)", choose_attach("doi_diem", [DieSpec(), DieSpec("tim", 1), DieSpec()]), 1)
    sy = [DieSpec("y_niem", 1, max_face=True), DieSpec(), DieSpec()]
    check("Ý Niệm+6 chắc đang 2, chưa có bộ -> gieo lại nó", choose_reroll([2, 1, 5], 2, sy), 0)
    check("Ý Niệm+6 chắc đang 3, chưa có bộ, còn 1 lượt -> gieo lại nó", choose_reroll([3, 1, 5], 1, sy), 0)
    check("Ý Niệm+6 chắc đã 6 trong bộ -> không gieo lại nó", choose_reroll([6, 6, 2], 2, sy) != 0, True)
    check("Ý Niệm+6 chắc đã 5 trong đôi -> không gieo lại nó", choose_reroll([5, 5, 2], 1, sy) != 0, True)
    st = [DieSpec("tim", 1), DieSpec(), DieSpec()]
    check("ưu tiên gieo lại xúc xắc Trái Tim chưa vào bộ", choose_reroll([2, 3, 3], 2, st), 0)
    check("ô kẹt bị bỏ qua khi gieo lại", choose_reroll([6, 6, 1, 6, 5], 3, None, 1.0, skip=[2]) in (4, None), True)
    check("không skip thì gieo lại ô mặt 1", choose_reroll([6, 6, 1, 6, 5], 3) in (2, 4), True)
    check("mặt đã đổi thành 6: xác suất 6 cao hơn", turn_score([6, 6, 3]) > turn_score([6, 3, 3]), True)
    se = [DieSpec(e=2), DieSpec(), DieSpec()]
    check("xúc xắc đã đổi 2 mặt thành 6, đang 1 -> đáng gieo lại", choose_reroll([1, 6, 6], 1, se) in (None, 0), True)
    check("màn ảnh 17:02 (Búa/Trúng Độc/Gieo Lại Độc): cả 3 xấu -> làm mới", should_refresh(["Búa Lớn Xúc Phong", "Trúng Độc Hiện Hình", "Gieo Lại Gây Độc ·1"], 1, "trang"), True)
    check("popup làm mới tốn kim cương: Hủy", next_state("goi_y_lam_moi", {}), "cancel_refresh")
    check("popup thay kỹ năng: Hủy", next_state("goi_y_thay", {}), "cancel_replace")
    check("popup Chỉnh Xúc Xắc", next_state("chinh_xuc_xac", {}), "edit_dice")
    check("gắn bỏ qua ô bị chặn", choose_attach("trung_doc", [DieSpec(), DieSpec(), DieSpec()], {0}), 1)
    check("hết ô: thay ô không có Truy Kích", choose_attach("y_niem", [DieSpec("tim", 1), DieSpec("poison", 1), DieSpec("y_niem", 1)], {0, 1, 2}), 1)
    check("Đổi Điểm: dồn vào Ý Niệm đã đổi 1 lần", choose_attach("doi_diem", [DieSpec("y_niem", 1), DieSpec("y_niem", 1, e=2), DieSpec()]), 1)
    check("Đổi Điểm: xúc xắc xanh chưa nhận ra trước xúc xắc trắng", choose_attach("doi_diem", [DieSpec(), DieSpec("other"), DieSpec()]), 1)
    check("không có '?': Ngũ Quý 6 thì dừng", choose_reroll([6, 6, 6, 6, 6], 3), None)
    check("có '?' + viên Ý Niệm chắc ra 6 đang 6: không gieo viên đó", choose_reroll([6, 6, 6], 3, sy, tap_bonus=2.0) != 0, True)
    check("Ý Niệm 3 (đã có bộ) -> vẫn gieo lại", choose_reroll([3, 5, 5], 2, [DieSpec("y_niem"), DieSpec(), DieSpec()]), 0)
    check("Ý Niệm 5 trong Sảnh -> giữ", choose_reroll([5, 4, 3, 6, 2], 3, [DieSpec("y_niem")] + [DieSpec()] * 4) != 0, True)
    check("Điểm Cao Nhất vào Ý Niệm dù viên khác bị chặn", choose_attach("diem_cao_nhat", [DieSpec("y_niem"), DieSpec()], set()), 0)
    s5 = [DieSpec("y_niem", max_face=True), DieSpec(), DieSpec("tim"), DieSpec(), DieSpec()]
    check("ảnh 19:53: Ý Niệm 6 giữ, Trái Tim lẻ -> gieo", choose_reroll([6, 3, 1, 4, 5], 1, s5, tap_bonus=2.0), 2)
    y3 = [DieSpec("y_niem"), DieSpec(), DieSpec()]
    check("Ý Niệm 1 đang trong bộ -> gieo lại", choose_reroll([1, 1, 5], 1, y3), 0)
    check("viên 5 lẻ, còn lượt -> gieo lại", choose_reroll([6, 6, 5], 1, y3), 2)
    if cv2 is not None:
        tp = load_templates(os.path.join("khong", "ton", "tai"))
        check("mẫu nhúng sẵn nạp được khi thiếu thư mục", all(k in tp.ui for k in ("goi_y_title", "goi_y_lam_moi", "goi_y_thay", "btn_huy", "btn_xac_nhan", "chinh_xuc_xac")), True)
    check("popup QC khi hết Thể Lực: đóng rồi dừng", next_state("popup_qc", {"no_stamina": True}), "close_qc_stop")
    check("popup QC khi còn Thể Lực: chỉ đóng", next_state("popup_qc", {}), "close_qc")
    check("màn kết quả: bấm Đã hiểu", next_state("ket_qua", {}), "claim")
    check("máy trạng thái: chọn kỹ năng", next_state("chon_ky_nang", {}), "pick_card")
    check("máy trạng thái: Tiến Lên khi Thể Lực 0", next_state("tien_len", {"no_stamina": True}), "stop")
    check("máy trạng thái: popup QC", next_state("popup_qc", {}), "close_qc")
    check("máy trạng thái: đủ giới hạn", next_state("tan_cong", {"limit_reached": True}), "stop")
    print("TẤT CẢ OK" if ok else "CÓ LỖI")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    if "--check" in sys.argv:
        for _p in sys.argv[sys.argv.index("--check") + 1:]:
            _cli_check(_p)
        sys.exit(0)
    print(__doc__)
