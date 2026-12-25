# Bài 05: Tự động hóa test API

Bài này trình bày cách viết bộ test API tự động bền và có giá trị: thiết kế API client, kiểm schema, quản lý dữ liệu và chuỗi gọi phụ thuộc nhau, và dùng API để dựng trạng thái cho test UI.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Thiết kế test API từ hợp đồng và rủi ro (nhóm test, biên trên trường JSON, error format, idempotency, dọn dữ liệu) ở [api-testing Bài 04](../api-testing/04-thiet-ke-test-api.md); bài này nói về phần code tự động hóa những test đó. Vị trí của API test trong framework ở [Bài 04](04-thiet-ke-framework.md). Ví dụ dùng Playwright Test (TypeScript) và Python (`requests`, `jsonschema`); sự kiện công cụ dẫn theo tài liệu chính thức, phần thiết kế là nhận định.

## Khái niệm chính

### Vì sao tự động hóa ở tầng API

Test API nằm ở giữa test pyramid ([Bài 02](02-kim-tu-thap-va-goc-phan-tu.md)): nhanh và ổn định hơn UI, gần nghiệp vụ hơn unit test. ISTQB CTFL v4.0, mục 6.2 nêu lợi ích của automation gồm giảm thời gian thực thi để phát hiện defect sớm hơn và phản hồi nhanh hơn; tầng API là nơi lợi ích này rõ nhất vì một test chạy trong mili giây đến vài giây (nhận định).

### API client

Client là lớp giữa test và HTTP. Sự kiện công cụ:

- Playwright Test có sẵn fixture `request`, tôn trọng các tùy chọn cấu hình như `baseURL` và `extraHTTPHeaders` ([Playwright, API testing](https://playwright.dev/docs/api-testing)).
- Có hai loại `APIRequestContext`: loại gắn với browser context (`page.request`, `context.request`) dùng chung cookie với trình duyệt và tự cập nhật cookie khi response có `Set-Cookie`; loại độc lập tạo bằng `apiRequest.newContext()` ([Playwright, API testing](https://playwright.dev/docs/api-testing)).
- Trong Python, `requests.Session` giữ tham số và cookie qua các request, và dùng connection pooling nên nhiều request tới cùng host dùng lại kết nối TCP ([Requests, Advanced Usage](https://requests.readthedocs.io/en/latest/user/advanced/)).

Ba mức client (nhận định):

| Mức | Hình dạng | Khi nào dùng |
|---|---|---|
| Gọi thẳng HTTP trong test | `request.post('/orders', { data })` | Test hợp đồng, test lỗi đầu vào, cần kiểm từng header |
| Client theo endpoint | `orderApi.create(body)` trả response | Phần lớn test chức năng |
| Client theo nghiệp vụ | `orderFlow.paidOrder({ items })` gói nhiều lời gọi | Dựng trạng thái cho test khác (UI, test luồng sau) |

Nguyên tắc cho client (nhận định):

| Nên | Tránh |
|---|---|
| Client trả về response hoặc đối tượng có kiểu; test tự assert | Client tự `expect(status).toBe(200)` bên trong: không viết được test lỗi |
| Một nơi đặt xác thực, header chung, base URL | Mỗi test tự ghép header |
| Ghi lại request và response khi test trượt (đính kèm báo cáo) | In toàn bộ body ra log, kể cả token và dữ liệu cá nhân |
| Có cách gọi "thô" cho test tiêu cực (gửi body sai kiểu) | Client chỉ nhận kiểu đúng, không gửi được dữ liệu sai |

### Kiểm schema

Kiểm schema xác nhận cấu trúc response khớp hợp đồng. Sự kiện cần nắm:

- Trong JSON Schema, mặc định thiếu thuộc tính là hợp lệ (trừ khi có `required`), và có thêm thuộc tính lạ cũng hợp lệ (trừ khi `additionalProperties` không cho phép) ([JSON Schema, object](https://json-schema.org/understanding-json-schema/reference/object)).
- Thư viện Python `jsonschema`: hàm `validate()` kiểm schema có hợp lệ trước rồi mới kiểm dữ liệu, và báo `ValidationError` khi dữ liệu sai; nếu dùng một schema cho nhiều lần kiểm, tài liệu gợi ý dùng trực tiếp lớp validator để tránh kiểm lại schema mỗi lần ([jsonschema, Schema Validation](https://python-jsonschema.readthedocs.io/en/stable/validate/)).

Hệ quả thực tế: một schema viết lỏng (không `required`, không giới hạn thuộc tính thừa) sẽ cho đạt gần như mọi response. Schema dùng cho test phải chặt hơn schema dùng cho tài liệu (nhận định).

Schema kiểm gì và không kiểm gì (nhận định):

| Schema bắt được | Schema không bắt được |
|---|---|
| Thiếu trường bắt buộc, sai kiểu, sai định dạng, giá trị ngoài enum | Giá trị đúng kiểu nhưng sai nghiệp vụ (tổng tiền sai) |
| Trường lạ xuất hiện (nếu đóng `additionalProperties`) | Thứ tự, phân trang, quan hệ giữa các trường |
| Response lỗi sai định dạng chung | Tác dụng phụ (email gửi, tồn kho trừ) |

Vì vậy mỗi test cần cả hai: schema cho cấu trúc, assertion riêng cho giá trị nghiệp vụ.

Nguồn schema: tốt nhất lấy từ đặc tả OpenAPI của dịch vụ (nguồn sự thật chung với developer) thay vì tự viết lại. Contract check hai chiều và vấn đề `additionalProperties` với dữ liệu nhạy cảm đã có ở [api-testing Bài 04](../api-testing/04-thiet-ke-test-api.md#contract-check-với-openapi).

### Dữ liệu và chuỗi gọi

Phần lớn test API cần dữ liệu đi trước: tạo khách hàng, tạo đơn, rồi mới thanh toán. Các mẫu (nhận định):

| Mẫu | Mô tả | Lưu ý |
|---|---|---|
| Tạo trong test, dọn trong fixture | Mỗi test tạo dữ liệu riêng qua API, fixture dọn sau `use`/`yield` | Mặc định nên dùng |
| Dữ liệu duy nhất | Tên, email, mã gắn tiền tố và mã lần chạy, ví dụ `autotest-<run>-<n>` | Chạy song song không đụng nhau; dọn theo tiền tố được |
| Chuỗi gọi trong một test | Kết quả lời gọi trước (ID, token, ETag) truyền vào lời gọi sau ngay trong test | Đọc được từ trên xuống; trượt bước nào thấy ngay |
| Chờ xử lý bất đồng bộ | Hỏi lại tới khi trạng thái đạt hoặc quá thời hạn | Playwright có `expect.poll` để biến một kiểm tra thành dạng hỏi lại ([Playwright, Assertions](https://playwright.dev/docs/test-assertions)); không dùng `sleep` cố định |

Mẫu nên tránh: test B dùng ID do test A tạo. Thứ tự chạy, chạy song song hay chạy lại một test lẻ đều làm B trượt. Nếu muốn kiểm cả luồng, viết một test luồng gồm các bước, không viết nhiều test phụ thuộc nhau.

### Dùng API để dựng trạng thái cho test UI

Tài liệu Playwright nêu khi chạy test trong trình duyệt, có thể gọi HTTP API của ứng dụng để chuẩn bị trạng thái server trước test hoặc kiểm hậu điều kiện trên server sau khi thao tác trên trình duyệt ([Playwright, API testing](https://playwright.dev/docs/api-testing)). Với đăng nhập, tài liệu Authentication mô tả cách xác thực bằng request API rồi lưu trạng thái, dùng khi ứng dụng hỗ trợ xác thực qua API dễ và nhanh hơn qua UI; cách được khuyến nghị cho test không có trạng thái server là đăng nhập một lần trong setup project rồi dùng lại trạng thái cho các test ([Playwright, Authentication](https://playwright.dev/docs/auth)).

| Phần của test UI | Làm qua UI | Làm qua API |
|---|---|---|
| Đăng nhập | Chỉ trong test về đăng nhập | Mọi test khác |
| Tạo dữ liệu đi trước (giỏ hàng, đơn nháp) | Không | Có |
| Hành vi đang kiểm | Có | Không |
| Kiểm hậu điều kiện ở server (đơn có trạng thái đúng) | Có thể, nếu UI hiển thị | Có, nhanh và chắc hơn |

Một test UI dựng trạng thái qua API, theo bảng trên:

```mermaid
sequenceDiagram
    participant S as Setup project
    participant T as Test
    participant API as API ứng dụng
    participant B as Trình duyệt
    S->>API: Đăng nhập bằng request
    S->>S: Lưu trạng thái đăng nhập
    T->>API: Tạo dữ liệu đi trước (đơn nháp)
    T->>B: Mở trang với trạng thái đã lưu
    T->>B: Thực hiện hành vi đang kiểm
    T->>API: Kiểm hậu điều kiện (trạng thái đơn)
    T->>API: Fixture dọn dữ liệu
```

Lợi ích: test UI ngắn hơn, nhanh hơn, ít flaky hơn, và chỉ trượt khi phần đang kiểm có vấn đề (nhận định).

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Schema test xanh mà sản phẩm vẫn sai

**Tình huống minh họa.** Đội có 300 test API, mỗi test chỉ gọi endpoint và kiểm schema. Release vẫn lọt lỗi tính phí giao hàng: response đúng cấu trúc, `shippingFee` là số hợp lệ, nhưng sai giá trị.

Phân tích: schema test kiểm hợp đồng, không kiểm nghiệp vụ. 300 test cho cảm giác bao phủ rộng nhưng chỉ ở một chiều.

| Lựa chọn | Được | Mất |
|---|---|---|
| Thêm assertion giá trị vào mọi test | Bắt lỗi nghiệp vụ | Tốn công, nhiều test cần dữ liệu có kỳ vọng tính trước |
| Giữ schema check tự động cho mọi endpoint, thêm test nghiệp vụ cho vùng rủi ro cao | Cân bằng công và giá trị | Vùng rủi ro thấp chỉ có schema |

Senior chọn phương án hai: schema check chạy chung qua một hàm cho mọi response, còn công viết test tập trung vào quy tắc tính tiền, phân quyền, trạng thái.

### 2. Chuỗi test phụ thuộc nhau

**Tình huống minh họa.** Bộ test có `test_01_create_order`, `test_02_pay_order`, `test_03_refund_order`, dùng biến toàn cục giữ ID. Khi bật chạy song song, test 2 và 3 trượt ngẫu nhiên; chạy lại riêng test 3 để debug thì luôn trượt.

Sửa: mỗi test tự dựng tiền điều kiện qua client nghiệp vụ (`paidOrder()`), hoặc gộp thành một test luồng nếu mục đích là kiểm cả chuỗi. Đánh đổi: dựng lại tiền điều kiện mỗi test tốn thêm vài trăm mili giây; đổi lại test chạy song song được và debug được từng test.

### 3. API dựng trạng thái cho UI, nhưng API cũng có lỗi

Khi test UI dựng trạng thái qua API, lỗi ở API dựng làm test UI trượt với thông báo khó hiểu. Cách xử lý:
- Kiểm kết quả bước dựng ngay (ví dụ `expect(response).toBeOK()`, có trong Playwright API assertions) để lỗi nằm đúng bước.
- Đánh dấu bước dựng trong báo cáo để người đọc biết trượt ở dựng chứ không ở hành vi đang kiểm.
- Bước dựng dùng endpoint ổn định, đã có test API riêng.

### 4. Khi không có API để dựng

Một số hệ thống cũ không có API cho thao tác cần dựng. Các lựa chọn: seed dữ liệu thẳng vào database qua script (nhanh nhưng bỏ qua logic nghiệp vụ, dễ tạo trạng thái không có thật), xin developer một endpoint chỉ bật ở môi trường test, hoặc chấp nhận dựng qua UI cho vài test. Endpoint riêng cho test là lựa chọn bền nhất nhưng cần bảo đảm nó không bao giờ bật ở production; điều này phải được kiểm bằng test hoặc cấu hình, không bằng lời hứa.

### 5. Dữ liệu nhạy cảm trong log

Ghi request và response khi test trượt rất có ích cho debug, nhưng log CI thường được nhiều người xem và lưu lâu. Lọc token, mật khẩu, số thẻ, dữ liệu cá nhân trước khi ghi; dùng dữ liệu giả cho mọi môi trường test.

## Ví dụ thực tế

Bối cảnh giả định: API đơn hàng của "Chợ Nhanh", tính năng "Mua trước trả sau".

### Client theo endpoint và theo nghiệp vụ (Playwright, TypeScript)

```ts
// src/api/order.api.ts (minh họa)
import type { APIRequestContext } from '@playwright/test';

export class OrderApi {
  private created: string[] = [];
  constructor(private request: APIRequestContext) {}

  async create(body: object) {
    const res = await this.request.post('/api/orders', { data: body });
    if (res.ok()) this.created.push((await res.json()).id);
    return res; // test tự quyết định assert gì
  }
  get(id: string) { return this.request.get(`/api/orders/${id}`); }
  pay(id: string, method: 'bnpl' | 'card', installments?: number) {
    return this.request.post(`/api/orders/${id}/payments`, { data: { method, installments } });
  }
  async cancelCreatedOrders() {
    for (const id of this.created) await this.request.post(`/api/orders/${id}/cancel`);
  }
}
```

### Test API: schema, giá trị, chuỗi gọi

```ts
// tests/api/bnpl.spec.ts (minh họa)
import { test, expect } from '../../src/fixtures';
import { buildOrder } from '../../src/data/order.builder';
import { assertMatchesSchema } from '../../src/api/schema';

test('trả sau 3 kỳ chia đều tổng tiền, phần lẻ dồn vào kỳ cuối', async ({ orderApi }) => {
  const created = await orderApi.create(buildOrder({ total: 1_000_000 }));
  await expect(created).toBeOK();
  const { id } = await created.json();

  const paid = await orderApi.pay(id, 'bnpl', 3);
  expect(paid.status()).toBe(201);
  const body = await paid.json();
  assertMatchesSchema('PaymentPlan', body);                 // cấu trúc theo OpenAPI

  const amounts = body.installments.map((i: { amount: number }) => i.amount);
  expect(amounts).toEqual([333_333, 333_333, 333_334]);    // giá trị nghiệp vụ
  expect(amounts.reduce((a: number, b: number) => a + b, 0)).toBe(1_000_000);

  await expect.poll(async () => (await (await orderApi.get(id)).json()).status)
    .toBe('PAYMENT_SCHEDULED');                              // xử lý bất đồng bộ
});
```

Quy tắc chia kỳ ở đây là giả định của ví dụ; trong dự án thật, kỳ vọng lấy từ yêu cầu.

### Kiểm schema bằng Python

```python
# minh họa: dùng một schema cho nhiều response thì tạo validator một lần
from jsonschema import Draft202012Validator

PAYMENT_PLAN = {
    "type": "object",
    "required": ["orderId", "installments"],
    "additionalProperties": False,
    "properties": {
        "orderId": {"type": "string"},
        "installments": {
            "type": "array", "minItems": 1,
            "items": {
                "type": "object",
                "required": ["dueDate", "amount"],
                "additionalProperties": False,
                "properties": {
                    "dueDate": {"type": "string", "format": "date"},
                    "amount": {"type": "integer", "minimum": 1},
                },
            },
        },
    },
}
validator = Draft202012Validator(PAYMENT_PLAN)

def assert_payment_plan(body):
    errors = sorted(validator.iter_errors(body), key=lambda e: list(e.path))
    assert not errors, "\n".join(f"{list(e.path)}: {e.message}" for e in errors)
```

Lưu ý: nếu không truyền `format_checker` cho validator thì thư viện không kiểm `format`, và `format` trong schema chỉ mang tính chú thích ([jsonschema, Schema Validation](https://python-jsonschema.readthedocs.io/en/stable/validate/)). Muốn kiểm định dạng ngày thì phải bật format checker; một số định dạng cần cài thêm gói phụ thuộc.

### Dựng trạng thái qua API cho test UI

```ts
// tests/ui/bnpl-schedule.spec.ts (minh họa)
import { test, expect } from '../../src/fixtures';
import { buildOrder } from '../../src/data/order.builder';

test('trang đơn hàng hiển thị lịch trả sau đã tạo', async ({ orderApi, page }) => {
  // Dựng qua API: đơn đã thanh toán trả sau 3 kỳ (không đi qua 6 màn hình checkout)
  const res = await orderApi.create(buildOrder({ total: 1_000_000 }));
  await expect(res).toBeOK();
  const { id } = await res.json();
  await expect(await orderApi.pay(id, 'bnpl', 3)).toBeOK();

  // Hành vi đang kiểm: UI
  await page.goto(`/orders/${id}`);
  await expect(page.getByRole('row', { name: /Kỳ \d/ })).toHaveCount(3);
});
```

Trạng thái đăng nhập của `page` lấy từ setup project theo tài liệu Authentication; `orderApi` dùng request context có token của cùng tài khoản.

### So sánh thời gian (số liệu minh họa)

| Cách dựng | Thời gian mỗi test | Tỉ lệ trượt không do lỗi sản phẩm (1 tháng) |
|---|---|---|
| Toàn bộ qua UI (đăng nhập, thêm giỏ, checkout 6 bước) | 48 giây | 4,2% |
| Đăng nhập bằng trạng thái lưu sẵn, dựng đơn qua API | 7 giây | 0,6% |

## Lỗi hay gặp / hiểu nhầm

- **Chỉ kiểm status code.** 200 với body sai vẫn đạt.
- **Chỉ kiểm schema.** Đúng cấu trúc, sai giá trị nghiệp vụ.
- **Schema lỏng.** Không `required`, không giới hạn thuộc tính thừa: gần như mọi response đều đạt.
- **Client tự assert thành công.** Không viết được test lỗi đầu vào và phân quyền.
- **Test phụ thuộc thứ tự.** Biến toàn cục giữ ID giữa các test; trượt khi chạy song song.
- **`sleep` cho xử lý bất đồng bộ.** Chậm khi hệ thống nhanh, trượt khi hệ thống chậm; dùng hỏi lại có hạn.
- **Dựng trạng thái cho UI qua UI.** Test dài, chậm, trượt ở bước không liên quan.
- **Log lộ token và dữ liệu cá nhân.**

## Câu hỏi tự kiểm

1. Đội có 400 test API, tất cả đạt, nhưng release vẫn lọt lỗi giá trị. Bạn phân tích nguyên nhân thế nào?

<details><summary>Đáp án gợi ý</summary>

Rà mẫu 20–30 test xem chúng assert gì: chỉ status, chỉ schema, hay có giá trị nghiệp vụ. Thường thấy phần lớn chỉ kiểm cấu trúc. Đối chiếu lỗi lọt với danh sách test: có test nào gọi endpoint đó không, test có kiểm trường sai không.

Đề xuất: đưa schema check vào một hàm chung chạy cho mọi response; dành công viết assertion giá trị cho vùng rủi ro cao (tiền, phân quyền, trạng thái). Đánh đổi: số test có thể không tăng, thậm chí giảm khi gộp test trùng, nhưng khả năng bắt lỗi tăng. Báo cáo theo rủi ro được bao phủ, không theo số test.

</details>

2. Một developer muốn API client tự `expect(response.ok())` trong mọi hàm để "test gọn hơn". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Assertion trong client chặn mọi test tiêu cực: test 400, 401, 403, 409 sẽ trượt ở client trước khi tới assertion của test. Đề xuất hai lớp: client trả response, test assert; thêm hàm tiện ích riêng cho bước dựng (`createOk()`) có kiểm thành công, dùng khi tạo tiền điều kiện.

Đánh đổi: test dài thêm một dòng; đổi lại một client phục vụ cả test tích cực và tiêu cực, và lỗi ở bước dựng vẫn được báo đúng chỗ.

</details>

3. Bạn cần test luồng tạo đơn, thanh toán, hoàn tiền. Đồng nghiệp viết ba test dùng chung một ID qua biến toàn cục. Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Xác định mục đích. Nếu muốn kiểm từng bước: mỗi test tự dựng tiền điều kiện qua client nghiệp vụ (test hoàn tiền tự tạo một đơn đã thanh toán). Nếu muốn kiểm cả luồng: một test luồng có các bước đặt tên rõ.

Đánh đổi: dựng lại tốn thêm thời gian chạy; giữ phụ thuộc thì không chạy song song được, chạy lại một test lẻ để debug không được, và một bước đầu trượt kéo theo cả chuỗi trượt với thông báo gây nhầm.

</details>

4. Test UI của bạn đi qua 6 màn hình checkout chỉ để tới trang lịch trả góp, mất gần một phút và hay trượt ở bước chọn địa chỉ. Bạn thiết kế lại thế nào?

<details><summary>Đáp án gợi ý</summary>

Dựng đơn đã thanh toán qua API, đăng nhập bằng trạng thái lưu sẵn từ setup project, rồi chỉ mở trang lịch trả góp và kiểm phần đó. Tài liệu Playwright mô tả dùng API để chuẩn bị trạng thái server cho test chạy trong trình duyệt.

Đánh đổi: test không còn kiểm luồng checkout; cần giữ một vài test E2E checkout đầy đủ riêng cho luồng đó. Bước chọn địa chỉ hay trượt là vấn đề cần sửa riêng, không phải lý do để mọi test đi qua nó.

</details>

5. Sau khi tạo đơn, hệ thống xử lý thanh toán bất đồng bộ trong 1–20 giây. Test hiện dùng `sleep(25)`. Phân tích và đề xuất.

<details><summary>Đáp án gợi ý</summary>

`sleep(25)` luôn tốn 25 giây kể cả khi xong sau 1 giây, và vẫn trượt nếu hệ thống chậm hơn bình thường. Nhân với hàng trăm test là hàng giờ chạy thừa.

Đề xuất: hỏi lại trạng thái với khoảng cách ngắn và thời hạn tối đa, ví dụ `expect.poll` trong Playwright; báo rõ trạng thái cuối khi quá hạn. Đánh đổi: thời hạn quá ngắn sinh flaky, quá dài làm test treo lâu khi có lỗi thật; chọn theo dữ liệu thực tế (ví dụ phân vị 99 của thời gian xử lý cộng biên).

</details>

6. Không có API để tạo tài khoản đã xác minh danh tính; quy trình thật cần duyệt tay. Test UI nào cũng cần tài khoản như vậy. Bạn chọn cách nào?

<details><summary>Đáp án gợi ý</summary>

Các lựa chọn: tài khoản dựng sẵn dùng chung chỉ đọc (nhanh nhưng test sửa dữ liệu thì không dùng được); seed thẳng database (nhanh nhưng có thể tạo trạng thái không hợp lệ); endpoint chỉ cho môi trường test (bền nhất).

Thường chọn endpoint test kèm kiểm soát chặt: tắt ở production bằng cấu hình, có test xác nhận endpoint trả lỗi trên môi trường production. Đánh đổi: cần developer làm và duy trì; nếu chưa có, tạm dùng nhóm tài khoản dựng sẵn, mỗi worker một tài khoản để chạy song song an toàn.

</details>

7. Log CI của bộ test API ghi đầy đủ request và response, kể cả header `Authorization`. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Coi token đã lộ: thu hồi và cấp lại token của tài khoản test. Sửa client để lọc header nhạy cảm và các trường như mật khẩu, số thẻ trước khi ghi; chỉ đính kèm request và response khi test trượt.

Đánh đổi: log ít chi tiết hơn làm debug khó hơn một chút; vẫn giữ đủ method, URL, status, body đã lọc. Thêm mục này vào checklist review code test.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 6.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Playwright, *API testing*: https://playwright.dev/docs/api-testing
- Playwright, *Authentication*: https://playwright.dev/docs/auth
- Playwright, *Assertions* (`expect.poll`): https://playwright.dev/docs/test-assertions
- Playwright, *APIResponseAssertions* (`toBeOK`): https://playwright.dev/docs/api/class-apiresponseassertions
- JSON Schema, *Understanding JSON Schema: object*: https://json-schema.org/understanding-json-schema/reference/object
- jsonschema (Python), *Schema Validation*: https://python-jsonschema.readthedocs.io/en/stable/validate/
- Requests, *Advanced Usage* (Session): https://requests.readthedocs.io/en/latest/user/advanced/
- Thiết kế test API trong repo: [api-testing Bài 04](../api-testing/04-thiet-ke-test-api.md)
- Ba mức client, mẫu dữ liệu và chuỗi gọi, số liệu so sánh, các đánh đổi: nhận định.
