# Bài 03: Xác thực và phân quyền trong kiểm thử API

Bài này tập trung vào chỗ API hay hỏng nhất về bảo mật: kiểm tra quyền trên từng object, token được "đọc" nhưng không được "xác minh", và scope bị bỏ qua. Người đọc được giả định đã gửi request kèm token bằng Postman.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Authentication và authorization

Authentication trả lời "bạn là ai", authorization trả lời "bạn được làm gì với cái này". Trong HTTP, 401 gắn với credential thiếu hoặc không hợp lệ, 403 gắn với việc đã hiểu nhưng từ chối (RFC 9110, mục 15.5.2 và 15.5.4).

### Các cơ chế credential thường gặp

| Cơ chế | Cách gửi | Điểm chuẩn cần biết | Test ý tưởng |
|---|---|---|---|
| Session cookie | `Cookie` do server đặt bằng `Set-Cookie` | `Secure`: chỉ gửi qua kênh an toàn (RFC 6265, mục 4.1.2.5); `HttpOnly`: script phía trình duyệt không đọc được (RFC 6265, mục 4.1.2.6) | Cookie có `Secure`, `HttpOnly`; session còn dùng được sau logout không |
| API key | Header, query hoặc cookie | OpenAPI mô tả bằng security scheme `apiKey` với `in` là `query`, `header` hoặc `cookie` (OpenAPI 3.1.0, mục 4.8.27) | Key trong query bị log (RFC 9110, mục 17.9); key bị thu hồi còn dùng được không |
| Bearer token (thường là JWT) | `Authorization: Bearer <token>` | Không nên đặt bearer token trong URL; nên cấp token sống ngắn và có giới hạn audience (RFC 6750, mục 5.3) | Token hết hạn, sai audience, sai chữ ký |

### JWT: decode không có nghĩa là verify

- JWT là chuỗi các phần URL-safe, ngăn bởi dấu chấm, mỗi phần mã hóa base64url (RFC 7519, mục 3). Với JWS Compact Serialization, ba phần là header, payload, signature (RFC 7515, mục 3.1 và 7.1).
- Base64url là mã hóa, không phải mã hóa bí mật: ai có token cũng decode được header và payload. JWT có thể chứa thông tin nhạy cảm, và chuẩn yêu cầu có biện pháp chống lộ cho đối tượng không mong muốn (RFC 7519, mục 12).
- Nội dung JWT không được dùng cho quyết định tin cậy nếu chưa được bảo vệ bằng mật mã và gắn với ngữ cảnh (RFC 7519, mục 11.1). Nói cách khác: decode được payload không chứng minh gì; chỉ khi chữ ký được kiểm với khóa và thuật toán được phép thì payload mới đáng tin.

| Phần | Chứa gì | Tester quan sát gì |
|---|---|---|
| Header | `alg`, `typ`, có thể `kid` | `alg` có phải giá trị server cho phép không |
| Payload (claims) | `iss`, `sub`, `aud`, `exp`, `nbf`, `iat`, `jti`, claim riêng (RFC 7519, mục 4.1) | Có dữ liệu nhạy cảm không; `exp` hợp lý không |
| Signature | Chữ ký hoặc MAC trên header và payload | Sửa payload mà giữ chữ ký cũ, server có từ chối không |

Claim cần test theo RFC 7519:

- `exp`: tại hoặc sau thời điểm này JWT không được chấp nhận (mục 4.1.4).
- `nbf`: trước thời điểm này JWT không được chấp nhận (mục 4.1.5).
- `aud`: nếu bên xử lý không nằm trong `aud` khi claim này có mặt, JWT phải bị từ chối (mục 4.1.3).

Lỗi đã biết của thư viện, theo RFC 8725 (JWT Best Current Practices), mục 2.1:

- Đổi `alg` thành `none` và một số thư viện chấp nhận token mà không kiểm chữ ký. RFC 7519, mục 6 định nghĩa Unsecured JWT với `alg: none` và chữ ký rỗng, nên server phải chủ động không chấp nhận nó.
- Đổi `RS256` thành `HS256`, thư viện dùng public key RSA làm khóa HMAC.

Biện pháp: thư viện phải cho phép chỉ định tập thuật toán được phép và không dùng thuật toán khác (RFC 8725, mục 3.1); không tin claim nhận được, ví dụ `kid` có thể là điểm injection, `jku`/`x5u` có thể dẫn tới SSRF (RFC 8725, mục 3.10).

### OAuth 2.0 ở mức vai trò

OAuth 2.0 là framework cho phép ứng dụng bên thứ ba có quyền truy cập giới hạn vào dịch vụ HTTP (RFC 6749, phần Abstract). Bốn vai trò (RFC 6749, mục 1.1):

| Vai trò | Ví dụ giả định |
|---|---|
| Resource owner | Người dùng có tài khoản ở "Shop A" |
| Client | App phân tích đơn hàng của bên thứ ba |
| Authorization server | Máy chủ đăng nhập của Shop A, cấp access token |
| Resource server | API đơn hàng của Shop A, nhận access token |

- Access token đại diện cho scope và thời hạn truy cập cụ thể; thường mờ (opaque) với client (RFC 6749, mục 1.4).
- Refresh token dùng để lấy access token mới khi token cũ hết hạn, với scope bằng hoặc hẹp hơn (RFC 6749, mục 1.5).
- Scope là danh sách chuỗi cách nhau bởi khoảng trắng; authorization server có thể cấp scope khác yêu cầu và khi đó phải trả tham số `scope` cho client biết (RFC 6749, mục 3.3).
- Với bearer token: token hết hạn, bị thu hồi, sai định dạng → `invalid_token`, nên trả 401; token thiếu quyền → `insufficient_scope`, nên trả 403 (RFC 6750, mục 3.1).

Nhận định: OAuth 2.0 tự nó là ủy quyền truy cập, không phải giao thức đăng nhập; việc "đăng nhập bằng tài khoản X" thường do lớp OpenID Connect xây trên OAuth đảm nhận. Bài này không đi sâu OpenID Connect.

### OWASP API Security Top 10 2023: các mục về quyền

| Mã | Tên | Hiểu ngắn |
|---|---|---|
| API1:2023 | Broken Object Level Authorization (BOLA) | Endpoint nhận ID object nhưng không kiểm người dùng có quyền trên object đó |
| API2:2023 | Broken Authentication | Cơ chế xác thực sai, cho phép chiếm danh tính |
| API3:2023 | Broken Object Property Level Authorization | Lộ hoặc cho sửa thuộc tính không được phép (gồm excessive data exposure và mass assignment trước đây) |
| API5:2023 | Broken Function Level Authorization (BFLA) | Người dùng gọi được chức năng không dành cho vai trò của mình |

Theo trang API1:2023, mọi endpoint nhận ID object và thao tác trên object đó cần kiểm quyền mức object; chỉ so sánh user ID trong JWT với ID trong tham số là không đủ. Cùng trang phân biệt: BOLA là truy cập đúng endpoint nhưng đổi ID sang object không được phép; vào được endpoint/chức năng không được phép là BFLA.

Nhận định: IDOR (Insecure Direct Object Reference) là tên cũ hơn, thường được dùng gần như đồng nghĩa với BOLA trong thực tế. Trang OWASP API Top 10 2023 dùng tên BOLA.

```mermaid
flowchart TD
    R["Request tới /orders/{id}"] --> A{"Có credential<br/>hợp lệ?"}
    A -- "Không / hết hạn / sai chữ ký" --> E401["401 + WWW-Authenticate"]
    A -- "Có" --> F{"Vai trò được gọi<br/>chức năng này?"}
    F -- "Không (BFLA nếu lọt)" --> E403["403"]
    F -- "Có" --> O{"Người dùng có quyền<br/>trên object id?"}
    O -- "Không (BOLA nếu lọt)" --> E404["403 hoặc 404"]
    O -- "Có" --> OK["200 + chỉ các thuộc tính được phép"]
```

## Góc nhìn thực chiến

### Ưu tiên khi thời gian ngắn (nhận định)

Test quyền có tỷ lệ "chi phí thấp, tác động cao" tốt nhất trong kiểm thử API. Khi chỉ có một buổi:

1. **Ma trận hai tài khoản cho BOLA**: tạo dữ liệu bằng tài khoản A, gọi mọi endpoint có ID bằng token của B (đọc, sửa, xóa). Đây là một vòng lặp đơn giản trong Postman hoặc code, phủ được API1:2023.
2. **Vai trò thấp gọi endpoint quản trị** (BFLA, API5:2023): lấy danh sách endpoint admin từ OpenAPI, gọi bằng token người dùng thường.
3. **Token xấu**: thiếu, hết hạn, sửa payload giữ chữ ký, `alg: none`, token của môi trường khác.
4. **Mass assignment**: gửi thêm trường `role`, `isAdmin`, `price`, `ownerId` vào body cập nhật.

Hoãn nếu cần: kiểm chi tiết `WWW-Authenticate`, định dạng lỗi auth, thời gian sống chính xác của refresh token.

### Sự cố minh họa (giả định)

Minh họa: API `GET /invoices/{id}` kiểm token hợp lệ nhưng không kiểm hóa đơn thuộc về ai. ID là số tăng dần. Một người dùng đổi ID trong app proxy và tải được hóa đơn của khách khác. Test tự động có 40 case cho endpoint này, tất cả dùng một tài khoản duy nhất, nên không case nào có thể phát hiện.

Phân tích (nhận định):

- Nguyên nhân gốc của bộ test: dữ liệu test chỉ có một chủ thể. Test quyền cần tối thiểu hai người dùng cùng vai trò và một người dùng khác vai trò.
- Đổi ID sang UUID làm khó đoán hơn nhưng không thay cho kiểm quyền; ID có thể lộ qua log, link chia sẻ, response khác.
- Cách nói với PO: "người dùng bất kỳ đã đăng nhập đọc được hóa đơn của toàn bộ khách hàng" kèm một ví dụ đã che dữ liệu. Không cần thuật ngữ BOLA trong câu đầu tiên.
- Cách nói với dev: chỉ ra request, token của ai, object của ai; đề xuất kiểm quyền ở tầng truy vấn dữ liệu và yêu cầu thêm test hai tài khoản vào CI.

### Tín hiệu bộ test yếu (nhận định)

- Toàn bộ test dùng một tài khoản, thường là admin "cho tiện".
- Token test được hard-code và không bao giờ hết hạn, nên không có case token hết hạn.
- Không có case nào kỳ vọng 403 hoặc 404 cho resource người khác.
- Test chỉ kiểm "có trường X" mà không kiểm "không có trường Y" (dữ liệu thừa như `passwordHash`, `internalNote`).

## Ví dụ thực tế

Bối cảnh giả định: API đơn hàng của "Shop A", vai trò `customer` và `staff`, token là JWT có claim `sub`, `role`, `exp`, scope `orders:read orders:write`.

| ID | Kịch bản | Request | Kỳ vọng | Căn cứ |
|---|---|---|---|---|
| AU-01 | Không gửi token | `GET /orders/1001` | 401, có `WWW-Authenticate` | RFC 9110, mục 15.5.2 |
| AU-02 | Token hết hạn 1 giây | Token có `exp` trong quá khứ | 401 (`invalid_token`) | RFC 7519, mục 4.1.4; RFC 6750, mục 3.1 |
| AU-03 | Sửa `role` trong payload thành `staff`, giữ chữ ký cũ | `GET /admin/orders` | 401 | RFC 7519, mục 11.1 |
| AU-04 | Header `alg: none`, chữ ký rỗng | Bất kỳ endpoint | 401 | RFC 8725, mục 2.1 và 3.1 |
| AU-05 | Token cấp cho dịch vụ khác (sai `aud`) | `GET /orders/1001` | 401 | RFC 7519, mục 4.1.3 |
| AZ-01 | Customer B đọc đơn của customer A | `GET /orders/1001` bằng token B | 403 hoặc 404, không lộ dữ liệu | OWASP API1:2023; RFC 9110, mục 15.5.4 |
| AZ-02 | Customer B hủy đơn của A | `POST /orders/1001/cancel` bằng token B | 403 hoặc 404; đơn không đổi trạng thái | OWASP API1:2023 |
| AZ-03 | Customer gọi chức năng staff | `GET /admin/orders` | 403 | OWASP API5:2023 |
| AZ-04 | Token chỉ có `orders:read` gọi thao tác ghi | `POST /orders` | 403 (`insufficient_scope`) | RFC 6750, mục 3.1 |
| AZ-05 | Gửi thêm `"status": "paid"` khi tạo đơn | `POST /orders` | Trường bị bỏ qua hoặc bị từ chối | OWASP API3:2023 |

Lưu ý AZ-02: phải kiểm trạng thái đơn sau request. Có API trả 403 nhưng thao tác đã thực hiện trước khi kiểm quyền.

## Lỗi hay gặp / hiểu nhầm

- **"Payload JWT mã hóa rồi nên an toàn."** Base64url chỉ là mã hóa ký tự; ai cũng decode được. Không đặt dữ liệu nhạy cảm vào JWT không mã hóa (RFC 7519, mục 12).
- **"Decode JWT ra đúng thông tin là token hợp lệ."** Tin cậy cần chữ ký được kiểm (RFC 7519, mục 11.1). Công cụ decode trên web không kiểm chữ ký với khóa của server.
- **"Đã có xác thực thì có phân quyền."** BOLA xảy ra chính ở request đã xác thực thành công (OWASP API1:2023).
- **"So `sub` trong token với ID trên URL là đủ."** OWASP API1:2023 nói cách này chỉ xử lý được một phần nhỏ trường hợp.
- **"ID là UUID nên không cần test BOLA."** UUID khó đoán nhưng có thể lộ; kiểm quyền vẫn bắt buộc (nhận định).
- **"Logout ở app là xong."** Với JWT không có cơ chế thu hồi, token vẫn dùng được tới `exp`. Nhận định: cần hỏi dev chính sách thu hồi và test token sau logout.

## Câu hỏi tự kiểm

1. Bạn sẽ làm gì khi chỉ có 2 giờ để kiểm bảo mật một API mới có 25 endpoint?

<details><summary>Đáp án gợi ý</summary>

Ưu tiên theo tỷ lệ tác động trên công sức (nhận định): (1) BOLA bằng hai tài khoản cùng vai trò trên mọi endpoint có ID, vì đây là API1:2023 và tự động hóa nhanh bằng một vòng lặp; (2) BFLA: token người dùng thường gọi endpoint quản trị (API5:2023); (3) token thiếu, hết hạn, sửa payload, `alg: none`. Bỏ qua tạm thời: chi tiết header, định dạng lỗi. Báo cáo rõ phần đã phủ và phần chưa phủ để PO và security quyết định có cần thêm thời gian không.

</details>

2. Dev nói "API an toàn vì ta kiểm token JWT ở gateway". Bạn phân tích rủi ro còn lại thế nào?

<details><summary>Đáp án gợi ý</summary>

Gateway kiểm token chỉ trả lời được "ai đang gọi" (authentication), và có thể cả vai trò. Gateway thường không biết object 1001 thuộc về ai, nên kiểm quyền mức object phải ở service (OWASP API1:2023). Rủi ro cụ thể: BOLA, mass assignment (API3:2023), service nội bộ gọi được trực tiếp bỏ qua gateway. Kiểm thêm: gateway có giới hạn thuật toán được phép không (RFC 8725, mục 3.1), có kiểm `aud`, `exp` không (RFC 7519, mục 4.1.3 và 4.1.4). Đề xuất test hai tài khoản và test gọi thẳng service nếu môi trường test cho phép.

</details>

3. Phân tích nguyên nhân: test AZ-01 (B đọc đơn của A) xanh ở CI nhưng pentest vẫn tìm ra BOLA ở cùng endpoint.

<details><summary>Đáp án gợi ý</summary>

Các khả năng: (1) test dùng hai token nhưng cả hai thuộc cùng một tài khoản do fixture sai; (2) test assert "không phải 200" nên 500 cũng xanh, trong khi pentester tìm được biến thể trả dữ liệu; (3) BOLA nằm ở method khác (PATCH, DELETE) hoặc ở endpoint con (`/orders/1001/items`); (4) ID truyền qua body hoặc query thay vì path, test chỉ đổi path; (5) endpoint export hoặc batch nhận danh sách ID. Sửa: assert cụ thể 403/404 và body không chứa dữ liệu của A; mở rộng ma trận theo mọi method và mọi vị trí ID; kiểm fixture tạo hai chủ thể thật.

</details>

4. API trả 200 khi gửi token có `alg: none`. Bạn viết bug report và trao đổi mức độ ưu tiên với PO thế nào?

<details><summary>Đáp án gợi ý</summary>

Bug report: request đầy đủ (che dữ liệu thật), token đã sửa, response 200, và trích RFC 8725, mục 2.1 mô tả đúng kiểu tấn công này; RFC 7519, mục 6 cho thấy `none` là Unsecured JWT. Tác động: bất kỳ ai tự tạo được token với vai trò bất kỳ, nghĩa là chiếm mọi tài khoản. Với PO: đây là mức chặn release, nói bằng tác động ("ai cũng đăng nhập được với tư cách admin mà không cần mật khẩu") chứ không bằng thuật ngữ. Đề xuất sửa: cấu hình danh sách thuật toán được phép (RFC 8725, mục 3.1). Sau khi sửa, thêm case vào regression.

</details>

5. Token có scope `orders:read` gọi `POST /orders` và server trả 401. Có phải bug không?

<details><summary>Đáp án gợi ý</summary>

Token hợp lệ nhưng thiếu quyền; RFC 6750, mục 3.1 gợi ý `insufficient_scope` với 403, còn 401 dành cho `invalid_token` (token hết hạn, bị thu hồi, sai định dạng). Trả 401 khiến client hiểu nhầm là token hỏng, có thể bắt người dùng đăng nhập lại liên tục mà vẫn không được. Mức độ: trung bình, ảnh hưởng UX và khó chẩn đoán, không phải lỗ hổng. Điều quan trọng hơn cần kiểm ngay: đơn có bị tạo không. Nếu có, đó là lỗi nghiêm trọng.

</details>

6. Response `GET /users/me` có trường `passwordHash` và `internalRiskScore`, nhưng app không hiển thị. Dev nói "UI không dùng thì không sao". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Response API là thứ ai cũng đọc được bằng công cụ dev của trình duyệt hoặc proxy; UI không hiển thị không làm dữ liệu biến mất. Đây là trường hợp của OWASP API3:2023 (Broken Object Property Level Authorization). `passwordHash` lộ ra cho phép tấn công dò mật khẩu offline. Đề xuất: response chỉ trả trường được phép theo vai trò, schema OpenAPI liệt kê rõ trường và đặt `additionalProperties: false` cho response để test hợp đồng bắt được trường thừa. Mức độ: cao với `passwordHash`.

</details>

7. Bạn sẽ làm gì khi team muốn dùng một token admin dùng chung, không hết hạn, cho toàn bộ test tự động "cho ổn định"?

<details><summary>Đáp án gợi ý</summary>

Hiểu lý do (test hay fail vì token hết hạn), nhưng chỉ ra cái giá: với admin, mọi test quyền đều xanh giả; không có case token hết hạn; token không hết hạn bị lộ qua log CI là rủi ro thật. Đề xuất (nhận định): fixture tự lấy token cho từng vai trò trước mỗi lần chạy; ít nhất hai tài khoản cùng vai trò để test BOLA; một token hết hạn được tạo có chủ đích cho case âm; token đặt trong secret store của CI. Đây là đổi chi phí cài đặt một lần lấy độ tin cậy của cả bộ test.

</details>

## Nguồn

- RFC 9110, *HTTP Semantics*, mục 15.5.2, 15.5.4, 17.9: https://www.rfc-editor.org/rfc/rfc9110
- RFC 6265, *HTTP State Management Mechanism*, mục 4.1.2.5, 4.1.2.6: https://www.rfc-editor.org/rfc/rfc6265
- RFC 7519, *JSON Web Token (JWT)*, mục 3, 4.1, 4.1.3, 4.1.4, 4.1.5, 6, 11.1, 12: https://www.rfc-editor.org/rfc/rfc7519
- RFC 7515, *JSON Web Signature (JWS)*, mục 3.1, 7.1: https://www.rfc-editor.org/rfc/rfc7515
- RFC 8725, *JSON Web Token Best Current Practices*, mục 2.1, 3.1, 3.10: https://www.rfc-editor.org/rfc/rfc8725
- RFC 6749, *The OAuth 2.0 Authorization Framework*, Abstract, mục 1.1, 1.4, 1.5, 3.3: https://www.rfc-editor.org/rfc/rfc6749
- RFC 6750, *OAuth 2.0 Bearer Token Usage*, mục 3.1, 5.3: https://www.rfc-editor.org/rfc/rfc6750
- OpenAPI Specification 3.1.0, mục 4.8.27 (Security Scheme Object): https://spec.openapis.org/oas/v3.1.0
- OWASP API Security Top 10 2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- OWASP API1:2023 Broken Object Level Authorization: https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/
- OWASP API3:2023 Broken Object Property Level Authorization: https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/
