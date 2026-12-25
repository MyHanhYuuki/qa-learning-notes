# Bài 05: Quản lý rủi ro và vấn đề

Bài này trình bày cách lập và duy trì risk register cho cả product risk và project risk theo likelihood × impact, chọn biện pháp giảm thiểu, đặt đường escalation, và xử lý ba vấn đề hay gặp nhất của đội test: scope creep, build giao trễ và môi trường ngừng hoạt động.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Bảng tóm tắt định nghĩa risk, project risk, product risk, risk analysis và risk control, cùng ví dụ chấm điểm rủi ro sản phẩm để lập kế hoạch test, đã có ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md#risk-based-testing). Bài này đi vào vận hành register trong suốt dự án.

## Khái niệm chính

### Rủi ro và vấn đề

| Khái niệm | Theo syllabus | Mục |
|---|---|---|
| Risk | Sự kiện, mối nguy, đe dọa hoặc tình huống tiềm ẩn mà nếu xảy ra sẽ gây tác động bất lợi | 5.2.1 |
| Risk likelihood | Xác suất xảy ra, lớn hơn 0 và nhỏ hơn 1 | 5.2.1 |
| Risk impact | Hậu quả nếu xảy ra | 5.2.1 |
| Risk level | Thước đo tạo bởi likelihood và impact; level càng cao càng cần xử lý | 5.2.1 |
| Định lượng và định tính | Định lượng: risk level = likelihood × impact. Định tính: dùng risk matrix. Có thể kết hợp | 5.2.3 |
| Rủi ro thành vấn đề | Syllabus dùng cụm "khi rủi ro đã nhận diện trở thành issue" trong ví dụ control directive: ưu tiên lại test | 5.3 |

Phân biệt rủi ro (chưa xảy ra, quản lý bằng giảm thiểu và dự phòng) với vấn đề (đã xảy ra, quản lý bằng xử lý và escalation) là cách dùng phổ biến trong quản lý dự án (nhận định).

### Project risk và product risk

ISTQB CTFL v4.0, mục 5.2.2:

| | Project risk | Product risk |
|---|---|---|
| Liên quan tới | Quản lý và kiểm soát dự án | Đặc tính chất lượng sản phẩm (ví dụ theo ISO 25010) |
| Nhóm hoặc ví dụ | Tổ chức: giao work product trễ, ước lượng sai, cắt giảm chi phí. Con người: thiếu kỹ năng, mâu thuẫn, vấn đề giao tiếp, thiếu người. Kỹ thuật: **scope creep**, công cụ hỗ trợ kém. Nhà cung cấp: bên thứ ba giao hỏng, công ty hỗ trợ phá sản | Thiếu hoặc sai chức năng, tính toán sai, lỗi runtime, kiến trúc kém, thuật toán không hiệu quả, thời gian phản hồi không đạt, trải nghiệm kém, lỗ hổng bảo mật |
| Hậu quả khi xảy ra | Ảnh hưởng lịch, ngân sách hoặc phạm vi | Người dùng không hài lòng; mất doanh thu, niềm tin, uy tín; thiệt hại cho bên thứ ba; chi phí bảo trì cao, quá tải hỗ trợ; chế tài hình sự; trường hợp cực đoan: thiệt hại vật chất, thương tích, tử vong |

### Phản ứng với rủi ro

ISTQB CTFL v4.0, mục 5.2.4: product risk control gồm risk mitigation (thực hiện hành động đã đề xuất để giảm risk level) và risk monitoring (bảo đảm biện pháp hiệu quả, lấy thêm thông tin để đánh giá tốt hơn, nhận diện rủi ro mới). Các lựa chọn phản ứng: giảm thiểu bằng testing, chấp nhận, chuyển giao, kế hoạch dự phòng.

Biện pháp giảm product risk bằng testing (mục 5.2.4):

| Biện pháp | Ví dụ |
|---|---|
| Chọn tester có kinh nghiệm và kỹ năng phù hợp loại rủi ro | Người hiểu đối soát test phần hoàn tiền |
| Mức độc lập testing phù hợp | Thanh toán có tester độc lập, không chỉ developer tự test |
| Review và static analysis | Review bảng tính phí trước khi code |
| Kỹ thuật và mức coverage phù hợp | Bảng quyết định cho quy tắc phí |
| Test type phù hợp đặc tính chất lượng bị ảnh hưởng | Performance test cho đợt khuyến mãi |
| Dynamic testing, kể cả regression | Regression thanh toán mỗi build |

Kết quả product risk analysis còn dùng để xác định có cần hoạt động ngoài testing để giảm rủi ro không (mục 5.2.3).

Syllabus không mô tả biện pháp cho project risk. Theo thực tế (nhận định), project risk thường được xử lý bằng kế hoạch dự phòng, chuyển giao (hợp đồng, SLA với nhà cung cấp) và escalation, vì testing không làm giảm được likelihood của "sandbox đối tác ngừng".

### Escalation

Syllabus không có mục riêng về escalation. Cơ sở liên quan: test control đưa ra hành động khắc phục, ví dụ thêm nguồn lực, điều chỉnh lịch (mục 5.3); progress report nêu trở ngại, rủi ro mới và thay đổi (mục 5.3.2); hết thời gian hoặc ngân sách chỉ là exit criteria hợp lệ khi bên liên quan đã xem xét và chấp nhận rủi ro (mục 5.1.3). Đường escalation dưới đây là nhận định.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Register sống hay register chết

**Tình huống minh họa.** Đội lập risk register 25 dòng ở buổi khởi động dự án, rồi không mở lại. Tuần 5, sandbox đối tác ngừng 3 ngày, đúng rủi ro dòng 7. Dòng 7 ghi "phương án: dùng mock", nhưng không ai làm mock.

Register chỉ có giá trị khi được dùng. Thói quen tối thiểu:

| Việc | Tần suất | Ai |
|---|---|---|
| Rà 5 rủi ro điểm cao nhất, cập nhật likelihood, impact | Hằng tuần | Trưởng nhóm test cùng PM |
| Kiểm tra biện pháp đã làm chưa, có hiệu quả không (risk monitoring, mục 5.2.4) | Hằng tuần | Người phụ trách rủi ro |
| Thêm rủi ro mới từ bug, blocker, thay đổi phạm vi | Khi phát sinh | Bất kỳ ai, trưởng nhóm duyệt |
| Đóng rủi ro đã qua hoặc đã giảm đủ | Khi phát sinh | Trưởng nhóm |
| Đưa rủi ro mới và thay đổi vào progress report | Theo kỳ báo cáo | Trưởng nhóm (mục 5.3.2) |

Mỗi dòng cần: người phụ trách (một người, không phải "đội"), **dấu hiệu kích hoạt** (khi nào coi là đã xảy ra) và phương án dự phòng đã sẵn sàng hay chưa.

### 2. Thang điểm và cách chấm

Syllabus định nghĩa likelihood là xác suất từ 0 đến 1 (mục 5.2.1). Trên thực tế, đội thường dùng thang 1–5 cho dễ chấm (nhận định). Ghi rõ ý nghĩa từng mức để tránh mỗi người hiểu một kiểu:

| Mức | Likelihood (gợi ý) | Impact (gợi ý, sản phẩm thương mại điện tử) |
|---|---|---|
| 1 | Hiếm, dưới 10% | Lỗi hiển thị nhỏ, có cách tránh |
| 2 | Thấp, 10–30% | Phiền người dùng, không mất dữ liệu hay tiền |
| 3 | Trung bình, 30–50% | Một luồng chính hỏng với một nhóm người dùng |
| 4 | Cao, 50–80% | Luồng chính hỏng diện rộng, hoặc sai tiền với số ít khách |
| 5 | Gần chắc chắn, trên 80% | Sai tiền diện rộng, lộ dữ liệu, vi phạm pháp lý |

Ngưỡng hành động gợi ý: 15–25 cần biện pháp và người phụ trách ngay; 8–14 có biện pháp và theo dõi hằng tuần; dưới 8 chấp nhận và theo dõi.

### 3. Scope creep

Scope creep là một project risk kỹ thuật trong syllabus (mục 5.2.2).

**Tình huống minh họa.** Sprint 2, PO thêm ba yêu cầu "nhỏ" qua chat: đổi màu nút, thêm trường ghi chú, cho phép trả sau với đơn có voucher. Yêu cầu thứ ba đụng tới công thức phí và hạn mức, phần rủi ro cao nhất. Không ai ước lượng lại; tester phát hiện ngày thứ 8.

Cách xử lý:
1. **Một cửa vào duy nhất**: yêu cầu mới phải vào backlog hoặc change log, không qua chat riêng.
2. **Đánh giá tác động test cho mỗi thay đổi**: phần mới, phần làm lại, regression, rủi ro (xem [Bài 01](01-uoc-luong-test.md#5-ước-lượng-lại-khi-phạm-vi-đổi)).
3. **Phân loại**: thay đổi không đụng vùng rủi ro cao thì có thể nhận trong buffer; thay đổi đụng vùng rủi ro cao phải có quyết định của PO về đánh đổi.
4. **Hiển thị tích lũy**: trong báo cáo tuần, ghi tổng công do thay đổi phạm vi. Từng thay đổi nhỏ không ai thấy; tổng 4 ngày-người thì ai cũng thấy.

### 4. Build giao trễ hoặc giao kém

Giao work product trễ là project risk tổ chức (mục 5.2.2). Không đạt entry criteria làm hoạt động khó hơn, tốn thời gian, chi phí và rủi ro hơn (mục 5.1.3).

**Tình huống minh họa.** Build sprint 2 hẹn ngày N3, giao ngày N6, smoke fail 3/15. Còn 4 ngày tới code freeze.

| Lựa chọn | Lợi | Hại |
|---|---|---|
| Từ chối build tới khi smoke đạt | Không tốn công test trên build hỏng | Mất thêm ngày |
| Test phần không bị smoke fail ảnh hưởng | Tận dụng thời gian | Phải test lại sau khi có build sửa |
| Nén thực thi vào thời gian còn lại | Giữ lịch trên giấy | Phần rủi ro thấp gần như không được test, chất lượng thông tin giảm |
| Lùi code freeze | Đủ thời gian test | Ảnh hưởng ngày release |

Senior không tự chọn một mình. Senior đưa bảng lựa chọn này kèm đề xuất cho PM và PO trong ngày, ghi vào progress report (mục 5.3.2). Lâu dài: đặt entry criteria rõ (smoke đạt, build có ghi chú thay đổi) và theo dõi số ngày build trễ qua các sprint để có dữ liệu cho retrospective.

### 5. Môi trường ngừng hoạt động

**Tình huống minh họa.** Staging dùng chung với hai đội khác. Một đội deploy cấu hình mới làm hỏng kết nối cổng thanh toán; đội test mất 1,5 ngày mới biết nguyên nhân.

Configuration management ghi lại thành phần, quan hệ và version của môi trường test; môi trường đã được duyệt cho test là baseline và chỉ đổi qua quy trình change control chính thức (mục 5.4). Áp dụng thực tế (nhận định):

- **Phòng ngừa**: lịch deploy lên môi trường dùng chung, thông báo trước; môi trường riêng cho giai đoạn test cuối nếu được.
- **Phát hiện nhanh**: smoke môi trường tự động chạy đầu mỗi ngày và sau mỗi deploy.
- **Khi hỏng**: báo blocker ngay, chuyển sang task không cần môi trường ([Bài 03](03-phan-bo-va-quan-ly-task.md#5-xử-lý-task-bị-chặn)), ghi thời gian mất.
- **Sau sự cố**: cộng tổng thời gian mất do môi trường trong tháng, đưa vào báo cáo kèm đề xuất cụ thể (ví dụ một môi trường riêng tốn X, tiết kiệm Y ngày-người mỗi tháng).

### 6. Escalation đúng lúc và đúng cách

Escalation không phải là phàn nàn lên trên. Đó là chuyển quyết định tới người có thẩm quyền khi vấn đề vượt quyền hạn hoặc khả năng của cấp hiện tại.

```mermaid
flowchart TD
    A["Phát hiện vấn đề hoặc rủi ro đã kích hoạt"] --> B{"Đội tự xử lý được trong ngày?"}
    B -- "Có" --> C["Xử lý, ghi vào progress report"]
    B -- "Không" --> D["Cấp 1: trưởng nhóm test với tech lead hoặc PO"]
    D --> E{"Cần đổi phạm vi, lịch hoặc nguồn lực?"}
    E -- "Không" --> C
    E -- "Có" --> F["Cấp 2: PM với PO, đưa bảng lựa chọn và đề xuất"]
    F --> G{"Ảnh hưởng ngày release, hợp đồng hoặc khách hàng?"}
    G -- "Không" --> H["PM và PO quyết định, cập nhật kế hoạch"]
    G -- "Có" --> I["Cấp 3: chủ dự án hoặc nhà tài trợ, quyết định có ghi lại"]
```

Một escalation tốt có (nhận định):

| Phần | Ví dụ |
|---|---|
| Vấn đề trong một câu | Sandbox đối tác ngừng từ 9 giờ hôm qua, chưa có lịch khôi phục |
| Ảnh hưởng | 18 case US-1 chưa chạy; nếu ngừng quá N7, exit criteria "100% rủi ro cao" không đạt |
| Đã thử gì | Gọi đầu mối đối tác 2 lần; chuyển sang mock cho mã lỗi; dời việc khác lên |
| Lựa chọn | (a) Chờ tới N7, (b) go có điều kiện với US-1 chỉ test trên mock, (c) lùi release 3 ngày |
| Đề xuất | (a) và chuẩn bị (b); quyết định cuối vào N7 lúc 10 giờ |
| Cần gì từ người nhận | Liên hệ cấp quản lý của đối tác để có lịch khôi phục |
| Hạn quyết định | N7, 10 giờ |

Escalate quá muộn thì mất lựa chọn; escalate mọi thứ thì mất niềm tin. Quy tắc gợi ý: escalate khi vấn đề đe dọa milestone hoặc exit criteria và cấp hiện tại không có quyền đổi phạm vi, lịch hay nguồn lực (nhận định).

## Ví dụ thực tế

Bối cảnh giả định: release "Mua trước trả sau" của app "Chợ Nhanh" ([Bài 02](02-lap-ke-hoach-va-wbs.md#ví-dụ-thực-tế)). Thang 1–5, điểm = likelihood × impact (cách tính theo mục 5.2.3, thang là nhận định).

### Risk register (trích, cập nhật S2-N4)

| ID | Rủi ro | Loại | L | I | Điểm | Phản ứng (mục 5.2.4) | Biện pháp | Dấu hiệu kích hoạt | Người phụ trách | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|---|
| PR1 | Tính phí sai theo ngưỡng giá trị đơn | Product | 3 | 5 | 15 | Giảm bằng testing | Review bảng phí với BA, kế toán; bảng quyết định; test API tự động | Bug tính phí mới sau vòng 1 | S | Đang giảm: 0 bug mới 3 ngày |
| PR2 | Trừ hạn mức hai lần khi thanh toán lặp | Product | 4 (tăng từ 3) | 5 | 20 | Giảm bằng testing; dự phòng | Exploratory thanh toán lặp; developer thêm idempotency key; cảnh báo production | BUG-224 đã xảy ra | S, tech lead | Mở, ưu tiên 1 |
| PR3 | Đối tác từ chối nhưng app báo duyệt | Product | 3 | 4 | 12 | Giảm bằng testing | Mock 8 mã lỗi, test sandbox thật | Mã lỗi mới chưa có trong tài liệu | T | Đang giảm |
| PR4 | Nhắc hạn sai giờ | Product | 3 | 2 | 6 | Chấp nhận, theo dõi | Test luồng chính | | J | Theo dõi |
| PJ1 | Sandbox đối tác ngừng (đã báo bảo trì S2-N6) | Project, nhà cung cấp | 4 | 4 | 16 | Dự phòng | Chạy xong US-1 vòng 2 trên sandbox trước S2-N6; mock; buffer 2 ngày | Sandbox lỗi quá 2 giờ | S | Đã dời lịch |
| PJ2 | Build sprint 2 trễ | Project, tổ chức | 3 | 4 | 12 | Dự phòng | Entry criteria smoke; chuẩn bị case trước | Build chưa có lúc N3 12 giờ | PM | Đúng hạn |
| PJ3 | Thay đổi phạm vi giữa sprint | Project, kỹ thuật (scope creep) | 4 | 3 | 12 | Giảm, escalation | Change log, đánh giá tác động mỗi yêu cầu | Yêu cầu qua chat không vào backlog | PO, S | Đã xảy ra 1 lần, đã ước lượng lại |
| PJ4 | Chỉ một người hiểu đối soát | Project, con người | 2 | 4 | 8 | Giảm | J pair với S, checklist | Người này nghỉ đột xuất | S | Đang giảm |
| PJ5 | Staging dùng chung bị đội khác deploy đè | Project, kỹ thuật | 3 | 3 | 9 | Giảm, dự phòng | Lịch deploy; smoke môi trường tự động mỗi sáng | Smoke môi trường fail | DevOps | Theo dõi |

### Ma trận rủi ro (định tính, mục 5.2.3)

| Likelihood \ Impact | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| **4** | | PJ3 | PJ1 | **PR2** |
| **3** | PR4 | PJ5 | PR3, PJ2 | PR1 |
| **2** | | | PJ4 | |

### Nhật ký vấn đề (rủi ro đã thành vấn đề)

| Ngày | Vấn đề | Từ rủi ro | Hành động | Escalation | Kết quả |
|---|---|---|---|---|---|
| S2-N2 | BUG-224 trừ hạn mức hai lần | PR2 | Ưu tiên lại: thêm 12 case thanh toán lặp (control directive, mục 5.3) | Cấp 1: tech lead | Sửa N4, xác minh N5 |
| S2-N3 | PO thêm "trả sau cho đơn có voucher" qua chat | PJ3 | Ước lượng tác động: 2,5 ngày-người, đụng PR1 | Cấp 2: PM, PO | PO dời sang release sau |

## Lỗi hay gặp / hiểu nhầm

- **Chỉ ghi product risk.** Syllabus có hai loại; project risk ảnh hưởng lịch, ngân sách, phạm vi (mục 5.2.2).
- **Register lập một lần rồi bỏ.** Risk monitoring bảo đảm biện pháp hiệu quả và nhận diện rủi ro mới (mục 5.2.4).
- **Người phụ trách là "cả đội".** Không ai chịu trách nhiệm thì không ai làm (nhận định).
- **Không có dấu hiệu kích hoạt.** Đội không biết rủi ro đã thành vấn đề cho tới khi quá muộn (nhận định).
- **Coi mọi rủi ro đều giảm được bằng testing.** Có thể chấp nhận, chuyển giao, dự phòng (mục 5.2.4); project risk từ nhà cung cấp không giảm được bằng test thêm.
- **Nhận thay đổi phạm vi qua chat.** Scope creep là project risk (mục 5.2.2); mỗi thay đổi cần đánh giá tác động.
- **Nén lịch khi build trễ mà không báo.** Lệch phải vào progress report kèm lựa chọn (mục 5.3.2).
- **Escalate không kèm lựa chọn và đề xuất.** Người nhận phải tự làm phần phân tích (nhận định).

## Câu hỏi tự kiểm

1. Dự án mới bắt đầu, PM nhờ bạn lập risk register cho phần test. Bạn bắt đầu thế nào và giữ nó "sống" ra sao?

<details><summary>Đáp án gợi ý</summary>

**Nhận diện**: buổi workshop 60–90 phút với PO, BA, tech lead, DevOps (brainstorming, workshop là kỹ thuật syllabus nêu, mục 5.2.3). Chia hai nhóm: product risk theo đặc tính chất lượng, project risk theo tổ chức, con người, kỹ thuật, nhà cung cấp (mục 5.2.2).

**Đánh giá**: likelihood, impact với thang có định nghĩa rõ, ghi lý do. Mỗi dòng có người phụ trách, biện pháp, dấu hiệu kích hoạt.

**Giữ sống**:
- Rà top 5 hằng tuần.
- Thêm rủi ro từ bug và blocker.
- Đưa rủi ro mới và thay đổi vào progress report (mục 5.3.2).

Đánh đổi: register quá chi tiết (50 dòng) thì không ai đọc. Giữ 10–20 dòng quan trọng.

</details>

2. Rủi ro "sandbox đối tác ngừng" có điểm cao. Đồng nghiệp đề xuất "test kỹ hơn phần tích hợp" làm biện pháp. Bạn nhận xét gì?

<details><summary>Đáp án gợi ý</summary>

Đây là project risk loại nhà cung cấp (mục 5.2.2). Test kỹ hơn không làm giảm xác suất sandbox ngừng. Phản ứng hợp lý:
- **Kế hoạch dự phòng** (mục 5.2.4): mock hoặc service virtualization cho luồng chính và mã lỗi; sắp lịch để test cần sandbox chạy sớm; buffer có tên.
- **Chuyển giao một phần**: thỏa thuận lịch bảo trì, đầu mối hỗ trợ với đối tác.
- **Escalation**: quy định rõ ai gọi đối tác khi ngừng quá X giờ.

"Test kỹ hơn phần tích hợp" là biện pháp đúng cho product risk liên quan (ví dụ xử lý sai mã lỗi), không phải cho rủi ro này.

</details>

3. PO liên tục thêm yêu cầu nhỏ qua chat. Mỗi cái chỉ vài giờ, nhưng sau 2 tuần đội test trễ 4 ngày. Bạn xử lý thế nào mà không làm căng thẳng quan hệ?

<details><summary>Đáp án gợi ý</summary>

Scope creep là project risk (mục 5.2.2). Đề xuất:
- Mọi yêu cầu vào backlog hoặc change log.
- Đánh giá tác động test cho từng yêu cầu (phần mới, làm lại, regression).
- Trong báo cáo tuần có dòng "công do thay đổi phạm vi: 4 ngày-người, 7 yêu cầu".

Trình bày với PO như dữ liệu giúp PO ra quyết định, không như lời trách: "đây là tổng tác động; anh chị muốn đổi lại phần nào?". Đánh đổi: thêm chút thủ tục cho yêu cầu nhỏ. Có thể cho phép yêu cầu dưới 1 giờ và không đụng vùng rủi ro cao được nhận trong buffer, vẫn ghi lại.

</details>

4. Build giao trễ 3 ngày và smoke fail 3/15 case. Còn 4 ngày tới code freeze. PM nói "cứ test đi, cố gắng". Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Entry criteria không đạt làm testing khó hơn, tốn hơn, rủi ro hơn (mục 5.1.3).

- **Ngay**: trả danh sách smoke fail cho developer kèm mức độ chặn; test phần không bị ảnh hưởng để tận dụng thời gian.
- **Trong ngày**, đưa PM bảng lựa chọn:
  - Nén thực thi: phần rủi ro thấp gần như không test.
  - Lùi code freeze 2 ngày.
  - Giảm phạm vi release.
  - Chấp nhận release với phạm vi test giảm, rủi ro còn lại ghi rõ.
- **Kèm đề xuất** của bạn. Ghi vào progress report (mục 5.3.2) và nhật ký vấn đề.

"Cố gắng" không phải là kế hoạch. Nếu chọn nén lịch, bên liên quan cần biết rõ phần nào không được test (mục 5.1.3).

</details>

5. Môi trường staging dùng chung bị đội khác deploy đè ba lần trong tháng, mỗi lần đội test mất nửa ngày đến một ngày. Bạn đề xuất gì và trình bày thế nào?

<details><summary>Đáp án gợi ý</summary>

**Thu dữ liệu**: tổng thời gian mất (ví dụ 2,5 ngày × 3 người = 7,5 ngày-người), các mốc bị ảnh hưởng.

**Đề xuất theo mức chi phí**:
- Lịch deploy và thông báo trước.
- Smoke môi trường tự động sau mỗi deploy.
- Áp dụng configuration management: môi trường đã duyệt là baseline, chỉ đổi qua change control (mục 5.4).
- Một môi trường riêng cho giai đoạn test cuối.

So chi phí của môi trường riêng với 7,5 ngày-người mỗi tháng. Trình bày cho người quản lý hạ tầng, không chỉ phàn nàn trong đội. Đánh đổi: môi trường riêng tốn tiền và công bảo trì; có thể chỉ cần trong 2 tuần trước release.

</details>

6. Bạn phát hiện một vấn đề có thể làm trễ release nhưng chưa chắc chắn (sandbox đối tác chập chờn, chưa ngừng hẳn). Escalate ngay hay chờ?

<details><summary>Đáp án gợi ý</summary>

Escalate quá muộn làm mất lựa chọn; escalate mọi thứ làm mất niềm tin (nhận định). Cách cân bằng:

- **Báo sớm dưới dạng rủi ro**: cập nhật register (likelihood tăng), báo trong progress report (rủi ro mới và thay đổi, mục 5.3.2), thông báo cấp 1 (tech lead, PO) kèm dấu hiệu kích hoạt cụ thể.
- **Escalate lên cấp 2 khi dấu hiệu kích hoạt xảy ra**, kèm lựa chọn và hạn quyết định. Ví dụ: ngừng quá 2 giờ trong giờ làm việc, hoặc ảnh hưởng milestone.

Như vậy người quản lý không bị bất ngờ, mà cũng không bị kéo vào mọi chuyện nhỏ.

</details>

7. (Ôn khái niệm) Kể bốn nhóm project risk theo syllabus, mỗi nhóm một ví dụ, và các lựa chọn phản ứng với product risk.

<details><summary>Đáp án gợi ý</summary>

Bốn nhóm project risk (mục 5.2.2):
- **Tổ chức**: giao work product trễ, ước lượng sai, cắt giảm chi phí.
- **Con người**: thiếu kỹ năng, mâu thuẫn, vấn đề giao tiếp, thiếu người.
- **Kỹ thuật**: scope creep, công cụ hỗ trợ kém.
- **Nhà cung cấp**: bên thứ ba giao hỏng, công ty hỗ trợ phá sản.

Phản ứng với product risk (mục 5.2.4): giảm thiểu bằng testing, chấp nhận, chuyển giao, kế hoạch dự phòng.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 5.1.3, 5.2, 5.2.1, 5.2.2, 5.2.3, 5.2.4, 5.3, 5.3.2, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Risk-based testing cơ bản trong repo: [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md#risk-based-testing)
