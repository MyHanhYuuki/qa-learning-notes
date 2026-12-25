# Bài 03: Phân bổ và quản lý task test

Bài này đi từ việc chia công việc test thành task, định cỡ task, phân bổ theo kỹ năng, rủi ro và mục tiêu phát triển của từng người, tới giới hạn WIP, cách bố trí board, theo dõi hằng ngày, xử lý task bị chặn và cân bằng giữa test mới, regression và xác minh bug.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Syllabus nói gì về task và phân công

Syllabus không có mục riêng về quản lý task. Các điểm liên quan:

| Điểm | Nội dung | Mục |
|---|---|---|
| Chia story thành task | Trong iteration planning, tester chia user story thành task, nhất là testing task, và ước lượng mọi testing task | 5.1.2 |
| Hai vai trò | Test management role lo planning, monitoring, control, completion; testing role lo analysis, design, implementation, execution. Một người có thể giữ cả hai vai trò | 1.4.5 |
| Whole team | Thành viên có kiến thức và kỹ năng cần thiết có thể làm bất kỳ task nào; mọi người cùng chịu trách nhiệm về chất lượng | 1.5.2 |
| Chọn người theo rủi ro | Chọn tester có kinh nghiệm và kỹ năng phù hợp với loại rủi ro là một biện pháp giảm product risk | 5.2.4 |
| Pair testing | Là một hình thức của test execution | 1.4.1 |
| Confirmation testing | Nên do chính người đã chạy test ban đầu làm | 1.1.2 |
| Regression | Nên làm impact analysis trước để biết phạm vi; regression lặp nhiều lần rất phù hợp để tự động hóa | 2.2.3 |
| Thêm nguồn lực | Là một ví dụ control directive | 5.3 |
| Task board, burn-down | Là phương tiện truyền đạt trạng thái test | 5.3.3 |

Mọi quy ước khác trong bài (cỡ task, WIP limit, cách xếp người, cột board, nhịp theo dõi) là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành.

### Chia công việc test thành task

Một task test tốt có các đặc điểm sau (nhận định):

| Đặc điểm | Ví dụ tốt | Ví dụ chưa tốt |
|---|---|---|
| Có đầu ra kiểm tra được | "Thiết kế 20 case bảng quyết định cho phí trả sau, đã review" | "Làm test case trả sau" |
| Một người làm được trọn vẹn | "Dữ liệu: 30 tài khoản theo hạng" | "Chuẩn bị mọi thứ cho sprint" |
| Đủ nhỏ để thấy trễ trong ngày | 2 đến 8 giờ | 5 ngày |
| Gắn với story hoặc rủi ro | Có mã story, mã rủi ro | Không truy được về yêu cầu |

Traceability giữa test basis, test case, kết quả và defect hỗ trợ test monitoring và control (mục 1.4.4). Task gắn mã story giúp báo cáo theo story thay vì theo người.

### Định cỡ task

Hai cách phổ biến (nhận định):

| Cách | Cách làm | Hợp khi |
|---|---|---|
| Giờ | Ước lượng 2, 4, 8 giờ | Đội test tách riêng, cần lịch chi tiết |
| Cỡ tương đối | S (dưới nửa ngày), M (nửa đến 1 ngày), L (1–2 ngày); L thì chia tiếp | Đội Agile, cần nhanh |

Task lớn hơn 2 ngày thì chia: ước lượng việc nhỏ chính xác hơn việc lớn (mục 5.1.4).

### WIP limit

WIP limit (work in progress) là số task tối đa được ở trạng thái "đang làm" của một cột hoặc một người. Syllabus không đề cập WIP limit; đây là thực hành từ Kanban (nhận định).

Lý do dùng:
- **Chuyển ngữ cảnh tốn thời gian**: một tester mở 5 task cùng lúc thì không task nào xong.
- **Tắc nghẽn lộ ra**: cột "Chờ xác minh" vượt giới hạn là tín hiệu developer và tester cùng gỡ.
- **Hoàn thành trước, bắt đầu sau**: task xong mới có giá trị.

Gợi ý khởi điểm (nhận định): mỗi người tối đa 2 task đang làm (một chính, một chờ phản hồi); cột "Đang test" tối đa bằng số tester; cột "Chờ xác minh bug" tối đa 5–8 thẻ cho đội 3 người.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Phân bổ theo ba trục: kỹ năng, rủi ro, phát triển

| Trục | Câu hỏi | Ví dụ quyết định |
|---|---|---|
| Kỹ năng | Ai làm task này nhanh và đúng nhất? | Tester hiểu API làm test tích hợp đối tác |
| Rủi ro | Task này hỏng thì hậu quả thế nào? | Phần tính tiền giao cho người kinh nghiệm nhất (mục 5.2.4) |
| Phát triển | Ai cần học kỹ năng này cho 6 tháng tới? | Junior pair với senior ở phần tích hợp |

Ba trục thường xung đột. Quy tắc senior hay dùng:

- **Rủi ro cao**: người kinh nghiệm làm chính, junior quan sát hoặc pair. Không giao junior làm một mình phần rủi ro cao chỉ vì "cần học".
- **Rủi ro trung bình**: junior làm chính, senior review thiết kế case và xem kết quả.
- **Rủi ro thấp**: junior làm độc lập, đây là nơi junior được tự quyết.

**Tình huống minh họa.** Trưởng nhóm luôn giao phần thanh toán cho tester giỏi nhất. Sau 8 tháng, tester đó nghỉ phép 2 tuần đúng đợt release; không ai khác hiểu đối soát, release lùi 1 tuần. Phân bổ chỉ theo kỹ năng tối ưu cho sprint này nhưng tạo điểm lỗi đơn cho đội.

### 2. Pair junior với senior cho hiệu quả

Pair testing là một hình thức thực thi test (mục 1.4.1). Cách làm hiệu quả:

| Giai đoạn | Junior làm | Senior làm |
|---|---|---|
| Tuần 1–2 | Quan sát, ghi chép, hỏi | Vừa test vừa nói ra suy nghĩ: vì sao chọn giá trị này, vì sao nghi chỗ kia |
| Tuần 3–4 | Cầm bàn phím, chạy case đã có | Gợi ý biến thể, hỏi "nếu... thì sao?" |
| Tuần 5+ | Tự thiết kế case cho phần trung bình | Review, phản hồi bằng câu hỏi thay vì sửa hộ |

Đánh đổi: tốc độ của senior giảm trong giai đoạn đầu. Tính phần này vào năng lực khi lập kế hoạch, không để thành "làm thêm ngoài giờ".

### 3. Bố trí board

Task board và burn-down chart là phương tiện truyền đạt trạng thái test (mục 5.3.3). Một cách bố trí cho đội test trong sprint:

| Cột | Ý nghĩa | WIP gợi ý | Điều kiện để vào cột |
|---|---|---|---|
| Sẵn sàng | Task có đủ đầu vào | Không giới hạn | Story đạt DoR, có môi trường |
| Phân tích / thiết kế | Đang viết condition, case, charter | 1 mỗi người | Người nhận đã bắt đầu |
| Chờ build | Case đã xong, chờ build hoặc môi trường | Không giới hạn, nhưng theo dõi tuổi thẻ | Thiết kế đã review |
| Đang test | Đang thực thi | Bằng số tester | Build đã vào, smoke đạt |
| Bị chặn | Không làm tiếp được | Mục tiêu 0 | Ghi rõ lý do, người gỡ, ngày |
| Chờ xác minh bug | Bug đã sửa, chờ confirmation test | 5–8 cho cả đội | Developer chuyển trạng thái bug |
| Xong | Đạt DoD của task | | Kết quả ghi trong công cụ quản lý test |

Swimlane gợi ý: một làn "Khẩn" cho bug production cần xác minh gấp, để không phá WIP của làn thường mà vẫn hiển thị.

### 4. Theo dõi hằng ngày

Test monitoring là kiểm tra liên tục mọi hoạt động test và so tiến độ thực tế với kế hoạch (mục 1.4.1). Mỗi ngày, trưởng nhóm nhìn board 10 phút với các câu hỏi:

| Câu hỏi | Tín hiệu cần hành động |
|---|---|
| Thẻ nào không di chuyển 2 ngày? | Task bị chặn ngầm hoặc lớn hơn ước lượng |
| Cột nào vượt WIP? | Tắc nghẽn: thường là "Chờ xác minh" hoặc "Chờ build" |
| Ai đang mở quá 2 task? | Chuyển ngữ cảnh, cần giúp chốt bớt |
| Burn-down có lệch đường kế hoạch quá 1 ngày? | Cần điều chỉnh phạm vi hoặc người |
| Có bug severity cao mới không? | Cần ưu tiên lại (mục 5.3) |

Standup không phải để báo cáo cho trưởng nhóm. Câu hỏi hữu ích hơn "hôm qua làm gì" là "thẻ nào đang kẹt và ai giúp được".

### 5. Xử lý task bị chặn

**Tình huống minh họa.** Tester T bị chặn vì sandbox đối tác trả lỗi 503. T chờ, hôm sau báo trong standup, ngày thứ ba mới có người gọi đối tác. Mất 2 ngày.

```mermaid
flowchart TD
    A["Task bị chặn"] --> B["Chuyển thẻ sang cột Bị chặn: lý do, người gỡ, thời điểm"]
    B --> C{"Tự gỡ được trong 2 giờ?"}
    C -- "Có" --> D["Gỡ và ghi lại cách gỡ"]
    C -- "Không" --> E["Báo ngay người gỡ, không đợi standup"]
    E --> F["Chuyển sang task khác trong WIP"]
    F --> G{"Quá 1 ngày chưa gỡ?"}
    G -- "Không" --> H["Theo dõi trong standup"]
    G -- "Có" --> I["Trưởng nhóm escalate, ghi vào progress report và risk register"]
```

Nguyên tắc (nhận định):
- **Báo sớm hơn standup**: blocker phát hiện lúc 9 giờ thì 9 giờ 15 người gỡ đã biết.
- **Có sẵn task dự phòng**: mỗi người có một task "không phụ thuộc môi trường" để chuyển sang (thiết kế case, viết script dữ liệu, review).
- **Đếm thời gian bị chặn**: tổng giờ bị chặn theo nguyên nhân là dữ liệu tốt cho retrospective và cho trở ngại trong progress report (mục 5.3.2).

### 6. Cân bằng test mới, regression và xác minh bug

Ba dòng việc tranh nhau cùng một người:

| Dòng việc | Đặc điểm | Rủi ro nếu bỏ bê |
|---|---|---|
| Test tính năng mới | Tìm nhiều bug nhất, được chú ý nhất | Tính năng lỗi tới tay người dùng |
| Xác minh bug (confirmation) | Ngắn, nhưng chặn developer đóng việc | Bug "đã sửa" tồn đọng, không ai biết sửa có đúng không |
| Regression | Lặp lại, dễ bị cắt | Phần cũ hỏng mà không biết |

Cách cân bằng (nhận định):
- **Xác minh bug ưu tiên theo severity, làm trong ngày**: một khung cố định, ví dụ 9 giờ và 14 giờ, xác minh mọi bug đã sửa. Syllabus khuyên người đã chạy test ban đầu làm confirmation (mục 1.1.2), nên mỗi người tự xác minh bug mình báo trong khung này.
- **Regression theo impact analysis** (mục 2.2.3), không chạy cả bộ mỗi lần. Phần lặp lại nhiều chuyển sang tự động.
- **Tỉ lệ khởi điểm** cho sprint 2 tuần: khoảng 60% test mới, 20% xác minh, 20% regression; điều chỉnh theo số bug thực tế.

**Tình huống minh họa.** Đội tập trung test mới, 18 bug nằm ở "Chờ xác minh" 4 ngày. Khi xác minh dồn vào ngày cuối, 5 bug bị reopen, developer phải sửa lại khi đã sang story khác. WIP limit 6 cho cột này sẽ báo động từ ngày thứ hai.

## Ví dụ thực tế

Bối cảnh giả định: sprint 2 của tính năng "Mua trước trả sau" ([Bài 02](02-lap-ke-hoach-va-wbs.md#ví-dụ-thực-tế)). Đội: senior S, trung cấp T, junior J.

### Ma trận kỹ năng (thang 0–3)

| Kỹ năng | S | T | J | Mục tiêu phát triển quý này |
|---|---|---|---|---|
| Test API và tích hợp | 3 | 2 | 0 | J lên 1 |
| Nghiệp vụ thanh toán, đối soát | 3 | 1 | 0 | T lên 2 |
| Kỹ thuật biên, bảng quyết định | 3 | 3 | 1 | J lên 2 |
| Mobile UI, nhiều thiết bị | 1 | 2 | 2 | |
| Tự động hóa regression | 2 | 2 | 0 | |

### Phân bổ task sprint 2

| Task | Cỡ | Rủi ro | Người chính | Hỗ trợ | Lý do |
|---|---|---|---|---|---|
| Thực thi US-1 vòng 2 end-to-end với sandbox thật, xong trước ngày bảo trì S2-N6 | M | Cao | S | J quan sát (pair) | Rủi ro cao; J học test tích hợp |
| Confirmation bug US-2, US-3 | S, nhiều lần | Cao | T | | T đã báo các bug này (mục 1.1.2) |
| Thiết kế case US-5 hoàn hạn mức | M | Trung bình | T | S review | T học nghiệp vụ đối soát |
| Thực thi US-4 nhắc hạn | M | Trung bình | J | T review kết quả | J làm chính phần trung bình |
| Thực thi US-6 lịch sử, 4 thiết bị (về sau PO bỏ US-6 khỏi release ở S2-N5, [Bài 06](06-lam-viec-voi-dev-po-va-stakeholder.md#ví-dụ-thực-tế)) | M | Thấp | J | | J làm độc lập |
| Exploratory theo charter "thanh toán lại khi mạng chập chờn" | M | Cao | S | T | Cần kinh nghiệm để nhận ra hành vi lạ |
| Cập nhật regression tự động giỏ hàng | M | Trung bình | T | | |
| Regression tay thanh toán, hoàn hàng | L, chia 2 | Trung bình | J, T | | |

### Board ngày S2-N4 (trích)

| Sẵn sàng | Phân tích / thiết kế | Chờ build | Đang test (WIP 3) | Bị chặn | Chờ xác minh (WIP 6) | Xong |
|---|---|---|---|---|---|---|
| Regression thanh toán (J) | Case US-5 (T) | US-4 (J) | US-1 sandbox (S) | US-6 thiết bị iOS 15: thiếu máy (J, gỡ: S mượn máy đội khác, hẹn N5) | BUG-214, 216, 221 (T) | Case US-2, US-3 |
| | | | Exploratory thanh toán lại (S, T) | | BUG-219 (S) | Thực thi US-2, US-3 vòng 1 |

Nhận xét của trưởng nhóm khi xem board:
- "Đang test" có 2 thẻ cho 3 người: J đang bị chặn, chuyển J sang regression thanh toán để không ngồi chờ.
- "Chờ xác minh" có 4 thẻ, dưới WIP 6: ổn, T xác minh trong khung 14 giờ.
- Thẻ bị chặn có người gỡ và ngày hẹn: theo dõi, chưa cần escalate.

## Lỗi hay gặp / hiểu nhầm

- **Task quá lớn.** "Test US-1: 5 ngày" che mất trễ cho tới cuối (mục 5.1.4: chia nhỏ để ước lượng chính xác hơn).
- **Giao theo người rảnh thay vì theo rủi ro.** Syllabus nêu chọn tester phù hợp loại rủi ro là biện pháp giảm rủi ro (mục 5.2.4).
- **Giao junior làm một mình phần rủi ro cao "để học".** Học nên ở phần rủi ro thấp và trung bình, hoặc qua pair (nhận định).
- **Không có WIP limit.** Mọi người mở nhiều task, ít task xong, tắc nghẽn không lộ ra (nhận định).
- **Blocker chỉ báo trong standup.** Mất nửa ngày đến một ngày mỗi lần (nhận định).
- **Dồn xác minh bug vào cuối sprint.** Developer phải quay lại code cũ, reopen tăng (nhận định).
- **Regression là thứ bị cắt đầu tiên.** Regression nên theo impact analysis và tự động hóa phần lặp lại (mục 2.2.3).
- **Board chỉ để báo cáo lên trên.** Board là công cụ cho đội tự phát hiện vấn đề (mục 5.3.3 nêu task board là phương tiện truyền đạt trạng thái; cách dùng là nhận định).

## Câu hỏi tự kiểm

1. Sprint có một phần rủi ro cao (tính phí) và một junior mới vào 2 tuần. PM gợi ý giao phần tính phí cho junior "để học nhanh". Bạn phân bổ thế nào?

<details><summary>Đáp án gợi ý</summary>

Không giao junior làm chính phần rủi ro cao. Syllabus nêu chọn tester có kinh nghiệm phù hợp loại rủi ro là một biện pháp giảm rủi ro (mục 5.2.4).

Phương án:
- Senior làm chính phần tính phí, junior pair quan sát và cầm bàn phím ở các case đã có.
- Junior làm chính một phần rủi ro thấp và trung bình, có senior review.

Đánh đổi: junior học chậm hơn một chút ở phần khó, nhưng vẫn học qua pair, và rủi ro tính sai tiền khách không đặt lên người chưa có kinh nghiệm. Ghi mục tiêu phát triển của junior vào ma trận kỹ năng để quý sau giao nhiều hơn.

</details>

2. Board cho thấy mỗi tester đang có 4–5 thẻ ở "Đang test", nhưng cột "Xong" gần như không đổi trong 3 ngày. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Dấu hiệu chuyển ngữ cảnh và task bị chặn ngầm (nhận định). Hỏi từng thẻ: thẻ nào thật sự đang làm, thẻ nào đang chờ. Chuyển các thẻ chờ sang "Chờ build" hoặc "Bị chặn" kèm lý do. Đặt WIP limit, ví dụ 2 thẻ mỗi người. Chốt các thẻ gần xong trước.

Nếu nhiều thẻ bị chặn bởi cùng một nguyên nhân, như môi trường hay build lỗi, đó là vấn đề cần escalate, không phải vấn đề năng suất. Đánh đổi: tuần đầu có cảm giác "ít việc đang làm hơn", nhưng số thẻ xong tăng.

</details>

3. 20 bug đang nằm ở "Chờ xác minh" vì tester tập trung test tính năng mới. Developer phàn nàn không biết sửa đã đúng chưa. Cân bằng thế nào?

<details><summary>Đáp án gợi ý</summary>

- **Ngay**: xác minh theo severity, bug cao trước; mỗi người xác minh bug mình báo (mục 1.1.2).
- **Lâu dài**: khung xác minh cố định hai lần mỗi ngày, WIP limit cho cột này (ví dụ 6) để báo động sớm.

Đánh đổi: test mới chậm khoảng 1–2 giờ mỗi ngày, nhưng developer sửa lại bug reopen khi code còn mới trong đầu, rẻ hơn nhiều so với sửa ở cuối sprint (nhận định). Nếu khối lượng xác minh lớn kéo dài, xem lại chất lượng sửa: tỉ lệ reopen cao là tín hiệu cần developer tự kiểm trước khi chuyển trạng thái.

</details>

4. Tester báo bị chặn vì môi trường lỗi trong standup sáng nay, nhưng lỗi xảy ra từ chiều hôm qua. Bạn thay đổi gì trong cách làm của đội?

<details><summary>Đáp án gợi ý</summary>

- Quy ước báo blocker ngay khi không tự gỡ được trong khoảng 2 giờ (nhận định), qua kênh chat của đội, gắn người gỡ.
- Thẻ chuyển sang cột "Bị chặn" với lý do, người gỡ, thời điểm.
- Mỗi người có task dự phòng không phụ thuộc môi trường.
- Quá 1 ngày chưa gỡ thì trưởng nhóm escalate, ghi vào progress report phần trở ngại (mục 5.3.2).

Theo dõi tổng giờ bị chặn theo nguyên nhân để đưa vào retrospective. Đánh đổi: thêm chút kỷ luật ghi chép, đổi lại tránh mất nửa ngày mỗi lần.

</details>

5. Tester giỏi nhất của đội luôn được giao phần thanh toán. Sprint sau người này nghỉ phép 2 tuần đúng đợt release. Bài học phân bổ là gì và bạn xử lý đợt này thế nào?

<details><summary>Đáp án gợi ý</summary>

**Đợt này**:
- Lấy checklist, case và ghi chú của người này trước khi nghỉ.
- Một buổi chuyển giao 2 giờ.
- Người thay thế làm chính, người nghỉ có thể được hỏi trong khung giờ đã thỏa thuận nếu họ đồng ý.
- Giảm phạm vi rủi ro thấp để dành thời gian cho thanh toán.
- Báo rủi ro này trong progress report.

**Bài học**: phân bổ chỉ theo kỹ năng tạo điểm lỗi đơn (nhận định). Cần trục "phát triển" trong phân bổ: luôn có người thứ hai pair ở phần quan trọng, ma trận kỹ năng có mục tiêu. Đánh đổi: chậm hơn một chút mỗi sprint, đổi lại đội không phụ thuộc một người.

</details>

6. Sprint 2 tuần, bộ regression tay mất 3 ngày-người, đội 3 người còn phải test 6 story mới. PO hỏi có thể bỏ regression sprint này không. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Không bỏ hẳn, cũng không chạy cả bộ.

- Làm impact analysis để chọn phần regression bị ảnh hưởng bởi thay đổi sprint này (mục 2.2.3), thường chỉ còn 30–50% bộ (nhận định).
- Phần lặp lại qua nhiều sprint thì lên kế hoạch tự động hóa (mục 2.2.3).
- Nêu rõ phần regression không chạy là rủi ro còn lại trong báo cáo.

Nếu PO chấp nhận rủi ro đó, ghi lại quyết định. Đánh đổi: bỏ regression tiết kiệm 3 ngày sprint này nhưng có thể mất nhiều hơn khi bug cũ tái xuất ở production.

</details>

7. Trưởng nhóm developer muốn developer cũng nhận task test khi tester quá tải. Bạn tổ chức thế nào để chất lượng không giảm?

<details><summary>Đáp án gợi ý</summary>

Whole team approach cho phép ai có kỹ năng làm task nào cũng được, mọi người cùng chịu trách nhiệm chất lượng (mục 1.5.2). Phân việc hợp lý:

- Developer nhận task hợp kỹ năng: regression tự động, test API, xác minh bug kỹ thuật, dựng dữ liệu.
- Tester giữ phần cần độc lập và góc nhìn người dùng: luồng end-to-end rủi ro cao, exploratory.
- Developer không là người duy nhất test code của chính mình ở phần rủi ro cao. Độc lập giúp thấy loại defect khác (mục 1.5.3).

Task cho developer cần đầu ra rõ, có case hoặc charter sẵn, tester review kết quả. Đánh đổi: tốc độ developer cho tính năng mới giảm tạm thời, nhưng tắc nghẽn ở test được gỡ.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.1.2, 1.4.1, 1.4.4, 1.4.5, 1.5.2, 1.5.3, 2.2.3, 5.1.2, 5.1.4, 5.2.4, 5.3, 5.3.2, 5.3.3: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
