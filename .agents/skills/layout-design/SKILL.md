---
name: layout-design
description: >-
  Dàn trang tài liệu nhiều trang (proposal, brochure, báo cáo, tạp chí) từ nội dung khách gửi tới PDF và file sửa được,
  gồm cả lưới chữ lẫn art direction. Use when laying out a multi-page document, learning a layout style from magazine
  references, or adding cut-out images and text wrap to pages. Not for logos or brand identity (use brand-design), nor web UI.
---

# Dàn trang (bản nháp 0.1)

**Trạng thái: nháp.** Rút ra từ một job duy nhất: một proposal A4 dạng template. Đã chạy thử trên một [ví dụ hư cấu](../../../examples/lo-may-brochure/README.md), chưa chạy ở job thứ hai của khách. Mỗi luật mang một nhãn:

- **[Duyệt]** designer đã chọn hoặc duyệt.
- **[Đã thấy]** xảy ra thật ở job đầu hoặc ở ví dụ (dòng ghi "Lò Mây"), chưa biết job khác có vậy không.
- **[Giả định]** chưa có bằng chứng. Nói rõ với designer khi dùng tới.

## Nguyên tắc

1. **Đi từ gốc.** Nội dung và người đọc quyết định lưới, cỡ chữ, hình. Không bắt đầu từ mẫu có sẵn. [Duyệt]
2. **Dàn trang gồm hai phần:** chữ sạch, lưới rõ **và** art direction. Thiếu một phần là chưa xong. [Duyệt]
3. **Không tự loại một thủ pháp** (cắt nền, đè lớp, chữ bám hình) vì "không hợp loại tài liệu". Hỏi, hoặc làm mẫu cho designer xem. [Duyệt]
4. **Giả định phải được nói ra và chứng minh.** Con số do mình đặt thì ghi là do mình đặt. [Duyệt]
5. Trả lời designer bằng tiếng Việt, từ thường ngày.

## Quy trình

Có 4 điểm duyệt. Tới mỗi điểm: đưa kết quả, hỏi **một** câu, rồi **dừng lượt**. Không tự duyệt thay designer.

### 1. Đọc việc
- Đọc hết nội dung khách gửi. Tách ba loại: chữ dùng chung, chữ riêng của một dự án (thành ô giữ chỗ), chữ còn thiếu.
- Hỏi những gì không tự biết được: ai đọc, đọc để làm gì, khổ giấy, in hay xem màn hình, **phần mềm designer dùng để sửa**, nội dung là thật hay mẫu.
- File khách gửi, sách, tạp chí, thư viện ảnh của designer: chỉ đọc, không sửa.

### 2. Học style từ mẫu
- Designer đưa mẫu họ thích. Đo số thật (cột, lề, cỡ chữ, độ dày kẻ), không đoán bằng mắt.
- Mỗi mẫu một vai: mẫu nào là chuẩn chính, mẫu nào chỉ cho tiêu đề, mẫu nào chỉ cho trang ảnh.
- Xem mẫu cho **cả hai phần**: lưới chữ và art direction. [Đã thấy: job đầu chỉ xem lưới trước nên phải làm lại phần hình]
- Học hệ quy tắc, không chép trang, hình hay font độc quyền.
- Viết bộ luật riêng của job vào `<project_dir>/STYLE-RULES.md`: luật, số đo ở mẫu, cách áp dụng, nhãn.
- Cần luật nền thì mở `knowledge/MAP.md` ở gốc repo, chỉ đọc đúng một bài. Không có bài đó trên máy này thì nói rõ.

**Điểm duyệt 1: bộ luật và vai của từng mẫu.**

### 3. Trang mẫu
- Dựng 3–5 trang khó nhất: một trang chữ dày, một trang bảng, một bìa hoặc mở chương, một trang đôi có hình lớn.
- Chỗ chưa chắc thì làm hai bản đặt cạnh nhau. Hỏi "bản nào", không hỏi "có đẹp không".
- Trang art: đi từ [luật art direction](references/rules.md).

**Điểm duyệt 2: lưới và chữ. Điểm duyệt 3: mức táo bạo của phần hình.** Hỏi riêng, vì designer có thể ưng một phần mà chưa ưng phần kia. [Đã thấy]

### 4. Dàn cả bộ
- Lập bản đồ trang trước: trang nào mở chương, trang nào art, trang nào giữ yên, trang đôi rơi đúng trái–phải. In đóng ghim thì tổng số trang chia hết cho 4.
- Làm thành **file mới**. Không ghi đè bản designer đang dùng để so.
- Hỏi trước nếu phải bỏ ảnh, tách trang hoặc đổi chữ; nếu đã lỡ làm thì kể ra.

### 5. File sửa được
- Hỏi phần mềm rồi mới chọn định dạng. Job đầu: IDML mở trong Affinity. [Đã thấy]
- Mở file trong chính phần mềm đó và xem từng trang. PDF đúng không có nghĩa file sửa được cũng đúng.

### 6. Kiểm tra
- Chạy hết [danh sách kiểm tra](references/checks.md) trên **cả hai file**, với ô giữ chỗ điền đủ số từ.

**Điểm duyệt 4: bản đầy đủ.** Báo kèm: đã thay đổi gì ngoài yêu cầu, chưa kiểm được gì, ảnh nào là ảnh tạm, font nào cần giấy phép.

### 7. Giữ lại bài học
- Mỗi nhận xét của designer thành một dòng có ngày trong `STYLE-RULES.md`: chọn gì, vì sao.
- Luật nói một đằng, bản đã duyệt một nẻo: nêu ra và hỏi, không lặng lẽ sửa.

## Chưa có trong bản nháp

- **Code dựng file:** code của job đầu viết riêng cho job đó. Job thứ hai viết theo quy trình này, rồi mới xem phần nào giống nhau để gom.
- **Chưa thử:** ảnh thật, tên dài thật, bản in thật, InDesign, khổ khác A4.

## Bản nháp đạt khi nào

Ở job thứ hai, khác loại với job đầu:
1. Chỉ dựa vào skill này mà ra được trang mẫu designer chấp nhận.
2. Designer không phải nhắc lại điều đã ghi ở đây.
3. Mỗi luật được đánh dấu: dùng nguyên, phải sửa, hay bỏ.

Đạt cả ba thì bỏ chữ "nháp" và gom code dùng chung.
