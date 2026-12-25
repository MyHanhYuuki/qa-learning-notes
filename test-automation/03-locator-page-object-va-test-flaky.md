# Bài 03: Locator, Page Object, test flaky và chạy automation trong CI

Bài này đi qua bốn chủ đề thực hành quyết định độ bền của một bộ test UI: chiến lược locator ổn định, tổ chức code bằng Page Object, nguyên nhân và cách xử lý test flaky, và cách đưa automation vào CI. Sự kiện về công cụ dẫn theo tài liệu chính thức của Playwright; phần còn lại là kinh nghiệm thực hành và được ghi là nhận định.

- **Cấp độ**: trung bình đến nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 25 phút
- **Cập nhật**: 2026-12-25

Mô tả ngắn flaky test và quarantine, Page Object và Screenplay, CI/CD quality gate có ở [modern-testing-practices](../modern-testing-practices/README.md) (mục 22, 24, 37). Syllabus ISTQB CTFL v4.0 không đi vào locator, Page Object hay flaky test; phần ISTQB duy nhất dùng ở bài này là lợi ích, rủi ro của automation (mục 6.2) và vai trò của CI (mục 2.1.4).

## Khái niệm chính

### Chiến lược locator

Locator là cách test tìm phần tử trên trang. Tài liệu Playwright nêu:

- Để test bền, Playwright khuyến nghị ưu tiên thuộc tính hướng người dùng (user-facing attributes) và hợp đồng tường minh (explicit contracts) ([Playwright, Locators](https://playwright.dev/docs/locators); [Best Practices](https://playwright.dev/docs/best-practices)).
- Ưu tiên role locator, vì đó là cách gần nhất với cách người dùng và công nghệ hỗ trợ (assistive technology) nhận biết trang ([Locators](https://playwright.dev/docs/locators)).
- Text locator dùng để tìm phần tử không tương tác như `div`, `span`, `p` ([Locators](https://playwright.dev/docs/locators)).
- Test id là cách bền nhất vì vẫn đạt khi text hay role đổi, nhưng không hướng người dùng; dùng khi đội theo phương pháp test id hoặc khi không tìm được bằng role hay text ([Locators](https://playwright.dev/docs/locators)).
- CSS và XPath không được khuyến nghị vì DOM hay đổi, làm test kém bền ([Locators](https://playwright.dev/docs/locators)).

| Loại locator | Ví dụ Playwright | Khi nào dùng (nhận định, theo hướng tài liệu trên) |
|---|---|---|
| Role | `page.getByRole('button', { name: 'Thanh toán' })` | Mặc định cho phần tử tương tác |
| Label | `page.getByLabel('Số tiền')` | Ô nhập có nhãn |
| Text | `page.getByText('Giao dịch thành công')` | Thông báo, nội dung tĩnh |
| Test id | `page.getByTestId('order-total')` | Phần tử không có role, nhãn rõ; text hay đổi theo ngôn ngữ |
| CSS, XPath | `page.locator('div.card > span:nth-child(2)')` | Tránh; chỉ khi không còn cách khác |

Nhận định: role locator còn có lợi ích phụ: nếu không tìm được nút bằng role, rất có thể nút đó cũng có vấn đề accessibility.

### Page Object

Tài liệu Playwright nêu Page Object giúp viết test dễ hơn bằng một API mức cao hợp với ứng dụng, và giúp bảo trì dễ hơn nhờ gom selector về một chỗ và tạo code dùng lại, tránh lặp ([Playwright, Page object models](https://playwright.dev/docs/pom)).

```ts
// Ví dụ minh họa, ứng dụng giả định
export class TransferPage {
  constructor(private page: Page) {}
  amount = () => this.page.getByLabel('Số tiền');
  submit = () => this.page.getByRole('button', { name: 'Chuyển tiền' });
  async transfer(toAccount: string, amount: string) {
    await this.page.getByLabel('Tài khoản nhận').fill(toAccount);
    await this.amount().fill(amount);
    await this.submit().click();
  }
}

// Trong test: assertion nằm ở test, không nằm trong page object
await transferPage.transfer('0123456789', '2000000');
await expect(page.getByText('Giao dịch thành công')).toBeVisible();
```

Nhận định về thiết kế Page Object:

| Nên | Tránh |
|---|---|
| Phương thức theo ý định người dùng: `transfer()`, `applyCoupon()` | Phương thức theo thao tác: `clickButton3()`, `typeIntoField()` |
| Assertion nằm trong test | Page object tự kiểm kết quả, khó dùng lại cho ca tiêu cực |
| Một lớp cho một trang hoặc một thành phần lớn (header, giỏ hàng) | Một lớp "BasePage" khổng lồ chứa mọi thứ |
| Dữ liệu test truyền vào | Dữ liệu cứng trong page object |

### Test flaky

Tài liệu Playwright phân loại kết quả khi bật retry ([Playwright, Retries](https://playwright.dev/docs/test-retries)):

| Phân loại | Ý nghĩa |
|---|---|
| passed | Đạt ngay lần chạy đầu |
| flaky | Trượt lần đầu, đạt khi chạy lại |
| failed | Trượt lần đầu và trượt mọi lần chạy lại |

Các cơ chế Playwright liên quan tới flaky (đã đối chiếu với tài liệu chính thức):

- **Auto-wait**: Playwright thực hiện một loạt kiểm tra actionability (ví dụ phần tử visible, stable, nhận sự kiện, enabled) trước khi thao tác, tự chờ tới khi các kiểm tra đạt; quá timeout thì báo `TimeoutError` ([Auto-waiting](https://playwright.dev/docs/actionability)).
- **Web-first assertion**: Playwright chờ tới khi điều kiện mong đợi đạt; tài liệu khuyên không dùng assertion thủ công kiểu `expect(await locator.isVisible()).toBe(true)` ([Best Practices](https://playwright.dev/docs/best-practices); [Assertions](https://playwright.dev/docs/test-assertions)).
- **Test isolation**: mỗi test nên hoàn toàn độc lập, có local storage, session storage, dữ liệu, cookie riêng; isolation giúp tái hiện được, dễ debug, tránh lỗi dây chuyền ([Best Practices](https://playwright.dev/docs/best-practices)).
- **Bên thứ ba**: tài liệu khuyên không test link tới trang ngoài hoặc server bên thứ ba mình không kiểm soát, vì chậm và nội dung không kiểm soát được ([Best Practices](https://playwright.dev/docs/best-practices)).
- **Phát hiện**: CLI có `--repeat-each <N>` để chạy mỗi test N lần và `--fail-on-flaky-tests` để báo lỗi nếu có test bị gắn cờ flaky ([Command line](https://playwright.dev/docs/test-cli)).
- **Điều tra**: tài liệu khuyên bật trace trên CI ở lần retry đầu tiên của test trượt bằng `trace: 'on-first-retry'` ([Trace viewer](https://playwright.dev/docs/trace-viewer)).

Nguyên nhân flaky thường gặp và cách sửa (nhận định, trừ chỗ có dẫn nguồn):

| Nguyên nhân | Dấu hiệu | Cách sửa |
|---|---|---|
| Chờ cố định (`waitForTimeout`, `sleep`) | Trượt khi máy CI chậm | Dựa vào auto-wait và web-first assertion (nguồn ở trên) |
| Dữ liệu dùng chung giữa test | Trượt khi chạy song song, đạt khi chạy riêng | Mỗi test tự tạo dữ liệu riêng; isolation theo khuyến nghị của tài liệu |
| Phụ thuộc thứ tự chạy | Trượt khi đổi thứ tự hoặc chạy một test lẻ | Bỏ phụ thuộc; dựng trạng thái qua API trong setup |
| Phụ thuộc dịch vụ ngoài | Trượt theo giờ, theo tình trạng mạng | Mock hoặc chặn mạng tới bên thứ ba |
| Assertion đọc giá trị một lần | Trượt khi UI cập nhật trễ | Web-first assertion thay vì đọc giá trị rồi so |
| Thời gian, múi giờ, ngày cuối tháng | Trượt vào ngày nhất định | Cố định đồng hồ trong test, không phụ thuộc giờ hệ thống |
| Animation, phần tử bị che | Click trúng phần tử khác | Chờ trạng thái nghiệp vụ, không ép click bằng `force` |
| Lỗi thật của sản phẩm (race condition) | Trượt ngẫu nhiên, trace cho thấy phản hồi sai | Báo defect; đây là test làm đúng việc |

### Automation trong CI

ISTQB CTFL v4.0, mục 2.1.4: CI/CD cho phản hồi nhanh về chất lượng code, thúc đẩy shift-left, giúp dựng môi trường test ổn định; nhưng phải dựng và bảo trì pipeline, công cụ, và test automation cần thêm nguồn lực.

Sự kiện công cụ từ tài liệu Playwright ([Setting up CI](https://playwright.dev/docs/ci)):

- Playwright khuyến nghị đặt `workers` là 1 trên môi trường CI để ưu tiên ổn định và tái hiện được; mặc định số worker bằng 50% số nhân CPU logic (trang Command line của tài liệu Playwright), và đặt cao hơn số đó gây timeout và lỗi không cần thiết.
- Muốn song song rộng hơn, dùng sharding: chia test ra nhiều job CI; CLI có tùy chọn `--shard` dạng `current/all` ([Command line](https://playwright.dev/docs/test-cli)).

```mermaid
flowchart LR
    PR["Pull request"] --> F["Tầng nhanh, chặn merge<br/>lint, unit, API, smoke UI"]
    F -- "đỏ" --> X["Chặn merge,<br/>trace và report làm artifact"]
    F -- "xanh" --> M["Merge"]
    M --> S["Tầng chậm, theo lịch<br/>E2E đầy đủ, đa trình duyệt"]
    S -- "flaky" --> Q["Quarantine có hạn<br/>và người sở hữu"]
```

## Góc nhìn thực chiến

Các tình huống là minh họa giả định; phần phân tích và mọi con số là nhận định.

### Flaky test ăn thời gian CI

Minh họa: bộ 400 test UI của một sàn thương mại điện tử bật `retries: 3` để "cho xanh". Thời gian pipeline tăng từ 25 lên 55 phút; báo cáo ghi 30 test flaky mỗi ngày nhưng không ai xem. Một lần, lỗi race condition thật ở bước trừ tồn kho bị retry che đi và lọt ra production trong đợt sale.

Phân tích:

| Quyết định | Hậu quả |
|---|---|
| Dùng retry làm giải pháp thay vì công cụ chẩn đoán | Che lỗi thật; tốn gấp nhiều lần thời gian CI |
| Không có người sở hữu test flaky | Danh sách flaky chỉ tăng |
| Không phân biệt flaky do test và flaky do sản phẩm | Race condition thật bị coi là "test chập chờn" |

Chính sách đề xuất (nhận định):

1. Retry chỉ để thu trace (`trace: 'on-first-retry'`), không để che lỗi; cân nhắc `--fail-on-flaky-tests` ở nhánh chính để flaky không lặng lẽ qua cổng.
2. Test bị gắn cờ flaky được đưa vào quarantine trong ngày: ra khỏi tầng chặn merge, có ticket, có người sở hữu, có hạn sửa (ví dụ 1 sprint); quá hạn thì xóa hoặc viết lại.
3. Mỗi test mới phải qua `--repeat-each` trên CI trước khi vào tầng chặn merge.
4. Theo dõi tỉ lệ flaky theo tuần; mục tiêu cụ thể do đội thống nhất.
5. Trước khi kết luận "lỗi test", mở trace xem sản phẩm có trả về sai không.

### Locator chiến: test id hay role

Minh họa: đội tranh luận gay gắt; developer muốn dùng test id khắp nơi cho "chắc", tester muốn role.

Nhận định: tài liệu Playwright thừa nhận cả hai: test id bền nhất nhưng không hướng người dùng, role gần với người dùng nhất. Một quy ước thực dụng: mặc định role và label; test id cho phần tử không có ngữ nghĩa rõ (ô tổng tiền, ô trong bảng dữ liệu) hoặc giao diện đa ngôn ngữ; cấm CSS theo cấu trúc DOM trong code review. Quan trọng hơn lựa chọn là **có quy ước và kiểm bằng review hoặc lint**.

### Page Object phình to

Minh họa: `CheckoutPage` có 1.800 dòng, 120 phương thức, mỗi người thêm một kiểu. Ai cũng sợ sửa.

Nhận định: tách theo thành phần (địa chỉ giao hàng, phương thức thanh toán, tóm tắt đơn); đưa phần dựng trạng thái (tạo giỏ hàng, đăng nhập) sang API hoặc fixture thay vì đi qua UI; xóa phương thức không còn test nào gọi.

## Ví dụ thực tế

Bối cảnh giả định: test "áp mã giảm giá" của "Chợ A" trượt khoảng 1 trong 15 lần trên CI, không bao giờ trượt trên máy cá nhân.

**Bước 1: tái hiện**. Chạy test với `--repeat-each=30` trên CI: trượt 2 lần. Trace của lần trượt cho thấy assertion đọc tổng tiền khi request áp mã chưa trả về.

**Bước 2: tìm nguyên nhân trong code test**:

```ts
// Trước: đọc giá trị một lần rồi so
await page.getByRole('button', { name: 'Áp dụng' }).click();
await page.waitForTimeout(500);
const total = await page.getByTestId('order-total').textContent();
expect(total).toBe('450.000 ₫');

// Sau: web-first assertion, Playwright chờ tới khi điều kiện đạt
await page.getByRole('button', { name: 'Áp dụng' }).click();
await expect(page.getByTestId('order-total')).toHaveText('450.000 ₫');
```

**Bước 3: kiểm có phải lỗi sản phẩm không**. Trace cho thấy phản hồi API đúng, chỉ chậm trên CI; kết luận lỗi nằm ở test. Nếu trace cho thấy API trả về tổng tiền sai trong một số lần, đó là defect sản phẩm và phải báo, không sửa test.

**Bước 4: phòng ngừa**. Thêm luật lint cấm `waitForTimeout` trong thư mục test; ghi nguyên nhân vào bảng theo dõi flaky của đội.

**Bước 5: kiểm lại**. Chạy `--repeat-each=50` trên CI: 50/50 đạt; đưa test về tầng chặn merge.

## Lỗi hay gặp / hiểu nhầm

- **"Retry là cách sửa flaky."** Playwright gọi test đạt sau khi retry là flaky ([Retries](https://playwright.dev/docs/test-retries)); retry chỉ phân loại và giúp thu trace, không sửa nguyên nhân.
- **"XPath đầy đủ là chắc nhất."** Tài liệu Playwright không khuyến nghị CSS và XPath vì DOM hay đổi ([Locators](https://playwright.dev/docs/locators)).
- **"Thêm `sleep` cho chắc."** Nhận định: chờ cố định vừa làm chậm vừa không bảo đảm; Playwright đã auto-wait trước thao tác và web-first assertion tự chờ.
- **"Flaky luôn là lỗi của test."** Nhận định: một phần flaky là race condition thật của sản phẩm; luôn xem trace trước khi kết luận.
- **"Chạy càng nhiều worker trên CI càng nhanh."** Tài liệu Playwright cảnh báo đặt worker vượt số nhân gây timeout và lỗi không cần thiết ([Setting up CI](https://playwright.dev/docs/ci)).
- **Page Object chứa assertion.** Nhận định: làm page object khó dùng lại cho ca tiêu cực và che ý định của test.

## Câu hỏi tự kiểm

1. Pipeline của đội có `retries: 3`, thời gian chạy gấp đôi so với 6 tháng trước, báo cáo luôn xanh. Bạn phân tích và đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Báo cáo xanh nhờ retry nghĩa là nhiều test thực chất là flaky theo phân loại của Playwright (trượt lần đầu, đạt khi retry). Nhận định: thời gian tăng gấp đôi gợi ý số test cần retry đang tăng, và retry có thể đang che lỗi thật. Đề xuất: lấy danh sách test flaky từ báo cáo, phân loại nguyên nhân, đưa vào quarantine có người sở hữu và hạn sửa; giảm retry, chỉ dùng để thu trace (`trace: 'on-first-retry'`); cân nhắc `--fail-on-flaky-tests` cho nhánh chính.

</details>

2. Một test trượt 1 trong 20 lần, chỉ trên CI. Trace cho thấy API tạo đơn hàng trả về hai đơn cho một lần bấm. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Nhận định: đây nhiều khả năng là defect sản phẩm (thiếu chống gửi trùng, race condition), không phải lỗi test. Test đang làm đúng việc. Báo defect kèm trace, mức độ nghiêm trọng cao vì liên quan tiền và tồn kho; không thêm retry hay sửa test cho xanh. Có thể thêm một test API chủ động gửi hai yêu cầu đồng thời để tái hiện ổn định.

</details>

3. Developer đề xuất gắn `data-testid` cho mọi phần tử và cấm các locator khác. Bạn đánh giá đề xuất này thế nào?

<details><summary>Đáp án gợi ý</summary>

Tài liệu Playwright nêu test id bền nhất nhưng không hướng người dùng, và khuyến nghị ưu tiên role vì gần cách người dùng, công nghệ hỗ trợ nhận biết trang. Nhận định: chỉ dùng test id thì mất tín hiệu accessibility và test có thể đạt dù nút mất nhãn. Đề xuất quy ước: role, label là mặc định; test id cho phần tử thiếu ngữ nghĩa hoặc đa ngôn ngữ; cấm CSS theo cấu trúc DOM.

</details>

4. `CheckoutPage` 1.800 dòng, sửa một chỗ làm vỡ test không liên quan. Bạn tái cấu trúc thế nào mà không làm đội ngừng giao hàng?

<details><summary>Đáp án gợi ý</summary>

Nhận định: làm từng bước. (1) Tìm phương thức không còn được gọi và xóa. (2) Tách theo thành phần (địa chỉ, thanh toán, tóm tắt) thành lớp nhỏ, lớp cũ tạm gọi sang lớp mới để test hiện có vẫn chạy. (3) Chuyển phần dựng trạng thái sang API hoặc fixture. (4) Chuyển assertion từ page object về test. Mỗi bước là một pull request nhỏ, chạy toàn bộ test liên quan; không viết lại toàn bộ một lần.

</details>

5. Đội muốn tăng `workers` trên CI từ 2 lên 8 để giảm thời gian chạy, máy CI có 2 nhân. Bạn góp ý gì?

<details><summary>Đáp án gợi ý</summary>

Tài liệu Playwright nêu đặt worker cao hơn số nhân gây timeout và lỗi không cần thiết, khuyến nghị worker là 1 trên CI để ổn định, và gợi ý sharding sang nhiều job CI để song song rộng hơn. Nhận định: dùng sharding hoặc máy CI lớn hơn; đồng thời kiểm test có thực sự độc lập không, vì song song hóa sẽ làm lộ flaky do dữ liệu dùng chung.

</details>

6. Bạn phải thiết kế pipeline cho đội mới: 300 unit test, 120 test API, 60 test UI. Ngân sách chặn merge là 10 phút. Bạn sắp xếp thế nào?

<details><summary>Đáp án gợi ý</summary>

Syllabus nêu lợi ích chính của CI là phản hồi nhanh (mục 2.1.4) và lợi ích của automation gồm giảm thời gian chạy để phát hiện lỗi sớm (mục 6.2). Nhận định: tầng chặn merge gồm lint, unit, toàn bộ API và một nhóm smoke UI cho luồng sống còn, chạy nhanh trước chậm sau; nếu vượt 10 phút thì shard. 60 test UI đầy đủ, đa trình duyệt chạy sau merge hoặc theo lịch, kết quả đỏ phải có người xử lý trong ngày. Lưu trace, report làm artifact; test mới qua `--repeat-each` trước khi vào tầng chặn.

</details>

7. Sau khi bạn bỏ hết `waitForTimeout`, một số thao tác click trên panel có animation bắt đầu trượt với `TimeoutError`, call log cho thấy Playwright đang chờ phần tử ổn định. Phân tích và xử lý.

<details><summary>Đáp án gợi ý</summary>

Playwright kiểm actionability (gồm stable) trước thao tác và báo `TimeoutError` nếu không đạt trong timeout; tài liệu định nghĩa phần tử stable khi giữ nguyên bounding box trong ít nhất hai animation frame liên tiếp ([Auto-waiting](https://playwright.dev/docs/actionability)). Lỗi này nghĩa là phần tử còn di chuyển quá lâu. Nhận định: không ép bằng `force`, vì như vậy test thao tác thứ người dùng chưa thao tác được. Hướng xử lý: chờ trạng thái nghiệp vụ trước (ví dụ panel đã mở xong), tắt animation trong môi trường test nếu đội đồng ý, hoặc báo developer nếu animation quá dài là vấn đề trải nghiệm thật.

</details>

## Nguồn

- Playwright, *Locators*: https://playwright.dev/docs/locators
- Playwright, *Best Practices*: https://playwright.dev/docs/best-practices
- Playwright, *Auto-waiting*: https://playwright.dev/docs/actionability
- Playwright, *Assertions*: https://playwright.dev/docs/test-assertions
- Playwright, *Page object models*: https://playwright.dev/docs/pom
- Playwright, *Retries*: https://playwright.dev/docs/test-retries
- Playwright, *Trace viewer*: https://playwright.dev/docs/trace-viewer
- Playwright, *Setting up CI*: https://playwright.dev/docs/ci
- Playwright, *Command line*: https://playwright.dev/docs/test-cli
- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 2.1.4, 6.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Bảng nguyên nhân flaky, quy ước locator và Page Object, chính sách quarantine, phần "Góc nhìn thực chiến", tình huống minh họa và các dòng ghi "nhận định": đánh giá của tác giả. Sự kiện Playwright đã đối chiếu với các trang trên ngày 2026-12-25.
