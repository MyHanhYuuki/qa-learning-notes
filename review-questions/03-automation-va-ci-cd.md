# Ôn tập 03: Automation và CI/CD

Bộ câu hỏi tự kiểm về automation và CI/CD: chiến lược, thiết kế framework, test flaky, pipeline và quality gate.

- **Cấp độ**: nâng cao
- **Loại**: câu hỏi tự kiểm
- **Thời gian làm**: khoảng 100 phút nếu tự làm trước từng câu
- **Cập nhật**: 2026-12-25

Cách dùng bộ câu hỏi ở [README thư mục](README.md). Ví dụ code dùng Playwright và TypeScript như các bài trong [`test-automation/`](../test-automation/README.md); câu hỏi kiểm tư duy, không kiểm cú pháp. Hành vi công cụ được dẫn theo tài liệu chính thức; ngưỡng, số liệu và cách làm thực tế là nhận định.

## Phần A: Chiến lược

### Câu 1. Khi nào bộ regression tự động hoàn vốn

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 01](../test-automation/01-khi-nao-tu-dong-hoa.md), [Bài 06](../test-automation/06-van-hanh-bo-automation.md)

Số liệu của đội:

- Regression tay mất 3 ngày-người mỗi release; release 2 tuần một lần.
- Tự động hóa bộ này ước tính 25 ngày-người.
- Sau khi tự động hóa, mỗi release vẫn cần 0,5 ngày-người chạy tay phần không tự động được và 1,5 ngày-người bảo trì test.

a) Sau bao nhiêu release thì hoàn vốn nếu chỉ tính công?

b) Lãnh đạo thấy con số đó quá lâu và định bỏ dự án. Bạn đưa thêm những yếu tố nào vào cách tính?

<details><summary>Đáp án gợi ý</summary>

**a)** Mỗi release tiết kiệm 3 − (0,5 + 1,5) = 1 ngày-người. Hoàn vốn sau 25 / 1 = **25 release**, khoảng một năm.

**b)** Cách tính trên chỉ đo công tiết kiệm; nó bỏ qua phần lớn giá trị và phóng đại chi phí bảo trì (nhận định):

| Yếu tố | Ảnh hưởng |
|---|---|
| Tần suất chạy | Bộ tự động chạy mỗi đêm hoặc mỗi pull request, không chỉ mỗi release. Giá trị là phát hiện lỗi sớm, sửa rẻ hơn |
| Công bảo trì 1,5 ngày | Cao bất thường. Nếu phần lớn là test UI dễ vỡ, chuyển một phần xuống tầng API sẽ giảm mạnh ([Bài 02](../test-automation/02-kim-tu-thap-va-goc-phan-tu.md)) |
| Thời gian ra thị trường | Regression từ 3 ngày còn vài giờ có thể cho phép release dày hơn |
| Thời gian của tester | Dành cho exploratory, thiết kế test mới |

Syllabus liệt kê các lợi ích đó: giảm thời gian thực thi để phát hiện sớm và phản hồi nhanh, thêm thời gian cho tester thiết kế test sâu hơn. Syllabus cũng nêu rủi ro: kỳ vọng phi thực tế và ước lượng sai chi phí bảo trì (CTFL v4.0.1 mục 6.2).

Đề xuất: làm theo từng đợt, bắt đầu với phần chạy nhiều nhất và ổn định nhất, đo thời gian phản hồi và số defect bắt được sau mỗi đợt ([Bài 06](../test-automation/06-van-hanh-bo-automation.md), mục Đo hiệu quả bộ test). Nếu sau hai đợt công bảo trì vẫn cao, dừng lại xem thiết kế trước khi mở rộng.

</details>

### Câu 2. Đặt từng kiểm tra vào đúng tầng

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-automation Bài 02](../test-automation/02-kim-tu-thap-va-goc-phan-tu.md)

Chọn tầng phù hợp nhất (unit, API hoặc tích hợp, UI end-to-end, thủ công) cho từng kiểm tra:

1. Hàm tính phí trả góp cho 30 tổ hợp kỳ hạn và lãi suất.
2. API tạo đơn trả 409 khi gửi trùng khóa idempotency.
3. Khách đi trọn luồng chọn hàng, thanh toán, nhận email xác nhận.
4. Màn hình mới có dễ hiểu với người dùng lớn tuổi không.
5. Dịch vụ đơn hàng và dịch vụ kho vẫn hiểu nhau sau khi kho đổi phiên bản.
6. Trang chủ tải dưới 2 giây ở p95 khi có 500 người dùng đồng thời.

<details><summary>Đáp án gợi ý</summary>

| # | Tầng | Lý do | Quadrant |
|---|---|---|---|
| 1 | Unit | Nhiều tổ hợp, logic thuần, cần nhanh | Q1 |
| 2 | API | Kiểm hợp đồng và hành vi server, không cần UI | Q2 |
| 3 | UI end-to-end, chỉ một vài test | Luồng giá trị nhất, kiểm các phần nối với nhau | Q2 |
| 4 | Thủ công: usability test | Cần người thật đánh giá | Q3 |
| 5 | Contract test hoặc tích hợp | Bắt lệch hợp đồng sớm, không cần dựng cả hệ thống | Q2 |
| 6 | Test hiệu năng tự động, chạy theo lịch | Phi chức năng | Q4 |

Theo syllabus, test ở tầng thấp của pyramid nhỏ, cô lập, nhanh; test ở tầng cao chậm hơn và thường chỉ cần ít test (CTFL v4.0.1 mục 5.1.6). Quadrant Q3 gồm exploratory, usability, UAT, thường làm thủ công; Q4 gồm smoke và test phi chức năng trừ usability, thường tự động (mục 5.1.7).

Câu 1 là chỗ hay sai: đội đưa 30 tổ hợp lên UI vì "đó là cách người dùng thấy". UI chỉ cần một test kiểm số hiển thị khớp với số API trả về.

</details>

### Câu 3. Giao diện sẽ được thiết kế lại sau 4 tháng

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-automation Bài 01](../test-automation/01-khi-nao-tu-dong-hoa.md), [Bài 05](../test-automation/05-automation-api.md)

Sản phẩm sắp được thiết kế lại toàn bộ giao diện sau 4 tháng; API giữ nguyên. Lãnh đạo muốn bắt đầu automation ngay. Bạn ưu tiên gì trong 4 tháng này?

<details><summary>Đáp án gợi ý</summary>

Test UI viết bây giờ sẽ phải viết lại gần như toàn bộ sau 4 tháng. Đầu tư vào phần sẽ còn giá trị sau khi thiết kế lại (nhận định):

1. **Test API cho các luồng nghiệp vụ chính**: tạo đơn, thanh toán, hoàn tiền. API giữ nguyên nên test giữ được giá trị ([Bài 05](../test-automation/05-automation-api.md)).
2. **Hạ tầng dùng chung**: API client, factory dữ liệu, cấu hình môi trường, pipeline, báo cáo. Đây là phần dùng lại được cho test UI mới.
3. **Một bộ smoke UI rất nhỏ**, 5–10 test cho luồng sống còn, chấp nhận viết lại.
4. **Tham gia thiết kế giao diện mới** để đề xuất thuộc tính kiểm được, ví dụ role và label rõ ràng. Tài liệu Playwright khuyên ưu tiên thuộc tính người dùng nhìn thấy và hợp đồng rõ ràng thay vì CSS hay XPath ([Playwright, Best Practices](https://playwright.dev/docs/best-practices)).

Báo cáo với lãnh đạo bằng một kế hoạch theo mốc: tháng 1–3 làm API và hạ tầng, tháng 4 chuẩn bị bộ UI cho giao diện mới. Như vậy "bắt đầu ngay" vẫn được đáp ứng mà không đốt công vào code sắp bỏ.

</details>

### Câu 4. Đội automation riêng hay automation trong từng đội

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 04](../test-automation/04-thiet-ke-framework.md), [agile-testing Bài 01](../agile-testing/01-kiem-thu-trong-agile-va-devops.md)

Công ty có 4 đội sản phẩm. Hiện có một đội automation trung tâm 5 người, viết test sau khi tính năng đã release. Test thường đi sau sản phẩm 2–3 sprint và hay vỡ khi đội sản phẩm đổi giao diện. CTO hỏi có nên giải tán đội trung tâm và đưa người về từng đội không. Bạn phân tích thế nào?

<details><summary>Đáp án gợi ý</summary>

| Mô hình | Ưu | Nhược |
|---|---|---|
| Đội trung tâm viết test | Chuyên môn tập trung, framework thống nhất | Test đi sau, không ai trong đội sản phẩm sở hữu test, vỡ không ai sửa kịp |
| Người automation nằm trong từng đội | Test viết cùng lúc với tính năng, đội tự sửa khi đổi | Framework dễ phân mảnh, kỹ năng không đều giữa các đội |
| Lai: nhóm nền tảng nhỏ và automation trong từng đội | Nhóm nền tảng giữ framework, CI, công cụ chung; đội sản phẩm viết test của mình | Cần quy ước và review chéo |

Đề xuất mô hình lai (nhận định):

1. Đưa phần lớn người về các đội sản phẩm. Test là một phần của DoD: tính năng chưa có test thì chưa xong.
2. Giữ 1–2 người làm nền tảng: framework, fixture dùng chung, pipeline, dashboard flaky.
3. Developer cùng viết và review code test; phần review code test ở [Bài 04](../test-automation/04-thiet-ke-framework.md).
4. Đo trước và sau: độ trễ giữa tính năng và test, flaky rate, công bảo trì.

Syllabus nêu DevOps khuyến khích team tự chủ, phản hồi nhanh và đưa automation vào delivery pipeline; đồng thời nêu automation cần thêm nguồn lực và có thể khó duy trì (CTFL v4.0.1 mục 2.1.4). Mô hình lai đáp ứng cả hai ý.

</details>

## Phần B: Framework

### Câu 5. Review một test

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md), [Bài 04](../test-automation/04-thiet-ke-framework.md), [test-data-and-ci-cd Bài 02](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md)

Bạn review pull request có test sau. Liệt kê các vấn đề, xếp theo mức nghiêm trọng.

```typescript
test('đặt hàng thành công', async ({ page }) => {
  await page.goto('https://staging.example.test/login');
  await page.fill('#email', 'qa_user_01@example.test');
  await page.fill('#password', 'Matkhau123');
  await page.click('button');
  await page.waitForTimeout(5000);
  await page.click('div.products > div:nth-child(3) .btn');
  await page.click('text=Thanh toán');
  await page.waitForTimeout(3000);
  expect(await page.locator('.toast').isVisible()).toBe(true);
});
```

<details><summary>Đáp án gợi ý</summary>

| Mức | Vấn đề | Đề xuất |
|---|---|---|
| Nghiêm trọng | Mật khẩu viết thẳng trong code | Lấy từ biến môi trường hoặc kho bí mật; không commit thông tin đăng nhập ([Bài 04](../test-automation/04-thiet-ke-framework.md)) |
| Nghiêm trọng | Assertion chỉ kiểm toast hiện ra; không kiểm đơn được tạo, số tiền, trạng thái | Kiểm kết quả nghiệp vụ: mã đơn, tổng tiền, trạng thái qua UI hoặc API |
| Cao | Tài khoản dùng chung `qa_user_01` | Mỗi test tự tạo dữ liệu; dữ liệu dùng chung là nguyên nhân hàng đầu của test không ổn định ([test-data-and-ci-cd Bài 02](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md)) |
| Cao | `waitForTimeout` cố định | Dựa vào auto-wait và web-first assertion ([Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md)) |
| Cao | `expect(await ...isVisible()).toBe(true)` đọc giá trị một lần | `await expect(locator).toBeVisible()`; tài liệu Playwright khuyên không dùng assertion thủ công kiểu này ([Best Practices](https://playwright.dev/docs/best-practices)) |
| Trung bình | Locator `nth-child(3)` và `button` chung chung | Locator theo role và tên, hoặc test id; chọn sản phẩm theo dữ liệu test tự tạo |
| Trung bình | URL staging viết cứng | Lấy `baseURL` từ cấu hình môi trường |
| Thấp | Đăng nhập qua UI trong mỗi test | Dựng trạng thái đăng nhập một lần hoặc qua API ([Bài 05](../test-automation/05-automation-api.md)) |

Hai vấn đề đầu nghiêm trọng nhất. Lộ thông tin đăng nhập là sự cố bảo mật. Assertion yếu thì test xanh mà không chứng minh điều gì: đây là loại test tạo cảm giác an toàn giả.

</details>

### Câu 6. Thư viện dùng chung làm vỡ test của đội khác

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 04](../test-automation/04-thiet-ke-framework.md)

Ba đội dùng chung một thư viện helper cho test (đăng nhập, tạo đơn, API client). Một đội sửa hàm `taoDon()` để thêm tham số bắt buộc cho tính năng của họ. Sáng hôm sau, 140 test của hai đội kia đỏ. Phân tích và đề xuất cách tổ chức.

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân (nhận định):

- Thư viện dùng chung không có hợp đồng ổn định: đổi chữ ký hàm là breaking change nhưng không ai coi như vậy.
- Không có người sở hữu và quy trình review cho thư viện.
- Pipeline của đội sửa không chạy test của đội dùng thư viện, nên không ai thấy trước khi merge.

Đề xuất:

1. **Giữ tương thích ngược**: tham số mới là tùy chọn, có giá trị mặc định; hoặc thêm hàm mới thay vì sửa hàm cũ.
2. **Có người sở hữu thư viện** (nhóm nền tảng hoặc luân phiên), review bắt buộc cho mọi thay đổi.
3. **Chạy test của mọi đội dùng thư viện khi thư viện đổi**, ít nhất bộ smoke của từng đội.
4. **Nếu tách repo**: thư viện có phiên bản, đội dùng nâng cấp chủ động, có ghi chú thay đổi.
5. **Giữ thư viện mỏng**: chỉ chứa thứ thật sự dùng chung. Helper nghiệp vụ riêng nằm ở đội đó.

Đánh đổi giữa một repo và tách repo có ở [Bài 04](../test-automation/04-thiet-ke-framework.md), mục Một repo hay tách repo: một repo phát hiện vỡ ngay nhưng buộc mọi đội đi cùng nhịp; tách repo cho đội tự chủ nhưng dễ trễ phiên bản.

</details>

### Câu 7. Test phụ thuộc trạng thái feature flag trên staging

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-automation Bài 04](../test-automation/04-thiet-ke-framework.md), [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md)

Tính năng "thanh toán bằng điểm" nằm sau release toggle. Ai đó bật flag trên staging để demo; 25 test checkout cũ đỏ vì màn hình có thêm lựa chọn. Hôm sau flag bị tắt, test mới cho tính năng điểm lại đỏ. Framework nên xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Test đang phụ thuộc trạng thái toàn cục mà nó không kiểm soát. Đề xuất (nhận định):

1. **Test tự đặt trạng thái flag mà nó cần**, ở phạm vi nhỏ nhất có thể: theo người dùng test, theo phiên, hoặc qua header nếu hệ thống flag hỗ trợ ghi đè. Tránh bật tắt flag toàn môi trường từ test, vì test chạy song song sẽ giẫm lên nhau.
2. **Test cả hai trạng thái** cho tính năng có flag: bật thì luồng mới chạy đúng, tắt thì luồng cũ không bị ảnh hưởng. [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md) nêu, theo bài *Feature Toggles* của Martin Fowler, cấu hình quan trọng nhất là cấu hình sẽ chạy trên production, cộng cấu hình dự phòng khi flag bị tắt lại.
3. **Ghi trạng thái flag vào báo cáo test**, để khi đỏ biết ngay test chạy với cấu hình nào.
4. **Quy ước thay đổi flag trên môi trường dùng chung**: ai được bật, thông báo ở đâu.

Test cũ đỏ khi bật flag cũng là thông tin: nếu flag sẽ bật trên production, 25 test đó cần được cập nhật trước ngày bật.

</details>

### Câu 8. Test đỏ trên CI nhưng không ai biết vì sao

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md), [Bài 04](../test-automation/04-thiet-ke-framework.md)

Mỗi lần test đỏ trên CI, người trực mất trung bình 40 phút chạy lại ở máy mình để hiểu chuyện gì xảy ra. Báo cáo chỉ có tên test và dòng lỗi. Bạn bổ sung gì vào framework và báo cáo?

<details><summary>Đáp án gợi ý</summary>

Mục tiêu là người đọc báo cáo trả lời được "lỗi sản phẩm, lỗi test, lỗi môi trường hay flaky" mà không cần chạy lại (nhận định):

| Bổ sung | Tác dụng |
|---|---|
| Trace ở lần retry đầu tiên: `trace: 'on-first-retry'` | Tài liệu Playwright khuyên dùng trên CI ([Trace viewer](https://playwright.dev/docs/trace-viewer)); xem lại từng bước, network, DOM |
| Ảnh chụp màn hình và video khi trượt | Thấy trạng thái màn hình lúc lỗi |
| Mã request hoặc correlation ID của các call API trong test | Tra log server đúng request |
| Môi trường, phiên bản build, trạng thái flag, dữ liệu test đã dùng | Tái hiện đúng điều kiện |
| Phân loại kết quả passed, flaky, failed | Playwright phân loại test trượt lần đầu nhưng đạt khi chạy lại là flaky ([Retries](https://playwright.dev/docs/test-retries)) |
| Lịch sử kết quả của test trong 30 ngày | Phân biệt lỗi mới với test vốn chập chờn |

Thêm một bước quy trình: mỗi lần đỏ trên nhánh chính được gắn nhãn nguyên nhân. Dữ liệu này về sau cho biết bao nhiêu phần trăm lần đỏ là tín hiệu thật ([Bài 06](../test-automation/06-van-hanh-bo-automation.md), mục Đo hiệu quả bộ test).

</details>

## Phần C: Test flaky

### Câu 9. Đoán nguyên nhân từ triệu chứng

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md)

Ghép từng triệu chứng với nguyên nhân có khả năng nhất và cách xử lý:

1. Test chỉ trượt khi chạy cả bộ, chạy riêng thì luôn đạt.
2. Test đạt trên máy cá nhân nhưng trượt trên CI chạy headless; ảnh chụp cho thấy banner đồng ý cookie che nút cần bấm.
3. Test trượt nhiều hơn vào giờ cao điểm, lỗi là timeout khi gọi dịch vụ bản đồ bên ngoài.
4. Test trượt sau khi đội chuyển sang máy CI rẻ hơn, lỗi là timeout khi chờ phần tử.
5. Test trượt 1/50 lần; trace cho thấy hai request cập nhật giỏ hàng trả về theo thứ tự ngược.

<details><summary>Đáp án gợi ý</summary>

| # | Nguyên nhân có khả năng | Xử lý |
|---|---|---|
| 1 | Dữ liệu hoặc trạng thái dùng chung, phụ thuộc thứ tự chạy | Mỗi test tự tạo dữ liệu; tìm test nào để lại trạng thái |
| 2 | Trạng thái giao diện khác nhau giữa hai môi trường: trình duyệt CI không có cookie đồng ý, kích thước màn hình khác | Xử lý banner trong setup (đặt sẵn cookie đồng ý hoặc đóng banner), cố định viewport; không ép click bằng `force` |
| 3 | Phụ thuộc dịch vụ bên thứ ba | Mock hoặc chặn mạng tới bên thứ ba; tài liệu Playwright khuyên không test server bên thứ ba mình không kiểm soát ([Best Practices](https://playwright.dev/docs/best-practices)) |
| 4 | Chờ cố định hoặc timeout quá sát; máy chậm hơn | Bỏ chờ cố định, dựa vào auto-wait; kiểm số worker so với số nhân máy |
| 5 | Race condition của chính sản phẩm | Báo defect; test đang làm đúng việc |

Bảng nguyên nhân đầy đủ ở [Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md), mục Test flaky. Câu 5 là bẫy: gọi mọi test chập chờn là "flaky" rồi cho vào quarantine có thể giấu đi một lỗi đồng thời thật.

</details>

### Câu 10. Đọc số flaky của tháng

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md), [quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md)

Dữ liệu 30 ngày trên nhánh chính:

- Bộ có 1.200 test. 54 test có cả kết quả đạt và trượt trên cùng commit.
- Có 90 lần pipeline đỏ. Phân loại: 20 do defect sản phẩm, 15 do lỗi code test, 25 do môi trường, 30 do flaky.

Tính flaky rate và tỉ lệ đỏ do sản phẩm. Hai con số này nói gì về hành vi của developer, và bạn hành động thế nào?

<details><summary>Đáp án gợi ý</summary>

- Flaky rate = 54 / 1.200 = **4,5%**.
- Tỉ lệ đỏ do sản phẩm = 20 / 90 ≈ **22%**.

Công thức theo [Bài 06](../test-automation/06-van-hanh-bo-automation.md), mục Đo hiệu quả bộ test (nhận định).

Ý nghĩa: gần 4 trên 5 lần đỏ không phải lỗi sản phẩm. Developer sẽ học rằng màu đỏ thường là nhiễu, nên chạy lại hoặc bỏ qua, kể cả khi đỏ thật. Flaky rate 4,5% nghe nhỏ, nhưng với 1.200 test, xác suất một lần chạy có ít nhất một test flaky trượt là rất cao.

Hành động theo thứ tự tác động:

1. **Môi trường (25 lần)**: tìm nguyên nhân chung, ví dụ dịch vụ phụ thuộc không ổn định hoặc dữ liệu bị reset. Một sửa có thể bỏ được nhiều lần đỏ.
2. **Flaky (30 lần)**: sắp xếp 54 test theo số lần gây đỏ. Thường một nhóm nhỏ gây phần lớn. Quarantine có người sở hữu và hạn, sửa nhóm đầu.
3. **Lỗi code test (15 lần)**: thêm `--repeat-each` cho test mới trước khi đưa vào tầng chặn merge ([Command line](https://playwright.dev/docs/test-cli)).
4. **Mục tiêu theo dõi**: tỉ lệ đỏ do sản phẩm tăng dần, không phải số test tăng.

</details>

### Câu 11. Test trượt mỗi tháng một lần

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md), [test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md)

Test "báo cáo doanh thu tháng này" tạo một đơn rồi kiểm đơn đó có trong báo cáo. Test đạt gần như mọi ngày, nhưng trượt vào sáng ngày đầu tháng khi pipeline chạy lúc 06:30 giờ Việt Nam. Máy CI và database đặt múi giờ UTC. Đội đã gắn nhãn flaky và cho vào quarantine. Bạn có đồng ý không?

<details><summary>Đáp án gợi ý</summary>

Không đồng ý gọi đây là flaky. Test trượt có quy luật theo thời điểm là test tất định với một biến ẩn là thời gian.

06:30 giờ Việt Nam ngày 1 là 23:30 UTC ngày cuối tháng trước. Đơn tạo lúc đó được ghi theo UTC vào tháng trước, trong khi "tháng này" của báo cáo tính theo giờ Việt Nam đã sang tháng mới. Có hai khả năng:

- **Lỗi sản phẩm**: báo cáo cắt tháng sai múi giờ, đơn đặt từ 00:00 đến 06:59 ngày đầu tháng (giờ Việt Nam) bị đếm vào tháng trước. Khách sẽ thấy khi đối soát cuối tháng.
- **Lỗi test**: test tự tính "tháng này" theo giờ máy CI (UTC), khác cách sản phẩm tính.

Cách xử lý:

1. Tái hiện bằng cách cố định đồng hồ ở 23:59 ngày cuối tháng và 00:00, 06:59, 07:00 ngày đầu tháng theo giờ Việt Nam.
2. Nếu là lỗi sản phẩm: báo defect. Đây là loại lỗi khách thấy khi đối soát cuối tháng.
3. Nếu là lỗi test: cố định đồng hồ trong test, không phụ thuộc giờ hệ thống.
4. Thêm case biên thời gian vào bộ thiết kế test ([test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md), mục Múi giờ).

Quarantine ở đây có hại: nó giấu một tín hiệu có thể là lỗi sản phẩm, và chỉ một ngày mỗi tháng mới có cơ hội thấy lại.

</details>

### Câu 12. Tự động retry khi staging trả 502

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 05](../test-automation/05-automation-api.md), [Bài 06](../test-automation/06-van-hanh-bo-automation.md)

Staging hay trả 502 trong vài giây khi có deploy. Một developer đề xuất thêm vào API client của bộ test: mọi request trả 5xx thì tự gửi lại tối đa 3 lần. Bạn đánh giá đề xuất này thế nào?

<details><summary>Đáp án gợi ý</summary>

Đề xuất giảm triệu chứng nhưng có ba rủi ro (nhận định):

- **Giấu lỗi sản phẩm**: 500 do bug thật cũng bị gửi lại; nếu lần sau đạt, không ai biết server từng lỗi.
- **Gửi lại request không idempotent**: POST tạo đơn bị gửi lại sau 502 có thể tạo hai đơn. Test đạt nhưng dữ liệu sai, hoặc test trượt ở bước sau mà không ai hiểu vì sao.
- **Sai ý nghĩa của test**: nếu sản phẩm cần retry, đó là hành vi của client thật, phải được thiết kế và test riêng; nó không phải việc của bộ test.

Phương án tốt hơn:

1. **Sửa nguyên nhân**: không deploy vào staging khi đang chạy test, hoặc dùng triển khai không gián đoạn; pipeline chờ health check đạt trước khi chạy test.
2. **Nếu vẫn cần retry**, chỉ áp dụng cho request idempotent (GET), chỉ với mã 502 và 503, và ghi log mỗi lần retry để đếm được.
3. **Báo số lần retry trong báo cáo**. Số tăng dần là tín hiệu môi trường xấu đi.

Pytest có cùng tinh thần khi nói về plugin chạy lại test trượt: chạy lại chỉ giảm tác động tiêu cực của flaky bằng cách cho thêm cơ hội đạt, không sửa nguyên nhân ([pytest, Flaky tests](https://docs.pytest.org/en/stable/explanation/flaky.html), dẫn trong [Bài 06](../test-automation/06-van-hanh-bo-automation.md)).

</details>

## Phần D: Pipeline

### Câu 13. Tính số shard

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md), [Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md)

Bộ có 600 test UI, trung bình 30 giây mỗi test. Mỗi máy CI chạy ổn định 4 worker. Mỗi shard mất thêm khoảng 2 phút khởi động (cài phụ thuộc, khởi động trình duyệt). Mục tiêu: tầng chạy hằng đêm xong trong 15 phút.

a) Cần ít nhất bao nhiêu shard?

b) Vì sao nên chọn nhiều hơn con số tối thiểu?

c) Có cách nào khác ngoài thêm máy?

<details><summary>Đáp án gợi ý</summary>

**a)** Tổng thời gian chạy tuần tự: 600 × 30 giây = 18.000 giây = 300 phút. Mỗi máy 4 worker: 75 phút mỗi máy. Trừ 2 phút khởi động, còn 13 phút để chạy test, nên cần 75 / 13 ≈ 5,8, tức **ít nhất 6 shard**.

**b)** Phép tính giả định test chia đều. Thực tế, shard chậm nhất quyết định thời gian (nhận định):

- Test có thời lượng khác nhau; một vài test 3–4 phút làm lệch shard.
- Có test trượt và retry, kéo dài thêm.
- Máy CI không đều tốc độ.

Chọn 7–8 shard để có khoảng dư, và theo dõi thời gian từng shard. Nếu một shard luôn chậm hơn hẳn, xem test nào nằm trong đó ([Bài 06](../test-automation/06-van-hanh-bo-automation.md), mục Sharding qua nhiều máy).

**c)** Các cách giảm tải:

- Chuyển test kiểm logic xuống tầng API; một test API thường nhanh hơn nhiều so với test UI cùng nội dung.
- Dựng trạng thái qua API thay vì đi qua nhiều màn hình ([Bài 05](../test-automation/05-automation-api.md)).
- Bỏ test trùng lặp sau khi rà độ phủ.
- Không tăng worker vượt quá số nhân máy để "đỡ tốn máy": test sẽ chậm và chập chờn hơn, xem câu về `workers` ở [Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md).

</details>

### Câu 14. Đọc đoạn log pipeline

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md)

```text
[stage: api-tests] Starting 120 tests using 4 workers
[setup] seeding test data...
[setup] Error: connect ECONNREFUSED 10.0.3.15:5432
  ✘ orders › tao don thanh cong (0.4s)
  ✘ orders › tao don trung khoa idempotency (0.3s)
  ... 38 more failed
  ✓ health › api tra 200 (0.1s)
  ✘ refunds › hoan tien mot phan: expected 150000, received 149999 (1.2s)
[stage: api-tests] 41 failed, 79 passed
```

Bạn kết luận gì và làm gì trước tiên?

<details><summary>Đáp án gợi ý</summary>

Có hai nhóm lỗi khác nhau, phải tách ra:

1. **40 test trượt trong chưa đến nửa giây sau lỗi `ECONNREFUSED` tới cổng 5432**: bước seed không kết nối được database. Đây là lỗi môi trường hoặc hạ tầng, không phải 40 lỗi sản phẩm. Kiểm database của môi trường test có lên không, cấu hình địa chỉ có đổi không.
2. **Test hoàn tiền một phần lệch 1 đồng** (150.000 so với 149.999), chạy 1,2 giây, tức đã chạy đến bước kiểm: đây có thể là lỗi làm tròn thật của sản phẩm. Lỗi này không được để chìm trong 40 lỗi kia.

Thứ tự (nhận định, theo [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), mục Đọc log pipeline: phân loại trước, sửa sau):

1. Báo hạ tầng về database, chạy lại sau khi môi trường ổn.
2. Mở điều tra riêng cho test hoàn tiền, kiểm lại sau khi môi trường đã ổn để chắc nó không phụ thuộc lỗi seed.
3. Đề xuất cải tiến pipeline: bước seed lỗi thì dừng stage ngay và báo "môi trường hỏng", thay vì để 40 test chạy rồi trượt. Một smoke kiểm phụ thuộc trước khi chạy test là gate rẻ nhất.

</details>

### Câu 15. Migration database trong pipeline

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md)

Đội deploy nhiều lần mỗi ngày. Một thay đổi cần đổi tên cột `phone` thành `phone_number` trong bảng khách hàng. Pipeline hiện chạy migration rồi deploy code mới. Với rủi ro rollback và canary, bạn đề xuất kiểm gì trong pipeline?

<details><summary>Đáp án gợi ý</summary>

Rủi ro: trong lúc canary, bản cũ và bản mới chạy cùng lúc trên cùng database. Nếu migration đổi tên cột ngay, bản cũ đọc `phone` sẽ lỗi. Nếu phải rollback code, bản cũ cũng lỗi.

Đề xuất (nhận định; cách chia bước này là thực hành phổ biến, không có trong syllabus):

1. **Chia thay đổi thành các bước tương thích ngược**: thêm cột mới; code ghi cả hai cột và đọc cột mới; chuyển dữ liệu; sau khi mọi bản đã dùng cột mới mới xóa cột cũ ở một release sau.
2. **Kiểm trong pipeline**:
   - Chạy test của bản cũ trên schema sau migration. Đây là kiểm "rollback code có an toàn không".
   - Chạy migration trên bản sao dữ liệu đã che với khối lượng gần thật, đo thời gian và khóa bảng.
   - Đối soát dữ liệu sau chuyển: số bản ghi, giá trị rỗng, so khớp hai cột.
3. **Rollback đã chạy thử** trên môi trường test ([test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), mục Rollback chưa từng chạy thử là rollback không tồn tại).
4. **Chỉ số canary**: tỉ lệ lỗi truy vấn và lỗi nghiệp vụ ở các luồng dùng số điện thoại, như gửi OTP.

Câu trả lời "migration xong, test đạt" là chưa đủ khi bản cũ và bản mới cùng tồn tại trong một khoảng thời gian.

</details>

## Phần E: Quality gate

### Câu 16. Bộ quality gate mới đề xuất

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), [test-design-techniques Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md)

Một hệ thống 6 năm tuổi, coverage hiện 41%. Tech lead đề xuất bộ gate cho mọi pull request:

1. Coverage toàn repo ≥ 80%.
2. Không có cảnh báo SAST nào (hiện có 230 cảnh báo cũ).
3. Test E2E 100% đạt, cho phép `retries: 3`.
4. QA lead phê duyệt thủ công mọi lần deploy lên staging.

Nhận xét từng gate và đề xuất bộ gate thay thế.

<details><summary>Đáp án gợi ý</summary>

| Gate | Vấn đề | Thay bằng (nhận định) |
|---|---|---|
| 1 | Gate sẽ đỏ với mọi pull request ngay từ ngày đầu; đội sẽ xin bỏ qua hoặc viết test không assertion để tăng số | Coverage không giảm so với nhánh chính, và tối thiểu X% trên code mới hoặc code thay đổi |
| 2 | 230 cảnh báo cũ làm gate luôn đỏ | Không có cảnh báo mức cao mới so với đường cơ sở; xử lý cảnh báo cũ theo kế hoạch riêng |
| 3 | `retries: 3` cho phép test chập chờn đi qua mà không ai biết; "100% đạt" thành con số đẹp | Đạt trên tầng chặn merge, theo dõi và báo flaky; ở nhánh chính dùng `--fail-on-flaky-tests` ([Playwright CLI](https://playwright.dev/docs/test-cli)) |
| 4 | Một người thành nút cổ chai cho môi trường test; phê duyệt không có tiêu chí | Tự động cho staging; phê duyệt thủ công chỉ ở bước lên production, dựa trên báo cáo |

Nguyên tắc chung từ [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), mục Quality gate: gate phải đo được, có ngưỡng rõ, thật sự chặn và có người xử lý ngoại lệ. Gate không đạt được thì sớm muộn sẽ bị bỏ qua, và một gate bị bỏ qua thường xuyên còn tệ hơn không có gate.

Về gate 1: coverage chỉ đo phần code được chạy, không đo test có kiểm đúng không ([test-design-techniques Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md), mục 100% coverage, không có assertion).

</details>

### Câu 17. Hotfix bị chặn bởi test không liên quan

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md)

Production đang lỗi thanh toán. Bản hotfix đã sẵn sàng, nhưng gate regression đỏ ở một test xuất báo cáo, phần không liên quan đến hotfix. Developer muốn tắt gate để deploy. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không tắt gate cho cả pipeline, cũng không chặn hotfix vì một test không liên quan. Cần một quy trình ngoại lệ có kiểm soát (nhận định):

1. **Xác minh "không liên quan" bằng dữ liệu**: test đó có đỏ trên nhánh chính trước hotfix không; diff của hotfix có chạm vào module báo cáo không. Nếu test vốn đã đỏ trước hotfix, đó là thông tin mạnh.
2. **Người có thẩm quyền đã được quy định trước phê duyệt ngoại lệ**, ghi lại lý do, người duyệt, phạm vi chỉ cho lần deploy này.
3. **Chạy bù các kiểm tra liên quan đến hotfix**: smoke thanh toán, regression vùng thanh toán, theo dõi chỉ số sau deploy ([test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), mục Hotfix: nhanh nhưng không bỏ bước).
4. **Mở ticket cho test báo cáo** với người sở hữu và hạn. Nếu test đó đỏ vì lỗi sản phẩm, đó là một defect riêng.

Quy trình ngoại lệ nên được viết ra trước khi có sự cố. Lúc production đang lỗi là lúc tệ nhất để thương lượng luật.

</details>

### Câu 18. Định nghĩa tiêu chí canary cho tính năng thanh toán

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), [quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md)

Đội chuẩn bị canary cho luồng thanh toán viết lại: 5% lưu lượng trong 2 giờ, rồi 25%, rồi 100%. Bạn được giao định nghĩa trước "thế nào là xấu" để dừng. Bạn đề xuất chỉ số và ngưỡng ra sao?

<details><summary>Đáp án gợi ý</summary>

[test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md) dẫn Google SRE Workbook: canary là triển khai một phần, có giới hạn thời gian, kèm đánh giá, và so canary với control; chất lượng của canary phụ thuộc chỉ số được chọn.

Đề xuất (nhận định, ngưỡng là ví dụ):

| Nhóm | Chỉ số, so canary với control | Ngưỡng dừng gợi ý |
|---|---|---|
| Nghiệp vụ | Tỉ lệ thanh toán thành công | Thấp hơn control hơn 1 điểm phần trăm |
| Nghiệp vụ | Đơn bị trừ tiền nhưng không tạo | Bất kỳ trường hợp nào: dừng ngay |
| Nghiệp vụ | Tổng tiền thu so với tổng đơn (đối soát) | Lệch khác 0 |
| Kỹ thuật | Tỉ lệ lỗi 5xx | Cao hơn control hơn 0,5 điểm phần trăm |
| Kỹ thuật | p95 thời gian phản hồi | Tăng hơn 20% so với control |

Các điểm cần chốt trước:

- **Cỡ mẫu**: ở 5% lưu lượng, 2 giờ có đủ giao dịch để thấy lệch 1 điểm phần trăm không? Nếu không, kéo dài thời gian hoặc chấp nhận chỉ bắt được lệch lớn.
- **Chỉ số tuyệt đối cho lỗi tiền**: không chờ thống kê, một trường hợp là dừng.
- **Ai quyết định dừng, dừng bằng cách nào**: tắt flag hay rollback, đã thử chưa.
- **Phân nhóm**: người dùng ở lại trong nhóm canary suốt phiên, để số liệu không bị trộn.

Chỉ nhìn tỉ lệ lỗi HTTP là không đủ: thanh toán có thể trả 200 mà vẫn sai tiền.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, các mục 2.1.4 (DevOps và testing), 5.1.6 (test pyramid), 5.1.7 (testing quadrants), 6.2 (lợi ích và rủi ro của test automation): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Playwright, *Best Practices*: https://playwright.dev/docs/best-practices
- Playwright, *Retries*: https://playwright.dev/docs/test-retries
- Playwright, *Trace viewer*: https://playwright.dev/docs/trace-viewer
- Playwright, *Command line*: https://playwright.dev/docs/test-cli
- pytest, *Flaky tests*: https://docs.pytest.org/en/stable/explanation/flaky.html
- Feature toggle theo Martin Fowler và canary theo Google SRE Workbook: dẫn qua [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), nguồn gốc ghi ở bài đó
- Các tình huống, số liệu và ngưỡng trong bộ câu hỏi là tình huống minh họa, tự dựng
