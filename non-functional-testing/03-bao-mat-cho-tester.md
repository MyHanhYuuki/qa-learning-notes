# Bài 03: Bảo mật trong công việc của tester

Bài này trình bày cách một tester không chuyên bảo mật áp dụng OWASP Top 10 và OWASP API Security Top 10 vào công việc hằng ngày: kiểm phân quyền mức object (IDOR), xử lý input, session, cách lồng các kiểm tra này vào test chức năng, và vị trí của SAST, DAST so với việc của tester.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Phần chi tiết về authentication, authorization, JWT, OAuth và các mục quyền của API Top 10 (BOLA, BFLA, thuộc tính) đã có ở [api-testing Bài 03](../api-testing/03-xac-thuc-va-phan-quyen.md). Bài này không nhắc lại mà đặt chúng vào bức tranh chung.

**Phạm vi đạo đức và pháp lý.** Mọi kỹ thuật trong bài chỉ áp dụng trên hệ thống bạn được giao kiểm thử, trong môi trường được phép, theo phạm vi đã thống nhất. Thử tấn công hệ thống không thuộc phạm vi được phép có thể vi phạm pháp luật, kể cả khi mục đích là "kiểm tra giúp".

## Khái niệm chính

### Bảo mật là đặc tính chất lượng

ISTQB CTFL v4.0.1, mục 2.2.2: non-functional testing kiểm "hệ thống hoạt động tốt đến mức nào"; security là một trong các đặc tính chất lượng phi chức năng theo phân loại ISO/IEC 25010. Cùng mục ghi rằng nhiều test phi chức năng được dẫn xuất từ test chức năng: dùng cùng test chức năng nhưng kiểm thêm một ràng buộc phi chức năng. Đây là cơ sở để lồng kiểm tra bảo mật vào test chức năng thay vì để dành cho một giai đoạn riêng.

### OWASP Top 10:2025

Theo trang OWASP, Top 10:2025 là lần cập nhật thứ 8, có hai hạng mục mới và một hạng mục được gộp. Cột "Tester làm được gì" là nhận định.

| Mã | Tên | Tester làm được gì trong test chức năng |
|---|---|---|
| A01:2025 | Broken Access Control | Đổi ID object sang của người khác (IDOR); gọi chức năng của vai trò cao hơn; truy cập URL quản trị khi chưa đăng nhập. SSRF được gộp vào hạng mục này từ 2025 |
| A02:2025 | Security Misconfiguration | Kiểm trang lỗi có lộ stack trace, phiên bản; endpoint debug, tài khoản mặc định trên môi trường giống production |
| A03:2025 | Software Supply Chain Failures | Không phải việc test thủ công; hỏi đội có quét dependency trong pipeline không. Mở rộng từ A06:2021 Vulnerable and Outdated Components |
| A04:2025 | Cryptographic Failures | Dữ liệu nhạy cảm có đi qua HTTP thường, nằm trong URL, log, response không cần thiết không |
| A05:2025 | Injection | Đưa ký tự đặc biệt vào input, kiểm hệ thống xử lý an toàn; gồm cả SQL injection và Cross-site Scripting |
| A06:2025 | Insecure Design | Review yêu cầu: giới hạn số lần thử, luồng nghiệp vụ bị lạm dụng (dùng voucher nhiều lần, đặt hàng âm) |
| A07:2025 | Authentication Failures | Khóa sau nhiều lần sai, thông báo lỗi đăng nhập có tiết lộ tài khoản tồn tại không, đặt lại mật khẩu |
| A08:2025 | Software or Data Integrity Failures | Code hoặc dữ liệu không đáng tin được coi là hợp lệ: thư viện từ nguồn không tin cậy, pipeline không kiểm chữ ký artifact, tính năng tự cập nhật không kiểm toàn vẹn. Tester hỏi về quy trình build và cập nhật; ở mức test, kiểm luồng cập nhật app có từ chối gói bị sửa không |
| A09:2025 | Security Logging and Alerting Failures | Sự kiện quan trọng (đăng nhập sai, đổi quyền) có được ghi log không; log có chứa mật khẩu, token không |
| A10:2025 | Mishandling of Exceptional Conditions | Hạng mục mới năm 2025: chương trình không ngăn, không phát hiện, hoặc phản ứng kém với tình huống bất thường. Tester thử input sai định dạng, timeout, lỗi phụ thuộc, thao tác lặp: hệ thống có "fail an toàn" không (không mở quyền, không lộ thông tin, không rơi vào trạng thái nửa vời) |

Theo trang A05:2025, Cross-site Scripting có số CVE nhiều (hơn 30 nghìn) nhưng mức tác động thấp hơn, còn SQL injection ít hơn (hơn 14 nghìn) nhưng tác động cao.

### OWASP API Security Top 10:2023

| Mã | Tên | Ghi chú cho tester |
|---|---|---|
| API1:2023 | Broken Object Level Authorization | Tương đương IDOR ở API; xem [api-testing Bài 03](../api-testing/03-xac-thuc-va-phan-quyen.md) |
| API2:2023 | Broken Authentication | Token hết hạn, token sai chữ ký vẫn được chấp nhận |
| API3:2023 | Broken Object Property Level Authorization | Response trả thừa thuộc tính; request gửi thêm thuộc tính `role`, `price` được chấp nhận (mass assignment) |
| API4:2023 | Unrestricted Resource Consumption | Không giới hạn kích thước trang, kích thước file, số request |
| API5:2023 | Broken Function Level Authorization | Người dùng thường gọi được endpoint quản trị |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | Luồng nghiệp vụ bị tự động hóa lạm dụng: mua hết hàng khuyến mãi, tạo hàng loạt tài khoản |
| API7:2023 | Server Side Request Forgery | API nhận URL từ người dùng rồi server tự gọi tới URL đó |
| API8:2023 | Security Misconfiguration | CORS quá rộng, thiếu header bảo mật, lộ lỗi chi tiết |
| API9:2023 | Improper Inventory Management | Phiên bản API cũ (`/v1`) vẫn chạy, không được bảo vệ như bản mới |
| API10:2023 | Unsafe Consumption of APIs | Hệ thống tin dữ liệu từ API bên thứ ba mà không kiểm |

### Ba vùng tester kiểm hiệu quả nhất

| Vùng | Kiểm tra cốt lõi | Cơ sở |
|---|---|---|
| Phân quyền mức object (IDOR, BOLA) | Đăng nhập người A, dùng ID object của người B: đọc, sửa, xóa | Trang A01:2025 nêu ví dụ "xem hoặc sửa tài khoản của người khác bằng cách cung cấp định danh của nó (insecure direct object references)" |
| Xử lý input | Ký tự đặc biệt, độ dài, kiểu sai, giá trị biên được xử lý an toàn, không gây lỗi 500, không thực thi | OWASP Input Validation Cheat Sheet: validation tách biệt với các phòng vệ khác; SQL dùng parameterized query, XSS dùng output encoding theo ngữ cảnh |
| Session | Session ID đổi sau đăng nhập và khi đổi quyền; đăng xuất vô hiệu session ở server; có idle timeout và absolute timeout; cookie có `Secure`, `HttpOnly`, `SameSite` phù hợp | OWASP Session Management Cheat Sheet |

Kiểm phân quyền mức object chỉ cần hai tài khoản và một công cụ gửi request:

```mermaid
sequenceDiagram
    participant A as Tester (đăng nhập người A)
    participant API as API
    A->>API: GET /orders/{id của A} + token A
    API-->>A: 200, dữ liệu của A
    A->>API: GET /orders/{id của B} + token A
    alt Phân quyền đúng
        API-->>A: 403 hoặc 404
    else Lỗi IDOR / BOLA
        API-->>A: 200, lộ dữ liệu của B
    end
    Note over A,API: Lặp lại với sửa, xóa (PUT, DELETE)
```

Session Management Cheat Sheet ghi: session ID phải được làm mới sau bất kỳ thay đổi mức quyền nào trong session; idle timeout thường 2–5 phút cho ứng dụng giá trị cao và 15–30 phút cho ứng dụng rủi ro thấp; cả hai loại timeout phụ thuộc mức độ quan trọng của ứng dụng và dữ liệu.

### SAST, DAST và việc của tester

| Loại | Là gì (theo OWASP) | Chạy ở đâu | Bắt tốt | Không bắt được |
|---|---|---|---|---|
| SAST | Công cụ phân tích mã nguồn hoặc mã đã biên dịch để tìm lỗi bảo mật | Pipeline CI, mỗi lần commit hoặc pull request | Mẫu code nguy hiểm, câu SQL nối chuỗi | Lỗi logic phân quyền, lỗi nghiệp vụ |
| DAST | Công cụ quét ứng dụng đang chạy từ bên ngoài | Môi trường test sau khi deploy | Cấu hình sai, header thiếu, một số injection | IDOR cần hiểu dữ liệu của hai người dùng; luồng nghiệp vụ nhiều bước |
| Quét dependency (SCA) | Đối chiếu thư viện đang dùng với lỗ hổng đã công bố | Pipeline CI | A03:2025 | Lỗi trong code của chính đội |
| Tester (test chức năng có tư duy bảo mật) | Kiểm hành vi theo vai trò, dữ liệu, luồng | Mỗi story | IDOR, BFLA, lạm dụng nghiệp vụ, session | Lỗ hổng đòi hỏi kỹ thuật khai thác chuyên sâu |
| Pentest | Chuyên gia thử khai thác có chủ đích | Trước release lớn hoặc theo kỳ | Chuỗi lỗ hổng phức tạp | Không thay được kiểm tra liên tục mỗi sprint |

Cột "Chạy ở đâu", "Bắt tốt", "Không bắt được" là nhận định. Điểm chính: công cụ tự động mạnh ở mẫu kỹ thuật; lỗi phân quyền và lỗi nghiệp vụ cần người hiểu dữ liệu và vai trò, và đó là thế mạnh tự nhiên của tester.

Vị trí của từng lớp kiểm tra trên đường đi của một thay đổi, theo cột "Chạy ở đâu" của bảng trên:

```mermaid
flowchart LR
    S["Story<br/>tester: vai trò, dữ liệu, luồng"] --> C["Pipeline CI (commit, PR)<br/>SAST, quét dependency"]
    C --> T["Môi trường test<br/>DAST"]
    T --> R["Trước release lớn<br/>hoặc theo kỳ: pentest"]
```

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Không cần trở thành pentester để bắt lỗi bảo mật quan trọng

Phần lớn lỗi bảo mật tester bắt được trong dự án là lỗi phân quyền và lỗi nghiệp vụ, không phải lỗi kỹ thuật khai thác phức tạp. Chúng chỉ cần hai tài khoản test, một công cụ gửi request và thói quen hỏi "người khác có làm được việc này không". Đầu tư hiệu quả nhất: chuẩn bị sẵn bộ tài khoản theo vai trò và dữ liệu thuộc từng tài khoản.

### 2. Lồng vào test chức năng, không lập giai đoạn riêng

**Tình huống minh họa.** Một đội để "test bảo mật" thành một tuần riêng trước release, giao cho một người. Tuần đó luôn bị cắt khi lịch trễ. Đội đổi cách làm: mỗi story có endpoint mới thì acceptance criteria có thêm ba dòng mặc định (người chưa đăng nhập, người dùng khác, vai trò thấp hơn). Số lỗi phân quyền lọt lên staging giảm rõ trong hai quý, và không cần thêm người.

Ba câu hỏi mặc định cho mọi story (thêm vào checklist review story, xem [agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md)):
- Ai **không** được làm việc này, và hệ thống chặn thế nào?
- Input nào đến từ người dùng, và giới hạn của nó là gì?
- Nếu bước này lỗi giữa chừng, hệ thống ở trạng thái nào (A10:2025)?

### 3. Mức nghiêm trọng của lỗi bảo mật

Tester thường đánh giá thấp lỗi bảo mật vì "phải biết ID mới khai thác được". ID tuần tự (`/orders/1001`, `/orders/1002`) đoán được trong vài giây; ID dạng UUID khó đoán hơn nhưng vẫn có thể lộ qua URL chia sẻ, log, email. Lỗi IDOR trên dữ liệu cá nhân hoặc tài chính nên được xếp mức cao bất kể ID khó đoán hay không, vì phòng vệ đúng là kiểm quyền ở server, không phải giấu ID.

### 4. Báo cáo lỗi bảo mật

Lỗi bảo mật không đưa vào kênh chat chung hay tracker công khai. Ghi bước tái hiện bằng dữ liệu test, không dán token thật, không dán dữ liệu cá nhân. Báo theo kênh mà đội đã thống nhất (tracker có giới hạn người xem, hoặc báo trực tiếp trưởng nhóm kỹ thuật).

### 5. Nói chuyện với đội về công cụ

Tester không cần tự vận hành SAST hay DAST, nhưng nên biết pipeline có chúng không và kết quả đi đâu. Một câu hỏi hữu ích ở buổi planning: "cảnh báo SAST mức cao có chặn merge không, hay chỉ ghi log?". Nếu chỉ ghi log mà không ai đọc, công cụ chỉ tạo cảm giác an toàn. Xem thêm quality gate ở [CI/CD cho QA](../test-data-and-ci-cd/03-ci-cd-cho-qa.md).

## Ví dụ

### Ví dụ 1: Bổ sung kiểm tra bảo mật vào test chức năng

Story: "Là khách hàng, tôi xem chi tiết đơn hàng của mình tại `GET /api/orders/{id}` và có thể hủy đơn chưa giao bằng `POST /api/orders/{id}/cancel`."

Dữ liệu test cần có: khách A với đơn 1001 (chưa giao), khách B với đơn 2001, nhân viên CSKH, quản trị viên.

| ID | Loại | Điều kiện | Mong đợi | Hạng mục OWASP |
|---|---|---|---|---|
| ORD-01 | Chức năng | A xem đơn 1001 | 200, đủ thông tin theo đặc tả | |
| ORD-02 | Chức năng | A hủy đơn 1001 chưa giao | 200, trạng thái CANCELLED | |
| ORD-03 | Bảo mật | Chưa đăng nhập, xem đơn 1001 | 401 | A07:2025, API2:2023 |
| ORD-04 | Bảo mật | A xem đơn 2001 của B | 403 hoặc 404, không lộ dữ liệu của B | A01:2025, API1:2023 |
| ORD-05 | Bảo mật | A hủy đơn 2001 của B | 403 hoặc 404; đơn 2001 không đổi trạng thái (kiểm DB) | A01:2025, API1:2023 |
| ORD-06 | Bảo mật | Response của ORD-01 | Không chứa thuộc tính nội bộ (giá vốn, ghi chú nội bộ, thông tin thẻ đầy đủ) | API3:2023 |
| ORD-07 | Bảo mật | A gửi kèm `"status": "DELIVERED"` hoặc `"total_amount": 1` trong body hủy đơn | Server bỏ qua hoặc từ chối thuộc tính không cho phép | API3:2023 |
| ORD-08 | Bảo mật | `id` là `abc`, `-1`, `1001 OR 1=1`, chuỗi 10.000 ký tự | 400 hoặc 404; không có 500, không lộ stack trace | A05:2025, A10:2025 |
| ORD-09 | Bảo mật | A hủy đơn 1001 hai lần liên tiếp | Lần hai trả lỗi nghiệp vụ; không hoàn tiền hai lần | A06:2025 |
| ORD-10 | Bảo mật | Nhân viên CSKH hủy đơn 1001 | Theo đặc tả quyền; nếu được phép, có log ai hủy | A01:2025, A09:2025 |

Mười case, trong đó tám case bảo mật, mỗi case vài phút nếu dữ liệu đã chuẩn bị. ORD-05 phải kiểm trạng thái trong DB, không chỉ status code: có hệ thống trả 403 nhưng thao tác đã thực hiện xong. Truy vấn kiểm trạng thái xem [sql-for-testers](../sql-for-testers/README.md).

### Ví dụ 2: Checklist session cho tính năng đăng nhập

| # | Kiểm tra | Cách kiểm | Mong đợi |
|---|---|---|---|
| 1 | Session ID đổi sau đăng nhập | So cookie session trước và sau đăng nhập (DevTools) | Khác nhau |
| 2 | Session ID đổi khi nâng quyền | Người dùng chuyển sang chế độ quản trị hoặc xác thực lại để làm thao tác nhạy cảm | Khác nhau |
| 3 | Đăng xuất vô hiệu session ở server | Lưu cookie, đăng xuất, gửi lại request với cookie cũ | 401 hoặc chuyển về đăng nhập |
| 4 | Idle timeout | Để yên quá thời gian quy định, thao tác lại | Phải đăng nhập lại; thời gian khớp yêu cầu |
| 5 | Absolute timeout | Thao tác liên tục quá thời gian tối đa của session | Phải đăng nhập lại |
| 6 | Thuộc tính cookie | Xem cookie trong DevTools | Có `Secure`, `HttpOnly`; `SameSite` theo thiết kế |
| 7 | Token không nằm trong URL | Quan sát URL, lịch sử trình duyệt, log | Không có token, session ID |
| 8 | Đổi mật khẩu | Đổi mật khẩu ở thiết bị 1, thao tác ở thiết bị 2 | Theo yêu cầu (thường là buộc đăng nhập lại) |

Khi yêu cầu không ghi thời gian timeout, đó là phát hiện cần hỏi PO, kèm gợi ý mức từ Session Management Cheat Sheet theo mức rủi ro của ứng dụng.

### Ví dụ 3: Bộ input cho trường văn bản

Trường "Ghi chú giao hàng", tối đa 200 ký tự, hiển thị lại trên trang quản trị đơn.

| Nhóm | Giá trị thử | Mong đợi |
|---|---|---|
| Biên độ dài | 200 ký tự, 201 ký tự | Nhận 200; từ chối hoặc chặn 201 ở cả client và server |
| Unicode | Tiếng Việt có dấu, emoji, chữ viết phải sang trái | Lưu và hiển thị đúng |
| Ký tự HTML | `<b>test</b>`, `<script>alert(1)</script>` | Hiển thị nguyên văn dạng chữ ở trang quản trị; không thực thi |
| Ký tự SQL | `' OR '1'='1`, `"; --` | Lưu nguyên văn; không lỗi 500 |
| Ký tự điều khiển | Xuống dòng, tab, ký tự NUL | Xử lý theo đặc tả; không vỡ giao diện |
| Rỗng và khoảng trắng | Chuỗi rỗng, chỉ có khoảng trắng | Theo đặc tả trường bắt buộc hay không |

Điểm quan trọng là **nơi dữ liệu hiển thị lại**: input nhập ở app khách hàng nhưng hiển thị trên trang quản trị nội bộ là đường đi XSS hay bị bỏ sót, vì tester của hai màn hình thường khác nhau. Các giá trị trên chỉ là phép thử hành vi xử lý input trong môi trường test; chúng không thay cho DAST hay pentest.

## Lỗi hay gặp

- Chỉ kiểm status code khi thử truy cập trái phép, không kiểm dữ liệu có bị đổi thật không.
- Chỉ kiểm chặn ở giao diện (nút bị ẩn) mà không gọi thẳng API.
- Dùng một tài khoản test cho mọi case, nên không thể kiểm IDOR.
- Coi lỗi IDOR với ID khó đoán là mức thấp.
- Dán token, cookie, dữ liệu cá nhân vào bug report hoặc kênh chat.
- Nghĩ "đã có DAST trong pipeline" là đủ; DAST không hiểu ai sở hữu dữ liệu nào.
- Để kiểm bảo mật thành giai đoạn riêng cuối dự án, rồi bị cắt khi lịch trễ.
- Thử kỹ thuật tấn công trên hệ thống hoặc môi trường không được phép.

## Câu hỏi tự kiểm

1. Bạn phát hiện khách A xem được hóa đơn của khách B bằng cách dán ID hóa đơn của B (lấy từ link B chia sẻ) vào URL. Developer nói "ID là UUID, không ai đoán được, để mức thấp". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là A01:2025 và API1:2023. Lập luận:
- UUID giảm khả năng đoán nhưng không phải cơ chế kiểm quyền; ID có thể lộ qua link chia sẻ, email, log, ảnh chụp màn hình gửi CSKH.
- Tác động là lộ dữ liệu cá nhân và tài chính của khách khác: mức tác động cao.
- Cách sửa đúng là kiểm quyền sở hữu ở server, công sức thường nhỏ.

Đề xuất: giữ mức cao, hoặc đưa ra triage với người có quyền quyết định (trưởng nhóm kỹ thuật, người phụ trách bảo mật) thay vì tự hai bên thương lượng. Đồng thời kiểm các endpoint cùng kiểu (tải PDF hóa đơn, gửi lại email hóa đơn) vì lỗi thường lặp lại theo mẫu.

</details>

2. Sprint chỉ còn hai ngày, bạn có 6 endpoint mới cần test. Bạn ưu tiên kiểm tra bảo mật nào và bỏ gì?

<details><summary>Đáp án gợi ý</summary>

Ưu tiên theo khả năng xảy ra và tác động:
1. Endpoint ghi dữ liệu (sửa, xóa, hủy, thanh toán): kiểm chưa đăng nhập, người dùng khác (IDOR), vai trò thấp hơn. Kiểm cả DB.
2. Endpoint đọc dữ liệu cá nhân: IDOR, thuộc tính thừa trong response.
3. Input có hiển thị lại ở màn hình khác: thử ký tự HTML.

Để lại hoặc chuyển cho công cụ: quét header, cấu hình (DAST), dependency (SCA). Ghi rõ trong báo cáo phần nào chưa kiểm, để người quyết định release biết rủi ro còn lại. Đánh đổi: kiểm sâu ba vùng thay vì kiểm mỏng mọi thứ, vì lỗi phân quyền là loại công cụ không bắt được.

</details>

3. Pipeline có công cụ DAST chạy mỗi đêm và báo "0 lỗi mức cao" suốt ba tháng. PM đề xuất bỏ các case bảo mật trong test chức năng để tiết kiệm thời gian. Phân tích và đề xuất của bạn?

<details><summary>Đáp án gợi ý</summary>

DAST quét từ bên ngoài, mạnh ở cấu hình và mẫu injection, nhưng không biết dữ liệu nào thuộc người dùng nào nên gần như không bắt được IDOR, BFLA hay lạm dụng luồng nghiệp vụ. "0 lỗi" của DAST nói về phạm vi DAST nhìn thấy, không phải về phân quyền. Cũng cần hỏi: DAST có quét khi đã đăng nhập không, có quét đủ endpoint mới không.

Đề xuất: giữ các case phân quyền và nghiệp vụ (vài phút mỗi story khi dữ liệu sẵn), bỏ các case trùng với DAST (header, cấu hình). Có thể tự động hóa case IDOR thành test API chạy trong pipeline để giảm công thủ công.

</details>

4. Trong test luồng voucher, bạn thấy có thể áp một mã giảm giá "mỗi khách một lần" nhiều lần bằng cách gửi song song 5 request. Bạn xếp vào loại lỗi gì, và báo cáo thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là lỗi nghiệp vụ có tính bảo mật: A06:2025 Insecure Design, API6:2023 Unrestricted Access to Sensitive Business Flows; nguyên nhân kỹ thuật thường là race condition. Tác động: mất tiền trực tiếp khi bị khai thác hàng loạt.

Báo cáo: bước tái hiện (công cụ, số request song song, thời gian), bằng chứng từ DB (số lần áp mã), ước tính tác động. Báo qua kênh hạn chế người xem. Đề xuất kiểm thêm các luồng tương tự (điểm thưởng, hoàn tiền). Chỉ thử trên môi trường test; không thử trên production.

</details>

5. Yêu cầu tính năng đăng nhập không ghi gì về session timeout. PO nói "để mặc định của framework". Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

"Mặc định của framework" là một giá trị cụ thể; cần biết giá trị đó là bao nhiêu và có phù hợp mức rủi ro không. Các bước:
- Hỏi developer giá trị thật của idle timeout và absolute timeout, kiểm bằng test.
- Đưa PO tham chiếu từ OWASP Session Management Cheat Sheet: 2–5 phút cho ứng dụng giá trị cao, 15–30 phút cho ứng dụng rủi ro thấp, kèm đánh đổi trải nghiệm người dùng.
- Ghi quyết định vào yêu cầu để có kết quả mong đợi rõ ràng.

Đánh đổi: timeout ngắn an toàn hơn nhưng làm người dùng khó chịu; đây là quyết định sản phẩm, tester cung cấp thông tin để PO quyết định có căn cứ.

</details>

6. Bạn thấy trang lỗi 500 trên staging hiển thị stack trace có tên bảng và phiên bản framework. Developer nói "staging thôi, production tắt rồi". Bạn kiểm chứng thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là A02:2025 Security Misconfiguration nếu xảy ra trên production. Không tin bằng lời: kiểm cấu hình khác nhau giữa staging và production nằm ở đâu (biến môi trường, file cấu hình trong repo), có được review khi đổi không. Nếu có môi trường pre-production cấu hình giống production, kiểm trên đó.

Đồng thời ghi nhận nguyên nhân gốc: lỗi 500 xảy ra từ input nào. Theo A10:2025, hệ thống nên xử lý input sai mà không rơi vào lỗi 500. Có thể đó là bug riêng cần báo.

</details>

7. (Ôn khái niệm) Giải thích vì sao ISTQB xếp security vào non-functional testing nhưng bài này khuyên lồng kiểm tra bảo mật vào test chức năng.

<details><summary>Đáp án gợi ý</summary>

Mục 2.2.2 của syllabus xếp security là đặc tính chất lượng phi chức năng theo ISO/IEC 25010, nhưng cùng mục cũng ghi nhiều test phi chức năng được dẫn xuất từ test chức năng: dùng cùng thao tác, kiểm thêm ràng buộc phi chức năng. Kiểm IDOR chính là test chức năng "xem đơn" với thêm điều kiện "người dùng khác". Mục 2.2.2 cũng cảnh báo phát hiện lỗi phi chức năng muộn là mối đe dọa lớn với dự án, ủng hộ việc kiểm sớm trong từng story.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 2.2.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- OWASP Top 10:2025, trang giới thiệu (lần cập nhật thứ 8, hạng mục mới và gộp): https://owasp.org/Top10/2025/0x00_2025-Introduction/
- OWASP Top 10:2025, danh mục: https://owasp.org/Top10/2025/
- OWASP Top 10:2025, A01 Broken Access Control: https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/
- OWASP Top 10:2025, A05 Injection: https://owasp.org/Top10/2025/A05_2025-Injection/
- OWASP API Security Top 10:2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- OWASP Cheat Sheet Series, *Session Management Cheat Sheet*: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP Cheat Sheet Series, *Input Validation Cheat Sheet*: https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- OWASP, *Source Code Analysis Tools* (SAST): https://owasp.org/www-community/Source_Code_Analysis_Tools
- OWASP, *Vulnerability Scanning Tools* (DAST): https://owasp.org/www-community/Vulnerability_Scanning_Tools
- OWASP Web Security Testing Guide: https://owasp.org/www-project-web-security-testing-guide/
- Đồ án thực hành quét bảo mật với ZAP và Playwright: https://github.com/MyHanhYuuki/qa-security-zap-playwright-by-template
