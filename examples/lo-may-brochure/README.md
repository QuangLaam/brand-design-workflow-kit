# Lò Mây: ví dụ cho skill `layout-design`

Brochure A4 dọc, 8 trang, đóng ghim, giới thiệu một xưởng gốm **hư cấu** cho chủ quán cà phê và nhà hàng nhỏ. Claude dàn trang theo [skill `layout-design`](../../.agents/skills/layout-design/SKILL.md); designer chọn ở từng điểm duyệt.

![Tám trang của brochure](xem-truoc.png)

## Bốn điểm duyệt

| Điểm | Claude đưa | Designer chọn |
| :-- | :-- | :-- |
| 1. Luật và vai của mẫu | [Chữ, màu, bản đồ trang](duyet/1-bo-luat.png) | Duyệt |
| 2. Lưới và chữ | [Hai bản đặt cạnh nhau](duyet/2-so-sanh.png), [trang sản phẩm](duyet/2-trang-san-pham.png) | Bản dưới: chữ lớn, chảy một mạch theo bình |
| 3. Mức táo bạo của hình | [Ba bìa](duyet/3-bia.png) | Bìa giữa: cổ bình đứng vào chỗ dấu cách |
| 4. Bản đầy đủ | PDF và file sửa được | Duyệt |

## File

| File | Là gì |
| :-- | :-- |
| [`lo-may-xem.pdf`](lo-may-xem.pdf) | Bản xem theo trang đôi, ảnh đã nén |
| [`lo-may-sua.idml`](lo-may-sua.idml) | File sửa được, đã mở thử trong Affinity |
| [`STYLE-RULES.md`](STYLE-RULES.md) | Bộ luật của job, lựa chọn của designer, bài học |
| [`NOI-DUNG.md`](NOI-DUNG.md) | Nội dung |
| `dan_trang.py`, `idml.py`, `gom/` | Code dựng trang và hình gốm, viết riêng cho ví dụ này |

## Dựng lại

Cần Google Chrome (macOS), Python 3.10+, Pillow, PyMuPDF và mạng để lấy font. Bản in có tràn lề và hình gốm không nằm trong repo vì nặng; hai lệnh này tạo lại chúng.

```bash
python3 gom/dung.py
python3 dan_trang.py
```

Mở file IDML thì cần cài Be Vietnam Pro (Light, Regular, Medium) và Source Serif 4 (Regular), đều có trên Google Fonts với giấy phép SIL OFL.

## Giới hạn

- Hình gốm là hình 3D tự dựng, không phải ảnh chụp.
- Màu RGB, chưa chuyển CMYK, chưa in thử, chưa mở trong InDesign.
- Nội dung do Claude viết, nên ví dụ này không thay được việc thử skill với một job thật của khách.
