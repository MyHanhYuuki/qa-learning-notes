# Bài 03: CI/CD cho QA

Bài này trình bày pipeline CI/CD dưới góc nhìn QA: các stage thường gặp, test nào chạy ở stage nào, cách đặt quality gate, cách đọc log pipeline để phân loại lỗi nhanh, và vai trò của tester khi đội dùng feature flag và canary.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Bài nối tiếp [agile-testing Bài 01](../agile-testing/01-kiem-thu-trong-agile-va-devops.md) (DevOps và kiểm thử) và [test-automation Bài 02](../test-automation/02-kim-tu-thap-va-goc-phan-tu.md) (test pyramid). Việc vận hành bộ automation lớn trong pipeline (song song, sharding, chọn test theo thay đổi, quarantine) có ở [test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md).

## Khái niệm chính

### CI/CD trong syllabus

| Mục CTFL v4.0.1 | Nội dung liên quan |
|---|---|
| 2.1.4 | DevOps thúc đẩy phản hồi nhanh, chuỗi công cụ tích hợp và các thực hành như continuous integration (CI) và continuous delivery (CD). Lợi ích cho testing: phản hồi nhanh về chất lượng code, CI thúc đẩy shift left, quy trình tự động giúp môi trường test ổn định, tăng khả năng quan sát đặc tính phi chức năng, giảm test thủ công lặp lại, giảm rủi ro regression. Thách thức: phải định nghĩa và dựng pipeline, đưa vào và bảo trì công cụ CI/CD, automation cần thêm nguồn lực. Manual testing, đặc biệt từ góc nhìn người dùng, vẫn cần |
| 2.1.5 | Shift left gồm dùng CI, tốt hơn nữa là CD, với phản hồi nhanh và component test tự động đi kèm code; static analysis trước dynamic testing hoặc trong quy trình tự động |
| 5.4 | CI, CD, continuous deployment và testing đi kèm thường được triển khai trong pipeline DevOps tự động, trong đó thường có configuration management tự động |

Phân biệt thường dùng (nhận định): continuous delivery là mọi thay đổi qua pipeline đều **sẵn sàng** để đưa lên production, bước đưa lên do người quyết định; continuous deployment là thay đổi qua pipeline được **tự động** đưa lên production.

### Các stage và test ở mỗi stage

Cấu trúc dưới đây là phổ biến; tên và số stage khác nhau giữa các đội (nhận định).

| Stage | Kích hoạt | Test và kiểm tra | Thời gian mục tiêu (nhận định) | Fail thì |
|---|---|---|---|---|
| 1. Kiểm tra trước merge | Mỗi commit, pull request | Build, lint, static analysis, SAST, unit test, component test | Dưới 10 phút | Chặn merge |
| 2. Tích hợp | Sau merge vào nhánh chính | Integration test, contract test, quét dependency, đóng gói artifact | Dưới 20 phút | Báo đội, sửa ngay hoặc revert |
| 3. Môi trường test | Deploy artifact lên môi trường test | Smoke, API test, một phần E2E theo rủi ro, DAST | Dưới 1 giờ | Artifact không được đi tiếp |
| 4. Staging | Release được chọn | Regression đầy đủ, test hiệu năng theo lịch, test thủ công và thăm dò, UAT | Theo kế hoạch release | Không đi production |
| 5. Production | Deploy (thủ công hoặc tự động) | Smoke sau deploy, canary, theo dõi chỉ số | Theo chính sách canary | Rollback hoặc tắt flag |

```mermaid
flowchart LR
    A["Commit / PR<br/>lint, SAST, unit"] --> B["Merge<br/>integration, contract"]
    B --> C["Môi trường test<br/>smoke, API, E2E chọn lọc"]
    C --> D["Staging<br/>regression, perf, thủ công"]
    D --> E["Production<br/>smoke, canary, theo dõi"]
    E -- "chỉ số xấu" --> R["Rollback / tắt flag"]
```

Nguyên tắc phân bổ: test càng nhanh, càng ổn định, càng gần code thì chạy càng sớm và càng thường xuyên; test chậm, tốn kém, phụ thuộc môi trường thì chạy muộn hơn và chọn lọc theo rủi ro. Đây là cách áp dụng test pyramid vào thời gian chạy.

### Quality gate

Quality gate là điều kiện tự động hoặc thủ công mà thay đổi phải đạt để đi tiếp. Gate có ích phải: đo được, có ngưỡng rõ, **thật sự chặn** khi không đạt, và có người chịu trách nhiệm xử lý ngoại lệ.

| Gate | Ví dụ ngưỡng | Lưu ý |
|---|---|---|
| Build và unit test | 100% pass | Test flaky ở tầng này phải sửa ngay, không bỏ qua |
| Coverage | Không giảm so với nhánh chính, hoặc tối thiểu X% trên code mới | Coverage đo phần code được chạy, không đo test có kiểm đúng không |
| Static analysis, SAST | Không có cảnh báo mức cao mới | So với đường cơ sở, nếu không code cũ làm gate luôn đỏ |
| Quét dependency | Không có lỗ hổng mức nghiêm trọng chưa xử lý | Cần quy trình chấp nhận rủi ro có thời hạn |
| Smoke trên môi trường test | 100% pass | Fail thì môi trường hoặc build hỏng, dừng test khác |
| Regression | Pass hết, hoặc fail đã được triage và chấp nhận | Fail chưa triage không được coi là "đã biết" |
| Hiệu năng | p95 không tăng quá X% so với đường cơ sở | Ngưỡng rộng trong CI, xem [non-functional-testing Bài 01](../non-functional-testing/01-hieu-nang-cho-tester.md) |
| Phê duyệt thủ công | Người được giao xác nhận go | Dựa trên báo cáo, không dựa trên "trông có vẻ ổn" |

Gate tự động là một dạng exit criteria của từng stage, cùng ý nghĩa với exit criteria ở mục 5.1.3 của syllabus, xem [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md).

### Feature flag

Martin Fowler (*Feature Toggles*) phân bốn loại:

| Loại | Mục đích | Vòng đời | Điều QA cần kiểm |
|---|---|---|---|
| Release toggle | Đưa code chưa hoàn thiện lên production ở trạng thái tắt; tách việc đưa tính năng tới người dùng khỏi việc deploy code | Ngắn, mang tính chuyển tiếp | Cả hai trạng thái bật và tắt; tắt phải không ảnh hưởng luồng cũ |
| Experiment toggle | A/B test, mỗi request có thể đi nhánh khác | Theo thời gian thử nghiệm | Phân nhóm người dùng nhất quán, số liệu ghi đúng nhóm |
| Ops toggle | Điều khiển khía cạnh vận hành, ví dụ tắt tính năng không thiết yếu khi tải cao | Thường ngắn; một số giữ lâu làm "công tắc ngắt" | Tắt khi đang có tải, hệ thống phải giảm cấp an toàn |
| Permissioning toggle | Bật tính năng cho một nhóm người dùng (nội bộ, gói trả phí) | Có thể lâu dài | Đúng nhóm thấy, nhóm khác không thấy, kể cả gọi thẳng API |

Về phạm vi test, bài viết nêu: không cần test mọi tổ hợp flag; quan trọng nhất là cấu hình dự kiến sẽ chạy trên production (cấu hình flag hiện tại cộng các flag định bật), và nên test cả cấu hình dự phòng khi các flag đó bị tắt lại. Bài viết cũng nhắc flag có xu hướng sinh sôi nhanh và có chi phí duy trì; release toggle cần được gỡ sau khi dùng xong.

### Canary

Google SRE Workbook (chương *Canarying Releases*) định nghĩa canarying là triển khai một thay đổi **một phần và có giới hạn thời gian**, kèm đánh giá. Phần dịch vụ nhận thay đổi là "canary", phần còn lại là "control". Chất lượng của canary gắn chặt với các chỉ số được chọn để đánh giá; một số chỉ số cần nhiều thời gian hoặc tập canary lớn mới cho tín hiệu rõ. Ví dụ trong chương: thay đổi gây 20% lỗi, chạy canary trên 5% lưu lượng, tỷ lệ lỗi chung chỉ là 1%.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Đọc log pipeline: phân loại trước, sửa sau

Khi pipeline đỏ, việc đầu tiên là trả lời "lỗi thuộc loại nào", vì mỗi loại có người xử lý khác nhau:

| Loại | Dấu hiệu trong log | Ai xử lý |
|---|---|---|
| Lỗi sản phẩm | Assertion fail với giá trị sai cụ thể, lặp lại khi chạy lại | Developer của thay đổi |
| Lỗi test | Locator không tìm thấy sau thay đổi giao diện, dữ liệu mong đợi cũ | Người viết test |
| Test không ổn định | Fail rồi pass khi chạy lại không đổi gì; timeout ở bước chờ | Chủ bộ test, đưa vào quy trình quarantine |
| Lỗi môi trường | Connection refused, DNS, 502 từ gateway, hết dung lượng, dịch vụ phụ thuộc không phản hồi | Người phụ trách môi trường, hạ tầng |
| Lỗi pipeline, hạ tầng CI | Không tải được dependency, runner hết bộ nhớ, hết thời gian của job | Người phụ trách CI |

Thói quen đọc log hiệu quả:
- Tìm **lỗi đầu tiên**, không phải lỗi cuối. Lỗi cuối thường là hệ quả (một service không lên làm 200 test fail).
- So với lần chạy xanh gần nhất: khác commit nào, khác phiên bản dependency nào, khác môi trường nào.
- Xem artifact đi kèm: ảnh chụp, video, trace, log của service, không chỉ log của runner test.
- Ghi kết luận phân loại vào ticket hoặc kênh của pipeline, để người sau không điều tra lại.

### 2. Gate không chặn là gate trang trí

**Tình huống minh họa.** Đội cấu hình SAST và regression trong pipeline, nhưng đặt "cho phép fail" vì "đang có vài lỗi cũ". Sáu tháng sau, regression có 40 test đỏ thường trực; một lỗi mới thật sự lẫn trong đó và lọt lên production. Cách sửa: đưa các fail cũ về một danh sách có người chịu trách nhiệm và hạn xử lý, gate chỉ chặn **fail mới** so với đường cơ sở, và danh sách được thu hẹp dần.

### 3. Tốc độ phản hồi là một yêu cầu chất lượng của pipeline

Pipeline trước merge mất 45 phút thì developer sẽ gộp nhiều thay đổi vào một lần, hoặc tìm cách bỏ qua. QA có trách nhiệm cùng đội giữ pipeline nhanh: đưa test xuống tầng thấp hơn khi có thể, chạy song song, chọn test theo thay đổi ở stage sớm và chạy đủ ở stage muộn. Đánh đổi luôn là tốc độ so với độ bao phủ; quyết định nên dựa trên dữ liệu (test nào từng bắt lỗi thật, test nào chưa bao giờ fail).

### 4. Feature flag làm thay đổi cách nghĩ về "đã test"

Với release toggle, code lên production trước khi tính năng được bật. "Đã test" giờ có hai nghĩa: đã kiểm code ở trạng thái tắt không ảnh hưởng gì (trước deploy), và đã kiểm tính năng ở trạng thái bật (trước khi bật cho người dùng). Kế hoạch test cần ghi cả hai, và lịch bật flag là một mốc chất lượng riêng, không trùng với lịch deploy.

Rủi ro hay bị bỏ qua: flag cũ không gỡ làm số nhánh code tăng, có nhánh không ai test nữa; flag được bật hoặc tắt trên production mà không có ghi nhận ai làm, lúc nào.

### 5. Canary: QA định nghĩa "thế nào là xấu"

Canary chỉ có giá trị khi có tiêu chí dừng rõ ràng trước khi bắt đầu. QA đóng góp bằng cách đề xuất chỉ số nghiệp vụ bên cạnh chỉ số kỹ thuật: tỷ lệ thanh toán thành công, tỷ lệ đơn bị hủy, số khiếu nại, chứ không chỉ tỷ lệ lỗi HTTP. Một thay đổi làm sai giá nhưng trả 200 sẽ không làm tăng tỷ lệ lỗi kỹ thuật nào.

## Ví dụ

### Ví dụ 1: Phân bổ test cho một dịch vụ đặt hàng

| Stage | Test | Số lượng | Thời gian | Gate |
|---|---|---|---|---|
| PR | Unit, component (quy tắc tính tiền, trạng thái đơn) | 1.200 | 4 phút | 100% pass, coverage code mới ≥ 80% |
| PR | Lint, SAST | | 2 phút | Không có cảnh báo mức cao mới |
| Merge | Integration với DB thật trong container, contract test với dịch vụ thanh toán | 180 | 8 phút | 100% pass |
| Merge | Quét dependency | | 1 phút | Không có lỗ hổng nghiêm trọng chưa xử lý |
| Môi trường test | Smoke 15 case, API test 300 case | 315 | 12 phút | Smoke 100%; API pass hoặc fail đã triage |
| Môi trường test | E2E luồng chính (đặt hàng, thanh toán, hủy) | 25 | 15 phút | Như trên |
| Staging (theo release) | Regression E2E đầy đủ, load test 30 phút, test thăm dò theo charter | 220 E2E | 2 giờ + thủ công | Báo cáo go/no-go |
| Production | Smoke sau deploy (tài khoản test riêng trên production), canary 5% trong 24 giờ | 8 | 5 phút + 24 giờ | Tiêu chí canary ở Ví dụ 3: chỉ số kỹ thuật (5xx, latency) xem từ giờ đầu, chỉ số nghiệp vụ (đối soát, khiếu nại) cần đủ 24 giờ mới có dữ liệu |

Các con số là minh họa. Điểm đáng chú ý: E2E chỉ chiếm phần nhỏ ở stage sớm; regression E2E đầy đủ chạy theo release, không theo mỗi commit.

### Ví dụ 2: Đọc một đoạn log pipeline

Đoạn log minh họa của stage "Môi trường test":

```
[12:04:10] deploy: order-service 2.14.0-rc.3 -> test-env OK
[12:04:55] smoke: 15 tests
[12:05:02] smoke: PASS 15/15
[12:05:03] api-tests: 300 tests, 4 workers
[12:06:41] FAIL  test_refund_partial  AssertionError: expected refund_amount=150000, got 300000
[12:07:10] FAIL  test_list_orders_page_2  ReadTimeout: GET /api/orders?page=2 (30s)
[12:07:12] FAIL  test_order_history  ReadTimeout: GET /api/orders/history (30s)
[12:07:15] FAIL  test_order_search  ReadTimeout: GET /api/orders/search (30s)
[12:09:30] api-tests: 296 passed, 4 failed
[12:09:31] gate: api-tests FAILED
```

Phân tích:

| Fail | Phân loại sơ bộ | Lý do | Bước tiếp |
|---|---|---|---|
| `test_refund_partial` | Lỗi sản phẩm (nhiều khả năng) | Assertion với giá trị cụ thể: hoàn gấp đôi số tiền mong đợi, không phải lỗi hạ tầng | Chạy lại một lần để xác nhận; tạo bug mức cao vì liên quan tiền, gắn commit thay đổi trong bản 2.14.0 |
| Ba test `ReadTimeout` | Chưa rõ: môi trường hoặc hiệu năng | Cùng nhóm endpoint đọc danh sách đơn, cùng thời điểm, cùng timeout 30 giây | Xem log và chỉ số của service và DB trong khoảng 12:07; so thời gian phản hồi với lần chạy xanh trước. Nếu bản mới thêm truy vấn chậm, đây là lỗi sản phẩm (hiệu năng) chứ không phải test flaky |

Không chạy lại cả pipeline cho tới khi xanh rồi đi tiếp: làm vậy sẽ che mất cả lỗi hoàn tiền lẫn dấu hiệu suy giảm hiệu năng.

### Ví dụ 3: Kế hoạch bật flag và canary cho tính năng "hoàn tiền một phần"

| Bước | Hành động | Tiêu chí đi tiếp | Tiêu chí dừng (tắt flag hoặc rollback) |
|---|---|---|---|
| 1 | Deploy code, flag `partial_refund` tắt | Smoke production pass; chỉ số không đổi so với trước deploy | Bất kỳ smoke fail nào |
| 2 | Bật cho tài khoản nội bộ (permissioning) | Đội CSKH nội bộ thực hiện 20 lượt hoàn, đối soát DB và cổng thanh toán khớp 100% | Một lượt hoàn sai tiền |
| 3 | Bật cho 5% người dùng, 24 giờ | Tỷ lệ hoàn thành công ≥ 99%; không có chênh lệch đối soát; khiếu nại về hoàn tiền không tăng so với nhóm control | Có chênh lệch đối soát; tỷ lệ lỗi tăng rõ so với control |
| 4 | Bật 50%, rồi 100% | Như bước 3 | Như bước 3 |
| 5 | Sau 2 tuần ổn định, gỡ flag và nhánh code cũ | Ticket gỡ flag đã đóng | |

Trước bước 1, QA đã test cả hai cấu hình: flag tắt (luồng hoàn tiền cũ không đổi) và flag bật (tính năng mới), đúng như khuyến nghị của bài *Feature Toggles* về cấu hình dự kiến và cấu hình dự phòng. Bước 2 và bước 3 có tiêu chí nghiệp vụ (đối soát tiền), không chỉ tỷ lệ lỗi kỹ thuật.

## Lỗi hay gặp

- Đặt gate "cho phép fail" rồi không bao giờ bỏ, gate thành trang trí.
- Chạy lại pipeline tới khi xanh mà không phân loại fail.
- Đọc lỗi cuối cùng trong log thay vì lỗi đầu tiên.
- Dồn E2E vào stage trước merge, pipeline chậm, developer tìm cách bỏ qua.
- Coi coverage là thước đo chất lượng test.
- Chỉ test tính năng ở trạng thái flag bật, quên trạng thái tắt.
- Không gỡ release toggle sau khi dùng xong.
- Canary không có tiêu chí dừng định trước, hoặc chỉ theo dõi chỉ số kỹ thuật.
- Nghĩ rằng có pipeline tự động thì không cần test thủ công; syllabus mục 2.1.4 ghi rõ manual testing từ góc nhìn người dùng vẫn cần.

## Câu hỏi tự kiểm

1. Pipeline trước merge mất 50 phút vì chạy 300 test E2E. Developer bắt đầu gộp nhiều thay đổi vào một pull request. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

- Chuyển E2E ra khỏi stage trước merge, chỉ giữ một bộ rất nhỏ cho luồng sống còn nếu cần.
- Xem E2E nào có thể thay bằng API hoặc component test (cùng rủi ro, nhanh hơn).
- E2E đầy đủ chạy sau merge hoặc theo lịch trên môi trường test; dùng chọn test theo thay đổi ở stage sớm.
- Dùng dữ liệu: test nào từng bắt lỗi thật để quyết định giữ ở đâu.

Đánh đổi: lỗi E2E bị phát hiện muộn hơn vài giờ, đổi lại phản hồi nhanh cho mọi thay đổi và pull request nhỏ hơn (dễ review, dễ tìm nguyên nhân). Pull request lớn tự nó là rủi ro chất lượng.

</details>

2. Regression trên staging có 6 test fail. Trưởng nhóm muốn đánh dấu "đã biết" và đi tiếp để kịp lịch. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

"Đã biết" chỉ hợp lệ khi đã triage: mỗi fail được phân loại (sản phẩm, test, môi trường, flaky), có ticket, có người chịu trách nhiệm, và lỗi sản phẩm (nếu có) đã được người có quyền chấp nhận rủi ro. Làm nhanh triage 6 fail (thường dưới một giờ nếu đọc log đúng cách), rồi đưa bảng kết quả cho người quyết định.

Nếu có fail là lỗi sản phẩm ở luồng quan trọng, nêu rõ trong báo cáo go/no-go. Đánh đổi: mất một giờ, so với rủi ro đi production với lỗi chưa biết bản chất.

</details>

3. Tính năng mới được giấu sau release toggle. Developer nói "flag tắt thì không cần test, code không chạy". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Code đã lên production dù flag tắt: thay đổi schema DB, thư viện, cấu hình, code dùng chung có thể ảnh hưởng luồng hiện có; điểm kiểm flag có thể đặt sai làm một phần code mới vẫn chạy. Bài *Feature Toggles* khuyến nghị test cấu hình dự kiến trên production và cấu hình dự phòng khi flag tắt.

Đề xuất: ở trạng thái tắt, chạy regression các luồng bị chạm và smoke production sau deploy; ở trạng thái bật, test đầy đủ tính năng trước khi bật cho người dùng. Không cần test mọi tổ hợp với các flag khác.

</details>

4. Canary 5% chạy 1 giờ, tỷ lệ lỗi HTTP không đổi, đội chuẩn bị mở 100%. Bạn thấy dashboard nghiệp vụ cho tỷ lệ thanh toán thành công ở nhóm canary thấp hơn control 3 điểm phần trăm. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Đề nghị dừng mở rộng ngay và báo người chịu trách nhiệm release, kèm số liệu. Lỗi nghiệp vụ không nhất thiết sinh lỗi HTTP (ví dụ nút thanh toán bị che, giá sai làm khách bỏ giỏ). Kiểm số mẫu của nhóm canary có đủ để tin không; 1 giờ với 5% có thể còn ít, theo SRE Workbook một số chỉ số cần thời gian dài hoặc tập canary lớn hơn.

Trong lúc điều tra, giữ ở 5% hoặc tắt flag tùy mức độ. Sau đó, đề xuất đưa chỉ số nghiệp vụ vào tiêu chí dừng chính thức của canary. Đánh đổi: chậm release vài giờ, so với rủi ro mất 3% giao dịch trên toàn bộ người dùng.

</details>

5. Pipeline đỏ với 180 test fail cùng lúc ở stage môi trường test. Bạn tiếp cận log thế nào?

<details><summary>Đáp án gợi ý</summary>

180 test fail cùng lúc gần như chắc chắn có một nguyên nhân chung. Tìm lỗi đầu tiên theo thời gian: deploy có thành công không, smoke có pass không, service phụ thuộc có lên không (connection refused, 502). So với lần chạy xanh gần nhất: khác artifact, khác cấu hình môi trường, khác dữ liệu seed.

Không mở từng test một. Khi tìm ra nguyên nhân (ví dụ migration DB fail), báo đúng người và ghi kết luận vào kênh pipeline. Cũng nên đề xuất: smoke fail thì dừng các stage sau, để lần tới log chỉ có một lỗi rõ ràng thay vì 180.

</details>

6. Đội muốn chuyển từ continuous delivery sang continuous deployment (mọi thay đổi qua pipeline tự lên production). Bạn cần những gì từ góc nhìn chất lượng trước khi đồng ý?

<details><summary>Đáp án gợi ý</summary>

Khi bỏ bước người quyết định, pipeline và khả năng phục hồi phải thay cho nó:
- Gate đáng tin: tỷ lệ test flaky thấp, gate thật sự chặn, có số liệu cho thấy lỗi bị bắt ở stage nào.
- Khả năng phát hiện trên production: smoke sau deploy, canary có tiêu chí dừng tự động, giám sát chỉ số nghiệp vụ.
- Khả năng phục hồi nhanh: rollback tự động hoặc tắt flag trong vài phút, đã được diễn tập.
- Feature flag để tách deploy khỏi việc bật tính năng cho các thay đổi lớn.
- Quy ước cho thay đổi rủi ro cao (DB migration không đảo ngược được, thay đổi thanh toán) vẫn có bước xác nhận.

Đánh đổi: tốc độ đưa thay đổi tăng, đổi lại cần đầu tư lớn vào automation và giám sát. Đề xuất đi từng bước, bắt đầu với dịch vụ rủi ro thấp.

</details>

7. (Ôn khái niệm) Theo syllabus mục 2.1.4, DevOps mang lại lợi ích gì cho testing, và có thách thức gì?

<details><summary>Đáp án gợi ý</summary>

Lợi ích: phản hồi nhanh về chất lượng code và ảnh hưởng của thay đổi; CI thúc đẩy shift left; quy trình tự động giúp môi trường test ổn định; tăng khả năng quan sát đặc tính phi chức năng (performance efficiency, reliability); giảm test thủ công lặp lại; giảm rủi ro regression nhờ automation quy mô lớn.

Thách thức: phải định nghĩa và dựng pipeline; đưa vào và bảo trì công cụ CI/CD; automation cần thêm nguồn lực và có thể khó dựng, khó bảo trì. Manual testing, đặc biệt từ góc nhìn người dùng, vẫn cần.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 2.1.4, 2.1.5, 5.1.3, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Martin Fowler (Pete Hodgson), *Feature Toggles (aka Feature Flags)*: https://martinfowler.com/articles/feature-toggles.html
- Google, *The Site Reliability Workbook*, chương *Canarying Releases*: https://sre.google/workbook/canarying-releases/
