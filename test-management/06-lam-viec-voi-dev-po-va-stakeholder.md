# Bài 06: Làm việc với developer, PO và stakeholder

Bài này trình bày vai trò của QA trong planning và refinement, cách thương lượng phạm vi và thời gian, cách điều phối buổi bug triage, cách nói "chưa sẵn sàng" bằng dữ liệu, và cách giao tiếp với đội remote hoặc offshore khác múi giờ.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Mẫu bảng trình bày "chưa sẵn sàng release" và quy trình giữ exit criteria dưới áp lực đã có ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md#3-trình-bày-chưa-sẵn-sàng-release-bằng-dữ-liệu); nguyên tắc triage cơ bản ở [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md#6-triage-gọn-và-có-quyết-định). Bài này đi vào kỹ năng làm việc với từng bên.

## Khái niệm chính

### QA trong planning và refinement

| Hoạt động | Tester đóng góp | Mục |
|---|---|---|
| Release planning | Viết user story testable và acceptance criteria; phân tích project risk và quality risk; ước lượng test effort; xác định test approach | 5.1.2 |
| Iteration planning | Phân tích rủi ro chi tiết của story; đánh giá testability; chia story thành task test; ước lượng; làm rõ khía cạnh chức năng và phi chức năng | 5.1.2 |
| Viết user story cộng tác | Ba góc nhìn kinh doanh, phát triển, kiểm thử để có cùng hình dung; story tốt theo INVEST; stakeholder không biết test story thế nào có thể là dấu hiệu story chưa rõ | 4.5.1 |
| Acceptance criteria | Điều kiện để story được chấp nhận; xác định phạm vi, tạo đồng thuận, mô tả cả kịch bản tích cực và tiêu cực, giúp lập kế hoạch và ước lượng chính xác | 4.5.2 |
| Mục tiêu chung | Collaboration-based approach hướng tới **tránh defect** qua cộng tác và giao tiếp, không chỉ phát hiện defect | 4.5 |

Viết user story và acceptance criteria chi tiết có ở [agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md).

### Giao tiếp và vai trò

| Điểm | Nội dung | Mục |
|---|---|---|
| Người mang tin xấu | Tester thường mang tin xấu; người ta có xu hướng trách người mang tin; kết quả test có thể bị coi là chỉ trích sản phẩm và tác giả; confirmation bias khiến khó chấp nhận thông tin trái niềm tin hiện có. Thông tin về defect và failure cần truyền đạt một cách xây dựng | 1.5.1 |
| Whole team | Tester làm với đại diện kinh doanh để tạo acceptance test, với developer để thống nhất test strategy và cách tự động hóa | 1.5.2 |
| Cung cấp thông tin để quyết định | Một mục tiêu của testing là cung cấp thông tin để bên liên quan ra quyết định có cơ sở | 1.1.1 |
| Chấp nhận rủi ro | Hết thời gian hoặc ngân sách là exit criteria hợp lệ chỉ khi bên liên quan đã xem xét và chấp nhận rủi ro go-live | 5.1.3 |
| Đội phân tán | Hình thức giao tiếp trang trọng hơn có thể phù hợp hơn cho đội phân tán vì khoảng cách địa lý hoặc chênh múi giờ; giao tiếp nên điều chỉnh theo từng nhóm bên liên quan | 5.3.3 |

### Defect management và triage

ISTQB CTFL v4.0, mục 5.5: quy trình defect management tối thiểu gồm workflow xử lý từng defect hoặc anomaly từ lúc phát hiện tới lúc đóng, và quy tắc phân loại. Workflow điển hình: ghi nhận, phân tích và phân loại, quyết định phản hồi (sửa hoặc giữ nguyên), đóng. Anomaly được báo có thể là defect thật hoặc thứ khác (false positive, change request). Mọi bên liên quan phải tuân theo quy trình.

Syllabus không mô tả buổi bug triage. Triage là cách phổ biến để làm bước "phân tích, phân loại, quyết định phản hồi" một cách tập thể (nhận định).

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Đóng góp trong refinement mà không làm buổi họp dài thêm

**Tình huống minh họa.** Tester mới vào đội mang danh sách 30 câu hỏi tới buổi refinement 60 phút. Sau 20 phút mới xong story đầu tiên; lần sau PO "quên" mời tester.

Cách làm hiệu quả hơn:

| Trước buổi họp | Trong buổi họp | Sau buổi họp |
|---|---|---|
| Đọc story trước 1 ngày, gửi câu hỏi làm rõ đơn giản qua comment | Chỉ nêu câu hỏi ảnh hưởng phạm vi, rủi ro, ước lượng | Viết lại acceptance criteria từ trao đổi, gửi PO xác nhận |
| Đánh dấu story rủi ro cao cần thảo luận kỹ | Đưa ví dụ cụ thể thay vì câu hỏi trừu tượng: "đơn 1.999.000 đồng thì phí bao nhiêu?" | Ghi rủi ro mới vào register |
| Chuẩn bị 2–3 ví dụ biên cho mỗi quy tắc | Ước lượng test cùng lúc với ước lượng dev (Planning Poker, mục 5.1.4) | Đánh dấu story chưa đạt DoR |

Ví dụ cụ thể có giá trị hơn câu hỏi chung chung: nó buộc mọi người đối diện với cách hiểu khác nhau ngay lúc đó. Acceptance criteria là kết quả của phần Conversation (mục 4.5.2).

### 2. Thương lượng phạm vi và thời gian

**Tình huống minh họa.** PM: "Release lùi không được. Test còn 5 ngày, em cần 9. Làm sao cho kịp?"

Thương lượng không phải "xin thêm thời gian" mà là giúp bên liên quan chọn giữa các đánh đổi. Có bốn biến số: phạm vi, thời gian, nguồn lực, mức rủi ro chấp nhận (nhận định). Giữ cố định một biến thì phải đổi ít nhất một biến khác.

| Lựa chọn | Đổi biến nào | Hệ quả cần nói rõ |
|---|---|---|
| Giảm phạm vi release | Phạm vi | Tính năng nào ra sau, ai bị ảnh hưởng |
| Test nhẹ phần rủi ro thấp | Mức rủi ro | Phần nào chỉ test luồng chính, defect gì có thể lọt |
| Thêm người (developer làm regression tự động, tester đội khác) | Nguồn lực | Thời gian làm quen; ai bị rút từ việc khác (mục 5.3: thêm nguồn lực là control directive) |
| Release giới hạn (một nhóm người dùng) | Mức rủi ro | Cần cơ chế bật/tắt và theo dõi |
| Lùi release | Thời gian | Chi phí kinh doanh |

Nguyên tắc (nhận định):
- **Đến với lựa chọn, không đến với vấn đề**: "Em cần 9 ngày" là vấn đề; "đây là 3 cách, em đề xuất cách 2" là lựa chọn.
- **Nói bằng hậu quả, không bằng số test case**: "nếu bỏ test hoàn hạn mức, khách hoàn hàng có thể không được trả lại hạn mức" thay vì "bỏ 40 case".
- **Không tự quyết cắt**: tester đề xuất, bên liên quan chọn và chấp nhận rủi ro (mục 5.1.3).
- **Ghi lại quyết định**: ai chọn gì, chấp nhận rủi ro nào.

### 3. Điều phối bug triage

**Tình huống minh họa.** Buổi triage hằng tuần kéo dài 90 phút, 40 bug, tranh luận severity từng cái, kết thúc mà nửa số bug chưa có quyết định.

Cách tổ chức lại:

| Phần | Nội dung |
|---|---|
| Thành phần | PO (quyết định priority), tech lead (ước lượng sửa, tác động kỹ thuật), trưởng nhóm test (severity, rủi ro, tái hiện). Người khác chỉ khi cần |
| Chuẩn bị | Trưởng nhóm test lọc trước: bug thiếu thông tin trả lại người báo; bug trùng gộp; nhóm theo module |
| Thứ tự | Severity cao trước; bug chặn test trước; bug cũ bị hoãn nhiều lần xem lại cuối |
| Thời lượng | 30 phút, mỗi bug 1–2 phút; cần điều tra thêm thì giao người và hẹn, không tranh luận tại chỗ |
| Kết quả mỗi bug | Một trong: sửa ngay, sửa trong sprint, đưa vào backlog, hoãn có lý do, từ chối có lý do (không phải defect, là change request, trùng) |
| Ngoài lịch | Bug severity cao báo ngay qua kênh đã thống nhất, không chờ triage |

```mermaid
flowchart TD
    A["Defect report mới"] --> B{"Đủ thông tin để tái hiện?"}
    B -- "Không" --> C["Trả người báo, ghi thiếu gì"]
    B -- "Có" --> D{"Là defect thật?"}
    D -- "Không: change request" --> E["Chuyển vào backlog cho PO"]
    D -- "Không: false positive hoặc trùng" --> F["Từ chối hoặc gộp, ghi lý do"]
    D -- "Có" --> G["Chốt severity và priority"]
    G --> H{"Sửa trong release này?"}
    H -- "Có" --> I["Giao developer, đặt hạn"]
    H -- "Không" --> J["Hoãn có lý do, ghi vào rủi ro còn lại"]
```

Anomaly có thể là defect thật, false positive hoặc change request, và được làm rõ trong quá trình xử lý defect report (mục 5.5). Tranh luận severity và priority chi tiết ở [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md#1-tranh-luận-severity-và-priority-với-po).

### 4. Nói "chưa sẵn sàng" bằng dữ liệu

**Tình huống minh họa.** Trưởng nhóm test nói trong họp: "Em thấy chưa ổn lắm, còn nhiều bug." Giám đốc sản phẩm hỏi: "Nhiều là bao nhiêu? Bug gì? Ảnh hưởng ai?" Trưởng nhóm không trả lời được; release vẫn đi, rồi có sự cố.

Cảm giác đúng nhưng không có dữ liệu thì không thuyết phục được. Cấu trúc một thông điệp "chưa sẵn sàng" (nhận định):

1. **Kết luận và lựa chọn trước**: "Khuyến nghị chưa release toàn bộ; có thể release 10% hoặc lùi 3 ngày."
2. **Exit criteria nào chưa đạt**, bằng số (mục 5.1.3).
3. **Rủi ro còn lại bằng ngôn ngữ kinh doanh**: bao nhiêu khách, mất gì, có hoàn tác được không.
4. **Xu hướng**: bug mới ở rủi ro cao giảm hay chưa.
5. **Cần gì để sẵn sàng**: việc gì, mất bao lâu.
6. **Ai quyết định**, và ghi lại.

Mẫu bảng đầy đủ: [Bài 04](04-theo-doi-bao-cao-va-metrics.md#tóm-tắt-gono-go-mẫu-đầy-đủ).

Thái độ: tester không có quyền phủ quyết, cũng không phải người gác cổng duy nhất. Tester bảo đảm người quyết định biết rõ mình đang chấp nhận rủi ro gì (mục 1.1.1, 5.1.3). Giọng trung tính, xây dựng (mục 1.5.1). Nếu bên liên quan chọn release, việc của tester là chuẩn bị theo dõi sau release, không phải "em đã nói rồi".

### 5. Làm việc với đội remote và offshore

**Tình huống minh họa.** Đội developer ở múi giờ chậm hơn 5 tiếng, đội test ở Việt Nam. Tester báo bug lúc 17 giờ, khi bên kia đang họp. Developer đọc vào cuối ngày của họ, lúc tester đã nghỉ, và hỏi lại một câu. Tester trả lời sáng hôm sau, khi developer chưa vào ca. Một bug mất 2 ngày chỉ để làm rõ.

Syllabus nêu đội phân tán có thể cần giao tiếp trang trọng hơn (mục 5.3.3). Thực hành (nhận định):

| Vấn đề | Cách làm |
|---|---|
| Hỏi qua lại mất ngày | Defect report đủ để developer làm mà không cần hỏi: bước, dữ liệu, build, log, video ngắn (nội dung defect report ở mục 5.5) |
| Chỉ có vài giờ trùng nhau | Dành giờ trùng cho việc cần trao đổi trực tiếp: triage, làm rõ yêu cầu. Việc khác làm bất đồng bộ |
| Bàn giao cuối ngày | Ghi chú bàn giao cố định: đã test gì, bug mới, blocker, cần gì từ bên kia trước khi họ kết thúc ngày |
| Hiểu nhầm do ngôn ngữ | Câu ngắn, một ý mỗi câu; dùng bảng, ảnh, ví dụ số cụ thể; xác nhận lại bằng cách tóm tắt cách hiểu |
| Khác văn hóa phản hồi | Thống nhất từ đầu: "chưa rõ" nói thế nào, "không đồng ý" nói thế nào; không coi im lặng là đồng ý |
| Môi trường và build | Định danh build rõ trong mọi báo cáo (mục 5.4) để hai bên nói về cùng một phiên bản |

## Ví dụ thực tế

Bối cảnh giả định: release "Mua trước trả sau" của app "Chợ Nhanh" ([Bài 02](02-lap-ke-hoach-va-wbs.md#ví-dụ-thực-tế)). Đội developer offshore, lệch 5 tiếng.

### Câu hỏi của QA cho story US-2 trong refinement

| # | Câu hỏi | Loại | Kết quả |
|---|---|---|---|
| 1 | Đơn đúng 2.000.000 đồng thuộc mức phí nào? Ngưỡng là "từ" hay "trên"? | Biên | PO chốt "từ 2.000.000 đồng", thêm vào AC |
| 2 | Đơn có voucher: phí tính trên giá trước hay sau voucher? | Quy tắc thiếu | Sau voucher; thêm AC |
| 3 | Thanh toán thất bại sau khi đã trừ hạn mức thì sao? | Kịch bản tiêu cực | Hoàn hạn mức trong 5 phút; thêm AC, thêm rủi ro PR2 |
| 4 | Khách đổi phương thức sang thẻ giữa chừng? | Luồng thay thế | Ngoài phạm vi release; ghi rõ |
| 5 | Có cần test performance cho đợt khuyến mãi? | Phi chức năng | Đội hạ tầng phụ trách, thêm vào phần ngoài phạm vi của test plan |

### Ghi chú bàn giao cuối ngày cho đội offshore

```text
[Bàn giao QA -> Dev] 19/01 (S2-N2), build sprint 4.12.0-b41
Đã test: US-2, US-3 vòng 1 (55/55 case)
Bug mới:
  - BUG-224 (cao): trừ hạn mức 2 lần khi bấm thanh toán 2 lần trong 1 giây.
    Video + log request ở ticket. Tái hiện 5/5 lần trên Android, 3/5 trên iOS.
  - BUG-226 (trung bình): phí hiển thị 0 đ khi đơn đúng 2.000.000 đ.
Cần từ Dev trước khi kết thúc ngày bên bạn:
  1. Xác nhận BUG-224 được sửa trước code freeze S2-N7 (đề xuất: có, rủi ro PR2).
     QA thêm 12 case thanh toán lặp, chạy từ ngày mai.
  2. Thông tin cấu hình phí trên staging (đang nghi lệch với bảng phí đã ký).
Blocker: không.
Ngày mai QA làm: US-1 vòng 2 trên sandbox (trước ngày bảo trì S2-N6 của đối tác).
```

### Biên bản thương lượng phạm vi (trích)

| Phần | Nội dung |
|---|---|
| Bối cảnh | Ngày S2-N5: còn 5 ngày test (S2-N6 đến N10), cần 8 ngày cho đủ phạm vi đã ước lượng |
| Lựa chọn đã đưa | (1) Lùi 3 ngày. (2) Bỏ US-6 khỏi release, test nhẹ US-4. (3) Developer làm regression tự động giỏ hàng, tester tập trung US-1 đến US-5 |
| Đề xuất của QA | (2) và (3): US-6 rủi ro thấp, không ảnh hưởng tiền |
| Quyết định | PO chọn (2) và (3); US-6 ra ở bản 4.13 |
| Rủi ro chấp nhận | US-4 chỉ test luồng chính (bỏ 7 case biên); nhắc hạn có thể sai ở trường hợp biên đổi múi giờ |
| Người chấp nhận | PO, ngày S2-N5 |

## Lỗi hay gặp / hiểu nhầm

- **Tester không dự refinement.** Mất cơ hội tránh defect từ yêu cầu (mục 4.5, 5.1.2).
- **Câu hỏi trừu tượng trong refinement.** Ví dụ cụ thể làm lộ khác biệt cách hiểu nhanh hơn (nhận định).
- **Thương lượng bằng "em cần thêm thời gian".** Nên đưa lựa chọn và hậu quả của từng lựa chọn (nhận định).
- **Tự cắt phạm vi test để kịp lịch mà không báo.** Bên liên quan phải xem xét và chấp nhận rủi ro (mục 5.1.3).
- **Triage tranh luận từng bug tại chỗ.** Bug cần điều tra giao người và hẹn; buổi triage để quyết định (nhận định).
- **Coi mọi anomaly là defect.** Có thể là false positive hoặc change request (mục 5.5).
- **Nói "chưa ổn" không kèm số.** Thông tin phải giúp bên liên quan quyết định (mục 1.1.1).
- **Coi exit criteria là quyền phủ quyết.** Quyết định release thuộc bên liên quan (nhận định).
- **Giao tiếp với đội offshore như ngồi cạnh nhau.** Đội phân tán cần hình thức trang trọng, đầy đủ hơn (mục 5.3.3).

## Câu hỏi tự kiểm

1. PO thấy buổi refinement có tester kéo dài quá, đề nghị tester chỉ nhận story khi đã sẵn sàng code. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Không phản đối thẳng mà đổi cách tham gia. Lý do tester cần có mặt: collaboration-based approach hướng tới tránh defect (mục 4.5), tester viết story testable và acceptance criteria trong planning (mục 5.1.2).

Cách làm gọn hơn:
- Đọc story trước, gửi câu hỏi đơn giản qua comment.
- Trong họp chỉ nêu câu hỏi ảnh hưởng phạm vi, rủi ro, ước lượng, dùng ví dụ cụ thể.
- Sau họp tự viết lại AC gửi PO xác nhận.

Đưa dữ liệu nếu có: số bug của sprint trước có nguồn gốc từ yêu cầu mơ hồ. Đánh đổi: tester tốn thêm thời gian chuẩn bị, đổi lại buổi họp ngắn và hiệu quả hơn.

</details>

2. PM nói: "Release cố định, test còn 5 ngày dù em ước lượng 9. Em lo liệu đi." Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không nhận "lo liệu" mà không có đánh đổi rõ ràng. Thời gian cố định thì phải đổi phạm vi, nguồn lực hoặc mức rủi ro chấp nhận (nhận định).

Chuẩn bị 2–3 lựa chọn:
- Bỏ một story rủi ro thấp khỏi release.
- Test nhẹ phần rủi ro thấp.
- Thêm developer vào regression tự động (thêm nguồn lực là control directive, mục 5.3).
- Release giới hạn.

Mỗi lựa chọn nêu hậu quả bằng ngôn ngữ kinh doanh, kèm đề xuất của bạn. PO và PM chọn; ghi lại ai chấp nhận rủi ro nào (mục 5.1.3). Đánh đổi: buổi thảo luận khó hơn, nhưng tránh tình huống sự cố rồi "QA đã test mà".

</details>

3. Buổi triage hằng tuần kéo dài 90 phút mà nửa số bug chưa có quyết định. Bạn tổ chức lại thế nào?

<details><summary>Đáp án gợi ý</summary>

- **Thành phần tối thiểu**: PO, tech lead, trưởng nhóm test.
- **Lọc trước**: trả bug thiếu thông tin, gộp bug trùng.
- **Thứ tự**: severity cao và bug chặn test trước.
- **Thời lượng**: mỗi bug 1–2 phút; cần điều tra thì giao người và hẹn.
- **Kết quả**: mỗi bug có một trạng thái rõ (sửa ngay, trong sprint, backlog, hoãn có lý do, từ chối có lý do).
- **Ngoài lịch**: bug severity cao báo ngay, không chờ triage.

Quy trình defect management cần các bước phân tích, phân loại, quyết định phản hồi, và mọi bên tuân theo (mục 5.5). Đánh đổi: trưởng nhóm test tốn 30 phút chuẩn bị, đổi lại buổi họp còn 30 phút và có quyết định.

</details>

4. Developer từ chối một bug với lý do "đúng thiết kế", nhưng bạn tin người dùng sẽ bị nhầm. Xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Anomaly có thể là defect hoặc change request (mục 5.5). Nếu hành vi khớp đặc tả thì về mặt verification không phải defect. Nhưng có thể là vấn đề validation.

Không tranh luận đúng sai với developer. Chuyển câu hỏi cho đúng người quyết định:
- Gửi PO mô tả hành vi, lý do bạn lo, bằng chứng (ticket hỗ trợ của tính năng tương tự, so sánh với luồng khác trong app).
- PO quyết định: giữ nguyên, sửa trong release này, hay tạo change request cho sau.

Ghi lại quyết định. Giọng xây dựng, không phải "dev sai" (mục 1.5.1).

</details>

5. Bạn tin release chưa sẵn sàng, nhưng exit criteria về mặt số liệu đều đạt. Bạn nói gì trong buổi go/no-go?

<details><summary>Đáp án gợi ý</summary>

Tìm xem cảm giác đó đến từ đâu và có dữ liệu nào hỗ trợ:
- Xu hướng bug mới ở rủi ro cao chưa giảm.
- Một vùng chỉ test trên mock, chưa test trên hệ thống thật.
- Bug severity trung bình tập trung ở một module.
- Reopen rate cao.

Nếu có, trình bày như thông tin bổ sung cho exit criteria, kèm lựa chọn (release giới hạn, theo dõi tăng cường). Nếu không tìm được dữ liệu, nói rõ đó là nhận định và nêu cụ thể vùng lo ngại, đề xuất cách giảm rủi ro rẻ (theo dõi sau release, cơ chế tắt tính năng). Quyết định thuộc bên liên quan (mục 1.1.1). Sau release, đề xuất bổ sung exit criteria cho lần sau nếu lo ngại là đúng.

</details>

6. Đội developer offshore lệch 5 tiếng. Thời gian trung bình từ báo bug tới developer bắt đầu sửa là 2 ngày, phần lớn do hỏi qua lại. Bạn cải thiện thế nào?

<details><summary>Đáp án gợi ý</summary>

Đội phân tán cần giao tiếp trang trọng, đầy đủ hơn (mục 5.3.3).

- **Defect report đủ để làm không cần hỏi**: bước, dữ liệu, build, log, video, kết quả mong đợi và thực tế (mục 5.5). Có thể dùng checklist trước khi gửi.
- **Dùng giờ trùng nhau** cho triage và làm rõ yêu cầu.
- **Ghi chú bàn giao cuối ngày** với mục "cần từ bên kia trước khi họ kết thúc ngày".
- **Định danh build rõ** (mục 5.4).

Đo lại thời gian từ báo tới bắt đầu sửa sau 2 sprint. Đánh đổi: mỗi bug tốn thêm 5–10 phút viết, đổi lại tiết kiệm cả ngày chờ.

</details>

7. Giám đốc sản phẩm hỏi bạn: "Nói thẳng, có nên release không? Có hay không thôi." Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Trả lời thẳng khuyến nghị của bạn, ví dụ "khuyến nghị có, nhưng giới hạn 10% người dùng trong 3 ngày", rồi một câu lý do và một câu rủi ro chính bằng ngôn ngữ kinh doanh. Không né, cũng không nói "QA không có quyền quyết định" theo kiểu từ chối trả lời.

Khuyến nghị thuộc về tester, quyết định thuộc về bên liên quan (mục 1.1.1, 5.1.3). Một khuyến nghị rõ ràng kèm điều kiện giúp người quyết định nhiều hơn một bảng số. Sau đó gửi tóm tắt go/no-go bằng văn bản để quyết định được ghi lại.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.1.1, 1.5.1, 1.5.2, 4.5, 4.5.1, 4.5.2, 5.1.2, 5.1.3, 5.1.4, 5.3, 5.3.3, 5.4, 5.5: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- User story và acceptance criteria trong repo: [agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md)
- Triage và severity, priority trong repo: [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md)
