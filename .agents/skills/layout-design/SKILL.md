---
name: layout-design
description: >-
  Dàn trang tài liệu nhiều trang (proposal, brochure, báo cáo, tạp chí) từ nội dung khách gửi tới PDF và file sửa được,
  gồm cả lưới chữ lẫn art direction. Use when laying out a multi-page document, learning a layout style from magazine
  references, or adding cut-out images and text wrap to pages. Not for logos or brand identity (use brand-design), nor web UI.
---

# Dàn trang (bản nháp 0.2)

**Trạng thái: nháp.** Rút ra từ hai job khác loại: một proposal A4 dạng template, rồi một chương sách khổ nhỏ chỉ có chữ. Giữa hai job có chạy thử trên một [ví dụ hư cấu](../../../examples/lo-may-brochure/README.md). Mỗi luật mang một nhãn:

- **[Duyệt]** designer đã chọn hoặc duyệt.
- **[Đã thấy]** xảy ra thật ở job đầu hoặc ở ví dụ (dòng ghi "Lò Mây") hoặc ở job sách (dòng ghi "Sách"), chưa biết job khác có vậy không.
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
- Lỗi chữ trong bản gốc: liệt kê cho designer hỏi khách, không tự sửa. [Đã thấy: Sách]
- File khách gửi, sách, tạp chí, thư viện ảnh của designer: chỉ đọc, không sửa.

### 2. Tìm ý lớn và học style từ mẫu
- **Khách không có hình: tìm ý lớn trước khi chọn mẫu.** Lấy một vật có thật trong nội dung và cho nó đổi trạng thái qua các trang (nguyên, tháo rời, dựng lại). Nói cả điểm yếu của ý đó. [Đã thấy: Sách]
- Số liệu trong bài cũng là hình: vẽ đúng tỉ lệ, cả trang có thể là biểu đồ. Không vẽ quá điều câu chữ nói. [Đã thấy: Sách]
- Thiếu mẫu cho một vai thì tìm thêm, xem ảnh thật rồi mới chọn, và ghi link. Vai nào không có mẫu thì nói rõ. [Đã thấy: Sách]
- **Số liệu và lời trích: mở nguồn gốc ra đọc**, không dựa vào đoạn tóm tắt ở trang tìm kiếm hay bài kể lại. Ghi link nguồn gốc cạnh con số. Không mở được thì ghi "chưa kiểm". [Duyệt]
- **Tìm xong thì ghi điều chưa tìm ra** và chỗ các nguồn nói khác nhau, rồi đưa designer xem ở điểm duyệt 1. Không lấp chỗ trống bằng phỏng đoán. [Duyệt]
- Designer đưa mẫu họ thích. Đo số thật (cột, lề, cỡ chữ, độ dày kẻ), không đoán bằng mắt.
- Mỗi mẫu một vai: mẫu nào là chuẩn chính, mẫu nào chỉ cho tiêu đề, mẫu nào chỉ cho trang ảnh.
- Xem mẫu cho **cả hai phần**: lưới chữ và art direction. [Đã thấy: job đầu chỉ xem lưới trước nên phải làm lại phần hình]
- Học hệ quy tắc, không chép trang, hình hay font độc quyền.
- Viết bộ luật riêng của job vào `<project_dir>/STYLE-RULES.md`: luật, số đo ở mẫu, cách áp dụng, nhãn.
- Cần luật nền thì mở `knowledge/MAP.md` ở gốc repo, chỉ đọc đúng một bài. Không có bài đó trên máy này thì nói rõ.

**Điểm duyệt 1: bộ luật và vai của từng mẫu.**

### 3. Trang mẫu
- Dựng 3–5 trang khó nhất: một trang chữ dày, một trang bảng, một bìa hoặc mở chương, một trang đôi có hình lớn.
- Chỗ chưa chắc thì làm hai bản đặt cạnh nhau. Hỏi "bản nào", không hỏi "có đẹp không". Luôn cho phép **trộn theo từng trang** và nói mình khuyên trang nào lấy bản nào. [Duyệt: Sách]
- So chữ thì giữ nguyên hình, so hình thì giữ nguyên chữ. Đổi cả hai thì designer không biết mình đang chọn gì. [Đã thấy: Sách]
- Trang art: đi từ [luật art direction](references/rules.md).

**Điểm duyệt 2: lưới và chữ. Điểm duyệt 3: mức táo bạo của phần hình.** Hỏi riêng, vì designer có thể ưng một phần mà chưa ưng phần kia. [Đã thấy]

### 4. Dàn cả bộ
- Lập bản đồ trang trước: trang nào mở chương, trang nào art, trang nào giữ yên, trang đôi rơi đúng trái–phải. In đóng ghim thì tổng số trang chia hết cho 4.
- Chỉ là một phần của tài liệu dài: tính số trang của cả tài liệu theo nhịp này và báo ngay ở điểm duyệt 1. [Đã thấy: Sách]
- Làm thành **file mới**. Không ghi đè bản designer đang dùng để so.
- Chữ mình thêm vào (chú thích, nhãn hình) không có trong bản gốc: liệt kê để khách duyệt. [Đã thấy: Sách]
- Hỏi trước nếu phải bỏ ảnh, tách trang hoặc đổi chữ; nếu đã lỡ làm thì kể ra.

### 5. File sửa được
- Hỏi phần mềm rồi mới chọn định dạng. Hai job đều dùng IDML mở trong Affinity. [Đã thấy]
- Máy thiếu font: xin phép rồi mới tải và cài. Tên font trong IDML phải đúng tên của file font tĩnh, kể cả độ nén và cỡ quang học. [Đã thấy: Sách]
- Mở file trong chính phần mềm đó và xem từng trang. PDF đúng không có nghĩa file sửa được cũng đúng.

### 6. Kiểm tra
- Chạy hết [danh sách kiểm tra](references/checks.md) trên **cả hai file**, với ô giữ chỗ điền đủ số từ.

**Điểm duyệt 4: bản đầy đủ.** Báo kèm: đã thay đổi gì ngoài yêu cầu, chưa kiểm được gì, ảnh nào là ảnh tạm, font nào cần giấy phép.

### 7. Giữ lại bài học
- Mỗi nhận xét của designer thành một dòng có ngày trong `STYLE-RULES.md`: chọn gì, vì sao.
- Luật nói một đằng, bản đã duyệt một nẻo: nêu ra và hỏi, không lặng lẽ sửa.

## Chưa có trong bản nháp

- **Code dựng file:** chưa gom. Ví dụ Lò Mây và job sách dùng cùng một cách: một mô hình trang ra PDF in, PDF xem và IDML. Đó là phần nên gom trước.
- **Chưa thử:** ảnh thật, tên dài thật, bản in thật, tách màu mực, InDesign, cả cuốn sách nhiều chương.

## Bản nháp đạt khi nào

Ba điều kiện đặt ra từ bản 0.1, xét ở job sách:

| Điều kiện | Kết quả |
| :-- | :-- |
| Chỉ dựa vào skill mà ra được trang mẫu designer chấp nhận | Đạt một phần: trang mẫu được chọn ngay, nhưng bước tìm ý lớn và tìm thêm mẫu lúc đó chưa có trong skill |
| Designer không phải nhắc lại điều đã ghi ở đây | Đạt |
| Mỗi luật được đánh dấu dùng nguyên, phải sửa hay bỏ | Đã đánh dấu trong [luật](references/rules.md); luật chưa gặp dịp dùng thì ghi "chưa thử" |

Còn lại trước khi bỏ chữ "nháp": gom code dùng chung.
