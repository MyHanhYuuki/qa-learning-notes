# Kata 01: Phân vùng tương đương và phân tích giá trị biên

Bài luyện phân vùng tương đương (equivalence partitioning, EP) và phân tích giá trị biên (boundary value analysis, BVA) trên một quy tắc giảm giá thuê xe theo số ngày. Phần BVA làm cả hai biến thể 2-value và 3-value theo syllabus ISTQB CTFL v4.0.

- **Kỹ thuật**: EP, BVA 2-value, BVA 3-value
- **Độ khó**: cơ bản
- **Thời gian gợi ý**: 20–30 phút

## Đề bài

Ứng dụng thuê xe đạp điện tính tiền thuê theo số ngày khách nhập ở màn hình đặt xe. Giá gốc là 100.000 đ/ngày. Quy tắc nghiệp vụ:

| Số ngày thuê | Kết quả |
|---|---|
| Từ 1 đến 2 ngày | Không giảm giá |
| Từ 3 đến 6 ngày | Giảm 10% tổng tiền |
| Từ 7 đến 30 ngày | Giảm 20% tổng tiền |
| Nhỏ hơn 1 hoặc lớn hơn 30 | Từ chối đặt, hiện thông báo "Số ngày thuê phải từ 1 đến 30" |

Tổng tiền = số ngày × 100.000 đ × (1 − tỷ lệ giảm).

## Giả định

- Ô "Số ngày thuê" chỉ nhận số nguyên, có thể âm. Việc kiểm tra ký tự không phải số, số thập phân, ô trống thuộc một quy tắc kiểm tra dữ liệu khác, nằm ngoài phạm vi bài này.
- Giới hạn của kiểu số nguyên (giá trị lớn nhất, nhỏ nhất mà hệ thống lưu được) không xét ở đây.
- Mỗi số ngày chỉ dẫn tới đúng một kết quả trong bảng trên, tức là các vùng không chồng lên nhau.

## Nhiệm vụ

1. Liệt kê các phân vùng tương đương của "Số ngày thuê", ghi rõ vùng hợp lệ (valid) và không hợp lệ (invalid).
2. Viết bộ test đạt 100% độ phủ EP với số test ít nhất.
3. Xác định các giá trị biên (boundary value) của mọi phân vùng.
4. Liệt kê các giá trị cần test để đạt 100% độ phủ BVA 2-value, rồi 100% độ phủ BVA 3-value.
5. Viết bảng test case gồm mã, input và kết quả mong đợi (số tiền hoặc thông báo lỗi).
6. Tìm một lỗi cài đặt mà bộ BVA 2-value bỏ sót nhưng bộ BVA 3-value phát hiện được.

Làm xong hết rồi mới đọc phần lời giải.

---

## Lời giải

### 1. Phân vùng tương đương

Theo CTFL v4.0, phân vùng phải khác rỗng và không chồng lên nhau; vùng chứa giá trị hợp lệ là vùng hợp lệ, vùng chứa giá trị không hợp lệ là vùng không hợp lệ.

| Mã vùng | Khoảng giá trị | Loại | Kết quả mong đợi |
|---|---|---|---|
| P1 | ≤ 0 | Không hợp lệ | Từ chối đặt |
| P2 | 1–2 | Hợp lệ | Không giảm giá |
| P3 | 3–6 | Hợp lệ | Giảm 10% |
| P4 | 7–30 | Hợp lệ | Giảm 20% |
| P5 | ≥ 31 | Không hợp lệ | Từ chối đặt |

Có 5 phân vùng, tức 5 coverage item cho EP.

### 2. Bộ test EP

Mỗi vùng một giá trị đại diện là đủ. Chọn giá trị nằm giữa vùng để tách bạch với phần BVA:

| ID | Input (ngày) | Vùng | Kết quả mong đợi |
|---|---|---|---|
| EP-01 | -5 | P1 | Từ chối, hiện "Số ngày thuê phải từ 1 đến 30" |
| EP-02 | 2 | P2 | 200.000 đ |
| EP-03 | 4 | P3 | 360.000 đ |
| EP-04 | 15 | P4 | 1.200.000 đ |
| EP-05 | 45 | P5 | Từ chối, hiện "Số ngày thuê phải từ 1 đến 30" |

Vùng P2 chỉ có hai phần tử nên giá trị nào cũng là giá trị biên. Đó là điều bình thường với vùng hẹp.

### 3. Giá trị biên

Giá trị biên là giá trị nhỏ nhất và lớn nhất của một phân vùng có thứ tự. P1 và P5 không có đầu mút ở phía vô hạn (theo giả định, giới hạn kiểu số không xét), nên mỗi vùng chỉ có một giá trị biên.

| Vùng | Giá trị biên |
|---|---|
| P1 (≤ 0) | 0 |
| P2 (1–2) | 1, 2 |
| P3 (3–6) | 3, 6 |
| P4 (7–30) | 7, 30 |
| P5 (≥ 31) | 31 |

Có 4 đường ranh giới giữa các vùng (0|1, 2|3, 6|7, 30|31) nhưng 8 giá trị biên: 0, 1, 2, 3, 6, 7, 30, 31. Ranh giới và giá trị biên là hai khái niệm khác nhau.

```mermaid
flowchart LR
    P1["P1 invalid: ≤ 0<br/>biên: 0"] ---|"ranh giới 0 | 1"| P2["P2: 1 đến 2<br/>biên: 1, 2"]
    P2 ---|"ranh giới 2 | 3"| P3["P3: 3 đến 6<br/>biên: 3, 6"]
    P3 ---|"ranh giới 6 | 7"| P4["P4: 7 đến 30<br/>biên: 7, 30"]
    P4 ---|"ranh giới 30 | 31"| P5["P5 invalid: ≥ 31<br/>biên: 31"]
```

*Hình: Năm phân vùng của "Số ngày thuê" trên trục số: 4 ranh giới (trên các đường nối) và 8 giá trị biên (trong các ô).*

### 4. Giá trị cần test cho BVA

**BVA 2-value.** Với mỗi giá trị biên có hai coverage item: chính giá trị biên đó và giá trị gần nhất thuộc vùng kề bên.

| Giá trị biên | Coverage item |
|---|---|
| 0 | 0, 1 |
| 1 | 1, 0 |
| 2 | 2, 3 |
| 3 | 3, 2 |
| 6 | 6, 7 |
| 7 | 7, 6 |
| 30 | 30, 31 |
| 31 | 31, 30 |

Hợp các tập lại: **{0, 1, 2, 3, 6, 7, 30, 31}**, 8 giá trị. Khi mọi vùng đều được xét, tập 2-value trùng đúng với tập giá trị biên.

**BVA 3-value.** Với mỗi giá trị biên có ba coverage item: giá trị biên và cả hai giá trị láng giềng.

| Giá trị biên | Coverage item |
|---|---|
| 0 | -1, 0, 1 |
| 1 | 0, 1, 2 |
| 2 | 1, 2, 3 |
| 3 | 2, 3, 4 |
| 6 | 5, 6, 7 |
| 7 | 6, 7, 8 |
| 30 | 29, 30, 31 |
| 31 | 30, 31, 32 |

Hợp các tập lại: **{-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 29, 30, 31, 32}**, 14 giá trị, không phải 8 × 3 = 24. Các láng giềng dùng chung giữa những giá trị biên gần nhau, nhất là quanh vùng hẹp P2.

### 5. Bảng test case

Bảng gộp cả hai biến thể. Cột "2V" đánh dấu giá trị thuộc bộ 2-value; bộ 3-value gồm tất cả các dòng.

| ID | Input (ngày) | 2V | Kết quả mong đợi |
|---|---|---|---|
| BV-01 | -1 | | Từ chối, hiện "Số ngày thuê phải từ 1 đến 30" |
| BV-02 | 0 | x | Từ chối, hiện "Số ngày thuê phải từ 1 đến 30" |
| BV-03 | 1 | x | 100.000 đ |
| BV-04 | 2 | x | 200.000 đ |
| BV-05 | 3 | x | 270.000 đ |
| BV-06 | 4 | | 360.000 đ |
| BV-07 | 5 | | 450.000 đ |
| BV-08 | 6 | x | 540.000 đ |
| BV-09 | 7 | x | 560.000 đ |
| BV-10 | 8 | | 640.000 đ |
| BV-11 | 29 | | 2.320.000 đ |
| BV-12 | 30 | x | 2.400.000 đ |
| BV-13 | 31 | x | Từ chối, hiện "Số ngày thuê phải từ 1 đến 30" |
| BV-14 | 32 | | Từ chối, hiện "Số ngày thuê phải từ 1 đến 30" |

Bộ BVA cũng phủ đủ 5 phân vùng, nên trong thực tế có thể bỏ bộ EP riêng. Bộ EP ở mục 2 giữ lại để luyện từng kỹ thuật một cách tách bạch.

### 6. Lỗi mà chỉ BVA 3-value bắt được

Giả sử điều kiện từ chối "số ngày ≤ 0" bị cài nhầm thành "số ngày = 0". Giá trị âm khi đó lọt xuống nhánh "không giảm giá":

- Bộ 2-value quanh ranh giới 0|1 chỉ thử 0 và 1. Hệ thống từ chối 0 và tính 100.000 đ cho 1, đúng như mong đợi, lỗi lọt qua.
- Bộ 3-value có thêm -1. Mong đợi là từ chối, hệ thống lỗi lại tính -100.000 đ, lỗi bị phát hiện.

Đây là cùng kiểu ví dụ mà syllabus CTFL v4.0 dùng để giải thích vì sao 3-value BVA chặt hơn 2-value BVA (điều kiện "≤" bị cài thành "="). Test EP-01 với giá trị -5 cũng bắt được lỗi này, một lý do nên chọn đại diện EP nằm xa biên thay vì sát biên.

### Tự rà soát độ phủ

| Kỹ thuật | Coverage item | Đã phủ | Độ phủ |
|---|---|---|---|
| EP | 5 phân vùng | 5 (EP-01 đến EP-05) | 100% |
| BVA 2-value | 8 giá trị biên | 8 (các dòng có "x") | 100% |
| BVA 3-value | 14 giá trị (biên và láng giềng) | 14 (BV-01 đến BV-14) | 100% |

Câu hỏi tự kiểm:

- Mỗi vùng hợp lệ và không hợp lệ đã có ít nhất một test chưa?
- Mỗi giá trị biên đã có láng giềng ở vùng kề bên (2-value) hoặc cả hai láng giềng (3-value) chưa?
- Kết quả mong đợi có phải là con số cụ thể, không phải "hiển thị đúng giá"?

### Lỗi thường gặp

- **Chỉ test vùng hợp lệ.** Theo CTFL v4.0, 100% độ phủ EP phải gồm cả vùng không hợp lệ (P1, P5).
- **Nhầm ranh giới với giá trị biên.** Bốn ranh giới cho tám giá trị biên; đếm thiếu dẫn tới bỏ sót 1, 3, 7 hoặc 31.
- **Nhân số coverage item một cách máy móc.** BVA 3-value ở đây cần 14 giá trị, không phải 24, vì các láng giềng dùng chung.
- **Chọn láng giềng sai bước.** Dữ liệu là số nguyên nên láng giềng của 7 là 6 và 8; dùng 6,5 là sai với giả định của bài.
- **Phân vùng chồng nhau do đặc tả mơ hồ.** Nếu đặc tả viết "1–3 ngày" và "3–6 ngày", giá trị 3 thuộc hai vùng. Gặp trường hợp này cần hỏi lại người viết yêu cầu trước khi thiết kế test.
- **Kết quả mong đợi chung chung.** "Tính đúng giá" không kiểm được; phải ghi số tiền cụ thể như 560.000 đ.

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.1 (Equivalence Partitioning) và 4.2.2 (Boundary Value Analysis): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
- ISTQB Glossary, *equivalence partitioning*: https://glossary.istqb.org/en_US/term/equivalence-partitioning
- ISTQB Glossary, *equivalence partition*: https://glossary.istqb.org/en_US/term/equivalence-partition
- ISTQB Glossary, *boundary value analysis*: https://glossary.istqb.org/en_US/term/boundary-value-analysis
- ISTQB Glossary, *boundary value*: https://glossary.istqb.org/en_US/term/boundary-value
- M. Hamburg, A. Roman, *Boundary Value Analysis* (white paper đăng trên istqb.org), phần phân biệt ranh giới với giá trị biên và cách đếm coverage item: https://istqb.org/wp-content/uploads/2025/10/Boundary-Value-Analysis-white-paper.pdf
