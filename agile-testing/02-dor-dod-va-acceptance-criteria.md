# Bài 02: Definition of Ready, Definition of Done và acceptance criteria

Bài này đi sâu vào ba công cụ giữ chất lượng ở mức story: Definition of Ready (DoR), Definition of Done (DoD) và acceptance criteria (AC), kèm một user story mẫu có AC đầy đủ và các quyết định khi những công cụ này không còn được đội tôn trọng.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 20 phút
- **Cập nhật**: 2026-12-25

Bảng so sánh entry criteria và exit criteria, cùng tên gọi DoR và DoD trong Agile, đã có ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md#entry-criteria-và-exit-criteria). Bài này không nhắc lại bảng đó.

## Khái niệm chính

### DoR và DoD trong một dòng

- **DoR**: entry criteria mà user story phải đáp ứng để bắt đầu phát triển và/hoặc test (ISTQB CTFL v4.0, mục 5.1.3).
- **DoD**: exit criteria trong Agile, là metric khách quan của đội cho một hạng mục có thể release (mục 5.1.3).

Hai điểm từ syllabus đáng dùng khi thiết kế DoR, DoD:

- Entry criteria không đạt thì hoạt động có khả năng khó hơn, tốn thời gian và chi phí hơn, rủi ro hơn (mục 5.1.3). Đây là lý lẽ chính khi bảo vệ DoR trước áp lực "cứ làm đi".
- Exit criteria gồm hai loại: thước đo độ kỹ (coverage, số defect chưa xử lý, defect density, số test fail) và tiêu chí có/không (đã chạy hết test theo kế hoạch, đã làm static testing, mọi defect đã báo cáo, mọi regression test đã tự động hóa) (mục 5.1.3).

Syllabus không đưa danh mục DoR hay DoD chuẩn. Bảng dưới là ví dụ của tác giả (nhận định), chia theo loại tiêu chí của mục 5.1.3:

| | Ví dụ mục trong DoR | Ví dụ mục trong DoD |
|---|---|---|
| Có/không | Story có AC test được; phụ thuộc bên ngoài đã xác định; có thiết kế UI nếu story có giao diện | Code đã review; AC đều có test đạt; test regression mới đã vào CI; không còn defect mức cao mở |
| Thước đo | Story ước lượng được và vừa một iteration | Coverage unit test của phần thay đổi không giảm; thời gian phản hồi API trong ngưỡng đã thống nhất |

### User story: 3C và INVEST

ISTQB CTFL v4.0, mục 4.5.1:

| Khái niệm | Nội dung |
|---|---|
| 3C | **Card** (phương tiện mô tả story), **Conversation** (giải thích phần mềm được dùng thế nào, nói hoặc ghi lại), **Confirmation** (acceptance criteria) |
| Định dạng phổ biến | "As a [role], I want [goal], so that I can [business value]", tiếp theo là AC |
| INVEST | Independent, Negotiable, Valuable, Estimable, Small, Testable |
| Góc nhìn khi viết chung | Business, development, testing |

Cùng mục: nếu một bên liên quan không biết test story thế nào, có thể story chưa đủ rõ, không phản ánh giá trị với họ, hoặc họ chỉ cần được hỗ trợ test. Đây là tín hiệu tester nên dùng trong refinement.

Mục 3.1 bổ sung: tester, đại diện nghiệp vụ và developer cùng làm example mapping, viết story chung và backlog refinement để story đáp ứng tiêu chí như DoR; tester dùng kỹ thuật review để bảo đảm story đầy đủ, dễ hiểu và có AC test được.

### Acceptance criteria

Một dòng định nghĩa: điều kiện mà phần cài đặt của story phải đáp ứng để được các bên liên quan chấp nhận; có thể xem là test condition mà test phải thực thi (ISTQB CTFL v4.0, mục 4.5.2).

AC được dùng để (mục 4.5.2): xác định phạm vi story; đạt đồng thuận giữa các bên; mô tả cả kịch bản tích cực và tiêu cực; làm cơ sở cho acceptance testing của story; giúp lập kế hoạch và ước lượng chính xác.

| Định dạng (mục 4.5.2) | Hình thức | Hợp khi (nhận định) |
|---|---|---|
| Scenario-oriented | Given/When/Then như trong BDD | Luồng có trình tự, trạng thái thay đổi theo bước |
| Rule-oriented | Danh sách kiểm tra dạng gạch đầu dòng, hoặc bảng ánh xạ đầu vào và đầu ra | Quy tắc nghiệp vụ nhiều tổ hợp, ví dụ biểu phí |
| Tùy chỉnh | Định dạng riêng của đội | Được phép nếu AC rõ ràng, không mơ hồ |

```mermaid
flowchart LR
    S["Story trong backlog"] --> RF["Refinement<br/>3C, INVEST, viết AC"]
    RF --> DOR{"Đạt DoR?"}
    DOR -- "chưa" --> RF
    DOR -- "đạt" --> DEV["Phát triển và test<br/>theo AC"]
    DEV --> DOD{"Đạt DoD?"}
    DOD -- "chưa" --> DEV
    DOD -- "đạt" --> REL["Có thể release"]
```

## Góc nhìn thực chiến

Các tình huống là minh họa giả định; phần phân tích là nhận định.

### DoD treo trên wiki, không ai đọc

Minh họa: DoD của một đội ngân hàng số có 14 mục, viết từ hai năm trước. Hỏi ngẫu nhiên ba developer, không ai kể được quá 3 mục. Story vẫn được đóng khi "dev xong, tester bấm qua".

Nguyên nhân thường gặp:

| Nguyên nhân | Dấu hiệu | Hướng xử lý |
|---|---|---|
| DoD quá dài, nhiều mục không kiểm được | Mục kiểu "code sạch", "tài liệu đầy đủ" | Rút về 5 đến 7 mục, mỗi mục trả lời được có/không hoặc đo được |
| Không có điểm kiểm tự động | Mọi mục dựa vào trí nhớ | Đưa mục kiểm được vào pipeline (test đạt, coverage, quét bảo mật) và mẫu pull request |
| DoD không đổi khi đội đổi | Mục về công cụ đã bỏ vẫn còn | Xem lại DoD trong retrospective mỗi quý |
| Không có hậu quả khi bỏ qua | Story thiếu mục vẫn được tính vào velocity | Story chưa đạt DoD không được tính hoàn thành; PO là người giữ |

### DoR thành cổng gác quan liêu

Minh họa: tester kiên quyết không nhận story thiếu một mục DoR, kể cả story sửa chữ trên nút bấm. Đội bắt đầu coi QA là người gây cản trở.

Nhận định: DoR là công cụ giảm rủi ro, không phải luật. Mức độ áp dụng nên tỉ lệ với rủi ro của story. Một cách làm là chia DoR thành phần bắt buộc (AC test được, phụ thuộc đã rõ) và phần khuyến nghị; story nhỏ, rủi ro thấp chỉ cần phần bắt buộc.

### AC quá chi tiết hoặc quá mơ hồ

| Kiểu AC | Ví dụ | Vấn đề |
|---|---|---|
| Mơ hồ | "Chuyển khoản nhanh và an toàn" | Không ai kiểm được; mỗi người hiểu một kiểu |
| Thiết kế UI trá hình | "Nút màu xanh #1A73E8 nằm cách lề 16px" | Khóa thiết kế vào story, khó đổi; không nói về hành vi |
| Đúng mức | "Số tiền vượt hạn mức ngày thì giao dịch bị từ chối và hiển thị hạn mức còn lại" | Kiểm được, nói về hành vi và giá trị |

Nhận định: AC tốt mô tả **hành vi quan sát được** và đủ để phân biệt đúng sai, không mô tả cách cài đặt. Syllabus cũng lưu ý test không nên vượt ra ngoài story (mục 4.5.3); AC cũng vậy.

## Ví dụ thực tế

Bối cảnh giả định: ứng dụng ngân hàng "Ngân hàng B", story chuyển khoản theo hạn mức.

**User story**

> As a khách hàng cá nhân, I want đặt hạn mức chuyển khoản mỗi ngày cho tài khoản của mình, so that I can giới hạn thiệt hại nếu điện thoại bị chiếm quyền.

**Câu hỏi tester đặt ra ở refinement** (dẫn tới AC):

- Hạn mức tính theo ngày lịch hay 24 giờ trượt? (PO: ngày lịch, theo giờ Việt Nam)
- Tăng hạn mức có hiệu lực ngay không? (PO: tăng phải chờ 24 giờ, giảm có hiệu lực ngay; đây là quy tắc chống gian lận)
- Chuyển khoản giữa hai tài khoản của chính mình có tính vào hạn mức không? (PO: không)

**AC dạng rule-oriented** (bảng):

| # | Điều kiện | Kết quả mong đợi |
|---|---|---|
| AC1 | Đặt hạn mức trong khoảng 1.000.000 đến 500.000.000 VND | Lưu thành công |
| AC2 | Đặt hạn mức ngoài khoảng trên | Từ chối, hiển thị khoảng hợp lệ |
| AC3 | Giảm hạn mức | Có hiệu lực ngay |
| AC4 | Tăng hạn mức | Có hiệu lực sau 24 giờ; trong thời gian chờ áp dụng hạn mức cũ |
| AC5 | Tổng chuyển khoản trong ngày cộng giao dịch mới vượt hạn mức | Từ chối, hiển thị hạn mức còn lại |
| AC6 | Chuyển giữa hai tài khoản cùng chủ | Không tính vào hạn mức |
| AC7 | Sang ngày mới (00:00 giờ Việt Nam) | Tổng đã dùng về 0 |

**Một AC viết lại dạng scenario-oriented** (AC5):

```gherkin
Scenario: Từ chối giao dịch vượt hạn mức ngày
  Given hạn mức ngày là 20.000.000 VND
  And hôm nay khách đã chuyển 18.000.000 VND sang tài khoản người khác
  When khách chuyển 3.000.000 VND sang tài khoản người khác
  Then giao dịch bị từ chối
  And ứng dụng hiển thị hạn mức còn lại là 2.000.000 VND
```

**Kiểm theo DoR trước khi nhận vào sprint**: AC test được (đạt); phụ thuộc vào dịch vụ chống gian lận đã xác định (đạt); quy tắc múi giờ đã chốt (đạt). Kỹ thuật thiết kế test như boundary value cho AC1, AC2, AC5 xem ở [test-design-katas, kata 01](../test-design-katas/kata-01-phan-vung-tuong-duong-gia-tri-bien.md); AC4 có trạng thái chờ hợp với [kata 03](../test-design-katas/kata-03-chuyen-trang-thai.md).

## Lỗi hay gặp / hiểu nhầm

- **"AC chỉ cần luồng thành công."** AC cần mô tả cả kịch bản tích cực và tiêu cực (mục 4.5.2).
- **"AC là việc của PO."** AC thường là kết quả của Conversation giữa các bên (mục 4.5.2, 4.5.1).
- **"DoD giống nhau cho mọi đội."** Nhận định: DoD là thỏa thuận của từng đội, phản ánh rủi ro và năng lực của đội đó.
- **"Đạt DoD nghĩa là không còn lỗi."** DoD là exit criteria; syllabus còn chấp nhận dừng test khi hết thời gian, ngân sách nếu các bên đã chấp nhận rủi ro (mục 5.1.3).
- **"Gherkin bắt buộc cho AC."** Rule-oriented và định dạng tùy chỉnh đều hợp lệ (mục 4.5.2).

## Câu hỏi tự kiểm

1. Đội của bạn có DoD 15 mục nhưng story vẫn đóng khi thiếu nhiều mục. Scrum Master nhờ bạn "làm DoD được tôn trọng". Bạn làm gì, theo thứ tự nào?

<details><summary>Đáp án gợi ý</summary>

Nhận định: (1) Đo hiện trạng: lấy 10 story gần nhất, đếm mục nào hay bị bỏ. (2) Rút gọn DoD, mỗi mục phải kiểm được có/không hoặc đo được, đúng hai loại exit criteria ở mục 5.1.3. (3) Tự động hóa mục kiểm được (pipeline, mẫu pull request). (4) Thống nhất với PO rằng story chưa đạt DoD không tính hoàn thành. (5) Xem lại DoD trong retrospective. Làm thứ tự này vì đổi luật trước khi có dữ liệu thường bị coi là áp đặt.

</details>

2. PO muốn kéo một story chưa có AC vào sprint vì "khách hàng lớn đang chờ". Bạn cân nhắc thế nào?

<details><summary>Đáp án gợi ý</summary>

Syllabus nêu entry criteria không đạt thì hoạt động có khả năng khó hơn, tốn kém và rủi ro hơn (mục 5.1.3); AC còn là cơ sở ước lượng (mục 4.5.2). Nhận định: không nên từ chối thẳng; đề xuất dành 30 phút ngay trong planning để viết AC tối thiểu cùng PO và developer, hoặc nhận story với cam kết rủi ro được ghi lại và phạm vi nhỏ nhất có giá trị. Quyết định chấp nhận rủi ro thuộc về PO, nhưng tester phải nói rõ rủi ro đó.

</details>

3. Phân tích nguyên nhân: một story đạt mọi AC nhưng khách hàng vẫn từ chối ở buổi demo.

<details><summary>Đáp án gợi ý</summary>

Các khả năng: AC chỉ phản ánh góc nhìn developer, thiếu góc nhìn business (mục 4.5.1 yêu cầu ba góc nhìn); AC chỉ có luồng tích cực; story không phản ánh giá trị thật của người dùng (dấu hiệu "không biết test thế nào" ở mục 4.5.1). Đây là trường hợp đạt verification nhưng không đạt validation. Nhận định: mời đại diện nghiệp vụ vào viết AC, hoặc demo sớm bản dở dang giữa sprint để phát hiện lệch sớm.

</details>

4. Một developer viết AC: "Trang tải dưới 2 giây và hiển thị đúng dữ liệu". Bạn góp ý thế nào?

<details><summary>Đáp án gợi ý</summary>

AC phải rõ ràng, không mơ hồ (mục 4.5.2). "Đúng dữ liệu" không kiểm được; "dưới 2 giây" thiếu điều kiện (mạng nào, bao nhiêu dữ liệu, phân vị nào). Nhận định: tách thành AC chức năng cụ thể (hiển thị 20 giao dịch gần nhất, sắp theo thời gian giảm dần) và một tiêu chí phi chức năng có điều kiện đo rõ, hoặc đưa ngưỡng hiệu năng chung vào DoD thay vì lặp lại ở từng story.

</details>

5. Đội tranh luận nên viết AC bằng Gherkin cho mọi story hay không. Bạn đề xuất thế nào?

<details><summary>Đáp án gợi ý</summary>

Syllabus cho phép scenario-oriented, rule-oriented hoặc định dạng tùy chỉnh miễn rõ ràng (mục 4.5.2). Nhận định: chọn theo bản chất story. Quy tắc nhiều tổ hợp (biểu phí, hạn mức) đọc dễ hơn ở dạng bảng; luồng nhiều bước có trạng thái hợp Given/When/Then. Ép Gherkin cho mọi thứ dễ sinh kịch bản dài và trùng lặp; chỉ bắt buộc Gherkin khi đội thực sự tự động hóa kịch bản đó.

</details>

6. Tester trong đội bị phàn nàn là "cầm DoR làm khó mọi người". Bạn cân bằng giữa bảo vệ chất lượng và tốc độ thế nào?

<details><summary>Đáp án gợi ý</summary>

Nhận định: áp DoR theo mức rủi ro. Chia DoR thành phần bắt buộc tối thiểu (AC test được, phụ thuộc đã rõ) và phần khuyến nghị; story rủi ro thấp chỉ cần phần bắt buộc. Khi chặn một story, luôn nêu rủi ro cụ thể và đề xuất cách gỡ, thay vì chỉ trích dẫn quy định. Theo dõi số story bị mang sang sprint sau do thiếu thông tin để chứng minh DoR có ích.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 3.1, 4.5.1, 4.5.2, 4.5.3, 5.1.3: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Ví dụ mục DoR, DoD, phần "Góc nhìn thực chiến", tình huống minh họa và các dòng ghi "nhận định": đánh giá của tác giả, không phải nội dung syllabus.
