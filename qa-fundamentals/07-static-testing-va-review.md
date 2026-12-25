# Bài 07: Static testing và review yêu cầu

Bài này trình bày static testing theo CTFL chương 3: giá trị, khác biệt với dynamic testing, quy trình review, vai trò và loại review; phần thực chiến đi vào review user story và acceptance criteria trong refinement, kèm một checklist dùng được ngay.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Static testing là gì

ISTQB CTFL v4.0.1, mục 3.1: trong static testing, phần mềm không cần chạy. Code, đặc tả, kiến trúc và các work product khác được đánh giá bằng cách xem xét thủ công (review) hoặc bằng công cụ (static analysis). Mục tiêu gồm cải thiện chất lượng, phát hiện defect và đánh giá các đặc tính như readability, completeness, correctness, testability, consistency. Static testing dùng được cho cả verification và validation.

Cũng mục 3.1: tester, đại diện nghiệp vụ (PO, BA) và developer cùng làm example mapping, viết user story chung và backlog refinement để story đạt tiêu chí đã định, ví dụ Definition of Ready. Kỹ thuật review giúp story đầy đủ, dễ hiểu và có acceptance criteria test được. Tester đặt đúng câu hỏi để khám phá, chất vấn và cải thiện story.

| Câu hỏi | Theo syllabus | Mục |
|---|---|---|
| Review được gì? | Gần như mọi work product đọc hiểu được: đặc tả yêu cầu, source code, test plan, test case, product backlog item, test charter, tài liệu dự án, hợp đồng, model | 3.1.1 |
| Static analysis được gì? | Work product có cấu trúc để kiểm theo (model, code, văn bản có cú pháp hình thức) | 3.1.1 |
| Không phù hợp | Thứ khó diễn giải với con người và không nên phân tích bằng công cụ, ví dụ code thực thi của bên thứ ba vì lý do pháp lý | 3.1.1 |

### Giá trị của static testing

Mục 3.1.2:

- Phát hiện defect ở giai đoạn sớm nhất của SDLC, đúng nguyên tắc early testing (xem [Bài 04](04-bay-nguyen-tac-kiem-thu.md)).
- Tìm được defect mà dynamic testing không tìm được: code không bao giờ chạy tới, design pattern không được áp đúng, defect trong work product không thực thi được.
- Kiểm yêu cầu đã ghi có mô tả đúng nhu cầu thật của các bên; tạo hiểu biết chung và cải thiện giao tiếp, vì vậy nên mời nhiều loại bên liên quan.
- Review tốn chi phí, nhưng tổng chi phí dự án thường thấp hơn nhiều so với không review, vì bớt công sửa defect về sau.

### Static testing và dynamic testing

Mục 3.1.3 nêu hai cách bổ sung cho nhau:

| Điểm khác | Static testing | Dynamic testing |
|---|---|---|
| Cách tìm defect | Tìm defect trực tiếp | Gây failure, rồi phân tích để tìm defect |
| Đường đi hiếm | Dễ thấy defect trên nhánh hiếm chạy hoặc khó chạm tới | Khó chạm tới |
| Đối tượng | Cả work product không thực thi được | Chỉ work product thực thi được |
| Đặc tính chất lượng | Đo được đặc tính không phụ thuộc việc chạy code, ví dụ maintainability | Đo được đặc tính phụ thuộc việc chạy code, ví dụ performance efficiency |

Defect dễ hoặc rẻ tìm hơn bằng static testing (mục 3.1.3):

| Nhóm | Ví dụ trong syllabus |
|---|---|
| Defect trong yêu cầu | Không nhất quán, mơ hồ, mâu thuẫn, thiếu, không chính xác, trùng lặp |
| Defect thiết kế | Cấu trúc cơ sở dữ liệu kém hiệu quả, chia module kém |
| Một số defect code | Biến chưa gán giá trị, biến chưa khai báo, code không chạy tới hoặc trùng, độ phức tạp quá cao |
| Lệch chuẩn | Không theo quy ước đặt tên |
| Đặc tả interface sai | Số lượng, kiểu, thứ tự tham số không khớp |
| Một số lỗ hổng bảo mật | Buffer overflow |
| Hở trong coverage test basis | Thiếu test cho một acceptance criterion |

### Quy trình review

Mục 3.2.2: chuẩn ISO/IEC 20246 định nghĩa quy trình review chung, có thể điều chỉnh theo hoàn cảnh; review càng formal thì càng nhiều tác vụ. Work product lớn có thể cần chạy quy trình nhiều lần.

| Hoạt động | Nội dung chính |
|---|---|
| Planning | Định phạm vi: mục đích, work product, đặc tính chất lượng cần đánh giá, vùng tập trung, exit criteria, tài liệu hỗ trợ (chuẩn), công sức, thời hạn |
| Review initiation | Bảo đảm mọi người và mọi thứ sẵn sàng: ai cũng truy cập được work product, hiểu vai trò, có đủ tài liệu |
| Individual review | Mỗi reviewer tự đánh giá, ghi anomaly, đề xuất, câu hỏi; dùng kỹ thuật như checklist-based reviewing, scenario-based reviewing |
| Communication and analysis | Anomaly chưa chắc là defect, nên phân tích và thảo luận; quyết định trạng thái, người phụ trách, hành động; quyết định mức chất lượng và việc theo sau |
| Fixing and reporting | Mỗi defect có defect report để theo dõi sửa; đạt exit criteria thì chấp nhận work product; báo cáo kết quả review |

```mermaid
flowchart LR
    P["Planning: phạm vi, exit criteria"] --> I["Review initiation: sẵn sàng"]
    I --> R["Individual review: ghi anomaly"]
    R --> C["Communication and analysis: anomaly nào là defect"]
    C --> F["Fixing and reporting"]
    F -->|Đạt exit criteria| A["Chấp nhận work product"]
    F -.->|Work product lớn: chạy lại cho phần tiếp| P
```

*Hình: Năm hoạt động của quy trình review chung theo ISO/IEC 20246, tóm tắt bảng trên (CTFL v4.0.1, mục 3.2.2).*

### Vai trò

Mục 3.2.3. Một người có thể giữ nhiều vai trò.

| Vai trò | Trách nhiệm |
|---|---|
| Manager | Quyết định review cái gì, cấp nguồn lực (người, thời gian) |
| Author | Tạo và sửa work product |
| Moderator (facilitator) | Điều hành buổi review hiệu quả: hòa giải, quản lý thời gian, giữ môi trường an toàn để ai cũng nói thẳng |
| Scribe (recorder) | Tổng hợp anomaly, ghi quyết định và anomaly mới trong buổi họp |
| Reviewer | Thực hiện review; có thể là người trong dự án, chuyên gia nghiệp vụ hoặc bên liên quan khác |
| Review leader | Chịu trách nhiệm chung: chọn người tham gia, tổ chức thời gian, địa điểm |

### Loại review

Mục 3.2.4: mức formal phụ thuộc SDLC, độ trưởng thành quy trình, độ quan trọng và phức tạp của work product, yêu cầu pháp lý, nhu cầu audit trail. Một work product có thể review nhiều lần với loại khác nhau, ví dụ informal trước, formal sau.

| Loại | Ai dẫn | Mục tiêu chính | Đặc điểm |
|---|---|---|---|
| Informal review | Không quy định | Phát hiện anomaly | Không theo quy trình định sẵn, không cần output chính thức |
| Walkthrough | Author | Nhiều mục tiêu: đánh giá chất lượng, đào tạo reviewer, đạt đồng thuận, ý tưởng mới, phát hiện anomaly | Individual review trước buổi không bắt buộc |
| Technical review | Moderator | Đạt đồng thuận và ra quyết định về vấn đề kỹ thuật; cũng phát hiện anomaly | Reviewer có chuyên môn kỹ thuật |
| Inspection | Syllabus không quy định; author không được dẫn | Tìm nhiều anomaly nhất | Formal nhất, theo trọn quy trình chung; thu metric để cải tiến; author không được làm review leader hay scribe |

### Yếu tố thành công

Mục 3.2.5 liệt kê: mục tiêu rõ và exit criteria đo được (không bao giờ lấy việc đánh giá người tham gia làm mục tiêu); chọn đúng loại review; review từng phần nhỏ; phản hồi kết quả cho author và các bên; đủ thời gian chuẩn bị; quản lý ủng hộ; review thành văn hóa; đào tạo vai trò; điều phối buổi họp.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Refinement là buổi review nhanh, nên coi như vậy

Trong đội Scrum, rất ít khi có inspection cho user story. Thứ thay thế thực tế là refinement 45–60 phút mỗi tuần, nơi PO trình bày story và cả đội hỏi. Về bản chất đây là walkthrough do author (PO) dẫn. Muốn nó đạt hiệu quả của review, senior thêm những phần còn thiếu của quy trình ở mục 3.2.2 với chi phí thấp nhất:

| Hoạt động (mục 3.2.2) | Cách làm gọn trong refinement |
|---|---|
| Planning | PO chốt danh sách story cho buổi trước 1 ngày; mỗi buổi tối đa 4–5 story (review từng phần nhỏ, mục 3.2.5) |
| Initiation | Link story gửi trong kênh của đội; ghi rõ ai đọc story nào |
| Individual review | Tester đọc trước 20–30 phút, ghi câu hỏi thẳng vào story dưới dạng comment, gắn nhãn theo checklist bên dưới |
| Communication and analysis | Trong buổi, chỉ thảo luận câu hỏi chưa trả lời được bằng comment; quyết định ai trả lời, hạn khi nào |
| Fixing and reporting | Story chỉ vào "Ready" khi các câu hỏi chặn đã đóng; số câu hỏi chặn còn mở là exit criteria của buổi |

Đánh đổi: thêm 20–30 phút đọc trước mỗi tuần cho tester. Đổi lại, buổi refinement không biến thành lần đầu cả đội đọc story, và câu hỏi khó không bị bỏ qua vì hết giờ.

### 2. Câu hỏi làm rõ phải trả lời được bằng một quyết định

**Tình huống minh họa.** Tester gửi PO 15 câu hỏi kiểu "Nếu người dùng nhập sai thì sao?". PO trả lời qua loa vì câu nào cũng mở. Senior viết lại câu hỏi để PO chỉ cần chọn:

| Câu hỏi mở (khó trả lời) | Câu hỏi đóng có đề xuất (dễ quyết) |
|---|---|
| "Mã giảm giá hết hạn thì sao?" | "Mã hết hạn lúc khách đang ở trang thanh toán: (a) chặn khi bấm Đặt hàng và báo lỗi, (b) vẫn cho dùng nếu đã áp trước giờ hết hạn. Đề xuất (a) vì kế toán đối soát theo giờ đặt." |
| "Số điện thoại hợp lệ là gì?" | "Chấp nhận các dạng: `09xxxxxxxx`, `+849xxxxxxxx`, có khoảng trắng? Đề xuất chuẩn hóa về `+84` trước khi lưu." |

Mỗi câu hỏi có ngữ cảnh, các lựa chọn và một đề xuất. PO chọn nhanh, và câu trả lời trở thành acceptance criterion. Đây là cách "đặt đúng câu hỏi để chất vấn và cải thiện story" mà mục 3.1 nói tới.

### 3. Không phải story nào cũng cần review như nhau

Mục 3.2.4 cho phép chọn mức formal theo độ quan trọng và rủi ro. Cách senior phân loại (nhận định):

| Loại story | Cách review |
|---|---|
| Đổi nội dung, màu sắc, vị trí nút | Informal: tester đọc lướt trong refinement |
| Luồng nghiệp vụ mới, nhiều quy tắc | Walkthrough với PO, tester đọc trước theo checklist |
| Tính tiền, phân quyền, dữ liệu cá nhân, yêu cầu pháp lý | Technical review có BA, developer lead, tester và người nghiệp vụ (kế toán, pháp chế); ghi biên bản và người ký xác nhận bảng ví dụ |

Đánh đổi: technical review tốn 4–6 giờ công của nhiều người. Một lỗi công thức tính tiền lọt ra production thường tốn hơn thế nhiều lần (sửa, đối soát, hoàn tiền, xử lý khiếu nại), vì vậy mức formal tỉ lệ với hậu quả, không tỉ lệ với độ dài story.

### 4. Giữ môi trường an toàn

**Tình huống minh họa.** Trong một buổi review, tester đọc to 12 điểm "sai" của story trước cả đội; PO im lặng, buổi sau PO gửi story muộn để tránh bị soi. Mục 3.2.5 nói rõ không bao giờ lấy việc đánh giá người tham gia làm mục tiêu, và moderator phải giữ môi trường an toàn (mục 3.2.3).

Cách senior làm: ghi anomaly vào work product chứ không vào người ("AC3 chưa nói trường hợp mã hết hạn" thay vì "PO quên"); gửi anomaly nhỏ (chính tả, định dạng) qua comment, không mang vào họp; mở đầu buổi bằng điểm tốt của story khi có. Metric review dùng để cải tiến quy trình, không dùng để xếp hạng author.

### 5. Review chính testware của mình

Mục 3.1.1 đưa test case, test plan, test charter vào danh sách work product review được. Senior cho developer hoặc tester khác đọc nhanh bộ test case của tính năng rủi ro cao trước khi chạy: developer thường chỉ ra ngay "case này không bao giờ xảy ra vì API đã chặn" hoặc "thiếu trường hợp cache hết hạn". Đây cũng là cách bắt loại defect "hở trong coverage test basis" của mục 3.1.3.

## Ví dụ: review story "Đổi điểm thưởng lấy voucher"

Bối cảnh giả định: ứng dụng thương mại điện tử, đội Scrum 6 người.

### Story gốc

> Là khách hàng thành viên, tôi muốn đổi điểm thưởng lấy voucher, để được giảm giá ở lần mua sau.
>
> AC1: Khách đổi được điểm lấy voucher.
> AC2: Hệ thống trừ điểm khi đổi.
> AC3: Voucher hiển thị trong ví voucher.
> AC4: Đổi nhanh và dễ dùng.

### Checklist review story và AC

Checklist viết dạng câu hỏi, mỗi mục kiểm được riêng và trực tiếp, không chứa mục kiểm tự động được hoặc quá chung (theo hướng dẫn cho checklist ở mục 4.4.3). Nhóm mục dựa trên đặc tính ở mục 3.1 (completeness, correctness, testability, consistency) và INVEST ở mục 4.5.1; các câu hỏi cụ thể là nhận định.

| # | Nhóm | Câu hỏi |
|---|---|---|
| C1 | Giá trị | Story có nêu vai trò, mục tiêu và giá trị cho vai trò đó không? |
| C2 | Phạm vi | Có ghi rõ phần không thuộc story (out of scope) không? |
| C3 | Đầy đủ | Mỗi AC có cả kịch bản thành công và thất bại không? (mục 4.5.2: AC mô tả cả positive và negative) |
| C4 | Đầy đủ | Có quy tắc nghiệp vụ nào có con số (hạn mức, thời hạn, làm tròn) mà chưa có giá trị cụ thể? |
| C5 | Đầy đủ | Trạng thái trước và sau của dữ liệu (số dư, tồn kho, trạng thái đơn) có được nêu không? |
| C6 | Testability | Có AC nào dùng từ không đo được ("nhanh", "dễ dùng", "thân thiện", "hợp lý") không? |
| C7 | Testability | Có thể viết ít nhất một ví dụ cụ thể (input, output) cho từng AC không? |
| C8 | Nhất quán | AC có mâu thuẫn với nhau, với story khác hoặc với hành vi hiện tại không? |
| C9 | Nhất quán | Thuật ngữ có dùng thống nhất không (ví dụ "điểm", "xu", "point" là một hay ba thứ)? |
| C10 | Lỗi và ngoại lệ | Khi hệ thống phụ thuộc lỗi hoặc chậm (dịch vụ điểm, cổng thanh toán), hành vi là gì? |
| C11 | Đồng thời | Hai thao tác cùng lúc (hai thiết bị, bấm hai lần) xử lý thế nào? |
| C12 | Phân quyền và dữ liệu | Ai được làm, ai không? Có dữ liệu cá nhân hoặc tiền không? |
| C13 | Phi chức năng | Có yêu cầu hiệu năng, bảo mật, khả năng truy cập đo được nếu cần? |
| C14 | Kích thước | Story có ước lượng được và đủ nhỏ để xong trong một sprint không? |
| C15 | Phụ thuộc | Có phụ thuộc vào story, đội hoặc bên thứ ba nào chưa sẵn sàng? |

### Kết quả individual review

| ID | Checklist | Vị trí | Anomaly hoặc câu hỏi | Loại | Đề xuất |
|---|---|---|---|---|---|
| A1 | C4 | AC1 | Tỉ lệ đổi bao nhiêu điểm cho voucher bao nhiêu tiền? Có mức tối thiểu không? | Thiếu | Bảng: 1.000 điểm → voucher 10.000 đ, 5.000 điểm → 60.000 đ; tối thiểu 1.000 điểm |
| A2 | C3 | AC1 | Không đủ điểm thì sao? | Thiếu kịch bản âm | Nút đổi bị vô hiệu, hiển thị số điểm còn thiếu |
| A3 | C5, C11 | AC2 | Trừ điểm trước hay sau khi tạo voucher? Tạo voucher lỗi thì điểm có được hoàn? Bấm hai lần có trừ hai lần? | Thiếu, rủi ro tiền | Trừ điểm và tạo voucher trong một giao dịch; một yêu cầu đổi chỉ xử lý một lần |
| A4 | C4 | AC3 | Voucher có hạn dùng bao lâu? Áp cho ngành hàng nào? | Thiếu | Hạn 30 ngày, áp mọi ngành hàng trừ thẻ cào |
| A5 | C6 | AC4 | "Nhanh và dễ dùng" không đo được | Không test được | Tách: đổi xong trong tối đa 3 lần chạm; phản hồi dưới 2 giây ở 95% yêu cầu, hoặc bỏ khỏi story nếu chưa có mục tiêu |
| A6 | C9 | Toàn story | Màn hình hiện tại gọi là "xu", story gọi "điểm thưởng" | Không nhất quán | Thống nhất một thuật ngữ |
| A7 | C8 | AC2 | Story "Điểm hết hạn cuối năm" đã có: điểm sắp hết hạn có được trừ trước không? | Có thể mâu thuẫn | Trừ điểm sắp hết hạn trước (FIFO) |
| A8 | C2 | Toàn story | Có cho hủy voucher để lấy lại điểm không? | Phạm vi | Ghi out of scope, nếu cần thì story riêng |
| A9 | C10 | AC1 | Dịch vụ điểm không phản hồi thì màn hình hiển thị gì? | Thiếu | Báo lỗi chung, không trừ điểm, cho thử lại |

9 anomaly, trong đó A3 có rủi ro tiền và A5 làm story không test được. Đây đúng là nhóm "defect trong yêu cầu" của mục 3.1.3: thiếu (A1, A2, A4, A9), mơ hồ (A5), không nhất quán (A6), có thể mâu thuẫn (A7).

### Story sau review (AC viết lại)

Dùng hai dạng AC của mục 4.5.2: rule-oriented cho quy tắc, scenario-oriented cho luồng.

| AC | Nội dung |
|---|---|
| AC1 | Bảng đổi: 1.000 điểm → 10.000 đ; 5.000 điểm → 60.000 đ. Dưới 1.000 điểm thì nút đổi bị vô hiệu, hiển thị số điểm còn thiếu |
| AC2 | Given khách có 1.200 điểm, When đổi gói 1.000 điểm, Then số điểm còn 200 và ví có thêm voucher 10.000 đ |
| AC3 | Trừ điểm và tạo voucher thành công hoặc thất bại cùng nhau; bấm đổi nhiều lần cho cùng một yêu cầu chỉ tạo một voucher |
| AC4 | Điểm có hạn sớm hơn được trừ trước |
| AC5 | Voucher hạn 30 ngày kể từ lúc đổi, áp mọi ngành hàng trừ thẻ cào |
| AC6 | Dịch vụ điểm lỗi hoặc quá 5 giây: báo "Chưa đổi được, vui lòng thử lại", không trừ điểm |
| Out of scope | Hủy voucher để lấy lại điểm |

Mỗi AC bây giờ có thể viết ít nhất một ví dụ cụ thể (C7). Thiết kế test từ AC: xem [test-design-techniques, Bài 01](../test-design-techniques/01-tu-yeu-cau-den-test-case.md); cách viết AC và DoR: xem [agile-testing, Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md).

## Lỗi hay gặp

- **Coi review là việc của tester một mình.** Mục 3.1.2 khuyến nghị mời nhiều loại bên liên quan; tester không thay được người kế toán khi review công thức tính tiền.
- **Review khi story đã code xong.** Lúc đó review vẫn có ích nhưng mất phần giá trị lớn nhất là phát hiện sớm (mục 3.1.2).
- **Gọi mọi anomaly là defect.** Mục 3.2.2: anomaly cần phân tích; nhiều anomaly là câu hỏi hoặc đề xuất, không phải lỗi.
- **Checklist quá dài hoặc quá chung.** Mục 4.4.3: checklist không nên chứa mục quá chung hoặc kiểm tự động được, và nên cập nhật theo phân tích defect. Checklist 60 mục thì không ai dùng.
- **Không có exit criteria cho review.** Không biết khi nào story "đủ tốt" thì refinement kéo dài vô tận hoặc kết thúc tùy hứng (mục 3.2.5).
- **Dùng số anomaly để đánh giá author.** Author sẽ né review; mục 3.2.5 cấm đúng điều này.
- **Nhầm walkthrough với inspection.** Walkthrough do author dẫn; inspection thì author không được làm review leader hay scribe (mục 3.2.4).

## Câu hỏi tự kiểm

1. Đội của bạn bỏ qua refinement hai sprint liền vì "gấp quá". Sprint thứ ba, 4 trong 9 story bị trả lại giữa sprint vì hiểu sai yêu cầu. Bạn sẽ đề xuất gì trong retrospective?

<details><summary>Đáp án gợi ý</summary>

Nêu chi phí bằng dữ liệu của chính đội: 4 story bị làm lại, bao nhiêu ngày công mất, so với khoảng 2 giờ refinement mỗi sprint đã cắt. Mục 3.2.1 nêu hậu quả của thiếu phản hồi sớm: làm lại tốn kém, trễ hạn, đổ lỗi.

Đề xuất không phải "quay lại như cũ" mà là bản gọn hơn để đội chấp nhận: refinement 45 phút, tối đa 4 story, tester đọc trước và ghi câu hỏi vào story. Đánh đổi: mất 45 phút cố định, đổi lấy giảm rủi ro làm lại. Đo lại sau 2 sprint (số story trả lại) để đội thấy hiệu quả, thay vì yêu cầu tin.

</details>

2. PO viết AC: "Hệ thống phải xử lý đơn hàng nhanh chóng". Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

"Nhanh chóng" không đo được, nên AC này không test được (checklist C6). Không tự đặt con số thay PO; đưa câu hỏi có lựa chọn: "Thời gian từ khi bấm Đặt hàng đến khi thấy màn hình xác nhận, ở 95% yêu cầu: dưới 2 giây hay dưới 5 giây? Ở tải bao nhiêu đơn mỗi phút?".

Nếu PO chưa có mục tiêu, đề xuất tách khỏi story thành yêu cầu phi chức năng riêng, để story không bị chặn vì một con số chưa ai biết. Đánh đổi: tách ra thì có rủi ro bị quên; ghi vào backlog với người phụ trách.

</details>

3. Một tính năng tính lãi trả góp có công thức mới. PM muốn chỉ review trong refinement như mọi story để kịp lịch. Bạn lập luận thế nào?

<details><summary>Đáp án gợi ý</summary>

Mục 3.2.4: mức formal phụ thuộc độ quan trọng của work product và yêu cầu pháp lý. Công thức tính tiền sai là sai tiền của khách và có thể vi phạm quy định, nên cần technical review có kế toán hoặc nghiệp vụ tài chính, developer lead và tester, kết quả là bảng ví dụ tính tiền được ký xác nhận.

Đánh đổi nói thẳng với PM: thêm khoảng nửa ngày công của 4 người, đổi lấy việc phát hiện lỗi công thức trước khi code. Đề xuất cách giảm chi phí: chỉ review phần công thức và bảng ví dụ, không review cả story; phần giao diện vẫn qua refinement.

</details>

4. Trong buổi review, developer và PO tranh cãi 25 phút về một chi tiết kỹ thuật, 6 story còn lại chưa được xem. Bạn là moderator, bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Moderator chịu trách nhiệm quản lý thời gian (mục 3.2.3). Cắt tranh luận, ghi thành một anomaly mở có người phụ trách và hạn ("Dev lead và PO chốt cách lưu lịch sử trước thứ Năm"), rồi chuyển sang story tiếp theo.

Đánh đổi: story đang tranh cãi chưa "Ready", nhưng 6 story khác được xem. Một vấn đề kỹ thuật cần quyết định thường hợp với technical review nhỏ riêng (mục 3.2.4) hơn là refinement cả đội. Sau buổi, xem lại vì sao vấn đề này không được phát hiện ở bước đọc trước.

</details>

5. Bạn review story và thấy 20 điểm cần hỏi, phần lớn là nhỏ. Bạn mang tất cả vào buổi họp hay xử lý cách khác?

<details><summary>Đáp án gợi ý</summary>

Phân loại trước: điểm nhỏ (chính tả, định dạng, câu hỏi PO trả lời được bằng một dòng) gửi bằng comment trên story; chỉ mang vào họp những điểm cần thảo luận hoặc có rủi ro cao (tiền, dữ liệu, mâu thuẫn với story khác).

Lý do: mục 3.2.5 yêu cầu review phần nhỏ để không mất tập trung, và mục 3.2.2 cho phép communication and analysis không nhất thiết trong họp. Đánh đổi: comment có thể bị bỏ qua, nên đặt điều kiện "Ready" là mọi comment chặn đã có câu trả lời.

</details>

6. Đội áp dụng inspection cho tài liệu đặc tả một hệ thống thanh toán. Author muốn tự làm scribe để "ghi cho chính xác". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Mục 3.2.4: trong inspection, author không được làm review leader hay scribe. Lý do thực tế: author có xu hướng ghi nhẹ anomaly hoặc ghi theo cách hiểu của mình, làm giảm mục tiêu tìm nhiều anomaly nhất.

Giải quyết mối lo của author: scribe đọc lại danh sách cuối buổi để author xác nhận đã hiểu đúng từng anomaly. Nếu đội thấy quy tắc này nặng nề, có thể đó không phải tình huống cần inspection; nhưng với đặc tả thanh toán, inspection là lựa chọn hợp lý.

</details>

7. Phân tích nguyên nhân: sau ba tháng dùng checklist review story, số anomaly tìm được mỗi story giảm từ 6 xuống 1, nhưng defect từ yêu cầu lọt sang production không giảm. Vì sao, và bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Hai giả thuyết cần kiểm:

- **Checklist đã hết tác dụng**: mục 4.4.3 nói một số mục kém dần hiệu quả vì người viết đã học cách tránh, và cần thêm mục mới theo phân tích defect. Kiểm: các defect lọt thuộc loại nào, có mục nào trong checklist bắt được chúng không.
- **Review thành thủ tục**: reviewer tích checklist mà không đọc kỹ. Kiểm: thời gian individual review, chất lượng comment.

Hành động: phân tích 10 defect lọt gần nhất, thêm 2–3 mục mới tương ứng, bỏ mục không còn bắt được gì để checklist không dài thêm. Đánh đổi: thay đổi checklist cần thời gian để đội quen; đo lại sau 1–2 sprint.

</details>

8. (Ôn khái niệm) Nêu ba loại defect mà static testing tìm được nhưng dynamic testing khó hoặc không tìm được.

<details><summary>Đáp án gợi ý</summary>

Theo mục 3.1.2 và 3.1.3: code không bao giờ chạy tới (unreachable code); defect trong work product không thực thi được như đặc tả yêu cầu mơ hồ hoặc mâu thuẫn; lệch chuẩn đặt tên; thiếu test cho một acceptance criterion. Static testing cũng đo được đặc tính không phụ thuộc việc chạy code như maintainability.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.3, 3.1, 3.1.1, 3.1.2, 3.1.3, 3.2.1, 3.2.2, 3.2.3, 3.2.4, 3.2.5, 4.4.3, 4.5.1, 4.5.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Bài liên quan trong repo: [agile-testing, Bài 02: DoR, DoD và acceptance criteria](../agile-testing/02-dor-dod-va-acceptance-criteria.md); [test-design-techniques, Bài 01: Từ yêu cầu đến test case](../test-design-techniques/01-tu-yeu-cau-den-test-case.md)
