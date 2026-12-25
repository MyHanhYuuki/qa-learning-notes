# Bài 04: Thiết kế framework automation

Bài này trình bày cách tổ chức một framework automation có thể sống nhiều năm: chia lớp (test, page, API client, dữ liệu, cấu hình), dùng fixture để dựng và dọn trạng thái, chạy trên nhiều môi trường, chọn báo cáo, và đặt quy ước review cho code test.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Locator và cách viết một Page Object ở [Bài 03](03-locator-page-object-va-test-flaky.md); bài này nói về chỗ Page Object nằm trong toàn bộ framework. Tự động hóa test API ở [Bài 05](05-automation-api.md); chạy song song, chọn test, quarantine ở [Bài 06](06-van-hanh-bo-automation.md). Ví dụ code dùng Playwright Test (TypeScript), có đối chiếu với pytest; sự kiện về công cụ dẫn theo tài liệu chính thức, phần thiết kế là nhận định.

## Khái niệm chính

### Vì sao cần thiết kế

ISTQB CTFL v4.0, mục 6.2 nêu rủi ro của test automation, trong đó có ước lượng sai thời gian, chi phí, công sức để giới thiệu công cụ, **bảo trì test script** và thay đổi quy trình test thủ công hiện có. Chi phí bảo trì là nơi phần lớn bộ automation thất bại (nhận định). Thiết kế framework là cách giảm chi phí đó: một thay đổi ở ứng dụng chỉ nên làm sửa một chỗ trong code test.

### Các lớp của framework

| Lớp | Trách nhiệm | Không được chứa | Ví dụ |
|---|---|---|---|
| Test | Kịch bản và assertion: "khi làm X thì kỳ vọng Y" | Locator, URL, thông tin đăng nhập, logic dựng dữ liệu dài | `checkout.spec.ts` |
| Page và component | Thao tác UI theo ý định người dùng | Assertion nghiệp vụ, dữ liệu cứng | `CheckoutPage`, `AddressForm` |
| API client | Gọi API theo nghiệp vụ, trả về đối tượng có kiểu | Assertion của test cụ thể | `OrderApi.create()` |
| Dữ liệu test | Tạo dữ liệu hợp lệ mặc định, cho phép ghi đè từng trường | Gọi trực tiếp UI | `buildOrder({ total: 0 })` |
| Fixture | Dựng và dọn trạng thái, nối các lớp lại cho test dùng | Kịch bản test | `loggedInPage`, `orderApi` |
| Cấu hình | Môi trường, URL, timeout, retry, reporter | Bí mật dạng văn bản trong repo | `playwright.config.ts`, biến môi trường |
| Tiện ích | Hàm thuần dùng chung: định dạng tiền, ngày | Trạng thái, gọi mạng | `formatVnd()` |

Quy tắc phụ thuộc: lớp trên gọi lớp dưới, không gọi ngược. Test gọi fixture, page, API client; page không gọi test; API client không biết page tồn tại (nhận định).

```mermaid
flowchart TD
    T["Test<br/>kịch bản + assertion"] --> F["Fixture<br/>dựng và dọn trạng thái"]
    T --> P["Page và component"]
    F --> P
    F --> A["API client"]
    F --> D["Dữ liệu test<br/>builder, factory"]
    A --> D
    P --> C["Cấu hình<br/>môi trường, baseURL"]
    A --> C
```

### Fixture

Tài liệu Playwright nêu fixture gói phần dựng và dọn ở cùng một chỗ nên dễ viết hơn; nếu có hook `after` dọn thứ mà hook `before` tạo, nên cân nhắc chuyển thành fixture ([Playwright, Fixtures](https://playwright.dev/docs/test-fixtures)).

| Khái niệm | Playwright Test | pytest |
|---|---|---|
| Khai báo | `test.extend({...})` | Hàm có `@pytest.fixture` |
| Dọn dẹp | Code sau `await use(...)` | Code sau `yield`; tài liệu khuyên dùng yield fixture ([pytest, How to use fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)) |
| Phạm vi | Mặc định mỗi test; `{ scope: 'worker' }` dựng một lần mỗi worker process ([Playwright, Fixtures](https://playwright.dev/docs/test-fixtures)) | `function` (mặc định), `class`, `module`, `package`, `session` ([pytest, How to use fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)) |
| Tự động dùng | `{ auto: true }`: dựng cho mọi test hoặc worker kể cả khi test không khai báo ([Playwright, Fixtures](https://playwright.dev/docs/test-fixtures)) | `autouse=True` |
| Dùng chung giữa file | Xuất `test` đã extend từ một module | Đặt trong `conftest.py` |

Chọn phạm vi là một đánh đổi (nhận định):

| Phạm vi | Được | Mất |
|---|---|---|
| Mỗi test | Cô lập hoàn toàn, dễ debug | Chậm nếu dựng tốn kém |
| Mỗi worker hoặc session | Nhanh | Trạng thái rò giữa test; test sau phụ thuộc test trước |

Mặc định chọn mỗi test. Chỉ nâng phạm vi cho tài nguyên đắt và **chỉ đọc** (tài khoản dùng để đăng nhập, danh mục sản phẩm), không nâng cho thứ test sẽ sửa (giỏ hàng, đơn hàng).

### Nhiều môi trường

Sự kiện từ tài liệu Playwright:

- Project cho phép chạy một nhóm test với timeout, retry khác nhau, hoặc trên môi trường khác nhau như staging và production; ví dụ trong tài liệu chạy staging với 2 retry và production với 0 retry ([Playwright, Projects](https://playwright.dev/docs/test-projects)).
- `baseURL` cho phép điều hướng bằng đường dẫn tương đối, ví dụ `page.goto('/settings')` ([Playwright, Test use options](https://playwright.dev/docs/test-use-options)).
- Biến môi trường có thể đọc trong file cấu hình; tài liệu gợi ý dùng file `.env` với gói `dotenv` ([Playwright, Parameterize tests](https://playwright.dev/docs/test-parameterize)).
- Mỗi project có thể lọc test theo tiêu đề bằng `grep` ([Playwright, TestProject](https://playwright.dev/docs/api/class-testproject)).

Nguyên tắc (nhận định):

| Nguyên tắc | Lý do |
|---|---|
| Code test không chứa URL hay tên môi trường | Đổi môi trường bằng cấu hình, không sửa code |
| Bí mật lấy từ biến môi trường hoặc kho bí mật của CI | Repo có thể bị sao chép; lịch sử git không xóa được |
| Dữ liệu phụ thuộc môi trường (ID sản phẩm, tài khoản) nằm trong file cấu hình theo môi trường hoặc được tạo lúc chạy | ID ở staging và production khác nhau |
| Test trên production chỉ đọc hoặc dùng tài khoản test riêng, được đánh tag và chọn bằng `grep` | Không tạo đơn thật, không gửi tin nhắn thật |

Tài liệu Playwright cảnh báo file trạng thái trình duyệt có thể chứa cookie và header nhạy cảm, và khuyên đưa thư mục chứa nó vào `.gitignore` ([Playwright, Authentication](https://playwright.dev/docs/auth)).

### Báo cáo

Playwright Test có các reporter tích hợp: list, line, dot, HTML, blob, JSON, JUnit, và cho phép dùng nhiều reporter cùng lúc, ví dụ `list` cho terminal và `json` cho file kết quả ([Playwright, Reporters](https://playwright.dev/docs/test-reporters)). Blob reporter dùng để gộp báo cáo khi chạy sharding ([Playwright, Sharding](https://playwright.dev/docs/test-sharding)).

Mỗi người đọc cần một dạng báo cáo (nhận định):

| Người đọc | Cần | Dạng |
|---|---|---|
| Người viết test, đang debug | Bước, ảnh, trace của test trượt | HTML report và trace |
| Pipeline CI | Kết quả máy đọc được để hiển thị và chặn merge | JUnit XML hoặc JSON |
| Đội, hằng ngày | Trạng thái nhanh trên pull request | Tóm tắt trong CI |
| QA lead, hằng tuần | Xu hướng: thời gian chạy, flaky, tỉ lệ trượt | Dữ liệu JSON gom về một nơi ([Bài 06](06-van-hanh-bo-automation.md)) |

### Quy ước review code test

Code test là code sản phẩm của đội QA: được review với cùng mức nghiêm túc. Checklist (nhận định, trừ chỗ có dẫn nguồn):

| Nhóm | Câu hỏi khi review |
|---|---|
| Ý định | Tên test nói rõ hành vi được kiểm? Đọc test hiểu nghiệp vụ mà không cần mở page object? |
| Assertion | Có assertion thật cho kết quả nghiệp vụ? Dùng web-first assertion thay vì đọc giá trị rồi so ([Playwright, Best Practices](https://playwright.dev/docs/best-practices))? |
| Cô lập | Test tự tạo dữ liệu? Chạy riêng một mình được? Chạy song song được? |
| Chờ | Không có `waitForTimeout` hay `sleep` cố định? |
| Lớp | Locator nằm trong page object? URL và bí mật nằm trong cấu hình? |
| Dọn dẹp | Dữ liệu tạo ra được dọn kể cả khi test trượt (đặt trong fixture)? |
| Độ ổn định | Test mới đã chạy lặp nhiều lần, ví dụ `--repeat-each` ([Playwright, Command line](https://playwright.dev/docs/test-cli))? |
| Không bỏ sót | Không còn `test.only`; CI dùng `--forbid-only` để chặn ([Playwright, Command line](https://playwright.dev/docs/test-cli)) |
| Giá trị | Test này bắt rủi ro gì mà test có sẵn chưa bắt? Có nên ở tầng thấp hơn ([Bài 02](02-kim-tu-thap-va-goc-phan-tu.md))? |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Framework tự viết hay dùng sẵn

**Tình huống minh họa.** Một đội muốn viết "framework nội bộ" bọc Playwright: lớp `BaseTest`, `BasePage` 2.000 dòng, hàm `clickElement()` bọc `click()` để "dễ đổi công cụ sau này".

| Phương án | Được | Mất |
|---|---|---|
| Lớp bọc dày quanh công cụ | Cảm giác kiểm soát, đổi công cụ "dễ" | Mất tính năng của công cụ (auto-wait, trace, fixture); người mới phải học thêm một API; tài liệu công cụ không dùng được |
| Dùng thẳng API công cụ, chỉ thêm lớp nghiệp vụ | Tận dụng tài liệu và cộng đồng; người mới làm được ngay | Gắn với công cụ |

Senior thường chọn phương án hai. Lý do: đổi công cụ là việc hiếm, còn bảo trì là việc hằng ngày. Lớp bọc chỉ có giá trị khi nó thêm ý nghĩa nghiệp vụ (`checkout.placeOrder()`), không khi nó chỉ đổi tên (`clickElement()`).

### 2. Kế thừa hay ghép

`BasePage` chứa mọi thứ là mẫu hay gặp và hay hỏng: mọi page kế thừa header, footer, menu, hàm tiện ích; sửa một chỗ vỡ hàng chục test. Ghép thành phần (page có thuộc tính `header: Header`, `cart: CartWidget`) cho phép dùng lại mà không kéo theo mọi thứ. Fixture cũng là ghép: test khai báo cái nó cần.

### 3. Dữ liệu test: builder thay cho file JSON khổng lồ

**Tình huống minh họa.** Bộ test dùng một file `testdata.json` 3.000 dòng, mỗi test đọc một khối theo khóa. Thêm một trường bắt buộc vào API đơn hàng làm hỏng 140 khối dữ liệu.

Builder tạo đối tượng hợp lệ mặc định, test chỉ ghi đè trường nó quan tâm. Thêm trường bắt buộc thì sửa một chỗ trong builder. Test đọc rõ hơn: `buildOrder({ total: 0 })` nói ngay test này về đơn 0 đồng.

Đánh đổi: builder cần người có kỹ năng lập trình duy trì; file dữ liệu dễ cho người không viết code chỉnh. Có thể giữ file dữ liệu cho bảng giá trị của test data-driven, dùng builder cho đối tượng nghiệp vụ.

### 4. Một repo hay tách repo

| Phương án | Được | Mất |
|---|---|---|
| Test nằm chung repo với ứng dụng | Thay đổi code và test trong cùng pull request; developer dễ chạy | QA cần quyền và quen quy trình của repo ứng dụng |
| Repo test riêng | Đội QA tự chủ | Lệch phiên bản giữa test và ứng dụng; test thường chạy sau, phản hồi chậm |

Với test API và component, nên để chung repo. Với E2E qua nhiều dịch vụ, repo riêng có thể hợp lý, nhưng cần cơ chế ghim phiên bản ứng dụng cho mỗi lần chạy.

### 5. Review code test là việc của ai

Nếu chỉ QA review code test, chất lượng phụ thuộc kỹ năng lập trình của đội QA. Mời developer review các thay đổi lớn của framework (fixture, cấu hình, client) đem lại góc nhìn về thiết kế code. Ngược lại, QA review test do developer viết sẽ thấy ca thiếu về nghiệp vụ. Cả hai chiều đều có lợi.

## Ví dụ thực tế

Bối cảnh giả định: bộ automation cho trang thương mại điện tử "Chợ Nhanh", Playwright Test, chạy trên local, staging và một bộ smoke chỉ đọc trên production.

### Cấu trúc thư mục

```text
tests/
  checkout/
    checkout-bnpl.spec.ts        # test: kịch bản + assertion
  smoke/
    homepage.smoke.spec.ts       # đánh tag @smoke, chạy được trên production
src/
  pages/
    checkout.page.ts             # page theo ý định người dùng
    components/
      address-form.ts
  api/
    order.api.ts                 # API client
    auth.api.ts
  data/
    order.builder.ts             # builder dữ liệu
  fixtures/
    index.ts                     # test = base.extend({...})
  utils/
    money.ts
config/
  env.staging.json               # ID sản phẩm, tài khoản test theo môi trường (không chứa mật khẩu)
  env.production.json
playwright.config.ts
.env.example                     # tên biến cần có, không có giá trị thật
```

### Fixture nối các lớp

```ts
// src/fixtures/index.ts (minh họa)
import { test as base } from '@playwright/test';
import { OrderApi } from '../api/order.api';
import { CheckoutPage } from '../pages/checkout.page';

type Fixtures = { orderApi: OrderApi; checkoutPage: CheckoutPage };

export const test = base.extend<Fixtures>({
  orderApi: async ({ request }, use) => {
    const api = new OrderApi(request);
    await use(api);
    await api.cancelCreatedOrders(); // dọn dẹp chạy cả khi test trượt
  },
  checkoutPage: async ({ page }, use) => {
    await use(new CheckoutPage(page));
  },
});
export { expect } from '@playwright/test';
```

Tương đương trong pytest: fixture `order_api` trong `conftest.py`, tạo client, `yield client`, rồi hủy đơn sau `yield`.

### Cấu hình nhiều môi trường và báo cáo

```ts
// playwright.config.ts (minh họa)
import { defineConfig } from '@playwright/test';

export default defineConfig({
  forbidOnly: !!process.env.CI,
  reporter: process.env.CI
    ? [['blob'], ['junit', { outputFile: 'results/junit.xml' }]]
    : [['list'], ['html']],
  use: { trace: 'on-first-retry' },
  projects: [
    { name: 'staging', use: { baseURL: process.env.STAGING_URL }, retries: 2 },
    { name: 'production-smoke', use: { baseURL: process.env.PROD_URL }, retries: 0, grep: /@smoke/ },
  ],
});
```

Điểm thiết kế: URL lấy từ biến môi trường; production chỉ chạy test có tag `@smoke`; retry khác nhau theo môi trường như ví dụ trong tài liệu Projects; trace chỉ thu ở lần retry đầu.

### Một test sau khi tách lớp

```ts
// tests/checkout/checkout-bnpl.spec.ts (minh họa)
import { test, expect } from '../../src/fixtures';
import { buildOrder } from '../../src/data/order.builder';

test('đơn trả sau 3 kỳ hiển thị lịch thanh toán đúng số kỳ', async ({ orderApi, checkoutPage, page }) => {
  const order = await orderApi.createDraft(buildOrder({ total: 3_000_000 }));
  await checkoutPage.open(order.id);
  await checkoutPage.payLater({ installments: 3 });
  await expect(page.getByRole('row', { name: /Kỳ \d/ })).toHaveCount(3);
});
```

Test không chứa locator của form, URL, hay mật khẩu; đọc test hiểu ngay nghiệp vụ.

### Checklist pull request cho code test (rút gọn để dán vào mẫu PR)

```text
- [ ] Tên test mô tả hành vi, có assertion nghiệp vụ
- [ ] Không có sleep/waitForTimeout; dùng web-first assertion
- [ ] Test tự tạo và tự dọn dữ liệu (qua fixture)
- [ ] Không có URL, mật khẩu, token trong code
- [ ] Đã chạy --repeat-each=10 trên CI cho test mới
- [ ] Test ở đúng tầng (unit/API/UI) theo chiến lược của đội
```

## Lỗi hay gặp / hiểu nhầm

- **Lớp bọc chỉ đổi tên API công cụ.** Thêm việc học, mất tính năng, không thêm ý nghĩa.
- **Assertion nằm trong page object.** Không dùng lại được cho ca tiêu cực; test đọc không thấy kỳ vọng.
- **Fixture phạm vi rộng cho dữ liệu bị sửa.** Test sau phụ thuộc test trước, trượt khi chạy song song.
- **Dọn dẹp đặt cuối thân test.** Test trượt giữa chừng thì không dọn; dữ liệu rác tích tụ.
- **Bí mật trong repo.** Kể cả file `.env` bị commit một lần cũng nằm lại trong lịch sử.
- **Một file dữ liệu khổng lồ.** Thêm một trường bắt buộc làm hỏng hàng trăm khối.
- **Code test không được review.** Lỗi thiết kế tích tụ tới khi không ai dám sửa.
- **Báo cáo chỉ dành cho người debug.** Không có dữ liệu máy đọc được thì không đo được xu hướng.

## Câu hỏi tự kiểm

1. Bạn tiếp nhận một bộ 600 test UI có `BasePage` 2.000 dòng, mọi page kế thừa nó. Mỗi lần đổi header là 80 test trượt. Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Không viết lại một lần. Tách dần: đưa header thành component riêng, các page dùng bằng ghép (thuộc tính `header`). Bắt đầu từ phần hay thay đổi nhất và phần gây nhiều test trượt nhất. Mỗi bước nhỏ, chạy lại toàn bộ test để không gây hồi quy cho chính bộ test.

Đánh đổi: tách dần tốn thời gian kéo dài nhiều sprint, trong lúc đó tồn tại hai kiểu code. Viết lại một lần thì rủi ro cao, bộ test không chạy được trong thời gian dài, mất lưới an toàn. Đặt quy ước "code mới không kế thừa BasePage" để không làm tình hình xấu thêm.

</details>

2. Đồng nghiệp đề xuất dùng fixture phạm vi worker cho giỏ hàng để test nhanh hơn 30%. Phân tích đề xuất này.

<details><summary>Đáp án gợi ý</summary>

Giỏ hàng là trạng thái bị test sửa. Dùng chung theo worker thì test sau thấy sản phẩm test trước thêm vào; kết quả phụ thuộc thứ tự và phân bổ test cho worker, sinh test flaky khó tái hiện.

Phương án thay thế: giữ giỏ hàng theo test nhưng dựng nhanh hơn, ví dụ qua API thay vì qua UI ([Bài 05](05-automation-api.md)); dùng phạm vi worker cho tài nguyên chỉ đọc như tài khoản đăng nhập. Đánh đổi: không đạt đủ 30% nhưng giữ được cô lập; độ tin cậy của kết quả quan trọng hơn vài phút.

</details>

3. Đội muốn chạy cùng bộ test trên staging và production. Một số test tạo đơn hàng thật. Bạn thiết kế thế nào?

<details><summary>Đáp án gợi ý</summary>

Tách bằng project và tag: project staging chạy toàn bộ; project production chỉ chạy test có tag `@smoke`, chỉ đọc hoặc dùng tài khoản test riêng được nghiệp vụ đồng ý. Project hỗ trợ cấu hình khác nhau theo môi trường và lọc test bằng `grep` (tài liệu Playwright Projects, TestProject).

Đánh đổi: bộ production nhỏ, không bao phủ luồng tạo đơn. Nếu nghiệp vụ cần kiểm luồng đó trên production, phải có cơ chế đơn test được đánh dấu, loại khỏi báo cáo doanh thu, tự hủy; quyết định này cần PO và vận hành đồng ý, không do QA tự làm.

</details>

4. Một pull request thêm 15 test mới, đều đạt, nhưng không test nào có assertion về kết quả nghiệp vụ, chỉ kiểm trang không lỗi. Bạn review thế nào?

<details><summary>Đáp án gợi ý</summary>

Yêu cầu sửa: test không có assertion nghiệp vụ chỉ chứng minh trang mở được, sẽ đạt kể cả khi tính sai tiền. Gợi ý cụ thể cho từng test: kỳ vọng gì về số tiền, trạng thái đơn, thông báo. Hỏi test nào đã có ở tầng thấp hơn để bỏ bớt.

Đánh đổi: chặn PR làm người viết chậm lại và có thể phật ý; cho qua thì bộ test tăng số lượng mà không tăng khả năng phát hiện lỗi, tốn thời gian chạy và bảo trì. Viết nhận xét theo hướng dạy (vì sao, ví dụ sửa) để lần sau người viết tự làm.

</details>

5. QA lead muốn dashboard xu hướng thời gian chạy và flaky, nhưng bộ test chỉ xuất HTML report. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Thêm reporter máy đọc được (JSON hoặc JUnit) song song với HTML; Playwright cho dùng nhiều reporter cùng lúc (tài liệu Reporters). Lưu file kết quả mỗi lần chạy trên nhánh chính vào một nơi cố định, gom thành dữ liệu xu hướng.

Đánh đổi: cần chỗ lưu và một script gom dữ liệu; nhưng không có dữ liệu thì không đo được hiệu quả bộ test ([Bài 06](06-van-hanh-bo-automation.md)). Bắt đầu với ba số: thời gian chạy, số test trượt, số test flaky.

</details>

6. Một tester đề xuất bọc mọi hàm Playwright vào lớp `UiActions` để "sau này đổi sang công cụ khác chỉ sửa một chỗ". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Hỏi lại xác suất đổi công cụ trong 2–3 năm tới và chi phí hằng ngày của lớp bọc: mất auto-wait theo ngữ cảnh, mất kiểu dữ liệu, người mới phải học API riêng, tài liệu chính thức không dùng được trực tiếp. Thực tế khi đổi công cụ, lớp bọc hiếm khi đủ để giữ nguyên test vì mô hình chờ và assertion khác nhau.

Đề xuất: chỉ thêm lớp mang nghĩa nghiệp vụ (page object, API client). Đánh đổi: chấp nhận gắn với công cụ để đổi lấy năng suất hằng ngày. Nếu tổ chức thật sự có kế hoạch đổi công cụ, đánh giá riêng thay vì trả trước chi phí cho mọi test.

</details>

7. Sau một sự cố, phát hiện file trạng thái đăng nhập của tài khoản test staging bị commit vào repo công khai. Bạn xử lý và phòng ngừa thế nào?

<details><summary>Đáp án gợi ý</summary>

Xử lý ngay: vô hiệu phiên và đổi mật khẩu tài khoản đó, coi như bí mật đã lộ; xóa file khỏi nhánh. Xóa file không xóa được lịch sử git, nên vô hiệu hóa là bước bắt buộc.

Phòng ngừa: thư mục trạng thái trình duyệt vào `.gitignore` như tài liệu Playwright Authentication khuyên; thêm công cụ quét bí mật trong pipeline; checklist review có mục "không có token, cookie, mật khẩu". Đánh đổi: quét bí mật đôi khi báo nhầm, làm chậm PR; vẫn đáng vì chi phí một lần lộ cao hơn nhiều.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 6.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Playwright, *Fixtures*: https://playwright.dev/docs/test-fixtures
- Playwright, *Projects*: https://playwright.dev/docs/test-projects
- Playwright, *TestProject* (API, `grep`, `retries`): https://playwright.dev/docs/api/class-testproject
- Playwright, *Test use options*: https://playwright.dev/docs/test-use-options
- Playwright, *Parameterize tests*: https://playwright.dev/docs/test-parameterize
- Playwright, *Authentication*: https://playwright.dev/docs/auth
- Playwright, *Reporters*: https://playwright.dev/docs/test-reporters
- Playwright, *Sharding*: https://playwright.dev/docs/test-sharding
- Playwright, *Command line*: https://playwright.dev/docs/test-cli
- Playwright, *Best Practices*: https://playwright.dev/docs/best-practices
- pytest, *How to use fixtures*: https://docs.pytest.org/en/stable/how-to/fixtures.html
- Cách chia lớp, quy tắc phụ thuộc, checklist review, cấu trúc thư mục, các đánh đổi: nhận định.
