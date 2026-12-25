# Bài 03: Bảng quyết định và cây phân loại

Bài này đi từ cách nghĩ nguyên nhân và kết quả (cause-effect) sang decision table: lập bảng đầy đủ, gộp cột, đo rule coverage và đánh đổi khi gộp. Phần cuối giới thiệu classification tree method, một kỹ thuật ngoài syllabus CTFL dùng để tổ chức partition của nhiều khía cạnh trước khi chọn tổ hợp.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Bài luyện lập bảng và gộp cột cơ bản có ở [Kata 02](../test-design-katas/kata-02-bang-quyet-dinh.md).

## Khái niệm chính

### Decision table theo syllabus

ISTQB CTFL v4.0.1, mục 4.2.3:

| Điểm | Nội dung |
|---|---|
| Dùng khi | Yêu cầu nêu các tổ hợp điều kiện khác nhau dẫn tới kết quả khác nhau, ví dụ business rule |
| Cấu trúc | Hàng: điều kiện và hành động. Cột: một decision rule, tức một tổ hợp điều kiện duy nhất cùng hành động tương ứng |
| Limited-entry | Giá trị điều kiện và hành động là Boolean (T/F) |
| Extended-entry | Điều kiện hoặc hành động có nhiều giá trị: khoảng số, partition, giá trị rời rạc |
| Ký hiệu điều kiện | T: thỏa; F: không thỏa; "–": giá trị không ảnh hưởng kết quả; N/A: điều kiện không khả thi với rule đó |
| Ký hiệu hành động | X: hành động xảy ra; trống: không xảy ra |
| Bảng đầy đủ | Đủ cột cho mọi tổ hợp điều kiện |
| Rút gọn | Xóa cột có tổ hợp không khả thi; gộp các cột mà một số điều kiện không ảnh hưởng kết quả thành một cột |
| Coverage item | Các cột có tổ hợp điều kiện khả thi; coverage = số cột đã chạy / tổng số cột khả thi |
| Điểm mạnh | Tìm được tổ hợp dễ bị bỏ sót; lộ ra chỗ hở và mâu thuẫn trong yêu cầu |
| Điểm yếu | Số rule tăng theo hàm mũ khi thêm điều kiện; khi đó dùng bảng đã tối giản hoặc cách tiếp cận dựa trên rủi ro |

Syllabus nói thuật toán tối giản bảng nằm ngoài phạm vi CTFL.

### Cause-effect thinking

Cause-effect graphing là kỹ thuật kinh điển nhưng không có trong CTFL v4.0.1. (Syllabus chỉ nhắc cause-effect diagram như một công cụ nhận diện rủi ro ở mục 5.2.3, là thứ khác.) Phần dưới đây là nhận định, dùng tư duy cause-effect như bước chuẩn bị cho decision table, không vẽ đồ thị đầy đủ.

| Bước | Việc làm | Kết quả |
|---|---|---|
| 1. Tách cause | Gạch chân mọi điều kiện đầu vào trong yêu cầu: "nếu", "khi", "trừ khi", "chỉ với" | Danh sách điều kiện độc lập, mỗi điều kiện kiểm được T/F hoặc theo partition |
| 2. Tách effect | Gạch chân mọi kết quả: số tiền, thông báo, trạng thái, email | Danh sách hành động |
| 3. Nối quan hệ | Effect nào xảy ra khi cause nào kết hợp (AND, OR, NOT) | Các rule ban đầu |
| 4. Tìm ràng buộc giữa cause | Loại trừ nhau (không thể cùng T), bao hàm (A đúng thì B đúng), bắt buộc một trong số | Tổ hợp không khả thi, đánh N/A hoặc xóa |
| 5. Tìm chỗ hở | Tổ hợp nào yêu cầu không nói kết quả? Hai câu nào cho kết quả trái nhau? | Câu hỏi gửi PO |

Ràng buộc ở bước 4 là chỗ hay sai: "thành viên VIP" và "khách vãng lai" loại trừ nhau, nên tổ hợp (VIP = T, vãng lai = T) không khả thi. Tốt hơn nữa là gộp hai điều kiện đó thành một điều kiện extended-entry "loại khách" với ba giá trị.

### Gộp cột và rule coverage

Gộp hai cột khi chúng chỉ khác nhau ở một điều kiện và có cùng hành động; điều kiện đó thành "–".

| Câu hỏi | Trả lời |
|---|---|
| Coverage đo trên bảng nào? | Trên bảng mà đội đã thống nhất làm test basis. Bảng đầy đủ 8 cột và bảng gộp 6 cột cho hai mẫu số khác nhau; báo cáo phải nói rõ |
| Gộp có làm mất gì không? | Có. Cột gộp chỉ được chạy với một giá trị của điều kiện "–". Gộp là giả định "điều kiện này không ảnh hưởng", và giả định đó có thể sai trong code |
| Gộp có duy nhất không? | Không phải lúc nào cũng vậy; với cùng một bảng có thể có nhiều cách gộp hợp lệ cho cùng số cột |

Nhận định về cách giảm rủi ro của việc gộp:

- Gộp theo yêu cầu, không theo cảm tính: chỉ gộp khi yêu cầu nói rõ điều kiện không ảnh hưởng.
- Với cột gộp rủi ro cao, chọn giá trị "–" khó hơn (ví dụ khách thường thay vì VIP), hoặc xoay vòng giá trị qua các lần chạy regression.
- Khi code có nhánh riêng cho điều kiện đã gộp (xem được qua review hoặc coverage report), cân nhắc tách lại cột.

### Classification tree method

Classification tree method không có trong syllabus CTFL v4.0.1. Kỹ thuật được Grochtmann và Grimm công bố năm 1993 (nguồn ở cuối bài). Phần mô tả dưới đây là nhận định, tóm lược cách dùng phổ biến.

| Thành phần | Ý nghĩa |
|---|---|
| Gốc (test object) | Chức năng cần test |
| Classification | Một khía cạnh ảnh hưởng đến hành vi, ví dụ "khoảng giá", "sắp xếp" |
| Class | Các partition của khía cạnh đó, không chồng lấn và phủ hết miền (giống EP, mục 4.2.1) |
| Combination table | Bảng bên dưới cây; mỗi dòng là một test case, chọn đúng một class lá từ mỗi classification |

Cách chọn dòng trong combination table: tối thiểu là mỗi class xuất hiện ít nhất một lần (tương đương Each Choice, mục 4.2.1); chặt hơn là mọi cặp class (pairwise, [Bài 05](05-pairwise-va-to-hop.md)); chặt nhất là mọi tổ hợp. Giá trị của cây nằm ở việc nhìn thấy cấu trúc: thiếu classification nào, class nào chồng lấn, trước khi chọn tổ hợp.

| So sánh | Decision table | Classification tree |
|---|---|---|
| Mạnh khi | Kết quả phụ thuộc tổ hợp điều kiện cụ thể | Nhiều khía cạnh, nhiều partition, phần lớn độc lập |
| Trọng tâm | Ánh xạ điều kiện → hành động | Cấu trúc của miền input |
| Expected result | Có sẵn trong bảng | Phải xác định riêng cho từng dòng |
| Bùng nổ tổ hợp | Theo 2^n với n điều kiện Boolean | Theo tích số class; kiểm soát bằng cách chọn dòng |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Bảng quyết định là công cụ review yêu cầu trước khi là công cụ test

**Tình huống minh họa.** Chính sách đổi trả có 4 điều kiện. Tester lập bảng đầy đủ 16 cột trong buổi refinement và chỉ vào 3 cột mà đặc tả không nói gì: "hàng lỗi do shop, quá 30 ngày, khách VIP thì sao?". PO, BA và trưởng nhóm CSKH trả lời ba cách khác nhau.

Đây là điểm mạnh syllabus nêu: decision table lộ ra chỗ hở và mâu thuẫn của yêu cầu (mục 4.2.3). Senior dùng bảng trong buổi refinement, không đợi đến lúc viết case. Ba câu trả lời khác nhau là defect của test basis, sửa bằng một câu trong đặc tả, rẻ hơn nhiều so với sửa sau khi code.

### 2. Gộp cột che mất lỗi

**Tình huống minh họa.** Bảng phí giao hàng gộp "thành viên VIP" thành "–" ở cột "đơn trên 500.000 đ, nội thành" vì yêu cầu nói đơn trên 500.000 đ nội thành đều miễn phí. Test chạy với khách VIP, pass. Trên production, khách thường vẫn bị tính phí: code kiểm VIP trước, rồi mới kiểm giá trị đơn chỉ trong nhánh VIP.

Gộp cột là giả định điều kiện không ảnh hưởng; code không có nghĩa vụ tuân theo giả định đó. Với cột rủi ro cao, senior chọn giá trị "–" ít đặc quyền hơn (khách thường), vì đó là nơi lỗi "quên nhánh" hay xảy ra.

### 3. Khi số điều kiện quá lớn

**Tình huống minh họa.** Bảng tính phí bảo hiểm có 9 điều kiện, bảng đầy đủ 512 cột. Đội tranh luận giữa "test hết" và "test vài case chính".

Senior không chọn một trong hai. Senior tách bảng theo cấu trúc nghiệp vụ: các điều kiện quyết định "có được bảo hiểm không" thành một bảng nhỏ; các điều kiện tính hệ số phí thành bảng khác (thường dùng EP và BVA cho từng hệ số). Sau đó áp rủi ro: cột ảnh hưởng tiền lớn hoặc yêu cầu pháp lý được chạy đủ; phần còn lại dùng pairwise. Syllabus nêu đúng hai hướng này: bảng tối giản hoặc cách tiếp cận dựa trên rủi ro (mục 4.2.3).

### 4. Classification tree giúp thấy thứ bị thiếu

**Tình huống minh họa.** Bộ test tìm kiếm sản phẩm có 60 case, nhưng khi vẽ cây phân loại thì thấy không có case nào cho "giá tối thiểu lớn hơn giá tối đa", và class "từ khóa có ký tự đặc biệt" chưa từng xuất hiện.

Cây không sinh ra thêm case một cách máy móc; nó làm cấu trúc của miền input hiện ra để đội nhìn thấy lỗ hổng. Senior dùng cây khi có nhiều khía cạnh (bộ lọc, cấu hình, form dài) và cần giải thích coverage cho người khác.

## Ví dụ

### Phần A: decision table cho chính sách đổi trả

Bối cảnh giả định: Shop A có chính sách đổi trả.

> Hàng lỗi do shop, yêu cầu trong 7 ngày: hoàn 100%, shop chịu phí gửi trả. Hàng lỗi do shop quá 7 ngày: khách VIP vẫn được hoàn 100% và shop chịu phí; khách thường chuyển sang bảo hành. Khách đổi ý trong 7 ngày: VIP được hoàn 100%, khách thường bị trừ 30.000 đ; cả hai tự trả phí gửi. Đổi ý quá 7 ngày: từ chối.

Điều kiện: C1 khách VIP; C2 yêu cầu trong 7 ngày; C3 lỗi do shop.

**Bảng đầy đủ (8 cột):**

| | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| C1 VIP | T | F | T | F | T | F | T | F |
| C2 Trong 7 ngày | T | T | F | F | T | T | F | F |
| C3 Lỗi do shop | T | T | T | T | F | F | F | F |
| A1 Hoàn 100% | X | X | X | | X | | | |
| A2 Hoàn, trừ 30.000 đ | | | | | | X | | |
| A3 Shop chịu phí gửi trả | X | X | X | | | | | |
| A4 Chuyển bảo hành | | | | X | | | | |
| A5 Từ chối | | | | | | | X | X |

**Gộp cột:**

- R1 và R2 chỉ khác C1, cùng hành động: gộp thành R1-2 (C1 = –).
- R7 và R8 chỉ khác C1, cùng hành động: gộp thành R7-8.
- R3 cùng hành động với R1-2 nhưng khác C2 và đã gộp C1; có thể chọn gộp R1 với R3 (C2 = –) thay vì R1 với R2. Hai cách cho cùng số cột; chọn cách bám sát câu chữ yêu cầu ("lỗi do shop trong 7 ngày" là một quy tắc), tức R1-2.

**Bảng sau khi gộp (6 cột):**

| | R1-2 | R3 | R4 | R5 | R6 | R7-8 |
|---|---|---|---|---|---|---|
| C1 VIP | – | T | F | T | F | – |
| C2 Trong 7 ngày | T | F | F | T | T | F |
| C3 Lỗi do shop | T | T | T | F | F | F |
| Hành động | Hoàn 100%, shop chịu phí | Hoàn 100%, shop chịu phí | Bảo hành | Hoàn 100%, khách trả phí | Hoàn trừ 30.000 đ, khách trả phí | Từ chối |

**Test case:**

| ID | Rule | Data | Expected |
|---|---|---|---|
| TC-01 | R1-2 | Khách thường, ngày thứ 7, lỗi do shop | Hoàn 100%, shop chịu phí |
| TC-02 | R3 | VIP, ngày thứ 8, lỗi do shop | Hoàn 100%, shop chịu phí |
| TC-03 | R4 | Khách thường, ngày thứ 8, lỗi do shop | Chuyển bảo hành |
| TC-04 | R5 | VIP, ngày thứ 3, đổi ý | Hoàn 100%, khách trả phí |
| TC-05 | R6 | Khách thường, ngày thứ 3, đổi ý | Hoàn, trừ 30.000 đ, khách trả phí |
| TC-06 | R7-8 | Khách thường, ngày thứ 10, đổi ý | Từ chối |

Ghi chú thiết kế:

- TC-01 chọn khách thường cho cột gộp R1-2 (giá trị ít đặc quyền hơn), theo nhận định ở phần thực chiến.
- Ngày thứ 7 và thứ 8 được chọn để cột nào cũng chạm biên của C2; đây là kết hợp với BVA (C2 thực ra là partition có thứ tự của "số ngày").
- Coverage: 6/6 cột của bảng gộp (100%); theo bảng đầy đủ là 6/8 cột được chạy trực tiếp. Báo cáo nói rõ mẫu số.
- Chỗ hở tìm được khi lập bảng: chính sách không nói gì về hàng đã qua sử dụng, hay đơn có nhiều sản phẩm chỉ đổi một phần. Đây là câu hỏi cho PO.

### Phần B: classification tree cho bộ lọc tìm kiếm

Chức năng tìm kiếm sản phẩm có 4 khía cạnh.

```mermaid
flowchart TD
    R["Tìm kiếm sản phẩm"] --> K["Từ khóa"]
    R --> D["Danh mục"]
    R --> G["Khoảng giá"]
    R --> S["Sắp xếp"]
    K --> K1["Trống"]
    K --> K2["Một từ"]
    K --> K3["Nhiều từ"]
    K --> K4["Có ký tự đặc biệt"]
    D --> D1["Tất cả"]
    D --> D2["Một danh mục"]
    G --> G1["Không đặt"]
    G --> G2["Chỉ giá tối thiểu"]
    G --> G3["Tối thiểu ≤ tối đa"]
    G --> G4["Tối thiểu > tối đa (invalid)"]
    S --> S1["Liên quan"]
    S --> S2["Giá tăng dần"]
    S --> S3["Mới nhất"]
```

Tổ hợp đầy đủ: 4 × 2 × 4 × 3 = 96. Combination table chọn mỗi class ít nhất một lần, class invalid đứng riêng một dòng:

| Dòng | Từ khóa | Danh mục | Khoảng giá | Sắp xếp | Expected |
|---|---|---|---|---|---|
| 1 | Trống | Tất cả | Không đặt | Liên quan | Danh sách mặc định |
| 2 | Một từ | Một danh mục | Chỉ giá tối thiểu | Giá tăng dần | Chỉ sản phẩm đúng danh mục, giá ≥ min, xếp tăng |
| 3 | Nhiều từ | Tất cả | Tối thiểu ≤ tối đa | Mới nhất | Khớp mọi từ (theo quy tắc đã hỏi), trong khoảng giá |
| 4 | Có ký tự đặc biệt | Một danh mục | Không đặt | Liên quan | Không lỗi, ký tự được xử lý an toàn |
| 5 | Một từ | Tất cả | Tối thiểu > tối đa | Liên quan | Báo lỗi khoảng giá hoặc tự hoán đổi (theo yêu cầu) |

5 dòng thay cho 96 tổ hợp, đạt mức "mỗi class ít nhất một lần". Nếu nghi có tương tác (ví dụ "sắp xếp giá" sai khi có lọc danh mục), nâng lên pairwise cho các classification hợp lệ.

## Lỗi hay gặp

- **Điều kiện không độc lập.** "VIP" và "vãng lai" là hai điều kiện Boolean loại trừ nhau, sinh ra cột vô nghĩa; nên dùng một điều kiện extended-entry.
- **Gộp cột theo cảm tính.** Gộp khi yêu cầu không nói rõ điều kiện không ảnh hưởng.
- **Báo coverage không nói mẫu số.** "100%" của bảng gộp khác "100%" của bảng đầy đủ.
- **Không chạy cột N/A nhưng cũng không kiểm hệ thống chặn nó.** Tổ hợp "không khả thi" theo yêu cầu đôi khi khả thi qua API.
- **Dùng bảng quyết định cho logic tuần tự.** Kết quả phụ thuộc thứ tự sự kiện thì dùng state transition ([Bài 04](04-chuyen-trang-thai-va-luong-nghiep-vu.md)).
- **Lập bảng sau khi code xong.** Mất giá trị lớn nhất là tìm chỗ hở yêu cầu sớm.
- **Classification tree không có expected result.** Cây chỉ chọn input; mỗi dòng vẫn cần oracle.
- **Class chồng lấn trong cây.** "Một từ" và "có ký tự đặc biệt" có thể cùng đúng; cần quy ước rõ hoặc tách thành hai classification.

## Câu hỏi tự kiểm

1. Đặc tả có 5 điều kiện Boolean. Bảng đầy đủ có bao nhiêu cột? PO nói "test 32 case thì quá nhiều". Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

2^5 = 32 cột. Các bước giảm có cơ sở:

- Xóa cột không khả thi do ràng buộc giữa điều kiện (mục 4.2.3).
- Gộp cột có điều kiện không ảnh hưởng, theo đúng câu chữ yêu cầu.
- Nếu còn nhiều, ưu tiên theo rủi ro: cột liên quan tiền hoặc pháp lý chạy đủ, phần còn lại chọn theo pairwise hoặc theo tần suất sử dụng.

Báo cáo nói rõ: bao nhiêu cột khả thi, bao nhiêu được chạy, phần nào chấp nhận rủi ro. Quyết định cắt thuộc PO, nhưng phải dựa trên thông tin đó.

</details>

2. Bạn đã gộp R1 và R2 vì C1 (VIP) không ảnh hưởng. Khi chạy, nên dùng khách VIP hay khách thường cho cột gộp? Vì sao?

<details><summary>Đáp án gợi ý</summary>

Nên chọn giá trị có khả năng lộ lỗi cao hơn. Lỗi hay gặp là code chỉ xử lý đúng ở nhánh đặc quyền (VIP) và quên nhánh thường, nên khách thường thường là lựa chọn tốt.

Nếu cột này rủi ro cao, có thể xoay vòng giá trị giữa các lần regression, hoặc tách lại thành hai cột. Đây là đánh đổi giữa số case và độ tin cậy của giả định "không ảnh hưởng"; giả định đó đến từ yêu cầu, còn code có thể không tuân theo.

</details>

3. Trong buổi refinement, bạn lập bảng và thấy 3 tổ hợp đặc tả không nói kết quả. PO nói "mấy trường hợp đó hiếm, để sau". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Hiếm không có nghĩa là không xảy ra; khi xảy ra mà không có quy tắc, developer sẽ tự quyết trong code, và hành vi đó không ai kiểm.

Đề xuất tối thiểu: PO chốt một quy tắc mặc định (ví dụ "chuyển CSKH xử lý tay") để có expected result, ghi vào AC. Nếu PO vẫn hoãn, ghi rủi ro vào risk register và đánh dấu 3 cột là "chưa có test basis" trong báo cáo coverage. Tìm chỗ hở yêu cầu là điểm mạnh của decision table (mục 4.2.3); bỏ qua nó là bỏ giá trị lớn nhất của kỹ thuật.

</details>

4. Yêu cầu: "Đơn ≥ 500.000 đ hoặc khách VIP thì miễn phí giao, trừ đơn ngoại thành nặng trên 20 kg." Hãy xác định cause, effect và một ràng buộc cần hỏi.

<details><summary>Đáp án gợi ý</summary>

- **Cause**: đơn ≥ 500.000 đ; khách VIP; ngoại thành; nặng trên 20 kg.
- **Effect**: miễn phí giao, hoặc tính phí.
- **Cấu trúc logic**: miễn phí = (đơn ≥ 500.000 OR VIP) AND NOT (ngoại thành AND nặng > 20 kg).

Câu hỏi cần hỏi:
- "Ngoại thành nặng trên 20 kg" chặn cả khách VIP hay chỉ chặn điều kiện giá trị đơn? Câu chữ đọc được theo cả hai cách.
- Đơn đúng 20 kg thuộc nhóm nào?

Hai điều kiện giá trị đơn và cân nặng là partition có thứ tự, nên kết hợp thêm BVA (500.000, 499.999; 20, 20,001 kg theo độ phân giải của cân).

</details>

5. Bảng tính phí bảo hiểm có 9 điều kiện. Đồng nghiệp đề xuất bỏ decision table, chỉ dùng exploratory testing. Bạn đánh giá thế nào?

<details><summary>Đáp án gợi ý</summary>

Exploratory bổ sung tốt nhưng không thay được cách tiếp cận hệ thống cho logic tính tiền. Dễ bỏ sót tổ hợp, khó chứng minh coverage, khó lặp lại cho regression.

Đề xuất trung gian:
- Tách bảng theo cấu trúc nghiệp vụ: bảng nhỏ cho điều kiện "có được bảo hiểm"; EP và BVA cho từng hệ số phí.
- Chạy đủ cột rủi ro cao, pairwise cho phần còn lại.
- Thêm một phiên exploratory có charter cho các tổ hợp lạ.

Syllabus nêu cách xử lý khi bảng quá lớn là tối giản hoặc dựa trên rủi ro (mục 4.2.3), không phải bỏ kỹ thuật.

</details>

6. Form đăng ký bảo hiểm du lịch có 6 khía cạnh (điểm đến, thời gian, độ tuổi, số người, gói, phương thức thanh toán), mỗi khía cạnh 3–5 partition, phần lớn độc lập. Bạn dùng decision table hay classification tree?

<details><summary>Đáp án gợi ý</summary>

Classification tree hợp hơn để tổ chức miền input: nhiều khía cạnh, nhiều partition, phần lớn không tạo quy tắc kết hợp. Cây cho thấy ngay thiếu khía cạnh nào, partition nào chồng lấn; combination table chọn dòng theo Each Choice hoặc pairwise.

Nếu có vài quy tắc kết hợp thật (ví dụ "trên 70 tuổi và điểm đến nhóm A thì cần gói cao cấp"), dùng decision table nhỏ riêng cho quy tắc đó. Hai kỹ thuật bổ sung nhau. Lưu ý classification tree không có trong CTFL; dùng nó là lựa chọn của đội, nên giải thích cách đọc cây cho người review.

</details>

7. Báo cáo của bạn ghi "decision table coverage 100%". Khách hàng đọc đặc tả, đếm được 8 tổ hợp, còn bạn chỉ có 6 case. Giải thích thế nào?

<details><summary>Đáp án gợi ý</summary>

Coverage của bạn đo trên bảng đã gộp (6 cột khả thi); khách hàng đếm trên bảng đầy đủ (8 tổ hợp). Cả hai đúng theo mẫu số của mình. Lỗi là báo cáo không nêu mẫu số.

Sửa báo cáo: "6/6 rule của bảng gộp; tương đương 6/8 tổ hợp đầy đủ được chạy trực tiếp; 2 tổ hợp được đại diện bởi cột gộp R1-2 và R7-8 vì yêu cầu nêu VIP không ảnh hưởng". Đính kèm bảng gộp để khách hàng kiểm. Nếu khách hàng không chấp nhận giả định gộp, chạy thêm 2 case; chi phí nhỏ so với mất niềm tin vào báo cáo.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.1 (Each Choice), 4.2.3 (Decision Table Testing), 5.2.3 (cause-effect diagram trong nhận diện rủi ro): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- M. Grochtmann, K. Grimm, "Classification trees for partition testing", *Software Testing, Verification and Reliability*, 3(2), 63–82, 1993, DOI: https://doi.org/10.1002/stvr.4370030203
- Nhận định (không có trong syllabus CTFL): quy trình cause-effect thinking, cách giảm rủi ro khi gộp cột, mô tả và cách dùng classification tree method, so sánh với decision table.
