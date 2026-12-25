# Bài 02: Lập kế hoạch test và WBS

Bài này trình bày cách biến một release thành work breakdown structure (WBS) cho phần test, đặt milestone và quản lý dependency, kèm một kế hoạch test đầy đủ cho một tính năng giả định kéo dài 2 sprint.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Nội dung của test plan, test strategy, entry và exit criteria đã có ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md). Bài này tập trung vào việc chia nhỏ công việc và sắp lịch.

## Khái niệm chính

### Lập kế hoạch test theo syllabus

| Điểm | Nội dung | Mục |
|---|---|---|
| Test planning | Xác định test objective rồi chọn cách tiếp cận đạt objective tốt nhất trong ràng buộc của ngữ cảnh | 1.4.1 |
| Giá trị của quá trình lập kế hoạch | Buộc tester đối mặt trước với rủi ro, lịch, con người, công cụ, chi phí, công sức | 5.1.1 |
| Release planning | Nhìn tới release; là cơ sở cho test approach và test plan qua mọi iteration; tester viết user story testable, phân tích rủi ro, ước lượng, xác định test approach | 5.1.2 |
| Iteration planning | Nhìn tới cuối một iteration; tester phân tích rủi ro chi tiết của story, đánh giá testability, **chia story thành task (nhất là testing task)**, ước lượng mọi testing task | 5.1.2 |
| Chia nhỏ để ước lượng | Ước lượng việc nhỏ chính xác hơn việc lớn, nên chia việc lớn thành việc nhỏ | 5.1.4 |
| Thứ tự thực thi | Theo rủi ro, coverage hoặc yêu cầu; nhưng dependency và nguồn lực sẵn có (công cụ, môi trường, người) có thể buộc đổi thứ tự | 5.1.5 |

### WBS cho phần test

Syllabus không dùng thuật ngữ WBS. Cách xây WBS dưới đây là nhận định, lấy khung từ các nhóm hoạt động test ở mục 1.4.1 (planning, monitoring và control, analysis, design, implementation, execution, completion).

| Nhánh WBS | Hoạt động test tương ứng (mục 1.4.1) | Sản phẩm đầu ra điển hình |
|---|---|---|
| 1. Phân tích | Test analysis: phân tích test basis, xác định test condition, đánh giá testability | Danh sách test condition có ưu tiên, câu hỏi gửi BA |
| 2. Thiết kế | Test design: test case, test charter, coverage item | Test case, charter cho exploratory |
| 3. Dữ liệu | Test design xác định yêu cầu test data; test implementation tạo dữ liệu | Script hoặc bộ dữ liệu test |
| 4. Môi trường | Test design thiết kế môi trường; test implementation dựng và kiểm tra môi trường | Môi trường đã xác minh, danh sách cấu hình |
| 5. Thực thi | Test execution: chạy, so sánh kết quả, ghi log, báo anomaly | Kết quả test, defect report |
| 6. Regression | Test execution (regression testing) | Kết quả regression |
| 7. Báo cáo | Monitoring, control, completion | Progress report, completion report |

Quy ước khi lập WBS (nhận định, phổ biến trong quản lý dự án):

- **Quy tắc 100%**: WBS chứa toàn bộ công việc test của phạm vi, không thừa, không thiếu. Việc không có trong WBS thì không có trong ước lượng.
- **Gói việc đủ nhỏ để ước lượng và theo dõi**: thường từ nửa ngày đến 3 ngày-người. Lớn hơn thì khó biết đang trễ hay không.
- **Mỗi gói có đầu ra kiểm tra được**: "thiết kế test case thanh toán" chưa đủ; "40 test case thanh toán đã review" thì đủ.

### Milestone

Milestone là mốc không tốn công, đánh dấu một điều kiện đã đạt. Syllabus không định nghĩa milestone trong testing, nhưng nêu test completion diễn ra ở các mốc dự án (hoàn thành test level, kết thúc iteration, release) (mục 1.4.1, 5.3). Entry và exit criteria là cách tự nhiên để định nghĩa milestone đo được (mục 5.1.3).

| Milestone test điển hình | Điều kiện đo được (ví dụ) |
|---|---|
| Test basis đã chốt | Story đạt DoR, acceptance criteria đã review |
| Môi trường sẵn sàng | Môi trường được xác minh, test data đã nạp |
| Build vào test | Smoke test đạt (entry criteria, mục 5.1.3); build được định danh và baseline (mục 5.4) |
| Hết thực thi vòng 1 | 100% test ưu tiên cao đã chạy |
| Code freeze | Không nhận thay đổi ngoài sửa bug đã duyệt |
| Exit criteria đạt | Theo exit criteria đã ký |
| Go/no-go | Báo cáo đã gửi, bên liên quan quyết định |

### Dependency

Syllabus nêu: test case ưu tiên cao phụ thuộc test case ưu tiên thấp thì phải chạy test ưu tiên thấp trước; thứ tự chạy còn phụ thuộc nguồn lực chỉ có trong một khung giờ (mục 5.1.5). Configuration management bảo đảm môi trường và build được định danh, có version và baseline (mục 5.4). Các loại dependency dưới đây là nhận định:

| Loại | Ví dụ | Cách quản lý |
|---|---|---|
| Nội bộ test | Test case "hoàn tiền" cần đơn hàng đã thanh toán | Sắp thứ tự; dùng dữ liệu tạo sẵn để tách phụ thuộc |
| Phụ thuộc developer | Test API cần endpoint đã deploy | Thống nhất thứ tự giao theo rủi ro |
| Môi trường và hạ tầng | Staging cần cấu hình cổng thanh toán | Ghi trong dependency register, có người phụ trách và ngày |
| Bên ngoài | Sandbox đối tác, dữ liệu từ khách hàng | Coi là project risk (mục 5.2.2), có phương án dự phòng |
| Con người | Chỉ một tester biết hệ thống đối soát | Pair, ghi tài liệu, tránh xếp hai việc cùng lúc cho người này |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Kế hoạch test xoay quanh thứ tự giao của developer

**Tình huống minh họa.** Đội developer giao 8 story theo thứ tự dễ làm trước. Story rủi ro cao nhất (tính phí trả sau) giao vào ngày 8 của sprint 2. Tester có 2 ngày cho phần quan trọng nhất, bug nghiêm trọng lộ ra sát release.

Risk-based prioritization chỉ có tác dụng nếu phần rủi ro cao có sớm để test (mục 5.1.5). Senior đưa thứ tự giao vào release planning:

- Story rủi ro cao giao trước, kể cả khi chỉ là phiên bản "chạy được luồng chính".
- Nếu không thể, đề nghị developer giao API sớm để test ở mức API trước khi có giao diện.
- Ghi rõ trong kế hoạch: "nếu story X giao sau ngày Y thì exit criteria Z có rủi ro không đạt".

Đánh đổi: developer có thể mất hiệu quả vì làm phần khó trước khi phần nền ổn định. Thảo luận cụ thể với tech lead, không áp đặt.

### 2. Môi trường thường là đường găng

**Tình huống minh họa.** Kế hoạch có 6 ngày thực thi. Môi trường staging có cấu hình cổng thanh toán vào ngày thứ 3 thay vì ngày 1; dữ liệu hạng thành viên phải xin đội CRM mất thêm 1 ngày. Thực thi còn 2 ngày.

Trong nhiều dự án, việc kéo dài lịch test không phải là chạy test mà là chờ môi trường, dữ liệu, build. Senior làm ba việc:

1. **Đưa môi trường và dữ liệu thành gói việc riêng trong WBS**, có người phụ trách và ngày cần.
2. **Đặt milestone "môi trường sẵn sàng" trước milestone "build vào test"** ít nhất 1–2 ngày, để có thời gian xác minh.
3. **Chuẩn bị việc thay thế**: khi chờ môi trường, làm thiết kế case, viết script dữ liệu, test ở mức API bằng mock.

Điều chỉnh lịch khi môi trường giao chậm là một ví dụ test control trong syllabus (mục 5.3).

### 3. Regression không phải "phần còn lại"

**Tình huống minh họa.** Kế hoạch 2 sprint dành 100% thời gian cho tính năng mới; regression được hiểu là "chạy vào ngày cuối". Ngày cuối, bộ regression 300 case chạy tay mất 3 ngày.

Senior dành khung regression riêng trong WBS, ước lượng từ số liệu các release trước, và tách:

- Regression tự động trong CI chạy mỗi build (chi phí thời gian gần như bằng 0 với tester).
- Regression tay theo phạm vi ảnh hưởng, chọn theo phân tích tác động (traceability hỗ trợ xác định tác động của thay đổi, mục 1.4.4).
- Một vòng regression cuối trên release candidate.

### 4. Kế hoạch là giả thuyết, không phải lời hứa

Syllabus mô tả test monitoring là so sánh tiến độ thực tế với kế hoạch, test control là hành động để đạt objective (mục 1.4.1). Kế hoạch tốt có sẵn chỗ để thay đổi:

- Buffer có tên (xem [Bài 01](01-uoc-luong-test.md#buffer)).
- Phân tầng phạm vi: phần bắt buộc, phần nên có, phần có thể bỏ nếu thiếu thời gian. Khi lịch trượt, đã có sẵn thứ để cắt mà không phải thương lượng lại từ đầu.
- Ngày rà soát kế hoạch cố định, ví dụ giữa mỗi sprint.

## Ví dụ thực tế

Bối cảnh giả định: app thương mại điện tử "Chợ Nhanh" làm tính năng **"Mua trước trả sau"** (trả trong 30 ngày, phí cố định theo giá trị đơn). Hai sprint, mỗi sprint 2 tuần (10 ngày làm việc). Đội test: một senior (S), một tester trung cấp (T), một junior (J). Đối tác tài chính cung cấp API chấm điểm tín dụng và giải ngân.

### Phạm vi và rủi ro chính

| Mã | Story | Rủi ro chính | Mức |
|---|---|---|---|
| US-1 | Đăng ký trả sau (eKYC, chấm điểm) | Đối tác từ chối nhưng app báo duyệt | Cao |
| US-2 | Chọn trả sau khi thanh toán | Tính phí sai theo ngưỡng giá trị đơn | Cao |
| US-3 | Hạn mức và trừ hạn mức | Trừ hạn mức hai lần khi thanh toán lại | Cao |
| US-4 | Nhắc hạn và trả nợ | Nhắc sai ngày | Trung bình |
| US-5 | Hoàn hàng thì hoàn hạn mức | Hạn mức không hoàn | Trung bình |
| US-6 | Màn hình lịch sử trả sau | Hiển thị lệch | Thấp |

### WBS (ngày-người)

| ID | Gói việc | Đầu ra | Người | Ước lượng | Phụ thuộc |
|---|---|---|---|---|---|
| 1.1 | Phân tích US-1 đến US-6, rủi ro, câu hỏi | Test condition có ưu tiên, 15 câu hỏi đã trả lời | S | 2 | Story đạt DoR |
| 1.2 | Review bảng tính phí với BA | Bảng ví dụ phí đã ký | S, T | 0,5 | 1.1 |
| 2.1 | Thiết kế case US-2, US-3 (biên, bảng quyết định) | 55 case đã review | T | 2,5 | 1.2 |
| 2.2 | Thiết kế case US-1 (mã lỗi đối tác) | 30 case | S | 1,5 | 1.1, tài liệu API đối tác |
| 2.3 | Thiết kế case US-4, US-5, US-6 và charter exploratory | 35 case, 3 charter | J (S review) | 2 | 1.1 |
| 3.1 | Dữ liệu: 30 tài khoản theo hạng và hạn mức | Script tạo dữ liệu | T | 1 | 4.1 |
| 4.1 | Môi trường: staging nối sandbox đối tác, cấu hình phí | Môi trường đã xác minh | S + DevOps | 1 | Sandbox đối tác |
| 4.2 | Mock đối tác cho mã lỗi khó tạo | Mock 8 mã lỗi | T + developer | 1 | 2.2 |
| 5.1 | Thực thi US-2, US-3 | Kết quả, defect | T | 3 | 2.1, 3.1, build sprint 1 |
| 5.2 | Thực thi US-1 vòng 1 (mock và sandbox) | Kết quả, defect | S | 2 | 2.2, 4.1, 4.2 |
| 5.3 | Thực thi US-4, US-5, US-6, exploratory | Kết quả, defect | J | 3 | 2.3, build sprint 2 |
| 5.4 | Confirmation test, kể cả US-1 vòng 2 end-to-end trên sandbox | Bug đã xác minh | Cả nhóm | 3 | Bug đã sửa |
| 6.1 | Regression thanh toán, giỏ hàng, hoàn hàng (tay) | Kết quả regression | J, T | 2,5 | Release candidate |
| 6.2 | Theo dõi regression tự động trong CI | Báo cáo lỗi CI | T | 0,5 | Mỗi build |
| 7.1 | Báo cáo hằng ngày và hằng tuần | Progress report | S | 1 | |
| 7.2 | Báo cáo go/no-go và completion report | Báo cáo | S | 1 | 5.x, 6.x |
| | **Tổng** | | | **27,5** | |
| | Buffer có tên: sandbox đối tác (đối tác đã báo bảo trì S2-N6) | | | 2 | |

Năng lực: 3 người × 20 ngày = 60 ngày-người danh nghĩa. Trừ họp sprint, hỗ trợ release khác, đào tạo junior (khoảng 40%, nhận định) còn khoảng 36 ngày-người. 29,5 ngày-người kế hoạch (gồm buffer) nằm trong năng lực, còn khoảng 6 ngày cho việc phát sinh.

### Milestone

| Mốc | Ngày (làm việc) | Điều kiện |
|---|---|---|
| M1: Test basis chốt | S1-N2 | 6 story đạt DoR, bảng phí đã ký |
| M2: Môi trường sẵn sàng | S1-N5 | Staging nối sandbox, dữ liệu đã nạp, smoke môi trường đạt |
| M3: Build sprint 1 vào test | S1-N6 | US-1, US-2, US-3 bản đầu; smoke đạt |
| M4: Hết thực thi US-1 đến US-3 vòng 1 | S2-N2 | 100% case ưu tiên cao đã chạy |
| M5: Build sprint 2 vào test | S2-N3 | US-4, US-5, US-6; smoke đạt |
| M6: Code freeze, release candidate | S2-N7 | Chỉ nhận sửa bug đã duyệt |
| M7: Exit criteria đạt, go/no-go | S2-N10 | Báo cáo gửi trước họp 1 ngày |

### Lịch

```mermaid
gantt
    title Kế hoạch test "Mua trước trả sau" (2 sprint)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    excludes weekends
    section Phân tích và thiết kế
    1.1 Phân tích, rủi ro            :a1, 2027-01-04, 2d
    1.2 Review bảng phí              :a2, after a1, 1d
    2.1 Case US-2, US-3              :a3, after a2, 3d
    2.2 Case US-1                    :a4, after a1, 2d
    2.3 Case US-4..6, charter        :a5, after a1, 3d
    section Dữ liệu và môi trường
    4.1 Staging và sandbox           :b1, 2027-01-06, 2d
    3.1 Dữ liệu tài khoản            :b2, after b1, 1d
    4.2 Mock đối tác                 :b3, after a4, 1d
    section Thực thi
    5.1 US-2, US-3                   :c1, 2027-01-12, 3d
    5.2 US-1                         :c2, after b3, 2d
    5.3 US-4..6, exploratory         :c3, 2027-01-20, 3d
    5.4 Confirmation                 :c4, 2027-01-15, 8d
    section Regression và báo cáo
    6.1 Regression tay               :d1, 2027-01-26, 3d
    7.2 Go/no-go                     :milestone, d2, 2027-01-29, 0d
```

### Dependency register (trích)

| # | Phụ thuộc | Bên cung cấp | Cần trước | Trạng thái | Phương án nếu trễ |
|---|---|---|---|---|---|
| D1 | Sandbox đối tác hoạt động | Đối tác tài chính | S1-N3 | Đối tác báo bảo trì S2-N6 | Dùng mock 4.2; chạy xong US-1 vòng 2 trên sandbox trước S2-N6 |
| D2 | Bảng phí đã ký | BA, kế toán | S1-N2 | Đang chờ kế toán | Thiết kế case theo bản nháp, đánh dấu cần xem lại |
| D3 | Build sprint 1 có US-1 đến US-3 | Developer | S1-N6 | Đúng tiến độ | Nhận US-2, US-3 trước; US-1 test API trước |
| D4 | Dữ liệu hạng thành viên | Đội CRM | S1-N5 | Chưa xác nhận | Script tự tạo trên staging |

## Lỗi hay gặp / hiểu nhầm

- **WBS chỉ có "viết case" và "chạy test".** Thiếu dữ liệu, môi trường, confirmation, regression, báo cáo (mục 1.4.1).
- **Gói việc quá lớn.** "Test US-1: 5 ngày" không cho biết đang trễ hay không cho tới ngày thứ 5 (nhận định).
- **Milestone không đo được.** "Môi trường gần xong" không phải milestone; "smoke môi trường đạt" thì là.
- **Không ghi dependency bên ngoài.** Sandbox đối tác, dữ liệu từ đội khác là project risk (mục 5.2.2), cần người phụ trách và phương án dự phòng.
- **Sắp thứ tự chạy theo thứ tự story.** Thứ tự nên theo rủi ro, có điều chỉnh vì dependency và nguồn lực (mục 5.1.5).
- **Tính năng lực bằng 100% thời gian.** Họp, hỗ trợ, đào tạo chiếm phần đáng kể (nhận định).
- **Không định danh build được test.** Không biết đang test build nào thì không tái hiện được kết quả (mục 5.4).
- **Lập kế hoạch một lần.** Test control điều chỉnh kế hoạch theo tình hình (mục 5.3).

## Câu hỏi tự kiểm

1. PM gửi bạn bảng kế hoạch test chỉ có một dòng: "System test: 10 ngày". Bạn biến nó thành kế hoạch dùng được thế nào?

<details><summary>Đáp án gợi ý</summary>

- Chia theo nhóm hoạt động ở mục 1.4.1: phân tích, thiết kế, dữ liệu, môi trường, thực thi, regression, báo cáo.
- Trong mỗi nhánh, chia theo story hoặc theo vùng rủi ro, mỗi gói nửa ngày đến 3 ngày, có đầu ra kiểm tra được.
- Ước lượng từng gói (mục 5.1.4), ghi phụ thuộc và người phụ trách.
- Đặt milestone đo được: môi trường sẵn sàng, build vào test, hết vòng 1, code freeze, go/no-go.

So tổng với 10 ngày. Nếu vượt, đưa lựa chọn bằng phân tầng phạm vi (bắt buộc, nên có, có thể bỏ). Đánh đổi: tốn nửa ngày lập kế hoạch, nhưng có thể phát hiện trễ từ ngày 2 thay vì ngày 10.

</details>

2. Developer định giao story rủi ro cao nhất vào cuối sprint 2 vì "nó phụ thuộc phần nền". Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Risk-based prioritization chỉ hiệu quả khi phần rủi ro cao có sớm để test (mục 5.1.5). Các lựa chọn bàn với tech lead:

- Giao một lát cắt mỏng của story rủi ro cao sớm (luồng chính).
- Giao API trước giao diện để test logic tính toán.
- Tester chuẩn bị case và dữ liệu sớm để thực thi ngay khi có build.

Nếu vẫn phải giao muộn, ghi vào risk register và kế hoạch: "nếu story X giao sau ngày Y, exit criteria Z có rủi ro", để bên liên quan biết trước. Đánh đổi: developer có thể phải làm stub cho phần nền, tốn thêm công.

</details>

3. Môi trường staging trễ 3 ngày, kế hoạch thực thi còn 3 ngày thay vì 6. Bạn điều chỉnh kế hoạch thế nào?

<details><summary>Đáp án gợi ý</summary>

Điều chỉnh lịch khi môi trường giao chậm là test control (mục 5.3).

- **Trong 3 ngày chờ**: hoàn tất thiết kế, viết script dữ liệu, test API trên môi trường dev hoặc mock.
- **Khi có môi trường**: chạy theo thứ tự rủi ro (mục 5.1.5), phần rủi ro thấp chuyển sang test nhẹ.
- **Báo cáo trong progress report**: lệch, ảnh hưởng tới exit criteria, các lựa chọn như lùi 2 ngày, thêm người hỗ trợ regression, chấp nhận test nhẹ phần rủi ro thấp (mục 5.3.2).

Không lặng lẽ nén 6 ngày vào 3 và hy vọng.

</details>

4. Đội có 3 tester × 20 ngày, kế hoạch WBS tổng 55 ngày-người. Trưởng nhóm developer nói "vừa đủ". Bạn nhận định thế nào?

<details><summary>Đáp án gợi ý</summary>

60 ngày-người là năng lực danh nghĩa. Trừ họp sprint, refinement, hỗ trợ, đào tạo, nghỉ phép, năng lực thực thường còn khoảng 60–70% (nhận định), tức 36–42 ngày. 55 ngày là quá tải rõ ràng.

Cần làm:
- Kiểm tra lại năng lực thực bằng số liệu các sprint trước.
- Phân tầng phạm vi theo rủi ro.
- Đưa lựa chọn cho PO: bỏ phần nào, test nhẹ phần nào, hoặc thêm người hay thêm thời gian.

Đánh đổi: thảo luận ngay từ đầu tốt hơn nhiều so với phát hiện quá tải ở tuần 3.

</details>

5. Kế hoạch cần sandbox của đối tác, nhưng đối tác thông báo bảo trì 2 ngày giữa giai đoạn thực thi. Bạn đưa vào kế hoạch thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là project risk loại nhà cung cấp (mục 5.2.2). Các phương án:

- Ghi vào dependency register với ngày bảo trì.
- Dời các test cần sandbox lên trước hoặc ra sau khung bảo trì (thứ tự thực thi phải tính tới nguồn lực chỉ có trong một khung giờ, mục 5.1.5).
- Chuẩn bị mock cho mã lỗi và luồng chính để không bị chặn hoàn toàn.
- Đặt buffer có tên.

Ghi rõ giới hạn của mock: không thay được test tích hợp thật. Cần ít nhất một vòng chạy trên sandbox thật trước go/no-go.

</details>

6. Một tester trung cấp là người duy nhất hiểu module đối soát, và được xếp đồng thời vào 5.1 và 6.1 cùng ngày. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là dependency con người và điểm lỗi đơn (nhận định). Ngắn hạn: sắp lại lịch để hai việc không trùng, hoặc chuyển 6.1 cho người khác có hướng dẫn. Dài hạn: cho junior pair với tester này trong 5.1 để học module, viết checklist đối soát.

Đánh đổi: pair làm chậm 5.1 khoảng 10–20% (nhận định), đổi lại giảm rủi ro khi người này nghỉ hoặc chuyển dự án. Syllabus cũng nêu chọn tester có kinh nghiệm và kỹ năng phù hợp loại rủi ro là một biện pháp giảm rủi ro (mục 5.2.4), nên cần giữ người có kinh nghiệm ở phần rủi ro cao.

</details>

7. (Ôn khái niệm) Theo syllabus, tester làm gì trong release planning và trong iteration planning?

<details><summary>Đáp án gợi ý</summary>

Release planning: viết user story testable và acceptance criteria, tham gia phân tích project risk và quality risk, ước lượng test effort cho story, xác định test approach, lập kế hoạch test cho release. Iteration planning: phân tích rủi ro chi tiết của story, đánh giá testability, chia story thành task (nhất là testing task), ước lượng mọi testing task, xác định và làm rõ khía cạnh chức năng và phi chức năng (mục 5.1.2).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1, 1.4.4, 5.1.1, 5.1.2, 5.1.3, 5.1.4, 5.1.5, 5.2.2, 5.2.4, 5.3, 5.3.2, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Test plan và tiêu chí vào/ra trong repo: [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md)
