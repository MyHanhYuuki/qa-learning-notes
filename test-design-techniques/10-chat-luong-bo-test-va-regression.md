# Bài 10: Chất lượng bộ test và bảo trì regression

Bài này bàn về chất lượng của chính bộ test: thế nào là một test case tốt, cách review bộ test của người khác, cách dọn trùng và gắn rủi ro, và cách giữ bộ regression gọn và còn tác dụng qua nhiều release.

- **Cấp độ**: Nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

Các bài trước dạy cách sinh test case. Bài này trả lời câu hỏi sau đó: sau hai năm, bộ test 2.000 case còn bao nhiêu case thực sự có ích, và làm sao biết?

## Khái niệm chính

### Testware cũng là work product

Test case, test charter, test suite là testware, đầu ra của thiết kế và hiện thực hóa test (ISTQB CTFL v4.0, mục 1.4.3). Testware cũng có lỗi như mọi work product khác, và có thể review: syllabus liệt kê test plan, test case, test charter trong số work product kiểm được bằng static testing (mục 3.1.1). Configuration management giúp testware nhất quán và toàn vẹn (mục 1.4.3, 5.4).

### Các điểm syllabus nêu liên quan tới bộ test

| Điểm | Nội dung | Mục |
|---|---|---|
| Tests wear out | Lặp lại cùng các test nhiều lần thì chúng ngày càng kém hiệu quả trong việc tìm defect mới. Cần sửa test và dữ liệu test hiện có, viết test mới. Riêng regression tự động, lặp lại có thể có lợi | 1.3 (nguyên tắc 5) |
| Traceability | Truy vết giữa test basis, testware (test condition, rủi ro, test case), kết quả và defect. Giúp đánh giá coverage, xác định tác động của thay đổi, đánh giá rủi ro còn lại | 1.4.4 |
| Regression tăng dần | Bộ regression chạy nhiều lần và số case thường tăng theo mỗi iteration hoặc release, nên rất hợp tự động hóa. Nên làm impact analysis để biết phạm vi regression | 2.2.3 |
| Ưu tiên | Risk-based, coverage-based, requirements-based; tính đến phụ thuộc và nguồn lực | 5.1.5 |
| Rủi ro của automation | Ước lượng sai công sức bảo trì test script; phụ thuộc công cụ quá mức, bỏ qua tư duy phản biện | 6.2 |
| Yếu tố thành công của review | Mục tiêu rõ và exit criteria đo được; review từng phần nhỏ; đủ thời gian chuẩn bị; không dùng review để đánh giá người tham gia | 3.2.5 |

### Tiêu chí một test case tốt

Bảng sau là nhận định, tổng hợp từ thực hành review. Không có chuẩn ISTQB nào đặt đúng danh sách này.

| Tiêu chí | Câu hỏi kiểm | Dấu hiệu vi phạm |
|---|---|---|
| Có mục đích | Case này kiểm test condition nào, rủi ro nào? | Không truy vết được tới yêu cầu, AC hay rủi ro nào |
| Kỳ vọng kiểm được | Người khác chạy có kết luận pass hay fail giống mình không? | "Hệ thống hoạt động bình thường", "hiển thị đúng" |
| Tái hiện được | Có đủ tiền điều kiện, dữ liệu, môi trường không? | "Dùng tài khoản test", không nói tài khoản nào, trạng thái gì |
| Một ý chính | Case fail thì biết ngay vấn đề ở đâu? | 25 bước, kiểm 6 thứ, fail ở bước 19 |
| Độc lập | Chạy riêng được, không cần case khác chạy trước? | "Tiếp tục từ TC-041" |
| Không trùng | Có case khác kiểm cùng partition, cùng biên, cùng level chưa? | 8 case đăng nhập thành công khác nhau mỗi tên tài khoản |
| Đúng level | Kiểm ở level rẻ nhất mà vẫn đủ ý nghĩa? | Kiểm 40 tổ hợp phí qua UI trong khi API kiểm được |
| Dễ bảo trì | Đổi giao diện nhỏ có làm sửa hàng loạt case không? | Bước ghi "bấm nút xanh thứ ba bên trái" |
| Còn đúng | Kỳ vọng còn khớp hành vi hiện tại đã được chấp nhận? | Case fail ba release liền, ai cũng "biết rồi, bỏ qua" |

### Các chỉ số sức khỏe của bộ regression

Chỉ số dưới đây là nhận định; cách đo cụ thể phụ thuộc công cụ quản lý test của đội.

| Chỉ số | Ý nghĩa | Cảnh báo khi |
|---|---|---|
| Tỉ lệ case có truy vết tới rủi ro hoặc yêu cầu | Bao nhiêu case biết vì sao mình tồn tại | Dưới khoảng một nửa |
| Case chưa tìm ra defect nào trong N release | Nhóm cần xem lại (không phải để xóa ngay) | Chiếm phần lớn bộ và vùng đó vẫn có defect lọt ra production |
| Defect lọt ra production ở vùng đã có regression | Bộ test có phủ đúng chỗ không | Lặp lại ở cùng vùng |
| Thời gian chạy toàn bộ | Có vừa cửa sổ regression không | Vượt cửa sổ, đội bắt đầu chạy ngẫu nhiên một phần |
| Case fail không do defect (dữ liệu, môi trường, kỳ vọng cũ) | Độ tin cậy của kết quả | Đội bỏ qua kết quả đỏ |
| Công bảo trì mỗi release | Chi phí giữ bộ test | Tăng nhanh hơn số tính năng mới |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Bộ regression chỉ tăng, không bao giờ giảm

**Tình huống minh họa.** App ngân hàng số có bộ regression thủ công 2.400 case sau 3 năm. Mỗi sprint thêm 30–50 case, không bỏ case nào. Regression đầy đủ cần 9 ngày-người; cửa sổ thực tế là 3 ngày. Đội chạy "phần quan trọng" theo cảm giác của người trực. Một lỗi ở luồng chuyển tiền định kỳ lọt ra, dù có 14 case cho luồng đó, vì không ai chọn chúng tuần đó.

Bộ test lớn hơn không có nghĩa là an toàn hơn, nếu không chạy được trong thời gian có. Syllabus nói số case regression thường tăng theo mỗi release (mục 2.2.3); quản lý sự tăng đó là việc của senior. Nguyên tắc giữ bộ gọn:

- **Mỗi case thêm vào phải có lý do**: rủi ro, yêu cầu, hoặc defect từng lọt.
- **Mỗi release có giờ dọn**: gộp, chuyển xuống level thấp hơn, lưu trữ.
- **Bộ chia tầng**: tầng chạy mọi build, tầng chạy mỗi release, tầng chạy khi vùng đó thay đổi (xem bảng tầng ở [Bài 08](08-chon-ky-thuat-va-uu-tien.md)).

### 2. Dọn case: lưu trữ, không xóa vội

Case "chưa tìm ra bug trong 10 release" không nhất thiết vô dụng. Nó có thể đang canh một vùng ổn định vì có nó, hoặc canh một vùng rủi ro cao hiếm khi đổi. Tests wear out (mục 1.3) nói lặp lại cùng test sẽ kém dần trong việc tìm defect *mới*, không nói test đó vô giá trị.

Quy trình dọn gợi ý:

| Bước | Câu hỏi | Quyết định |
|---|---|---|
| 1. Truy vết | Case này gắn rủi ro hay yêu cầu nào? Yêu cầu còn tồn tại không? | Yêu cầu đã bỏ: lưu trữ |
| 2. Trùng | Có case khác kiểm cùng partition, cùng biên, cùng level? | Gộp, giữ case rõ nhất |
| 3. Level | Kiểm ở API hay component được không? | Đề xuất chuyển xuống, bỏ bản UI khi bản dưới đã chạy |
| 4. Rủi ro | Impact nếu vùng này hỏng? | Cao: giữ dù chưa từng fail. Thấp và ổn định: chuyển tầng chạy khi thay đổi |
| 5. Hiệu quả | Case có còn kiểm thứ đáng kiểm không, hay nên đổi dữ liệu, biến thể? | Sửa, đổi dữ liệu (đối phó tests wear out, mục 1.3) |

```mermaid
flowchart TD
    A["Case regression cần xem lại"] --> B{"1. Yêu cầu còn tồn tại?"}
    B -- "Không" --> X["Lưu trữ, ghi lý do và ngày"]
    B -- "Có" --> C{"2. Trùng case khác?"}
    C -- "Có" --> G["Gộp, giữ case rõ nhất"]
    C -- "Không" --> D{"3. Kiểm được ở API, component?"}
    D -- "Có" --> L["Đề xuất chuyển xuống level thấp"]
    D -- "Không" --> E{"4. Impact nếu hỏng?"}
    E -- "Cao" --> K["Giữ dù chưa từng fail"]
    E -- "Thấp, vùng ổn định" --> T["Chuyển tầng chạy khi thay đổi"]
    K --> F{"5. Còn kiểm thứ đáng kiểm?"}
    F -- "Không" --> S["Sửa, đổi dữ liệu"]
```

*Hình: Năm bước dọn case vẽ thành cây quyết định, theo bảng trên.*

Lưu trữ thay vì xóa: đặt trạng thái "lưu trữ" kèm lý do và ngày. Khi vùng đó có thay đổi lớn, xem lại kho lưu trữ.

### 3. Review bộ test của người khác

**Tình huống minh họa.** Tester mới viết 60 case cho tính năng đổi mật khẩu. Senior được nhờ review trong 1 giờ.

Đọc lần lượt 60 case trong 1 giờ thì chỉ kịp sửa câu chữ. Review có mục tiêu và đọc từng phần (mục 3.2.5) hiệu quả hơn:

1. **Đọc test basis trước** (story, AC, rủi ro), tự liệt kê nhanh test condition mình mong đợi. Mất 10 phút.
2. **So danh sách với bộ case**: thiếu condition nào (lỗ hổng coverage), condition nào có quá nhiều case (trùng). Đây là phần giá trị nhất.
3. **Lấy mẫu 8–10 case** để soát tiêu chí: kỳ vọng kiểm được, dữ liệu, độc lập.
4. **Phản hồi theo mức độ**: thiếu coverage rủi ro cao trước, trùng và level sau, câu chữ cuối.

Review là để cải thiện work product, không phải để chấm người viết (mục 3.2.5). Phản hồi viết theo case và lý do ("thiếu biên 8 ký tự vì AC ghi tối thiểu 8"), không viết chung chung ("case còn sơ sài").

### 4. Case cũ "fail biết rồi"

**Tình huống minh họa.** 37 case trong bộ regression fail liên tục 3 release. Mỗi lần, đội ghi "đã biết, do thay đổi giao diện". Release thứ tư, một case trong số đó fail vì defect thật, và không ai nhìn.

Case fail không do defect còn nguy hiểm hơn không có case: nó dạy đội bỏ qua màu đỏ (nhận định). Quy tắc: case fail không do defect phải được sửa hoặc lưu trữ trong cùng release. Không có trạng thái "fail, bỏ qua" kéo dài. Ý này giống cách xử lý test flaky trong automation ([test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md)).

### 5. Chuyển regression xuống level thấp hơn

Một bộ regression UI to thường là dấu hiệu nhiều quy tắc đang được kiểm ở level đắt nhất (nhận định; xem test pyramid, mục 5.1.6, và [test-automation Bài 02](../test-automation/02-kim-tu-thap-va-goc-phan-tu.md)). Senior không tự chuyển được: cần developer viết test component hoặc API. Cách làm thực tế: lập danh sách quy tắc đang kiểm qua UI có thể kiểm ở API, ước lượng thời gian tiết kiệm mỗi release, đưa vào backlog như một hạng mục kỹ thuật. Sau khi bản ở level thấp chạy ổn định trong CI vài release, mới bỏ bản UI, giữ một case UI đại diện cho luồng.

### 6. Đừng biến "số test case" thành mục tiêu

Khi số lượng case trở thành chỉ tiêu, người viết sẽ tách một case thành năm (nhận định; xem metric thay đổi hành vi ở [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md)). Thứ cần báo cáo là coverage của rủi ro và yêu cầu (mục 1.4.4), không phải số case.

## Ví dụ: dọn bộ regression "Chuyển tiền" trước release lớn

Bối cảnh giả định: phân hệ Chuyển tiền của app ngân hàng số có 312 case regression thủ công, chạy hết mất 4,5 ngày-người. Cửa sổ regression của release là 2 ngày, với 2 tester. Mục tiêu: một bộ chạy được trong cửa sổ, có lý do cho từng quyết định.

### Bước 1: phân loại hiện trạng

| Nhóm | Số case | Phát hiện |
|---|---|---|
| Truy vết được tới rủi ro hoặc yêu cầu còn hiệu lực | 188 | |
| Gắn với yêu cầu đã bỏ (chuyển tiền qua số thẻ, tắt từ năm trước) | 21 | Lưu trữ |
| Trùng partition: cùng "chuyển trong hạn mức, cùng ngân hàng", chỉ khác số tiền trong cùng vùng | 46 | Gộp còn 6 |
| Kiểm quy tắc phí và hạn mức qua UI, API đã có test tự động tương ứng trong CI | 38 | Bỏ bản UI, giữ 4 case UI đại diện |
| Fail không do defect 2 release liền (kỳ vọng giao diện cũ) | 19 | Sửa 11 case còn ý nghĩa, lưu trữ 8 |

Tổng sau bước 1: 188 + 6 + 4 + 11 = 209 case.

### Bước 2: gắn rủi ro và chia tầng

| Rủi ro (rút gọn) | Mức | Số case | Tầng |
|---|---|---|---|
| Trừ tiền nhưng người nhận không nhận được | Cao | 34 | R1: mọi release |
| Vượt hạn mức ngày không bị chặn | Cao | 18 | R1 |
| Chuyển trùng do bấm lại hoặc retry | Cao | 9 | R1 |
| OTP và xác thực khi chuyển | Cao | 22 | R1 |
| Chuyển liên ngân hàng khi hệ thống đối tác lỗi | Trung bình | 27 | R2: release có thay đổi tích hợp |
| Chuyển định kỳ | Trung bình | 24 | R2 |
| Danh bạ người nhận, mẫu chuyển | Thấp | 41 | R3: khi vùng đó thay đổi |
| Hiển thị lịch sử, biên lai | Thấp | 34 | R3 |

Tốc độ suy ra từ hiện trạng: 312 case trong 4,5 ngày-người, khoảng 69 case mỗi ngày-người. Cả bộ 209 case cần khoảng 3 ngày-người. R1 có 83 case, khoảng 1,2 ngày-người. Release này có thay đổi tích hợp liên ngân hàng, nên chạy R1 cộng phần R2 liên ngân hàng (27 case): 110 case, khoảng 1,6 ngày-người. Phần còn lại của cửa sổ 2 người × 2 ngày (4 ngày-người) dùng cho confirmation testing, case R2 chuyển định kỳ nếu kịp, và hai phiên exploratory có charter quanh thay đổi liên ngân hàng.

### Bước 3: biên bản review mẫu (trích)

| Case | Vấn đề | Mức | Đề xuất |
|---|---|---|---|
| CT-017 | Kỳ vọng "chuyển thành công" không nói kiểm số dư hai bên | Cao | Thêm: số dư người gửi giảm đúng số tiền + phí; người nhận tăng đúng số tiền |
| CT-044 đến CT-052 | 9 case chuyển 100.000, 200.000, ..., 900.000 cùng vùng hợp lệ | Trung bình | Gộp còn 1 case trong vùng; giữ riêng biên hạn mức |
| CT-090 | Phụ thuộc CT-089 tạo người nhận trước | Trung bình | Thêm tiền điều kiện: người nhận đã có trong danh bạ |
| CT-133 | Bước ghi "bấm nút xanh ở góc phải" | Thấp | Ghi theo nhãn nút |
| (thiếu) | Không có case chuyển khi số dư đúng bằng số tiền + phí | Cao | Thêm case biên (xem [Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md)) |
| (thiếu) | Không có case retry sau timeout | Cao | Thêm case, tham khảo [Bài 09](09-thiet-ke-test-du-lieu-va-dong-thoi.md) |

### Bước 4: quy tắc duy trì từ release sau

| Quy tắc | Cách kiểm |
|---|---|
| Case mới phải có trường "rủi ro" hoặc "yêu cầu" | Review khi nhập vào bộ regression |
| Defect lọt ra production thì thêm ít nhất một case vào R1 hoặc R2, ghi mã defect | Rà trong buổi RCA |
| Case fail không do defect được sửa hoặc lưu trữ trong cùng release | Báo cáo cuối release có dòng "case fail không do defect: 0" |
| Mỗi release dành nửa ngày dọn bộ | Đưa vào kế hoạch test như một task |
| Mỗi quý xem lại case chưa từng tìm defect ở tầng R3 | Đổi dữ liệu hoặc lưu trữ |

## Lỗi hay gặp

- **Đo chất lượng bộ test bằng số case.** Nên đo coverage của rủi ro và yêu cầu (mục 1.4.4).
- **Chỉ thêm, không bỏ.** Bộ phình tới mức không chạy hết được, rồi đội chạy theo cảm giác.
- **Xóa case vì "chưa bao giờ fail".** Có thể đó là case canh vùng rủi ro cao; nên lưu trữ có lý do, không xóa vội.
- **Review bằng cách đọc lần lượt từng case.** Bỏ lỡ câu hỏi lớn nhất: còn thiếu test condition nào.
- **Chấp nhận "fail biết rồi".** Đội quen bỏ qua màu đỏ và bỏ lỡ defect thật.
- **Không bao giờ đổi dữ liệu test.** Tests wear out (mục 1.3): cùng dữ liệu, cùng đường đi sẽ tìm được ít defect mới dần.
- **Giữ cả bản UI và bản API của cùng một quy tắc mãi mãi.** Tốn công chạy và bảo trì gấp đôi.
- **Phản hồi review chung chung hoặc nhắm vào người.** Review nhằm cải thiện work product (mục 3.2.5).

## Câu hỏi tự kiểm

1. Bạn tiếp nhận một dự án có 1.800 case regression, không case nào có truy vết. Release sau 3 tuần, cửa sổ regression 4 ngày. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không đủ thời gian dọn hết 1.800 case trong 3 tuần. Đi từ rủi ro xuống:
1. Workshop ngắn với PO, tech lead: 10–15 rủi ro hàng đầu của sản phẩm.
2. Với mỗi rủi ro cao, tìm case hiện có phủ nó (tìm theo từ khóa, module). Gắn truy vết cho các case này trước.
3. Rủi ro cao chưa có case: viết thêm, hoặc dùng exploratory có charter.
4. Lập tầng R1 từ các case đó, kiểm vừa cửa sổ 4 ngày.

Phần còn lại chạy theo impact analysis của release (mục 2.2.3). Báo cáo rõ phần nào không chạy.

Dọn toàn bộ làm dần qua các release. Đánh đổi: release này chưa có bộ hoàn chỉnh, nhưng phần quan trọng nhất có lý do rõ ràng thay vì chọn ngẫu nhiên.

</details>

2. Đồng nghiệp đề xuất xóa 400 case "chưa tìm ra bug trong 2 năm" để giảm thời gian regression. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Đồng ý là cần giảm, không đồng ý tiêu chí duy nhất là "chưa tìm ra bug". Với từng nhóm, hỏi thêm:
- **Gắn rủi ro gì?** Rủi ro cao như tiền, bảo mật, pháp lý thì giữ dù chưa từng fail.
- **Có trùng không?** Gộp.
- **Kiểm được ở level thấp hơn không?** Chuyển.
- **Vùng đó có thay đổi gần đây không?** Ổn định và rủi ro thấp thì chuyển sang tầng "chạy khi thay đổi".

Lưu trữ kèm lý do thay vì xóa. Tests wear out (mục 1.3) là lý do để sửa dữ liệu hoặc biến thể, không phải bằng chứng case vô giá trị.

Kết quả có thể vẫn giảm được 300–400 case khỏi lần chạy thường xuyên, nhưng có lý do bảo vệ được khi có sự cố.

</details>

3. Bạn được nhờ review 80 case của một tester mới trong 90 phút. Bạn phân bổ thời gian thế nào và phản hồi ra sao?

<details><summary>Đáp án gợi ý</summary>

- **20 phút**: đọc story, AC, rủi ro; tự liệt kê test condition mong đợi.
- **30 phút**: đối chiếu danh sách đó với bộ case: thiếu gì, trùng gì, có kiểm sai level không.
- **25 phút**: lấy mẫu 10–12 case soát tiêu chí: kỳ vọng kiểm được, dữ liệu, độc lập.
- **15 phút**: viết phản hồi theo mức độ.

Phản hồi gắn với case cụ thể và lý do, sắp từ thiếu coverage rủi ro cao tới câu chữ. Nên có một buổi 15 phút nói trực tiếp, vì người mới học nhiều hơn từ trao đổi.

Review là để cải thiện work product, không phải đánh giá người (mục 3.2.5). Đánh đổi: không soát hết từng case. Nhưng tìm ra một condition rủi ro cao bị thiếu có giá trị hơn sửa 80 lỗi câu chữ.

</details>

4. Trong bộ regression có 25 case fail liên tục 3 release với ghi chú "do giao diện mới, đã biết". Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là nợ của bộ test, và nó làm hỏng độ tin cậy của mọi kết quả: đội quen bỏ qua màu đỏ.

Trong release này:
- Phân loại 25 case: case còn ý nghĩa thì sửa kỳ vọng theo giao diện đã được chấp nhận; case không còn ý nghĩa thì lưu trữ.
- Nếu không đủ thời gian sửa hết, lưu trữ tạm có ghi lý do, và đưa vào kế hoạch release sau. Đó vẫn tốt hơn để chúng đỏ.

Đặt quy tắc: case fail không do defect phải được sửa hoặc lưu trữ trong cùng release. Báo cáo cuối release có dòng đếm số case này.

Phân tích nguyên nhân: vì sao thay đổi giao diện không kéo theo cập nhật case? Thường do không có bước impact analysis cho testware khi story đổi UI (traceability, mục 1.4.4).

</details>

5. PM muốn KPI "mỗi tester viết ít nhất 40 case mỗi sprint". Bạn phân tích hậu quả và đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

**Hậu quả có thể** (nhận định):
- Người viết tách case nhỏ.
- Viết case trùng.
- Viết case cho vùng dễ thay vì vùng rủi ro.
- Bộ regression phình nhanh, chi phí bảo trì tăng.
- Đội ít làm exploratory, vì exploratory không ra "case".

**Đề xuất thay thế**:
- Coverage của AC và rủi ro cao của sprint (mục 1.4.4).
- Defect lọt ra production theo vùng.
- Thời gian chạy regression so với cửa sổ.
- Số case fail không do defect.

Nói với PM bằng mục tiêu PM quan tâm: PM cần biết đội test có phủ đủ không, và số case không trả lời được câu đó.

</details>

6. Bộ regression thủ công 3 ngày, cửa sổ chỉ còn 1 ngày vì release dày hơn. Developer đề xuất "tự động hóa hết". Bạn cân nhắc gì?

<details><summary>Đáp án gợi ý</summary>

Regression rất hợp để tự động hóa (mục 2.2.3). Nhưng tự động hóa một bộ chưa dọn là tự động hóa cả phần trùng và phần lỗi thời. Hơn nữa, syllabus cảnh báo rủi ro ước lượng sai công bảo trì test script (mục 6.2).

Thứ tự đề xuất:
1. **Dọn**: bỏ trùng, lưu trữ case lỗi thời.
2. **Chia tầng** theo rủi ro.
3. **Tự động hóa ở level thấp nhất có thể**: quy tắc nghiệp vụ ở API, giữ ít case UI cho luồng chính.
4. **Phần thủ công còn lại** nên là phần cần đánh giá của con người, cộng exploratory có charter.

Trong khi chờ automation, release vẫn cần chạy được R1 trong 1 ngày. Đánh đổi: dọn tốn vài ngày trước khi thấy lợi ích, nhưng giảm công automation và công bảo trì về sau.

</details>

7. Sau sự cố production ở luồng hoàn tiền, quản lý hỏi: "Vì sao có 60 case hoàn tiền mà vẫn lọt?" Bạn phân tích thế nào?

<details><summary>Đáp án gợi ý</summary>

Không trả lời bằng số case. Phân tích:
- **Truy vết**: lỗi thuộc test condition nào? Có case nào phủ condition đó không?
- **Nếu không có**: lỗ hổng thiết kế. Ví dụ 60 case cùng vùng hoàn toàn phần, không case nào cho hoàn một phần sau khi áp voucher.
- **Nếu có case**: case có được chọn chạy ở release đó không (chọn phạm vi regression)? Có chạy nhưng kỳ vọng sai hoặc dữ liệu không gây ra lỗi không (tests wear out, mục 1.3)? Hay case fail nhưng bị bỏ qua vì "fail biết rồi"?

**Hành động**:
- Thêm case cho condition thiếu vào tầng phù hợp.
- Sửa quy tắc chọn regression nếu vấn đề nằm ở đó.
- Rà 60 case để gộp phần trùng.

Báo cáo nguyên nhân bằng dữ liệu truy vết, kèm thay đổi quy trình, không chỉ "đã thêm case".

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.3, 1.4.3, 1.4.4, 2.2.3, 3.1.1, 3.2.5, 5.1.5, 5.1.6, 5.4, 6.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
