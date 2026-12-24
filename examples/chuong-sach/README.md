# Tháo ra, rồi hãy dựng lại: chương sách mẫu cho skill `layout-design`

Chương sách 12 trang, khổ 160 × 240 mm, về tư duy từ nguyên lý gốc (first principles). Đây là bản mẫu, không trích từ cuốn sách nào.

![Sáu trang đôi của chương](xem-truoc.png)

## Cái gì thật, cái gì viết mới

- **Bố cục** lấy từ một job sách mà designer đã duyệt qua bốn điểm duyệt của [skill `layout-design`](../../.agents/skills/layout-design/SKILL.md).
- **Chữ** do Claude viết mới cho ví dụ này, vì bản thảo của job đó không được phép công khai. Tên chương, tiêu đề, số liệu minh họa và biểu đồ thời gian cũng thay mới. Designer chưa duyệt phần chữ này.
- **Tên lửa** là hình 3D tự dựng bằng Blender, không phải mẫu tên lửa có thật.

## Ý lớn

Chương không có ảnh, nên hình lấy từ chính nội dung: một chiếc tên lửa **nguyên** ở trang mở, **tháo rời** ở trang 3–4, rồi **dựng lại** ở trang 8 và 12. Biểu đồ là hình vẽ đúng tỉ lệ: vạch vàng ở đáy trang 5–6 cao đúng 2% chiều cao trang, hai dải ở trang 10 mỗi vạch là một phút.

## Nguồn

| Phần | Nguồn |
| :-- | :-- |
| Vật liệu thô khoảng 2% giá thường thấy của một tên lửa | Lời Elon Musk trong [phỏng vấn của Wired, 2012](https://www.wired.com/2012/10/ff-elon-musk-qa/). Đây là lời kể, không phải số đã kiểm toán |
| Hai bước: gỡ tới điều cơ bản, rồi dựng lại | Ý chung, tham khảo [Untools](https://untools.co/first-principles/) và [Farnam Street](https://fs.blog/2018/04/first-principles/), viết lại bằng lời khác |
| Kệ sách 6 triệu và 1,2 triệu đồng; cuộc họp 60 và 15 phút | Ví dụ tự đặt, không phải số liệu |

## File

| File | Là gì |
| :-- | :-- |
| [`chuong-xem.pdf`](chuong-xem.pdf) | Bản xem theo trang đôi, ảnh đã nén |
| [`chuong-sua.idml`](chuong-sua.idml) | File sửa được, chữ sống, đã mở thử trong Affinity |
| `chu.py` | Toàn bộ chữ thân |
| `dan_trang.py`, `idml.py` | Code dựng trang, viết riêng cho job này |
| `hinh/` | Hình đã dựng và code tạo hình |

## Dựng lại

Cần Google Chrome (macOS), Python 3.10+, Pillow, PyMuPDF và mạng để lấy font. Lệnh này tạo lại cả bản in tràn lề 3 mm (không nằm trong repo vì nặng):

```bash
python3 dan_trang.py
```

Dựng lại hình tên lửa thì cần thêm Blender; xem đầu file `hinh/ten_lua.py`.

Mở file IDML thì cần cài Archivo (Medium, ExtraCondensed ExtraBold) và Literata 12pt (Regular), đều có trên Google Fonts với giấy phép SIL OFL.

## Giới hạn

- Màu RGB, chưa chuyển CMYK, chưa in thử, chưa mở trong InDesign.
- Số trang gõ tay. Đổi hình ở trang 3–4 thì phải chỉnh lại đường chữ bám hình.
