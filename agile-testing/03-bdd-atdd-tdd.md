# Bài 03: TDD, ATDD và BDD

Bài này so sánh ba cách tiếp cận test-first: TDD, ATDD và BDD; trình bày Given/When/Then qua một ví dụ hoàn chỉnh; và bàn khi nào mỗi cách đáng đầu tư, khi nào nó thành gánh nặng.

- **Cấp độ**: trung bình đến nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 25 phút
- **Cập nhật**: 2026-12-25

Mô tả ngắn BDD và Gherkin, kèm danh sách công cụ, có ở [modern-testing-practices, mục 7](../modern-testing-practices/README.md#7-bdd-và-gherkin). Bài này tập trung vào so sánh và quyết định.

## Khái niệm chính

### Điểm chung của ba cách tiếp cận

ISTQB CTFL v4.0, mục 2.1.3: TDD, ATDD và BDD là các cách phát triển tương tự nhau, trong đó test được định nghĩa để dẫn dắt phát triển. Cả ba:

- thực hiện nguyên tắc early testing và theo shift-left, vì test được định nghĩa trước khi viết code;
- hỗ trợ mô hình phát triển lặp;
- có thể giữ lại test dưới dạng test tự động để bảo đảm chất lượng code khi thay đổi, refactor về sau.

### So sánh

| | TDD | ATDD | BDD |
|---|---|---|---|
| Đặc trưng (mục 2.1.3) | Dẫn dắt việc viết code bằng test case thay vì thiết kế phần mềm chi tiết | Rút test từ acceptance criteria như một phần của thiết kế hệ thống | Mô tả hành vi mong muốn bằng test case viết bằng ngôn ngữ tự nhiên đơn giản, các bên liên quan dễ hiểu, thường dùng Given/When/Then |
| Trình tự (mục 2.1.3) | Viết test, viết code cho test đạt, rồi refactor cả test và code | Viết test trước khi phát triển phần ứng dụng để thỏa test | Test case sau đó nên được chuyển tự động thành test chạy được |
| Ai viết test | Nhận định: thường là developer | Thành viên với góc nhìn khác nhau: khách hàng, developer, tester (mục 4.5.3) | Nhận định: cả đội; kịch bản do business, dev, tester cùng thống nhất |
| Mức kiểm | Nhận định: chủ yếu component | Story, acceptance | Nhận định: hành vi ở mức story hoặc tính năng |
| Chạy thủ công được không | Nhận định: không, vốn là test tự động | Có thể thủ công hoặc tự động (mục 4.5.3) | Mục tiêu là tự động (mục 2.1.3) |

### ATDD chi tiết

ISTQB CTFL v4.0, mục 4.5.3:

1. **Specification workshop**: các thành viên phân tích, thảo luận và viết story cùng AC (nếu chưa có); chỗ thiếu, mơ hồ, defect trong story được giải quyết ở bước này.
2. **Tạo test case** dựa trên AC, do cả đội hoặc riêng tester; test case có thể xem như ví dụ về cách phần mềm hoạt động, nên "example" và "test" thường dùng thay nhau. Có thể áp dụng kỹ thuật thiết kế test ở mục 4.2, 4.3, 4.4.
3. **Thứ tự**: test tích cực trước, rồi negative testing, cuối cùng là đặc tính phi chức năng (hiệu năng, usability).
4. **Phạm vi**: test phải phủ mọi đặc tính của story và không vượt ra ngoài story; không có hai test case mô tả cùng một đặc tính.
5. **Tự động hóa**: nếu viết theo định dạng framework hỗ trợ, developer tự động hóa test khi cài đặt tính năng; acceptance test trở thành **executable requirements**.

### Given/When/Then

Đây là định dạng scenario-oriented của AC (mục 4.5.2) và định dạng thường dùng trong BDD (mục 2.1.3). Ý nghĩa từng phần dưới đây là quy ước phổ biến, không phải định nghĩa của syllabus (nhận định):

| Từ khóa | Vai trò | Lỗi hay gặp |
|---|---|---|
| Given | Trạng thái ban đầu, điều kiện tiên quyết | Liệt kê thao tác click để dựng trạng thái |
| When | Một hành động hoặc sự kiện đang được kiểm | Nhiều hành động trong một kịch bản |
| Then | Kết quả quan sát được | Kiểm chi tiết giao diện thay vì kết quả nghiệp vụ |

```mermaid
flowchart LR
    subgraph ATDD_BDD["ATDD / BDD: mức story"]
        W["Workshop<br/>thống nhất ví dụ"] --> A["Acceptance test<br/>(fail)"]
        A --> PASS["Acceptance test đạt<br/>= story xong"]
    end
    subgraph TDD["TDD: mức component"]
        R["Viết unit test<br/>(fail)"] --> G["Viết code<br/>cho test đạt"]
        G --> RF["Refactor"]
        RF --> R
    end
    A --> R
    RF --> PASS
```

## Góc nhìn thực chiến

Các tình huống là minh họa giả định; phần phân tích là nhận định.

### BDD thành đống Gherkin không ai đọc

Minh họa: một đội thương mại điện tử có 900 kịch bản Gherkin sau hai năm. PO chưa từng mở file `.feature` nào. Kịch bản kiểu:

```gherkin
Given tôi mở trang "https://shop.example/login"
And tôi nhập "user01" vào ô "#username"
And tôi nhập "Pass@123" vào ô "#password"
And tôi bấm nút "Đăng nhập"
And tôi bấm menu "Giỏ hàng"
When tôi bấm nút có id "btn-apply-coupon"
Then phần tử ".total" hiển thị "450.000"
```

Phân tích nguyên nhân:

| Triệu chứng | Nguyên nhân gốc | Hướng sửa |
|---|---|---|
| Kịch bản đầy locator, URL | Gherkin được dùng như ngôn ngữ script UI, không phải đặc tả hành vi | Viết theo ngôn ngữ nghiệp vụ; chi tiết kỹ thuật nằm trong step definition |
| Business không đọc | Không có workshop; QA tự viết sau khi code xong | Viết kịch bản trong refinement, trước code; nếu không làm được thì thừa nhận đây chỉ là framework automation và cân nhắc bỏ lớp Gherkin |
| Hàng trăm step gần giống nhau | Không ai quản lý thư viện step | Chuẩn hóa step, review kịch bản như review code |
| Chạy chậm, vỡ nhiều | Mọi kịch bản đều đi qua UI | Cho phần lớn kịch bản chạy ở tầng API hoặc service; giữ ít kịch bản UI |

Cùng ví dụ viết lại theo hành vi:

```gherkin
Given giỏ hàng có sản phẩm trị giá 500.000 VND
When khách áp mã giảm giá GIAM10
Then tổng tiền phải trả là 450.000 VND
```

Nhận định: giá trị cốt lõi của BDD nằm ở **cuộc trò chuyện** tạo ra ví dụ, không nằm ở công cụ. Nếu đội không có cuộc trò chuyện đó, lớp Gherkin chỉ thêm chi phí bảo trì (step definition, glue code) mà không thêm giá trị giao tiếp.

### TDD bị bỏ giữa chừng

Minh họa: đội áp dụng TDD theo chỉ đạo; sau một tháng, test được viết sau code "cho đủ coverage", nhiều test chỉ kiểm mock được gọi.

Nhận định: TDD là kỹ thuật thiết kế của developer, tester khó áp đặt từ ngoài. Vai trò hợp lý của QA là review chất lượng unit test (test có kiểm hành vi hay chỉ kiểm cài đặt) và đưa test case biên, tiêu cực vào thảo luận, thay vì đếm coverage.

### Chọn cách nào

| Tình huống | Gợi ý (nhận định) |
|---|---|
| Logic tính toán phức tạp: lãi suất, phí, khuyến mãi chồng nhau | TDD ở mức component; thêm vài acceptance test cho quy tắc nghiệp vụ chính |
| Yêu cầu hay hiểu lệch giữa business và dev | ATDD với specification workshop; định dạng AC chọn theo story |
| Business thật sự đọc và duyệt kịch bản, có người duy trì thư viện step | BDD với công cụ chạy Gherkin |
| Đội nhỏ, PO không tham gia viết ví dụ | ATDD nhẹ: ví dụ viết trong story, test tự động viết thẳng bằng code |
| Hệ thống cần bằng chứng tuân thủ cho kiểm toán | BDD hoặc ATDD có thể đóng vai executable requirements và truy vết từ yêu cầu tới test |

## Ví dụ thực tế

Bối cảnh giả định: "Chợ A" thêm quy tắc "miễn phí vận chuyển cho đơn từ 300.000 VND, trừ hàng cồng kềnh".

**Specification workshop (ATDD, 30 phút)**: PO, một developer, một tester. Tester dùng boundary value và hỏi:

- 300.000 VND đúng bằng ngưỡng có được miễn phí không? (PO: có)
- Ngưỡng tính trước hay sau mã giảm giá? (PO: sau giảm giá; câu hỏi này chưa ai nghĩ tới)
- Đơn có cả hàng thường và hàng cồng kềnh? (PO: chỉ tính phí phần cồng kềnh)

**Kịch bản BDD rút ra**:

```gherkin
Feature: Miễn phí vận chuyển theo giá trị đơn

  Scenario Outline: Ngưỡng miễn phí tính sau giảm giá
    Given giỏ hàng chỉ có hàng thường trị giá <tạm_tính> VND
    And khách áp mã giảm <giảm> VND
    When khách xem phí vận chuyển
    Then phí vận chuyển là <phí> VND

    Examples:
      | tạm_tính | giảm   | phí    |
      | 300000   | 0      | 0      |
      | 299999   | 0      | 30000  |
      | 320000   | 30000  | 30000  |

  Scenario: Hàng cồng kềnh vẫn tính phí dù đơn vượt ngưỡng
    Given giỏ hàng có hàng thường trị giá 400.000 VND
    And giỏ hàng có một tủ lạnh thuộc nhóm hàng cồng kềnh
    When khách xem phí vận chuyển
    Then chỉ tủ lạnh bị tính phí vận chuyển
```

**TDD bên dưới**: developer viết unit test cho hàm `tinhPhiVanChuyen` trước, gồm các giá trị biên và trường hợp giỏ hàng hỗn hợp, rồi mới cài đặt. Acceptance test ở trên chạy qua API, không qua UI.

**Kết quả**: câu hỏi "trước hay sau giảm giá" được trả lời trước khi viết dòng code nào; nếu phát hiện ở system test, cả logic lẫn test đều phải làm lại.

## Lỗi hay gặp / hiểu nhầm

- **"BDD là dùng Cucumber."** Syllabus định nghĩa BDD qua cách mô tả hành vi bằng ngôn ngữ tự nhiên dễ hiểu cho các bên liên quan (mục 2.1.3); công cụ chỉ là phương tiện.
- **"ATDD bắt buộc tự động."** Test case của ATDD có thể chạy thủ công hoặc tự động (mục 4.5.3).
- **"TDD là viết unit test."** TDD là viết test trước, rồi code, rồi refactor (mục 2.1.3); viết unit test sau code không phải TDD.
- **"Acceptance test nên phủ thêm những gì story chưa nói."** Test không nên vượt ra ngoài story (mục 4.5.3); thiếu thì bổ sung vào story trước.
- **Một kịch bản kiểm nhiều hành vi.** Syllabus yêu cầu không có hai test case mô tả cùng đặc tính (mục 4.5.3); nhận định: tương tự, một kịch bản nên kiểm một hành vi.

## Câu hỏi tự kiểm

1. Bạn tiếp quản bộ 600 kịch bản Gherkin, chạy 90 phút, PO không đọc. Lãnh đạo hỏi có nên bỏ BDD không. Bạn phân tích và đề xuất thế nào?

<details><summary>Đáp án gợi ý</summary>

Nhận định: trước tiên tách hai câu hỏi: đội có cần **giao tiếp bằng ví dụ** không, và có cần **lớp Gherkin** không. Nếu PO không tham gia, lớp Gherkin chỉ còn là chi phí bảo trì. Đề xuất: giữ những kịch bản mô tả quy tắc nghiệp vụ quan trọng, viết lại theo ngôn ngữ nghiệp vụ và chuyển xuống tầng API; xóa kịch bản trùng lặp hoặc chỉ kiểm UI; thử lại workshop cho story mới trong 2 sprint. Nếu vẫn không có ai ngoài QA đọc, chuyển sang test viết bằng code, giữ ví dụ trong story.

</details>

2. Phân tích kịch bản sau và viết lại: "Given tôi đăng nhập và vào trang sản phẩm và thêm 2 áo vào giỏ When tôi bấm thanh toán và chọn ví và xác nhận Then thấy trang cảm ơn và email được gửi và tồn kho giảm 2".

<details><summary>Đáp án gợi ý</summary>

Vấn đề: Given chứa thao tác thay vì trạng thái; When có nhiều hành động; Then kiểm ba hành vi khác nhau, khi fail khó biết hành vi nào hỏng. Viết lại: tách thành các kịch bản riêng như "Given giỏ hàng có 2 áo và khách đã đăng nhập, When khách thanh toán bằng ví, Then đơn hàng được tạo ở trạng thái đã thanh toán"; kịch bản khác cho email xác nhận và cho trừ tồn kho. Cơ sở: không có hai test case mô tả cùng đặc tính (mục 4.5.3); quy ước một When một hành vi là nhận định.

</details>

3. Đội muốn dùng TDD cho toàn bộ dự án, kể cả màn hình quản trị đơn giản. Bạn góp ý gì?

<details><summary>Đáp án gợi ý</summary>

TDD dẫn dắt code bằng test case thay vì thiết kế chi tiết (mục 2.1.3), có lợi nhất với logic có nhiều nhánh, quy tắc. Nhận định: với màn hình CRUD đơn giản, chi phí viết test trước có thể cao hơn lợi ích; nên ưu tiên TDD cho phần tính toán, quy tắc nghiệp vụ, và dùng vài test API hoặc UI cho phần CRUD. Quyết định nên đến từ developer, vì TDD là kỹ thuật thiết kế của họ.

</details>

4. Trong specification workshop, PO bận nên chỉ gửi story qua tin nhắn. Bạn làm gì để vẫn có lợi ích của ATDD?

<details><summary>Đáp án gợi ý</summary>

Mục 4.5.3 cho phép tester tự tạo test case dựa trên AC, nhưng bước workshop là nơi gỡ chỗ mơ hồ. Nhận định: tester và developer viết trước bộ ví dụ (bảng đầu vào và kết quả, gồm biên và tiêu cực), gửi PO duyệt bất đồng bộ dưới dạng câu hỏi có/không ngắn; câu nào PO không trả lời được trước sprint thì đánh dấu là rủi ro trong planning. Ví dụ đã duyệt trở thành acceptance test.

</details>

5. Developer than: "Acceptance test viết trước mà UI chưa có thì automate kiểu gì?" Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Syllabus mô tả developer tự động hóa test khi cài đặt tính năng (mục 4.5.3), không bắt test phải chạy qua UI. Nhận định: viết acceptance test theo hành vi, chạy ở tầng API hoặc service; khi đó test viết được ngay khi có hợp đồng API. Chỉ vài luồng quan trọng mới cần test UI, và có thể hoàn thiện sau khi UI xong.

</details>

6. Một kiểm toán viên cần bằng chứng mỗi yêu cầu đều đã được kiểm. Đội đang dùng ATDD với test viết bằng code. Bạn cân nhắc có chuyển sang BDD không?

<details><summary>Đáp án gợi ý</summary>

Nhận định: lợi ích của BDD ở đây là kịch bản đọc được bởi người không viết code và có thể làm executable requirements (mục 4.5.3 nói acceptance test trở thành executable requirements khi được tự động hóa). Nhưng nhu cầu thật là truy vết; có thể đạt bằng cách gắn mã yêu cầu vào tên hoặc tag của test hiện có và xuất báo cáo, rẻ hơn viết lại toàn bộ sang Gherkin. Chỉ chuyển nếu kiểm toán viên cần đọc trực tiếp nội dung kiểm.

</details>

7. Đội báo cáo "đã áp dụng TDD" nhưng tỉ lệ lỗi logic không giảm. Phân tích các nguyên nhân có thể có.

<details><summary>Đáp án gợi ý</summary>

Các khả năng (nhận định): test được viết sau code nên không dẫn dắt thiết kế; test kiểm cài đặt (mock được gọi) thay vì hành vi; thiếu ca biên và tiêu cực; lỗi nằm ở hiểu sai yêu cầu, điều TDD không bắt được vì test và code cùng do một người hiểu sai viết ra. Trường hợp cuối cần ATDD hoặc review story có tester (mục 4.5.3, 2.1.5). Cách kiểm: xem lịch sử commit test có đi trước code không, và review mẫu một số unit test.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 2.1.3, 2.1.5, 4.5.2, 4.5.3: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Quy ước ý nghĩa Given/When/Then, phần "Góc nhìn thực chiến", tình huống minh họa và các dòng ghi "nhận định": đánh giá của tác giả, không phải nội dung syllabus.
