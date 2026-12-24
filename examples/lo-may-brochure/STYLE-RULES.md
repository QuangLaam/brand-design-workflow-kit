# Bộ luật dàn trang Lò Mây

**Trạng thái: designer duyệt ngày 2026-12-24 (điểm duyệt 1).** Luật chung lấy từ skill `layout-design`; file này chỉ ghi phần riêng của job.

## Vai của từng mẫu

Mẫu thuộc thư viện riêng của designer nên không có hình trong repo.

| Mẫu | Vai | Lấy | Không lấy |
| :-- | :-- | :-- | :-- |
| **M1.** Tạp chí nội thất Mỹ | Chuẩn chính | Trang bày đồ cắt nền theo ô; tiêu đề hoa nét mảnh đi với chữ thân có chân | Font, câu chữ, ảnh |
| **M2.** Tạp chí du lịch Anh | Trang chuyện kể | Hai cột đều, chữ ngắn dưới ảnh lớn | Kiểu nhiều ảnh xếp chồng |
| **M3.** Trang báo có máy bay và vệt khói | Art direction | Một vật lớn chạy suốt trang, chữ rẽ quanh nó | Mật độ chữ quá dày |

## Luật riêng của job

| # | Luật | Số đo ở mẫu | Áp cho A4 | Nhãn |
| :-- | :-- | :-- | :-- | :-- |
| S1 | Lưới 6 cột; chuyện kể gộp thành 2 cột, sản phẩm gộp thành 3 cột | M1: khổ 594 pt, lề 48 pt, 2 cột 245 pt, khoảng 58 ký tự/dòng. M2: lề 43 pt, 2 cột 253 pt, khoảng 68 ký tự/dòng | Lề 17 mm, khe 5 mm. 2 cột 85.5 mm, 3 cột 55.3 mm | Duyệt |
| S2 | Chữ thân có chân, chú thích không chân | M1: thân 9.8/12 pt, chú thích 7.5/8 và 8.5/8.5 pt | Thân 11.5/16.5 pt, chú thích 8/11 pt. Lớn hơn mẫu vì bài ngắn, đứng cạnh hình lớn | Duyệt (bản B) |
| S3 | Tiêu đề hoa, nét mảnh, cỡ lớn | M1: hoa nét mảnh. Cỡ không đo được vì chữ nằm trong ảnh | Be Vietnam Pro Light, từ 30 pt; giãn dòng ít nhất 1.15 để dấu không chạm nhau | Giả định, thử ở trang mẫu |
| S4 | Sản phẩm cắt nền, chú thích ngay dưới, kẻ mảnh chia ô | M1: 3 × 3 món, ô rộng khoảng 151 pt | 6 món trên trang đôi, cỡ to nhỏ khác nhau theo vai | Duyệt |
| S5 | Màu lấy từ men | Không có ở mẫu; lấy từ nội dung | Rêu `#1F4A3D`, Mây `#CFDADC`, Đêm `#1C1B1F`, Quýt `#EB5E28`, giấy trắng | Duyệt |
| S6 | Vật lớn chạy suốt job là một món gốm của lò; đường bo của nó đẩy chữ | M3 | Trang 2–3: Bình Mây nằm vắt qua hai trang | Duyệt |
| S7 | Bảng giá và điều khoản giữ yên | Luật A7 của skill | Trang 7 | Đã duyệt ở skill |

**Font:** Be Vietnam Pro (tiêu đề, chú thích) và Source Serif 4 (chữ thân). Cả hai đều có giấy phép mở SIL OFL và đủ dấu tiếng Việt.

**Ảnh:** không dùng ảnh chụp. Các món gốm sẽ do Claude dựng 3D, nên không vướng bản quyền nhưng cũng không phải sản phẩm thật.

## Bản đồ trang

| Trang | Việc | Nhịp |
| :-- | :-- | :-- |
| 1 | Bìa: một món gốm tràn trang | Thoáng |
| 2–3 | Chuyện của lò, chữ chạy theo thân bình | Vừa, art |
| 4–5 | Sáu món cắt nền theo ô | Vừa |
| 6 | Bốn màu men, bốn bước đặt | Vừa |
| 7 | Bảng giá, điều khoản | Dày, giữ yên |
| 8 | Bìa sau, liên hệ | Thoáng |

## Nhận xét của designer

- 2026-12-24 · **Duyệt bộ luật** (điểm duyệt 1): vai ba mẫu, S1, S4–S6 và bản đồ trang. S2, S3 còn là giả định, thử ở trang mẫu.
- 2026-12-24 · **Chọn bản B** (điểm duyệt 2): chữ thân 11.5/16.5 pt chảy một mạch theo bình, bảng giá 16 pt. Thay con số 9.5/13 ở S2.
- 2026-12-24 · **Chọn bìa B** (điểm duyệt 3): cổ bình đứng vào chỗ dấu cách giữa LÒ và MÂY.
- 2026-12-24 · **Duyệt bản 8 trang** (điểm duyệt 4).

## Trang mẫu đã cho thấy (điểm duyệt 2)

- **Bản A:** chữ thân 9.5/13 pt, hai khối ôm hai bên bình. **Bản B:** chữ thân 11.5/16.5 pt, một dòng chảy bên phải bình; bảng giá 16 pt.
- **S3 phải sửa:** giãn dòng 1.2 làm dấu nặng của "MỘT" chạm dấu sắc của "ĐÁM" khi hai chữ nằm trên dưới nhau. Bản B dùng 1.36. Phải soi từng cặp dòng, không đặt một số chung.
- **Font:** bản biến thiên của Source Serif 4 vào PDF thành Type 3. Dùng bản tĩnh.

## Ba bìa (điểm duyệt 3)

- **A, yên:** một chiếc tách trên giấy trắng, tên xưởng đứng riêng.
- **B, vừa:** cổ bình đứng vào chỗ dấu cách giữa LÒ và MÂY. Chữ L cách mép giấy 9 mm, hẹp hơn lề 17 mm.
- **C, mạnh:** đĩa nhìn từ trên thành hình tròn lớn chứa tên (luật A4).
- **Đã bỏ:** cận cảnh thân bình. Cắt quá sát thì không còn nhận ra món gì, và vệt sáng làm chữ khó đọc.

## Bản đầy đủ (điểm duyệt 4)

**Đổi so với trang mẫu đã duyệt**
- Bình ở trang 2–3 dời phải 10 mm: chữ đầu tiên đang cách nếp gấp chưa tới 2 mm, nay hơn 11 mm.
- Bốn chữ cuối mỗi đoạn chuyện kể được giữ cùng dòng, vì Affinity bỏ lẻ một chữ ở dòng cuối.
- Bảng giá: kẻ đầu và cuối đậm hơn (0.9 pt).

**Luật của skill ở job này**

| Luật | Kết quả |
| :-- | :-- |
| A1 chữ bám hình | Dùng nguyên, trang 3 |
| A2 hình lấy từ nội dung | Dùng nguyên |
| A3 chồng lớp, tên luôn đọc được | Bìa: chữ đứng hai bên cổ bình, không chồng |
| A4 hình lớn làm khung chứa ở bìa | Có thử (bìa C), designer chọn bìa khác |
| A5 một vật lớn mỗi trang đôi | Đạt ở 2–3. Trang 4–5 và 6 bày nhiều món nên không áp |
| A7 giá và điều khoản giữ yên | Dùng nguyên, trang 7 |

**Bài học mới, đã đưa vào danh sách kiểm của skill**
- Kiểm khoảng cách từ chữ tới nếp gấp, không chỉ tới mép giấy.
- Đo cỡ chữ thật trong PDF. Khổ giấy đúng và chữ đủ vẫn có thể là trang bị thu nhỏ.
- Font biến thiên có thể vào PDF thành Type 3.
- Dấu tiếng Việt ở tiêu đề hoa: soi từng cặp dòng.
