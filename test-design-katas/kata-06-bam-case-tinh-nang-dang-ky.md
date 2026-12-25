# Kata 06: Băm case trọn một tính năng: đăng ký tài khoản có OTP

Bài luyện băm case cho cả một tính năng thay vì một quy tắc riêng lẻ: đọc đặc tả đăng ký bằng số điện thoại có OTP, đặt câu hỏi làm rõ, rút test condition, phối hợp nhiều kỹ thuật, xếp ưu tiên và ước lượng số test case cùng công sức.

- **Cấp độ**: nâng cao
- **Loại**: kata
- **Kỹ thuật**: phân vùng tương đương, giá trị biên, bảng quyết định gộp cột, chuyển trạng thái, error guessing theo checklist bảo mật, ưu tiên theo rủi ro, ước lượng three-point
- **Thời gian gợi ý**: 60–90 phút
- **Cập nhật**: 2026-12-25

## Đề bài

Ứng dụng thương mại điện tử giả định "Chợ Xanh" thêm tính năng đăng ký tài khoản bằng số điện thoại. Đặc tả PO gửi:

| Mã | Quy tắc |
|---|---|
| R1 | Số điện thoại di động Việt Nam: 10 chữ số, bắt đầu bằng `03`, `05`, `07`, `08` hoặc `09`; được nhập dạng `+84` thay cho số `0` đầu; khoảng trắng bị bỏ trước khi kiểm |
| R2 | Mật khẩu dài 8–64 ký tự, không nằm trong danh sách mật khẩu phổ biến; không bắt buộc chữ hoa, chữ số hay ký tự đặc biệt |
| R3 | Tên hiển thị dài 2–30 ký tự, cho phép tiếng Việt có dấu |
| R4 | Phải tích ô đồng ý điều khoản |
| R5 | Bấm "Đăng ký" với dữ liệu hợp lệ thì hệ thống gửi OTP 6 chữ số qua SMS và chuyển sang màn hình nhập OTP; tài khoản chưa được tạo |
| R6 | OTP có hiệu lực 5 phút và chỉ dùng được một lần |
| R7 | Được gửi lại OTP sau 60 giây kể từ lần gửi trước; mã mới làm mã cũ mất hiệu lực; tối đa 5 lần gửi cho mỗi số trong 24 giờ |
| R8 | Nhập sai OTP 5 lần liên tiếp thì khóa xác minh của số đó 30 phút; gửi mã mới không đặt lại bộ đếm lần sai |
| R9 | Nhập đúng OTP thì tạo tài khoản và đăng nhập luôn |

## Giả định

- Môi trường test có SMS stub: xem được mã đã gửi, giả lập được lỗi gửi SMS.
- Có thể chỉnh đồng hồ của dịch vụ OTP hoặc cấu hình thời hạn trên staging; nếu không có, phần ước lượng phải tính cả thời gian chờ thật.
- Phần "Đã đăng nhập" sau bước R9 đã được test ở tính năng đăng nhập, ở đây chỉ kiểm có phiên đăng nhập.
- Tester có quyền gọi API đăng ký trực tiếp (không qua giao diện) trên staging.

## Nhiệm vụ

1. Viết các câu hỏi làm rõ gửi PO. Mỗi câu nêu chỗ hở và một đề xuất.
2. Liệt kê test condition, mỗi condition trace về quy tắc và gắn mức rủi ro.
3. Chọn kỹ thuật cho từng nhóm condition, rồi thiết kế bộ test case.
4. Xếp ưu tiên P1, P2, P3 và giải thích tiêu chí.
5. Ước lượng số test case và công chạy test cho lần đầu, kèm giả định.

Làm xong hết rồi mới đọc phần lời giải.

---

## Lời giải

### 1. Câu hỏi làm rõ

Đặc tả có chín quy tắc rõ ràng, nhưng còn nhiều chỗ hở ở ngoại lệ, đồng thời và bảo mật. Câu trả lời bên dưới là giả định để làm tiếp bài.

| # | Chỗ hở | Câu hỏi và đề xuất | Trả lời (giả định) |
|---|---|---|---|
| Q1 | Số đã có tài khoản | Báo "Số đã được đăng ký" hay xử lý như bình thường? Đề xuất: màn hình vẫn báo đã gửi mã, SMS gửi nội dung "Số này đã có tài khoản", để không lộ số nào đã đăng ký (OWASP khuyến nghị thông báo chung khi tạo tài khoản) | Theo đề xuất |
| Q2 | Phạm vi bộ đếm | 5 lần sai và 5 lần gửi tính theo số điện thoại, theo thiết bị hay theo phiên? | Theo số điện thoại (đã chuẩn hóa) |
| Q3 | Lần gửi đầu | Lần gửi đầu có tính vào 5 lần/24 giờ không? | Có |
| Q4 | Biên thời hạn | "Hiệu lực 5 phút" là gửi lên trước giây thứ 300, hay tới hết giây 300? | Hợp lệ khi gửi lên trước 300 giây kể từ lúc tạo mã |
| Q5 | Gửi SMS lỗi | Gateway lỗi thì có tính lượt gửi và tính mốc 60 giây không? | Không tính lượt, cho thử lại ngay |
| Q6 | OTP sai định dạng | Nhập 5 chữ số hoặc có chữ cái có tính là một lần sai không? | Không; chặn ở client, nút xác nhận bị vô hiệu |
| Q7 | Chuẩn hóa số | `0912...` và `+84912...` có là cùng một số cho kiểm trùng và bộ đếm không? | Có, lưu dạng `+84` |
| Q8 | Mật khẩu | Có cắt khoảng trắng đầu cuối không? Độ dài tính theo byte hay ký tự? | Không cắt; tính theo ký tự Unicode |
| Q9 | Đồng thời | Hai thiết bị cùng đăng ký một số gần như cùng lúc? | Chỉ một tài khoản được tạo; bên xác minh sau nhận thông báo số đã có tài khoản |
| Q10 | Bỏ dở | Đóng app ở màn hình OTP rồi đăng ký lại cùng số thì bộ đếm có giữ không? | Giữ nguyên |
| Q11 | Phạm vi | Lọc từ cấm trong tên hiển thị? | Ngoài phạm vi story này |

Q1 và Q2 thay đổi kết quả mong đợi của nhiều case nhất; nếu chỉ hỏi được hai câu trước khi sprint bắt đầu, senior hỏi hai câu này trước.

### 2. Test condition

| ID | Test condition | Quy tắc | Rủi ro |
|---|---|---|---|
| TCo-01 | Kiểm định dạng số điện thoại | R1, Q7 | Trung bình |
| TCo-02 | Kiểm độ dài và danh sách cấm của mật khẩu | R2, Q8 | Trung bình |
| TCo-03 | Kiểm độ dài tên hiển thị | R3 | Thấp |
| TCo-04 | Chỉ gửi OTP khi mọi trường hợp lệ và đã đồng ý điều khoản | R4, R5 | Trung bình |
| TCo-05 | Luồng chính: gửi OTP, nhập đúng, tạo tài khoản, đăng nhập | R5, R9 | Cao |
| TCo-06 | Thời hạn OTP | R6, Q4 | Cao |
| TCo-07 | OTP dùng một lần, mã cũ mất hiệu lực khi gửi lại | R6, R7 | Cao |
| TCo-08 | Khoảng chờ và giới hạn số lần gửi lại | R7, Q3, Q5 | Cao (chi phí SMS, spam) |
| TCo-09 | Khóa sau 5 lần sai, không đặt lại khi gửi mã mới | R8 | Cao (dò mã) |
| TCo-10 | Số đã có tài khoản không bị lộ | Q1 | Cao (dò tài khoản) |
| TCo-11 | Không tạo trùng khi bấm nhiều lần hoặc đồng thời | Q9 | Cao |
| TCo-12 | Xử lý lỗi gửi SMS | Q5 | Trung bình |
| TCo-13 | Kiểm soát phía server, không chỉ phía giao diện | R7, R8 | Cao |

### 3. Kỹ thuật cho từng nhóm

| Nhóm condition | Kỹ thuật | Lý do |
|---|---|---|
| TCo-01, 02, 03 | Phân vùng tương đương và giá trị biên 2-value | Trường có miền giá trị và biên độ dài rõ ràng; cách làm như [Kata 01](kata-01-phan-vung-tuong-duong-gia-tri-bien.md) |
| TCo-04 | Bảng quyết định, gộp cột | Bốn điều kiện, chỉ một tổ hợp cho phép gửi OTP; như [Kata 02](kata-02-bang-quyet-dinh.md) |
| TCo-05 đến 09 | Chuyển trạng thái, kết hợp giá trị biên cho thời gian và số lần | Phiên xác minh có trạng thái và sự kiện rõ; như [Kata 03](kata-03-chuyen-trang-thai.md) |
| TCo-10 đến 13 | Error guessing theo checklist bảo mật và đồng thời | Rủi ro không lộ ra từ đặc tả chức năng; dựa vào kinh nghiệm về cách phần mềm hay hỏng (CTFL 4.4.1, 4.4.3) |

Bảng quyết định cho TCo-04 (Đ là đúng, S là sai, "–" là không quan trọng):

| Điều kiện | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|
| Số điện thoại hợp lệ | Đ | S | Đ | Đ | Đ |
| Mật khẩu hợp lệ | Đ | – | S | Đ | Đ |
| Tên hiển thị hợp lệ | Đ | – | – | S | Đ |
| Đã đồng ý điều khoản | Đ | – | – | – | S |
| **Gửi OTP** | Có | Không | Không | Không | Không |

16 tổ hợp gộp còn 5 cột: một cột gửi OTP và bốn cột cho mỗi điều kiện sai. Cột C2 đến C4 trùng với case biên sai của từng trường nên không cần thêm case riêng; chỉ C5 cần case riêng (A19 bên dưới).

Mô hình trạng thái của phiên xác minh cho một số điện thoại:

```mermaid
stateDiagram-v2
    state "Chờ nhập OTP" as Cho
    state "Mã hết hạn" as HetHan
    state "Bị khóa" as Khoa
    state "Đã tạo tài khoản" as Xong

    [*] --> Cho : gửi mã [còn lượt gửi]
    Cho --> Cho : nhập sai [dưới 5 lần sai]
    Cho --> Cho : gửi lại [đủ 60 giây, còn lượt] / mã cũ mất hiệu lực
    Cho --> Khoa : nhập sai lần thứ 5
    Cho --> HetHan : đủ 300 giây
    HetHan --> Cho : gửi lại [còn lượt]
    Cho --> Xong : nhập đúng [dưới 300 giây]
    Khoa --> [*] : hết 30 phút
    Xong --> [*]
```

### 4. Bộ test case

Ưu tiên theo rủi ro (tiêu chí ở mục 5): **P1** là luồng chính, tiền (chi phí SMS) và bảo mật; **P2** là quy tắc chính còn lại; **P3** là biên của trường rủi ro thấp.

**Nhóm A: dữ liệu form (TCo-01 đến 04)**

| ID | Dữ liệu | Kết quả mong đợi | Ưu tiên |
|---|---|---|---|
| A01 | `0912345678` | Hợp lệ | P1 (dùng trong luồng chính) |
| A02 | `+84912345678` | Hợp lệ, lưu `+84912345678` | P2 |
| A03 | `0912 345 678` | Hợp lệ sau khi bỏ khoảng trắng | P3 |
| A04 | `091234567` (9 chữ số) | Báo lỗi, không gửi OTP | P2 |
| A05 | `09123456789` (11 chữ số) | Báo lỗi | P2 |
| A06 | `0212345678` (đầu số không cho phép) | Báo lỗi | P3 |
| A07 | `09123abc78` | Báo lỗi | P3 |
| A08 | Mật khẩu 7 ký tự | Báo lỗi độ dài | P2 |
| A09 | Mật khẩu 8 ký tự | Hợp lệ | P2 |
| A10 | Mật khẩu 64 ký tự | Hợp lệ | P3 |
| A11 | Mật khẩu 65 ký tự | Báo lỗi độ dài | P3 |
| A12 | `12345678` (có trong danh sách cấm) | Báo lỗi và nêu lý do | P2 |
| A13 | `mật khẩu` (8 ký tự Unicode, có khoảng trắng, dài hơn 8 byte) | Hợp lệ; đăng nhập lại bằng đúng chuỗi đó được | P2 |
| A14 | Tên 1 ký tự | Báo lỗi | P3 |
| A15 | Tên `An` (2 ký tự) | Hợp lệ | P3 |
| A16 | Tên 30 ký tự có dấu | Hợp lệ, hiển thị đúng dấu | P3 |
| A17 | Tên 31 ký tự | Báo lỗi | P3 |
| A18 | Tên toàn khoảng trắng | Báo lỗi | P3 |
| A19 | Dữ liệu hợp lệ, không tích điều khoản | Không gửi OTP, báo cần đồng ý | P2 |

**Nhóm B: vòng đời OTP (TCo-05 đến 09)**

| ID | Bước | Kết quả mong đợi | Ưu tiên |
|---|---|---|---|
| B01 | Đăng ký hợp lệ, nhập đúng OTP | Tạo tài khoản, có phiên đăng nhập | P1 |
| B02 | Nhập đúng OTP ở giây 299 | Thành công | P1 |
| B03 | Nhập đúng OTP ở giây 300, rồi gửi lại và nhập mã mới | Lần đầu báo mã hết hạn, không tạo tài khoản; mã mới dùng được | P1 |
| B04 | Bấm gửi lại ở giây 59 | Nút bị vô hiệu, hiển thị đếm ngược | P2 |
| B05 | Gửi lại ở giây 60, nhập mã mới | Thành công | P2 |
| B06 | Gửi lại, nhập mã cũ | Báo mã sai, tính một lần sai | P1 |
| B07 | Gửi lần thứ 5 trong 24 giờ (tính cả lần đầu) | Gửi được | P1 |
| B08 | Gửi lần thứ 6 trong 24 giờ | Bị chặn, báo thời điểm được gửi lại; SMS stub không nhận mã | P1 |
| B09 | Sai 4 lần, lần thứ 5 nhập đúng | Thành công | P1 |
| B10 | Sai 5 lần liên tiếp | Báo bị khóa 30 phút | P1 |
| B11 | Đang bị khóa, nhập đúng mã | Vẫn bị từ chối | P1 |
| B12 | Sai 3 lần, gửi lại, sai 2 lần với mã mới | Bị khóa (bộ đếm không đặt lại) | P1 |
| B13 | Bị khóa, thử lại ở phút 29:59 | Vẫn bị khóa | P2 |
| B14 | Bị khóa, thử lại ở phút 30:00 | Được yêu cầu mã mới | P2 |
| B15 | Sau khi tạo tài khoản, gửi lại đúng mã đó qua API | Bị từ chối, không tạo thêm gì | P1 |
| B16 | Nhập OTP 5 chữ số, hoặc có chữ cái | Nút xác nhận bị vô hiệu, không tính lần sai | P3 |

**Nhóm C: quy tắc ngầm, đồng thời, bảo mật (TCo-10 đến 13)**

| ID | Bước | Kết quả mong đợi | Ưu tiên |
|---|---|---|---|
| C01 | Đăng ký bằng số đã có tài khoản | Màn hình giống hệt số mới; SMS nội dung "số đã có tài khoản"; không tạo tài khoản mới | P1 |
| C02 | So sánh response API cho số mới và số đã có | Cùng HTTP status, cùng cấu trúc body, thời gian phản hồi không chênh rõ | P1 |
| C03 | Giả lập SMS gateway lỗi | Báo "Chưa gửi được mã", không trừ lượt, cho thử lại ngay | P2 |
| C04 | Bấm "Đăng ký" hai lần thật nhanh | Chỉ một SMS, chỉ trừ một lượt | P1 |
| C05 | Gửi hai request xác nhận OTP đúng cùng lúc | Chỉ một tài khoản | P1 |
| C06 | Hai thiết bị cùng đăng ký một số, cùng nhập đúng mã của mình | Một tài khoản; bên sau nhận thông báo số đã có tài khoản | P2 |
| C07 | Gửi 3 lần với `0912...`, 3 lần với `+84912...` | Lần thứ 6 bị chặn (cùng một số) | P2 |
| C08 | Xem response API và log phía client khi gửi mã | Không chứa OTP | P1 |
| C09 | Gọi thẳng API xác nhận với 6 mã sai liên tiếp | Lần thứ 5 khóa, lần thứ 6 bị từ chối dù đúng hay sai | P1 |
| C10 | Sai 3 lần, đóng app, đăng ký lại cùng số, sai 2 lần | Bị khóa (bộ đếm giữ nguyên) | P2 |

### 5. Tự rà soát độ phủ

| Mục | Phủ bởi |
|---|---|
| R1–R9 | R1: A01–A07; R2: A08–A13; R3: A14–A18; R4: A19; R5: B01; R6: B02, B03, B15; R7: B04–B08; R8: B09–B14; R9: B01 |
| Q1–Q10 | Q1: C01, C02; Q2: C07, C10; Q3: B07, B08; Q4: B02, B03; Q5: C03; Q6: B16; Q7: A02, C07; Q8: A13; Q9: C06; Q10: C10 |
| Bảng quyết định | C1: B01; C2: A04; C3: A08; C4: A14; C5: A19 (5/5 cột) |
| Chuyển trạng thái hợp lệ | gửi mã: B01; nhập sai dưới 5 lần: B09; gửi lại: B05; nhập sai lần 5: B10; hết hạn: B03; gửi lại sau hết hạn: B03; nhập đúng: B01; hết khóa: B14 (8/8) |
| Chuyển trạng thái không hợp lệ ưu tiên | Nhập đúng khi bị khóa: B11; dùng lại mã ở trạng thái đã tạo tài khoản: B15; gửi lại khi chưa đủ 60 giây: B04 |

Tổng: 19 + 16 + 10 = **45 test case**: 18 P1, 16 P2, 11 P3.

### 6. Ước lượng

Đơn vị thời gian dưới đây là nhận định của tác giả, dùng làm ví dụ cách lập luận; đội thật nên dùng dữ liệu của chính mình (xem [test-management, Bài 01](../test-management/01-uoc-luong-test.md)).

| Hạng mục | Cơ sở | Giờ |
|---|---|---|
| Chuẩn bị: SMS stub, cấu hình thời hạn ngắn hoặc chỉnh đồng hồ, script reset bộ đếm | Một lần | 4 |
| Nhóm A: 19 case × 3 phút | Thao tác form | 1 |
| Nhóm B: 16 case × 8 phút | Cần stub và chỉnh thời gian | 2 |
| Nhóm C: 10 case × 15 phút | Gọi API, chạy song song, đọc log | 2,5 |
| Ghi defect, confirmation test, regression nhẹ | Khoảng 50% thời gian chạy lần đầu | 3 |
| **Tổng (giá trị khả dĩ nhất)** | | **12,5 giờ, khoảng 1,6 ngày** |

Three-point (ngày-người): lạc quan a = 1,2 (môi trường sẵn, ít defect); khả dĩ m = 1,6; bi quan b = 3,5 (không chỉnh được đồng hồ, phải chờ thời gian thật cho B13, B14 và giới hạn 24 giờ ở B08; nhiều defect ở nhóm C). E = (a + 4m + b) / 6 = (1,2 + 6,4 + 3,5) / 6 ≈ **1,85 ngày**. Công thức theo CTFL mục 5.1.4.

Giả định quan trọng nhất cần báo kèm con số: **có hay không công cụ chỉnh thời gian**. Không có thì B08 cần chờ 24 giờ thật, B13 và B14 cần 30 phút mỗi lần, và ước lượng nghiêng về b.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Đòi khả năng kiểm soát thời gian ngay từ refinement

Ba quy tắc của tính năng (5 phút, 60 giây, 30 phút, 24 giờ) phụ thuộc thời gian. Senior nêu yêu cầu testability trong refinement: cấu hình thời hạn trên staging, hoặc API nội bộ để dịch đồng hồ của dịch vụ OTP. Đây là việc của developer, phải nằm trong ước lượng của story. Đánh đổi: thêm nửa ngày công dev; không có thì mỗi lần regression mất hàng giờ chờ, và giới hạn 24 giờ gần như không bao giờ được test lại.

### 2. Câu hỏi bảo mật nằm trong phạm vi chức năng

Câu Q1 (số đã có tài khoản) nhìn như chi tiết giao diện nhưng là quyết định bảo mật. Senior không tự quyết thông báo nào "đúng"; senior nêu rủi ro dò tài khoản và đưa nguồn (OWASP Authentication Cheat Sheet) để PO và đội bảo mật quyết. Nếu PO chọn báo rõ "số đã đăng ký" vì trải nghiệm, ghi lại là rủi ro được chấp nhận, kèm biện pháp bù như giới hạn tốc độ.

### 3. Bộ đếm theo đối tượng nào quyết định cả nhóm case

**Tình huống minh họa.** Đội đầu tiên không hỏi Q2. Developer đặt bộ đếm theo phiên; test qua giao diện đều đạt. Sau khi phát hành, kẻ dò mã chỉ cần mở phiên mới sau mỗi 4 lần sai. NIST SP 800-63B yêu cầu giới hạn số lần sai liên tiếp trên tài khoản của người dùng, và việc tạo mã mới không được đặt lại bộ đếm. Bài học: với mỗi giới hạn, hỏi "đếm theo cái gì", rồi test bằng cách thay đổi cái không được đếm (phiên mới, thiết bị mới, dạng số khác như C07, C10).

### 4. Test qua API, không chỉ qua giao diện

Giao diện vô hiệu nút "Gửi lại" trong 60 giây không chứng minh server chặn. C09 và các case tương tự gọi thẳng API vì kẻ tấn công không dùng giao diện. Đánh đổi: cần tester biết dùng công cụ API và quyền trên staging; nếu đội chưa có, ít nhất nhờ developer chạy các case này.

### 5. 45 case không có nghĩa là chạy cả 45 mỗi lần

Bộ đủ dùng cho lần test đầu. Regression của các sprint sau chỉ cần P1 (18 case), và phần lớn P1 nên tự động ở mức API, trừ những case cần đồng thời thật hoặc quan sát SMS thật. Xếp ưu tiên ngay khi thiết kế giúp việc cắt khi thiếu thời gian là chọn tầng, không phải chọn lại từng case (xem [test-design-techniques, Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md)).

## Lỗi thường gặp

- **Viết 20 case cho số điện thoại và 2 case cho OTP.** Biên của form dễ nghĩ ra nhưng rủi ro thấp; rủi ro thật nằm ở vòng đời OTP và giới hạn.
- **Chỉ test luồng một lần gửi.** Lỗi hay gặp ở chuỗi: sai, gửi lại, sai tiếp (B12), hoặc hết hạn rồi gửi lại.
- **Quên rằng mã cũ phải mất hiệu lực.** Mã cũ còn dùng được thì giới hạn lần sai bị nhân lên.
- **Không hỏi biên của thời hạn.** "5 phút" không nói rõ giây 300 là hợp lệ hay hết hạn.
- **Chấp nhận thông báo "số đã được đăng ký" mà không nêu rủi ro.**
- **Ước lượng không nêu giả định về công cụ chỉnh thời gian.** Con số không có giả định thì không ai kiểm lại được.

## Câu hỏi tự kiểm

1. Developer nói: "Nút gửi lại đã bị vô hiệu trong 60 giây rồi, không cần test API." Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Giao diện chỉ là một client; giới hạn chống spam SMS và chống dò mã phải nằm ở server. Một case gọi thẳng API (như C09) tốn vài phút và trả lời dứt điểm câu hỏi. Nếu server chưa chặn, đó là defect P1 vì liên quan chi phí SMS và bảo mật. Đánh đổi: thêm một chút thời gian chạy, đổi lấy việc không dựa vào giả định.

</details>

2. PO muốn hiển thị "Số điện thoại đã được đăng ký, vui lòng đăng nhập" vì người dùng hay quên mình đã có tài khoản. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Nhu cầu của PO là có thật. Trình bày rủi ro dò tài khoản (OWASP khuyến nghị thông báo chung) và các phương án: (a) thông báo chung, SMS báo đã có tài khoản kèm link đăng nhập; (b) báo rõ nhưng thêm giới hạn tốc độ và CAPTCHA. PO và đội bảo mật chọn. Nếu chọn báo rõ, ghi rủi ro được chấp nhận và điều chỉnh C01, C02. Tester không tự quyết nhưng bảo đảm quyết định có đủ thông tin.

</details>

3. Staging không chỉnh được thời gian, sprint còn 2 ngày. Bạn sắp xếp các case phụ thuộc thời gian thế nào?

<details><summary>Đáp án gợi ý</summary>

Chạy song song với việc khác: bắt đầu B08 (giới hạn 24 giờ) ngay sáng ngày đầu với một số riêng, kiểm vào sáng hôm sau. B13, B14 chạy xen kẽ trong lúc làm nhóm A. B02, B03 cần canh giây: dùng hai số khác nhau và đồng hồ bấm giờ, chấp nhận sai số vài giây và ghi rõ trong kết quả. Báo rủi ro: biên giây 300 chưa kiểm chính xác. Đề xuất cho sprint sau: thêm cấu hình thời hạn trên staging.

</details>

4. Bạn chỉ còn 3 giờ để test tính năng này. Bạn chạy gì?

<details><summary>Đáp án gợi ý</summary>

Chạy P1 (18 case), ưu tiên những case liên quan bảo mật và chi phí: B01, B06, B08, B10–B12, B15, C01, C02, C04, C05, C08, C09. Nhóm A chỉ chạy A01 trong luồng chính. Báo rõ phần chưa chạy (P2, P3) và rủi ro còn lại: biên các trường form chưa kiểm, có thể lỗi hiển thị nhưng không mất tiền hay lộ dữ liệu. Đánh đổi chấp nhận được vì P3 có rủi ro thấp.

</details>

5. Sau khi phát hành, đội vận hành báo chi phí SMS tăng gấp 4 lần. Phân tích nguyên nhân có thể có và case nào lẽ ra bắt được.

<details><summary>Đáp án gợi ý</summary>

Các giả thuyết: giới hạn 5 lần chỉ chặn ở giao diện (C09 tương ứng cho gửi mã); bộ đếm không chuẩn hóa số nên `0` và `+84` đếm riêng (C07); bấm hai lần gửi hai SMS (C04); lỗi gateway vẫn gửi lại tự động nhiều lần (C03); kẻ xấu dùng chức năng đăng ký để gửi SMS hàng loạt đến nhiều số khác nhau (giới hạn theo số không chặn được, cần giới hạn theo IP hoặc thiết bị: rủi ro ngoài đặc tả, nên đã phải được nêu khi review). Kiểm log gửi SMS theo số, theo IP để xác định. Bài học: thêm câu hỏi "giới hạn tổng" vào checklist review.

</details>

6. Một đồng nghiệp đề xuất dùng pairwise cho bốn trường của form. Bạn đánh giá thế nào?

<details><summary>Đáp án gợi ý</summary>

Không phù hợp lắm: bốn điều kiện có logic "tất cả phải hợp lệ", không có tương tác giữa các giá trị hợp lệ của các trường với nhau. Bảng quyết định gộp cột cho 5 cột là đủ, và từng trường được kiểm biên riêng. Pairwise hợp hơn khi các tham số độc lập cùng ảnh hưởng tới hành vi, ví dụ cấu hình thiết bị, hệ điều hành và nhà mạng nhận SMS ([Kata 04](kata-04-pairwise.md)).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.1–4.2.4 (kỹ thuật black-box), 4.4.1 (error guessing), 4.4.3 (checklist-based testing), 5.1.4 (three-point estimation), 5.1.5 (ưu tiên test case): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- NIST, *SP 800-63B-4 Digital Identity Guidelines: Authentication and Authenticator Management*, mục 3.1.1 (mật khẩu: độ dài, danh sách cấm, không áp quy tắc thành phần), 3.1.3.2 (out-of-band verifier: hiệu lực tối đa 10 phút, mỗi mã dùng một lần, mã ít nhất 6 chữ số, tạo mã mới không đặt lại bộ đếm lần sai), 3.2.2 (rate limiting): https://pages.nist.gov/800-63-4/sp800-63b.html
- OWASP, *Authentication Cheat Sheet*, phần thông báo lỗi khi tạo tài khoản: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- Bài liên quan trong repo: [test-design-techniques, Bài 01](../test-design-techniques/01-tu-yeu-cau-den-test-case.md), [Bài 04](../test-design-techniques/04-chuyen-trang-thai-va-luong-nghiep-vu.md), [Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md)
