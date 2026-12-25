# Bài 09: Thiết kế test cho dữ liệu, tích hợp và đồng thời

Bài này áp dụng các kỹ thuật đã học vào những vùng mà bộ test viết theo màn hình hay bỏ sót: import file, batch job, báo cáo, đồng bộ giữa hai hệ thống, múi giờ, double submit, hai người cùng sửa một bản ghi và retry.

- **Cấp độ**: Nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Bài dùng lại EP, BVA ([Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md)), bảng quyết định ([Bài 03](03-bang-quyet-dinh-va-cay-phan-loai.md)) và chuyển trạng thái ([Bài 04](04-chuyen-trang-thai-va-luong-nghiep-vu.md)). Phần idempotency ở mức API đã có ở [api-testing Bài 04](../api-testing/04-thiet-ke-test-api.md); bài này nhìn từ góc nghiệp vụ và dữ liệu.

## Khái niệm chính

### Vì sao các vùng này hay lọt lỗi

Test case viết theo màn hình thường giả định một người dùng, một request, một lần bấm, dữ liệu sạch và giờ máy chủ trùng giờ người dùng. Lỗi ở vùng dữ liệu và đồng thời xuất hiện đúng khi các giả định đó sai (nhận định).

| Vùng | Giả định ngầm của test theo màn hình | Thực tế ở production |
|---|---|---|
| Import file | File do người viết test tự tạo, đúng định dạng | File xuất từ Excel của khách: BOM, dấu phân cách khác, dòng trống, 50.000 dòng |
| Batch job | Chạy một lần, thành công | Chạy lại sau lỗi giữa chừng, chạy trùng hai instance, chạy qua nửa đêm |
| Báo cáo | Số liệu ít, khớp ngay | Dữ liệu đến trễ, giao dịch bị hủy sau khi chốt, làm tròn cộng dồn |
| Đồng bộ hệ thống | Bên kia luôn trả lời, trả lời đúng một lần | Timeout nhưng bên kia đã xử lý; message đến hai lần hoặc sai thứ tự |
| Múi giờ | Server, DB, người dùng cùng giờ | Server UTC, người dùng nhiều múi giờ, đối tác dùng giờ địa phương có DST |
| Double submit | Người dùng bấm một lần | Bấm hai lần, mạng chập chờn, app tự retry |
| Hai người cùng sửa | Một người sửa | Hai người mở cùng bản ghi, người lưu sau ghi đè người lưu trước |

### Test level và chỗ nối

Lỗi ở vùng này thường nằm ở chỗ nối, vì vậy cần biết test đang ở level nào. ISTQB CTFL v4.0, mục 2.2.1:

| Level | Trọng tâm | Ví dụ trong bài này |
|---|---|---|
| Component integration testing | Giao diện và tương tác giữa các component; phụ thuộc chiến lược tích hợp (bottom-up, top-down, big-bang) | Module import gọi module tính giá |
| System integration testing | Giao diện giữa hệ thống đang test với hệ thống và dịch vụ bên ngoài; cần môi trường gần với vận hành | Đồng bộ đơn hàng sang hệ thống kho, cổng thanh toán |

### Chuẩn kỹ thuật liên quan

| Chủ đề | Nội dung đã kiểm | Nguồn |
|---|---|---|
| CSV | Trường chứa xuống dòng (CRLF), dấu nháy kép hoặc dấu phẩy nên được bọc trong nháy kép; nháy kép bên trong trường được viết đôi. RFC 4180 là tài liệu loại Informational, nhiều công cụ không theo đúng | RFC 4180, mục 2 |
| Phương thức idempotent | Một phương thức là idempotent nếu tác động dự định của nhiều request giống hệt nhau bằng tác động của một request. PUT, DELETE và các phương thức safe là idempotent. Client không nên tự retry request không idempotent trừ khi biết chắc ngữ nghĩa của nó là idempotent | RFC 9110, mục 9.2.2 |
| `Idempotency-Key` | Internet-Draft của IETF (bản 09, cập nhật 2026-11-21), chưa phải RFC. Bản nháp đề xuất: retry khi request gốc còn đang xử lý thì trả 409; dùng lại key với payload khác thì trả 422 | draft-ietf-httpapi-idempotency-key-header-09 |
| Cập nhật có điều kiện | `If-Match` làm request có điều kiện theo entity tag, để ngăn áp dụng thay đổi nếu tài nguyên đã đổi; điều kiện sai thì trả 412 Precondition Failed. RFC gọi tình huống ghi đè là "lost update" | RFC 9110, mục 13.1.1, 15.5.13 |
| 409 Conflict | Request không hoàn tất được vì xung đột với trạng thái hiện tại của tài nguyên, ví dụ thay đổi xung đột với một request trước đó | RFC 9110, mục 15.5.10 |
| Offset múi giờ | Offset là "giờ địa phương trừ UTC"; `18:50:00-04:00` bằng `22:50:00Z` | RFC 3339, mục 4.2 |
| Giờ Việt Nam | Vùng `Asia/Ho_Chi_Minh` ở +07:00 từ 1975 và không có quy tắc giờ mùa hè | IANA tz database, tệp `asia` |
| Giờ mùa hè Mỹ | Từ 2007: bắt đầu Chủ nhật thứ hai của tháng 3, kết thúc Chủ nhật đầu tiên của tháng 11, lúc 2:00 giờ địa phương | IANA tz database, tệp `northamerica` |

### Bản đồ viewpoint cho dữ liệu và đồng thời

Bảng sau là nhận định, dùng như checklist rút test condition (xem cách dùng viewpoint ở [Bài 01](01-tu-yeu-cau-den-test-case.md)).

| Viewpoint | Câu hỏi rút test condition | Kỹ thuật hay dùng |
|---|---|---|
| Định dạng | Encoding, BOM, dấu phân cách, xuống dòng, nháy kép, header thiếu hoặc đổi thứ tự cột? | EP theo loại định dạng |
| Khối lượng | 0 dòng, 1 dòng, đúng giới hạn, vượt giới hạn, file rất lớn? | BVA |
| Chất lượng từng dòng | Dòng lỗi thì bỏ dòng, bỏ cả file, hay nhập phần hợp lệ? | Bảng quyết định |
| Trùng lặp | Trùng trong file, trùng với dữ liệu đã có, import cùng file hai lần? | EP, error guessing |
| Lặp lại an toàn | Chạy lại job, retry request, message đến hai lần thì kết quả có như chạy một lần? | Chuyển trạng thái, error guessing |
| Thứ tự | Message đến sai thứ tự, sự kiện "hủy" đến trước "tạo"? | Chuyển trạng thái |
| Thời gian | Nửa đêm, cuối tháng, đổi giờ mùa hè, múi giờ khác nhau giữa các bên? | BVA trên thời gian |
| Đồng thời | Hai người, hai thiết bị, hai instance cùng làm một việc? | Error guessing, exploratory có charter |
| Đối soát | Tổng bên A có bằng tổng bên B? Có cách phát hiện lệch không? | Truy vấn đối soát |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên chuẩn hay syllabus thì ghi nguồn.

### 1. Import file: quyết định quan trọng nhất là "dòng lỗi thì sao"

**Tình huống minh họa.** Tính năng import 10.000 sản phẩm từ CSV. Test đã phủ định dạng giá, tên quá dài, mã trùng. Trên production, file của khách có dòng 7.312 sai định dạng giá. Hệ thống đã nhập 7.311 dòng, dừng lại, báo "Import thất bại". Khách sửa file, import lại, và 7.311 sản phẩm bị tạo hai lần.

Lỗi không nằm ở việc kiểm định dạng. Lỗi nằm ở quy tắc nghiệp vụ chưa ai quyết: import là "tất cả hoặc không gì", "nhập phần hợp lệ, trả danh sách dòng lỗi", hay "nhập phần hợp lệ, import lại thì cập nhật thay vì tạo mới". Senior đặt câu hỏi này ở refinement, trước khi viết test case. Mỗi lựa chọn có bộ test khác nhau:

| Chính sách | Test bắt buộc |
|---|---|
| Tất cả hoặc không gì | Lỗi ở dòng cuối thì không dòng nào được ghi; rollback cả khi lỗi do timeout |
| Nhập phần hợp lệ | Báo cáo dòng lỗi có số dòng và lý do; tổng hợp lệ + lỗi = tổng dòng |
| Upsert theo khóa | Import lại cùng file không tạo bản ghi mới; đổi giá trong file thì cập nhật đúng bản ghi |

### 2. Batch job: test việc chạy lại, không chỉ việc chạy

**Tình huống minh họa.** Job 1 giờ sáng tính hoa hồng cho đại lý. Hôm đó DB bảo trì, job chết ở bản ghi 40.000/90.000. Vận hành bấm chạy lại. 40.000 đại lý nhận hoa hồng hai lần.

Một batch job cần ít nhất các test sau (nhận định):

- **Chạy lại sau lỗi giữa chừng**: job tiếp tục từ chỗ dừng, hoặc làm lại từ đầu mà không nhân đôi kết quả.
- **Hai instance chạy cùng lúc**: do cron trùng hoặc người bấm tay khi job tự động đang chạy. Cần có khóa, hoặc job phải chịu được việc này.
- **Dữ liệu đến trong lúc job chạy**: bản ghi tạo lúc 1:05 thuộc kỳ này hay kỳ sau?
- **Ranh giới kỳ**: giao dịch lúc 23:59:59 và 00:00:00, theo giờ nào (xem mục 4).
- **Khối lượng**: chạy với khối lượng gần thật để biết job có xong trong cửa sổ cho phép không.

Cách test thực tế: nhờ developer cho cách dừng job ở bản ghi thứ N (biến cấu hình, hoặc dữ liệu cố ý gây lỗi ở bản ghi N), rồi chạy lại và đối soát bằng truy vấn.

### 3. Báo cáo: oracle là truy vấn độc lập, không phải màn hình

Báo cáo sai thường không ai thấy cho tới khi kế toán đối chiếu cuối tháng (nhận định). Tester so số trên báo cáo với số trên một màn hình khác của cùng hệ thống là dùng hai đầu ra có thể sai cùng nhau. Oracle tốt hơn là truy vấn độc lập trên dữ liệu gốc, viết theo đặc tả, không chép từ code báo cáo.

Các điểm hay sai:

| Điểm | Ví dụ lỗi |
|---|---|
| Làm tròn | Làm tròn từng dòng rồi cộng khác cộng rồi làm tròn; lệch vài đồng trên 10.000 dòng |
| Trạng thái | Đơn đã hủy, đơn hoàn một phần vẫn bị tính doanh thu |
| Dữ liệu đến trễ | Giao dịch của ngày 30 về hệ thống ngày 1; báo cáo ngày 30 đã chốt |
| Múi giờ | Báo cáo "hôm nay" cắt theo UTC, tức 7 giờ sáng giờ Việt Nam |
| Phân quyền | Quản lý chi nhánh thấy số của chi nhánh khác khi đổi tham số |

### 4. Múi giờ: ghi rõ ba đồng hồ

**Tình huống minh họa.** Marketing nhập voucher "hết hạn 23:59 ngày 31/12", ý là giờ Việt Nam. DB lưu `2026-12-31 23:59` không có offset. Server chạy UTC nên đọc giá trị đó là 23:59 UTC, tức 6:59 sáng ngày 1/1 giờ Việt Nam. Voucher sống thêm 7 giờ, đúng vào sáng đầu năm có nhiều đơn. Khi tester hỏi, mỗi bên hiểu "23:59" theo một múi giờ khác nhau, vì đặc tả không ghi.

Senior yêu cầu đặc tả ghi rõ cho mỗi mốc thời gian: theo múi giờ nào, lưu ở dạng nào, hiển thị ở dạng nào. Lưu dạng có offset hoặc UTC theo RFC 3339 tránh được nhiều mơ hồ (RFC 3339, mục 4.2). Test case cho thời gian luôn có ba cột: giờ server, giờ người dùng, giờ đối tác (nếu có).

Việt Nam không có giờ mùa hè (IANA tz, `Asia/Ho_Chi_Minh`), nên đội ở Việt Nam dễ quên DST khi hệ thống có người dùng hoặc đối tác ở Mỹ, châu Âu, Úc (nhận định). Ở Mỹ, ngày bắt đầu DST có một giờ không tồn tại (2:00 đến 2:59), ngày kết thúc có một giờ lặp hai lần (IANA tz, quy tắc `US`). Job hẹn 2:30 sáng theo giờ địa phương Mỹ có thể không chạy, hoặc chạy hai lần.

### 5. Double submit và retry: hỏi "lần thứ hai làm gì"

**Tình huống minh họa.** Mạng yếu, khách bấm "Thanh toán", màn hình quay 20 giây, khách bấm lần nữa. Hai đơn được tạo, thẻ bị trừ hai lần.

Disable nút sau khi bấm chỉ chặn được một nguồn. Còn có: app tự retry khi timeout, người dùng làm mới trang, mở hai tab, gateway retry phía sau. RFC 9110 nói client không nên tự retry request không idempotent trừ khi biết chắc nó idempotent (mục 9.2.2); vì vậy server phải tự bảo vệ, ví dụ bằng khóa idempotency.

Test cho thao tác tạo tiền hoặc tạo đơn (nhận định):

| Case | Kỳ vọng cần hỏi PO và developer |
|---|---|
| Bấm hai lần trong 1 giây | Một đơn |
| Timeout ở client, server đã xử lý xong, client retry cùng key | Trả kết quả của lần đầu, không tạo đơn mới |
| Retry khi lần đầu còn đang xử lý | Bản nháp IETF đề xuất 409; dự án theo hợp đồng riêng |
| Cùng key, payload khác (số tiền khác) | Bản nháp IETF đề xuất 422; không được trả kết quả cũ như thể thành công |
| Key hết hạn rồi retry | Theo hợp đồng: thời gian giữ key bao lâu |
| Hai tab, hai key khác nhau, cùng giỏ hàng | Cần quy tắc nghiệp vụ: giỏ đã thanh toán thì khóa |

Cách gây ra: DevTools hoặc proxy để chặn response và gửi lại request; công cụ API gửi song song hai request; giả lập mạng chậm.

### 6. Hai người cùng sửa: lost update

**Tình huống minh họa.** Hai nhân viên kho cùng mở phiếu tồn kho sản phẩm A (100 cái). Người 1 trừ 10 và lưu (90). Người 2, vẫn thấy 100, trừ 5 và lưu (95). Kết quả đúng phải là 85.

Đây là lost update. Hai cách phòng phổ biến: khóa bi quan (khóa bản ghi khi mở sửa) và khóa lạc quan (lưu kèm phiên bản, từ chối nếu phiên bản đã đổi). Ở HTTP, khóa lạc quan dùng `If-Match` với entity tag và trả 412 khi điều kiện sai (RFC 9110, mục 13.1.1, 15.5.13). Tester không cần chọn cơ chế, nhưng phải hỏi cơ chế là gì để test đúng:

- Người lưu sau thấy gì: thông báo xung đột, hay bị ghi đè âm thầm?
- Thông báo có đủ để người dùng xử lý không (RFC 9110, mục 15.5.10 khuyến nghị nội dung đủ để nhận ra nguồn xung đột)?
- Với khóa bi quan: khóa nhả khi nào nếu người 1 đóng trình duyệt?

```mermaid
sequenceDiagram
    participant A as Nhân viên 1
    participant S as Server
    participant B as Nhân viên 2
    A->>S: Mở phiếu (tồn 100, version 7)
    B->>S: Mở phiếu (tồn 100, version 7)
    A->>S: Lưu tồn 90, kèm version 7
    S-->>A: OK, version 8
    B->>S: Lưu tồn 95, kèm version 7
    S-->>B: Từ chối: dữ liệu đã đổi (version 8)
    B->>S: Tải lại (tồn 90), lưu tồn 85, kèm version 8
    S-->>B: OK, version 9
```

### 7. Đồng bộ hệ thống: timeout không có nghĩa là thất bại

**Tình huống minh họa.** App gửi đơn sang hệ thống kho. Kho xử lý xong nhưng response bị timeout. App đánh dấu "đồng bộ lỗi" và gửi lại sau 5 phút. Kho nhận hai đơn, xuất hai lần hàng.

Ở system integration testing (mục 2.2.1), các case nên có (nhận định):

| Case | Câu hỏi |
|---|---|
| Bên kia chậm, vượt timeout nhưng thành công | Bên mình ghi trạng thái gì? Retry có nhân đôi không? |
| Bên kia trả lỗi tạm thời (503) | Retry bao nhiêu lần, cách nhau bao lâu, sau đó làm gì? |
| Bên kia trả lỗi nghiệp vụ (từ chối) | Có retry nhầm lỗi nghiệp vụ không? |
| Message đến hai lần | Bên nhận có bỏ qua bản trùng không? |
| Message sai thứ tự | "Hủy đơn" đến trước "tạo đơn" thì sao? |
| Dữ liệu hai bên lệch | Có job đối soát không? Ai được báo? |

Môi trường đối tác thường không cho gây lỗi theo ý. Mock hoặc service virtualization là testware hợp lệ cho việc này (syllabus liệt kê stub, driver, simulator, service virtualization là test environment item, mục 1.4.3).

## Ví dụ: tính năng "Import đơn hàng từ sàn và đồng bộ sang kho"

Bối cảnh giả định: người bán tải file CSV đơn hàng xuất từ sàn thương mại điện tử (tối đa 5.000 dòng). Hệ thống tạo đơn, rồi job mỗi 5 phút gửi đơn mới sang hệ thống kho. Báo cáo "Đơn trong ngày" cắt theo giờ Việt Nam.

### Bước 1: câu hỏi làm rõ gửi PO trước khi viết case

| # | Câu hỏi | Trả lời của PO (giả định) |
|---|---|---|
| Q1 | Dòng lỗi thì bỏ dòng hay bỏ cả file? | Nhập dòng hợp lệ, trả file kết quả có cột lỗi |
| Q2 | Import lại cùng file thì sao? | Khóa là mã đơn của sàn; trùng thì bỏ qua, ghi "đã tồn tại" |
| Q3 | Encoding chấp nhận? | UTF-8 có hoặc không có BOM; file khác báo lỗi rõ ràng |
| Q4 | "Đơn trong ngày" theo giờ nào? | Giờ Việt Nam (+07:00), theo thời điểm đặt trên sàn, không phải thời điểm import |
| Q5 | Kho timeout thì sao? | Retry 3 lần, cách 1, 5, 15 phút, kèm mã đơn làm khóa idempotency; sau đó báo vận hành |
| Q6 | Hai người cùng import một file? | Chưa có quy tắc. PO nhận ghi vào backlog; tạm thời khóa theo mã đơn |

Q6 cho thấy giá trị của bước này: một quy tắc chưa tồn tại được phát hiện trước khi có code.

### Bước 2: test condition và case chính

| ID | Viewpoint | Test case | Dữ liệu | Kỳ vọng |
|---|---|---|---|---|
| IM-01 | Định dạng | File UTF-8 có BOM | 3 đơn, tên khách có dấu | 3 đơn, tên hiển thị đúng, cột đầu không dính ký tự BOM |
| IM-02 | Định dạng | Trường có dấu phẩy và nháy kép | Địa chỉ `"12, Lê Lợi"`, ghi chú `"Giao ""gấp"""` | Tách đúng cột (RFC 4180, mục 2) |
| IM-03 | Định dạng | Trường có xuống dòng trong nháy kép | Ghi chú 2 dòng | 1 đơn, ghi chú giữ xuống dòng |
| IM-04 | Định dạng | File Windows-1258 hoặc encoding khác | 1 đơn | Báo lỗi encoding, không tạo đơn rác |
| IM-05 | Khối lượng | 0 dòng dữ liệu (chỉ header) | | Thông báo "không có đơn", không lỗi hệ thống |
| IM-06 | Khối lượng | 5.000 dòng và 5.001 dòng | | 5.000: nhận; 5.001: từ chối cả file, nêu giới hạn |
| IM-07 | Chất lượng dòng | Dòng 3 thiếu SĐT, dòng 7 giá âm | 10 dòng | 8 đơn tạo; file kết quả nêu dòng 3, 7 và lý do; 8 + 2 = 10 |
| IM-08 | Trùng lặp | Hai dòng cùng mã đơn trong một file | | 1 đơn; dòng sau ghi "trùng trong file" |
| IM-09 | Lặp lại an toàn | Import lại file của IM-07 | | 0 đơn mới; 8 dòng "đã tồn tại", 2 dòng lỗi như cũ |
| IM-10 | Đồng thời | Hai người import cùng file, bấm cách nhau dưới 1 giây | | Tổng vẫn 8 đơn (khóa theo mã đơn) |
| SY-01 | Đồng bộ | Kho trả 201 bình thường | 1 đơn | Đơn chuyển "đã gửi kho" |
| SY-02 | Đồng bộ | Kho xử lý nhưng response quá timeout (mock trễ 40 giây) | 1 đơn | Retry kèm cùng khóa; kho chỉ có 1 phiếu xuất |
| SY-03 | Đồng bộ | Kho trả 503 bốn lần liên tiếp | | Retry đúng 3 lần theo lịch 1, 5, 15 phút; sau đó báo vận hành |
| SY-04 | Đồng bộ | Kho trả lỗi nghiệp vụ "hết hàng" | | Không retry; đơn sang trạng thái chờ xử lý |
| SY-05 | Đồng bộ | Job đồng bộ chết giữa chừng sau 30/60 đơn, chạy lại | 60 đơn | 60 phiếu xuất, không trùng |
| SY-06 | Đồng bộ | Hai instance job chạy cùng lúc | 60 đơn | 60 phiếu xuất, không trùng |
| RP-01 | Thời gian | Đơn đặt 23:59:59 và 00:00:00 ngày 1/12 giờ Việt Nam | 2 đơn | Báo cáo ngày 30/11 có đơn 1; ngày 1/12 có đơn 2 |
| RP-02 | Thời gian | Đơn đặt 6:59 sáng 1/12 giờ Việt Nam (23:59 UTC ngày 30/11) | | Thuộc ngày 1/12 (bắt lỗi cắt theo UTC) |
| RP-03 | Thời gian | Đơn đặt 30/11 nhưng import ngày 1/12 | | Thuộc ngày 30/11 theo Q4; báo cáo 30/11 thay đổi sau khi chốt, cần ghi chú cho kế toán |
| RP-04 | Đối soát | So tổng báo cáo với truy vấn độc lập | 200 đơn, 5 hủy | Khớp; đơn hủy không tính |

### Bước 3: truy vấn đối soát dùng làm oracle (minh họa)

```sql
-- Đơn trong ngày 2026-11-30 theo giờ Việt Nam, bỏ đơn hủy
SELECT COUNT(*) AS so_don, SUM(tong_tien) AS doanh_thu
FROM don_hang
WHERE thoi_diem_dat >= '2026-11-30T00:00:00+07:00'
  AND thoi_diem_dat <  '2026-12-01T00:00:00+07:00'
  AND trang_thai <> 'HUY';
```

Cú pháp so sánh thời gian có offset phụ thuộc hệ quản trị CSDL và kiểu cột; câu trên chỉ minh họa ý "cắt theo giờ Việt Nam, khoảng nửa mở".

### Bước 4: phần để cho exploratory

Không phải mọi thứ đều nên viết thành case. Charter đề xuất: "Khám phá import và đồng bộ với file xuất thật từ ba sàn khác nhau, mạng chập chờn và hai người dùng cùng lúc, để phát hiện lỗi định dạng và lỗi trùng lặp chưa có trong bộ case". Cách tổ chức phiên ở [exploratory-testing Bài 01](../exploratory-testing/01-charter-va-sbtm.md).

## Lỗi hay gặp

- **Test import chỉ bằng file tự tạo.** File thật từ khách hoặc từ hệ thống nguồn (đã ẩn dữ liệu cá nhân) bắt được BOM, dấu phân cách, ký tự đặc biệt.
- **Không hỏi chính sách dòng lỗi.** Bộ test kiểm từng định dạng nhưng bỏ qua câu hỏi nghiệp vụ lớn nhất.
- **Chỉ test job chạy thành công.** Chạy lại, chạy trùng, chết giữa chừng mới là chỗ mất tiền.
- **Oracle của báo cáo là một màn hình khác của cùng hệ thống.** Hai đầu ra có thể sai cùng nhau; cần truy vấn độc lập theo đặc tả.
- **Mốc thời gian không ghi múi giờ.** "23:59" không phải là đặc tả.
- **Nghĩ disable nút là đủ chống double submit.** Retry của client, gateway, nhiều tab vẫn tạo request thứ hai.
- **Coi timeout là thất bại.** Bên kia có thể đã xử lý xong (RFC 9110, mục 9.2.2 nói về chính tình huống kết nối đóng trước khi nhận response).
- **Không test đồng thời vì "khó tái hiện".** Công cụ API gửi song song, proxy gửi lại request, hai trình duyệt là đủ cho phần lớn case.

## Câu hỏi tự kiểm

1. Bạn được giao test tính năng import 20.000 khách hàng từ Excel. Đặc tả chỉ có danh sách cột và kiểu dữ liệu. Bạn làm gì trước khi viết test case?

<details><summary>Đáp án gợi ý</summary>

Đặt câu hỏi nghiệp vụ trước, vì chúng quyết định cấu trúc bộ test:
- **Chính sách dòng lỗi**: tất cả hoặc không gì, hay nhập phần hợp lệ? Mỗi lựa chọn có bộ case khác nhau.
- **Khóa trùng**: trùng theo trường nào? Import lại thì bỏ qua, cập nhật, hay báo lỗi?
- **Giới hạn**: bao nhiêu dòng, dung lượng bao nhiêu, xử lý đồng bộ hay nền?
- **Định dạng**: chấp nhận .xlsx, .csv, encoding nào?
- **Kết quả**: người dùng nhận gì để sửa dòng lỗi?

Xin thêm một file thật (đã ẩn dữ liệu cá nhân) từ nguồn mà khách thường dùng.

Đánh đổi: hỏi trước tốn một buổi refinement. Không hỏi thì developer tự chọn, và lựa chọn đó thường chỉ lộ ra khi khách import lại lần hai.

</details>

2. Job tính lãi chạy hằng đêm vừa bị nhân đôi kết quả sau khi vận hành chạy lại. Phân tích nguyên nhân và đề xuất test nên có từ đầu.

<details><summary>Đáp án gợi ý</summary>

**Nguyên nhân có thể**:
- Job không ghi lại tiến độ, chạy lại từ đầu.
- Không có khóa duy nhất theo (tài khoản, kỳ tính) nên ghi trùng được.
- Không có khóa chống hai instance.
- Runbook vận hành không nói cách chạy lại an toàn.

**Test nên có**:
- Chết giữa chừng ở bản ghi N rồi chạy lại.
- Hai instance cùng lúc.
- Chạy lại sau khi đã thành công.
- Mỗi lần đều đối soát bằng truy vấn: tổng lãi, số bản ghi theo kỳ.

Đây là test ở mức system và cần developer hỗ trợ cách gây lỗi ở bản ghi N. Đánh đổi: tốn công dựng; bù lại, đây là vùng sai tiền diện rộng, mức rủi ro cao nhất.

</details>

3. Khách phản ánh voucher "hết hạn trước giờ ghi". Bạn điều tra thế nào?

<details><summary>Đáp án gợi ý</summary>

Xác định ba đồng hồ: đặc tả nói giờ nào, DB lưu dạng nào (có offset hay không), server chạy múi giờ nào, app hiển thị theo giờ nào. Tái hiện với voucher hết hạn gần thời điểm hiện tại, ghi giờ server, giờ DB, giờ hiển thị.

Giả thuyết hay gặp:
- Giờ bị chuyển đổi hai lần: app đã đổi giờ Việt Nam sang UTC, server lại trừ thêm 7 giờ khi lưu: hết hạn sớm 7 giờ.
- Ngược lại, lưu giờ Việt Nam không kèm offset rồi server UTC đọc như UTC thì voucher hết hạn muộn 7 giờ; khách không phản ánh, nhưng doanh nghiệp mất tiền.
- So sánh `<` thay vì `<=` ở giây cuối.

Đề xuất: đặc tả ghi rõ múi giờ của mọi mốc; lưu UTC hoặc có offset (RFC 3339, mục 4.2); thêm case biên quanh mốc hết hạn với ba cột giờ.

</details>

4. Developer nói: "Nút Thanh toán đã disable sau khi bấm, không cần test double submit nữa." Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Disable nút chặn được một nguồn: người dùng bấm nhanh trên cùng trang. Request thứ hai vẫn có thể đến từ:
- App tự retry khi timeout.
- Người dùng làm mới trang hoặc mở hai tab.
- Gateway hoặc thư viện HTTP retry.

RFC 9110 khuyên client không tự retry request không idempotent (mục 9.2.2), nhưng không thể bảo đảm mọi client làm đúng. Nên phía server cần cơ chế như khóa idempotency.

Đề xuất bộ case nhỏ:
- Gửi song song hai request.
- Retry cùng key sau timeout.
- Cùng key, payload khác.

Gửi request song song bằng công cụ API, không cần UI. Chỉ áp dụng cho thao tác tạo tiền hoặc tạo đơn, để không đội chi phí cho mọi form.

</details>

5. Hai người dùng cùng sửa hồ sơ khách hàng, người lưu sau ghi đè người lưu trước. PO nói "hiếm lắm, bỏ qua". Bạn cân nhắc gì?

<details><summary>Đáp án gợi ý</summary>

Đánh giá rủi ro theo impact và likelihood, không theo cảm giác:
- **Likelihood**: bao nhiêu người cùng xử lý một hồ sơ? Có hàng đợi chung không?
- **Impact**: trường bị ghi đè là gì? Ghi chú nội bộ thì nhẹ. Hạn mức tín dụng, tồn kho, trạng thái phê duyệt thì nặng.

Nếu impact thấp và hiếm: chấp nhận, ghi vào risk register. Nếu có trường quan trọng: đề xuất khóa lạc quan, tức lưu kèm phiên bản và báo xung đột (ở HTTP là `If-Match` và 412, RFC 9110, mục 13.1.1, 15.5.13), ít nhất cho các trường đó.

Đưa PO một case tái hiện trong 2 phút bằng hai trình duyệt, để quyết định dựa trên thực tế. Quyết định cuối thuộc về PO.

</details>

6. Báo cáo doanh thu tháng lệch 12.000 đồng so với số kế toán tính trên 30.000 giao dịch. Developer nói "lệch nhỏ, do làm tròn, bỏ qua". Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Lệch nhỏ vẫn có thể là dấu hiệu của lỗi có hệ thống: lệch sẽ lớn dần theo khối lượng, và có thể vi phạm quy định kế toán.

**Phân tích**:
- Viết truy vấn độc lập theo đặc tả: làm tròn từng dòng hay làm tròn tổng?
- Đơn hủy hoặc hoàn một phần tính thế nào?
- Có giao dịch nằm ở ranh giới ngày theo múi giờ không?
- Chia nhỏ theo ngày để khoanh vùng ngày lệch.

Nếu đúng là do quy tắc làm tròn: cần kế toán và PO chốt quy tắc, ghi vào đặc tả, thêm case. "Bỏ qua" chỉ hợp lệ khi người chịu trách nhiệm số liệu đã chấp nhận.

</details>

7. Đối tác kho không cho gây lỗi trên sandbox của họ. Làm sao test các case timeout và gửi trùng?

<details><summary>Đáp án gợi ý</summary>

Dùng mock hoặc service virtualization. Syllabus liệt kê stub, simulator, service virtualization là test environment item (mục 1.4.3). Mock cấu hình được: trễ 40 giây, trả 503 N lần, trả lỗi nghiệp vụ, nhận cùng request hai lần.

Trên sandbox thật, chỉ chạy luồng chính và vài lỗi đối tác cho phép.

Đánh đổi: mock chỉ đúng bằng hiểu biết của mình về hành vi đối tác. Cần đối chiếu tài liệu đối tác và xác nhận một số hành vi quan trọng với họ, ví dụ họ có chống trùng theo mã đơn không. Ghi rõ trong báo cáo phần nào chỉ test trên mock, như một rủi ro còn lại.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.3, 2.2.1: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- IETF, RFC 9110 *HTTP Semantics*, mục 9.2.2, 13.1.1, 15.5.10, 15.5.13: https://www.rfc-editor.org/rfc/rfc9110
- IETF, *The Idempotency-Key HTTP Header Field*, draft-ietf-httpapi-idempotency-key-header-09 (Internet-Draft, chưa phải RFC): https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- IETF, RFC 4180 *Common Format and MIME Type for CSV Files*, mục 2: https://www.rfc-editor.org/rfc/rfc4180
- IETF, RFC 3339 *Date and Time on the Internet: Timestamps*, mục 4.2: https://www.rfc-editor.org/rfc/rfc3339
- IANA tz database, tệp `asia` (vùng `Asia/Ho_Chi_Minh`) và `northamerica` (quy tắc `US`), bản trên kho mã nguồn của dự án tz: https://github.com/eggert/tz
