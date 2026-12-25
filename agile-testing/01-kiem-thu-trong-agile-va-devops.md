# Bài 01: Kiểm thử trong Agile và DevOps

Bài này xem testing trong Agile và DevOps từ góc độ người dẫn dắt chất lượng cho đội: vai trò của tester trong whole team, các hoạt động test trải dọc một iteration, shift-left và CI/CD, cùng các quyết định đánh đổi khi đưa chúng vào dự án thật.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 20 phút
- **Cập nhật**: 2026-12-25

Bài giả định người đọc đã nắm SDLC, test process và phần "Testing trong Agile" ở [qa-fundamentals Bài 02](../qa-fundamentals/02-sdlc-stlc-mo-hinh.md). Định nghĩa shift-left ngắn gọn có ở [modern-testing-practices, mục 2](../modern-testing-practices/README.md#2-shift-left).

## Khái niệm chính

### Agile thay đổi cách test thế nào

ISTQB CTFL v4.0, mục 2.1.1: lựa chọn SDLC ảnh hưởng tới phạm vi và thời điểm của hoạt động test, mức chi tiết tài liệu test, lựa chọn kỹ thuật và test approach, mức độ tự động hóa, vai trò và trách nhiệm của tester. Riêng với Agile, syllabus nêu ba hệ quả:

| Đặc điểm của Agile (mục 2.1.1) | Hệ quả cho testing |
|---|---|
| Thay đổi có thể xảy ra suốt dự án | Tài liệu work product gọn nhẹ |
| Mỗi iteration giao một increment chạy được | Static và dynamic testing có thể diễn ra ở mọi test level trong mỗi iteration; cần phản hồi nhanh và regression testing rộng |
| Regression lặp lại liên tục | Ưu tiên test automation rộng để regression dễ hơn |
| Ít thời gian phân tích trước | Phần lớn manual testing dùng kỹ thuật dựa trên kinh nghiệm (mục 4.4) |

### Whole team approach

Một dòng định nghĩa: mọi thành viên có kiến thức và kỹ năng phù hợp đều có thể làm bất kỳ việc gì, và mọi người cùng chịu trách nhiệm về chất lượng (ISTQB CTFL v4.0, mục 1.5.2).

Theo cùng mục, tester trong whole team:

- cộng tác với đại diện nghiệp vụ để tạo acceptance test phù hợp;
- làm việc với developer để thống nhất test strategy và cách tiếp cận test automation;
- chuyển giao kiến thức test cho các thành viên khác.

Syllabus cũng nêu giới hạn: whole team không phải lúc nào cũng phù hợp; ví dụ hệ thống safety-critical có thể cần mức test independence cao (mục 1.5.2, xem thêm mục 1.5.3).

### Hoạt động test trải dọc một iteration

Syllabus không có một sơ đồ iteration chuẩn; bảng dưới ghép các hoạt động có trong syllabus theo thời điểm chúng thường diễn ra. Cách sắp theo thời điểm là nhận định.

| Thời điểm | Hoạt động của tester | Nguồn |
|---|---|---|
| Release planning | Viết user story và acceptance criteria test được; phân tích rủi ro dự án và chất lượng; ước lượng công sức test; xác định test approach cho release | Mục 5.1.2 |
| Backlog refinement, example mapping | Review user story theo Definition of Ready; đặt câu hỏi để làm rõ, thách thức và cải thiện story | Mục 3.1 |
| Iteration planning | Phân tích rủi ro chi tiết từng story; đánh giá testability; chia story thành task (đặc biệt task test); ước lượng; làm rõ khía cạnh chức năng và phi chức năng | Mục 5.1.2 |
| Trong iteration | Viết test trước code (TDD, ATDD, BDD); test chạy trong CI; manual testing dựa trên kinh nghiệm | Mục 2.1.3, 2.1.4, 2.1.1 |
| Cuối iteration | Retrospective: giữ gì, cải thiện gì, đưa cải tiến vào lần sau thế nào; kết quả thường vào test completion report | Mục 2.1.6 |

```mermaid
flowchart LR
    R["Refinement<br/>review story theo DoR"] --> P["Iteration planning<br/>rủi ro, task test, ước lượng"]
    P --> D["Phát triển<br/>test-first, CI chạy mỗi commit"]
    D --> E["Exploratory và<br/>acceptance testing"]
    E --> Done["Kiểm theo DoD"]
    Done --> Retro["Retrospective"]
    Retro -.cải tiến.-> R
```

### DevOps và testing

Một dòng định nghĩa: DevOps là cách tổ chức đưa phát triển (gồm cả testing) và vận hành cùng làm việc vì mục tiêu chung (ISTQB CTFL v4.0, mục 2.1.4).

| Lợi ích cho testing (mục 2.1.4) | Rủi ro và thách thức (mục 2.1.4) |
|---|---|
| Phản hồi nhanh về chất lượng code và tác động của thay đổi | Phải định nghĩa và dựng delivery pipeline |
| CI thúc đẩy shift-left: developer nộp code kèm component test và static analysis | Phải đưa vào và bảo trì công cụ CI/CD |
| CI/CD giúp dựng môi trường test ổn định | Test automation cần thêm nguồn lực, khó dựng và khó bảo trì |
| Tăng khả năng quan sát đặc tính phi chức năng (hiệu năng, độ tin cậy) | |
| Giảm manual testing lặp lại; giảm rủi ro regression nhờ regression tự động quy mô lớn | |

Syllabus nhấn mạnh: dù DevOps đi kèm nhiều test tự động, manual testing, đặc biệt từ góc nhìn người dùng, vẫn cần (mục 2.1.4).

### Shift-left

ISTQB CTFL v4.0, mục 2.1.5: shift-left là tên khác của nguyên tắc early testing; test sớm hơn nhưng **không** có nghĩa bỏ test ở giai đoạn sau. Các thực hành syllabus nêu:

- review đặc tả từ góc nhìn tester (tìm chỗ mơ hồ, thiếu, mâu thuẫn);
- viết test case trước khi viết code, chạy code trong test harness khi đang code;
- dùng CI, tốt hơn nữa là CD, để có phản hồi nhanh và component test tự động đi kèm mỗi lần nộp code;
- static analysis trước dynamic testing hoặc trong quy trình tự động;
- non-functional testing bắt đầu từ component test level khi có thể.

Hai điều kiện syllabus nêu cùng mục: shift-left có thể tốn thêm đào tạo, công sức, chi phí ở đầu quy trình (kỳ vọng tiết kiệm về sau), và cần các bên liên quan tin và ủng hộ.

## Góc nhìn thực chiến

Các tình huống dưới đây là minh họa giả định, ghép từ những kiểu vấn đề hay gặp; toàn bộ phần phân tích là nhận định.

### "Mọi người cùng chịu trách nhiệm" thành "không ai chịu trách nhiệm"

Minh họa: một đội ví điện tử 7 người áp dụng whole team, bỏ vai trò tester riêng. Sau ba sprint, mọi story đều "Done" nhưng lỗi production tăng gấp đôi. Nguyên nhân: không ai giữ góc nhìn rủi ro tổng thể; mỗi developer test phần mình, không ai test luồng nối giữa các story.

Nhận định: whole team chia việc test, không chia nhỏ trách nhiệm tới mức biến mất. Cách làm hiệu quả là vẫn có một người (thường là QA) sở hữu **chiến lược** chất lượng: bản đồ rủi ro, danh sách luồng end-to-end quan trọng, tiêu chí release. Việc thực thi test thì cả đội chia nhau.

### Shift-left nhưng bỏ quên "right"

Minh họa: đội thương mại điện tử đẩy mạnh unit test và review story, cắt bớt exploratory testing trước release để "đi nhanh". Lỗi hiển thị giá sai trên một dòng điện thoại cũ lọt ra production vào đúng đợt khuyến mãi.

Nhận định: syllabus đã nói rõ shift-left không bỏ test về sau (mục 2.1.5). Câu hỏi đúng không phải "dồn test về trái hay phải" mà là "rủi ro nào bắt được rẻ nhất ở đâu". Lỗi logic tính tiền bắt rẻ nhất ở unit test; lỗi tương thích thiết bị chỉ bắt được khi có hệ thống chạy thật.

### Tester bị "dồn cuối sprint"

Minh họa: story chỉ chuyển sang test vào ngày 9 của sprint 10 ngày. Tester làm thêm giờ, đội thì thấy "QA là nút thắt cổ chai".

Nhận định: đây là dấu hiệu Agile làm theo kiểu "mini waterfall". Các đòn bẩy thường dùng, theo thứ tự tác động:

| Đòn bẩy | Tác dụng | Đánh đổi |
|---|---|---|
| Giới hạn WIP, chia story nhỏ hơn | Story về tay test đều hơn trong sprint | Cần PO chịu chia nhỏ story |
| ATDD: thống nhất test trước khi code | Developer tự kiểm phần lớn tiêu chí trước khi bàn giao | Tốn thời gian workshop đầu sprint |
| Developer viết test tự động cho story của mình | Giảm tải regression cho tester | Cần tester review chất lượng test |
| Pair testing dev và tester ngay khi story chạy được trên máy dev | Lỗi được sửa trong vài phút thay vì vài ngày | Tốn thời gian của hai người cùng lúc |

### CI xanh nhưng không ai tin

Minh họa: pipeline có 1.200 test, chạy 45 phút, tỉ lệ đỏ ngẫu nhiên khoảng 1 lần trong 5 lần chạy. Developer quen bấm chạy lại và merge.

Nhận định: pipeline mất niềm tin còn tệ hơn không có pipeline, vì nó tạo cảm giác an toàn giả. Việc đầu tiên của người phụ trách chất lượng là đo: thời gian chạy, tỉ lệ flaky, test nào đỏ nhiều nhất. Xử lý flaky chi tiết ở [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md).

## Ví dụ thực tế

Bối cảnh giả định: sàn thương mại điện tử "Chợ A" làm sprint 2 tuần, story trọng tâm là "trả góp 0% qua thẻ tín dụng".

| Thời điểm | Việc tester làm | Kết quả |
|---|---|---|
| Refinement | Hỏi: "Đơn hàng có cả sản phẩm được và không được trả góp thì sao?", "Hoàn tiền một phần xử lý kỳ góp thế nào?" | PO tách story hoàn tiền thành story riêng; thêm AC cho giỏ hàng hỗn hợp |
| Iteration planning | Đánh dấu rủi ro cao: tính số tiền mỗi kỳ, tích hợp cổng thanh toán; thêm task "contract test với cổng thanh toán", "exploratory 60 phút trên mobile" | Ước lượng test được tính vào ước lượng story |
| Ngày 2 đến 7 | Developer viết unit test cho hàm chia kỳ (làm tròn tiền lẻ); tester viết acceptance test cho các AC; CI chạy mỗi pull request | Lỗi làm tròn kỳ cuối bị unit test bắt ở ngày 3 |
| Ngày 8 | Exploratory session theo charter "giỏ hàng hỗn hợp, đổi phương thức thanh toán giữa chừng" | Phát hiện nút trả góp vẫn hiện khi giỏ hàng dưới mức tối thiểu |
| Retrospective | Đội nhận ra lỗi lớn nhất đến từ quy tắc số tiền (làm tròn kỳ cuối, ngưỡng tối thiểu của giỏ hàng) | Thêm vào DoR: "story liên quan số tiền phải có ví dụ làm tròn và ví dụ biên ngưỡng" |

## Lỗi hay gặp / hiểu nhầm

- **"Agile không cần tài liệu test."** Syllabus nói tài liệu gọn nhẹ, không phải không có (mục 2.1.1). Charter, AC, test tự động đều là tài liệu.
- **"DevOps thay thế manual testing."** Syllabus nói ngược lại: vẫn cần manual testing từ góc nhìn người dùng (mục 2.1.4).
- **"Shift-left là đẩy việc test sang developer."** Shift-left là test sớm hơn, gồm cả review đặc tả và static analysis; không phải chuyển giao trách nhiệm (mục 2.1.5).
- **"Whole team áp dụng được mọi nơi."** Hệ thống safety-critical có thể cần test independence cao (mục 1.5.2).
- **Đo năng lực QA bằng số bug tìm được.** Nhận định: trong Agile, tester giỏi làm số bug tìm ở cuối sprint giảm, vì lỗi bị chặn từ refinement.

## Câu hỏi tự kiểm

1. Bạn vào một đội Scrum mà story luôn chuyển sang test trong 2 ngày cuối sprint. PO đề nghị kéo dài sprint thành 3 tuần. Bạn sẽ phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Kéo dài sprint chỉ dời nút thắt ra sau, không xử lý nguyên nhân: story lớn và làm tuần tự trong sprint. Nhận định: nên đề xuất chia story nhỏ để có story hoàn thành sớm, giới hạn WIP, thống nhất acceptance test trước khi code (ATDD, mục 4.5.3) để developer tự kiểm được nhiều hơn, và cho developer viết test tự động cho story. Đo lại sau 2 sprint (ngày story đầu tiên tới tay test, số story mang sang sprint sau) để biết có hiệu quả không.

</details>

2. Đội làm phần mềm điều khiển thiết bị y tế muốn bỏ đội test độc lập để chuyển sang whole team cho "nhanh". Phân tích rủi ro của đề xuất này.

<details><summary>Đáp án gợi ý</summary>

Syllabus nêu whole team không phải lúc nào cũng phù hợp; với hệ thống safety-critical có thể cần test independence cao (mục 1.5.2, 1.5.3). Tester độc lập dễ nhận ra loại failure khác với người viết code. Nhận định: có thể kết hợp, ví dụ whole team cho test trong sprint, nhưng giữ một lớp kiểm thử độc lập cho phần an toàn và cho bằng chứng tuân thủ quy định.

</details>

3. Ban lãnh đạo nói: "Đã có CI/CD với 2.000 test tự động, cắt luôn exploratory testing trước release." Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Syllabus nói DevOps vẫn cần manual testing từ góc nhìn người dùng (mục 2.1.4). Nhận định: test tự động chỉ kiểm những gì đã được nghĩ tới trước; exploratory tìm cái chưa ai nghĩ tới (tương tác lạ, trải nghiệm). Đề xuất giữ exploratory nhưng có giới hạn thời gian và tập trung vào vùng rủi ro mới thay đổi, đồng thời báo cáo những lỗi exploratory tìm được mà automation bỏ sót để chứng minh giá trị.

</details>

4. Đội áp dụng shift-left mạnh, nhưng tỉ lệ lỗi tương thích trình duyệt trên production lại tăng. Phân tích nguyên nhân có thể có.

<details><summary>Đáp án gợi ý</summary>

Có thể đội hiểu shift-left là dồn hết test về sớm và cắt test ở giai đoạn sau, trong khi syllabus nói shift-left không có nghĩa bỏ test muộn (mục 2.1.5). Lỗi tương thích chỉ lộ ra khi có hệ thống hoàn chỉnh trên trình duyệt thật. Nhận định: cần phân loại rủi ro theo nơi bắt rẻ nhất; giữ một lớp test đa trình duyệt hoặc exploratory trên thiết bị phổ biến trước release.

</details>

5. Bạn muốn thuyết phục đội dành 1 giờ mỗi sprint cho buổi review story có tester tham gia. Bạn dùng lý lẽ và số liệu gì?

<details><summary>Đáp án gợi ý</summary>

Syllabus nêu review đặc tả thường tìm ra chỗ mơ hồ, thiếu, mâu thuẫn (mục 2.1.5) và shift-left cần các bên liên quan ủng hộ, tốn công đầu nhưng kỳ vọng tiết kiệm về sau. Nhận định: số liệu thuyết phục nhất lấy từ chính đội: đếm lỗi trong 2 đến 3 sprint gần nhất có nguồn gốc từ yêu cầu mơ hồ, ước lượng thời gian sửa và test lại. Đề xuất thử 2 sprint rồi so sánh, thay vì xin cam kết lâu dài.

</details>

6. Pipeline CI chạy 50 phút, developer bắt đầu gom nhiều thay đổi vào một pull request để đỡ chờ. Vì sao đây là vấn đề chất lượng, không chỉ vấn đề tốc độ?

<details><summary>Đáp án gợi ý</summary>

Lợi ích chính của CI là phản hồi nhanh về chất lượng và tác động của thay đổi (mục 2.1.4). Pull request lớn làm khó xác định thay đổi nào gây lỗi, review kém kỹ hơn, và phản hồi đến muộn. Nhận định: tách pipeline thành tầng nhanh (lint, unit, test API chọn lọc, dưới 10 phút) chặn merge và tầng chậm (E2E đầy đủ) chạy song song hoặc theo lịch; song song hóa và loại bớt test trùng lặp ở tầng UI.

</details>

7. Trong retrospective, đội liên tục nêu "test environment hay hỏng" nhưng sprint sau vẫn vậy. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Syllabus nhấn mạnh cải tiến từ retrospective phải được theo dõi thực hiện (mục 2.1.6). Nhận định: biến vấn đề thành một hạng mục cụ thể trong backlog có người sở hữu và tiêu chí xong đo được (ví dụ "môi trường test dựng lại bằng script trong 15 phút"), ghi số giờ mất do môi trường hỏng mỗi sprint để cả đội và PO thấy chi phí thật, và mở lại hạng mục đó ở retrospective sau.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.5.2, 1.5.3, 2.1.1, 2.1.3, 2.1.4, 2.1.5, 2.1.6, 3.1, 4.5.3, 5.1.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Các phần "Góc nhìn thực chiến", tình huống minh họa và các dòng ghi "nhận định": đánh giá của tác giả, không phải nội dung syllabus.
