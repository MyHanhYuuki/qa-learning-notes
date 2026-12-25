# Bài 04: Thiết kế test API từ hợp đồng và rủi ro

Bài này trình bày cách suy ra test API có hệ thống: từ hợp đồng OpenAPI, từ quy tắc nghiệp vụ, từ các thuộc tính HTTP như idempotent, rồi cắt bớt theo rủi ro. Phần cuối là một ví dụ đầy đủ trên API "orders" giả định. Người đọc được giả định đã biết equivalence partitioning và boundary value analysis.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Nguồn suy ra test

| Nguồn | Sinh ra loại test | Ghi chú |
|---|---|---|
| OpenAPI: schema request/response | Validation, boundary, contract | Schema Object là superset của JSON Schema 2020-12 (OpenAPI 3.1.0, mục 4.8.24) |
| OpenAPI: Responses Object | Mỗi status đã khai báo cần ít nhất một test | Tài liệu nên mô tả response thành công và các lỗi đã biết; `default` phủ các code không khai báo riêng (OpenAPI 3.1.0, mục 4.8.16) |
| OpenAPI: security | Test xác thực, phân quyền | Xem [Bài 03](03-xac-thuc-va-phan-quyen.md) |
| Quy tắc nghiệp vụ | Positive, negative, trạng thái | Không có trong schema: "không hủy đơn đã giao" |
| Thuộc tính HTTP | Idempotency, điều kiện, cache | RFC 9110, mục 9.2.2, 13; xem [Bài 01](01-http-va-rest.md), [Bài 02](02-status-code-va-header.md) |
| Sự cố đã xảy ra | Regression | Mỗi bug production nên để lại một test |

### Các nhóm test và điều cần assert

| Nhóm | Ý tưởng | Assert |
|---|---|---|
| Positive | Input hợp lệ tiêu biểu, gồm tổ hợp trường tùy chọn | Status, schema, giá trị, trạng thái lưu |
| Validation (negative) | Thiếu trường bắt buộc, sai kiểu, sai enum, JSON hỏng, trường thừa | Status 4xx nhất quán, body lỗi chỉ ra trường sai, không có thay đổi dữ liệu |
| Boundary | Đúng biên, ngay trong, ngay ngoài biên | Ranh giới đúng như schema và nghiệp vụ |
| Contract | Response khớp schema đã công bố | Kiểu, trường bắt buộc, không có trường lạ (nếu schema cấm) |
| Idempotency và đồng thời | Gọi lặp, gọi song song | Số bản ghi, trạng thái cuối |
| Pagination | Trang đầu, trang cuối, ngoài phạm vi, giới hạn kích thước trang | Không trùng, không sót, giới hạn được áp |
| Error format | Mọi lỗi theo cùng một định dạng | Trường bắt buộc của body lỗi, không lộ chi tiết nội bộ |

### Boundary trên trường JSON

JSON Schema 2020-12 định nghĩa biên rõ ràng, nên biên có thể lấy thẳng từ OpenAPI:

| Keyword | Ngữ nghĩa | Nguồn |
|---|---|---|
| `maximum` / `minimum` | Biên bao gồm (inclusive) | JSON Schema Validation 2020-12, mục 6.2.2 và 6.2.4 |
| `exclusiveMaximum` | Biên không bao gồm | JSON Schema Validation 2020-12, mục 6.2.3 |
| `maxLength` / `minLength` | Độ dài chuỗi tính theo ký tự | JSON Schema Validation 2020-12, mục 6.3.1 và 6.3.2 |
| `maxItems` | Số phần tử tối đa của mảng | JSON Schema Validation 2020-12, mục 6.4.1 |
| `enum` | Tập giá trị cho phép | JSON Schema Validation 2020-12, mục 6.1.2 |
| `required` | Thuộc tính bắt buộc của object | JSON Schema Validation 2020-12, mục 6.5.3 |
| `additionalProperties` | Áp schema cho thuộc tính không có trong `properties`/`patternProperties`; đặt `false` để cấm trường lạ | JSON Schema Core 2020-12, mục 10.3.2.3 |

Ngoài biên trong schema, trường JSON có các biên "ẩn" mà schema hiếm khi nói (nhận định): `null` so với thiếu trường, chuỗi rỗng, chuỗi chỉ có khoảng trắng, số âm, số thập phân khi chờ số nguyên, số rất lớn vượt kiểu số nguyên của backend, Unicode (emoji, ký tự tổ hợp) với `maxLength` vì "ký tự" của JSON Schema có thể khác cách backend đếm.

### Contract check với OpenAPI

- Responses Object phải có ít nhất một response code; nếu chỉ có một thì nên là response thành công (OpenAPI 3.1.0, mục 4.8.16).
- Contract check hai chiều: request mẫu của test phải hợp lệ theo schema request; response thực tế phải hợp lệ theo schema response của đúng status code.
- Schema response không có `additionalProperties: false` thì trường lạ (ví dụ dữ liệu nội bộ) vẫn "hợp lệ". Nhận định: với response chứa dữ liệu nhạy cảm, nên đề xuất đặt `false` hoặc kiểm trường thừa bằng test riêng.

### Error format

RFC 9457 (Problem Details for HTTP APIs) định nghĩa định dạng lỗi chuẩn với media type `application/problem+json` và các thành viên `type`, `title`, `status`, `detail`, `instance` (RFC 9457, mục 3 và 3.1). Chuẩn khuyến khích không để lộ chi tiết triển khai như stack dump qua HTTP (RFC 9457, mục 5). Dự án không bắt buộc dùng RFC 9457, nhưng cần một định dạng thống nhất để test được.

### Idempotency và pagination

- POST không idempotent theo chuẩn (RFC 9110, mục 9.2.2). Nhiều API thêm header khóa idempotency để client retry an toàn; header `Idempotency-Key` đang ở dạng Internet-Draft của IETF (draft-ietf-httpapi-idempotency-key-header), chưa phải RFC tại thời điểm viết. Hành vi cụ thể cần lấy từ hợp đồng của dự án.
- OWASP API4:2023 (Unrestricted Resource Consumption) nêu việc thiếu giới hạn số bản ghi mỗi trang trong một request là một dạng lỗ hổng. Test pagination cần có case `limit` rất lớn.

### Dọn dữ liệu test

Nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành:

- Mỗi test tự tạo dữ liệu nó cần (qua API hoặc seed), gắn tiền tố nhận diện (ví dụ `autotest-<run-id>`), và xóa trong bước teardown chạy cả khi test fail.
- Không dựa vào dữ liệu do test khác tạo; thứ tự chạy thay đổi sẽ làm test fail ngẫu nhiên.
- Với hệ thống không cho xóa (đơn hàng, hóa đơn), dùng trạng thái kết thúc (hủy) và job dọn định kỳ theo tiền tố.
- Dữ liệu dùng chung chỉ đọc (danh mục sản phẩm) được tạo một lần, không bị test nào sửa.

## Góc nhìn thực chiến

### Cắt test theo rủi ro (nhận định)

Mô hình "mỗi trường × mỗi biên × mỗi kiểu sai" tạo hàng trăm case cho một endpoint. Senior không viết hết mà chọn:

1. **Tự động sinh** phần cơ học: kiểu sai, thiếu trường bắt buộc, vượt `maxLength` có thể sinh từ OpenAPI bằng công cụ fuzz theo schema (xem [Bài 05](05-cong-cu-va-loi-hay-gap.md)).
2. **Viết tay** phần cần hiểu nghiệp vụ: chuyển trạng thái, tiền, quyền, gọi lặp, dữ liệu liên bảng.
3. **Bỏ** biến thể trùng lớp tương đương. Ví dụ kiểm `maxLength` cho 12 trường chuỗi cùng được validate bởi một thư viện thì chọn vài trường quan trọng thay vì cả 12.

### Sự cố minh họa (giả định)

Minh họa 1: endpoint danh sách đơn dùng phân trang `offset`. Trong lúc người dùng lướt, đơn mới được tạo làm các bản ghi bị đẩy xuống, trang 2 lặp lại một đơn của trang 1, còn một đơn khác không bao giờ hiện. Test pagination dùng dữ liệu tĩnh nên không thấy. Bài học: thêm case "chèn bản ghi giữa hai lần gọi trang" và hỏi dev cơ chế phân trang (offset hay cursor).

Minh họa 2: trường `quantity` có `maximum: 100` trong OpenAPI, test biên 100 và 101 đều đúng. Nhưng giỏ có 3 dòng, mỗi dòng 100, tổng 300 vượt giới hạn tồn kho, server trả 500. Biên nghiệp vụ trên tổng không nằm trong schema. Bài học: biên từ schema là điểm khởi đầu, không phải toàn bộ.

### Trao đổi với dev và PO

- Câu hỏi nên mang tới buổi refinement: "khi gửi trùng thì sao?", "trường thừa bị bỏ qua hay bị từ chối?", "`null` và thiếu trường khác nhau không?", "giới hạn trang tối đa là bao nhiêu?". Trả lời được ghi vào OpenAPI thì test có căn cứ.
- Khi hợp đồng im lặng, tester không tự quyết hành vi mong đợi; ghi câu hỏi và giả định tạm thời, đánh dấu rõ trong test case.

### Tín hiệu bộ test yếu (nhận định)

- Test viết từ response thực tế ("chụp" response rồi so), nên bug có sẵn trở thành kỳ vọng.
- Không có test nào cho status đã khai báo trong OpenAPI ngoài 200.
- Test để lại dữ liệu rác; môi trường test chậm dần và test fail ngẫu nhiên vì trùng tên.
- Không có contract check, nên đổi tên trường trong response chỉ bị phát hiện khi app lỗi.

## Ví dụ thực tế

Bối cảnh giả định: API "orders" của cửa hàng "Shop A".

`POST /orders` tạo đơn. Body theo OpenAPI (rút gọn):

```yaml
OrderCreate:
  type: object
  required: [customerId, items]
  additionalProperties: false
  properties:
    customerId: { type: string, format: uuid }
    note: { type: string, maxLength: 200 }
    items:
      type: array
      minItems: 1
      maxItems: 50
      items:
        type: object
        required: [sku, quantity]
        properties:
          sku: { type: string, pattern: "^[A-Z0-9-]{3,20}$" }
          quantity: { type: integer, minimum: 1, maximum: 100 }
```

Quy tắc nghiệp vụ (giả định): đơn mới có trạng thái `pending`; chỉ hủy được khi `pending` hoặc `paid`; khách chỉ thấy đơn của mình; API hỗ trợ header khóa idempotency cho POST; lỗi theo RFC 9457; `GET /orders?limit=` tối đa 100.

```mermaid
stateDiagram-v2
    [*] --> pending: POST /orders (201)
    pending --> paid: thanh toán
    pending --> cancelled: POST /orders/{id}/cancel
    paid --> cancelled: POST /orders/{id}/cancel
    paid --> shipped: giao vận
    shipped --> [*]
    cancelled --> [*]
    note right of shipped: hủy ở đây phải bị từ chối (409)
```

| ID | Nhóm | Kịch bản | Input chính | Kỳ vọng | Ưu tiên |
|---|---|---|---|---|---|
| OR-01 | Positive | Tạo đơn 1 dòng | `quantity: 1` | 201, `Location` trỏ tới đơn, `status: pending`; GET theo `Location` trả đúng đơn | Cao |
| OR-02 | Positive | Tạo đơn có `note`, 50 dòng | `maxItems` đúng biên | 201, đủ 50 dòng được lưu | Trung bình |
| OR-03 | Boundary | `quantity` = 0, 1, 100, 101 | | 0 và 101 bị từ chối 4xx; 1 và 100 tạo được | Cao |
| OR-04 | Boundary | `items` rỗng; 51 dòng | | 4xx, body chỉ ra `items` | Trung bình |
| OR-05 | Boundary | `note` 200 và 201 ký tự, có emoji | | 200 nhận; 201 từ chối; emoji đếm nhất quán | Thấp |
| OR-06 | Validation | Thiếu `customerId`; `quantity: "2"`; `quantity: 1.5` | | 4xx cùng định dạng lỗi; không tạo đơn | Cao |
| OR-07 | Validation | Trường thừa `"status": "paid"` | | 4xx (do `additionalProperties: false`); không có đơn `paid` | Cao |
| OR-08 | Validation | JSON hỏng; `Content-Type: text/plain` | | 400; 415 (RFC 9110, mục 15.5.16) | Trung bình |
| OR-09 | Idempotency | Gửi cùng body, cùng khóa idempotency 2 lần | | Một đơn duy nhất; lần 2 trả kết quả của lần 1 theo hợp đồng | Cao |
| OR-10 | Đồng thời | 2 request cùng khóa gửi song song | | Không tạo 2 đơn | Cao |
| OR-11 | Trạng thái | Hủy đơn `shipped` | | 409 (RFC 9110, mục 15.5.10), body nêu lý do; trạng thái giữ nguyên | Cao |
| OR-12 | Trạng thái | Hủy đơn đã `cancelled` | | Theo hợp đồng (idempotent thành công hoặc 409); không lỗi 5xx | Trung bình |
| OR-13 | Quyền | Khách B GET và hủy đơn của A | | 403/404; đơn A không đổi | Cao |
| OR-14 | Pagination | `limit=100`, `limit=101`, `limit=100000` | | 100 trả tối đa 100; giá trị lớn bị giới hạn hoặc từ chối (OWASP API4:2023) | Cao |
| OR-15 | Pagination | Tạo đơn mới giữa lần gọi trang 1 và trang 2 | | Không trùng, không sót (với cursor) | Trung bình |
| OR-16 | Error format | Mọi case 4xx ở trên | | `Content-Type: application/problem+json`, có `type`, `title`, `status`; không có stack trace | Cao |
| OR-17 | Contract | Response OR-01 kiểm theo schema `Order` | | Hợp lệ; không có trường ngoài schema | Cao |

Dọn dữ liệu: mọi đơn tạo trong lần chạy có `note` bắt đầu bằng `autotest-<run-id>`; teardown hủy các đơn còn `pending`/`paid`; job hằng đêm xóa đơn có tiền tố này trên môi trường test.

Khi chỉ còn thời gian cho 8 case, nhận định: giữ OR-01, OR-03, OR-06, OR-07, OR-09, OR-11, OR-13, OR-14. Lý do: phủ tạo đơn, biên tiền và số lượng, mass assignment, đơn trùng, trạng thái, quyền, tiêu thụ tài nguyên.

## Lỗi hay gặp / hiểu nhầm

- **"Có OpenAPI thì sinh test tự động là đủ."** Công cụ sinh từ schema không biết "không hủy đơn đã giao" hay "khách chỉ thấy đơn của mình".
- **"Negative test là gửi rác rồi thấy 4xx là đạt."** Cần kiểm thêm: không có thay đổi dữ liệu, body lỗi đúng định dạng, chỉ đúng trường sai.
- **"Schema validate xanh là response đúng."** Schema không kiểm giá trị nghiệp vụ (tổng tiền sai vẫn là số hợp lệ), và không cấm trường lạ nếu thiếu `additionalProperties: false` (JSON Schema Core 2020-12, mục 10.3.2.3).
- **"`maximum: 100` thì test 100 và 101."** Đúng một nửa: `maximum` là biên bao gồm (JSON Schema Validation 2020-12, mục 6.2.2), nhưng còn biên nghiệp vụ trên tổng và kiểu số.
- **"Teardown để sau."** Dữ liệu rác tích lũy là nguyên nhân hàng đầu của test không ổn định trong môi trường dùng chung (nhận định).

## Câu hỏi tự kiểm

1. Bạn sẽ làm gì khi nhận endpoint mới mà OpenAPI chỉ khai báo response 200, không có lỗi nào?

<details><summary>Đáp án gợi ý</summary>

OpenAPI 3.1.0, mục 4.8.16 nói tài liệu nên mô tả response thành công và các lỗi đã biết; chỉ có 200 là thiếu. Không tự đoán status lỗi rồi viết test theo đoán. Việc nên làm: liệt kê các tình huống lỗi rõ ràng (validation, không tìm thấy, không có quyền, xung đột trạng thái), hỏi dev status và định dạng lỗi cho từng tình huống, đề xuất cập nhật OpenAPI. Trong lúc chờ, viết test với giả định được đánh dấu rõ, và chạy thử để ghi nhận hành vi thực tế làm đầu vào cho cuộc trao đổi, không làm kỳ vọng.

</details>

2. Phân tích nguyên nhân: bộ test API chạy riêng từng test thì xanh, chạy cả bộ thì fail ngẫu nhiên 5 đến 10 case.

<details><summary>Đáp án gợi ý</summary>

Dấu hiệu điển hình của phụ thuộc dữ liệu giữa các test (nhận định): test dựa vào dữ liệu do test khác tạo hoặc sửa; dữ liệu trùng tên, trùng khóa duy nhất do không có tiền tố theo lần chạy; teardown không chạy khi test fail; chạy song song cùng sửa một bản ghi dùng chung; giới hạn rate (429) khi chạy cả bộ. Cách điều tra: chạy với thứ tự ngẫu nhiên và với một worker, so sánh; đọc response của case fail. Cách sửa: mỗi test tự tạo dữ liệu với định danh duy nhất, teardown đảm bảo chạy, dữ liệu dùng chung chỉ đọc.

</details>

3. Dev đề xuất bỏ `additionalProperties: false` khỏi schema request vì "client cũ gửi thêm trường lạ và bị lỗi". Bạn đánh giá đánh đổi thế nào?

<details><summary>Đáp án gợi ý</summary>

Lợi: tương thích ngược với client cũ. Hại: trường thừa không bị chặn ở lớp validation; nếu code map thẳng body vào model thì có rủi ro mass assignment (OWASP API3:2023), ví dụ gửi `status` hay `price`. Hướng trung gian: cho phép trường lạ nhưng bỏ qua có chủ đích (không bind vào model), và thêm test bắt buộc chứng minh các trường nhạy cảm như `status`, `price`, `ownerId` bị bỏ qua. Ghi quyết định và người chấp nhận rủi ro. Ở response, việc cấm trường lạ phục vụ mục tiêu khác (chống lộ dữ liệu) và có thể giữ.

</details>

4. Thời gian chỉ đủ cho 8 trên 17 case trong bảng ví dụ. Bạn chọn thế nào và giải thích với PO?

<details><summary>Đáp án gợi ý</summary>

Chọn theo tác động nhân với khả năng xảy ra (nhận định): OR-01 (luồng chính), OR-03 (biên số lượng ảnh hưởng tiền và tồn kho), OR-06 (validation cơ bản), OR-07 (mass assignment tạo đơn đã thanh toán), OR-09 (đơn trùng khi retry), OR-11 (hủy đơn đã giao), OR-13 (lộ đơn người khác), OR-14 (giới hạn trang). Với PO, trình bày phần bỏ lại (pagination khi dữ liệu thay đổi, Unicode trong note, định dạng lỗi) kèm hậu quả nếu lỗi xảy ra, để PO chọn release hay thêm thời gian. Đây là quyết định chung, tester cung cấp thông tin rủi ro.

</details>

5. `limit=100000` trả về 100000 bản ghi trong 40 giây. Dev nói "không ai gọi vậy đâu". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

OWASP API4:2023 liệt kê việc thiếu giới hạn số bản ghi mỗi trang là một dạng Unrestricted Resource Consumption: chỉ một client lỗi hoặc một người cố ý cũng làm chậm database cho mọi người dùng. Bằng chứng nên đưa: thời gian phản hồi, kích thước response, ảnh hưởng tới request khác trong lúc chạy (đo trên môi trường test, không thử trên production). Đề xuất: giới hạn tối đa phía server (trả 4xx hoặc cắt về mức tối đa, ghi vào OpenAPI), thêm test OR-14. Mức độ cao nếu endpoint công khai.

</details>

6. Test contract kiểm response theo schema xanh, nhưng app di động crash sau bản deploy mới. Phân tích các khả năng.

<details><summary>Đáp án gợi ý</summary>

Các khả năng: (1) schema quá lỏng: trường đổi từ bắt buộc sang tùy chọn, hoặc thiếu `required`, nên `null` hoặc thiếu trường vẫn xanh nhưng app không xử lý; (2) giá trị enum mới (`status: "on_hold"`) mà schema dùng `string` không có `enum`; (3) test kiểm theo OpenAPI bản mới, trong khi app đang dùng hợp đồng cũ, tức contract check chỉ chứng minh server khớp với chính tài liệu của nó; (4) lỗi ở status code không được test contract phủ. Hướng cải thiện: consumer-driven contract test (kỳ vọng do phía client định nghĩa, ví dụ Pact), schema chặt hơn, và kiểm thay đổi phá vỡ (breaking change) giữa hai phiên bản OpenAPI trước khi deploy.

</details>

7. Bạn sẽ làm gì khi môi trường test không cho xóa đơn hàng, và sau ba tháng có 2 triệu đơn rác làm API danh sách chậm?

<details><summary>Đáp án gợi ý</summary>

Ngắn hạn: phối hợp với dev hoặc DBA dọn theo tiền tố nhận diện nếu dữ liệu test có tiền tố; nếu không có, đây là bài học để thêm tiền tố. Dài hạn (nhận định): mọi dữ liệu test mang `autotest-<run-id>`; teardown đưa đơn về trạng thái kết thúc; job dọn định kỳ theo tiền tố; cân nhắc tách môi trường cho test tự động với khả năng reset dữ liệu. Đồng thời ghi nhận một phát hiện phụ có giá trị: API danh sách chậm với 2 triệu bản ghi có thể là rủi ro hiệu năng của production trong tương lai, nên báo cho team.

</details>

## Nguồn

- OpenAPI Specification 3.1.0, mục 4.8.16 (Responses Object), 4.8.24 (Schema Object): https://spec.openapis.org/oas/v3.1.0
- JSON Schema 2020-12, *JSON Schema Core*, mục 10.3.2.3: https://json-schema.org/draft/2020-12/json-schema-core
- JSON Schema 2020-12, *JSON Schema Validation*, mục 6.1.2, 6.2.2, 6.2.3, 6.2.4, 6.3.1, 6.3.2, 6.4.1, 6.5.3: https://json-schema.org/draft/2020-12/json-schema-validation
- RFC 9110, *HTTP Semantics*, mục 9.2.2, 13, 15.5.10, 15.5.16: https://www.rfc-editor.org/rfc/rfc9110
- RFC 9457, *Problem Details for HTTP APIs*, mục 3, 3.1, 5: https://www.rfc-editor.org/rfc/rfc9457
- IETF Internet-Draft, *The Idempotency-Key HTTP Header Field* (bản nháp, chưa phải RFC): https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- OWASP API3:2023 Broken Object Property Level Authorization: https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/
- OWASP API4:2023 Unrestricted Resource Consumption: https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/
