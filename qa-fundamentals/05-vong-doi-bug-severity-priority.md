# Bài 05: Vòng đời defect, severity và priority

Bài này đi qua defect management theo syllabus ISTQB CTFL v4.0: vòng đời defect report, severity và priority, các trường của một defect report. Phần thực chiến bàn những chỗ hay va chạm trên dự án: tranh luận severity và priority với PO, defect "không tái hiện được", defect bị từ chối "đúng thiết kế", defect hoãn tích tụ và việc dùng sai số liệu defect.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Defect management process

ISTQB CTFL v4.0, mục 5.5:

- Anomaly được báo cáo có thể là defect thật hoặc thứ khác, ví dụ false-positive hoặc change request; điều này được làm rõ khi xử lý defect report.
- Tối thiểu cần một **workflow** xử lý từng defect từ lúc phát hiện tới lúc đóng, và **quy tắc phân loại**. Workflow điển hình: ghi nhận, phân tích và phân loại, quyết định phản hồi (sửa hoặc giữ nguyên), đóng.
- Mọi bên liên quan tuân theo process; defect từ static testing được xử lý tương tự.
- Mục tiêu của defect report: đủ thông tin cho người xử lý; theo dõi chất lượng work product; gợi ý cải tiến quy trình phát triển và quy trình test.

### Vòng đời defect

Syllabus không quy định sơ đồ trạng thái. Mục 5.5 chỉ nêu ví dụ trạng thái: open, deferred, duplicate, waiting to be fixed, awaiting confirmation testing, re-opened, closed, rejected. Sơ đồ dưới ghép các trạng thái đó thành workflow minh họa; các mũi tên là nhận định của tác giả.

```mermaid
stateDiagram-v2
    [*] --> Open: tester ghi nhận
    Open --> Rejected: không phải defect
    Open --> Duplicate: trùng report khác
    Open --> Deferred: hoãn sang bản sau
    Open --> WaitingToBeFixed: chấp nhận sửa
    Deferred --> WaitingToBeFixed: đưa lại vào kế hoạch
    WaitingToBeFixed --> AwaitingConfirmationTesting: dev đã sửa
    AwaitingConfirmationTesting --> Closed: confirmation test đạt
    AwaitingConfirmationTesting --> ReOpened: vẫn còn failure
    ReOpened --> WaitingToBeFixed
    Rejected --> Closed
    Duplicate --> Closed
    Closed --> [*]
```

Sau khi sửa cần confirmation testing và regression testing ([Bài 03](03-cap-do-va-loai-kiem-thu.md)); defect chưa xử lý ở test completion được chuyển thành change request hoặc product backlog item (mục 1.4.1).

### Severity và priority

| Trường | Theo syllabus (mục 5.5) | Thường do ai quyết (nhận định) |
|---|---|---|
| Severity | Mức tác động (degree of impact) tới lợi ích các bên liên quan hoặc tới yêu cầu | Tester đề xuất từ tác động quan sát được |
| Priority | Mức ưu tiên sửa (priority to fix) | Product owner hoặc nhóm triage, cân nhắc kinh doanh và lịch phát hành |

Syllabus không quy định thang mức; tổ chức tự chọn.

| | Priority cao | Priority thấp |
|---|---|---|
| **Severity cao** | Nút "Thanh toán" lỗi 500 với mọi thẻ Visa | Xuất báo cáo doanh thu năm bị treo với dữ liệu trên 5 năm: một người dùng, mỗi năm một lần, có cách làm tạm |
| **Severity thấp** | Logo trang chủ sai màu ngay trước chiến dịch quảng cáo | Lỗi chính tả trong trang "Điều khoản" cũ ít người đọc |

Ví dụ minh họa của tác giả cho một sàn thương mại điện tử.

### Defect report gồm những gì

ISTQB CTFL v4.0, mục 5.5: unique identifier; title; ngày, tổ chức, tác giả và vai trò; test object và test environment; context (test case, hoạt động test, giai đoạn SDLC, kỹ thuật, test data); mô tả failure để tái hiện (các bước, log, database dump, ảnh, video); expected và actual results; severity; priority; status; references. Mẫu có trong ISO/IEC/IEEE 29119-3, nơi gọi là incident report.

### Configuration management và khả năng tái hiện

ISTQB CTFL v4.0, mục 5.4: configuration management (CM) định danh, kiểm soát, theo dõi phiên bản của work product (test case, test result, test environment...). Khi có baseline mới, CM giữ bản ghi thay đổi và cho phép quay lại baseline trước để tái hiện kết quả test cũ. Đây là nền tảng để trường "test object và test environment" trong defect report có ý nghĩa.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Tranh luận severity và priority với PO

**Tình huống minh họa.** Tester ghi defect "Hoàn tiền một phần làm sai số điểm thưởng bị trừ", severity cao. PO đổi priority thành thấp và muốn hạ cả severity xuống trung bình "để dashboard release đẹp hơn".

Senior tách hai trường như syllabus (mục 5.5):

- **Priority là quyền của PO**: thứ tự sửa phụ thuộc kinh doanh và lịch phát hành. Tester không tranh priority bằng cảm giác.
- **Severity phản ánh tác động, không thương lượng theo lịch**: hạ severity để số liệu đẹp làm hỏng thông tin cho mọi quyết định sau. Senior giữ severity, nhưng phải có lý do đo được.

Cách tranh luận bằng dữ liệu:

| Câu hỏi | Dữ liệu cần mang tới |
|---|---|
| Bao nhiêu người bị ảnh hưởng? | Số đơn hoàn tiền một phần mỗi tuần từ log hoặc analytics |
| Hậu quả có đảo ngược được không? | Điểm bị trừ sai có tự khôi phục không, bộ phận hỗ trợ sửa tay mất bao lâu |
| Có cách làm tạm không? | Có quy trình chỉnh điểm thủ công không, ai làm |
| Có rủi ro pháp lý, uy tín không? | Khiếu nại liên quan trong tháng |

Nếu PO vẫn chọn priority thấp với đầy đủ thông tin, đó là quyết định hợp lệ. Senior ghi lại lý do và người quyết định vào defect report, đưa vào danh sách rủi ro còn lại của release (mục 5.3.2). Mục tiêu của tester là quyết định có thông tin, không phải thắng tranh luận.

Nhận định: để giảm tranh luận lặp lại, đội nên có định nghĩa severity bằng ví dụ cụ thể của sản phẩm, ví dụ "Cao: mất tiền, mất dữ liệu, chặn luồng chính không có cách làm tạm".

### 2. "Không tái hiện được"

**Tình huống minh họa.** Defect "Ứng dụng văng khi tải ảnh đại diện" bị developer đóng với lý do "cannot reproduce". Tuần sau, người dùng báo lại cùng lỗi.

"Không tái hiện được" thường là thiếu thông tin, không phải không có lỗi. Senior xử lý:

- Bổ sung vào report đúng các trường syllabus yêu cầu: test object và test environment (phiên bản build, thiết bị, hệ điều hành), context, log, ảnh hoặc video (mục 5.5).
- Tìm điều kiện khác biệt: kích thước ảnh, định dạng HEIC, bộ nhớ thiết bị, mạng chậm, tài khoản có dữ liệu cũ.
- Kiểm môi trường: build trên máy developer và trên môi trường test có cùng cấu hình không. CM giúp xác định chính xác phiên bản từng thành phần (mục 5.4).
- Nếu vẫn không tái hiện, không đóng mà chuyển trạng thái chờ thông tin, kèm cách thu thêm dữ liệu (bật log chi tiết, theo dõi crash report).

Tín hiệu senior theo dõi: tỉ lệ defect bị đóng "cannot reproduce" rồi xuất hiện lại. Tỉ lệ cao nghĩa là chất lượng report hoặc độ khớp môi trường có vấn đề.

### 3. Bị từ chối vì "đúng thiết kế"

**Tình huống minh họa.** Tester báo: khi khách đổi địa chỉ giao hàng sau khi đặt, phí ship không tính lại. Developer từ chối: "Đặc tả không nói phải tính lại."

Syllabus nói anomaly có thể là defect hoặc change request (mục 5.5). Cả tester lẫn developer có thể đều đúng: code đúng đặc tả (verification đạt), nhưng hành vi gây thiệt hại cho doanh nghiệp (validation không đạt). Senior không tranh luận "ai đúng", mà:

- Đưa câu hỏi về cho người sở hữu yêu cầu (PO, BA): hành vi mong muốn là gì?
- Nếu là thiếu sót đặc tả: ghi thành defect của test basis hoặc change request, tùy quy ước của đội.
- Ghi lại để review yêu cầu sau có thêm câu hỏi về thay đổi dữ liệu sau khi đặt hàng.

### 4. Defect hoãn tích tụ

**Tình huống minh họa.** Sau 8 release, danh sách deferred có 140 defect. Không ai đọc lại. Một số đã tự hết vì tính năng đổi, một số đã thành lỗi khách hàng gặp hằng ngày.

Senior đề xuất:
- Rà định kỳ danh sách deferred cùng PO, mỗi release một lần.
- Đóng các defect không còn đúng.
- Đánh giá lại severity cho những defect mà ngữ cảnh đã đổi.
- Gom defect cùng vùng thành một backlog item có giá trị kinh doanh.

Ở test completion, defect chưa xử lý phải được chuyển thành change request hoặc backlog item, không bị bỏ quên (mục 1.4.1). Tín hiệu: số deferred theo thời gian, tuổi trung bình của defect hoãn.

### 5. Dùng sai số liệu defect

**Tình huống minh họa.** Quản lý xếp hạng tester theo số bug tìm được và developer theo số bug bị báo. Một tháng sau: tester tách một lỗi thành năm report, developer tranh cãi từng report, đội không còn trao đổi thẳng thắn.

Syllabus xếp số lượng defect vào nhóm metric để theo dõi chất lượng và hiệu quả hoạt động test (mục 5.3.1), không phải để đánh giá cá nhân. Tester vốn thường là người mang tin xấu (mục 1.5.1); gắn số bug với thành tích cá nhân làm quan hệ đối đầu tệ hơn.

Senior đề xuất dùng số liệu defect ở mức sản phẩm và quy trình: defect theo module, theo giai đoạn phát hiện, defect lọt ra production, tỉ lệ re-open, thời gian từ báo tới sửa. Chúng trả lời được "chỗ nào cần cải tiến" mà không tạo động cơ sai (nhận định).

### 6. Triage gọn và có quyết định

Nhận định: buổi triage hiệu quả thường có:

- Người quyết định priority có mặt.
- Mỗi defect mới được xem trong 1–2 phút.
- Report thiếu thông tin trả lại người báo thay vì đoán.
- Kết quả là một trạng thái rõ ràng: sửa ngay, sửa trong sprint, hoãn có lý do, từ chối có lý do.

Defect severity cao không chờ buổi triage định kỳ mà được báo ngay qua kênh đã thống nhất.

## Ví dụ thực tế

Defect report mẫu cho ô "severity cao, priority cao". Bối cảnh, tên miền và dữ liệu đều giả định.

| Trường | Nội dung |
|---|---|
| ID | CP-1042 |
| Title | Thanh toán thẻ Visa trả lỗi 500, đơn không được tạo |
| Ngày, tổ chức, tác giả | 2026-12-20; đội QA Chợ Phố; vai trò: system tester |
| Test object, environment | Web Chợ Phố build 3.8.0-rc2; staging; Chrome 131 trên Windows 11; cổng thanh toán sandbox |
| Context | TC-PAY-015 "Thanh toán thẻ quốc tế", system test release 3.8; phân vùng tương đương theo loại thẻ; thẻ test Visa của sandbox |
| Các bước tái hiện | 1. Đăng nhập tài khoản test `khach.vang01`. 2. Thêm SP-2231 (350.000 đ) vào giỏ. 3. Bấm "Thanh toán", chọn "Thẻ quốc tế". 4. Nhập thẻ Visa test, bấm "Xác nhận" |
| Expected result | Trang "Đặt hàng thành công", đơn có trạng thái "Đã thanh toán" |
| Actual result | Trang hiện "Đã xảy ra lỗi (500)"; không có đơn; sandbox không ghi nhận giao dịch. Lặp lại 5/5 lần. Mastercard test ở cùng bước vẫn thành công |
| Đính kèm | Ảnh lỗi, file HAR của `POST /api/payments`, đoạn log server có mã lỗi |
| Severity | Cao: khách dùng Visa không mua được hàng |
| Priority | Cao: cần sửa trước release 3.8 |
| Status | Open |
| References | TC-PAY-015; US-310 "Thanh toán thẻ quốc tế" |

Điểm tốt: title nêu hiện tượng và hậu quả; có thông tin khoanh vùng (Visa lỗi, Mastercard không, 5/5) mà không đoán nguyên nhân thay developer; expected và actual tách riêng; severity và priority có lý do.

## Lỗi hay gặp / hiểu nhầm

- **Dùng severity và priority như một.** Hai trường riêng (mục 5.5).
- **Hạ severity để số liệu release đẹp.** Severity phản ánh tác động; thứ tự sửa thể hiện qua priority (nhận định).
- **Mọi anomaly đều là defect.** Có thể là false-positive hoặc change request (mục 5.5).
- **Đóng "cannot reproduce" khi report thiếu môi trường, phiên bản.** Bổ sung thông tin trước khi đóng (mục 5.4, 5.5).
- **Gộp nhiều failure vào một report, hoặc tách một failure thành nhiều report.** Cả hai làm sai trạng thái và số liệu (nhận định).
- **Đóng report mà không làm confirmation testing.** Trạng thái "awaiting confirmation testing" tồn tại để chặn việc này.
- **Dùng số bug để đánh giá cá nhân.** Tạo động cơ sai, làm hỏng hợp tác (nhận định; mục 1.5.1).

## Câu hỏi tự kiểm

1. Bạn ghi severity cao cho lỗi "hoàn tiền một phần trừ sai điểm thưởng". PO muốn hạ xuống trung bình để dashboard release đẹp hơn. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Tách hai trường (mục 5.5). PO có quyền đặt priority thấp nếu có lý do kinh doanh. Severity mô tả tác động nên không hạ theo lịch phát hành.

Mang dữ liệu:
- Số đơn hoàn tiền một phần mỗi tuần.
- Điểm sai có tự khôi phục không.
- Chi phí bộ phận hỗ trợ sửa tay.
- Khiếu nại liên quan.

Nếu dữ liệu cho thấy tác động thật sự thấp (ví dụ vài đơn mỗi tháng, sửa tay 2 phút), có thể chính severity cần đánh giá lại; senior sẵn sàng đổi khi có bằng chứng. Nếu PO giữ priority thấp, ghi người quyết định và lý do, đưa vào rủi ro còn lại của release (mục 5.3.2).

</details>

2. Defect "app văng khi tải ảnh đại diện" bị đóng "cannot reproduce", tuần sau người dùng báo lại. Phân tích nguyên nhân và đề xuất thay đổi.

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân thường gặp:
- Report thiếu test environment, phiên bản, dữ liệu cụ thể (mục 5.5).
- Môi trường của developer khác môi trường test.
- Lỗi phụ thuộc điều kiện chưa ai để ý (định dạng ảnh, dung lượng, bộ nhớ, mạng).

Đề xuất:
- Mẫu report bắt buộc phiên bản build, thiết bị, hệ điều hành, file mẫu đính kèm.
- Quản lý cấu hình môi trường để xác định khác biệt (mục 5.4).
- Bật crash report.
- Quy ước không đóng "cannot reproduce" khi chưa thử các biến thể chính; chuyển sang chờ thông tin.

Tín hiệu: tỉ lệ defect đóng "cannot reproduce" rồi xuất hiện lại.

</details>

3. Developer từ chối defect "đổi địa chỉ sau khi đặt hàng không tính lại phí ship" vì "đặc tả không yêu cầu". Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Anomaly có thể là defect hoặc change request (mục 5.5). Code có thể đúng đặc tả nhưng đặc tả thiếu (verification đạt, validation chưa).

Không tranh luận ai đúng giữa tester và developer; chuyển câu hỏi về người sở hữu yêu cầu: hành vi mong muốn là gì, thiệt hại hiện tại bao nhiêu (số đơn đổi địa chỉ, chênh phí). Sau đó phân loại theo quy ước của đội: defect của test basis hoặc change request.

Bài học cho quy trình: review yêu cầu cần hỏi về thay đổi dữ liệu sau khi tạo đơn.

</details>

4. Danh sách deferred có 140 defect sau 8 release. Bạn đề xuất gì và đánh đổi nào cần cân nhắc?

<details><summary>Đáp án gợi ý</summary>

Rà cùng PO:
- Đóng defect không còn đúng.
- Đánh giá lại severity những defect có ngữ cảnh đã đổi.
- Gom defect cùng vùng thành backlog item có giá trị kinh doanh rõ.
- Đặt nhịp rà mỗi release.

Defect chưa xử lý ở test completion phải được chuyển thành change request hoặc backlog item (mục 1.4.1).

Đánh đổi: rà tốn thời gian của PO và developer, nhưng danh sách không được rà thì mất giá trị thông tin và che giấu rủi ro tích tụ. Tín hiệu: số deferred và tuổi trung bình theo thời gian, số lỗi khách hàng báo trùng với defect đã hoãn.

</details>

5. Quản lý muốn xếp hạng tester theo số bug tìm được. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Nêu hệ quả thực tế:
- Tester tách nhỏ report, ưu tiên lỗi dễ tìm hơn lỗi quan trọng.
- Developer tranh cãi từng report.
- Quan hệ đối đầu tăng. Syllabus đã nêu tester thường mang tin xấu và cần truyền đạt xây dựng (mục 1.5.1).

Metric về defect trong syllabus dùng để theo dõi chất lượng và hiệu quả test (mục 5.3.1). Đề xuất thay thế ở mức quy trình: defect lọt ra production theo vùng, giai đoạn phát hiện, tỉ lệ re-open, chất lượng report (tỉ lệ bị trả lại vì thiếu thông tin). Nếu cần đánh giá cá nhân, dùng nhận xét định tính về độ sâu phân tích rủi ro và chất lượng report.

</details>

6. Một defect bị re-open lần thứ ba. Phân tích nguyên nhân có thể và bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân có thể:
- Developer sửa triệu chứng, không sửa root cause.
- Report không nêu đủ biến thể nên mỗi lần chỉ sửa một trường hợp.
- Confirmation testing của tester và test của developer dùng dữ liệu khác nhau.
- Bản sửa không vào đúng build được test (vấn đề cấu hình, mục 5.4).

Hành động:
- Ngồi cùng developer 15 phút để tái hiện trực tiếp.
- Liệt kê đủ các biến thể vào report.
- Thống nhất test data.
- Kiểm build chứa commit sửa.
- Thêm test tự động cho mọi biến thể.

Tín hiệu theo dõi: tỉ lệ re-open theo module, để tìm vùng có vấn đề hệ thống.

</details>

7. Đêm trước release, bạn tìm thấy defect severity cao trong luồng ít dùng (xuất hóa đơn đỏ cho doanh nghiệp). Bạn báo cáo và đề xuất thế nào?

<details><summary>Đáp án gợi ý</summary>

Báo ngay qua kênh đã thống nhất, không chờ triage.

Thông tin cần có:
- Report đầy đủ.
- Phạm vi ảnh hưởng: bao nhiêu doanh nghiệp dùng, tần suất.
- Có cách làm tạm không (bộ phận kế toán xuất tay).
- Rủi ro pháp lý.
- Rủi ro của bản sửa vội: vùng ảnh hưởng, thời gian test lại.

Đưa ra các lựa chọn cho người quyết định:
- Hoãn release.
- Release kèm tắt tính năng hoặc cách làm tạm.
- Release và hot fix sau.

Severity vẫn cao, priority do người quyết định đặt theo các lựa chọn đó. Ghi quyết định vào báo cáo rủi ro còn lại (mục 5.3.2, 5.1.3).

</details>

8. (Ôn khái niệm) Theo CTFL v4.0, defect management process tối thiểu phải có hai thành phần nào?

<details><summary>Đáp án gợi ý</summary>

Một workflow xử lý từng anomaly từ lúc phát hiện tới lúc đóng, và quy tắc phân loại (mục 5.5).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1, 1.5.1, 5.1.3, 5.3.1, 5.3.2, 5.4 (Configuration Management), 5.5 (Defect Management): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISO/IEC/IEEE 29119-3 được syllabus nhắc tới làm nguồn mẫu defect report; bài này không trích trực tiếp tiêu chuẩn đó.
