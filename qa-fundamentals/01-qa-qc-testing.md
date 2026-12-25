# Bài 01: QA, QC và testing

Bài này phân biệt quality assurance (QA), quality control (QC) và testing, tách testing khỏi debugging, rồi đi vào câu hỏi khó hơn trên dự án thật: ai chịu trách nhiệm về chất lượng, và tester đóng góp gì khi đội phát hành nhanh.

- **Cấp độ**: trung bình
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Testing là gì

ISTQB CTFL v4.0, mục 1.1: software testing là tập hợp hoạt động nhằm phát hiện defect và đánh giá chất lượng của work product phần mềm (test object). Testing gồm:

- Không chỉ chạy test, mà cả lập kế hoạch, phân tích, thiết kế, chuẩn bị, báo cáo ([Bài 02](02-sdlc-stlc-mo-hinh.md)).
- **Verification** (đáp ứng yêu cầu đã đặc tả không) và **validation** (đáp ứng nhu cầu người dùng trong môi trường vận hành không).
- **Dynamic testing** (chạy phần mềm) và **static testing** (review, static analysis, không chạy phần mềm).

Mục tiêu điển hình (mục 1.1.1): đánh giá work product; gây failure và tìm defect; bảo đảm coverage cần thiết; giảm rủi ro chất lượng; kiểm tra yêu cầu và tuân thủ hợp đồng, pháp luật; **cung cấp thông tin để các bên liên quan ra quyết định**; tạo niềm tin vào chất lượng. Mục tiêu cụ thể thay đổi theo ngữ cảnh.

### QA, QC và testing

| Tiêu chí | Quality assurance (QA) | Testing (hình thức chính của QC) |
|---|---|---|
| Hướng vào | Quy trình | Sản phẩm |
| Tính chất | Phòng ngừa | Khắc phục |
| Ai chịu trách nhiệm | Mọi người trong dự án | Không giới hạn ở đội test |
| Dùng kết quả test để | Phản hồi quy trình vận hành tốt đến đâu | Sửa defect |

Nguồn: ISTQB CTFL v4.0, mục 1.2, 1.2.2. Syllabus nêu testing là hình thức chính của QC; các hình thức QC khác gồm formal methods, simulation, prototyping. Syllabus không định nghĩa riêng QC.

Nhận định: ở nhiều công ty phần mềm tại Việt Nam, chức danh "QA" và "QC" dùng thay nhau cho cùng vị trí làm testing. Nên nhìn đầu việc cụ thể thay vì chức danh.

```mermaid
flowchart LR
    QA["QA: cải tiến quy trình<br/>(phòng ngừa)"] --> P["Quy trình phát triển<br/>và quy trình test"]
    P --> SP["Sản phẩm"]
    QC["QC: kiểm soát sản phẩm<br/>(khắc phục)"] --> SP
    T["Testing<br/>(hình thức chính của QC)"] -.thuộc.-> QC
    SP -- "kết quả test" --> QA
```

### Error, defect, failure, root cause

ISTQB CTFL v4.0, mục 1.2.3:

| Thuật ngữ | Tên khác | Ý nghĩa |
|---|---|---|
| Error | mistake | Sai sót của con người (áp lực thời gian, độ phức tạp, mệt mỏi, thiếu đào tạo...) |
| Defect | fault, bug | Khiếm khuyết trong work product (tài liệu, code, file build) do error gây ra |
| Failure | | Hệ thống không làm điều phải làm hoặc làm điều không được làm, khi defect được thực thi |
| Root cause | | Lý do gốc dẫn tới vấn đề; tìm bằng root cause analysis |

Không phải defect nào cũng gây failure. Failure cũng có thể do điều kiện môi trường (ví dụ bức xạ gây defect trong firmware).

### Testing và debugging

ISTQB CTFL v4.0, mục 1.1.2: testing gây failure (dynamic) hoặc tìm thẳng defect (static); debugging tái hiện failure, chẩn đoán, sửa defect. Sau khi sửa: confirmation testing (nên do chính người test ban đầu làm), có thể thêm regression testing. Defect tìm bằng static testing chỉ cần loại bỏ, không cần tái hiện hay chẩn đoán.

### Vì sao cần testing

ISTQB CTFL v4.0, mục 1.2.1: phát hiện defect hiệu quả về chi phí; đánh giá trực tiếp chất lượng ở các giai đoạn SDLC làm đầu vào cho quyết định như release; đại diện gián tiếp cho người dùng; đáp ứng yêu cầu hợp đồng, pháp lý, tiêu chuẩn.

### Hai điều syllabus nói mà dự án hay quên

- **Whole team approach** (mục 1.5.2): mọi người cùng chịu trách nhiệm về chất lượng; tester làm việc với đại diện kinh doanh để tạo acceptance test, và với developer để thống nhất test strategy, cách tự động hóa. Cách này không phải lúc nào cũng phù hợp; ví dụ hệ thống safety-critical có thể cần mức độc lập cao.
- **Độc lập của testing** (mục 1.5.3): tester độc lập dễ thấy loại defect khác developer vì khác cognitive bias, và có thể thách thức giả định của các bên. Mặt trái: tester độc lập có thể bị cô lập, quan hệ đối đầu với developer, developer mất ý thức trách nhiệm về chất lượng, tester bị coi là "nút cổ chai" hoặc bị đổ lỗi khi chậm release. Đa số dự án nên kết hợp nhiều mức độc lập.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Ai sở hữu chất lượng khi đội phát hành nhanh

**Tình huống minh họa.** Đội app giao đồ ăn phát hành 3 lần mỗi tuần. Hai tester ngồi cuối luồng, mọi story phải qua "QA sign-off". Cột "Chờ test" trên board luôn có 8–12 thẻ; developer chuyển sang story mới trong lúc chờ; khi có bug, developer phải nhớ lại code của 4 ngày trước. Sau một sự cố, quản lý hỏi: "QA ký rồi mà sao vẫn lỗi?"

Đây đúng là mặt trái syllabus nêu ở mục 1.5.3: tester thành nút cổ chai, developer coi chất lượng là việc của QA. Cách một QA senior xử lý:

| Việc làm | Mục đích |
|---|---|
| Đưa câu hỏi test vào trước khi code: tester dự refinement, mỗi story có acceptance criteria và ví dụ trước khi vào sprint | Chặn defect từ yêu cầu (static testing, mục 1.1) thay vì bắt ở cuối |
| Thống nhất với developer: unit test và API test cho logic nghiệp vụ là phần của "Done", developer tự chạy smoke trên môi trường test trước khi chuyển thẻ | Đưa trách nhiệm về đúng chỗ tạo ra code (mục 1.5.2) |
| Tester tập trung vào phần developer khó thấy: luồng end-to-end, dữ liệu biên, exploratory theo rủi ro | Dùng đúng lợi thế của độc lập (mục 1.5.3) |
| Đổi "QA sign-off" thành "QA báo cáo rủi ro còn lại", quyết định release thuộc product owner hoặc nhóm release | Tách người cung cấp thông tin với người ra quyết định (mục 1.1.1, 5.1.3) |

Tín hiệu senior theo dõi để biết thay đổi có hiệu quả (nhận định):

- Thời gian thẻ nằm ở cột "Chờ test" và số thẻ tồn ở cột đó.
- Tỉ lệ story vào sprint đã có acceptance criteria.
- Defect lọt ra production (escaped defect) theo từng tháng, và chúng thuộc nhóm nguyên nhân nào.
- Tỉ lệ bug tester tìm thấy mà unit test hoặc API test lẽ ra đã bắt được: tỉ lệ cao nghĩa là tầng dưới còn mỏng.

### 2. "Sao QA không bắt được?" sau sự cố production

**Tình huống minh họa.** Ví điện tử bị lỗi: khách nạp tiền qua một ngân hàng liên kết bị trừ tiền nhưng số dư ví không tăng trong 40 phút. Họp sau sự cố bắt đầu bằng câu "test kiểu gì mà để lọt?".

Senior không phòng thủ, cũng không nhận lỗi thay cả quy trình. Senior phân loại nguyên nhân theo chuỗi error → defect → failure (mục 1.2.3) và đặt từng câu hỏi có thể kiểm chứng:

| Câu hỏi | Nếu câu trả lời là "có" thì nguyên nhân nằm ở |
|---|---|
| Kịch bản "ngân hàng trả kết quả chậm" có trong yêu cầu hay acceptance criteria không? Nếu không | Yêu cầu (requirement gap): cần validation và review yêu cầu tốt hơn |
| Có trong yêu cầu nhưng không có test nào phủ? | Test analysis và risk analysis: rủi ro không được nhận diện hoặc bị xếp thấp |
| Có test nhưng môi trường test dùng sandbox luôn trả nhanh? | Môi trường test khác production: cần service virtualization mô phỏng độ trễ |
| Có test, đã fail, nhưng defect bị hoãn? | Quyết định chấp nhận rủi ro, cần xem ai chấp nhận và với thông tin gì |
| Test đã pass, lỗi chỉ xảy ra khi tải cao? | Thiếu non-functional testing (performance, reliability) |

Kết quả của buổi họp nên là hành động thay đổi quy trình (QA, phòng ngừa), không chỉ là bug được sửa (QC, khắc phục). Ví dụ: "mọi tích hợp với ngân hàng phải có test cho phản hồi chậm, timeout và phản hồi trùng".

Nhận định: hỏi "ai làm lọt" khiến người ta giấu thông tin; hỏi "quy trình nào cho phép lỗi này đi qua" mới tìm ra root cause. Syllabus cũng nhắc tester thường mang tin xấu, và thông tin về defect cần được truyền đạt một cách xây dựng (mục 1.5.1).

### 3. Sign-off không phải là bảo hành

**Tình huống minh họa.** Khách hàng của một dự án outsource yêu cầu QA ký văn bản "phần mềm không còn lỗi" trước nghiệm thu.

Testing cho thấy có defect, không chứng minh không có defect ([Bài 04](04-bay-nguyen-tac-kiem-thu.md), mục 1.3). Senior không ký cam kết đó, nhưng cũng không từ chối suông. Senior đề xuất thứ có thể ký: một test completion report nêu phạm vi đã test, mức coverage theo yêu cầu và rủi ro, defect còn mở theo severity, rủi ro chưa giảm thiểu (mục 5.3.2). Khách hàng ra quyết định nghiệm thu dựa trên báo cáo đó.

### 4. Verification đạt, validation trượt

**Tình huống minh họa.** Tính năng "chia hóa đơn nhóm" đạt 100% test theo đặc tả. Sau hai tuần, số ticket hỗ trợ về tính năng này tăng gấp ba; người dùng không hiểu vì sao phần của mình bị làm tròn.

Đặc tả đúng nhưng nhu cầu không được đáp ứng. Senior đưa validation vào sớm hơn: xem prototype với vài người dùng thật, đọc ticket hỗ trợ của tính năng tương tự, đề xuất bật tính năng cho một nhóm nhỏ trước. Tín hiệu theo dõi sau release: ticket hỗ trợ, tỉ lệ bỏ dở giữa luồng, đánh giá trên store (nhận định).

## Ví dụ thực tế

Bối cảnh giả định: ngân hàng số "Ngân hàng B" phát hành tính năng chuyển khoản theo lịch.

- **Error**: lập trình viên hiểu "ngày 31 hằng tháng" nghĩa là bỏ qua tháng không có ngày 31.
- **Defect**: hàm tính ngày chạy lệnh không xử lý tháng 2, 4, 6, 9, 11.
- **Failure**: khách đặt lịch trả tiền nhà ngày 31; tháng 4 lệnh không chạy, khách bị phạt trễ hạn.
- **Root cause**: yêu cầu không ghi quy tắc cho tháng ngắn, và không có buổi review yêu cầu có tester tham gia.

Các vai trò:

- **Testing (static)**: tester review user story, hỏi "tháng không có ngày 31 thì chạy ngày nào?" trước khi code.
- **Testing (dynamic)**: test case đặt lịch ngày 31, giả lập ngày hệ thống sang 30/4, quan sát lệnh không chạy, ghi defect report.
- **Debugging**: lập trình viên tái hiện, tìm ra hàm tính ngày, sửa.
- **Confirmation testing**: tester chạy lại đúng test case đã fail.
- **QA**: nhóm bổ sung vào quy trình bước "mọi yêu cầu liên quan ngày tháng phải có ví dụ cho tháng ngắn và năm nhuận".

## Lỗi hay gặp / hiểu nhầm

- **"Testing chỉ là chạy test."** Testing gồm static testing và các hoạt động lập kế hoạch, phân tích, thiết kế (mục 1.1).
- **"Testing chỉ là kiểm tra theo yêu cầu."** Đó mới là verification; còn cần validation.
- **"Tester sửa bug."** Sửa defect là debugging (mục 1.1.2).
- **"QA là đội test, chất lượng là việc của QA."** QA hướng vào quy trình và là trách nhiệm của mọi người (mục 1.2.2, 1.5.2).
- **"QA sign-off nghĩa là QA bảo đảm không lỗi."** Tester cung cấp thông tin; quyết định release và chấp nhận rủi ro thuộc các bên liên quan (mục 1.1.1, 5.1.3).
- **Tìm người có lỗi sau sự cố.** Root cause analysis tìm lý do gốc trong yêu cầu, quy trình, môi trường; đổ lỗi cá nhân làm thông tin bị giấu (nhận định).

## Câu hỏi tự kiểm

1. Đội của bạn phát hành 3 lần mỗi tuần. Cột "Chờ test" luôn tồn 10 thẻ, developer phàn nàn QA làm chậm release. Bạn sẽ làm gì trong một tháng tới?

<details><summary>Đáp án gợi ý</summary>

Không xử lý bằng cách test nhanh hơn hoặc thêm người ngay. Đây là dấu hiệu chất lượng đang dồn về cuối luồng (mặt trái của độc lập, mục 1.5.3).

- **Đo trước**: thời gian thẻ chờ test, số thẻ bị trả lại vì lỗi cơ bản, loại bug tester tìm thấy.
- **Nếu phần lớn bug là lỗi logic đơn giản**: đề xuất DoD gồm unit test hoặc API test và developer tự smoke trước khi chuyển thẻ (mục 1.5.2).
- **Nếu nhiều bug do yêu cầu mơ hồ**: tester tham gia refinement, story chưa có acceptance criteria thì chưa vào sprint.
- **Giới hạn WIP ở cột test** để đội thấy tắc nghẽn và cùng gỡ, ví dụ developer pair test.

Đánh đổi: tuần đầu tốc độ có thể chậm hơn vì developer viết thêm test. Tín hiệu thành công: thời gian chờ test giảm, tỉ lệ thẻ bị trả lại giảm, escaped defect không tăng.

</details>

2. Sau một sự cố production, quản lý hỏi "QA test kiểu gì mà để lọt?". Phân tích nguyên nhân thế nào cho đúng?

<details><summary>Đáp án gợi ý</summary>

Đi theo chuỗi error → defect → failure và root cause (mục 1.2.3). Kiểm chứng lần lượt bằng dữ liệu, không bằng ý kiến:

- Kịch bản có trong yêu cầu không?
- Có test case nào phủ không?
- Môi trường test có tái tạo được điều kiện gây lỗi không?
- Defect đã được tìm thấy nhưng bị hoãn không?
- Lỗi chỉ xuất hiện dưới tải hoặc dữ liệu thật không?

Mỗi câu trả lời chỉ ra một nơi khác nhau: yêu cầu, risk analysis, môi trường, quyết định chấp nhận rủi ro, non-functional testing. Kết quả cần là hành động thay đổi quy trình (QA) chứ không chỉ sửa bug (QC). Giữ giọng xây dựng (mục 1.5.1): mục tiêu là tìm chỗ quy trình hở, không tìm người chịu lỗi.

</details>

3. Khách hàng yêu cầu QA ký văn bản cam kết "phần mềm không còn lỗi" trước nghiệm thu. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Không ký cam kết đó, vì testing không chứng minh được không có defect (nguyên tắc 1, mục 1.3). Một cam kết như vậy cũng làm sai lệch vai trò: tester cung cấp thông tin, các bên liên quan ra quyết định (mục 1.1.1).

Đề xuất thay thế: ký xác nhận test completion report gồm phạm vi đã test, coverage theo yêu cầu và rủi ro, defect còn mở theo severity, rủi ro chưa giảm thiểu, các điểm lệch so với test plan (mục 5.3.2). Nếu hợp đồng có điều khoản bảo hành lỗi, đó là thỏa thuận thương mại giữa hai bên, không phải điều QA bảo đảm bằng testing (nhận định).

</details>

4. Trưởng nhóm developer đề xuất bỏ tester độc lập cho module thanh toán vì "dev tự test nhanh hơn, đã có unit test phủ 85%". Đánh đổi nào cần cân nhắc?

<details><summary>Đáp án gợi ý</summary>

Lợi ích của đề xuất là thật: developer tìm được nhiều defect trong code của mình, độc lập không thay được sự am hiểu (mục 1.5.3), và phản hồi nhanh hơn.

Rủi ro:
- Developer và người viết test cùng chung giả định, nên cùng bỏ sót.
- Unit test không phủ tích hợp với cổng thanh toán, dữ liệu thật hay luồng người dùng.
- Coverage code 85% không nói gì về coverage rủi ro.

Thanh toán có impact cao, nên một senior đề xuất kết hợp nhiều mức độc lập như syllabus khuyên: developer làm component và component integration test, tester làm system và system integration test cho luồng tiền, có thể thêm review chéo giữa developer. Tín hiệu để quyết định: lịch sử defect lọt của module, số tích hợp bên ngoài, yêu cầu tuân thủ.

</details>

5. Tính năng mới đạt 100% test theo đặc tả, không còn defect mở, nhưng ticket hỗ trợ tăng gấp ba sau release. Phân tích và đề xuất.

<details><summary>Đáp án gợi ý</summary>

Verification đạt, validation không đạt (mục 1.1; nguyên tắc 7, mục 1.3). Đặc tả có thể đúng ý người viết nhưng không đúng nhu cầu hoặc cách hiểu của người dùng.

- **Ngắn hạn**: đọc ticket, gom theo nhóm vấn đề, xem hành vi người dùng (bỏ dở ở bước nào), chuyển thành change request (mục 5.5: anomaly có thể là change request, không phải defect).
- **Dài hạn**: đưa validation vào sớm, như xem prototype với người dùng, beta cho nhóm nhỏ, dùng dữ liệu hỗ trợ của tính năng tương tự khi review yêu cầu.

Tín hiệu theo dõi: số ticket theo tính năng, tỉ lệ hoàn tất luồng, đánh giá trên store.

</details>

6. Sprint đang gấp, PO đề nghị bỏ buổi review yêu cầu có tester để developer bắt đầu code sớm hai ngày. Bạn cân nhắc thế nào?

<details><summary>Đáp án gợi ý</summary>

Static testing tìm thẳng defect trong yêu cầu, sửa chỉ cần đổi tài liệu, không cần tái hiện hay chẩn đoán (mục 1.1.2). Defect yêu cầu bắt muộn ở system test thì kéo theo code, test và có thể cả thiết kế phải làm lại (nguyên tắc 3, mục 1.3).

Không nên đòi giữ nguyên buổi review dài. Senior đề xuất rút gọn: 30 phút cho những story rủi ro cao (tiền, dữ liệu cá nhân, tích hợp ngoài), còn story đơn giản thì review bất đồng bộ qua comment.

Dẫn chứng thuyết phục: số defect của các sprint trước có nguồn gốc từ yêu cầu và công sửa chúng. Nếu PO vẫn chọn bỏ, ghi lại rủi ro này vào risk register để xem lại ở retrospective.

</details>

7. (Ôn khái niệm) Sắp xếp error, defect, failure theo quan hệ nhân quả. Failure còn có nguyên nhân nào khác ngoài defect?

<details><summary>Đáp án gợi ý</summary>

Error → defect → failure (mục 1.2.3). Failure còn có thể do điều kiện môi trường, ví dụ bức xạ hoặc trường điện từ gây defect trong firmware.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.1, 1.1.1, 1.1.2, 1.2, 1.2.1, 1.2.2, 1.2.3, 1.3, 1.5.1, 1.5.2, 1.5.3, 5.1.3, 5.3.2, 5.5: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
