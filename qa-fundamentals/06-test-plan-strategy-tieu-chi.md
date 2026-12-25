# Bài 06: Test plan, test strategy và tiêu chí vào/ra

Bài này trình bày test plan, test strategy và test approach, entry và exit criteria (Definition of Ready, Definition of Done), risk-based testing; phần thực chiến đi vào lập kế hoạch test theo rủi ro với bảng chấm điểm thật, giữ exit criteria dưới áp lực release, và trình bày "chưa sẵn sàng release" bằng dữ liệu.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Test plan

ISTQB CTFL v4.0, mục 5.1.1: test plan mô tả test objective, nguồn lực và quy trình cho một dự án test. Nó ghi phương tiện và lịch để đạt objective, giúp bảo đảm hoạt động test đáp ứng tiêu chí, là kênh giao tiếp với đội và bên liên quan, và cho thấy testing tuân theo test policy, test strategy hoặc giải thích chỗ lệch. Quá trình lập kế hoạch quan trọng ngang tài liệu: nó buộc tester đối mặt trước với rủi ro, lịch, con người, công cụ, chi phí.

| Phần (mục 5.1.1) | Ví dụ nội dung |
|---|---|
| Context of testing | Test scope, test objectives, test basis |
| Assumptions và constraints | Giả định và ràng buộc |
| Stakeholders | Vai trò, trách nhiệm, nhu cầu tuyển và đào tạo |
| Communication | Hình thức, tần suất, mẫu tài liệu |
| Risk register | Product risk, project risk |
| Test approach | Test level, type, technique, deliverable, entry và exit criteria, mức độc lập, metric, test data, test environment, điểm lệch khỏi policy và strategy |
| Budget và schedule | Ngân sách, lịch |

Trong SDLC lặp, kế hoạch chia thành release planning và iteration planning (mục 5.1.2).

### Test strategy và test approach

Syllabus không định nghĩa đầy đủ test strategy; nó nêu test plan tuân theo hoặc giải thích lệch khỏi test strategy (mục 5.1.1), ngữ cảnh ảnh hưởng tới test strategy (mục 1.4.2), và tester thống nhất test strategy với developer (mục 1.5.2). Cách phân biệt dưới đây là nhận định:

| | Test policy | Test strategy | Test approach (trong test plan) |
|---|---|---|---|
| Phạm vi | Toàn tổ chức | Tổ chức hoặc dòng sản phẩm | Một dự án, release hoặc test level |
| Tính ổn định | Rất ít đổi | Ít đổi | Đổi theo dự án |
| Ví dụ | "Mọi thay đổi lên production phải qua test độc lập" | "Hệ thống thanh toán dùng risk-based testing, regression tự động trong CI, test hiệu năng trước mỗi release lớn" | "Release 3.8: system test 2 tuần, phủ 100% acceptance criteria của 12 user story" |

### Entry criteria và exit criteria

ISTQB CTFL v4.0, mục 5.1.3:

| | Entry criteria | Exit criteria |
|---|---|---|
| Định nghĩa | Điều kiện tiên quyết để bắt đầu một hoạt động | Những gì phải đạt để tuyên bố hoàn thành |
| Ví dụ điển hình | Sẵn sàng nguồn lực (người, công cụ, môi trường, test data, ngân sách, thời gian); sẵn sàng testware; chất lượng ban đầu của test object (mọi smoke test đã đạt) | Thước đo độ kỹ (coverage, số defect chưa xử lý, defect density, số test fail); tiêu chí có/không (đã chạy hết test theo kế hoạch, đã làm static testing, mọi regression test đã tự động hóa) |
| Trong Agile | Definition of Ready | Definition of Done: metric khách quan cho hạng mục release được |

Hết thời gian hoặc ngân sách cũng có thể là exit criteria hợp lệ, **nếu các bên liên quan đã xem xét và chấp nhận rủi ro go-live mà không test thêm** (mục 5.1.3). Entry và exit criteria nên định nghĩa cho từng test level.

### Risk-based testing

ISTQB CTFL v4.0, mục 5.2: hoạt động test được chọn, ưu tiên và quản lý dựa trên risk analysis và risk control. Tổng quan ngắn: [modern-testing-practices, mục 4](../modern-testing-practices/README.md#4-risk-based-testing).

| Khái niệm | Theo syllabus | Mục |
|---|---|---|
| Risk level | Tạo bởi risk likelihood (xác suất, lớn hơn 0 và nhỏ hơn 1) và risk impact (hậu quả) | 5.2.1 |
| Project risk và product risk | Project: tổ chức, con người, kỹ thuật, nhà cung cấp, ảnh hưởng lịch, ngân sách, phạm vi. Product: đặc tính chất lượng sản phẩm | 5.2.2 |
| Risk analysis | Risk identification và risk assessment; định lượng thì risk level = likelihood × impact, định tính thì dùng risk matrix | 5.2.3 |
| Risk control | Risk mitigation và risk monitoring; phản ứng: giảm bằng testing, chấp nhận, chuyển giao, kế hoạch dự phòng | 5.2.4 |

Kết quả product risk analysis dùng để: xác định phạm vi test; chọn test level, test type; chọn kỹ thuật và mức coverage; ước lượng công sức; ưu tiên test để tìm defect nghiêm trọng sớm; xem có cần hoạt động ngoài testing (mục 5.2.3). Biện pháp giảm rủi ro bằng testing gồm: chọn tester có kinh nghiệm phù hợp loại rủi ro, mức độc lập phù hợp, review và static analysis, kỹ thuật và coverage phù hợp, test type phù hợp, dynamic testing kể cả regression (mục 5.2.4).

### Ước lượng, theo dõi và báo cáo

- **Ước lượng** (mục 5.1.4): ước lượng dựa trên giả định và luôn có sai số, cần nói rõ với các bên. Bốn kỹ thuật: theo tỉ lệ, ngoại suy, Wideband Delphi (Planning Poker là biến thể), three-point estimation với E = (a + 4m + b) / 6.
- **Test control** (mục 5.3): ví dụ chỉ đạo điều chỉnh gồm ưu tiên lại test khi rủi ro thành sự cố, đánh giá lại entry hoặc exit criteria sau khi làm lại, điều chỉnh lịch khi môi trường giao chậm, thêm nguồn lực.
- **Metric** (mục 5.3.1): tiến độ dự án, tiến độ test, chất lượng sản phẩm, defect, rủi ro (residual risk level), coverage, chi phí.
- **Test completion report** (mục 5.3.2): tóm tắt; đánh giá testing và chất lượng sản phẩm theo test plan gốc (objective, exit criteria); điểm lệch so với kế hoạch; trở ngại; metric; **rủi ro chưa giảm thiểu, defect chưa sửa**; bài học.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Lập kế hoạch test theo rủi ro bằng bảng chấm điểm

**Tình huống minh họa.** Ví điện tử "Ví Xanh" làm release "trả góp qua ví" trong 3 tuần (15 ngày làm việc), đội test 2 người. Người thứ nhất làm toàn thời gian nhưng 3 ngày đầu chờ bản build có tính năng, còn 12 ngày; người thứ hai kiêm dự án khác, chỉ dành 40% thời gian, tức 6 ngày. Tổng cộng có 18 ngày công test, trong khi ước lượng sơ bộ cần 30 ngày công nếu test đều mọi thứ.

Senior không cắt đều 40% mọi phần. Senior chấm điểm rủi ro cùng PO, BA, developer lead trong một buổi 60 phút. Thang 1–5 cho likelihood và impact là quy ước phổ biến, không phải thang của syllabus (nhận định); cách tính risk level = likelihood × impact theo mục 5.2.3.

| # | Rủi ro | Loại | Likelihood (1–5) | Impact (1–5) | Điểm | Lý do chấm |
|---|---|---|---|---|---|---|
| R1 | Tính sai số tiền mỗi kỳ trả góp khi có phí và làm tròn | Product | 4 | 5 | 20 | Công thức mới, nhiều quy tắc làm tròn; sai là sai tiền khách |
| R2 | Trừ tiền kỳ trả góp hai lần khi job chạy lại | Product | 3 | 5 | 15 | Job định kỳ mới, có cơ chế retry |
| R3 | Đối tác tài chính từ chối hồ sơ nhưng app hiển thị "đã duyệt" | Product | 3 | 4 | 12 | Tích hợp mới, nhiều mã lỗi |
| R4 | Môi trường sandbox của đối tác không ổn định | Project | 4 | 3 | 12 | Đối tác đã báo bảo trì giữa tháng |
| R5 | Thông báo nhắc kỳ hạn gửi sai ngày | Product | 3 | 3 | 9 | Dùng lại module thông báo có sẵn |
| R6 | Màn hình lịch trả góp lệch trên máy màn hình nhỏ | Product | 3 | 2 | 6 | Component giao diện có sẵn |
| R7 | Văn bản điều khoản hiển thị sai phiên bản | Product | 2 | 3 | 6 | Nội dung do bộ phận pháp chế cung cấp |

Điểm được chuyển thành mức độ test cụ thể:

| Điểm | Mức độ test | Áp dụng | Phân bổ công |
|---|---|---|---|
| 15–25 | Sâu: kỹ thuật black-box đầy đủ (giá trị biên, bảng quyết định), review công thức với BA, test tự động mức API, tester kinh nghiệm nhất phụ trách | R1, R2 | khoảng 9 ngày |
| 10–14 | Vừa: test theo acceptance criteria và mã lỗi chính, service virtualization dự phòng cho môi trường | R3, R4 | khoảng 5 ngày |
| 5–9 | Nhẹ: test luồng chính, exploratory ngắn | R5, R6, R7 | khoảng 2 ngày |
| Dự phòng | Confirmation và regression sau khi sửa | | khoảng 2 ngày |

Biện pháp lấy từ danh sách của mục 5.2.4 (tester phù hợp, kỹ thuật và coverage phù hợp, review). R4 là project risk nên phản ứng gồm kế hoạch dự phòng, không chỉ testing. R1 còn có một biện pháp ngoài testing: BA và kế toán ký xác nhận bảng ví dụ tính tiền trước khi code (mục 5.2.3: xem xét hoạt động ngoài testing).

Những gì senior lưu ý khi dùng bảng (nhận định):

- **Chấm cùng nhiều người**: tester chấm một mình thường đánh giá impact kinh doanh sai.
- **Ghi lý do chấm**: không có lý do thì không ai xem lại được.
- **Bảng là tài liệu sống**: risk monitoring yêu cầu cập nhật khi có thông tin mới (mục 5.2.4). Ví dụ R1 tìm thấy 6 defect trong tuần đầu thì likelihood tăng, phạm vi test tăng theo.
- **Thứ tự chạy theo điểm**: test của R1, R2 chạy đầu tiên để defect nghiêm trọng lộ sớm (mục 5.1.5).

### 2. Giữ exit criteria dưới áp lực release

**Tình huống minh họa.** Còn 2 ngày tới release. Exit criteria đã thống nhất: không còn defect severity cao mở, 100% test của rủi ro điểm từ 15 trở lên đã chạy và đạt. Thực tế: còn 1 defect severity cao (R2, trừ tiền hai lần khi job chạy lại), 85% test của R1 đã chạy. Giám đốc sản phẩm nói: "Ngày release đã thông báo cho đối tác, không lùi được."

Exit criteria không phải luật bất biến, nhưng thay đổi chúng phải là quyết định có ý thức. Syllabus chấp nhận kết thúc test khi chưa đạt exit criteria, với điều kiện các bên liên quan đã xem xét và chấp nhận rủi ro go-live (mục 5.1.3). Việc của senior là bảo đảm điều kiện đó có thật:

1. **Nêu trạng thái bằng số**, không bằng cảm giác: đạt gì, chưa đạt gì so với exit criteria đã ký.
2. **Mô tả rủi ro cụ thể của từng điểm chưa đạt**: R2 xảy ra khi nào, bao nhiêu khách có thể bị ảnh hưởng, tiền có hoàn tự động không.
3. **Đưa ra các lựa chọn**, không chỉ "go" hoặc "no-go":
   - Release đúng ngày nhưng tắt job retry, xử lý tay các kỳ lỗi.
   - Release cho 5% người dùng.
   - Lùi 3 ngày để sửa và test lại.
4. **Ghi lại quyết định**: ai chấp nhận rủi ro nào, kèm biện pháp theo dõi sau release. Thông tin này vào test completion report ở phần rủi ro chưa giảm thiểu và defect chưa sửa (mục 5.3.2).

Senior không tự ý hạ exit criteria cho kịp lịch, và cũng không dùng exit criteria như quyền phủ quyết. Quyết định release thuộc các bên liên quan; tester bảo đảm họ quyết định với thông tin đầy đủ.

### 3. Trình bày "chưa sẵn sàng release" bằng dữ liệu

**Tình huống minh họa.** Cùng release trên, sau khi rà lại, senior đánh giá chưa nên release. Cách trình bày trong buổi go/no-go 15 phút:

| Phần | Nội dung mẫu | Metric (mục 5.3.1) |
|---|---|---|
| Kết luận trước | "Khuyến nghị: chưa release toàn bộ. Lựa chọn khả thi: release cho 5% người dùng với job retry tắt." | |
| Exit criteria | 1 defect severity cao mở (cần 0); 85% test R1 đã chạy (cần 100%) | Defect, test progress |
| Rủi ro còn lại | R2: nếu job chạy lại, khách bị trừ tiền kỳ hai lần; ước tính 2–3% kỳ trả góp mỗi ngày có retry, theo log staging | Risk metric (residual risk) |
| Xu hướng | Defect mới của R1: tuần 1 có 6, tuần 2 có 4, tuần 3 có 3, chưa về 0 | Defect found theo thời gian |
| Phần chưa test | 15% test R1: các kỳ có phí phạt trễ hạn | Coverage |
| Cần gì để đạt | Sửa R2 (developer ước lượng 1 ngày), chạy nốt R1 và regression (1,5 ngày) | |

```mermaid
flowchart TD
    A["Đối chiếu kết quả với exit criteria"] --> B{"Đạt hết?"}
    B -- "Có" --> G["Khuyến nghị release"]
    B -- "Không" --> C["Mô tả rủi ro của từng điểm chưa đạt"]
    C --> D["Đưa các lựa chọn: lùi lịch, giảm phạm vi, release giới hạn, cách làm tạm"]
    D --> E{"Các bên liên quan chấp nhận rủi ro?"}
    E -- "Có" --> F["Ghi người quyết định, rủi ro chấp nhận, biện pháp theo dõi"]
    E -- "Không" --> H["Lùi release, cập nhật kế hoạch test"]
    F --> G2["Release có điều kiện"]
```

Nguyên tắc trình bày (nhận định):

- **Kết luận trước, chi tiết sau**: người quyết định thường chỉ có vài phút.
- **Rủi ro diễn đạt bằng hậu quả kinh doanh** (tiền, khách hàng, pháp lý), không bằng số test case.
- **Luôn đi kèm lựa chọn và chi phí của từng lựa chọn.**
- **Giọng trung tính**: syllabus nhắc tester thường là người mang tin xấu và cần truyền đạt xây dựng (mục 1.5.1).

### 4. Ước lượng khi bị yêu cầu "cho một con số"

**Tình huống minh họa.** PM hỏi: "Test tính năng trả góp mất bao lâu? Cho một con số."

Senior tách nhỏ công việc theo rủi ro, rồi dùng three-point estimation cho phần lớn nhất (mục 5.1.4). Ví dụ R1: lạc quan 3 ngày, khả năng cao nhất 5, bi quan 10, nên E = (3 + 4×5 + 10) / 6 = 5,5 ngày.

Senior đưa con số kèm giả định: môi trường sẵn sàng từ ngày đầu, công thức đã được BA xác nhận, số defect ở mức trung bình. Syllabus nhấn mạnh phải nói rõ ước lượng dựa trên giả định và luôn có sai số (mục 5.1.4). Khi giả định bị vi phạm, ví dụ môi trường đối tác giao chậm 3 ngày, senior báo ngay trong test progress report kèm ảnh hưởng tới lịch, thay vì đợi tới cuối (mục 5.3, 5.3.2).

### 5. Entry criteria bị bỏ qua

**Tình huống minh họa.** Build vào system test mà smoke test fail 4/20 case; đội vẫn bắt đầu "cho kịp lịch". Hai ngày đầu, tester liên tục bị chặn, báo các defect trùng nhau, rồi phải test lại từ đầu khi có build mới.

Không đạt entry criteria làm hoạt động khó hơn, tốn thời gian, chi phí và rủi ro hơn (mục 5.1.3). Senior trả build về kèm danh sách smoke fail, đồng thời dùng thời gian đó để chuẩn bị test data, môi trường. Nếu bị yêu cầu vẫn bắt đầu, senior giới hạn phạm vi vào phần không bị chặn và ghi lại chi phí test lại vào báo cáo tiến độ, để retrospective có số liệu.

## Ví dụ thực tế

Bối cảnh giả định: ngân hàng số "Ngân hàng B" chuẩn bị release 5.2 gồm tính năng "chuyển khoản nhanh 24/7 qua mã QR".

**Trích test plan release 5.2**

| Phần | Nội dung |
|---|---|
| Scope | Trong phạm vi: tạo mã QR, quét mã, chuyển khoản, thông báo, hạn mức. Ngoài phạm vi: module vay tiêu dùng (không đổi) |
| Test basis | User story US-501 đến US-512, đặc tả API chuyển khoản nhanh của đối tác |
| Assumptions, constraints | Sandbox đối tác chỉ mở 8:00–20:00; release cố định ngày 2027-01-15 |
| Test approach | Component và component integration test do developer làm, chạy trong CI; system test và system integration test do đội QA; operational acceptance test với đội vận hành; regression tự động cho đăng nhập và chuyển khoản thường |
| Entry criteria system test | Build đã qua smoke test; staging nối được sandbox đối tác; có 20 tài khoản test với số dư và hạn mức khác nhau |
| Exit criteria system test | 100% acceptance criteria đã có test và đã chạy; không còn defect severity cao chưa đóng; tối đa 5 defect severity trung bình còn mở, đã được product owner chấp nhận |

**Ma trận rủi ro định tính (trích)**

| Rủi ro | Loại | Likelihood | Impact | Level | Phản ứng |
|---|---|---|---|---|---|
| Trừ tiền hai lần khi mạng chập chờn | Product | Trung bình | Rất cao | Cao | Ngắt mạng ở từng bước, gửi lại request, kiểm số dư và lịch sử giao dịch |
| Mã QR hết hạn vẫn chuyển được | Product | Thấp | Cao | Trung bình | Test giá trị biên thời hạn mã |
| Giao diện QR lệch trên màn hình nhỏ | Product | Trung bình | Thấp | Thấp | Kiểm nhanh trên 2 kích thước màn hình |
| Sandbox đối tác ngừng hoạt động trong tuần test | Project | Trung bình | Cao | Cao | Service virtualization dự phòng; chốt lịch với đối tác |

DoD của đội: một user story "Done" khi code đã review, unit test đạt, acceptance criteria đã có test và đạt, không còn defect severity cao mở.

## Lỗi hay gặp / hiểu nhầm

- **Test plan chỉ là bảng lịch.** Mục 5.1.1 liệt kê ngữ cảnh, giả định, bên liên quan, giao tiếp, risk register, test approach, ngân sách.
- **Viết test plan một lần rồi để đó.** Test control có thể yêu cầu ưu tiên lại khi rủi ro thay đổi (mục 5.3).
- **Exit criteria chung chung kiểu "test xong".** Nên đo được: coverage, defect mở theo severity, tiêu chí có/không.
- **Lặng lẽ hạ exit criteria cho kịp lịch.** Chỉ hợp lệ khi các bên liên quan xem xét và chấp nhận rủi ro (mục 5.1.3); cần ghi lại ai chấp nhận gì.
- **Dùng exit criteria như quyền phủ quyết của QA.** Tester cung cấp thông tin; quyết định release thuộc các bên liên quan (nhận định).
- **Chấm điểm rủi ro một mình, không ghi lý do.** Impact kinh doanh cần PO, BA cùng chấm; lý do giúp xem lại khi có thông tin mới (nhận định).
- **Cắt đều mọi phần khi thiếu thời gian.** Risk-based testing quyết định độ sâu và thứ tự theo risk level (mục 5.2.3, 5.1.5).
- **Đưa ước lượng như cam kết.** Ước lượng luôn dựa trên giả định và có sai số (mục 5.1.4).

## Câu hỏi tự kiểm

1. Release còn 3 tuần, bạn có 18 ngày công test cho phạm vi cần khoảng 30 ngày. Bạn lập kế hoạch thế nào?

<details><summary>Đáp án gợi ý</summary>

1. **Nhận diện và chấm rủi ro** cùng PO, BA, developer lead (likelihood, impact, lý do). Định lượng là likelihood × impact, hoặc dùng risk matrix (mục 5.2.3).
2. **Chuyển điểm thành mức độ test**: sâu, vừa, nhẹ; chọn kỹ thuật, coverage và người phù hợp cho từng mức (mục 5.2.3, 5.2.4).
3. **Giữ dự phòng** cho confirmation và regression.
4. **Sắp thứ tự chạy theo rủi ro** để defect nghiêm trọng lộ sớm (mục 5.1.5).
5. **Đưa phần chỉ test nhẹ hoặc không test vào test plan** như rủi ro được chấp nhận, để PO ký xác nhận.

Đánh đổi: phủ sâu vùng rủi ro cao, chấp nhận phủ nông vùng thấp, thay vì cắt đều. Cũng xem xét biện pháp ngoài testing, như BA xác nhận bảng ví dụ tính tiền.

</details>

2. Còn 2 ngày tới release: 1 defect severity cao mở, 85% test rủi ro cao đã chạy, exit criteria yêu cầu 0 và 100%. Giám đốc sản phẩm nói không lùi được. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không tự ý hạ exit criteria, không phủ quyết. Syllabus cho phép kết thúc test khi chưa đạt exit criteria nếu các bên liên quan đã xem xét và chấp nhận rủi ro (mục 5.1.3); việc của bạn là làm cho việc xem xét đó có thật.

- **Nêu số liệu so với exit criteria.**
- **Mô tả hậu quả cụ thể của từng điểm chưa đạt**: ai bị ảnh hưởng, bao nhiêu, có đảo ngược được không.
- **Đưa lựa chọn kèm chi phí**: tắt tính năng hoặc cơ chế gây lỗi, release giới hạn, cách làm tạm, lùi ngắn.
- **Ghi quyết định và người chấp nhận** vào test completion report ở phần rủi ro chưa giảm thiểu và defect chưa sửa (mục 5.3.2).
- **Đề xuất theo dõi sau release** (tín hiệu, ngưỡng rollback).

</details>

3. Bạn đánh giá release chưa sẵn sàng và có 15 phút trong buổi go/no-go. Bạn trình bày những gì, theo thứ tự nào?

<details><summary>Đáp án gợi ý</summary>

1. **Kết luận và lựa chọn khả thi trước.**
2. **Trạng thái so với exit criteria**, bằng số.
3. **Rủi ro còn lại** diễn đạt bằng hậu quả kinh doanh (residual risk, mục 5.3.1).
4. **Xu hướng**: defect mới theo tuần, có hội tụ không.
5. **Phần chưa test.**
6. **Cần gì, bao lâu để đạt.**

Metric chọn theo nhu cầu người nghe; người quyết định cần rủi ro và lựa chọn, không cần số test case (mục 5.3.2, 5.3.3). Giữ giọng trung tính, dựa dữ liệu (mục 1.5.1). Tín hiệu mạnh nhất thường là xu hướng defect chưa hội tụ ở vùng rủi ro cao và defect severity cao chưa có cách làm tạm.

</details>

4. Bảng rủi ro chấm từ đầu release xếp R1 (tính tiền trả góp) ở mức vừa. Sau tuần đầu, R1 có 6 defect, các vùng khác có 1. Bạn điều chỉnh gì?

<details><summary>Đáp án gợi ý</summary>

Risk monitoring yêu cầu dùng thông tin mới để đánh giá lại rủi ro (mục 5.2.4), và test control gồm ưu tiên lại test khi rủi ro thay đổi (mục 5.3).

- **Tăng likelihood của R1**, chuyển lên mức sâu: thêm kỹ thuật (bảng quyết định, giá trị biên), thêm review công thức với BA, có thể thêm test tự động mức API.
- **Lấy công từ vùng ít defect, rủi ro thấp**, hoặc báo cần thêm nguồn lực.
- **Báo thay đổi trong test progress report** kèm ảnh hưởng tới lịch (mục 5.3.2).

Cụm defect là đầu vào cho risk-based testing (nguyên tắc 4, mục 1.3).

</details>

5. PM yêu cầu "một con số" cho thời gian test tính năng mới. Bạn ước lượng và truyền đạt thế nào?

<details><summary>Đáp án gợi ý</summary>

Tách nhỏ công việc vì ước lượng việc nhỏ chính xác hơn (mục 5.1.4). Dùng dữ liệu các release trước (tỉ lệ hoặc ngoại suy) nếu có; với phần mới dùng three-point estimation, ví dụ (3 + 4×5 + 10) / 6 = 5,5 ngày, hoặc Planning Poker với đội.

Đưa con số kèm khoảng và giả định: môi trường sẵn sàng, yêu cầu đã chốt, số defect trung bình. Syllabus nhấn mạnh ước lượng dựa trên giả định và có sai số (mục 5.1.4).

Khi giả định bị vi phạm, báo sớm trong test progress report thay vì đợi tới cuối. Đánh đổi: con số có khoảng trông kém chắc chắn hơn, nhưng tránh được cam kết sai.

</details>

6. Build vào system test với 4/20 smoke test fail. Lead muốn "cứ test đi cho kịp". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Entry criteria không đạt làm hoạt động khó hơn, tốn thời gian và chi phí hơn (mục 5.1.3). Nêu chi phí cụ thể:
- Tester bị chặn.
- Defect trùng.
- Phải test lại khi có build mới.

Đề xuất: trả build kèm danh sách smoke fail và ưu tiên sửa ngay; trong lúc chờ, chuẩn bị test data và môi trường. Nếu vẫn phải bắt đầu, giới hạn phạm vi vào phần không bị chặn, không tính kết quả trên build lỗi là đã phủ, và ghi chi phí test lại vào báo cáo để retrospective có số liệu.

</details>

7. Môi trường sandbox của đối tác bị bảo trì 4 ngày giữa đợt test. Bạn điều chỉnh kế hoạch thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là project risk đã xảy ra (mục 5.2.2), cần test control (mục 5.3):

- **Điều chỉnh lịch**: chuyển các test không phụ thuộc đối tác lên trước.
- **Dùng service virtualization** để tiếp tục test luồng nội bộ, kể cả mã lỗi.
- **Xin khung giờ bù** với đối tác.
- **Đánh giá lại** phần test tích hợp nào phải chạy trên môi trường thật trước release.

Báo trong test progress report: trở ngại, cách làm tạm, ảnh hưởng lịch, rủi ro mới (mục 5.3.2).

Bài học cho lần sau: rủi ro này nên có sẵn trong risk register kèm kế hoạch dự phòng. Ví dụ test plan release 5.2 ở trên đã làm điều đó.

</details>

8. (Ôn khái niệm) Khi nào "hết thời gian" được chấp nhận là exit criteria?

<details><summary>Đáp án gợi ý</summary>

Khi các bên liên quan đã xem xét và chấp nhận rủi ro go-live mà không test thêm (mục 5.1.3).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.3, 1.4.2, 1.5.1, 1.5.2, 5.1.1, 5.1.2, 5.1.3, 5.1.4, 5.1.5, 5.2, 5.2.1–5.2.4, 5.3, 5.3.1, 5.3.2, 5.3.3: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Risk-based testing, tổng quan trong repo: [modern-testing-practices, mục 4](../modern-testing-practices/README.md#4-risk-based-testing)
