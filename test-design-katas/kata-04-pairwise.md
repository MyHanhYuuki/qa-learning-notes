# Kata 04: Pairwise

Bài luyện kiểm thử pairwise trên năm tham số cấu hình của trang thanh toán, có một ràng buộc giữa các tham số. Bài so sánh số test pairwise với số tổ hợp đầy đủ, nêu cách sinh bộ test và cách tự kiểm rằng mọi cặp giá trị đều được phủ.

- **Kỹ thuật**: pairwise testing, một dạng combinatorial testing
- **Độ khó**: trung bình
- **Thời gian gợi ý**: 40–50 phút
- **Lưu ý phạm vi**: pairwise không có trong syllabus CTFL v4.0.1; với nhiều tập phân vùng, CTFL chỉ nêu Each Choice coverage (mục 4.2.1). Trong hệ ISTQB, pairwise thuộc cấp Advanced: syllabus CTAL-TA v4.0, mục 3.1.2 Combinatorial Testing (repo chưa lưu bản PDF này để đối chiếu lại số mục). Bài lý thuyết tương ứng là [test-design-techniques Bài 05](../test-design-techniques/05-pairwise-va-to-hop.md).

## Đề bài

Đội phát triển cần kiểm tra luồng thanh toán của một cửa hàng trực tuyến trên nhiều cấu hình. Các tham số và giá trị:

| Tham số | Giá trị | Số giá trị |
|---|---|---|
| Hệ điều hành (HĐH) | Windows, macOS, Android | 3 |
| Trình duyệt | Chrome, Firefox, Safari | 3 |
| Thanh toán | Thẻ, Ví điện tử, COD | 3 |
| Ngôn ngữ | vi, en | 2 |
| Loại khách | Vãng lai, Thành viên | 2 |

Ràng buộc: trong phạm vi hỗ trợ của sản phẩm, Safari chỉ được test trên macOS. Các cặp (Windows, Safari) và (Android, Safari) không khả thi.

Mỗi test case là một lần đặt hàng thành công từ giỏ hàng tới màn hình xác nhận, chạy trên một cấu hình.

## Giả định

- Giá trị của từng tham số đã được rút gọn bằng phân vùng tương đương; ví dụ "Thẻ" đại diện cho mọi loại thẻ quốc tế mà cổng thanh toán xử lý như nhau.
- Lỗi cần tìm chủ yếu là lỗi do một giá trị hoặc do tương tác giữa hai tham số. Tương tác từ ba tham số trở lên nằm ngoài mục tiêu của bộ pairwise.
- Ngoài ràng buộc Safari, mọi tổ hợp khác đều chạy được.

## Nhiệm vụ

1. Tính số tổ hợp đầy đủ và số tổ hợp khả thi sau khi áp ràng buộc.
2. Tính số cặp giá trị (pair) cần phủ.
3. Tìm cận dưới của số test pairwise, có tính ràng buộc.
4. Lập một bộ test đạt 100% pairwise coverage với số test càng gần cận dưới càng tốt.
5. Tự kiểm bằng cách đối chiếu từng cặp, hoặc viết một đoạn script để kiểm.

Làm xong hết rồi mới đọc phần lời giải.

---

## Lời giải

### 1. Số tổ hợp

- Tổ hợp đầy đủ: 3 × 3 × 3 × 2 × 2 = **108**.
- Cặp (HĐH, Trình duyệt) khả thi: 3 × 3 − 2 = 7. Tổ hợp khả thi: 7 × 3 × 2 × 2 = **84**.

### 2. Số cặp cần phủ

Theo ISTQB Glossary, trong pairwise testing mỗi điều kiện test là một cặp gồm hai cặp tham số–giá trị, ví dụ ((HĐH, Android), (Thanh toán, COD)). Đếm theo từng cặp tham số:

| Cặp tham số | Số cặp giá trị |
|---|---|
| HĐH × Trình duyệt | 9 − 2 = 7 |
| HĐH × Thanh toán | 9 |
| HĐH × Ngôn ngữ | 6 |
| HĐH × Loại khách | 6 |
| Trình duyệt × Thanh toán | 9 |
| Trình duyệt × Ngôn ngữ | 6 |
| Trình duyệt × Loại khách | 6 |
| Thanh toán × Ngôn ngữ | 6 |
| Thanh toán × Loại khách | 6 |
| Ngôn ngữ × Loại khách | 4 |
| **Tổng** | **65** |

### 3. Cận dưới

Không có ràng buộc, cận dưới là 3 × 3 = 9, vì hai tham số ba giá trị bất kỳ cần 9 cặp khác nhau và mỗi test chỉ chứa một cặp của chúng. Ràng buộc làm cận dưới tăng lên:

- Safari phải đi với đủ 3 cách thanh toán và chỉ chạy trên macOS, nên cần ít nhất 3 test macOS–Safari.
- macOS còn phải đi với Chrome và Firefox: thêm ít nhất 2 test macOS. Vậy macOS có ít nhất 5 test.
- Windows phải đi với đủ 3 cách thanh toán: ít nhất 3 test. Android cũng vậy: ít nhất 3 test.

Cận dưới: 5 + 3 + 3 = **11 test**.

### 4. Bộ test pairwise

| ID | HĐH | Trình duyệt | Thanh toán | Ngôn ngữ | Loại khách |
|---|---|---|---|---|---|
| PW-01 | Windows | Chrome | Thẻ | vi | Thành viên |
| PW-02 | Windows | Chrome | COD | en | Vãng lai |
| PW-03 | Windows | Firefox | Ví điện tử | en | Vãng lai |
| PW-04 | macOS | Chrome | Ví điện tử | en | Vãng lai |
| PW-05 | macOS | Firefox | Ví điện tử | vi | Vãng lai |
| PW-06 | macOS | Safari | Thẻ | vi | Vãng lai |
| PW-07 | macOS | Safari | Ví điện tử | en | Vãng lai |
| PW-08 | macOS | Safari | COD | en | Thành viên |
| PW-09 | Android | Chrome | Ví điện tử | vi | Thành viên |
| PW-10 | Android | Firefox | Thẻ | en | Vãng lai |
| PW-11 | Android | Firefox | COD | vi | Thành viên |

Kết quả mong đợi giống nhau cho mọi dòng: đặt hàng thành công, màn hình xác nhận hiển thị đúng ngôn ngữ đã chọn, đúng phương thức thanh toán, và với khách thành viên thì đơn xuất hiện trong lịch sử đơn hàng của tài khoản.

**11 test so với 108 tổ hợp đầy đủ (84 tổ hợp khả thi)**, tức khoảng 10% số tổ hợp đầy đủ. Bộ test đạt đúng cận dưới ở mục 3 nên là bộ nhỏ nhất có thể cho bài này.

**Cách sinh bộ test.** Bộ test được sinh bằng một script Python nhỏ theo thuật toán tham lam (greedy):

1. Lập danh sách 84 tổ hợp khả thi và 65 cặp cần phủ.
2. Lặp: chọn tổ hợp phủ được nhiều cặp chưa phủ nhất, thêm vào bộ test, loại các cặp vừa phủ.
3. Dừng khi không còn cặp nào chưa phủ.
4. Chạy lại nhiều lần với thứ tự xáo trộn khác nhau, giữ bộ nhỏ nhất.

```mermaid
flowchart TD
    A["84 tổ hợp khả thi, 65 cặp cần phủ"] --> B["Chọn tổ hợp phủ nhiều cặp chưa phủ nhất"]
    B --> C["Thêm vào bộ test, loại các cặp vừa phủ"]
    C --> D{"Còn cặp chưa phủ?"}
    D -- "Còn" --> B
    D -- "Hết" --> E["Một bộ test"]
    E --> F{"Đã chạy đủ số lần xáo trộn?"}
    F -- "Chưa" --> G["Xáo thứ tự tổ hợp"] --> B
    F -- "Rồi" --> H["Giữ bộ nhỏ nhất: 11 test"]
```

*Hình: Thuật toán tham lam dùng để sinh bộ test pairwise ở trên, theo bốn bước vừa liệt kê.*

Sau đó các dòng được sắp lại theo HĐH cho dễ đọc. Kết quả greedy không phải lúc nào cũng tối ưu; ở bài này nó trùng cận dưới nên có thể khẳng định là tối ưu. Syllabus CTAL-TA v4.0 cũng ghi nhận rằng có công cụ sinh coverage item, nhưng tìm bộ test nhỏ nhất đạt pairwise coverage nói chung là bài toán khó. Trong dự án thật, có thể dùng công cụ sinh pairwise như PICT của Microsoft thay cho script tự viết.

### 5. Tự kiểm bằng script

Đoạn script dưới liệt kê mọi cặp khả thi, đối chiếu với bộ test và báo cặp còn thiếu. Chạy bằng Python 3, không cần thư viện ngoài.

```python
from itertools import combinations, product

params = {
    "HĐH": ["Windows", "macOS", "Android"],
    "Trình duyệt": ["Chrome", "Firefox", "Safari"],
    "Thanh toán": ["Thẻ", "Ví điện tử", "COD"],
    "Ngôn ngữ": ["vi", "en"],
    "Loại khách": ["Vãng lai", "Thành viên"],
}
names = list(params)

def feasible(values):
    d = dict(values)
    return not (d.get("Trình duyệt") == "Safari" and d.get("HĐH", "macOS") != "macOS")

tests = [
    ("Windows", "Chrome",  "Thẻ",        "vi", "Thành viên"),
    ("Windows", "Chrome",  "COD",        "en", "Vãng lai"),
    ("Windows", "Firefox", "Ví điện tử", "en", "Vãng lai"),
    ("macOS",   "Chrome",  "Ví điện tử", "en", "Vãng lai"),
    ("macOS",   "Firefox", "Ví điện tử", "vi", "Vãng lai"),
    ("macOS",   "Safari",  "Thẻ",        "vi", "Vãng lai"),
    ("macOS",   "Safari",  "Ví điện tử", "en", "Vãng lai"),
    ("macOS",   "Safari",  "COD",        "en", "Thành viên"),
    ("Android", "Chrome",  "Ví điện tử", "vi", "Thành viên"),
    ("Android", "Firefox", "Thẻ",        "en", "Vãng lai"),
    ("Android", "Firefox", "COD",        "vi", "Thành viên"),
]

needed = {
    ((a, va), (b, vb))
    for a, b in combinations(names, 2)
    for va in params[a] for vb in params[b]
    if feasible([(a, va), (b, vb)])
}
covered = {
    ((a, t[i]), (b, t[j]))
    for t in tests
    for (i, a), (j, b) in combinations(enumerate(names), 2)
}
full = list(product(*params.values()))
print("Tổ hợp đầy đủ:", len(full))
print("Tổ hợp hợp lệ:", sum(feasible(list(zip(names, r))) for r in full))
print("Cặp cần phủ:", len(needed), "| bộ test:", len(tests))
print("Cặp còn thiếu:", sorted(needed - covered) or "không có")
print("Test vi phạm ràng buộc:", [t for t in tests if not feasible(list(zip(names, t)))] or "không có")
```

Kết quả khi chạy với bộ test trên:

```text
Tổ hợp đầy đủ: 108
Tổ hợp hợp lệ: 84
Cặp cần phủ: 65 | bộ test: 11
Cặp còn thiếu: không có
Test vi phạm ràng buộc: không có
```

Để chắc script thật sự bắt được lỗi, xóa dòng PW-11 rồi chạy lại: script báo thiếu 4 cặp, trong đó có ((HĐH, Android), (Thanh toán, COD)) và ((Trình duyệt, Firefox), (Thanh toán, COD)). Trên Windows, nếu console báo lỗi mã hóa ký tự, chạy bằng `python -X utf8`.

### Tự rà soát độ phủ

| Tiêu chí | Coverage item | Đã phủ | Độ phủ |
|---|---|---|---|
| Pairwise coverage | 65 cặp khả thi | 65 | 100% |
| Each Choice coverage | 13 giá trị | 13 | 100% |
| Tổ hợp đầy đủ khả thi | 84 tổ hợp | 11 | 13,1% |

Câu hỏi tự kiểm:

- Có test nào vi phạm ràng buộc không (ví dụ Windows cùng Safari)?
- Mỗi giá trị của mỗi tham số có xuất hiện ít nhất một lần không?
- Đã ghi rõ bộ test được sinh bằng cách nào để người khác tái tạo hoặc kiểm lại được chưa?

### Lỗi thường gặp

- **Đếm cả cặp không khả thi vào mẫu số.** Không loại (Windows, Safari) và (Android, Safari) thì mẫu số thành 67 và không bao giờ đạt 100%.
- **Loại ràng buộc bằng cách xóa test sau khi sinh.** Xóa các dòng chứa Windows–Safari sau khi sinh sẽ làm mất những cặp hợp lệ khác trong dòng đó; ràng buộc phải được áp ngay khi sinh.
- **Nhầm pairwise với Each Choice.** Each Choice chỉ cần mỗi giá trị xuất hiện một lần (ở bài này 3 test là đủ nếu không có ràng buộc); pairwise cần mọi cặp giá trị của mọi hai tham số.
- **Coi pairwise là đủ cho mọi rủi ro.** Lỗi do ba tham số trở lên cùng tác động có thể lọt qua. Với vùng rủi ro cao, có thể bổ sung tổ hợp đã biết là hay lỗi hoặc tăng lên n-wise, như syllabus CTAL-TA v4.0 có nêu.
- **Không rút gọn giá trị trước khi sinh.** Đưa thẳng mười loại thẻ vào tham số "Thanh toán" làm bộ test phình to; nên phân vùng tương đương trước như ở [Kata 01](kata-01-phan-vung-tuong-duong-gia-tri-bien.md).

## Nguồn

- ISTQB, *Certified Tester Advanced Level Test Analyst (CTAL-TA) Syllabus v4.0*, mục 3.1.2 (Combinatorial Testing), tải tại trang chứng chỉ: https://istqb.org/certifications/certified-tester-advanced-level-test-analyst/
- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.1 (Each Choice coverage): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB Glossary, *pairwise testing*: https://glossary.istqb.org/en_US/term/pairwise-testing
- Microsoft, PICT (công cụ sinh tổ hợp pairwise, mã nguồn mở): https://github.com/microsoft/pict
