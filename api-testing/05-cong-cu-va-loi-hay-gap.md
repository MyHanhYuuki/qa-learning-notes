# Bài 05: curl, Postman và các lỗi API hay gặp

Bài này dùng curl và Postman như công cụ điều tra chứ không chỉ để "bắn request": đọc đủ thông tin để báo bug chính xác, tránh các bẫy của công cụ, và nhận diện nhanh các nhóm lỗi API phổ biến. Host trong ví dụ là `https://api.example.test`, một tên miền giả định không tồn tại.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 25 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### curl: các tùy chọn tester dùng hằng ngày

| Tùy chọn | Tác dụng theo tài liệu curl | Dùng khi |
|---|---|---|
| `-i`, `--show-headers` | In header response cùng body; tên cũ `--include` vẫn dùng được (đổi tên từ 8.10.0) | Luôn bật khi điều tra: status và header là một nửa bằng chứng |
| `-v`, `--verbose` | In chi tiết quá trình; dòng `>` là header gửi đi, `<` là header nhận về | Kiểm request thực sự gửi gì (header, method sau redirect) |
| `-X`, `--request` | Chỉ định method | PUT, PATCH, DELETE |
| `-H`, `--header` | Thêm header | `Authorization`, `Accept`, `If-Match` |
| `-d`, `--data` | Gửi dữ liệu bằng POST, mặc định content type `application/x-www-form-urlencoded` | Form; cẩn thận khi gửi JSON |
| `--json` | Gửi JSON, tương đương `--data-binary` + `Content-Type: application/json` + `Accept: application/json`; không kiểm JSON có hợp lệ không (thêm từ 7.82.0) | Gửi body JSON gọn |
| `-s`, `--silent` | Tắt thanh tiến trình và thông báo lỗi | Dùng trong script |
| `-w`, `--write-out` | In thông tin sau khi truyền xong, biến dạng `%{response_code}` | Lấy status code trong script |
| `-f`, `--fail` | Thoát với mã lỗi 22, không in body khi status từ 400 trở lên; không hoàn toàn chắc chắn, đặc biệt với 401 và 407 | Script CI đơn giản; muốn giữ body thì dùng `--fail-with-body` |
| `-k`, `--insecure` | Bỏ qua bước xác minh kết nối TLS | Chỉ trên môi trường test có chứng chỉ tự ký, không bao giờ trong script dùng chung |

Nguồn bảng: trang hướng dẫn curl (curl manpage), các mục tương ứng.

Mặc định curl không coi status 4xx/5xx là lỗi (curl manpage, mục `--fail`). Script kiểm API bằng `curl ... && echo OK` sẽ in OK cả khi server trả 500.

### Ví dụ curl

```bash
# Xem đầy đủ status, header, body
curl -i https://api.example.test/orders/1001 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/json"

# Tạo đơn bằng JSON; --json tự đặt Content-Type và Accept
curl -i https://api.example.test/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: 7f9c2e1a-run-42" \
  --json '{"customerId":"3b1f...","items":[{"sku":"TSHIRT-M","quantity":2}]}'

# Cập nhật có điều kiện bằng ETag
curl -i -X PUT https://api.example.test/products/42 \
  -H "Authorization: Bearer $TOKEN" \
  -H 'If-Match: "v7"' \
  --json '{"name":"Áo thun","price":199000}'

# Chỉ lấy status code, dùng trong script
code=$(curl -s -o /dev/null -w '%{response_code}' \
  https://api.example.test/orders/1001 -H "Authorization: Bearer $TOKEN_B")
[ "$code" = "403" ] || [ "$code" = "404" ] || echo "BOLA? status=$code"

# Không gửi token: kỳ vọng 401 và header WWW-Authenticate
curl -s -o /dev/null -D - https://api.example.test/orders/1001
```

Ghi chú: `-D -` in header ra stdout (`--dump-header`); token đọc từ biến môi trường để không lưu trong lịch sử lệnh và trong tài liệu.

### Postman: những điều cần nắm

- **Biến và phạm vi**: Postman có năm phạm vi biến, từ rộng đến hẹp: global, collection, environment, data, local; trùng tên thì phạm vi hẹp nhất thắng (Postman Docs, trang Variables). Biến được dùng bằng cú pháp `{{base_url}}`.
- **Post-response script**: JavaScript chạy sau khi request thực hiện, dùng để assert (Postman Docs, trang Test scripts).

```javascript
pm.test("Tạo đơn trả 201 và có Location", function () {
  pm.response.to.have.status(201);
  pm.expect(pm.response.headers.get("Location")).to.match(/^\/orders\/\d+$/);
  const body = pm.response.json();
  pm.expect(body.status).to.eql("pending");
  pm.expect(body).to.not.have.property("internalNote");
});
```

Nhận định: Postman mạnh ở khám phá và chia sẻ request với dev; khi bộ test lớn và cần review code, chạy trong CI, quản lý dữ liệu test, nhiều team chuyển sang test bằng code (ví dụ Playwright request, REST Assured, pytest với requests). Hai cách không loại trừ nhau.

### Các lỗi API hay gặp

| Nhóm lỗi | Dấu hiệu | Căn cứ |
|---|---|---|
| Sai status code | Lỗi trả 200 kèm `"success": false`; validation trả 500; tạo mới trả 200 thay vì 201 theo hợp đồng | RFC 9110, mục 15 |
| Lộ stack trace, thông tin nội bộ | Body lỗi chứa tên class, câu SQL, đường dẫn file, phiên bản framework | OWASP API8:2023 (thông báo lỗi chứa stack trace); RFC 9457, mục 5 |
| Thiếu kiểm quyền | Đổi ID đọc được dữ liệu người khác; người dùng thường gọi được endpoint quản trị | OWASP API1:2023, API5:2023 |
| Body lỗi không nhất quán | Endpoint A trả `{"error": "..."}`, B trả `{"message": "..."}`, C trả HTML | RFC 9457, mục 3 (một định dạng chuẩn để tham chiếu) |
| Thiếu header bảo mật, cache | Dữ liệu cá nhân có `Cache-Control: public` | OWASP API8:2023 (không gửi chỉ thị bảo mật hoặc cache); RFC 9111, mục 5.2.2.7 |
| Không giới hạn tài nguyên | `limit` không giới hạn, không có rate limit (không bao giờ thấy 429) | OWASP API4:2023; RFC 6585, mục 4 |
| Dữ liệu thừa trong response | Trả `passwordHash`, trường nội bộ | OWASP API3:2023 |

```mermaid
flowchart LR
    A["Thấy hành vi lạ<br/>trên UI hoặc log"] --> B["Tái hiện bằng curl -i / -v<br/>(bỏ UI ra khỏi phương trình)"]
    B --> C{"Lỗi nằm ở API?"}
    C -- "Có" --> D["Rút gọn request tối thiểu<br/>vẫn gây lỗi"]
    C -- "Không" --> E["Chuyển sang điều tra client"]
    D --> F["Bug report: lệnh curl đã che token,<br/>status, header, body, kỳ vọng + căn cứ"]
```

## Góc nhìn thực chiến

### curl là ngôn ngữ chung với dev (nhận định)

Bug report kèm một lệnh curl tái hiện được (đã che token) thường được dev xử lý nhanh hơn ảnh chụp màn hình, vì dev chạy được ngay và không phải đoán header. Postman có chức năng xuất request thành lệnh curl, và DevTools của trình duyệt có "Copy as cURL"; nhớ xóa cookie và token trước khi dán vào ticket.

### Sự cố minh họa (giả định)

Minh họa 1: script smoke test sau deploy dùng `curl -s https://.../health && echo PASS`. Một lần deploy hỏng, endpoint trả 503, script vẫn in PASS vì curl mặc định không coi 5xx là lỗi (curl manpage, mục `--fail`). Pipeline đẩy bản lỗi lên production. Bài học: luôn kiểm status rõ ràng bằng `-w '%{response_code}'` hoặc `--fail-with-body`, và kiểm cả nội dung body.

Minh họa 2: một tester dán lệnh curl có header `Authorization` thật vào ticket công khai trong nội bộ cả công ty. Token sống 30 ngày. Bài học: token test nên sống ngắn (RFC 6750, mục 5.3 khuyến nghị bearer token sống ngắn, một giờ trở xuống), và quy ước che token là một phần của checklist bug report.

Minh họa 3: body lỗi 500 trên staging chứa câu SQL đầy đủ. Dev nói "production tắt debug rồi". Sau khi được phép theo quy trình kiểm thử production của tổ chức (người phê duyệt, phạm vi, thời gian), tester dùng tài khoản test gửi một request validation sai (không phải tấn công, chỉ là input sai kiểu) và thấy cùng câu SQL. Bài học: kiểm cấu hình lỗi trên đúng môi trường đích, nhưng chạm production luôn cần phê duyệt, kể cả với request "vô hại": request lỗi có thể kích hoạt WAF, cảnh báo của đội giám sát an ninh hoặc khóa tài khoản. Cùng quy tắc với truy vấn production ở [sql-for-testers Bài 02, Góc nhìn 4](../sql-for-testers/02-doi-soat-va-kiem-du-lieu.md#4-an-toàn-giá-trị-của-dữ-liệu-lớn-hơn-giá-trị-của-câu-truy-vấn). Lộ stack trace thuộc OWASP API8:2023.

### Khi thời gian ngắn

Thứ tự (nhận định): (1) kiểm quyền bằng hai token (một vòng lặp curl hoặc Postman runner); (2) gửi input sai kiểu vào vài endpoint chính, đọc body lỗi tìm stack trace; (3) so định dạng lỗi giữa các endpoint; (4) kiểm header cache trên endpoint dữ liệu cá nhân. Bốn việc này làm trong một buổi và thường tìm ra bug thật.

### Tín hiệu bộ test và quy trình yếu (nhận định)

- Collection Postman chỉ có request, không có post-response script nào; "test" là người chạy và nhìn.
- Token, mật khẩu nằm trong collection được export và commit lên repo.
- Script curl không kiểm status code.
- Không ai biết bộ test chạy với biến của environment nào; kết quả khác nhau giữa các máy do biến global ghi đè.

### Đi xa hơn: contract testing và fuzz API

- Đồ án kiểm thử hợp đồng consumer-driven với Pact: [qa-api-contract-testing-pact](https://github.com/MyHanhYuuki/qa-api-contract-testing-pact). Phù hợp khi muốn chặn thay đổi phá vỡ giữa client và server, như câu hỏi 6 của [Bài 04](04-thiet-ke-test-api.md).
- Đồ án fuzz API theo schema OpenAPI: [qa-api-fuzzing-schemathesis](https://github.com/MyHanhYuuki/qa-api-fuzzing-schemathesis) (đang chuẩn bị). Hướng này tự sinh phần validation và boundary cơ học từ schema, để tester dành thời gian cho test nghiệp vụ. Chỉ fuzz hệ thống mình được phép test, thường là bản chạy cục bộ.

## Ví dụ thực tế

Bối cảnh giả định: người dùng báo "thỉnh thoảng hủy đơn bị lỗi hệ thống". Quá trình điều tra bằng curl:

| Bước | Lệnh (rút gọn) | Quan sát | Kết luận tạm |
|---|---|---|---|
| 1 | `curl -i -X POST .../orders/1001/cancel -H "Authorization: Bearer $T"` | 200, đơn `cancelled` | Luồng chính chạy |
| 2 | Lặp lại bước 1 | 500, body có `NullPointerException at OrderService.cancel` | Hủy lần hai gây 500 và lộ stack trace |
| 3 | Hủy đơn `shipped` | 500, cùng stack trace | Không xử lý trạng thái không hợp lệ |
| 4 | Hủy đơn không tồn tại `/orders/999999/cancel` | 500 | Không trả 404 |
| 5 | Hủy đơn của người khác bằng token B | 200, đơn của A bị hủy | Lỗi nghiêm trọng hơn lỗi được báo: BOLA |

Bug report tách thành hai: (1) BOLA ở endpoint hủy, mức nghiêm trọng cao nhất, báo riêng cho người phụ trách bảo mật theo quy trình; (2) 500 và lộ stack trace ở các trạng thái không hợp lệ, kỳ vọng 409 cho bước 2 và 3 (RFC 9110, mục 15.5.10) và 404 cho bước 4 (RFC 9110, mục 15.5.5), body không chứa chi tiết nội bộ (RFC 9457, mục 5). Bước 5 không có trong báo cáo gốc của người dùng; nó tìm ra được vì tester chủ động thử ma trận quyền khi đã mở terminal.

## Lỗi hay gặp / hiểu nhầm

- **"curl trả về thành công nghĩa là API thành công."** curl mặc định không coi 4xx/5xx là lỗi (curl manpage, mục `--fail`).
- **"Gửi JSON bằng `-d` là đủ."** `-d` đặt content type `application/x-www-form-urlencoded` (curl manpage, mục `-d`); server có thể từ chối hoặc parse sai. Dùng `--json` hoặc thêm `-H "Content-Type: application/json"`.
- **"`--json` kiểm JSON giúp mình."** Không; curl không kiểm tính hợp lệ của dữ liệu (curl manpage, mục `--json`). Điều này lại có ích khi muốn gửi JSON hỏng có chủ đích.
- **"Biến trong environment là giá trị được dùng."** Nếu biến cùng tên có ở phạm vi hẹp hơn (data, local) thì giá trị đó thắng (Postman Docs, trang Variables).
- **"Bật `-k` cho tiện."** Bỏ xác minh TLS che mất lỗi chứng chỉ thật và tập thói quen nguy hiểm.
- **"Lỗi 500 chỉ là lỗi kỹ thuật, severity thấp."** 500 kèm stack trace là lỗ hổng cấu hình (OWASP API8:2023); 500 có thể che giấu lỗi logic nghiêm trọng như ví dụ bước 5.

## Câu hỏi tự kiểm

1. Bạn sẽ làm gì khi dev nói không tái hiện được bug "lưu hồ sơ thất bại" mà bạn đã báo kèm ảnh chụp màn hình?

<details><summary>Đáp án gợi ý</summary>

Bỏ UI ra khỏi phương trình: dùng DevTools hoặc proxy lấy request thực, "Copy as cURL", chạy lại bằng `curl -i -v` để xác nhận API trả lỗi. Rút gọn request tới mức tối thiểu vẫn lỗi (bỏ header thừa, bớt trường). Che token, dán lệnh và response (status, header, body) vào ticket. Nếu curl thành công nhưng app lỗi, vấn đề nằm ở client, chuyển hướng điều tra. Cách này biến cuộc tranh luận "máy tôi chạy được" thành dữ liệu cả hai bên cùng chạy được.

</details>

2. Phân tích nguyên nhân: smoke test sau deploy luôn xanh nhưng đã hai lần production lỗi ngay sau deploy.

<details><summary>Đáp án gợi ý</summary>

Kiểm script trước: nếu dùng `curl ... && echo PASS` thì 4xx/5xx vẫn PASS vì curl mặc định không coi đó là lỗi (curl manpage, mục `--fail`). Các khả năng khác: smoke test gọi endpoint health chỉ trả "process còn sống" mà không chạm database hay dịch vụ phụ thuộc; smoke chạy trước khi lưu lượng chuyển sang bản mới; chạy vào instance cũ. Sửa: assert status cụ thể và nội dung body; thêm một luồng nghiệp vụ đọc thật (ví dụ GET một sản phẩm cố định); chạy sau khi chuyển lưu lượng.

</details>

3. Collection Postman của team được commit lên repo kèm environment chứa token và mật khẩu test. Bạn xử lý và đề xuất thế nào?

<details><summary>Đáp án gợi ý</summary>

Ngay lập tức: coi các secret là đã lộ, đề nghị thu hồi và cấp lại token, đổi mật khẩu tài khoản test; xóa khỏi lịch sử repo nếu repo công khai hoặc rộng (chỉ xóa file trong commit mới là không đủ). Lâu dài (nhận định): environment chỉ commit bản mẫu không có giá trị; secret lấy từ secret store của CI hoặc vault; token test sống ngắn (RFC 6750, mục 5.3); thêm bước quét secret trước khi commit. Trình bày với team như cải tiến quy trình, không phải đổ lỗi cá nhân.

</details>

4. Bạn có 3 giờ để đánh giá chất lượng một API nội bộ chưa ai test. Lên kế hoạch.

<details><summary>Đáp án gợi ý</summary>

Gợi ý (nhận định): 30 phút đọc OpenAPI hoặc tài liệu, chọn endpoint chạm dữ liệu nhạy cảm và thay đổi trạng thái. 60 phút test quyền: hai tài khoản cùng vai trò, một vai trò thấp, đổi ID và gọi endpoint quản trị. 45 phút input sai kiểu và thiếu trường trên các endpoint chính, đọc body lỗi tìm stack trace và kiểm tính nhất quán định dạng lỗi. 30 phút header cache, giới hạn `limit`, gọi lặp POST. 15 phút viết báo cáo xếp theo rủi ro, kèm lệnh curl tái hiện. Phần không kịp làm được ghi rõ là chưa phủ.

</details>

5. Body lỗi 500 trên production có tên bảng và câu SQL. PO hỏi "người dùng thường có thấy không, có cần sửa gấp không?". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Người dùng thường không thấy trên UI, nhưng bất kỳ ai mở DevTools hoặc gọi API đều đọc được. Thông tin này giúp kẻ tấn công hiểu cấu trúc database và nhắm tấn công injection; OWASP API8:2023 xếp thông báo lỗi chứa stack trace là một dấu hiệu Security Misconfiguration, và RFC 9457, mục 5 khuyến nghị không để lộ chi tiết triển khai qua HTTP. Đề xuất hai bước: sửa nhanh ở cấu hình (trả body lỗi chung, log chi tiết phía server) có thể làm ngay; sửa gốc lỗi 500 xếp lịch sau. Mức độ: cao, cần đưa vào bản sửa sớm nhất.

</details>

6. Test Postman chạy trên máy bạn xanh, trên máy đồng nghiệp và trên CI thì đỏ, cùng một collection. Phân tích.

<details><summary>Đáp án gợi ý</summary>

Nghi ngờ đầu tiên là biến: máy bạn có biến global hoặc environment cùng tên với giá trị khác, và vì phạm vi hẹp nhất thắng (Postman Docs, trang Variables), request thực tế khác nhau giữa các máy. Các khả năng khác: environment được chọn khác nhau; dữ liệu test phụ thuộc trạng thái do bạn tạo tay trước đó; token trên máy bạn còn hạn. Cách điều tra: in giá trị biến đã resolve trong script hoặc xem request thực trong console, so sánh. Sửa: không dùng biến global cho test, collection tự tạo dữ liệu và lấy token trong pre-request, CI chạy với environment được chỉ định rõ.

</details>

## Nguồn

- curl, *curl manpage*, các mục `-i/--show-headers`, `-v`, `-X`, `-H`, `-d`, `--json`, `-s`, `-w`, `-f/--fail`, `--fail-with-body`, `-k`, `-D/--dump-header`: https://curl.se/docs/manpage.html
- Postman Docs, *Store and reuse values using variables*: https://learning.postman.com/docs/sending-requests/variables/variables/
- Postman Docs, *Write scripts to test API response data*: https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-scripts/
- RFC 9110, *HTTP Semantics*, mục 15, 15.5.5, 15.5.10: https://www.rfc-editor.org/rfc/rfc9110
- RFC 9111, *HTTP Caching*, mục 5.2.2.7: https://www.rfc-editor.org/rfc/rfc9111
- RFC 9457, *Problem Details for HTTP APIs*, mục 3, 5: https://www.rfc-editor.org/rfc/rfc9457
- RFC 6585, *Additional HTTP Status Codes*, mục 4: https://www.rfc-editor.org/rfc/rfc6585
- RFC 6750, *OAuth 2.0 Bearer Token Usage*, mục 5.3: https://www.rfc-editor.org/rfc/rfc6750
- OWASP API Security Top 10 2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- OWASP API8:2023 Security Misconfiguration: https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/
