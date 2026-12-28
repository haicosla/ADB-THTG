# Nhiệm vụ: sửa bots/upgrade_bot.py ("Nâng cấp tối ưu")

Repo: https://github.com/haicosla/ADB-THTG (nhánh main). Đọc PROJECT_CONTEXT.md trước.
QUAN TRỌNG: dùng file upgrade_bot.py gửi kèm prompt này (đã sửa nhiều lần, CHƯA push lên repo).
Gửi kèm: log mới nhất (phiên 18:21), ảnh trong bots/debug/upgrade/.

## Yêu cầu của chủ bot
- Việc cốt lõi: đọc vé còn, giá (vé tiêu) và mức tăng thu nhập của từng hàng -> lập kế hoạch theo hiệu quả (tăng/vé) -> bấm.
  Công thức đúng hoặc gần đúng thì đọc đúng 1 lượt là phải nâng xong cả lượt, không đọc đi đọc lại.
- Sửa đồng bộ cho MỌI màn (Ruộng, Nhà tắm, Duyên Phận, Nuôi dưỡng), rà kỹ lỗi còn lại.
- Ưu tiên: không nâng sai, không sót ô hiệu quả, chạy nhanh. Quan trọng là chia vé đều và đạt hiệu quả, không phải số tổng kết thu nhập.
- Đọc sai / không đọc được: thử lại tối đa 3 lần. Banner mức tăng: chụp ở 2.1s, mỗi lần thử lại +0.1s (chỉ đúng trong 2.0-2.5s).
- Bấm hụt thì bấm bù.
- Ngưỡng vét: cố định 1% số vé lúc đầu, không đổi nhiều lần. Bỏ hàng lẻ tốn ít mà hiệu quả không cao.
- Mức tăng mỗi cấp cố định theo hàng: đo 1-2 lần là đủ.

## Quy luật game đã biết
- Nhà tắm: giá hàng trên = 200 + 8×cấp (x10 = 10×giá + 360); hàng dưới = 1000 + 40×cấp (x10 = 10×giá + 1800).
  Giá trên màn hình bị làm tròn (1272 hiện 1270).
- Hàng dưới Nhà tắm có trần = 100 × (cấp hàng trên // 100); giá 5000 = cấp 100. Trên đạt 200, 300... mới mở tiếp.
- Banner che số vé Nhà tắm khoảng 3s sau khi bấm: chỉ đọc trước khi bấm hoặc sau hẳn. Giá trên nút không bị che.
- Số vé hiển thị rút gọn (47,54tr, 1,35tỷ): không thấy được mức trừ nhỏ.
- Ruộng: giá nhân khoảng 1.009 / 1.010 / 1.012 mỗi cấp. Nghệ sĩ: 2 kiểu "bậc thang 2 cấp" và "bậc 3". Duyên Phận: mỗi ô một loại vé, không có x10.

## Cần sửa (xếp theo mức độ)
1. SAI CỬA SỔ: bot đứng ở trang "Nghiệp Vụ Bộ Phận" (lưới thẻ + tab Phòng Tắm Nam/Nữ/Xông Hơi/Mát Xa) thay vì cửa sổ chi tiết có 2 hàng "Tăng cấp"
   -> báo "không đọc được cửa sổ chi tiết" (nhà tắm 1-3 phiên 18:30; phiên 13:36 cả 5 nhà tắm; phiên 13:02 nhà tắm 5, Duyên Phận, giọng hát).
   Cần nhận ra trang đang đứng, tự mở đúng cửa sổ (hoặc đóng cái đang che), kiểm lại trước khi đọc.
2. CỬA SỔ PHỤ "Cách Nhận" (thiếu vé): phải phát hiện, đóng bằng X, bỏ tích x10, dừng RIÊNG loại vé đó, làm tiếp loại khác. Hiện nay dừng cả bước.
3. SỐ VÉ TĂNG VÔ LÝ: 147.9tr bị đọc thành 1.479tỷ và được nhận làm mốc (18:45:54) -> kế hoạch gấp 10, đổ ~105tr vé vào Ô1-dưới (tới 0.087/vé), hết vé, các hàng 0.6-0.84/vé không được nâng.
   Mới chặn cho Nhà tắm (_sanitize_balance), phải áp cho mọi màn: trong khi nâng, vé không bao giờ tăng; đọc ra ~10 lần thì là mất dấu chấm.
4. ĐỌC SAI GIÁ: 1.57k->170; 70/40 (rớt số); 580->380; 16k->896k; 44.6k->446k; 2.52tr->252tr; 1.6tr->16; 49.4k->29.4k.
   Cần kiểm theo công thức giá trước khi lập kế hoạch. Chặn bước giá hiện chỉ áp khi giá >= 500 nên 380 vẫn lọt (bước +210 thay vì +8).
5. KIỂM SỐ VÉ 10% sau x10 (_X10Guard) báo nhầm "tốn 0" khi số dư lớn -> dừng x10 liên tục. Chỉ so khi mức trừ đủ lớn để hiện trên màn hình, còn lại kiểm bằng giá trên nút.
6. Ô x10 không bỏ tích được (khớp ✓=0.86, ngưỡng 0.85; có thể do cửa sổ phụ che) -> dừng cả bước, vé còn nhiều.
7. FILE KẾT QUẢ đánh số theo thứ tự nhóm chạy được, không theo phòng (nhà tắm 4 ghi vào nhatam_1.json) -> lẫn dữ liệu giữa các phòng.
8. Giá hàng dưới đọc ra "?" lúc đang chạy (ảnh chụp sạch thì đọc đúng) -> chưa rõ nguyên nhân, xem ảnh price_fail_*.png.
9. Ruộng: hàng thiếu vé bị hiện thành "chưa mở"; có hàng giá "?" sau nâng thử (Ô4-trên) nên bị bỏ.
10. Nuôi dưỡng: từng mất cửa sổ sau khi nâng / không sang được ô trước -> dừng giữa chừng.
11. Tổng kết "vé chưa dùng" / "CÒN SÓT" sai khi số dư sai; phải đọc lại số thật trước khi báo.

## Câu hỏi còn mở (hỏi chủ bot)
- Duyên Phận: hàng tốt hơn chưa đủ vé thì để dành, hay tiêu ngay vào hàng kém hơn (đang làm cách 2)?

## Đã kiểm tra được gì
- `python3 bots/upgrade_bot.py --selftest`: qua ở bản gửi kèm.
- 4 ảnh chụp sạch cửa sổ Nhà tắm: đọc đúng cả 8 giá.
- Công thức trần cấp: đúng với vài giá mẫu. Chặn 465k -> 46.5k: đúng khi thử riêng hàm.
- Log phiên 18:21: Ruộng 233/233, Duyên Phận 58/58, Nhà tắm 4 14/14 cấp đúng kế hoạch.
- CHƯA thử riêng: bấm bù, chờ banner đọc lại giá x10, bỏ hàng lẻ, ngưỡng 1%, kiểm vé 10%.
- Selftest dùng giao diện giả, không chạy qua AdbUI, nên qua selftest chưa có nghĩa là chạy đúng trên giả lập.
- 4 ảnh debug gửi lần cuối (x10_state_113113152, page_unclear_111876626, page_unclear_111860461, gain_last_1) CHƯA được xem. Chỉ xem được ảnh trang "Nghiệp Vụ Bộ Phận".

## Đã có sẵn trong bản gửi kèm (đừng làm lại, nhưng nên soát)
Thử lại mức tăng 3 lần; đọc lại giá; bỏ số dư Nhà tắm trong 3s; x10 hàng trên kiểm mỗi 3 lần; ngưỡng vét 1% + bỏ hàng lẻ;
trần cấp hàng dưới; bấm bù và bấm chậm ở Nhà tắm; chặn bước giá / giá x10 vô lý; 2 lô bấm không ăn thì dừng (chỉ Nhà tắm);
tổng kết "Chia vé ... CÒN SÓT".

## Cách làm mong muốn
- Sửa xong phải có test cho từng lỗi ở trên (dùng đúng số trong log), chạy selftest.
- Nói rõ cái gì đã thử, cái gì chưa thử trên giả lập.
