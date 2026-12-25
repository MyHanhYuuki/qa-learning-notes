# Bài 02: SDLC, STLC và mô hình phát triển

Bài này đặt testing vào vòng đời phát triển phần mềm: SDLC, các nhóm hoạt động của test process (thường gọi là STLC), testing trong mô hình tuần tự (V-model) so với mô hình lặp và Agile; sau đó là cách xử lý khi sprint không đủ thời gian test và khi dự án trộn nhiều mô hình.

- **Cấp độ**: trung bình
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### SDLC và các nhóm mô hình

ISTQB CTFL v4.0, mục 2.1: SDLC model là biểu diễn trừu tượng, mức cao của quy trình phát triển, quy định các giai đoạn và loại hoạt động liên hệ với nhau thế nào về logic và thời gian.

| Nhóm mô hình | Ví dụ syllabus nêu |
|---|---|
| Sequential (tuần tự) | Waterfall, V-model |
| Iterative (lặp) | Spiral, prototyping |
| Incremental (tăng dần) | Unified Process |

Các phương pháp và thực hành Agile syllabus liệt kê (mục 2.1): ATDD, BDD, DDD, XP, FDD, Kanban, Lean IT, Scrum, TDD.

### STLC: test process theo ISTQB

"STLC" là tên gọi phổ biến trong ngành; syllabus gọi là **test process** và mô tả bảy nhóm hoạt động (mục 1.4.1):

| Nhóm hoạt động | Nội dung chính |
|---|---|
| Test planning | Xác định test objective, chọn cách tiếp cận trong ràng buộc của ngữ cảnh |
| Test monitoring và test control | Theo dõi tiến độ so với kế hoạch; hành động để đạt test objective |
| Test analysis | Phân tích test basis, định nghĩa và ưu tiên test condition theo rủi ro: "test cái gì?" |
| Test design | Chi tiết test condition thành test case, coverage item, test data, test environment: "test như thế nào?" |
| Test implementation | Tạo testware, lập test execution schedule, dựng test environment |
| Test execution | Chạy test, so sánh actual với expected, ghi log, phân tích anomaly, báo cáo |
| Test completion | Tại mốc dự án: xử lý defect còn mở, lưu testware, rút kinh nghiệm, test completion report |

Các hoạt động này thường làm lặp hoặc song song và được điều chỉnh theo ngữ cảnh (mục 1.4.1, 1.4.2).

### SDLC ảnh hưởng tới testing thế nào

ISTQB CTFL v4.0, mục 2.1.1: lựa chọn SDLC ảnh hưởng tới phạm vi và thời điểm của test level, test type; mức chi tiết tài liệu test; kỹ thuật; mức tự động hóa; vai trò của tester.

| Khía cạnh | Tuần tự | Lặp, tăng dần | Agile |
|---|---|---|---|
| Giai đoạn đầu tester làm gì | Review yêu cầu, test analysis, test design | Static và dynamic testing ở mọi test level trong mỗi vòng lặp | Như mô hình lặp |
| Dynamic testing bắt đầu | Thường muộn, khi có code chạy được | Mỗi vòng lặp | Mỗi vòng lặp |
| Regression | | Rộng, cần phản hồi nhanh | Ưu tiên tự động hóa |
| Tài liệu và test thủ công | | | Tài liệu nhẹ; test thủ công phần lớn dùng experience-based technique |

Ô trống là chỗ syllabus không nêu riêng.

### Thực hành tốt độc lập với mô hình

ISTQB CTFL v4.0, mục 2.1.2: mỗi hoạt động phát triển có hoạt động test tương ứng; mỗi test level có objective riêng, không trùng lặp; test analysis và design bắt đầu ngay trong giai đoạn phát triển tương ứng; tester review work product ngay khi có bản nháp. Shift left (mục 2.1.5) xem thêm tại [modern-testing-practices, mục 2](../modern-testing-practices/README.md#2-shift-left).

### V-model

Syllabus chỉ nêu V-model là ví dụ của mô hình tuần tự (mục 2.1). Cách ghép từng giai đoạn với một test level như sơ đồ dưới là cách trình bày phổ biến, không phải nội dung syllabus (nhận định).

```mermaid
flowchart LR
    R["Yêu cầu nghiệp vụ"] --> S["Đặc tả hệ thống"]
    S --> A["Thiết kế kiến trúc"]
    A --> D["Thiết kế chi tiết"]
    D --> C["Viết code"]
    C --> CT["Component testing"]
    CT --> CIT["Integration testing"]
    CIT --> ST["System testing"]
    ST --> AT["Acceptance testing"]
    D -. "thiết kế test cho" .-> CT
    A -. "thiết kế test cho" .-> CIT
    S -. "thiết kế test cho" .-> ST
    R -. "thiết kế test cho" .-> AT
```

Điểm cần nhớ là đường nét đứt: test được thiết kế ngay khi tài liệu tương ứng có. Trong mô hình tuần tự, exit criteria của level trước thường là một phần entry criteria của level sau (mục 2.2).

### Testing trong Agile và DevOps

- **Lập kế hoạch**: tester tham gia release planning và iteration planning: viết user story và acceptance criteria test được, phân tích rủi ro, ước lượng công sức test (mục 5.1.2).
- **Test-first**: TDD, ATDD, BDD định nghĩa test trước khi code (mục 2.1.3).
- **DevOps** (mục 2.1.4): lợi ích gồm phản hồi nhanh, CI khuyến khích shift left, môi trường test ổn định hơn, giảm test thủ công lặp lại. Rủi ro: phải dựng và duy trì pipeline, công cụ CI/CD; test automation cần thêm nguồn lực, khó dựng và khó duy trì. Vẫn cần test thủ công từ góc nhìn người dùng.
- **Retrospective** (mục 2.1.6): kết quả được ghi lại, thường đưa vào test completion report; cải tiến đề xuất phải được theo dõi thực hiện.
- **Whole team approach** (mục 1.5.2): mọi người cùng chịu trách nhiệm về chất lượng.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Sprint không có thời gian test

**Tình huống minh họa.** Sprint 2 tuần, 7 story. Đến ngày thứ 8, developer mới chuyển 5 story sang "Ready for test"; tester có hai ngày cho tất cả. Cuối sprint, 3 story bị đẩy sang sprint sau, hoặc tệ hơn, được đánh "Done" khi chưa test xong.

Đây là "waterfall thu nhỏ trong sprint": dev làm hết rồi mới test. Thêm giờ làm cho tester chỉ che triệu chứng. Senior xử lý ở ba tầng:

| Tầng | Việc làm | Dựa trên |
|---|---|---|
| Trước sprint | Story chưa có acceptance criteria và test data thì chưa đủ DoR; story lớn được tách để mỗi story xong trong 2–3 ngày | DoR, mục 5.1.3; tester trong iteration planning, mục 5.1.2 |
| Trong sprint | Viết test condition ngay khi story vào sprint; test API khi UI chưa xong; developer demo nhanh cho tester ở máy dev; giới hạn số story đang làm cùng lúc | Test analysis bắt đầu sớm, mục 2.1.2; nhận định |
| Khi vẫn thiếu thời gian | Ưu tiên test theo rủi ro; dùng exploratory testing có time box và charter cho phần còn lại; ghi rõ phần chưa test vào báo cáo | Mục 5.1.5, 4.4.2, 5.3.2 |

Điều không được nén: phân tích rủi ro (dù chỉ 15 phút) và việc báo cáo phần chưa test. Thứ có thể nén: mức chi tiết tài liệu test case (tài liệu nhẹ, mục 2.1.1).

Tín hiệu senior theo dõi (nhận định):

- Phân bố ngày story chuyển sang test trong sprint: dồn vào 2 ngày cuối là dấu hiệu rõ nhất.
- Số story mang sang sprint sau vì "chưa test xong".
- Bug tìm thấy sau khi story đã "Done".

### 2. Dự án trộn mô hình

**Tình huống minh họa.** Đội app chạy Scrum, nhưng tính năng mới phụ thuộc API của một ngân hàng đối tác làm theo kiểu tuần tự: đặc tả chốt một lần, môi trường SIT chỉ mở hai tuần trước ngày phát hành cố định.

Senior không ép đối tác theo Agile mà thiết kế điểm giao:

- Lấy đặc tả API sớm, dựng service virtualization để đội test luồng của mình trong từng sprint.
- Đặt entry criteria rõ cho giai đoạn SIT với đối tác: build đã qua system test với bản giả lập, test data hai bên đã thống nhất, danh sách mã lỗi đã đối chiếu (mục 5.1.3).
- Coi lịch môi trường của đối tác là project risk, có phương án dự phòng (mục 5.2.2).

### 3. Pipeline xanh nhưng không đáng tin

**Tình huống minh họa.** Bộ regression tự động có 600 test, khoảng 5% fail ngẫu nhiên mỗi lần chạy. Đội quen bấm "chạy lại" cho tới khi xanh. Một lần, test fail thật nhưng bị coi là flaky và đi ra production.

Syllabus đã cảnh báo test automation cần nguồn lực và khó duy trì (mục 2.1.4). Senior coi flaky test là defect của testware:

- Cách ly test flaky khỏi cổng chặn merge, nhưng có chủ sở hữu và hạn sửa.
- Theo dõi tỉ lệ flaky theo tuần.
- Không cho phép "chạy lại tới khi xanh" mà không ghi lý do.

Một pipeline đỏ giả liên tục làm đội mất niềm tin vào mọi tín hiệu đỏ, kể cả tín hiệu thật (nhận định).

### 4. Shift left cần người khác đồng ý

Syllabus nói shift left tốn thêm công sức ở đầu và cần các bên liên quan tin và ủng hộ (mục 2.1.5). Senior thuyết phục bằng dữ liệu của chính đội:

- Số defect tìm thấy ở review yêu cầu so với ở system test.
- Thời gian sửa trung bình của mỗi nhóm.
- Ví dụ cụ thể một defect yêu cầu bị phát hiện muộn và công làm lại.

Một câu hỏi tester đặt ở buổi refinement mất 5 phút, cùng lỗi đó bị phát hiện ở UAT có thể mất vài ngày.

### 5. Retrospective không có hành động

Retrospective chỉ có giá trị khi cải tiến được theo dõi thực hiện (mục 2.1.6). Senior ghi mỗi action item với người chịu trách nhiệm và cách đo, rồi mở retrospective tiếp theo bằng việc xem lại các item cũ. Nếu cùng một vấn đề (ví dụ "story vào test muộn") xuất hiện ba retrospective liên tiếp, cần đưa nó lên mức quyết định cao hơn đội, như thay đổi DoR hoặc giảm số story mỗi sprint (nhận định).

## Ví dụ thực tế

Bối cảnh giả định: sàn thương mại điện tử "Chợ Phố" làm tính năng "mã giảm giá theo hạng thành viên".

**Cách làm tuần tự (V-model)**, dự án 6 tháng:

| Tháng | Phát triển | Testing |
|---|---|---|
| 1 | Viết tài liệu yêu cầu | Review yêu cầu, phát hiện chưa nói mã có cộng dồn được không; bắt đầu thiết kế acceptance test |
| 2 | Đặc tả và thiết kế | Thiết kế system test, integration test từ đặc tả |
| 3–4 | Code | Developer viết component test; tester chuẩn bị test data và môi trường |
| 5 | | Chạy integration, system test |
| 6 | | UAT với bộ phận marketing |

Rủi ro: nếu marketing đổi quy tắc ở tháng 5, phần lớn test đã thiết kế phải làm lại.

**Cách làm Agile (Scrum, sprint 2 tuần)**:

- Sprint 1: story "Khách hạng Vàng thấy mã giảm 10%". Ở iteration planning, tester hỏi acceptance criteria cho trường hợp khách lên hạng giữa phiên mua. Story được code, test component, API, giao diện trong cùng sprint.
- Sprint 2: thêm hạng Bạch Kim. Regression tự động trong CI bảo đảm hạng Vàng vẫn đúng.
- Cuối mỗi sprint: retrospective; đội thêm test API cho quy tắc cộng dồn vì sprint trước lọt một defect.

## Lỗi hay gặp / hiểu nhầm

- **"STLC là chuỗi bước cố định."** Các hoạt động thường lặp hoặc song song (mục 1.4.1).
- **"Trong V-model, tester chỉ vào việc khi có code."** Chỉ dynamic testing là muộn; phân tích và thiết kế test làm sớm (mục 2.1.1, 2.1.2).
- **"Agile không cần tài liệu test."** Tài liệu nhẹ, không phải không có (mục 2.1.1).
- **"Shift left là bỏ test ở giai đoạn sau."** Mục 2.1.5 nói rõ không phải vậy.
- **"Có DevOps thì không cần test thủ công."** Vẫn cần, nhất là từ góc nhìn người dùng (mục 2.1.4).
- **"Sprint thiếu thời gian test thì tester làm thêm giờ."** Thường là vấn đề luồng công việc (story lớn, vào test muộn), cần sửa ở kế hoạch sprint (nhận định).
- **Đánh "Done" khi chưa test xong để giữ velocity.** Làm sai lệch số liệu và đẩy rủi ro sang release; DoD là metric khách quan cho hạng mục release được (mục 5.1.3).

## Câu hỏi tự kiểm

1. Ba sprint liên tiếp, 60% story được chuyển sang test trong hai ngày cuối sprint. Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Không xin thêm người hay làm thêm giờ ngay; đây là vấn đề luồng công việc.

- **Đưa dữ liệu ra retrospective**: biểu đồ ngày chuyển sang test, số story mang sang sprint sau.
- **Đề xuất theo thứ tự tác động**:
  1. Tách story nhỏ để mỗi story xong trong vài ngày.
  2. DoR yêu cầu acceptance criteria và test data trước khi vào sprint (mục 5.1.3).
  3. Giới hạn số story đang làm cùng lúc.
  4. Tester viết test condition và test API sớm (mục 2.1.2).

Đánh đổi: velocity tính theo điểm có thể giảm một hai sprint. Tín hiệu thành công: story vào test rải đều trong sprint, ít story mang sang, ít bug sau "Done".

</details>

2. Còn một ngày trước sprint review, 4 story chưa test, PO muốn demo cả 4. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

- **Ưu tiên theo rủi ro** (mục 5.1.5): story nào đụng tiền, dữ liệu, tích hợp ngoài thì test trước, theo acceptance criteria quan trọng nhất.
- **Phần còn lại**: dùng exploratory session có time box và charter (mục 4.4.2).
- **Báo PO rõ** trạng thái từng story: đã test gì, chưa test gì, rủi ro gì.

Demo được, nhưng story chưa đạt DoD không được đánh "Done". Đánh đổi là giữa minh bạch và hình ảnh velocity; senior chọn minh bạch, vì story "Done" giả sẽ quay lại thành bug ở sprint sau. Ghi lại để retrospective tìm nguyên nhân gốc.

</details>

3. Đội Scrum phụ thuộc API của đối tác làm theo mô hình tuần tự, môi trường SIT chỉ mở hai tuần trước ngày phát hành cố định. Bạn lập kế hoạch test thế nào?

<details><summary>Đáp án gợi ý</summary>

- **Trong sprint**: dùng service virtualization dựng từ đặc tả API để test luồng nội bộ, kể cả mã lỗi và phản hồi chậm.
- **Trước SIT**: chốt entry criteria (build đã qua system test với bản giả lập, test data hai bên khớp, danh sách mã lỗi đã đối chiếu; mục 5.1.3).
- **Risk register**: ghi lịch môi trường đối tác là project risk, kèm phương án dự phòng như xin thêm khung giờ hoặc giảm phạm vi phát hành (mục 5.2.2, 5.2.4).
- **Trong SIT**: ưu tiên test theo rủi ro tích hợp: luồng tiền, đối soát, timeout.

Đánh đổi: bản giả lập có thể khác API thật, nên SIT vẫn cần thời gian cho các khác biệt đó.

</details>

4. Pipeline có 5% test fail ngẫu nhiên, đội quen chạy lại tới khi xanh. Phân tích rủi ro và đề xuất.

<details><summary>Đáp án gợi ý</summary>

Rủi ro chính: đội mất niềm tin vào tín hiệu đỏ, nên một failure thật cũng bị bỏ qua như flaky. Flaky test là defect của testware; syllabus đã nêu test automation khó dựng và khó duy trì (mục 2.1.4).

- **Thống kê** test flaky theo tần suất và nguyên nhân: chờ thời gian cố định, phụ thuộc dữ liệu chung, thứ tự chạy, môi trường.
- **Cách ly** test flaky khỏi cổng chặn merge, gắn chủ sở hữu và hạn sửa.
- **Cấm** "chạy lại tới khi xanh" mà không ghi lý do.

Tín hiệu: tỉ lệ flaky theo tuần, số lần chạy lại mỗi merge.

</details>

5. Developer lead cho rằng "Agile thì không cần test plan, cứ test theo story". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Đồng ý một phần: Agile dùng tài liệu nhẹ (mục 2.1.1), không cần tài liệu dày. Nhưng việc lập kế hoạch vẫn cần, chỉ chia thành release planning và iteration planning (mục 5.1.2). Những thứ test theo từng story không trả lời được:
- Regression cho cả release.
- Non-functional testing (performance, security).
- Test tích hợp với hệ thống ngoài.
- Môi trường và test data dùng chung.

Đề xuất: một trang test strategy cho release (phạm vi, test level, tự động hóa, non-functional, rủi ro chính, DoD), còn chi tiết từng story nằm trong acceptance criteria. Giá trị nằm ở quá trình lập kế hoạch nhiều hơn ở tài liệu (mục 5.1.1).

</details>

6. Ban quản lý chưa đồng ý cho tester dự refinement vì "tốn giờ của tester". Bạn thuyết phục bằng gì?

<details><summary>Đáp án gợi ý</summary>

Shift left cần các bên liên quan tin và ủng hộ (mục 2.1.5), nên phải dùng dữ liệu thay vì nguyên tắc chung:
- Số defect của 2–3 sprint gần nhất có nguồn gốc từ yêu cầu mơ hồ.
- Công sửa và test lại của chúng.
- Một ví dụ cụ thể có chi phí rõ.

Đề xuất thử nghiệm có giới hạn: tester dự refinement chỉ cho story rủi ro cao trong hai sprint, rồi so sánh số defect yêu cầu và số story bị trả lại. Đánh đổi: tốn giờ tester ở đầu sprint, đổi lại giảm làm lại ở cuối sprint (mục 2.1.5).

</details>

7. (Ôn khái niệm) Test analysis và test design khác nhau ở câu hỏi mà mỗi hoạt động trả lời. Đó là hai câu hỏi nào?

<details><summary>Đáp án gợi ý</summary>

Test analysis trả lời "test cái gì?"; test design trả lời "test như thế nào?" (mục 1.4.1).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1, 1.4.2, 1.5.2, 2.1, 2.1.1–2.1.6, 2.2, 4.4.2, 5.1.1, 5.1.2, 5.1.3, 5.1.5, 5.2.2, 5.2.4, 5.3.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Shift-left, tổng quan trong repo: [modern-testing-practices, mục 2](../modern-testing-practices/README.md#2-shift-left)
