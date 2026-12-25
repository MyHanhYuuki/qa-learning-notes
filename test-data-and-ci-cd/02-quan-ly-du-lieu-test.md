# Bài 02: Quản lý dữ liệu test

Bài này trình bày cách tạo, cô lập và reset dữ liệu test, che dữ liệu cá nhân, lấy mẫu từ production và seed dữ liệu cho automation, cùng các quyết định đánh đổi mà người phụ trách chất lượng phải đưa ra khi dữ liệu là nguyên nhân chính của test không ổn định và rủi ro lộ thông tin.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Dữ liệu test trong quy trình kiểm thử

ISTQB CTFL v4.0.1 nhắc dữ liệu test ở ba chỗ:

| Mục | Nội dung |
|---|---|
| 1.4.1 | Test design gồm việc xác định yêu cầu dữ liệu test; test implementation gồm việc tạo hoặc thu thập testware cần cho thực thi, ví dụ dữ liệu test |
| 1.4.3 | Sản phẩm của test design có "test data requirements"; sản phẩm của test implementation có "test data" |
| 5.1.3 | Entry criteria điển hình gồm sẵn sàng nguồn lực, trong đó có môi trường và dữ liệu test |

Nói cách khác, dữ liệu test là testware cần thiết kế, có yêu cầu, có người chịu trách nhiệm, không phải thứ "tự có" khi môi trường lên.

Vòng đời của dữ liệu test, nối các phần của bài:

```mermaid
flowchart LR
    R["Yêu cầu dữ liệu test<br/>(test design)"] --> N["Chọn nguồn<br/>UI, API, DB, tổng hợp, production"]
    N -- "từ production" --> M["Che dữ liệu cá nhân"]
    N -- "nguồn khác" --> I
    M --> I["Tạo dữ liệu<br/>(test implementation)"]
    I --> C["Chạy test<br/>với dữ liệu cô lập"]
    C --> X["Reset hoặc dọn dẹp"]
    X -.lần chạy sau.-> C
```

### Nguồn dữ liệu test

| Nguồn | Ưu điểm | Nhược điểm | Hợp với |
|---|---|---|---|
| Tạo tay qua giao diện | Đi đúng luồng thật | Chậm, khó lặp lại | Test thăm dò, ca đặc biệt ít lặp |
| Tạo qua API của ứng dụng | Nhanh, đi qua kiểm tra nghiệp vụ, dữ liệu nhất quán | Cần API đủ; chậm hơn ghi thẳng DB | Automation, seed theo từng test |
| Ghi thẳng vào DB (seed script) | Rất nhanh, tạo được trạng thái khó đạt qua giao diện | Bỏ qua kiểm tra nghiệp vụ, dễ tạo dữ liệu không thể có ngoài đời; phụ thuộc schema | Dữ liệu nền, trạng thái lịch sử |
| Dữ liệu tổng hợp (synthetic) sinh bằng công cụ | Không có dữ liệu cá nhân, sinh được khối lượng lớn | Thiếu "độ bẩn" của dữ liệu thật | Test hiệu năng, test khối lượng |
| Bản sao production đã che | Đa dạng và "bẩn" như thật | Rủi ro pháp lý và lộ lọt; tốn công che và cập nhật | Test chuyển đổi dữ liệu, tái hiện lỗi production, đối soát |
| Mẫu (subset) production đã che | Nhỏ hơn bản sao, vẫn có độ đa dạng | Phải giữ toàn vẹn quan hệ khi cắt | Môi trường test thường ngày |

### Cô lập dữ liệu

| Chiến lược | Cách làm | Đánh đổi |
|---|---|---|
| Mỗi test tự tạo dữ liệu riêng | Test tạo khách, đơn với định danh duy nhất (tiền tố, UUID) rồi chỉ dùng dữ liệu đó | Ổn định, chạy song song được; chậm hơn và cần dọn dẹp |
| Dữ liệu dùng chung chỉ đọc | Danh mục, cấu hình được seed một lần, test không sửa | Nhanh; nếu một test lỡ sửa sẽ làm hỏng test khác |
| Phân vùng theo người hoặc đội | Mỗi tester, mỗi pipeline một tập tài khoản hoặc một tenant riêng | Tránh giẫm chân trên môi trường dùng chung; cần quản lý phân bổ |
| Cơ sở dữ liệu riêng cho mỗi lần chạy | Container DB tạo mới cho mỗi pipeline | Cô lập tuyệt đối; tốn tài nguyên, chỉ hợp với hệ thống gọn |
| Giao dịch rollback sau mỗi test | Test chạy trong giao dịch, kết thúc thì rollback | Rất nhanh; không dùng được khi luồng đi qua nhiều service hoặc nhiều kết nối |

### Reset dữ liệu

| Cách | Khi nào |
|---|---|
| Dọn dẹp sau test (teardown xóa đúng dữ liệu đã tạo) | Môi trường dùng chung, dữ liệu có định danh riêng |
| Reset theo lịch (khôi phục snapshot mỗi đêm) | Môi trường test thủ công; cần thông báo trước cho mọi người |
| Dựng lại hoàn toàn (DB mới, chạy migration, seed) | Pipeline, môi trường tạm theo nhánh |

Teardown nên chịu được lỗi: nếu test chết giữa chừng, lần chạy sau vẫn phải chạy được (ví dụ, dọn dữ liệu cũ theo tiền tố trước khi tạo mới). Đây là một nguyên nhân hay gặp của test flaky, xem [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md).

### Che dữ liệu cá nhân

| Kỹ thuật | Cách làm | Giữ được | Lưu ý |
|---|---|---|---|
| Thay thế (substitution) | Thay tên, địa chỉ bằng giá trị giả | Định dạng | Dễ làm; mất quan hệ nếu thay ngẫu nhiên |
| Băm có khóa, tất định (keyed hash) | Cùng đầu vào cho cùng đầu ra, dùng khóa bí mật | Quan hệ giữa bảng, phát hiện trùng | Còn khóa thì vẫn là pseudonymisation |
| Xáo trộn (shuffle) | Hoán đổi giá trị giữa các dòng trong cùng cột | Phân bố thống kê | Có thể vẫn suy ra người khi kết hợp cột khác |
| Làm nhiễu, gộp khoảng | Ngày sinh → năm sinh; số tiền ± nhiễu nhỏ | Xu hướng | Không dùng cho dữ liệu cần đối soát chính xác |
| Xóa hoặc để trống | Bỏ cột không cần cho test | Không | An toàn nhất, nhưng có thể làm hỏng luồng bắt buộc trường đó |
| Định dạng dành riêng | Email `@example.test`, số điện thoại thuộc dải không cấp | Định dạng hợp lệ | Không gửi nhầm email, SMS tới người thật |

**Pseudonymisation khác anonymisation.** GDPR, Điều 4(5): pseudonymisation là xử lý dữ liệu cá nhân sao cho không còn quy được về một người cụ thể nếu không dùng thông tin bổ sung, với điều kiện thông tin bổ sung được giữ riêng và được bảo vệ. Recital 26 nêu: dữ liệu đã pseudonymisation mà còn có thể quy về người bằng thông tin bổ sung vẫn được coi là thông tin về người có thể nhận diện; các nguyên tắc bảo vệ dữ liệu không áp dụng cho thông tin ẩn danh, tức là không còn nhận diện được người. Hệ quả cho tester: dữ liệu "đã che" bằng băm có khóa vẫn có thể là dữ liệu cá nhân về mặt pháp lý, nên vẫn cần kiểm soát truy cập. Quy định cụ thể phụ thuộc nơi tổ chức hoạt động; câu hỏi pháp lý thuộc về bộ phận pháp chế hoặc người phụ trách bảo vệ dữ liệu, không phải tester tự quyết.

**Tên miền dành riêng.** RFC 2606 dành `.test` cho mục đích test và `example.com` cho tài liệu. Dùng các tên miền này cho email test giúp tránh gửi nhầm thư tới địa chỉ có thật.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Dữ liệu là nguyên nhân hàng đầu của test không ổn định

Khi một test lúc xanh lúc đỏ, câu hỏi đầu tiên nên là "dữ liệu của test này có bị ai khác đụng không". Ba mẫu hay gặp: hai test dùng chung một tài khoản và chạy song song; dữ liệu dùng chung bị test thủ công sửa; test phụ thuộc vào dữ liệu do test trước tạo ra. Cách sửa căn bản là mỗi test tự tạo dữ liệu nó cần.

### 2. Bản sao production: mặc định là không

**Tình huống minh họa.** Đội cần tái hiện lỗi tính phí chỉ xảy ra với một số khách lâu năm. Trưởng nhóm kỹ thuật đề xuất "copy DB production về staging cho nhanh". Staging có 40 người truy cập, có tài khoản đối tác, log được gửi sang công cụ bên ngoài. Đội test đề xuất thay thế: lấy mẫu 500 khách có đặc điểm tương tự, che dữ liệu cá nhân bằng băm có khóa, giữ nguyên lịch sử giao dịch đã làm nhiễu số tiền nhỏ. Lỗi vẫn tái hiện được, không có dữ liệu thật rời production.

Nguyên tắc: bản sao production nguyên trạng không vào môi trường test. Mọi phương án dùng dữ liệu từ production phải có phê duyệt theo quy trình của tổ chức, có bước che dữ liệu được kiểm chứng, và có danh sách người được truy cập.

### 3. Che dữ liệu cũng cần được test

Script che dữ liệu là phần mềm, có thể có bug. Các kiểm tra tối thiểu sau mỗi lần chạy:
- Không còn giá trị gốc ở các cột nhạy cảm (so mẫu ngẫu nhiên với nguồn, hoặc tìm theo mẫu định dạng như số điện thoại thật).
- Cột tự do (ghi chú, địa chỉ giao hàng, nội dung chat) thường chứa dữ liệu cá nhân mà schema không thể hiện; cần quét riêng.
- Quan hệ giữa các bảng còn nguyên: số dòng mồ côi không tăng (truy vấn ở [sql-for-testers Bài 02](../sql-for-testers/02-doi-soat-va-kiem-du-lieu.md)).
- Dữ liệu không chỉ nằm trong DB: file đính kèm, ảnh, log, bản sao lưu, chỉ mục tìm kiếm.

### 4. Seed cho automation: qua API khi được, DB khi cần

Tạo dữ liệu qua API của ứng dụng bảo đảm dữ liệu hợp lệ theo nghiệp vụ và ít vỡ khi schema đổi. Ghi thẳng DB nhanh hơn và tạo được trạng thái khó đạt (đơn đã giao 90 ngày trước), nhưng có thể tạo dữ liệu mà ứng dụng không bao giờ sinh ra, dẫn tới bug giả. Cách cân bằng hay dùng: dữ liệu nền (danh mục, cấu hình) seed bằng script; dữ liệu của từng test tạo qua API bằng các hàm dựng sẵn (builder, factory) có giá trị mặc định hợp lý.

### 5. Ai sở hữu dữ liệu test

Trên môi trường dùng chung, cần một người hoặc một quy ước rõ: dải tài khoản nào của đội nào, khi nào reset, ai được reset. Không có quy ước, mỗi lần reset là một lần ai đó mất nửa ngày công. Quy ước này nên nằm cạnh tài liệu môi trường, cập nhật khi có đội mới.

## Ví dụ

### Ví dụ 1: Yêu cầu dữ liệu test cho một tính năng

Tính năng: hoàn tiền một phần cho đơn đã thanh toán.

| ID | Dữ liệu cần | Trạng thái | Cách tạo | Cô lập | Reset |
|---|---|---|---|---|---|
| TD-01 | Khách có đơn PAID 2 dòng hàng, thanh toán thẻ | Đã thanh toán, chưa giao | API tạo đơn + mock cổng thanh toán | Tạo riêng mỗi test, tiền tố `rf-` | Teardown theo tiền tố |
| TD-02 | Đơn đã hoàn một phần | Đã hoàn 1/2 dòng | API từ TD-01 | Như trên | Như trên |
| TD-03 | Đơn PAID quá 30 ngày (quá hạn hoàn) | Ngày thanh toán lùi 31 ngày | Seed DB (không đạt được qua API) | Như trên | Như trên |
| TD-04 | Đơn thanh toán ví điện tử | Đã thanh toán | API + mock ví | Như trên | Như trên |
| TD-05 | Tài khoản CSKH được phép hoàn tiền; tài khoản CSKH không được phép | Cố định | Seed một lần | Dùng chung chỉ đọc | Không reset |
| TD-06 | 10.000 đơn PAID cho test hiệu năng màn hình tra cứu | Đa dạng | Dữ liệu tổng hợp | Môi trường perf | Dựng lại mỗi lần chạy |

Bảng này là "test data requirements" theo mục 1.4.3. Nó cũng lộ ra một phụ thuộc: TD-03 cần quyền ghi DB trên môi trường test, cần xin sớm.

### Ví dụ 2: Che dữ liệu tất định giữ được quan hệ

Chạy thật trên bộ dữ liệu [`schema-mau.sql`](../sql-for-testers/schema-mau.sql) bằng Python `sqlite3`: thay tên bằng `Khach <id>`, thay email bằng băm HMAC-SHA256 có khóa của email đã chuẩn hóa (`trim`, chữ thường), giữ đuôi `@example.test`.

```python
import hashlib, hmac
SECRET = b"..."  # khóa lấy từ kho bí mật, không ghi trong code

def mask_email(e):
    h = hmac.new(SECRET, e.strip().lower().encode(), hashlib.sha256).hexdigest()[:10]
    return f"u_{h}@example.test"

db.create_function("mask_email", 1, mask_email)
db.execute("UPDATE customers SET email = mask_email(email), full_name = 'Khach ' || customer_id")
```

Kết quả:

| customer_id | full_name | email | city |
|---|---|---|---|
| 1 | Khach 1 | u_eccbf3434b@example.test | HCM |
| 2 | Khach 2 | u_5acc228fc1@example.test | HN |
| 3 | Khach 3 | u_04959a06de@example.test | DN |
| 4 | Khach 4 | u_6b2a2b95bb@example.test | HCM |
| 5 | Khach 5 | u_5acc228fc1@example.test | HN |
| 6 | Khach 6 | u_13d65983d4@example.test | HN |

Sau khi che:
- Khách 2 và 5 (trùng email khác hoa thường ở dữ liệu gốc) vẫn trùng email đã che: truy vấn kiểm trùng vẫn tìm thấy lỗi dữ liệu này. Che ngẫu nhiên sẽ xóa mất dấu hiệu đó.
- Số đơn JOIN được với khách vẫn là 8 như trước khi che: quan hệ không bị phá.
- Giá trị băm cụ thể phụ thuộc khóa; khóa trong ví dụ là khóa minh họa.

Đánh đổi: băm tất định giữ quan hệ, nhưng ai có khóa và danh sách email có thể dò ngược. Theo GDPR Recital 26, dữ liệu như vậy vẫn là dữ liệu về người có thể nhận diện; khóa phải được giữ riêng, không nằm trong môi trường test.

### Ví dụ 3: Kế hoạch lấy mẫu từ production

Mục tiêu: môi trường test có dữ liệu đa dạng như thật, kích thước khoảng 2% production.

| Bước | Việc | Kiểm tra |
|---|---|---|
| 1 | Phê duyệt: mục đích, phạm vi bảng và cột, người chạy, nơi lưu, thời hạn giữ | Có phê duyệt bằng văn bản |
| 2 | Chọn khách theo tầng: mới, lâu năm, nhiều đơn, có hoàn tiền, có khiếu nại | Mỗi tầng đủ số lượng tối thiểu |
| 3 | Lấy toàn bộ dữ liệu liên quan của khách đã chọn (đơn, dòng hàng, thanh toán) | Không có bản ghi mồ côi do cắt |
| 4 | Che dữ liệu cá nhân trong môi trường kiểm soát, trước khi rời vùng production | Không còn giá trị gốc ở cột nhạy cảm và cột tự do |
| 5 | Nạp vào test, chạy truy vấn toàn vẹn | Số mồ côi, số trùng không tăng so với trước khi che |
| 6 | Ghi lại phiên bản bộ dữ liệu và ngày lấy | Có nhãn phiên bản, quản lý như một configuration item (CTFL mục 5.4) |

Lấy mẫu ngẫu nhiên đơn thuần dễ bỏ sót các nhóm hiếm nhưng quan trọng (khách có tranh chấp thanh toán); lấy theo tầng giữ được chúng (nhận định).

### Ví dụ 4: Mẫu factory cho automation

Mã giả cho hàm tạo dữ liệu trong bộ test API:

```python
def create_paid_order(api, items=2, method="card", prefix="rf"):
    run_id = uuid4().hex[:8]
    customer = api.post("/customers", json={
        "name": f"{prefix}-{run_id}",
        "email": f"{prefix}-{run_id}@example.test",
    }).json()
    order = api.post("/orders", json={
        "customerId": customer["id"],
        "items": default_items(items),
    }).json()
    api.post(f"/orders/{order['id']}/pay", json={"method": method})  # cổng thanh toán là mock
    return order

def cleanup(api, prefix="rf"):
    # xóa theo tiền tố, chạy cả trước và sau bộ test để chịu được lần chạy chết giữa chừng
    ...
```

Ba điểm thiết kế: định danh duy nhất mỗi lần chạy (chạy song song được), giá trị mặc định hợp lý (test chỉ khai báo điều nó quan tâm), dọn dẹp theo tiền tố chạy cả đầu và cuối.

## Lỗi hay gặp

- Nhiều test dùng chung một tài khoản, chạy song song thì giẫm lên nhau.
- Test phụ thuộc dữ liệu do test khác tạo ra, chạy riêng lẻ thì fail.
- Copy production nguyên trạng về môi trường test "tạm thời".
- Che dữ liệu bằng giá trị ngẫu nhiên, làm vỡ quan hệ giữa các bảng và xóa mất dấu hiệu lỗi dữ liệu.
- Chỉ che các cột có tên rõ ràng (email, phone), bỏ sót cột tự do, file đính kèm, log.
- Dùng email, số điện thoại có thể có thật cho dữ liệu test, gửi nhầm thông báo cho người lạ.
- Giữ khóa che dữ liệu trong cùng môi trường hoặc trong code.
- Reset môi trường dùng chung mà không báo trước.
- Seed thẳng DB trạng thái mà ứng dụng không bao giờ tạo ra, rồi báo bug giả.

## Câu hỏi tự kiểm

1. Bộ test end-to-end có 12 test fail ngẫu nhiên khoảng 10% số lần chạy, tất cả dùng tài khoản `qa_user_01`. Phân tích nguyên nhân có thể và đề xuất của bạn.

<details><summary>Đáp án gợi ý</summary>

Dùng chung một tài khoản là nghi phạm hàng đầu: test chạy song song làm thay đổi giỏ hàng, địa chỉ, trạng thái đơn của nhau; test thủ công cũng có thể dùng tài khoản đó. Kiểm bằng cách chạy tuần tự: nếu tỷ lệ fail giảm mạnh, nguyên nhân là dữ liệu.

Đề xuất: mỗi test tự tạo tài khoản và dữ liệu qua API với định danh duy nhất (Ví dụ 4); dọn theo tiền tố. Đánh đổi: thời gian chạy tăng vì phải tạo dữ liệu; bù lại bằng chạy song song an toàn và bớt thời gian điều tra lỗi giả.

</details>

2. Developer muốn copy DB production sang staging để tái hiện một lỗi khách báo. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Không đồng ý copy nguyên trạng. Đề xuất theo thứ tự rủi ro tăng dần:
- Tái hiện bằng dữ liệu tổng hợp mô phỏng đặc điểm của khách bị lỗi (developer xem đặc điểm trên production theo quyền của họ).
- Lấy mẫu nhỏ liên quan, che dữ liệu cá nhân trước khi rời production, có phê duyệt (Ví dụ 3).
- Nếu vẫn không đủ, điều tra trực tiếp trên production với quyền chỉ đọc, có phê duyệt và giới hạn.

Lý do: staging có nhiều người truy cập, kiểm soát yếu hơn; dữ liệu khách hàng lộ từ môi trường test vẫn là sự cố dữ liệu cá nhân. Đánh đổi: chậm hơn một hai ngày.

</details>

3. Script che dữ liệu đã chạy xong, đội hạ tầng báo "đã che hết". Bạn kiểm chứng thế nào trước khi mở môi trường cho mọi người?

<details><summary>Đáp án gợi ý</summary>

- Lấy mẫu ngẫu nhiên các dòng, đối chiếu cột nhạy cảm không còn giá trị gốc (cần người có quyền xem nguồn).
- Quét theo mẫu định dạng (số điện thoại, số thẻ, số giấy tờ) trên mọi cột văn bản, đặc biệt cột tự do.
- Kiểm nơi ngoài DB: file đính kèm, ảnh, chỉ mục tìm kiếm, cache, log nạp dữ liệu.
- Chạy truy vấn toàn vẹn: mồ côi, trùng không đổi bất thường.
- Kiểm email, số điện thoại sau che không gửi được tới người thật (tên miền `.test`).

Kết quả kiểm ghi lại như bằng chứng. Đánh đổi: thêm nửa ngày, so với rủi ro lộ dữ liệu.

</details>

4. Bạn cần test hoàn tiền cho đơn quá 30 ngày, nhưng qua API chỉ tạo được đơn với ngày hiện tại. Có những lựa chọn nào và bạn chọn gì?

<details><summary>Đáp án gợi ý</summary>

Lựa chọn:
- Seed DB lùi ngày thanh toán: nhanh, nhưng phải bảo đảm mọi bảng liên quan nhất quán (ngày tạo, lịch sử trạng thái); có rủi ro tạo trạng thái không thật.
- Điều khiển thời gian của ứng dụng (đồng hồ giả lập, cấu hình ngày hiện tại trên môi trường test) nếu hệ thống hỗ trợ: dữ liệu đi đúng luồng.
- Đề xuất developer thêm API hoặc công cụ chỉ có ở môi trường test để tạo dữ liệu lịch sử: tốn công ban đầu, dùng lâu dài.

Chọn theo tần suất: dùng một lần thì seed DB cẩn thận; dùng thường xuyên (nhiều quy tắc theo thời gian) thì đầu tư đồng hồ giả lập hoặc công cụ tạo dữ liệu. Ghi lại phụ thuộc này trong yêu cầu dữ liệu test (Ví dụ 1).

</details>

5. Một đội khác reset staging mỗi tối, xóa luôn dữ liệu test thủ công đội bạn chuẩn bị cả tuần. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Ngắn hạn: chuyển dữ liệu của đội vào script seed hoặc bộ gọi API để dựng lại trong vài phút sau mỗi reset; dữ liệu chuẩn bị tay mà không tái tạo được là rủi ro ngay cả khi không ai reset.

Dài hạn: đưa ra quy ước sở hữu môi trường (ai được reset, lịch, thông báo), hoặc phân vùng dữ liệu theo đội (tenant, dải tài khoản) để reset không ảnh hưởng nhau. Trình bày với người quản lý môi trường bằng số công bị mất. Đánh đổi: viết script tốn công ban đầu, nhưng giảm phụ thuộc vào thói quen của đội khác.

</details>

6. Cho test hiệu năng, đội đề xuất dùng bản sao production đã che vì "dữ liệu tổng hợp không giống thật". Bạn cân nhắc gì?

<details><summary>Đáp án gợi ý</summary>

Điều quan trọng cho hiệu năng là kích thước, phân bố (khách có rất nhiều đơn, sản phẩm rất phổ biến) và độ lệch dữ liệu, không phải nội dung cá nhân. Dữ liệu tổng hợp sinh theo phân bố đo từ production (chỉ lấy số liệu thống kê, không lấy bản ghi) thường đủ và không có rủi ro dữ liệu cá nhân.

Bản sao đã che phù hợp hơn khi cần đúng các truy vấn phức tạp trên dữ liệu bẩn. Nếu chọn bản sao, vẫn cần phê duyệt và kiểm che như câu 3. Đánh đổi: dữ liệu tổng hợp tốn công mô hình hóa phân bố; bản sao tốn công che, kiểm và kiểm soát truy cập. Xem thêm yêu cầu môi trường ở [non-functional-testing Bài 01](../non-functional-testing/01-hieu-nang-cho-tester.md).

</details>

7. (Ôn khái niệm) Phân biệt pseudonymisation và anonymisation theo GDPR, và hệ quả với dữ liệu test đã che bằng băm có khóa.

<details><summary>Đáp án gợi ý</summary>

Pseudonymisation (Điều 4(5)): dữ liệu không quy được về người cụ thể nếu không có thông tin bổ sung, thông tin đó được giữ riêng và bảo vệ. Theo Recital 26, dữ liệu như vậy vẫn được coi là thông tin về người có thể nhận diện. Anonymisation: dữ liệu không còn nhận diện được người, và nguyên tắc bảo vệ dữ liệu không áp dụng.

Băm có khóa là pseudonymisation: ai có khóa và danh sách đầu vào có thể dò ngược. Dữ liệu test che kiểu này vẫn cần kiểm soát truy cập, và khóa không được nằm trong môi trường test.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1, 1.4.3, 5.1.3, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- GDPR, Điều 4 (định nghĩa pseudonymisation), văn bản tại gdpr-info.eu: https://gdpr-info.eu/art-4-gdpr/
- GDPR, Recital 26 (dữ liệu pseudonymisation và thông tin ẩn danh): https://gdpr-info.eu/recitals/no-26/
- Văn bản chính thức Regulation (EU) 2016/679 trên EUR-Lex: https://eur-lex.europa.eu/eli/reg/2016/679/oj
- RFC 2606, *Reserved Top Level DNS Names*: https://www.rfc-editor.org/rfc/rfc2606
- Ví dụ 2: chạy thật bằng Python `sqlite3` trên [`schema-mau.sql`](../sql-for-testers/schema-mau.sql)
