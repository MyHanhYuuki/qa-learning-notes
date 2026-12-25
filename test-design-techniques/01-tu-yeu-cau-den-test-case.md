# Bài 01: Từ yêu cầu đến test case

Bài này đi qua toàn bộ đường "băm case": đọc test basis, đặt câu hỏi về chỗ hở, rút ra viewpoint và test condition, chọn kỹ thuật cho từng condition, rồi viết test case ở độ chi tiết phù hợp và giữ traceability về yêu cầu.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Test analysis và test design

ISTQB CTFL v4.0.1, mục 1.4.1, tách hai hoạt động:

| Hoạt động | Trả lời câu hỏi | Việc chính | Work product (mục 1.4.3) |
|---|---|---|---|
| Test analysis | "Test cái gì?" theo tiêu chí coverage đo được | Phân tích test basis để tìm testable feature; định nghĩa và ưu tiên test condition theo rủi ro; đánh giá test basis để tìm defect và đánh giá testability | Test condition (có ưu tiên), ví dụ acceptance criteria; defect report về test basis |
| Test design | "Test thế nào?" | Triển khai test condition thành test case; xác định coverage item làm cơ sở chọn input; xác định yêu cầu test data, môi trường, công cụ | Test case (có ưu tiên), test charter, coverage item, yêu cầu test data và môi trường |

Syllabus (mục 4.1) nói test technique hỗ trợ cả hai: định nghĩa test condition, xác định coverage item, xác định test data. Kỹ thuật không chỉ dùng ở bước viết case.

### Chuỗi từ test basis đến test case

```mermaid
flowchart LR
    B["Test basis<br/>(story, AC, đặc tả, thiết kế)"] --> Q["Câu hỏi về chỗ hở<br/>(defect của test basis)"]
    Q --> B
    B --> V["Viewpoint<br/>(góc nhìn kiểm thử)"]
    V --> C["Test condition<br/>(có ưu tiên theo rủi ro)"]
    C --> K["Chọn kỹ thuật<br/>cho từng condition"]
    K --> I["Coverage item<br/>(partition, biên, cột, transition)"]
    I --> T["Test case<br/>(precondition, data, bước, expected)"]
    T -. "traceability" .-> B
```

Viewpoint là thuật ngữ quen dùng ở các đội làm việc với khách hàng Nhật (観点, kanten): danh sách góc nhìn cần kiểm, đứng giữa yêu cầu và test condition. Syllabus CTFL không có thuật ngữ này; cách dùng ở đây là nhận định.

### Phân tích test basis: đọc để tìm chỗ hở

Mục 1.4.1 yêu cầu đánh giá test basis để tìm defect và đánh giá testability. Trong thực tế, đây là lúc đặt câu hỏi. Bảng câu hỏi gợi ý (nhận định, đúc kết từ các loại defect yêu cầu hay gặp):

| Nhóm câu hỏi | Ví dụ câu hỏi |
|---|---|
| Biên và đơn vị | "Tối thiểu 200.000 đ" là lớn hơn hay lớn hơn hoặc bằng? Tính trước hay sau phí ship? |
| Thời gian | Hết hạn lúc 23:59:59 theo múi giờ nào? Đơn tạo trước hạn, thanh toán sau hạn thì sao? |
| Làm tròn | Giảm 10% của 199.995 đ thì làm tròn lên, xuống hay gần nhất? |
| Trạng thái và vòng đời | Lượt dùng bị trừ lúc áp mã hay lúc đặt hàng thành công? Hủy đơn có trả lượt không? |
| Đồng thời | Hai người cùng dùng lượt cuối cùng thì sao? |
| Kết hợp | Có áp chung với giá flash sale, với voucher freeship không? |
| Lỗi và thông báo | Mỗi tình huống lỗi hiển thị thông báo gì? Có cần phân biệt "hết hạn" và "không tồn tại" không? |
| Quyền và vai trò | Khách chưa đăng nhập có thấy ô nhập mã không? |
| Non-functional | Áp mã phải phản hồi trong bao lâu? Có chống dò mã (brute force) không? |

Mỗi câu hỏi chưa có câu trả lời là một defect tiềm năng trong test basis. Ghi lại, gửi PO hoặc BA, và ghi rõ giả định nếu phải viết case trước khi có câu trả lời.

### Viewpoint và test condition

Test condition là một khía cạnh có thể kiểm chứng của test basis (mục 1.4.1, 1.4.3). Syllabus nêu acceptance criteria có thể xem là test condition (mục 4.5.2) và test objective trong charter có thể xem là test condition mức cao (mục 4.4.2).

Một cách tách viewpoint có hệ thống (nhận định):

| Nhóm viewpoint | Câu hỏi dẫn |
|---|---|
| Chức năng chính (happy path) | Luồng đúng làm ra kết quả đúng chưa? |
| Quy tắc nghiệp vụ | Mỗi quy tắc, mỗi tổ hợp điều kiện cho kết quả gì? |
| Dữ liệu đầu vào | Từng trường: hợp lệ, không hợp lệ, biên, định dạng? |
| Trạng thái | Đối tượng có vòng đời không? Sự kiện nào hợp lệ ở trạng thái nào? |
| Giao diện và thông báo | Hiển thị, thông báo lỗi, trạng thái nút? |
| Tích hợp | Hệ thống ngoài trả lỗi, chậm, trùng thì sao? |
| Non-functional | Hiệu năng, bảo mật, khả năng dùng trong phạm vi story? |

### Chọn kỹ thuật cho từng condition

Không chọn một kỹ thuật cho cả tính năng. Mỗi condition có "hình dạng" riêng:

| Hình dạng của condition | Kỹ thuật phù hợp | Mục syllabus | Bài |
|---|---|---|---|
| Một trường có miền giá trị, xử lý theo nhóm | Equivalence partitioning | 4.2.1 | [Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md) |
| Miền có thứ tự, có ngưỡng | Boundary value analysis | 4.2.2 | [Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md) |
| Nhiều điều kiện kết hợp cho kết quả khác nhau | Decision table | 4.2.3 | [Bài 03](03-bang-quyet-dinh-va-cay-phan-loai.md) |
| Đối tượng có vòng đời, kết quả phụ thuộc lịch sử | State transition | 4.2.4 | [Bài 04](04-chuyen-trang-thai-va-luong-nghiep-vu.md) |
| Nhiều tham số cấu hình độc lập | Pairwise (ngoài CTFL) | | [Bài 05](05-pairwise-va-to-hop.md) |
| Yêu cầu mơ hồ, rủi ro chưa rõ | Error guessing, exploratory, checklist | 4.4 | [Bài 06](06-ky-thuat-dua-tren-kinh-nghiem.md) |
| Cần đo phần code đã chạy | Statement, branch coverage | 4.3 | [Bài 07](07-hop-trang-statement-branch.md) |

### Độ chi tiết của test case

CTFL v4.0.1 không định nghĩa "high-level" và "low-level test case"; hai khái niệm dưới đây là cách gọi phổ biến trong ngành (nhận định):

| Tiêu chí | High-level (logical) test case | Low-level (concrete) test case |
|---|---|---|
| Dữ liệu | Mô tả theo partition: "đơn dưới mức tối thiểu" | Giá trị cụ thể: "tạm tính 199.000 đ" |
| Bước | Ý định: "áp mã cho đơn" | Từng thao tác, từng màn hình |
| Hợp khi | Tester có kinh nghiệm, yêu cầu còn thay đổi, test thăm dò kèm theo | Người chạy mới, audit, tự động hóa, lĩnh vực có quy định |
| Rủi ro | Hai người chạy ra hai kết quả khác nhau | Chi phí bảo trì cao khi UI đổi |

Senior thường viết high-level trước để rà coverage với PO, rồi chỉ làm concrete những case cần lặp lại chính xác hoặc sẽ tự động hóa.

### Các thành phần của một test case

| Thành phần | Viết tốt | Viết kém |
|---|---|---|
| Tên (title) | Nêu điều kiện và kết quả: "Đơn 199.999 đ, mã SALE10: từ chối, báo chưa đạt tối thiểu" | "Test voucher 3" |
| Precondition | Trạng thái cần có, kiểm chứng được: "Tài khoản A chưa dùng SALE10; SALE10 còn lượt" | "Hệ thống sẵn sàng" |
| Test data | Giá trị cụ thể hoặc partition, nêu lý do chọn (biên nào) | Bỏ trống, để người chạy tự chọn |
| Bước | Ngắn, mỗi bước một hành động | Gộp nhiều hành động, lẫn expected vào bước |
| Expected result | Quan sát được và đủ: số tiền, thông báo, trạng thái dữ liệu (postcondition) | "Hệ thống hoạt động đúng" |
| Trace | ID yêu cầu, AC, rủi ro | Không có |
| Ưu tiên | Theo rủi ro hoặc yêu cầu (mục 5.1.5) | Tất cả "High" |

Syllabus nhấn mạnh test case trong ATDD nên có precondition, input và postcondition, viết bằng ngôn ngữ các bên hiểu được (mục 4.5.3). Expected result phải xác định trước khi chạy; thực thi là so actual với expected (mục 1.4.1).

### Traceability

Mục 1.4.4: duy trì traceability giữa phần tử test basis, testware (test condition, rủi ro, test case), kết quả test và defect. Lợi ích syllabus nêu:

| Lợi ích | Ví dụ |
|---|---|
| Đánh giá coverage | Trace test case về yêu cầu để biết yêu cầu nào chưa có case |
| Đánh giá rủi ro còn lại | Trace kết quả test về rủi ro để biết rủi ro nào chưa giảm |
| Phân tích tác động của thay đổi | Yêu cầu đổi thì biết case nào phải sửa |
| Audit, IT governance | Chứng minh đã test yêu cầu bắt buộc |
| Báo cáo dễ hiểu | Báo cáo theo trạng thái yêu cầu, không chỉ theo số case |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Đặt câu hỏi sớm rẻ hơn viết case nhanh

**Tình huống minh họa.** Tester nhận story voucher lúc 16h, sprint bắt đầu sáng hôm sau. Có hai lựa chọn: viết ngay 40 case dựa trên cách hiểu của mình, hoặc gửi 9 câu hỏi cho PO và chỉ viết case cho phần đã rõ.

Senior chọn cách thứ hai, nhưng không đứng chờ: gửi câu hỏi, đánh dấu giả định vào từng case phụ thuộc ("Giả định GA-02: tính trên tạm tính trước phí ship"), viết trước phần không phụ thuộc giả định. Khi PO trả lời khác giả định, chỉ cần sửa các case gắn nhãn GA-02. Viết 40 case trên cách hiểu sai rồi sửa lại tốn hơn nhiều so với 15 phút hỏi.

### 2. Số lượng case không phải thước đo

**Tình huống minh họa.** Hai tester cùng băm một story. Người A có 85 case, người B có 32 case. Quản lý khen người A "chi tiết hơn". Rà lại: 50 case của A là cùng một partition với giá trị khác nhau (100.000 đ, 120.000 đ, 150.000 đ...), trong khi A bỏ sót tình huống hủy đơn trả lượt. B có ít case hơn nhưng phủ đủ partition, biên, các cột bảng quyết định và hai transition trạng thái.

Senior báo coverage theo coverage item (partition, biên, cột, transition, rủi ro), không theo số case. Mục 4.2.1 nói rõ: một giá trị trong partition là đủ đại diện.

### 3. Traceability vừa đủ

**Tình huống minh họa.** Dự án khách hàng yêu cầu ma trận traceability. Đội làm một bảng tính 1.200 dòng, cập nhật bằng tay mỗi sprint; sau ba sprint, không ai tin bảng nữa vì lệch với hệ thống quản lý test.

Senior giữ traceability ở mức có thể bảo trì: mỗi test case có trường "Yêu cầu" (ID story, AC) và "Rủi ro" trong công cụ quản lý test; ma trận được xuất tự động từ đó. Trace đến từng AC là đủ cho đa số dự án; trace đến từng câu trong đặc tả chỉ khi lĩnh vực có quy định bắt buộc.

### 4. Không viết vượt ra ngoài story, nhưng ghi lại rủi ro ngoài phạm vi

Syllabus nói test case trong ATDD phải phủ mọi đặc điểm của story và không vượt ra ngoài story (mục 4.5.3). Khi tester thấy rủi ro ngoài phạm vi (ví dụ chống dò mã voucher), senior không lặng lẽ thêm case vào story, mà ghi rủi ro, đề xuất story hoặc test charter riêng, để PO quyết định.

## Ví dụ: tính năng "Áp mã voucher khi thanh toán"

Bối cảnh giả định: sàn thương mại điện tử "Shop A".

### User story và acceptance criteria

> Là khách hàng đã đăng nhập, tôi muốn nhập mã voucher ở trang thanh toán để được giảm giá đơn hàng.

| AC | Nội dung |
|---|---|
| AC1 | Nhập mã hợp lệ: hiển thị số tiền giảm, tổng thanh toán cập nhật ngay |
| AC2 | Mã SALE10 giảm 10% tạm tính, tối đa 50.000 đ |
| AC3 | Đơn phải có tạm tính tối thiểu 200.000 đ; chưa đạt thì báo "Đơn chưa đạt giá trị tối thiểu 200.000 đ" |
| AC4 | Mỗi tài khoản dùng SALE10 một lần; mã hết hạn (sau 23:59:59 ngày 31/12/2026) hoặc hết lượt thì báo lỗi tương ứng |
| AC5 | Mỗi đơn chỉ áp một mã giảm giá đơn hàng |

### Câu hỏi gửi PO và câu trả lời (giả định)

| ID | Câu hỏi | Trả lời |
|---|---|---|
| Q1 | Tạm tính đã trừ giá flash sale chưa, có gồm phí ship không? | Sau giá flash sale, trước phí ship |
| Q2 | Tối thiểu 200.000 đ là ≥ hay >? | ≥ 200.000 đ |
| Q3 | Số tiền giảm lẻ làm tròn thế nào? | Làm tròn xuống đến đồng |
| Q4 | Hạn theo giờ nào? | Giờ Việt Nam (UTC+7), xét tại thời điểm đặt hàng |
| Q5 | Lượt dùng bị trừ khi nào? Hủy đơn có trả lượt không? | Trừ khi đặt hàng thành công; hủy trước khi giao thì trả lượt |
| Q6 | Mã có phân biệt hoa thường, có bỏ khoảng trắng đầu cuối không? | Không phân biệt hoa thường; bỏ khoảng trắng đầu cuối |
| Q7 | Sau khi áp mã, khách sửa giỏ làm tạm tính dưới 200.000 đ thì sao? | Tự gỡ mã, báo lý do |

Q7 là câu hỏi mà AC ban đầu không có; nó sinh ra một viewpoint mới.

### Viewpoint và test condition

| ID | Viewpoint | Test condition | Kỹ thuật | Trace | Rủi ro |
|---|---|---|---|---|---|
| VP-01 | Quy tắc nghiệp vụ | Số tiền giảm = min(10% tạm tính, 50.000 đ), làm tròn xuống | EP + BVA trên tạm tính (ngưỡng trần 500.000 đ) | AC2, Q3 | Cao (tiền) |
| VP-02 | Dữ liệu đầu vào | Ngưỡng tối thiểu 200.000 đ | BVA 2-value | AC3, Q2 | Cao |
| VP-03 | Dữ liệu đầu vào | Định dạng mã: hoa thường, khoảng trắng, mã không tồn tại | EP | Q6 | Trung bình |
| VP-04 | Thời gian | Hạn dùng theo UTC+7 | BVA trên thời điểm | AC4, Q4 | Cao |
| VP-05 | Trạng thái | Vòng đời lượt dùng: chưa dùng → đã dùng → (hủy) chưa dùng | State transition | AC4, Q5 | Cao |
| VP-06 | Quy tắc kết hợp | Một mã mỗi đơn; áp mã thứ hai | Decision table (nhỏ) | AC5 | Trung bình |
| VP-07 | Thay đổi sau khi áp | Sửa giỏ làm tạm tính dưới ngưỡng | Error guessing | Q7 | Trung bình |
| VP-08 | Giao diện | Tổng thanh toán cập nhật, thông báo đúng nội dung | Checklist | AC1, AC3 | Thấp |

### Coverage item cho VP-01 và VP-02

Tạm tính là số nguyên đồng. Hai ranh giới: tối thiểu 200.000 đ (VP-02), và điểm 10% chạm trần 50.000 đ là 500.000 đ (VP-01).

| Partition tạm tính | Kết quả mong đợi | Giá trị biên (2-value) |
|---|---|---|
| P1: < 200.000 | Từ chối | 199.999 |
| P2: 200.000 – 500.000 | Giảm 10%, làm tròn xuống | 200.000; 500.000 |
| P3: > 500.000 | Giảm 50.000 | 500.001 |

Thêm một giá trị kiểm làm tròn: 234.567 đ, 10% = 23.456,7 đ, làm tròn xuống thành 23.456 đ.

### Bảng test case (trích)

| ID | Tên | Precondition | Data | Expected | Trace | Ưu tiên |
|---|---|---|---|---|---|---|
| TC-01 | Tạm tính 199.999 đ: từ chối, báo chưa đạt tối thiểu | Tài khoản chưa dùng SALE10; mã còn lượt, còn hạn | Tạm tính 199.999 | Thông báo AC3; giảm 0 đ; tổng không đổi | AC3, VP-02 | Cao |
| TC-02 | Tạm tính 200.000 đ: giảm 20.000 đ | Như TC-01 | 200.000 | Giảm 20.000; tổng = 200.000 + ship − 20.000 | AC2, AC3 | Cao |
| TC-03 | Tạm tính 500.000 đ: giảm đúng 50.000 đ | Như TC-01 | 500.000 | Giảm 50.000 | AC2, VP-01 | Cao |
| TC-04 | Tạm tính 500.001 đ: giảm bị chặn ở 50.000 đ | Như TC-01 | 500.001 | Giảm 50.000 (không phải 50.000,1) | AC2, VP-01 | Cao |
| TC-05 | Làm tròn xuống: 234.567 đ giảm 23.456 đ | Như TC-01 | 234.567 | Giảm 23.456 | Q3 | Cao |
| TC-06 | Mã viết thường có khoảng trắng " sale10 " được chấp nhận | Như TC-01 | " sale10 ", tạm tính 300.000 | Giảm 30.000 | Q6, VP-03 | Trung bình |
| TC-07 | Mã không tồn tại bị từ chối | Tài khoản đăng nhập | "SALE11" | Báo mã không hợp lệ; tổng không đổi | VP-03 | Trung bình |
| TC-08 | Đặt hàng lúc 23:59:59 ngày 31/12/2026 (UTC+7): được áp | Đồng hồ môi trường test chỉnh được | Thời điểm đặt 23:59:59 | Đơn thành công, có giảm | AC4, Q4 | Cao |
| TC-09 | Đặt hàng lúc 00:00:00 ngày 01/01/2027 (UTC+7): bị từ chối | Như TC-08 | 00:00:00 | Báo mã hết hạn | AC4, Q4 | Cao |
| TC-10 | Dùng lần hai sau khi đặt hàng thành công: bị từ chối | Tài khoản đã đặt 1 đơn với SALE10 | Tạm tính 300.000 | Báo đã dùng mã | AC4, VP-05 | Cao |
| TC-11 | Hủy đơn trước giao: dùng lại được | Đơn có SALE10 ở trạng thái "Chờ giao" | Hủy đơn rồi áp lại | Áp thành công | Q5, VP-05 | Cao |
| TC-12 | Áp mã giảm giá thứ hai: mã thứ nhất bị thay hoặc bị chặn theo quy tắc | Đơn đã áp SALE10 | Mã giảm giá khác hợp lệ | Chỉ một mã có hiệu lực, thông báo rõ | AC5, VP-06 | Trung bình |
| TC-13 | Sửa giỏ làm tạm tính còn 150.000 đ: mã tự gỡ | Đơn đã áp SALE10, tạm tính 250.000 | Xóa một sản phẩm | Mã bị gỡ, thông báo lý do, tổng cập nhật | Q7, VP-07 | Trung bình |

Rà coverage: 3/3 partition tạm tính, 4/4 giá trị biên 2-value, 2/2 biên thời gian, 2 transition của vòng đời lượt dùng (dùng, hủy trả lượt) và 1 sự kiện không hợp lệ (dùng lần hai). TC-12 còn mơ hồ ("thay hoặc chặn"): đây là dấu hiệu AC5 cần một câu hỏi nữa cho PO, không nên để test case gánh sự mơ hồ.

Bài luyện cùng dạng: [Kata 01](../test-design-katas/kata-01-phan-vung-tuong-duong-gia-tri-bien.md) (EP, BVA) và [Kata 02](../test-design-katas/kata-02-bang-quyet-dinh.md) (bảng quyết định).

## Lỗi hay gặp

- **Viết case ngay từ AC mà không hỏi.** Mỗi chỗ mơ hồ thành hai cách hiểu, một trong số đó sai; defect của test basis bị đẩy sang giai đoạn chạy test (mục 1.4.1).
- **Một test condition gom quá nhiều thứ.** "Kiểm tra voucher" không phải condition; không đo được coverage.
- **Chọn một kỹ thuật cho cả tính năng.** Mỗi condition có hình dạng riêng; bảng quyết định cho quy tắc kết hợp, BVA cho ngưỡng.
- **Expected result chung chung.** "Hiển thị đúng" không so sánh được; phải nêu số tiền, nội dung thông báo, trạng thái dữ liệu.
- **Precondition không kiểm chứng được.** "Dữ liệu sẵn sàng" khiến case không lặp lại được.
- **Đếm case thay vì đếm coverage item.** Nhiều case cùng partition không tăng coverage (mục 4.2.1).
- **Bỏ qua postcondition.** Áp mã thành công nhưng lượt dùng không bị trừ là defect chỉ thấy khi kiểm dữ liệu sau bước cuối.
- **Traceability làm bằng tay, tách khỏi công cụ.** Bảng lệch thực tế sau vài sprint và mất giá trị (nhận định).

## Câu hỏi tự kiểm

1. Story đến muộn, sprint bắt đầu sáng mai, PO nghỉ phép đến thứ Tư. Có 6 câu hỏi chưa ai trả lời. Bạn làm gì với bộ test case?

<details><summary>Đáp án gợi ý</summary>

Không chờ, cũng không đoán âm thầm.

- Gửi câu hỏi cho người thay PO (BA, tech lead) và ghi vào ticket để có vết.
- Với mỗi câu hỏi, ghi một giả định có ID (GA-01...) và gắn vào các case phụ thuộc.
- Viết trước các case không phụ thuộc giả định; case phụ thuộc chỉ viết ở mức high-level để sửa rẻ.
- Báo rủi ro trong daily: "6 câu hỏi mở, ảnh hưởng 14 case, gồm 3 rủi ro cao về tiền".

Đánh đổi: chậm hơn một chút lúc đầu, nhưng khi PO trả lời khác giả định thì chỉ sửa đúng nhóm case liên quan. Đánh giá test basis để tìm defect là một phần của test analysis (mục 1.4.1).

</details>

2. Quản lý yêu cầu báo cáo "số test case đã viết" mỗi ngày làm chỉ số năng suất. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Số case dễ bị thổi phồng: nhiều giá trị trong cùng partition không thêm coverage (mục 4.2.1). Chỉ số đó khuyến khích viết nhiều case giống nhau và bỏ sót tình huống khó.

Đề xuất chỉ số thay thế:
- Coverage theo yêu cầu và AC (trace test case về yêu cầu, mục 1.4.4).
- Coverage theo coverage item của kỹ thuật: partition, biên, cột bảng quyết định, transition.
- Coverage theo rủi ro: rủi ro cao đã có case chưa.
- Số câu hỏi về test basis đã nêu và đã giải quyết.

Nếu quản lý vẫn cần một con số đơn giản, dùng "% AC đã có case và đã review" thay cho số case.

</details>

3. Đội mới có ba tester mới vào nghề và một senior. Story thay đổi gần như mỗi sprint. Nên viết test case high-level hay low-level?

<details><summary>Đáp án gợi ý</summary>

Kết hợp, tùy phần.

- Phần ổn định và rủi ro cao (tính tiền, phân quyền): low-level, có data cụ thể, để người mới chạy giống nhau và để tự động hóa sau.
- Phần UI đang thay đổi: high-level kèm checklist; low-level ở đây sẽ phải sửa mỗi sprint.
- Bù cho người mới: senior review case high-level cùng họ, ghép cặp chạy vài phiên đầu.

Đánh đổi: high-level giảm chi phí bảo trì nhưng giảm tính lặp lại; low-level ngược lại. Syllabus nêu mức chi tiết của testware phụ thuộc ngữ cảnh như kỹ năng đội, ràng buộc dự án (mục 1.4.2).

</details>

4. Trong bộ case của đồng nghiệp có case: "Tên: Kiểm tra voucher. Bước: Áp mã. Expected: Hệ thống hoạt động đúng." Bạn góp ý gì khi review?

<details><summary>Đáp án gợi ý</summary>

Case này không chạy được và không ra kết luận được:
- **Tên** không nói điều kiện và kết quả; đổi thành dạng "Tạm tính X, mã Y: kết quả Z".
- **Thiếu precondition**: trạng thái tài khoản, mã còn lượt, còn hạn.
- **Thiếu data**: tạm tính bao nhiêu, thuộc partition hoặc biên nào.
- **Expected** không quan sát được; cần số tiền giảm, tổng thanh toán, thông báo, lượt dùng sau khi đặt (postcondition).
- **Thiếu trace** về AC và rủi ro, nên không biết case phủ yêu cầu nào (mục 1.4.4).

Góp ý nên kèm một case viết lại làm mẫu, không chỉ liệt kê lỗi.

</details>

5. AC ghi "Mỗi đơn chỉ áp một mã". Tester viết TC-12 với expected "mã thứ nhất bị thay hoặc bị chặn". Có vấn đề gì không?

<details><summary>Đáp án gợi ý</summary>

Có. Expected có hai khả năng nghĩa là test oracle chưa xác định; case sẽ luôn "pass" dù hệ thống làm gì. Đây là defect của test basis (AC5 mơ hồ), không phải chi tiết của test case.

Cách xử lý: hỏi PO "áp mã thứ hai thì thay mã cũ, hay chặn và giữ mã cũ?". Trong lúc chờ, đánh dấu case ở trạng thái blocked hoặc ghi giả định. Test case không nên che sự mơ hồ của yêu cầu.

</details>

6. Dự án khách hàng yêu cầu ma trận traceability đầy đủ. Đội đang duy trì bảng tính 1.200 dòng bằng tay, lệch với công cụ quản lý test. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Đưa traceability về một nguồn: trường "Yêu cầu" và "Rủi ro" trong mỗi test case của công cụ quản lý test, defect liên kết với test case, ma trận được xuất tự động.

Chọn độ mịn vừa đủ: trace đến AC cho đa số dự án; trace đến từng câu đặc tả chỉ khi quy định bắt buộc. Giải thích với khách hàng bằng lợi ích syllabus nêu (mục 1.4.4): coverage, rủi ro còn lại, phân tích tác động, audit. Ma trận lệch thực tế còn nguy hiểm hơn không có ma trận vì tạo niềm tin sai (nhận định).

</details>

7. Trong lúc băm case voucher, bạn nhận ra không có gì ngăn người dùng thử hàng nghìn mã liên tục để dò mã hợp lệ. Story không nhắc đến. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không lặng lẽ thêm case vào story: syllabus nói test case không nên vượt ra ngoài story (mục 4.5.3), và nếu story không có yêu cầu thì không có expected result để so.

Ghi rủi ro bảo mật vào risk register, báo PO kèm mức impact, đề xuất story hoặc yêu cầu non-functional riêng (giới hạn số lần thử), và một test charter thăm dò cho phần này. PO quyết định ưu tiên; tester cung cấp thông tin để ra quyết định.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1 (test analysis, test design), 1.4.2 (bối cảnh), 1.4.3 (testware), 1.4.4 (traceability), 4.1, 4.2.1, 4.4.2, 4.5.2, 4.5.3, 5.1.5: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
- Nhận định (không có trong syllabus): thuật ngữ viewpoint, cách phân loại high-level và low-level test case, bảng câu hỏi phân tích test basis.
