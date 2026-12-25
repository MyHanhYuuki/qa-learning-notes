# Bài 02: Status code và header: assert gì, đến mức nào

Bài này đi qua các status code và header tester gặp hằng ngày, kèm ranh giới giữa "assert đúng chuẩn" và "assert quá chặt làm test giòn". Người đọc được giả định đã biết status code là gì.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 25 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Năm lớp status code

Chữ số đầu xác định lớp; client phải hiểu lớp của mọi status code và xử lý code lạ như `x00` của lớp đó, ví dụ 471 được xử lý như 400 (RFC 9110, mục 15).

| Lớp | Ý nghĩa theo RFC 9110, mục 15 | Hệ quả cho tester |
|---|---|---|
| 1xx | Đã nhận, đang tiếp tục xử lý | Hiếm khi assert trực tiếp |
| 2xx | Request được nhận, hiểu và chấp nhận thành công | Kiểm cả body và trạng thái dữ liệu, không chỉ code |
| 3xx | Cần thêm hành động để hoàn tất | Kiểm `Location`; client có tự follow không |
| 4xx | Request sai cú pháp hoặc không thể đáp ứng | Lỗi phía client; body phải giải thích được |
| 5xx | Server không đáp ứng được một request có vẻ hợp lệ | Gần như luôn là bug nếu input do tester điều khiển được |

### Các code gặp hằng ngày

| Code | Ý nghĩa cốt lõi | Điều chuẩn yêu cầu hoặc gợi ý, đáng assert | Nguồn |
|---|---|---|---|
| 200 OK | Thành công | Body là representation tương ứng method | RFC 9110, mục 15.3.1 |
| 201 Created | Đã tạo một hoặc nhiều resource | Resource chính được chỉ bởi `Location`, nếu không có thì là target URI | RFC 9110, mục 15.3.2 |
| 204 No Content | Thành công, không có content | Response 204 không được có content | RFC 9110, mục 15.3.5 |
| 301 Moved Permanently | Resource có URI mới cố định | Server nên gửi `Location`; user agent có thể đổi POST thành GET, dùng 308 nếu không muốn | RFC 9110, mục 15.4.2 |
| 304 Not Modified | Request có điều kiện, client đã có bản hợp lệ | Phải kèm các header như `ETag`, `Cache-Control` nếu 200 tương ứng có | RFC 9110, mục 15.4.5 |
| 400 Bad Request | Lỗi phía client (cú pháp sai, framing sai...) | | RFC 9110, mục 15.5.1 |
| 401 Unauthorized | Thiếu credential hợp lệ | Phải có `WWW-Authenticate` với ít nhất một challenge | RFC 9110, mục 15.5.2 |
| 403 Forbidden | Hiểu request nhưng từ chối | Server có thể trả 404 để giấu sự tồn tại của resource | RFC 9110, mục 15.5.4 |
| 404 Not Found | Không có representation hiện tại, hoặc không muốn tiết lộ có tồn tại | | RFC 9110, mục 15.5.5 |
| 409 Conflict | Xung đột với trạng thái hiện tại của resource | Server nên trả nội dung đủ để người dùng nhận ra nguồn xung đột | RFC 9110, mục 15.5.10 |
| 422 Unprocessable Content | Hiểu content type, cú pháp đúng, nhưng không xử lý được nội dung | | RFC 9110, mục 15.5.21 |
| 429 Too Many Requests | Gửi quá nhiều request trong một khoảng thời gian | Nên có chi tiết; có thể có `Retry-After`; không được lưu trong cache | RFC 6585, mục 4 |
| 500 Internal Server Error | Điều kiện bất ngờ trên server | | RFC 9110, mục 15.6.1 |
| 502 Bad Gateway | Gateway/proxy nhận response không hợp lệ từ server phía trong | | RFC 9110, mục 15.6.3 |
| 503 Service Unavailable | Tạm thời quá tải hoặc bảo trì | Có thể có `Retry-After` | RFC 9110, mục 15.6.4 |
| 504 Gateway Timeout | Gateway/proxy không nhận được response kịp thời từ server phía trong (upstream) | | RFC 9110, mục 15.6.5 |

Ranh giới hay gây tranh cãi:

- **400 và 422**: 400 dành cho request không xử lý được do lỗi phía client (RFC 9110, mục 15.5.1); 422 dành cho content đúng cú pháp nhưng sai ngữ nghĩa (RFC 9110, mục 15.5.21). Nhận định: nhiều API dùng 400 cho mọi lỗi validation; điều quan trọng là API nhất quán và hợp đồng ghi rõ.
- **401 và 403**: 401 là thiếu hoặc sai credential (mục 15.5.2); 403 là đã hiểu và từ chối, credential nếu có là không đủ (mục 15.5.4).
- **403 và 404**: chuẩn cho phép trả 404 thay cho 403 để giấu resource (mục 15.5.4). Khi test quyền, 404 cho resource của người khác có thể là hành vi đúng.
- Reason phrase ("OK", "Not Found") chỉ là gợi ý, có thể thay hoặc bỏ (RFC 9110, mục 15.1); không assert reason phrase.

### Header chính

| Header | Hướng | Chuẩn nói gì | Assert gì | Nguồn |
|---|---|---|---|---|
| `Content-Type` | Cả hai | Media type của representation; bên gửi có content nên gửi header này | Response JSON có `application/json` (hoặc `application/problem+json` cho lỗi); request sai type nhận 415 | RFC 9110, mục 8.3 và 15.5.16 |
| `Accept` | Request | Client nêu media type mong muốn | Gửi `Accept` không hỗ trợ: server trả 406 hoặc trả type mặc định | RFC 9110, mục 12.5.1 và 15.5.7 |
| `Authorization` | Request | Chứa credential của user agent; proxy không được sửa | Thiếu, sai scheme, hết hạn → 401 | RFC 9110, mục 11.6.2 |
| `Cache-Control` | Cả hai | Directive cho cache dọc chuỗi request/response | Dữ liệu riêng của người dùng: `private` hoặc `no-store` | RFC 9111, mục 5.2 |
| `ETag` | Response | Validator mờ (opaque) cho một representation | Đổi khi dữ liệu đổi; dùng với `If-Match` / `If-None-Match` | RFC 9110, mục 8.8.3 |
| `Location` | Response | Tham chiếu tới resource liên quan | Có trên 201; GET theo đó trả đúng resource | RFC 9110, mục 10.2.2 |

Ghi chú chuẩn cho các header trên:

- Tên header không phân biệt hoa thường (RFC 9110, mục 5.1). Test so sánh tên header phân biệt hoa thường là test sai.
- `no-store`: cache không được lưu bất kỳ phần nào của request hay response (RFC 9111, mục 5.2.2.5). `no-cache`: response không được dùng lại khi chưa xác thực lại với server (RFC 9111, mục 5.2.2.4). `private`: shared cache không được lưu (RFC 9111, mục 5.2.2.7).
- Shared cache không được dùng response của request có `Authorization` cho request khác, trừ khi response có directive cho phép như `public`, `s-maxage`, `must-revalidate` (RFC 9111, mục 3.5).
- `If-Match` so ETag theo phép so sánh mạnh, `If-None-Match` theo phép so sánh yếu (RFC 9110, mục 13.1.1 và 13.1.2). Điều kiện sai trả 412 (RFC 9110, mục 15.5.13).

```mermaid
flowchart TD
    A["Response nhận được"] --> B{"Lớp status đúng<br/>với kịch bản?"}
    B -- "Không" --> X["Fail: ghi status, body, request"]
    B -- "Có" --> C{"Code cụ thể khớp<br/>hợp đồng?"}
    C -- "Không" --> Y["Ghi lệch hợp đồng,<br/>hỏi dev/PO nếu hợp đồng mơ hồ"]
    C -- "Có" --> D["Header bắt buộc<br/>(Content-Type, Location, WWW-Authenticate...)"]
    D --> E["Body: schema + giá trị nghiệp vụ"]
    E --> F["Trạng thái dữ liệu sau khi gọi"]
```

## Góc nhìn thực chiến

### Assert đến mức nào (nhận định)

- **Luôn assert**: code chính xác (không chỉ "2xx"), `Content-Type`, schema body, trạng thái dữ liệu sau thao tác ghi.
- **Assert có chọn lọc**: `Location` trên 201, `WWW-Authenticate` trên 401, `Retry-After` trên 429/503, `Cache-Control` trên endpoint trả dữ liệu cá nhân.
- **Không assert**: reason phrase, thứ tự header, `Date`, `Server`, giá trị cụ thể của ETag (chỉ assert ETag đổi hoặc không đổi). Assert những thứ này tạo test giòn, fail mỗi lần nâng cấp gateway.

### Sự cố minh họa (giả định)

Minh họa 1: endpoint `GET /me/profile` trả `Cache-Control: public, max-age=300`. CDN lưu response của người dùng đầu tiên, người dùng thứ hai thấy hồ sơ người khác trong 5 phút. Test chức năng xanh vì test gọi thẳng server, bỏ qua CDN. Bài học: endpoint trả dữ liệu cá nhân cần test assert `Cache-Control` không chứa `public` và nên có `private` hoặc `no-store` (RFC 9111, mục 5.2.2.5 và 5.2.2.7); và ít nhất một smoke test chạy qua đúng đường mạng production (qua CDN).

Minh họa 2: dịch vụ thanh toán phía sau gateway không trả lời kịp, gateway trả 504. Đội vận hành thấy lỗi 5xx ở gateway, tưởng gateway hỏng nên điều tra sai chỗ 2 giờ. Bài học: khi báo bug, đọc status để khoanh vùng. 500 chỉ về chính service trả lời (điều kiện bất ngờ trên server, mục 15.6.1). 502 và 504 chỉ về phía upstream: 502 là gateway nhận được response không hợp lệ, ví dụ upstream đóng kết nối giữa chừng (mục 15.6.3); 504 là gateway không nhận được response kịp thời (mục 15.6.5). Thêm vào bug report service nào trả response, kèm request ID nếu hệ thống có.

### Trao đổi với dev và PO

- Với dev, tranh luận 400 hay 422 ít giá trị; đề xuất một quy ước và ghi vào OpenAPI. Nhận định: tester nên chặn sự **không nhất quán** (endpoint A trả 400, endpoint B trả 422 cho cùng loại lỗi) hơn là ép một lựa chọn.
- Với PO, 5xx trên input người dùng nhập được là rủi ro sản phẩm: người dùng thấy "lỗi hệ thống", app không thể hiển thị thông báo cụ thể. Quy về số màn hình bị ảnh hưởng.

### Tín hiệu bộ test yếu (nhận định)

- Assert dạng `status < 500` hoặc "2xx" cho mọi case.
- Không có case nào kỳ vọng 401, 403, 409, 429.
- Test negative chỉ kiểm code, không kiểm body lỗi có đúng định dạng và không lộ chi tiết nội bộ.
- Không kiểm header cache trên endpoint dữ liệu cá nhân.

## Ví dụ thực tế

Bối cảnh giả định: API sản phẩm của "Shop A", endpoint cập nhật giá có kiểm soát đồng thời bằng ETag.

| Bước | Request | Kỳ vọng | Căn cứ |
|---|---|---|---|
| 1 | `GET /products/42` | 200, có `ETag: "v7"` | RFC 9110, mục 8.8.3 |
| 2 | `GET /products/42` với `If-None-Match: "v7"` | 304, có `ETag`, không có body | RFC 9110, mục 13.1.2 và 15.4.5 |
| 3 | `PUT /products/42` với `If-Match: "v7"`, giá mới | 200 hoặc 204; ETag mới khác `"v7"` | RFC 9110, mục 9.3.4 và 13.1.1 |
| 4 | Người thứ hai `PUT` với `If-Match: "v7"` (bản cũ) | 412, giá không bị ghi đè | RFC 9110, mục 15.5.13 |
| 5 | `PUT` thiếu `If-Match` | Theo hợp đồng: chấp nhận, hoặc từ chối bằng 428 Precondition Required | RFC 6585, mục 3; chính sách là quyết định của team |
| 6 | `PUT` với `Content-Type: text/plain` | 415 | RFC 9110, mục 15.5.16 |

Bước 4 là test giá trị nhất của bảng: nó bắt lỗi "lost update", điều mà test một người dùng không bao giờ thấy.

## Lỗi hay gặp / hiểu nhầm

- **"200 với body `{"success": false}` là được."** Client, cache, giám sát đều dựa vào status code; lỗi trả 200 làm mọi dashboard tỷ lệ lỗi sai. Nhận định: đây là một trong những lệch thiết kế phổ biến nhất ở API nội bộ.
- **"401 là không có quyền."** 401 là thiếu hoặc sai credential; không đủ quyền là 403 (RFC 9110, mục 15.5.2 và 15.5.4).
- **"404 khi truy cập đơn của người khác là bug."** Chuẩn cho phép 404 để giấu resource (RFC 9110, mục 15.5.4); bug là khi trả 200 kèm dữ liệu.
- **"204 thì kiểm body rỗng là đủ."** Cần kiểm trạng thái sau thao tác; 204 không được có content (RFC 9110, mục 15.3.5), nhưng thao tác vẫn có thể không được lưu.
- **"`no-cache` nghĩa là không lưu cache."** Sai; `no-cache` cho phép lưu nhưng phải xác thực lại trước khi dùng, `no-store` mới là không lưu (RFC 9111, mục 5.2.2.4 và 5.2.2.5).

## Câu hỏi tự kiểm

1. Bạn sẽ làm gì khi API trả 500 cho request có `quantity: "abc"`, và dev nói "client không bao giờ gửi chuỗi đâu"?

<details><summary>Đáp án gợi ý</summary>

500 nghĩa là điều kiện bất ngờ trên server (RFC 9110, mục 15.6.1), trong khi đây là lỗi phía client nên đúng ra là 4xx (mục 15.5.1 hoặc 15.5.21). Lập luận với dev: client hiện tại không gửi, nhưng client khác, phiên bản cũ, hoặc kẻ tấn công thì có; 5xx còn làm sai số liệu giám sát và có thể kích hoạt cảnh báo trực đêm. Kiểm thêm body 500 có lộ stack trace không: nếu có, mức độ nghiêm trọng tăng. Nếu thời gian gấp, có thể chấp nhận để lại sprint sau với điều kiện body không lộ thông tin nội bộ; ghi rõ quyết định và người chấp nhận rủi ro.

</details>

2. Phân tích nguyên nhân: test `GET /me/orders` xanh ở staging, nhưng production có báo cáo người dùng thấy đơn của người khác.

<details><summary>Đáp án gợi ý</summary>

Hướng đầu tiên nên kiểm là cache: response có `Cache-Control: public` hoặc thiếu `private`/`no-store`, và production có CDN hoặc reverse proxy mà staging không có. RFC 9111, mục 3.5 nói shared cache không được dùng lại response của request có `Authorization` trừ khi có directive cho phép như `public`; nếu API dùng cookie thay vì `Authorization` thì bảo vệ mặc định này không áp dụng. Hướng thứ hai là lỗi phân quyền (Bài 03). Cách xác minh: gọi hai lần bằng hai tài khoản qua đúng đường production, so header `Age`, `Cache-Control`. Bổ sung test assert header cache cho mọi endpoint dữ liệu cá nhân.

</details>

3. Team tranh luận nên dùng 400 hay 422 cho lỗi validation và đã mất hai buổi họp. Với vai trò tester, bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Nêu nhanh chuẩn: 400 cho lỗi phía client nói chung, 422 cho content đúng cú pháp nhưng sai ngữ nghĩa (RFC 9110, mục 15.5.1 và 15.5.21); cả hai đều hợp lệ. Điều tester cần là nhất quán và kiểm được. Đề xuất (nhận định): JSON sai cú pháp → 400, JSON đúng cú pháp nhưng vi phạm rule → 422 (hoặc dùng 400 cho cả hai), ghi vào OpenAPI, body lỗi theo một định dạng chung. Sau đó viết test kiểm sự nhất quán trên mọi endpoint. Rủi ro thật nằm ở sự không nhất quán, không ở việc chọn con số nào.

</details>

4. Bạn được giao review bộ test API của team khác. Bạn nhìn vào đâu để đánh giá nhanh trong 30 phút?

<details><summary>Đáp án gợi ý</summary>

Gợi ý (nhận định): (1) Phân bố status kỳ vọng: nếu hầu hết là 200, bộ test thiếu negative và test quyền. (2) Có case nào kỳ vọng 401, 403, 404 cho resource người khác, 409, 412, 429 không. (3) Assert có kiểm body và trạng thái sau thao tác hay chỉ code. (4) Có assert giòn (reason phrase, header `Date`, ETag cụ thể) gây fail giả không. (5) Test lỗi có kiểm định dạng body lỗi và không lộ stack trace không. Kết quả nên viết thành danh sách rủi ro chưa được phủ, xếp theo mức độ, không phải danh sách lỗi code.

</details>

5. Endpoint tạo đơn trả 200 kèm body đơn mới, không có `Location`. Có nên báo bug không?

<details><summary>Đáp án gợi ý</summary>

Không phải lỗi chức năng; chuẩn nói 201 chỉ ra resource được tạo, resource chính được chỉ bởi `Location` hoặc target URI (RFC 9110, mục 15.3.2). Trả 200 không sai luật nhưng mất thông tin cho client và công cụ. Mức độ thấp. Cách xử lý hợp lý: ghi là improvement, xem hợp đồng OpenAPI ghi code nào; nếu OpenAPI ghi 201 mà server trả 200 thì đây là lệch hợp đồng cần sửa, vì client sinh từ OpenAPI có thể xử lý sai. Không chặn release vì việc này.

</details>

6. Load balancer trả 503 kèm `Retry-After: 120` trong giờ bảo trì, nhưng app di động hiện "Lỗi không xác định" và người dùng bấm thử lại liên tục. Bạn đề xuất test gì?

<details><summary>Đáp án gợi ý</summary>

503 là tạm thời và `Retry-After` báo thời gian nên chờ (RFC 9110, mục 15.6.4 và 10.2.3). Test cần nằm ở phía client: giả lập 503 có và không có `Retry-After` (mock server hoặc proxy), kiểm app hiển thị thông báo bảo trì, không retry dồn dập, tôn trọng thời gian chờ. Tương tự cho 429 (RFC 6585, mục 4). Phía server: kiểm 503 có body giải thích và đúng header. Đây là kiểu test hay bị bỏ vì chỉ xuất hiện khi hệ thống có sự cố; nên có trong regression của client.

</details>

7. Test so sánh `response.headers["Content-Type"]` và fail sau khi đổi gateway, dù response trông giống hệt. Phân tích.

<details><summary>Đáp án gợi ý</summary>

Hai nguyên nhân hay gặp: tên header không phân biệt hoa thường (RFC 9110, mục 5.1) nên gateway mới có thể gửi `content-type`; và giá trị có thêm tham số như `; charset=utf-8`. Test đang so sánh chuỗi tuyệt đối. Sửa: tra header không phân biệt hoa thường (đa số thư viện đã hỗ trợ), và so media type chính thay vì toàn bộ chuỗi. Đây là ví dụ assert giòn: fail không phản ánh lỗi sản phẩm, làm team mất niềm tin vào bộ test.

</details>

## Nguồn

- RFC 9110, *HTTP Semantics*, mục 5.1, 8.3, 8.8.3, 9.3.4, 10.2.2, 10.2.3, 11.6.2, 12.5.1, 13.1.1, 13.1.2, 15, 15.1, 15.3.1, 15.3.2, 15.3.5, 15.4.2, 15.4.5, 15.5.1, 15.5.2, 15.5.4, 15.5.5, 15.5.7, 15.5.10, 15.5.13, 15.5.16, 15.5.21, 15.6.1, 15.6.3, 15.6.4: https://www.rfc-editor.org/rfc/rfc9110
- RFC 9111, *HTTP Caching*, mục 3.5, 5.2, 5.2.2.4, 5.2.2.5, 5.2.2.7: https://www.rfc-editor.org/rfc/rfc9111
- RFC 6585, *Additional HTTP Status Codes*, mục 3 (428), mục 4 (429): https://www.rfc-editor.org/rfc/rfc6585
- RFC 9457, *Problem Details for HTTP APIs*, mục 3 (media type `application/problem+json`): https://www.rfc-editor.org/rfc/rfc9457
