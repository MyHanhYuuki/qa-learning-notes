# Bài 04: Bảy nguyên tắc kiểm thử

Bài này trình bày bảy nguyên tắc kiểm thử trong syllabus ISTQB CTFL v4.0, rồi chuyển sang cách dùng chúng trên dự án thật: làm lập luận khi thương lượng phạm vi và thời gian, đọc dữ liệu defect, và nhận ra khi hai nguyên tắc kéo về hai hướng.

- **Cấp độ**: trung bình
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 25 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

ISTQB CTFL v4.0, mục 1.3 mô tả bảy nguyên tắc như hướng dẫn chung cho mọi hoạt động test. Tên tiếng Anh giữ nguyên văn syllabus; phần tiếng Việt là bản dịch của tác giả.

| # | Tên gốc (syllabus) | Ý chính |
|---|---|---|
| 1 | Testing shows the presence, not the absence of defects | Test giảm xác suất defect còn sót, nhưng không tìm thấy defect không chứng minh test object đúng |
| 2 | Exhaustive testing is impossible | Test mọi thứ không khả thi, trừ trường hợp tầm thường; dùng test technique, test case prioritization, risk-based testing |
| 3 | Early testing saves time and money | Defect loại bỏ sớm không sinh defect tiếp theo ở work product dẫn xuất; bắt đầu cả static và dynamic testing càng sớm càng tốt |
| 4 | Defects cluster together | Một số ít component chứa phần lớn defect hoặc gây phần lớn failure (nguyên lý Pareto); cụm dự đoán và quan sát được là đầu vào cho risk-based testing |
| 5 | Tests wear out | Lặp lại cùng bộ test thì càng kém hiệu quả tìm defect mới; cần sửa test, test data, viết test mới. Lặp lại vẫn có lợi trong automated regression testing |
| 6 | Testing is context dependent | Không có cách tiếp cận áp dụng chung cho mọi nơi |
| 7 | Absence-of-defects fallacy | Verification kỹ và sửa hết defect vẫn có thể ra hệ thống không đáp ứng nhu cầu người dùng hay mục tiêu kinh doanh; cần validation |

Nguồn bảng: ISTQB CTFL v4.0, mục 1.3. Syllabus dẫn nguồn gốc: Buxton 1970 (1), Manna 1978 (2), Boehm 1981 (3 và 7), Enders 1975 (4), Beizer 1990 (5), Kaner 2011 (6).

```mermaid
mindmap
  root((Bảy nguyên tắc))
    1. Test cho thấy có defect
      Không chứng minh hết lỗi
    2. Không test hết được
      Kỹ thuật, ưu tiên, rủi ro
    3. Test sớm tiết kiệm
      Static và dynamic từ sớm
    4. Defect tập trung thành cụm
      Đầu vào risk based testing
    5. Test bị mòn
      Sửa test, data, viết mới
    6. Phụ thuộc ngữ cảnh
      Không có cách chung
    7. Ngộ nhận không còn defect
      Cần validation
```

*Hình: Bảy nguyên tắc và hệ quả thực hành chính của từng nguyên tắc, tóm tắt bảng trên (CTFL v4.0, mục 1.3).*

### Nguyên tắc nối với các bài khác

| Nguyên tắc | Liên hệ |
|---|---|
| 1, 7 | Verification và validation: [Bài 01](01-qa-qc-testing.md) |
| 2, 4 | Risk-based testing và ưu tiên test: [Bài 06](06-test-plan-strategy-tieu-chi.md) |
| 3 | Shift left, thực hành tốt trong SDLC: [Bài 02](02-sdlc-stlc-mo-hinh.md) |
| 5 | Regression testing: [Bài 03](03-cap-do-va-loai-kiem-thu.md) |
| 6 | Yếu tố ngữ cảnh của test process (mục 1.4.2): bên liên quan, đội, lĩnh vực, kỹ thuật, ràng buộc dự án |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

Trên dự án, người ta ít khi hỏi "nguyên tắc số mấy". Nguyên tắc có giá trị khi chúng giúp trả lời những câu như "test hết chưa?", "sao cần thêm hai ngày?", "regression xanh mà sao vẫn lỗi?". Bảng dưới gom các câu hỏi thường gặp và cách senior dùng nguyên tắc làm lập luận, kèm dữ liệu đi theo.

| Câu hỏi trên dự án | Nguyên tắc | Câu trả lời của senior, kèm dữ liệu |
|---|---|---|
| "Test hết chưa? Bảo đảm không còn lỗi chứ?" | 1, 2 | "Đã phủ các rủi ro A, B, C ở mức sâu, D ở mức smoke; còn 3 defect mức trung bình mở; phần chưa test là E." |
| "Sao không test thêm tổ hợp X?" | 2 | "Tổ hợp X thuộc vùng rủi ro thấp, dùng pairwise đã phủ; thêm X tốn 1 ngày cho ít thông tin mới." |
| "Review yêu cầu làm gì, có code đâu mà test?" | 3 | Số defect từ yêu cầu ở các sprint trước và công sửa chúng |
| "Sao lại dồn test vào module thanh toán?" | 4 | Phân bố defect theo module trong 3 release gần nhất |
| "Regression xanh 10 sprint, sao khách vẫn báo lỗi?" | 5 | Danh sách test chưa đổi dữ liệu từ lâu; tính năng mới chưa có test |
| "Dự án trước làm thế này, sao không áp dụng y hệt?" | 6 | So sánh rủi ro, quy định, người dùng giữa hai dự án |
| "Không còn bug mở, sao chưa coi là thành công?" | 7 | Tỉ lệ dùng tính năng, ticket hỗ trợ, phản hồi người dùng |

### 1. Cụm defect có thể là ảo giác của nơi được test nhiều

**Tình huống minh họa.** Thống kê cho thấy 70% defect nằm ở module giỏ hàng. Đội định dồn thêm test vào đó và giảm test module báo cáo, nơi "gần như không có lỗi".

Nguyên tắc 4 nói cụm defect là đầu vào cho risk-based testing (mục 1.3). Senior kiểm thêm một câu: module báo cáo ít defect vì nó tốt, hay vì nó ít được test?
- Xem số test và mức coverage của từng module.
- Xem nguồn defect (tìm bởi test hay bởi người dùng).
- Xem defect production của module báo cáo.

Nếu báo cáo ít test và có defect lọt ra production, thì "ít lỗi" là do không ai nhìn. Cụm quan sát được phải đọc cùng mức đầu tư test.

### 2. Regression xanh mãi là tín hiệu, không phải tin tốt

**Tình huống minh họa.** Bộ regression 300 test xanh liên tục 6 tháng. Trong cùng thời gian, 9 defect lọt ra production, 7 trong số đó ở tính năng thêm vào sau khi bộ test được viết.

Đây là nguyên tắc 5: test bị mòn (mục 1.3). Senior không bỏ bộ regression, vì lặp lại vẫn có lợi cho việc chặn regression. Senior bổ sung:
- So sánh danh sách tính năng với danh sách test để tìm vùng chưa phủ.
- Thay đổi test data định kỳ, thêm dữ liệu biên và dữ liệu thật đã ẩn danh.
- Mỗi defect lọt ra production thành một test mới.
- Xen exploratory session để tìm loại defect mới.

Tín hiệu: số defect bộ regression bắt được mỗi quý so với số defect lọt ra production.

### 3. Khi hai nguyên tắc kéo về hai hướng

- **Nguyên tắc 4 và 2**: dồn test vào cụm defect, nhưng không có nghĩa bỏ phần còn lại. Senior giữ lớp phủ tối thiểu (smoke, exploratory ngắn) cho vùng rủi ro thấp.
- **Nguyên tắc 5 và nhu cầu ổn định**: bộ regression cần ổn định để làm cổng chặn, nhưng phải đổi mới để tìm defect mới. Senior tách hai mục đích: bộ regression ổn định để chặn, phần test thăm dò và test mới để tìm.
- **Nguyên tắc 3 và áp lực tiến độ**: test sớm tốn công ở đầu, lợi ích đến sau (mục 2.1.5). Khi buộc phải chọn, senior ưu tiên test sớm cho vùng có impact cao.

### 4. Ngữ cảnh quyết định mức độ, không chỉ danh sách việc

**Tình huống minh họa.** Một công ty có hai sản phẩm: app ví điện tử và trang tin khuyến mãi. Quản lý muốn dùng chung một quy trình test "cho thống nhất".

Nguyên tắc 6 (mục 1.3) và các yếu tố ngữ cảnh (mục 1.4.2) cho thấy dùng chung khung quy trình được, nhưng mức độ phải khác:
- **Ví điện tử** cần test bảo mật, test tuân thủ, mức độc lập cao, regression rộng.
- **Trang tin** cần test tương thích trình duyệt, tốc độ tải trang, kiểm nội dung.

Senior đề xuất một test strategy chung với các tham số theo mức rủi ro của từng sản phẩm.

## Ví dụ thực tế

Bối cảnh giả định: sàn thương mại điện tử "Chợ Phố", nhóm test 3 người, chuẩn bị đợt khuyến mãi cuối năm.

| # | Tình huống | Áp dụng nguyên tắc |
|---|---|---|
| 1 | Quản lý hỏi: "Test hết chưa, bảo đảm không còn lỗi chứ?" | Báo cáo theo rủi ro đã phủ và defect còn mở, không cam kết "không còn lỗi" |
| 2 | Bộ lọc sản phẩm có 8 tiêu chí, mỗi tiêu chí 5–20 giá trị | Dùng pairwise và phân vùng tương đương, ưu tiên tổ hợp khách dùng nhiều |
| 3 | Yêu cầu "giảm 50% cho đơn đầu tiên" chưa nói đơn bị hủy có tính không | Hỏi lại ngay ở buổi review yêu cầu |
| 4 | 3 đợt trước: 60% defect ở module mã giảm giá và phí ship | Dồn nhiều test hơn vào hai module, kể cả exploratory |
| 5 | Regression 200 test xanh 10 sprint nhưng khách vẫn báo lỗi mã giảm giá | Rà lại test data, thêm test cho loại mã mới |
| 6 | Cùng công ty có app ngân hàng liên kết | App ngân hàng cần test bảo mật và tuân thủ kỹ hơn nhiều |
| 7 | Tính năng "mua chung" qua hết test nhưng ít người dùng vì luồng rủ bạn phức tạp | Cần validation sớm với người dùng thật |

## Lỗi hay gặp / hiểu nhầm

- **"Không tìm thấy bug nghĩa là phần mềm tốt."** Trái nguyên tắc 1 và 7.
- **"Test càng nhiều tổ hợp càng tốt."** Nguyên tắc 2 yêu cầu chọn lọc bằng kỹ thuật và rủi ro.
- **"Early testing nghĩa là chạy test sớm."** Gồm cả static testing.
- **"Defect tập trung thì chỉ test module nhiều lỗi."** Cụm defect là đầu vào cho risk-based testing; vùng ít lỗi có thể chỉ là vùng ít được test (nhận định).
- **"Test bị mòn thì bỏ regression."** Lặp lại vẫn có lợi cho automated regression; việc cần làm là bổ sung và sửa test.
- **Đọc nguyên tắc như câu thuộc lòng.** Nguyên tắc có giá trị khi đi kèm dữ liệu của chính dự án (nhận định).

## Câu hỏi tự kiểm

1. Giám đốc sản phẩm hỏi trước buổi go/no-go: "Một câu thôi, test hết chưa, có còn lỗi không?" Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Không trả lời "hết rồi" hay "không còn lỗi", vì testing không chứng minh không có defect và test toàn bộ là bất khả (nguyên tắc 1, 2, mục 1.3). Cũng không lý thuyết dài.

Trả lời ngắn theo cấu trúc: đã phủ gì, ở mức nào; còn gì mở; chưa phủ gì; khuyến nghị. Ví dụ: "Các luồng thanh toán và đăng nhập đã test sâu, đạt hết. Còn 2 defect mức trung bình có cách làm tạm. Phần xuất báo cáo chỉ smoke. Khuyến nghị go, theo dõi lỗi thanh toán trong 24 giờ đầu."

Senior trả lời câu hỏi kinh doanh bằng ngôn ngữ rủi ro, không bằng tên nguyên tắc.

</details>

2. Thống kê cho thấy 70% defect ở module giỏ hàng, đội định giảm test module báo cáo vì "gần như không có lỗi". Phân tích trước khi đồng ý.

<details><summary>Đáp án gợi ý</summary>

Nguyên tắc 4 ủng hộ dồn test vào cụm (mục 1.3), nhưng cần loại trừ khả năng module báo cáo ít defect chỉ vì ít được test. Kiểm tra:
- Số test và coverage của từng module.
- Defect đến từ test nội bộ hay từ người dùng.
- Defect production của module báo cáo.
- Độ phức tạp và mức thay đổi gần đây.

Nếu module báo cáo ít test mà có lỗi lọt ra ngoài, kết luận ngược lại. Ngay cả khi đúng là ít lỗi, vẫn giữ lớp phủ tối thiểu (nguyên tắc 2: tập trung, không bỏ hẳn).

</details>

3. Bộ regression 300 test xanh 6 tháng, nhưng 9 defect lọt production, 7 ở tính năng mới. Nguyên nhân là gì và bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Nguyên tắc 5, test bị mòn (mục 1.3): bộ test không còn theo kịp sản phẩm.
- Tính năng mới không được thêm test.
- Test data không đổi.
- Bộ test chỉ kiểm những đường đã ổn định.

Hành động:
- Đối chiếu tính năng với test để tìm khoảng trống (traceability, mục 1.4.4).
- Mỗi defect lọt thành một test mới.
- Thay đổi test data định kỳ.
- Thêm exploratory session cho tính năng mới.
- Đưa "tính năng mới có test regression" vào DoD.

Không bỏ bộ regression cũ vì nó vẫn chặn regression. Tín hiệu theo dõi: defect bộ regression bắt được so với defect lọt.

</details>

4. PO hỏi: "Review yêu cầu tốn 2 giờ mỗi sprint của cả đội, có đáng không?" Bạn chứng minh thế nào?

<details><summary>Đáp án gợi ý</summary>

Nguyên tắc 3 (mục 1.3) là lập luận, dữ liệu là bằng chứng:
- Số defect tìm thấy ở review trong vài sprint.
- Ước tính công sửa nếu những defect đó bị phát hiện ở system test hoặc production (code, test lại, có thể đổi thiết kế).
- So với 2 giờ của đội.

Nếu dữ liệu cho thấy review ít tìm được gì, đó cũng là thông tin hữu ích: có thể rút gọn, chỉ review story rủi ro cao, hoặc đổi cách review. Senior bảo vệ mục tiêu (tìm defect sớm), không bảo vệ hình thức họp.

</details>

5. Quản lý muốn dùng một quy trình test chung cho app ví điện tử và trang tin khuyến mãi. Đánh đổi nào cần cân nhắc?

<details><summary>Đáp án gợi ý</summary>

Lợi ích của dùng chung: dễ đào tạo, dễ chuyển người, báo cáo thống nhất. Rủi ro: áp mức kỹ của ví điện tử cho trang tin thì lãng phí; áp mức nhẹ của trang tin cho ví thì nguy hiểm (nguyên tắc 6, mục 1.3; ngữ cảnh, mục 1.4.2).

Đề xuất: khung chung (các bước, mẫu báo cáo, công cụ), còn tham số đặt theo rủi ro từng sản phẩm:
- Mức độc lập.
- Test type bắt buộc (bảo mật, tuân thủ cho ví).
- Độ rộng regression.
- Exit criteria.

</details>

6. Một tính năng đạt mọi exit criteria, không còn defect mở, nhưng sau một tháng chỉ 2% người dùng thử. Đội dev nói "phần mình xong rồi". Bạn nhìn nhận thế nào?

<details><summary>Đáp án gợi ý</summary>

Nguyên tắc 7, absence-of-defects fallacy (mục 1.3): verification đạt không bảo đảm hệ thống thành công. Về kỹ thuật thì "phần mình xong" là đúng, nhưng mục tiêu kinh doanh chưa đạt.

Senior đề xuất:
- Tìm nguyên nhân bằng dữ liệu hành vi (người dùng bỏ ở bước nào) và phản hồi người dùng.
- Cho dự án sau, đưa validation sớm hơn: prototype, beta nhóm nhỏ.
- Thêm tiêu chí thành công đo được vào mục tiêu tính năng, không chỉ exit criteria của testing.

Đây là việc của cả đội (mục 1.5.2), không riêng QA.

</details>

7. (Ôn khái niệm) Theo syllabus, thay vì cố test toàn bộ, nên dùng ba công cụ nào để tập trung công sức?

<details><summary>Đáp án gợi ý</summary>

Test technique, test case prioritization, risk-based testing (mục 1.3, nguyên tắc 2).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.3 (Testing Principles), 1.4.2, 1.4.4, 1.5.2, 2.1.5: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
