# Bài 01: HTTP và REST dưới góc nhìn kiểm thử

Bài này đọc HTTP theo cách tester cần: method nào được phép retry, đâu là ranh giới giữa query và body, và vì sao "API REST" của dự án thường chỉ là JSON qua HTTP. Người đọc được giả định đã gọi API bằng Postman hoặc curl.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 20 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Cấu trúc request và response

Request gồm method, target URI, header và content (body) tùy chọn; response gồm status code, header và content tùy chọn (RFC 9110, mục 6 về message abstraction; mục 6.4 về content).

| Thành phần | Request | Response | Tester kiểm gì |
|---|---|---|---|
| Dòng đầu | Method + target URI | Status code | Method đúng ngữ nghĩa; status đúng kết quả |
| Header | `Content-Type`, `Accept`, `Authorization`... | `Content-Type`, `Location`, `ETag`, `Cache-Control`... | Header bắt buộc có mặt, giá trị khớp body |
| Content | JSON, form, file... | Representation hoặc thông báo lỗi | Schema, giá trị nghiệp vụ, không lộ dữ liệu thừa |

### Method: safe và idempotent

- **Safe**: client không yêu cầu và không mong đợi thay đổi trạng thái trên server. GET, HEAD, OPTIONS, TRACE là safe (RFC 9110, mục 9.2.1).
- **Idempotent**: gửi nhiều request giống hệt có cùng hiệu ứng dự định như gửi một lần. PUT, DELETE và mọi method safe là idempotent (RFC 9110, mục 9.2.2).
- PATCH không safe và không idempotent theo định nghĩa chuẩn, dù có thể được thiết kế để idempotent (RFC 5789, mục 2).

| Method | Ngữ nghĩa chuẩn | Safe | Idempotent | Nguồn |
|---|---|---|---|---|
| GET | Lấy representation hiện tại | Có | Có | RFC 9110, mục 9.3.1 |
| HEAD | Như GET nhưng response không có content | Có | Có | RFC 9110, mục 9.3.2 |
| POST | Resource xử lý content theo ngữ nghĩa riêng (tạo mới, gửi form, append...) | Không | Không | RFC 9110, mục 9.3.3 |
| PUT | Tạo hoặc thay thế toàn bộ trạng thái resource bằng content gửi lên | Không | Có | RFC 9110, mục 9.3.4 |
| DELETE | Gỡ liên kết giữa target resource và chức năng hiện tại | Không | Có | RFC 9110, mục 9.3.5 |
| PATCH | Áp một tập thay đổi một phần | Không | Không (mặc định) | RFC 5789, mục 2 |
| OPTIONS | Hỏi các tùy chọn giao tiếp của resource | Có | Có | RFC 9110, mục 9.3.7 |

Hai chi tiết chuẩn có hệ quả trực tiếp cho test:

- Thuộc tính safe và idempotent chỉ nói về điều client **yêu cầu**; server vẫn được ghi log hay lưu lịch sử cho mỗi request (RFC 9110, mục 9.2.1 và 9.2.2).
- Client không nên tự động retry method không idempotent trừ khi biết chắc request đó thực chất idempotent hoặc biết request gốc chưa được áp dụng; proxy không được tự động retry request không idempotent (RFC 9110, mục 9.2.2).
- Nếu tham số trong URI chọn một hành động không safe (ví dụ `page?do=delete`), chủ resource phải chặn hành động đó khi được gọi bằng method safe (RFC 9110, mục 9.2.1).

### Resource, URI, query và body

URI `http`/`https` gồm authority, path và query tùy chọn; path và query cùng xác định resource trong phạm vi server (RFC 9110, mục 4.2.1). OpenAPI phân biệt bốn vị trí tham số: `path`, `query`, `header`, `cookie` (OpenAPI 3.1.0, mục 4.8.12.1).

| Đặt dữ liệu ở | Dùng cho | Rủi ro kiểm thử |
|---|---|---|
| Path (`/orders/{id}`) | Định danh resource | Đổi ID sang của người khác (xem Bài 03, BOLA) |
| Query (`?status=paid&page=2`) | Lọc, sắp xếp, phân trang | Giá trị bị log ở proxy, server, lịch sử trình duyệt |
| Body | Dữ liệu tạo/cập nhật | Trường thừa bị nhận ngầm (mass assignment) |
| Header | Metadata, credential | Thiếu, sai định dạng, trùng lặp |

- URI được thiết kế để chia sẻ, không để giữ bí mật; server, proxy, user agent thường log URI, nên không đặt dữ liệu nhạy cảm vào URI (RFC 9110, mục 17.9).
- Content trong GET không có ngữ nghĩa được định nghĩa chung, và một số implementation có thể từ chối request đó (RFC 9110, mục 9.3.1).

Nhận định: "REST" trong đa số dự án nghĩa là "resource có URI, dùng HTTP method, trả JSON". Ràng buộc REST đầy đủ (ví dụ hypermedia) hiếm khi được áp dụng; tester nên kiểm theo hợp đồng thực tế (OpenAPI, tài liệu) chứ không theo định nghĩa học thuật của REST.

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API gateway
    participant S as Order service
    C->>G: POST /orders (Authorization, body JSON)
    G->>S: chuyển tiếp request
    S-->>G: 201 Created + Location: /orders/981
    G--xC: mất kết nối trước khi client nhận response
    Note over C: POST không idempotent:<br/>retry mù có thể tạo đơn thứ hai
```

## Góc nhìn thực chiến

### Ưu tiên khi thời gian ngắn

Nhận định: với API thay đổi trạng thái, rủi ro lớn nhất thường không nằm ở happy path mà ở hành vi khi gọi lặp, gọi đồng thời và gọi sai thứ tự. Khi chỉ có nửa ngày, thứ tự ưu tiên hợp lý:

1. Endpoint chạm tiền, tồn kho, quyền (POST tạo đơn, thanh toán, đổi vai trò).
2. Hành vi retry: gửi lại cùng POST khi timeout; gửi lại PUT/DELETE xem kết quả có thật sự giống lần đầu.
3. Method không được hỗ trợ trên resource (ví dụ DELETE lên collection), xem server trả 405 kèm header `Allow` như RFC 9110, mục 15.5.6 yêu cầu hay xử lý nhầm.
4. GET có tác dụng phụ không: chạy GET hai lần rồi so trạng thái dữ liệu.

### Sự cố minh họa (giả định)

Minh họa: app di động của một sàn thương mại điện tử dùng thư viện HTTP có chế độ tự retry khi mất mạng. Endpoint `POST /payments` không có cơ chế chống trùng. Khi mạng 4G chập chờn, một số khách bị trừ tiền hai lần. Test chức năng đều xanh vì môi trường test có mạng ổn định.

Bài học rút ra (nhận định):

- Test case "timeout giữa chừng rồi retry" cần có trong bộ test cho mọi POST tạo giao dịch; có thể giả lập bằng proxy làm chậm hoặc ngắt kết nối sau khi server đã nhận request.
- Khi trao đổi với dev, nói bằng ngôn ngữ chuẩn: "POST không idempotent theo RFC 9110, mục 9.2.2; client đang retry tự động nên server cần khóa idempotency hoặc client phải tắt retry cho endpoint này". Câu này chuyển cuộc tranh luận từ ý kiến sang hợp đồng.
- Khi trao đổi với PO, nói bằng tác động: số đơn trùng ước tính, chi phí hoàn tiền, khiếu nại.

### Tín hiệu bộ test API đang yếu (nhận định)

- Mọi test đều là một request đơn lẻ với dữ liệu "đẹp"; không có test gọi lặp hay gọi đồng thời.
- Test chỉ assert status 200, không kiểm trạng thái dữ liệu sau khi gọi (GET lại resource, đếm bản ghi).
- Không test nào dùng method sai hoặc đổi ID trong path.
- Dữ liệu nhạy cảm (token, số điện thoại) xuất hiện trong query string của request mẫu mà không ai đặt câu hỏi.

## Ví dụ thực tế

Bối cảnh giả định: API quản lý giỏ hàng của cửa hàng "Shop A".

| Request | Mong đợi theo chuẩn và hợp đồng | Câu hỏi tester đặt ra |
|---|---|---|
| `PUT /carts/55/items/9` body `{"qty": 3}` gửi 2 lần | Số lượng cuối cùng là 3, không phải 6 | Server có cộng dồn thay vì thay thế không |
| `POST /carts/55/items` body `{"sku": "X1", "qty": 1}` gửi 2 lần | Tùy hợp đồng: 2 dòng, hoặc 1 dòng qty 2, hoặc lỗi trùng | Hợp đồng ghi gì; nếu không ghi, đó là câu hỏi cho PO |
| `DELETE /carts/55/items/9` gửi 2 lần | Trạng thái cuối như nhau; response lần 2 có thể khác (thường 404) | Lần 2 có trả 500 không |
| `GET /carts/55?coupon=SALE50` | Không áp mã giảm giá vào giỏ | GET đang làm thay đổi dữ liệu |
| `GET /carts/55?token=eyJ...` | Không nên có thiết kế này | Token nằm trong URI, bị log (RFC 9110, mục 17.9) |

DELETE lần hai trả response khác lần đầu không vi phạm idempotent: chuẩn chỉ yêu cầu hiệu ứng dự định giống nhau, response có thể khác (RFC 9110, mục 9.2.2).

## Lỗi hay gặp / hiểu nhầm

- **"Idempotent nghĩa là response giống nhau."** Sai; chuẩn nói về hiệu ứng trên server, response có thể khác (RFC 9110, mục 9.2.2). Assert DELETE lần hai phải trả 204 là assert sai.
- **"PUT và PATCH dùng thay nhau được."** PUT thay toàn bộ trạng thái (RFC 9110, mục 9.3.4); PATCH áp thay đổi một phần và mặc định không idempotent (RFC 5789, mục 2). Nếu API dùng PUT nhưng chỉ cập nhật một phần, cần hỏi trường bị bỏ qua có bị xóa không.
- **"POST luôn dùng để tạo."** POST có nhiều mục đích (RFC 9110, mục 9.3.3); đọc hợp đồng thay vì suy ra từ method.
- **"Query string an toàn vì dùng HTTPS."** HTTPS bảo vệ đường truyền, nhưng URI vẫn bị log ở server, proxy và lưu trong lịch sử (RFC 9110, mục 17.9).
- **Chỉ kiểm response, không kiểm trạng thái.** Một PUT trả 200 nhưng không lưu vẫn là bug; cần GET lại để xác nhận.

## Câu hỏi tự kiểm

1. Bạn sẽ làm gì khi dev nói "app retry POST /orders khi timeout là bình thường, thư viện nào cũng vậy"?

<details><summary>Đáp án gợi ý</summary>

Không tranh luận bằng ý kiến mà dẫn chuẩn: RFC 9110, mục 9.2.2 nói client không nên tự động retry method không idempotent trừ khi biết request thực chất idempotent hoặc biết request gốc chưa được áp dụng. Sau đó chứng minh bằng test: giả lập server nhận request nhưng client mất response, đếm số đơn được tạo. Đề xuất hai hướng để team chọn: server hỗ trợ khóa idempotency, hoặc tắt retry tự động cho endpoint này. Với PO, quy ra tác động (đơn trùng, hoàn tiền). Ưu tiên test này cao vì chạm tiền.

</details>

2. Test tự động assert `DELETE /items/9` lần hai phải trả 204 và đang fail vì server trả 404. Phân tích: bug ở server hay ở test?

<details><summary>Đáp án gợi ý</summary>

Nhiều khả năng ở test. Idempotent chỉ yêu cầu hiệu ứng dự định giống nhau; response có thể khác (RFC 9110, mục 9.2.2). Trạng thái sau hai lần gọi đều là "item 9 không còn", nên đạt. Việc nên làm: sửa test để assert trạng thái (GET trả 404) và chấp nhận tập status hợp lệ mà hợp đồng ghi cho lần gọi thứ hai. Nếu hợp đồng không nói, ghi câu hỏi cho dev/PO thay vì tự chọn. Bug thật chỉ khi lần hai trả 5xx hoặc làm thay đổi dữ liệu khác.

</details>

3. Bạn phát hiện `GET /reports/export?send=true` gửi email báo cáo cho khách. Rủi ro là gì và bạn báo cáo thế nào?

<details><summary>Đáp án gợi ý</summary>

GET được định nghĩa là safe (RFC 9110, mục 9.2.1); crawler, prefetch, công cụ kiểm link có thể gọi GET tùy ý và gửi email hàng loạt. Chuẩn yêu cầu chủ resource phải chặn hành động không safe khi được gọi bằng method safe (cùng mục). Báo cáo: tái hiện bằng hai lần GET liên tiếp, ghi số email gửi đi, nêu kịch bản thực tế (công cụ preview link trong chat gọi URL). Severity cao nếu email chứa dữ liệu khách hàng. Đề xuất chuyển sang POST.

</details>

4. Sprint chỉ còn một ngày, API giỏ hàng có 12 endpoint mới. Bạn chọn test gì trước, bỏ gì, và nói với PO ra sao?

<details><summary>Đáp án gợi ý</summary>

Ưu tiên theo rủi ro (nhận định): endpoint thay đổi trạng thái liên quan giá, mã giảm giá, thanh toán; kiểm gọi lặp PUT/POST và đổi ID trong path (quyền). Kế đến happy path của mọi endpoint để chắc không hỏng hoàn toàn. Hoãn: kiểm chi tiết header cache, method không hỗ trợ, thông báo lỗi dạng chữ. Với PO, liệt kê rõ phần đã test, phần chưa test và rủi ro còn lại để PO quyết định release, không tự mình "cho qua".

</details>

5. API dùng `PUT /users/7` nhưng chỉ gửi `{"phone": "..."}` thì các trường khác vẫn giữ nguyên. Đây có phải bug không?

<details><summary>Đáp án gợi ý</summary>

Theo RFC 9110, mục 9.3.4, PUT nghĩa là tạo hoặc thay thế trạng thái resource bằng representation gửi lên; hành vi "chỉ cập nhật trường gửi lên" là ngữ nghĩa của PATCH. Đây là lệch chuẩn hơn là lỗi chức năng. Cách xử lý: kiểm hợp đồng (OpenAPI, tài liệu) ghi gì. Nếu hợp đồng mô tả cập nhật một phần thì ghi nhận là quyết định thiết kế và lưu ý rủi ro cho client khác (gateway, cache có thể giả định PUT idempotent và thay thế toàn bộ). Nếu hợp đồng nói thay thế toàn bộ thì đây là bug. Đồng thời thêm test: gửi body thiếu trường bắt buộc để xem server xử lý ra sao.

</details>

6. Một bộ test 300 case toàn xanh, nhưng production vẫn có bug đơn trùng và GET làm đổi dữ liệu. Phân tích nguyên nhân bộ test bỏ sót.

<details><summary>Đáp án gợi ý</summary>

Các nguyên nhân thường gặp (nhận định): test chỉ gửi một request mỗi case nên không bao giờ thấy hành vi khi gọi lặp; assert chỉ dựa vào status mà không kiểm trạng thái dữ liệu sau khi gọi; môi trường test có mạng ổn định nên không có timeout và retry; dữ liệu test được reset mỗi lần nên trạng thái tích lũy không lộ ra. Cách sửa: thêm nhóm test gọi lặp và gọi đồng thời cho endpoint thay đổi trạng thái, assert bằng GET lại hoặc truy vấn DB, và thêm một kịch bản giả lập timeout. Số lượng case không phải chỉ số chất lượng; độ phủ rủi ro mới là thước đo.

</details>

## Nguồn

- RFC 9110, *HTTP Semantics*, mục 4.2.1, 6, 6.4, 9.2.1, 9.2.2, 9.3.1 đến 9.3.7, 15.5.6, 17.9: https://www.rfc-editor.org/rfc/rfc9110
- RFC 5789, *PATCH Method for HTTP*, mục 2: https://www.rfc-editor.org/rfc/rfc5789
- OpenAPI Specification 3.1.0, mục 4.8.12.1 (Parameter Locations): https://spec.openapis.org/oas/v3.1.0
