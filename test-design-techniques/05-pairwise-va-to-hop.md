# Bài 05: Pairwise và kiểm thử tổ hợp

Bài này giải thích kiểm thử tổ hợp (combinatorial testing): vì sao không test hết tổ hợp được, pairwise giảm số case dựa trên giả định nào, xử lý ràng buộc giữa tham số ra sao, và những trường hợp pairwise không đủ.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

Bài luyện lập bảng pairwise có ràng buộc có ở [Kata 04](../test-design-katas/kata-04-pairwise.md).

## Khái niệm chính

### Vị trí của kỹ thuật này

Pairwise và combinatorial testing không có trong syllabus CTFL v4.0.1. CTFL chỉ nêu tiêu chí đơn giản nhất cho nhiều tập partition là Each Choice coverage: mỗi partition của mỗi tập được chạy ít nhất một lần, không xét tổ hợp (mục 4.2.1). Trong hệ ISTQB, pairwise thuộc cấp Advanced: [Kata 04](../test-design-katas/kata-04-pairwise.md) dẫn syllabus CTAL-TA v4.0, mục 3.1.2 Combinatorial Testing (repo chưa lưu bản PDF này để đối chiếu lại số mục). Vì vậy phần còn lại của bài không dẫn CTFL; đó là nhận định, kèm nguồn ngoài CTFL đã kiểm.

### Các mức phủ tổ hợp

| Mức | Yêu cầu | Số case (5 tham số: 3, 4, 3, 2, 2 giá trị) |
|---|---|---|
| Each Choice (1-way) | Mỗi giá trị xuất hiện ít nhất một lần | Ít nhất 4 (bằng số giá trị của tham số nhiều giá trị nhất) |
| Pairwise (2-way) | Mỗi cặp giá trị của mọi cặp tham số xuất hiện ít nhất một lần | Ít nhất 4 × 3 = 12 (tích hai tham số nhiều giá trị nhất) |
| 3-way | Mọi bộ ba giá trị | Nhiều hơn đáng kể |
| Toàn bộ (exhaustive) | Mọi tổ hợp | 3 × 4 × 3 × 2 × 2 = 144 |

Cơ sở của pairwise: chương trình nghiên cứu của NIST cho thấy phần lớn lỗi phần mềm do một hoặc hai tham số gây ra, ít dần với ba tham số trở lên, và các lỗi được khảo sát đều do tương tác của 1 đến 6 biến (nguồn ở cuối bài). Pairwise bắt được nhóm lỗi đông nhất với chi phí thấp; nó không bảo đảm bắt lỗi do ba tham số trở lên.

### Ràng buộc (constraint)

Không phải tổ hợp nào cũng khả thi. Ràng buộc phải được khai báo trước khi sinh bảng, nếu không công cụ sẽ sinh ra case không chạy được, và khi bỏ case đó đi thì mất luôn các cặp hợp lệ khác nằm trong nó.

| Loại ràng buộc | Ví dụ |
|---|---|
| Không tương thích kỹ thuật | Apple Pay chỉ có trên iOS |
| Quy tắc nghiệp vụ | Giao nhanh không hỗ trợ COD |
| Phụ thuộc giá trị | Chọn "Xuất hóa đơn công ty" thì phải có mã số thuế |

Công cụ như PICT của Microsoft cho khai báo ràng buộc dạng `IF [Thanh toán] = "Apple Pay" THEN [Thiết bị] = "iOS";` (cú pháp IF/THEN theo tài liệu PICT).

### Các kỹ thuật bổ trợ

| Kỹ thuật | Ý nghĩa | Khi dùng |
|---|---|---|
| Seeding | Bắt buộc một số tổ hợp có mặt trong bảng | Tổ hợp phổ biến nhất trên production, tổ hợp từng gây lỗi |
| Mixed strength (sub-model) | Một nhóm tham số được phủ ở mức cao hơn (ví dụ 3-way), phần còn lại pairwise | Nhóm tham số biết là tương tác mạnh |
| Giá trị invalid tách riêng | Mỗi case chỉ có một giá trị invalid | Tránh input masking; tài liệu PICT nêu rõ lý do và dùng tiền tố `~` để đánh dấu giá trị invalid |

### Khi nào pairwise không đủ

| Tình huống | Vì sao không đủ | Bổ sung |
|---|---|---|
| Đã biết có tương tác ba tham số trở lên | Pairwise không bảo đảm phủ bộ ba | 3-way cho nhóm đó (mixed strength) |
| Kết quả phụ thuộc tổ hợp cụ thể (business rule) | Pairwise chọn tổ hợp gần như ngẫu nhiên, không theo quy tắc | Decision table ([Bài 03](03-bang-quyet-dinh-va-cay-phan-loai.md)) |
| Thứ tự thao tác quan trọng | Pairwise chỉ xét giá trị, không xét chuỗi | State transition ([Bài 04](04-chuyen-trang-thai-va-luong-nghiep-vu.md)) |
| Giá trị chọn sai từ đầu | Pairwise chỉ phủ cặp giữa các giá trị đã chọn | EP và BVA cho từng tham số trước ([Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md)) |
| Phần mềm safety-critical, rủi ro rất cao | Rủi ro còn lại của lỗi 3-way trở lên không chấp nhận được | Mức t cao hơn, kết hợp kỹ thuật khác |
| Tham số không độc lập | Ràng buộc nhiều đến mức bảng pairwise méo | Tách mô hình hoặc dùng classification tree |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Pairwise trên giá trị đã chọn kém

**Tình huống minh họa.** Đội dùng pairwise cho trang thanh toán với tham số "Số tiền" gồm hai giá trị: 100.000 đ và 1.000.000 đ. Bảng pairwise đẹp, 12 case. Lỗi production nằm ở số tiền 0 đ (đơn được giảm toàn bộ): không có trong mô hình.

Pairwise không thay được phân tích từng tham số. Senior làm EP và BVA trước để chọn giá trị đại diện cho từng tham số, sau đó mới dùng pairwise để ghép. Chất lượng của bảng pairwise không thể tốt hơn chất lượng của danh sách giá trị.

### 2. Bỏ case không chạy được làm mất cặp

**Tình huống minh họa.** Tester sinh bảng pairwise không khai báo ràng buộc, rồi xóa 3 case có "Apple Pay trên Android". Báo cáo ghi "pairwise 100%". Khi kiểm lại, cặp (Android, VIP) và (Android, tiếng Anh) chỉ xuất hiện trong các case đã xóa.

Senior khai báo ràng buộc vào công cụ và sinh lại, rồi chạy bước kiểm "mọi cặp hợp lệ đều có mặt" trước khi báo coverage.

### 3. Thêm tổ hợp từ dữ liệu production

**Tình huống minh họa.** 60% đơn hàng thực tế là Android, ví điện tử, khách thường, giao tiêu chuẩn. Bảng pairwise sinh tự động không có đúng tổ hợp này.

Bảng pairwise phủ cặp, không phủ "tổ hợp quan trọng nhất". Senior seed thêm vài tổ hợp phổ biến nhất trên production và các tổ hợp từng gây lỗi. Chi phí thêm vài case, đổi lại luồng mang lại doanh thu chính chắc chắn được chạy.

### 4. Khi nào nói "không" với pairwise

**Tình huống minh họa.** PO muốn dùng pairwise cho bảng tính phí có quy tắc "VIP + nội thành + đơn trên 500.000 đ thì miễn phí". Pairwise có thể không tạo ra đúng bộ ba đó.

Kết quả phụ thuộc vào tổ hợp cụ thể của ba điều kiện thì đây là decision table, không phải pairwise. Senior dùng pairwise cho tham số môi trường và cấu hình (thiết bị, trình duyệt, ngôn ngữ), nơi giả định "lỗi chủ yếu do một hai tham số" hợp lý hơn.

## Ví dụ: kiểm thử trang thanh toán trên nhiều cấu hình

Bối cảnh giả định: trang thanh toán của Shop A.

### Mô hình

| Tham số | Giá trị |
|---|---|
| Thiết bị | Android, iOS, Web |
| Thanh toán | Thẻ, Ví, COD, Apple Pay |
| Loại khách | Mới, Thường, VIP |
| Giao hàng | Tiêu chuẩn, Nhanh |
| Ngôn ngữ | VI, EN |

Ràng buộc:

- C1: Apple Pay chỉ có trên iOS.
- C2: Giao nhanh không hỗ trợ COD.

Mô hình PICT tương ứng:

```text
Thiet bi:   Android, iOS, Web
Thanh toan: The, Vi, COD, ApplePay
Loai khach: Moi, Thuong, VIP
Giao hang:  TieuChuan, Nhanh
Ngon ngu:   VI, EN

IF [Thanh toan] = "ApplePay" THEN [Thiet bi] = "iOS";
IF [Thanh toan] = "COD" THEN [Giao hang] = "TieuChuan";
```

### Đếm

- Toàn bộ: 144 tổ hợp. Trừ 24 tổ hợp vi phạm C1 và 18 tổ hợp vi phạm C2: còn 102 tổ hợp hợp lệ.
- Cặp hợp lệ cần phủ: 74.
- Cận dưới của pairwise: 4 × 3 = 12 (mọi cặp Thanh toán × Thiết bị và Thanh toán × Loại khách đều phải xuất hiện).

```mermaid
flowchart LR
    A["Toàn bộ: 144 tổ hợp"] -->|"Bỏ 24 vi phạm C1, 18 vi phạm C2"| B["102 tổ hợp hợp lệ"]
    B -->|"Phủ đủ 74 cặp hợp lệ"| C["Pairwise: 12 case"]
    C -->|"Seed tổ hợp phổ biến"| D["13 case"]
```

*Hình: Từ 144 tổ hợp xuống 12 case pairwise cho trang thanh toán, theo số liệu ở phần Đếm và Seed của ví dụ.*

### Bảng pairwise (12 case)

Bảng dưới được sinh bằng thuật toán greedy rồi kiểm lại bằng script: đủ 74/74 cặp hợp lệ, không case nào vi phạm ràng buộc.

| Case | Thiết bị | Thanh toán | Loại khách | Giao hàng | Ngôn ngữ |
|---|---|---|---|---|---|
| 1 | Android | Thẻ | Thường | Nhanh | EN |
| 2 | Android | Ví | Mới | Tiêu chuẩn | VI |
| 3 | Android | COD | VIP | Tiêu chuẩn | EN |
| 4 | iOS | Thẻ | Mới | Nhanh | VI |
| 5 | iOS | Ví | VIP | Nhanh | EN |
| 6 | iOS | COD | Thường | Tiêu chuẩn | VI |
| 7 | iOS | Apple Pay | Mới | Tiêu chuẩn | VI |
| 8 | iOS | Apple Pay | Thường | Tiêu chuẩn | VI |
| 9 | iOS | Apple Pay | VIP | Nhanh | EN |
| 10 | Web | Thẻ | VIP | Tiêu chuẩn | VI |
| 11 | Web | Ví | Thường | Nhanh | EN |
| 12 | Web | COD | Mới | Tiêu chuẩn | EN |

Đạt cận dưới 12 case, giảm từ 102 tổ hợp hợp lệ. Lưu ý: kết quả của công cụ có thể khác bảng này về thứ tự và giá trị cụ thể; chỉ cần đủ cặp và không vi phạm ràng buộc.

### Seed và giới hạn

- **Seed**: thêm case 13 "Android, Ví, Thường, Tiêu chuẩn, VI" vì đó là tổ hợp phổ biến nhất trên production (giả định). Bảng trên không có đúng tổ hợp này.
- **Bộ ba không được phủ**: ví dụ (Web, COD, VIP) không có trong bảng. Nếu có rủi ro riêng (khách VIP trên web chọn COD được miễn phí thu hộ), thêm case hoặc dùng 3-way cho nhóm {Thiết bị, Thanh toán, Loại khách}.
- **Case invalid**: ràng buộc C1 và C2 nên có case riêng kiểm hệ thống chặn đúng (Apple Pay không hiện trên Android; chọn COD thì không chọn được giao nhanh), mỗi case một vi phạm.

## Lỗi hay gặp

- **Dùng pairwise thay cho phân tích từng tham số.** Giá trị chọn kém thì bảng pairwise cũng kém.
- **Không khai báo ràng buộc.** Sinh case không chạy được, xóa đi thì mất cặp.
- **Báo "pairwise 100%" mà không kiểm.** Phải kiểm đủ cặp hợp lệ, nhất là sau khi sửa tay bảng.
- **Dùng pairwise cho business rule.** Kết quả phụ thuộc tổ hợp cụ thể cần decision table.
- **Trộn nhiều giá trị invalid trong một case.** Input masking, giống defect masking (mục 4.2.4; tài liệu PICT, phần Negative Testing).
- **Không có expected result riêng cho từng case.** Pairwise chỉ chọn input, oracle vẫn phải xác định.
- **Coi pairwise là đủ cho mọi rủi ro.** Lỗi do ba tham số trở lên vẫn xảy ra (theo dữ liệu NIST, tới 6 biến).

## Câu hỏi tự kiểm

1. Mô hình có 6 tham số, mỗi tham số 3 giá trị, không ràng buộc. Toàn bộ là bao nhiêu tổ hợp? Cận dưới của pairwise là bao nhiêu?

<details><summary>Đáp án gợi ý</summary>

Toàn bộ: 3^6 = 729. Cận dưới pairwise: 3 × 3 = 9, vì mọi cặp giá trị của hai tham số bất kỳ phải xuất hiện. Cận dưới không phải lúc nào cũng đạt được: 9 case chỉ đủ cho tối đa 4 tham số 3 mức; với 6 tham số, bảng thực tế sẽ nhiều hơn 9 một ít, tùy công cụ.

Ý chính: số case pairwise tăng chậm theo số tham số, chủ yếu phụ thuộc hai tham số nhiều giá trị nhất. Đó là lý do pairwise hiệu quả với nhiều tham số cấu hình.

</details>

2. Đồng nghiệp sinh bảng pairwise rồi xóa 4 case "không chạy được" và báo coverage 100%. Bạn kiểm thế nào?

<details><summary>Đáp án gợi ý</summary>

Liệt kê các cặp hợp lệ, kiểm từng cặp có trong bảng còn lại không. Thường sẽ thiếu những cặp chỉ xuất hiện trong case đã xóa.

Cách sửa đúng: khai báo ràng buộc vào công cụ (ví dụ IF/THEN trong PICT) và sinh lại, để công cụ tự đặt các cặp hợp lệ vào case khả thi. Sau đó chạy bước kiểm tự động trước khi báo coverage. Báo cáo coverage không có bước kiểm là thông tin sai cho người ra quyết định.

</details>

3. PO muốn dùng pairwise cho quy tắc phí: "VIP và nội thành và đơn trên 500.000 đ thì miễn phí; các trường hợp khác tính phí". Bạn đồng ý không?

<details><summary>Đáp án gợi ý</summary>

Không. Kết quả phụ thuộc đúng một bộ ba điều kiện; pairwise không bảo đảm tạo ra bộ ba đó, nên có thể không có case nào cho kết quả "miễn phí".

Dùng decision table (mục 4.2.3): với ba điều kiện Boolean có 8 cột, gộp lại có thể còn 4 (một cột miễn phí, ba cột "một điều kiện F thì tính phí"). Kết hợp BVA cho điều kiện 500.000 đ. Pairwise để dành cho tham số môi trường như thiết bị, trình duyệt.

</details>

4. Production cho thấy 60% đơn hàng là một tổ hợp cụ thể, nhưng bảng pairwise không có tổ hợp đó. Có cần thêm không?

<details><summary>Đáp án gợi ý</summary>

Nên thêm (seeding). Pairwise phủ cặp, không phủ tổ hợp quan trọng nhất về kinh doanh. Tổ hợp chiếm 60% doanh thu mà lỗi thì impact rất lớn, nên phải chắc chắn được chạy trong mỗi vòng regression.

Seed cả tổ hợp từng gây lỗi trên production. PICT hỗ trợ file seeding (tùy chọn `/e`). Chi phí: vài case thêm. Đây là cách đưa thông tin rủi ro (mục 5.2.3) vào một kỹ thuật vốn không biết gì về rủi ro.

</details>

5. Sau một sự cố, phân tích cho thấy lỗi chỉ xảy ra khi iOS, Apple Pay và khách VIP đi cùng nhau. Bộ test pairwise đã chạy nhưng không bắt được. Bạn điều chỉnh mô hình thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là lỗi 3-way; pairwise không bảo đảm phủ bộ ba (dữ liệu NIST nêu lỗi có thể do tới 6 biến tương tác).

Điều chỉnh:
- Thêm tổ hợp gây lỗi làm seed cho regression.
- Đánh giá nhóm tham số {Thiết bị, Thanh toán, Loại khách} có tương tác mạnh không (logic khuyến mãi phụ thuộc phương thức thanh toán và hạng khách). Nếu có, dùng mixed strength: 3-way cho nhóm đó, pairwise cho phần còn lại (sub-model trong PICT).
- Xem lại có business rule ẩn nào nên được mô hình bằng decision table thay vì pairwise không.

</details>

6. Mô hình có tham số "Mã giảm giá" với 2 giá trị hợp lệ và 2 giá trị invalid (hết hạn, không tồn tại), và tham số "Số lượng" có 1 giá trị invalid (0). Bạn đưa giá trị invalid vào bảng pairwise thế nào?

<details><summary>Đáp án gợi ý</summary>

Đánh dấu giá trị invalid (PICT dùng tiền tố `~`) để công cụ không đặt hai giá trị invalid vào cùng một case. Lý do: hệ thống thường dừng ở lỗi đầu tiên, giá trị invalid thứ hai bị che (input masking theo tài liệu PICT; cùng ý defect masking ở mục 4.2.4).

Kết quả mong muốn: pairwise đầy đủ trên giá trị hợp lệ, cộng mỗi giá trị invalid xuất hiện trong ít nhất một case với các tham số còn lại hợp lệ. Mỗi case invalid cần expected riêng: thông báo lỗi nào, trạng thái giỏ hàng giữ nguyên.

</details>

7. Tester đề xuất 3-way cho toàn bộ mô hình 10 tham số "cho chắc". Bạn đánh giá đề xuất này thế nào?

<details><summary>Đáp án gợi ý</summary>

3-way cho 10 tham số có thể tăng số case gấp nhiều lần so với pairwise, kéo theo chi phí chạy và bảo trì, nhất là khi mỗi case là một lần cài cấu hình thiết bị thật.

Đề xuất cân bằng: pairwise toàn mô hình, 3-way chỉ cho nhóm tham số có bằng chứng tương tác (logic nghiệp vụ dùng chung, lịch sử lỗi), seed tổ hợp phổ biến và tổ hợp từng lỗi. Mức t nên dựa trên rủi ro và dữ liệu, không dựa trên cảm giác "cho chắc".

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.1 (Each Choice coverage), 4.2.3, 4.2.4 (defect masking), 5.2.3: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- NIST CSRC, *Combinatorial Methods for Trust and Assurance* (Automated Combinatorial Testing for Software): phần lớn lỗi do một hoặc hai tham số; lỗi được khảo sát do tương tác của 1 đến 6 biến: https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software
- Microsoft, PICT (Pairwise Independent Combinatorial Tool): https://github.com/microsoft/pict
- Microsoft, tài liệu PICT (ràng buộc IF/THEN, sub-model, seeding, Negative Testing và input masking): https://github.com/microsoft/pict/blob/main/doc/pict.md
- Nhận định (không có trong syllabus CTFL): toàn bộ khái niệm pairwise, mixed strength, seeding, các tình huống pairwise không đủ; bảng pairwise trong ví dụ được sinh và kiểm bằng script riêng.
