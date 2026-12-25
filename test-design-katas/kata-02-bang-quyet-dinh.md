# Kata 02: Bảng quyết định

Bài luyện kiểm thử bằng bảng quyết định (decision table testing) trên quy tắc tính phí giao hàng của một cửa hàng trực tuyến: lập bảng đầy đủ, rút gọn bảng bằng cách gộp cột, rồi suy ra bộ test case.

- **Kỹ thuật**: bảng quyết định dạng limited-entry, gộp cột (minimization)
- **Độ khó**: cơ bản
- **Thời gian gợi ý**: 25–35 phút

## Đề bài

Ở bước thanh toán, cửa hàng tính phí giao hàng theo quy tắc sau:

1. Đơn hàng từ 500.000 đ trở lên và giao trong nội thành được miễn phí giao hàng, áp dụng cho mọi khách.
2. Khách là thành viên có đơn từ 500.000 đ trở lên được miễn phí giao hàng ở mọi khu vực.
3. Khách là thành viên có đơn dưới 500.000 đ được giảm 50% phí giao hàng ở mọi khu vực.
4. Các trường hợp còn lại tính đủ phí giao hàng.

Phí giao hàng gốc: 30.000 đ trong nội thành, 45.000 đ ở ngoại thành.

## Giả định

- "Giá trị đơn" là tổng tiền hàng sau khuyến mãi, trước phí giao hàng, tính bằng số nguyên đồng.
- Địa chỉ giao hàng thuộc đúng một trong hai khu vực: nội thành hoặc ngoại thành.
- Trạng thái thành viên được xác định trước khi vào bước thanh toán và không đổi trong lúc thanh toán.
- Mỗi tổ hợp điều kiện chỉ dẫn tới đúng một hành động về phí.

## Nhiệm vụ

1. Xác định các điều kiện (condition) và hành động (action), viết dưới dạng đúng/sai (T/F).
2. Lập bảng quyết định đầy đủ, một cột cho mỗi tổ hợp điều kiện.
3. Rút gọn bảng bằng cách gộp những cột mà một điều kiện không ảnh hưởng tới kết quả.
4. Viết bộ test case phủ 100% các cột của bảng đã rút gọn, mỗi test có dữ liệu cụ thể và số tiền phí mong đợi.
5. Cho biết bộ test rút gọn bỏ qua những tổ hợp nào của bảng đầy đủ, và khi nào nên test đủ cả bảng.

Làm xong hết rồi mới đọc phần lời giải.

---

## Lời giải

### 1. Điều kiện và hành động

| Mã | Điều kiện |
|---|---|
| C1 | Khách là thành viên |
| C2 | Giá trị đơn ≥ 500.000 đ |
| C3 | Giao trong nội thành |

| Mã | Hành động |
|---|---|
| A1 | Miễn phí giao hàng |
| A2 | Giảm 50% phí giao hàng |
| A3 | Tính đủ phí giao hàng |

Ký hiệu theo CTFL v4.0: "T" là điều kiện thỏa, "F" là không thỏa, "–" là giá trị điều kiện không ảnh hưởng tới kết quả, "N/A" là tổ hợp không khả thi. Ở phần hành động, "X" là hành động xảy ra, ô trống là không xảy ra.

### 2. Bảng đầy đủ

Ba điều kiện đúng/sai cho 2³ = 8 cột. Cả 8 tổ hợp đều khả thi.

| | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| C1 Thành viên | T | T | T | T | F | F | F | F |
| C2 Đơn ≥ 500.000 đ | T | T | F | F | T | T | F | F |
| C3 Nội thành | T | F | T | F | T | F | T | F |
| A1 Miễn phí | X | X | | | X | | | |
| A2 Giảm 50% | | | X | X | | | | |
| A3 Đủ phí | | | | | | X | X | X |
| Quy tắc áp dụng | 1, 2 | 2 | 3 | 3 | 1 | 4 | 4 | 4 |

R1 thỏa cả quy tắc 1 và 2, nhưng hai quy tắc cho cùng kết quả nên không mâu thuẫn. Kiểm tra mâu thuẫn kiểu này là một lợi ích của việc lập bảng.

### 3. Bảng rút gọn

Gộp các cặp cột chỉ khác nhau ở một điều kiện mà có cùng hành động:

- R1 và R2 khác nhau ở C3, cùng A1: gộp thành cột C3 = "–".
- R3 và R4 khác nhau ở C3, cùng A2: gộp.
- R7 và R8 khác nhau ở C3, cùng A3: gộp.
- R5 và R6 khác nhau ở C3 nhưng khác hành động: giữ nguyên hai cột.

| | M1 (R1+R2) | M2 (R3+R4) | M3 (R5) | M4 (R6) | M5 (R7+R8) |
|---|---|---|---|---|---|
| C1 Thành viên | T | T | F | F | F |
| C2 Đơn ≥ 500.000 đ | T | F | T | T | F |
| C3 Nội thành | – | – | T | F | – |
| A1 Miễn phí | X | | X | | |
| A2 Giảm 50% | | X | | | |
| A3 Đủ phí | | | | X | X |

```mermaid
flowchart TD
    C1{"C1: Thành viên?"} -- "T" --> C2a{"C2: Đơn ≥ 500.000 đ?"}
    C1 -- "F" --> C2b{"C2: Đơn ≥ 500.000 đ?"}
    C2a -- "T" --> M1["M1: Miễn phí"]
    C2a -- "F" --> M2["M2: Giảm 50%"]
    C2b -- "T" --> C3{"C3: Nội thành?"}
    C2b -- "F" --> M5["M5: Đủ phí"]
    C3 -- "T" --> M3["M3: Miễn phí"]
    C3 -- "F" --> M4["M4: Đủ phí"]
```

*Hình: Bảng rút gọn vẽ thành cây: C3 chỉ cần xét ở nhánh khách thường có đơn từ 500.000 đ, nên còn 5 lá ứng với 5 cột M1 đến M5.*

Bảng còn 5 cột. Cách gộp không duy nhất: có thể gộp R1 với R5 (C1 = "–", C2 = T, C3 = T) thay vì R1 với R2, khi đó R2 đứng riêng. Không được gộp đồng thời cả hai, vì R1 sẽ nằm trong hai cột và các cột chồng lên nhau. Syllabus CTFL v4.0 không yêu cầu thuật toán rút gọn; điều cần kiểm là mỗi tổ hợp của bảng đầy đủ thuộc đúng một cột của bảng rút gọn.

### 4. Bộ test case

Với ô "–", chọn giá trị làm test có ích nhất. Ở M1 chọn ngoại thành, vì nhánh "thành viên được miễn phí ngoài nội thành" (quy tắc 2) là phần riêng của thành viên; nhánh nội thành đã được M3 chạm tới.

| ID | Cột | Input | Kết quả mong đợi |
|---|---|---|---|
| DT-01 | M1 | Thành viên, đơn 650.000 đ, ngoại thành | Phí giao hàng 0 đ |
| DT-02 | M2 | Thành viên, đơn 320.000 đ, nội thành | Phí giao hàng 15.000 đ |
| DT-03 | M3 | Khách thường, đơn 800.000 đ, nội thành | Phí giao hàng 0 đ |
| DT-04 | M4 | Khách thường, đơn 700.000 đ, ngoại thành | Phí giao hàng 45.000 đ |
| DT-05 | M5 | Khách thường, đơn 200.000 đ, nội thành | Phí giao hàng 30.000 đ |

Điều kiện C2 có ranh giới số nên kết hợp tốt với BVA ở [Kata 01](kata-01-phan-vung-tuong-duong-gia-tri-bien.md). Hai test bổ sung nên có:

| ID | Input | Kết quả mong đợi |
|---|---|---|
| DT-06 | Khách thường, đơn 500.000 đ, nội thành | Phí giao hàng 0 đ (500.000 đ thỏa C2) |
| DT-07 | Khách thường, đơn 499.999 đ, nội thành | Phí giao hàng 30.000 đ |

### 5. Phần bảng rút gọn bỏ qua

Bộ 5 test phủ 100% cột của bảng rút gọn nhưng chỉ chạm 5 trên 8 tổ hợp của bảng đầy đủ. Ba tổ hợp không được test riêng: R1 (thành viên, ≥ 500.000 đ, nội thành), R4 (thành viên, < 500.000 đ, ngoại thành) và R8 (khách thường, < 500.000 đ, ngoại thành).

Việc gộp dựa trên giả định rằng điều kiện bị gộp thật sự không ảnh hưởng tới kết quả trong code. Ví dụ, nếu code luôn lấy phí nội thành làm gốc khi giảm 50%, R4 trả 15.000 đ thay vì 22.500 đ, mà DT-02 (nội thành) không phát hiện được. Nên test đủ 8 cột khi quy tắc thuộc vùng rủi ro cao (tiền, pháp lý), khi code xử lý các điều kiện theo thứ tự khác với đặc tả, hoặc khi số cột vẫn nhỏ như ở bài này. Syllabus CTFL v4.0 nêu bảng rút gọn hoặc cách tiếp cận dựa trên rủi ro là hai cách giảm số quy tắc phải test khi có nhiều điều kiện.

### Tự rà soát độ phủ

| Bảng | Coverage item | Đã phủ | Độ phủ |
|---|---|---|---|
| Rút gọn | 5 cột khả thi | 5 (DT-01 đến DT-05) | 100% |
| Đầy đủ | 8 cột khả thi | 5 (R2, R3, R5, R6, R7) | 62,5% |

Câu hỏi tự kiểm:

- Mỗi tổ hợp của bảng đầy đủ có thuộc đúng một cột rút gọn không?
- Mỗi cột có đúng một hành động được đánh dấu không? Cột không có hành động nào là dấu hiệu đặc tả bị thiếu.
- Test nào chọn giá trị cho ô "–", và lựa chọn đó có lý do không?

### Lỗi thường gặp

- **Gộp hai cột khác hành động.** R5 và R6 khác nhau ở C3 nhưng một bên miễn phí, một bên đủ phí, nên không gộp được.
- **Cột chồng nhau sau khi gộp.** Gộp R1 với cả R2 và R5 làm R1 thuộc hai cột, độ phủ bị đếm sai.
- **Bỏ sót tổ hợp khi lập bảng.** Lập bảng đầy đủ trước rồi mới gộp; viết ngay bảng rút gọn từ đặc tả dễ quên R6.
- **Không đánh dấu tổ hợp không khả thi.** Khi có tổ hợp không thể xảy ra, ghi "N/A" và loại khỏi mẫu số độ phủ, không âm thầm bỏ cột.
- **Kết quả mong đợi chỉ ghi tên hành động.** "Giảm 50%" chưa đủ; ghi số tiền 15.000 đ hoặc 22.500 đ để người chạy test so sánh trực tiếp.

### Bài mở rộng

Thêm điều kiện C4 "Khách đã đăng nhập", biết rằng chỉ khách đã đăng nhập mới có thể là thành viên và C4 không ảnh hưởng tới phí ngoài con đường qua C1. Bảng đầy đủ có bao nhiêu cột, bao nhiêu cột khả thi?

Đáp án: 2⁴ = 16 cột. Bốn cột có C4 = F và C1 = T là không khả thi (N/A), còn lại 12 cột khả thi. Hướng rút gọn tiếp do người đọc tự làm.

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.3 (Decision Table Testing): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
- ISTQB Glossary, *decision table testing*: https://glossary.istqb.org/en_US/term/decision-table-testing
