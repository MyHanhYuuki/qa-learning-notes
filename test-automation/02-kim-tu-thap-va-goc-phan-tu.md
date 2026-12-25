# Bài 02: Test pyramid và testing quadrants

Bài này dùng hai mô hình của syllabus, test pyramid và testing quadrants, như công cụ để đặt chiến lược automation cho một đội: phân bổ test theo tầng, kiểm tra loại test nào đang bị bỏ sót, và nhận ra khi nào nên lệch khỏi mô hình.

- **Cấp độ**: trung bình đến nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 20 phút
- **Cập nhật**: 2026-12-25

Phần so sánh pyramid với testing trophy và mô hình "cây kem ốc quế" có ở [modern-testing-practices, mục 1](../modern-testing-practices/README.md#1-test-pyramid-và-testing-trophy); test level và test type ở [qa-fundamentals Bài 03](../qa-fundamentals/03-cap-do-va-loai-kiem-thu.md). Bài này không nhắc lại.

## Khái niệm chính

### Test pyramid

ISTQB CTFL v4.0, mục 5.1.6: test pyramid là mô hình cho thấy các test có thể có độ chi tiết (granularity) khác nhau; mô hình hỗ trợ đội trong test automation và phân bổ công sức test.

| Đặc tính (mục 5.1.6) | Tầng đáy | Tầng đỉnh |
|---|---|---|
| Granularity | Cao: kiểm một phần chức năng nhỏ | Thấp: kiểm một phần chức năng lớn |
| Isolation (mức phụ thuộc vào phần khác của hệ thống) | Cao | Thấp |
| Thời gian chạy | Nhanh | Chậm hơn |
| Số lượng cần để đạt coverage hợp lý | Nhiều | Ít |

```mermaid
block-beta
    columns 5
    space:2 E2E["E2E / UI<br/>ít test, chậm hơn"] space:2
    space INT["Integration / service"]:3 space
    UNIT["Unit (component)<br/>nhiều test, nhanh, cô lập cao"]:5
```

*Hình: test pyramid ba tầng theo mô hình phổ biến; độ rộng tầng chỉ thể hiện "đáy nhiều, đỉnh ít", không phải tỉ lệ chuẩn.*

Số tầng và tên tầng có thể khác nhau (mục 5.1.6):

| Mô hình | Các tầng (từ đáy lên) |
|---|---|
| Bản gốc (Cohn 2009) | Unit tests, service tests, UI tests |
| Mô hình phổ biến khác | Unit (component) tests, integration (component integration) tests, end-to-end tests |
| Tùy chỉnh | Có thể dùng các test level khác (mục 2.2.1) |

### Testing quadrants

ISTQB CTFL v4.0, mục 5.1.7: testing quadrants do Brian Marick định nghĩa, nhóm test level với test type, hoạt động, kỹ thuật và work product phù hợp trong Agile. Mô hình giúp test management bảo đảm mọi test type và test level cần thiết đều có trong SDLC, hiểu rằng có test type liên quan tới test level này hơn level khác, và là cách mô tả test type cho mọi bên liên quan.

Hai trục: **business facing** hay **technology facing**; **support the team** (dẫn dắt phát triển) hay **critique the product** (đo hành vi so với kỳ vọng).

| | Support the team | Critique the product |
|---|---|---|
| **Business facing** | **Q2**: functional test, example, user story test, user experience prototype, API testing, simulation. Kiểm AC; thủ công hoặc tự động | **Q3**: exploratory testing, usability testing, user acceptance testing. Hướng người dùng; thường thủ công |
| **Technology facing** | **Q1**: component test, component integration test. Nên tự động và đưa vào CI | **Q4**: smoke test, non-functional test (trừ usability). Thường tự động |

Nguồn bảng: ISTQB CTFL v4.0, mục 5.1.7.

```mermaid
quadrantChart
    title Testing quadrants theo ISTQB CTFL v4.0 muc 5.1.7
    x-axis Support the team --> Critique the product
    y-axis Technology facing --> Business facing
    quadrant-1 Q3 exploratory, usability, UAT
    quadrant-2 Q2 functional, story test, API
    quadrant-3 Q1 component, integration
    quadrant-4 Q4 smoke, non-functional
```

Lưu ý khi đọc sơ đồ: `quadrantChart` của Mermaid đánh số ô theo vị trí (ô 1 ở góc trên phải), khác với cách đánh số Q1 đến Q4 của Marick; nhãn trong ô đã ghi đúng tên Q theo syllabus.

### Hai mô hình bổ sung cho nhau

Nhận định: pyramid trả lời "bao nhiêu test ở mỗi tầng automation", quadrants trả lời "đã đủ loại test chưa". Một đội có pyramid đẹp (nhiều unit test, ít E2E) vẫn có thể bỏ trống Q3 (không exploratory) và Q4 (không test hiệu năng). Ngược lại, quadrants không nói gì về tỉ lệ; pyramid làm việc đó.

## Góc nhìn thực chiến

Các tình huống là minh họa giả định; phần phân tích và mọi con số là nhận định.

### Đặt chiến lược automation cho đội

Một quy trình đã dùng được trong nhiều bối cảnh (nhận định):

1. **Vẽ hiện trạng**: đếm test tự động theo tầng và thời gian chạy từng tầng; điền các hoạt động hiện có vào bốn quadrant. Ô trống là câu hỏi đầu tiên cần trả lời.
2. **Lập bản đồ rủi ro**: rủi ro nào nằm ở logic (bắt ở unit), ở hợp đồng giữa dịch vụ (bắt ở integration, API), ở luồng người dùng (bắt ở E2E, exploratory), ở đặc tính phi chức năng (Q4).
3. **Chọn tầng thấp nhất bắt được rủi ro**: mỗi rủi ro gán cho tầng rẻ nhất phát hiện được nó; E2E chỉ dành cho rủi ro thật sự cần hệ thống đầy đủ.
4. **Phân vai**: developer sở hữu Q1, cùng tester làm Q2; tester dẫn Q3; Q4 cần người có kỹ năng chuyên biệt hoặc công cụ riêng.
5. **Đặt ngân sách thời gian cho pipeline**: ví dụ tầng chặn merge dưới 10 phút; vượt ngân sách thì phải đẩy test xuống tầng thấp hơn hoặc chuyển sang chạy theo lịch.
6. **Xem lại mỗi quý** cùng số đo: lỗi lọt ra production thuộc rủi ro nào, lẽ ra tầng nào phải bắt.

### Khi lệch khỏi pyramid là hợp lý

| Bối cảnh | Hình dạng hợp lý (nhận định) | Lý do |
|---|---|---|
| Ứng dụng chủ yếu ghép nối dịch vụ bên ngoài, ít logic riêng | Dày ở tầng integration, API | Rủi ro nằm ở chỗ nối, unit test với mock không bắt được |
| Hệ thống cũ không có unit test, code khó tách | Tạm thời nhiều test API, E2E làm lưới an toàn | Cần lưới an toàn trước khi refactor để thêm unit test |
| Thư viện tính toán, engine định giá | Rất dày ở unit, gần như không có UI test | Rủi ro nằm hoàn toàn ở logic |
| Ứng dụng nhiều giao diện, ít logic | Thêm visual regression và exploratory | Rủi ro nằm ở hiển thị, khó kiểm bằng assertion |

Nhận định: mô hình là công cụ suy nghĩ, không phải tỉ lệ bắt buộc. Câu hỏi cần trả lời được là "vì sao hình dạng của chúng ta như vậy", không phải "đã đúng tỉ lệ 70/20/10 chưa".

### Minh họa: cây kem ốc quế ở một đội ví điện tử

Minh họa: đội có 40 unit test, 60 test API, 650 test UI; pipeline 70 phút; 1 trong 4 lần chạy có test UI đỏ ngẫu nhiên. Phân tích 650 test UI cho thấy khoảng 400 test chỉ kiểm quy tắc nghiệp vụ (hạn mức, phí), dùng UI làm đường vào.

Hướng xử lý: chuyển 400 test quy tắc xuống tầng API (nhanh hơn, ổn định hơn); thương lượng với developer thêm unit test cho hàm tính phí; giữ khoảng 50 test UI cho luồng người dùng quan trọng. Pipeline chặn merge giảm xuống dưới 15 phút, phần UI còn lại chạy song song.

## Ví dụ thực tế

Bối cảnh giả định: "Chợ A" chuẩn bị ra mắt tính năng "flash sale" (giá giảm sâu trong 30 phút, số lượng giới hạn).

**Phân bổ theo pyramid**:

| Tầng | Ví dụ test | Rủi ro được bắt |
|---|---|---|
| Unit | Hàm tính giá flash sale theo khung giờ; quy tắc mỗi khách mua tối đa 2 sản phẩm | Sai logic giá, sai biên thời gian |
| Integration, API | Đặt hàng qua API khi còn 1 sản phẩm; hai yêu cầu đồng thời cho sản phẩm cuối cùng | Bán vượt tồn kho, lỗi giữa dịch vụ đơn hàng và kho |
| End-to-end | Một luồng: khách thấy đồng hồ đếm ngược, mua thành công, nhận xác nhận | Các phần ghép lại chạy được trên giao diện thật |

**Kiểm theo quadrants**:

| Quadrant | Hoạt động đã có | Khoảng trống phát hiện |
|---|---|---|
| Q1 | Unit test, integration test trong CI | |
| Q2 | Acceptance test API theo AC của story | |
| Q3 | | Chưa có exploratory: thêm session "khách bấm mua liên tục, mất mạng giữa chừng, mở hai thiết bị" |
| Q4 | Smoke test sau deploy | Chưa có load test cho 30 phút cao điểm: thêm test hiệu năng với lưu lượng dự kiến |

Kết quả: pyramid một mình sẽ cho cảm giác "đã đủ test"; quadrants chỉ ra hai rủi ro lớn nhất của flash sale (tải và hành vi người dùng bất thường) chưa được kiểm.

## Lỗi hay gặp / hiểu nhầm

- **"Pyramid quy định tỉ lệ cố định."** Syllabus chỉ nói tầng thấp cần nhiều test hơn, tầng cao ít hơn, và số tầng, tên tầng có thể khác (mục 5.1.6); không có tỉ lệ chuẩn.
- **"Quadrants là thứ tự thực hiện Q1 rồi Q2..."** Nhận định: số thứ tự chỉ để gọi tên, không phải trình tự; các quadrant diễn ra song song trong iteration.
- **"Q3 không cần vì đã có automation."** Syllabus xếp exploratory, usability, UAT vào Q3, hướng người dùng và thường thủ công (mục 5.1.7).
- **"Smoke test là business facing."** Syllabus xếp smoke test vào Q4, technology facing, critique the product (mục 5.1.7).
- **"API testing chỉ là technology facing."** Syllabus xếp API testing vào Q2, business facing, support the team (mục 5.1.7).

## Câu hỏi tự kiểm

1. Bạn được giao đặt chiến lược automation cho một đội mới gồm 5 developer, 1 tester, sản phẩm là cổng thanh toán. Bạn bắt đầu từ đâu và vì sao?

<details><summary>Đáp án gợi ý</summary>

Nhận định: bắt đầu từ bản đồ rủi ro, không từ công cụ. Với cổng thanh toán, rủi ro lớn nằm ở logic tiền (unit), hợp đồng với ngân hàng và đối tác (integration, API, contract), và đặc tính phi chức năng như hiệu năng, bảo mật (Q4). Dùng pyramid để đặt phần lớn test tự động ở unit và API (mục 5.1.6), dùng quadrants để chắc không bỏ trống Q3 và Q4 (mục 5.1.7). Với 1 tester và 5 developer, developer phải sở hữu Q1 và cùng làm Q2; tester tập trung vào chiến lược, Q3 và điều phối Q4.

</details>

2. Pipeline của đội chạy 80 phút, 85% thời gian nằm ở test UI. Phân tích và đề xuất.

<details><summary>Đáp án gợi ý</summary>

Đây là dấu hiệu tầng đỉnh quá dày; test tầng cao chậm hơn và chỉ cần ít (mục 5.1.6). Nhận định: phân loại test UI theo rủi ro chúng kiểm; test chỉ kiểm quy tắc nghiệp vụ thì chuyển xuống API hoặc unit; test trùng lặp thì xóa; giữ ít test UI cho luồng người dùng quan trọng. Ngắn hạn: song song hóa, tách tầng chặn merge và tầng chạy theo lịch. Đo lại thời gian và tỉ lệ đỏ giả sau mỗi bước.

</details>

3. Một developer nói: "Ứng dụng của mình chủ yếu gọi API bên thứ ba, viết unit test với mock thì vô nghĩa." Bạn có đồng ý không?

<details><summary>Đáp án gợi ý</summary>

Nhận định: đồng ý một phần. Syllabus cho phép số tầng và tên tầng khác nhau (mục 5.1.6); với ứng dụng chủ yếu là ghép nối, rủi ro nằm ở chỗ nối nên tầng integration nên dày hơn. Nhưng phần logic riêng (ánh xạ dữ liệu, xử lý lỗi, retry) vẫn nên có unit test. Thêm contract test hoặc service virtualization để test integration ổn định mà không phụ thuộc bên thứ ba lúc nào cũng sẵn sàng.

</details>

4. Đội có pyramid "đẹp" nhưng vẫn liên tục bị khách phàn nàn về trải nghiệm khó dùng và chậm. Dùng quadrants để phân tích.

<details><summary>Đáp án gợi ý</summary>

Pyramid chỉ nói về phân bổ test automation; khiếu nại nằm ở Q3 (usability, exploratory, hướng người dùng) và Q4 (non-functional như hiệu năng) (mục 5.1.7). Nhận định: điền hoạt động hiện có vào bốn quadrant sẽ thấy Q3, Q4 trống. Đề xuất exploratory và usability session định kỳ, đo hiệu năng trong pipeline hoặc theo lịch, và đưa ngưỡng hiệu năng vào DoD.

</details>

5. Bạn cần giải thích chiến lược test cho PO không có nền tảng kỹ thuật. Bạn dùng mô hình nào và trình bày ra sao?

<details><summary>Đáp án gợi ý</summary>

Quadrants phù hợp hơn vì syllabus nêu nó là cách mô tả test type cho mọi bên liên quan, gồm cả đại diện nghiệp vụ (mục 5.1.7). Nhận định: trình bày hai ô business facing trước (Q2: AC của story được kiểm thế nào; Q3: exploratory và UAT), sau đó nói ngắn về Q1, Q4 như "lưới an toàn kỹ thuật". Pyramid dùng khi bàn với developer về phân bổ công sức automation.

</details>

6. Hệ thống cũ 10 năm tuổi, không có unit test, code khó tách. Lãnh đạo muốn "làm đúng pyramid ngay". Bạn đề xuất lộ trình nào?

<details><summary>Đáp án gợi ý</summary>

Nhận định: làm đúng pyramid ngay là không thực tế vì code chưa testable ở mức unit. Lộ trình: (1) dựng lưới an toàn bằng test API và một số E2E cho luồng quan trọng, chấp nhận hình dạng tạm lệch; (2) mỗi lần sửa hay thêm tính năng, tách phần code đó và thêm unit test; (3) khi unit test tăng, xóa dần E2E trùng lặp. Syllabus không đặt tỉ lệ cố định (mục 5.1.6), nên mục tiêu là hướng đi theo thời gian, đo bằng thời gian pipeline và lỗi regression lọt ra.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 5.1.6, 5.1.7 (và 2.2.1 được 5.1.6 dẫn chiếu): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Quy trình đặt chiến lược, bảng "khi lệch khỏi pyramid", phần "Góc nhìn thực chiến", tình huống minh họa và các dòng ghi "nhận định": đánh giá của tác giả, không phải nội dung syllabus.
