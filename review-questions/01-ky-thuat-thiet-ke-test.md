# Ôn tập 01: Kỹ thuật thiết kế test

Bộ câu hỏi tự kiểm về thiết kế test: băm case từ một đặc tả ngắn, chọn kỹ thuật, đếm số test case tối thiểu và tìm lỗ hổng trong một bộ test case cho sẵn.

- **Cấp độ**: nâng cao
- **Loại**: câu hỏi tự kiểm
- **Thời gian làm**: khoảng 120 phút nếu tự làm trước từng câu
- **Cập nhật**: 2026-12-25

Cách dùng bộ câu hỏi ở [README thư mục](README.md). Mỗi câu ghi bài học liên quan; đáp án chỉ là một lời giải hợp lý, không phải lời giải duy nhất. Các quy tắc đếm coverage item theo syllabus CTFL v4.0.1 được trích theo số mục; quy ước thực hành được ghi là nhận định.

## Phần A: Băm case từ đặc tả ngắn

### Câu 1. Đổi mật khẩu

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 01](../test-design-techniques/01-tu-yeu-cau-den-test-case.md), [Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md)

Story: "Người dùng đã đăng nhập có thể đổi mật khẩu. Mật khẩu mới dài 8–64 ký tự, không trùng 3 mật khẩu gần nhất. Nhập sai mật khẩu hiện tại 5 lần liên tiếp thì khóa chức năng đổi mật khẩu 15 phút."

Liệt kê các test condition, chọn kỹ thuật cho từng condition, và viết 3 câu hỏi làm rõ quan trọng nhất gửi PO.

<details><summary>Đáp án gợi ý</summary>

| Test condition | Kỹ thuật | Ghi chú |
|---|---|---|
| Độ dài mật khẩu mới | EP và BVA 2-value: 7, 8, 64, 65 | Thêm chuỗi có ký tự nhiều byte nếu DB giới hạn theo byte |
| Không trùng 3 mật khẩu gần nhất | EP theo lịch sử: trùng mật khẩu thứ 1, thứ 3, thứ 4 gần nhất | Mật khẩu thứ 4 là biên của "3 gần nhất" |
| Đếm số lần sai mật khẩu hiện tại | BVA trên bộ đếm: sai 4 lần rồi đúng, sai 5 lần | Kèm câu hỏi bộ đếm có reset sau lần đúng không |
| Thời gian khóa 15 phút | BVA trên thời gian: thử lại ở phút 14:59 và 15:00 | Cần cách điều khiển đồng hồ trên môi trường test |
| Trạng thái khóa | State transition: bình thường, đang khóa, hết khóa | Event "đổi thành công" ở trạng thái đang khóa là transition không hợp lệ cần thử |
| Phiên đăng nhập khác sau khi đổi | Error guessing | Phiên cũ trên thiết bị khác có bị đăng xuất không |

Ba câu hỏi đáng hỏi nhất (nhận định):

1. Bộ đếm 5 lần tính theo tài khoản, theo phiên hay theo thiết bị? Câu trả lời quyết định cả nhóm case khóa, giống tình huống bộ đếm OTP ở [Kata 06](../test-design-katas/kata-06-bam-case-tinh-nang-dang-ky.md).
2. Sau khi đổi mật khẩu, các phiên đang mở ở thiết bị khác xử lý thế nào?
3. Độ dài 8–64 tính theo ký tự hay byte, có cắt khoảng trắng đầu cuối không?

Nhóm có rủi ro cao nhất là bộ đếm và khóa, vì sai ở đây vừa là lỗi chức năng vừa mở đường dò mật khẩu ([non-functional-testing Bài 03](../non-functional-testing/03-bao-mat-cho-tester.md)).

</details>

### Câu 2. Phí trả chậm của khoản trả góp

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), [Kata 01](../test-design-katas/kata-01-phan-vung-tuong-duong-gia-tri-bien.md)

Quy tắc: "Kỳ trả góp quá hạn 1–10 ngày phạt 1% số tiền kỳ; 11–30 ngày phạt 3%; trên 30 ngày chuyển nhóm nợ quá hạn và ngừng tính phạt. Phí phạt tối thiểu 20.000 đ." Số tiền mỗi kỳ là bội số của 1.000 đ.

Thiết kế giá trị test cho số ngày quá hạn và cho số tiền kỳ, rồi nêu điều cần hỏi trước khi viết expected.

<details><summary>Đáp án gợi ý</summary>

**Số ngày quá hạn.** Partition: 0 (không phạt), 1–10, 11–30, ≥ 31. Giá trị biên: 0, 1, 10, 11, 30, 31. BVA 2-value cho 6 giá trị; khi mọi partition đều được xét, tập 2-value trùng tập giá trị biên (cách đếm như Kata 01).

**Số tiền kỳ.** Có thêm một biên ẩn do phí tối thiểu: 1% × số tiền kỳ = 20.000 đ khi số tiền kỳ = 2.000.000 đ. Partition theo output ([Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), mục Partition theo output):

| Số tiền kỳ (mức 1%) | Phí tính ra | Phí áp dụng |
|---|---|---|
| 1.999.000 đ | 19.990 đ | 20.000 đ (mức tối thiểu) |
| 2.000.000 đ | 20.000 đ | 20.000 đ |
| 2.001.000 đ | 20.010 đ | 20.010 đ |

Láng giềng là 1.999.000 chứ không phải 1.999.999 vì số tiền là bội số 1.000 đ. Với mức 3%, biên phí tối thiểu nằm ở khoảng 666.667 đ, tức giữa 666.000 và 667.000; đây là chỗ cần hỏi quy tắc làm tròn.

**Câu hỏi trước khi viết expected:**

- "Ngày quá hạn" tính theo ngày lịch hay ngày làm việc, theo múi giờ nào, mốc tính là cuối ngày đến hạn hay đầu ngày hôm sau?
- Khách trả một phần thì phạt trên số còn thiếu hay trên cả kỳ?
- Phí 3% thay thế hay cộng dồn với phí 1% đã tính ở ngày 1–10?
- Làm tròn phí lên, xuống hay gần nhất, đến đơn vị nào?

Câu hỏi thứ ba quyết định expected của mọi case từ ngày 11 trở đi; viết case trước khi có câu trả lời thì phải gắn nhãn giả định như cách ở [Bài 01](../test-design-techniques/01-tu-yeu-cau-den-test-case.md).

</details>

### Câu 3. Đặt bàn nhà hàng

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 01](../test-design-techniques/01-tu-yeu-cau-den-test-case.md), [Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md)

AC của story "Đặt bàn trước":

- AC1: Khách chọn ngày, giờ (bước 30 phút, 10:00–21:00) và số người (1–12).
- AC2: Hệ thống chỉ hiển thị khung giờ còn bàn đủ chỗ.
- AC3: Khách hủy miễn phí trước giờ đặt 2 giờ.

Đồng nghiệp đã viết case cho AC1 bằng EP và BVA. Hãy chỉ ra ít nhất 4 viewpoint mà AC không nói nhưng phải có câu trả lời trước khi test xong.

<details><summary>Đáp án gợi ý</summary>

| Viewpoint thiếu | Vì sao quan trọng | Kỹ thuật |
|---|---|---|
| Hai khách cùng đặt bàn cuối cùng của một khung giờ | AC2 kiểm lúc hiển thị, nhưng bàn có thể hết giữa lúc hiển thị và lúc xác nhận | Test đồng thời, xem mục double submit và lost update ở [Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md) |
| Khung 21:00 là giờ đặt cuối hay giờ nhà hàng đóng cửa | Quyết định biên trên của AC1 | Câu hỏi làm rõ, rồi BVA |
| Hủy đúng mốc 2 giờ | "Trước 2 giờ" là < hay ≤; giờ theo múi giờ của nhà hàng hay của máy khách | BVA trên thời gian, ghi rõ ba đồng hồ |
| Nhóm 12 người có gộp bàn không | AC2 nói "bàn đủ chỗ", chưa nói có ghép hai bàn 6 | Decision table nếu có quy tắc ghép |
| Ngày nhà hàng nghỉ, ngày lễ | AC không nói ngày nào được chọn | EP trên loại ngày |
| Khách không đến | Bàn có được giải phóng sau bao lâu | State transition: đã đặt, đã đến, không đến, đã hủy |

Viewpoint đồng thời có rủi ro cao nhất (nhận định): hai khách cùng nhận xác nhận cho một bàn là lỗi khách nhìn thấy ngay tại nhà hàng. Đây cũng là viewpoint không lộ ra khi chỉ đọc từng AC riêng lẻ, nên cần đặt câu hỏi ngay trong refinement.

</details>

### Câu 4. Chuyển tiền giữa hai ví

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), [Bài 03](../test-design-techniques/03-bang-quyet-dinh-va-cay-phan-loai.md), [Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md)

Quy tắc chuyển tiền nội bộ:

- Mỗi giao dịch 10.000 đ đến 20.000.000 đ.
- Tổng chuyển trong ngày tối đa 50.000.000 đ.
- Giao dịch trên 5.000.000 đ phải nhập OTP.
- Ví nhận bị khóa thì từ chối.

Chia đặc tả thành các nhóm condition, chọn kỹ thuật cho từng nhóm và giải thích vì sao không dùng một kỹ thuật cho cả bài.

<details><summary>Đáp án gợi ý</summary>

| Nhóm | Kỹ thuật | Lý do |
|---|---|---|
| Số tiền mỗi giao dịch | EP và BVA: 9.000 (hoặc đơn vị nhỏ nhất dưới biên), 10.000, 20.000.000, vượt 20.000.000 | Partition có thứ tự, biên rõ |
| Hạn mức ngày | BVA trên trường phụ thuộc: tổng đã chuyển + giao dịch mới = 50.000.000 và vượt 1 đơn vị | Biên động, phụ thuộc lịch sử trong ngày ([Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), mục Trường phụ thuộc nhau) |
| OTP | BVA tại 5.000.000 và láng giềng trên; kết hợp với các trạng thái OTP (đúng, sai, hết hạn) | "Trên 5 triệu" cần hỏi là > hay ≥ |
| Tổ hợp: số tiền hợp lệ, còn hạn mức, OTP, ví nhận khóa | Decision table | Kết quả phụ thuộc tổ hợp điều kiện |
| Hai giao dịch gửi cùng lúc khi chỉ còn đủ hạn mức cho một | Test đồng thời | Cả hai cùng qua kiểm tra hạn mức trước khi một bên ghi |
| Bấm gửi hai lần, mạng chập chờn | Double submit, idempotency | Trừ tiền hai lần là lỗi tiền |
| "Trong ngày" tính theo giờ nào | Câu hỏi làm rõ, BVA quanh 00:00 | Ba đồng hồ: người dùng, server, DB |

Một kỹ thuật không đủ vì đặc tả chứa ba loại logic khác nhau: biên số (EP, BVA), tổ hợp điều kiện (decision table) và hành vi theo thời gian và đồng thời mà không kỹ thuật hộp đen nào trong syllabus mô tả trực tiếp. Bảng chọn kỹ thuật theo rủi ro ở [Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md) dùng đúng cách chia này.

</details>

## Phần B: Chọn kỹ thuật

### Câu 5. Ghép yêu cầu với kỹ thuật

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md), [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md)

Chọn kỹ thuật chính cho từng yêu cầu và nêu một lý do:

1. Hạng hội viên theo điểm: 0–999 Bạc, 1.000–4.999 Vàng, từ 5.000 Kim cương.
2. Hồ sơ bảo hiểm được duyệt tự động theo độ tuổi, có bệnh nền hay không, nghề nghiệp có nguy hiểm hay không.
3. Hợp đồng đi qua các trạng thái nháp, chờ ký, hiệu lực, tạm ngưng, chấm dứt.
4. App phải chạy trên 4 hệ điều hành, 3 trình duyệt, 3 ngôn ngữ, 2 giao diện sáng tối.
5. Tính năng chat mới, tài liệu chỉ có một trang mô tả và vài ảnh thiết kế.

<details><summary>Đáp án gợi ý</summary>

| # | Kỹ thuật chính | Lý do |
|---|---|---|
| 1 | EP và BVA | Partition có thứ tự, kết quả đổi tại biên 999/1.000 và 4.999/5.000 |
| 2 | Decision table | Kết quả phụ thuộc tổ hợp điều kiện; bảng còn giúp tìm tổ hợp đặc tả bỏ ngỏ (CTFL v4.0.1 mục 4.2.3) |
| 3 | State transition | Hành vi phụ thuộc trạng thái hiện tại và event; cần thử transition không hợp lệ như "ký" khi đang tạm ngưng |
| 4 | Pairwise | Nhiều tham số độc lập; toàn bộ là 4 × 3 × 3 × 2 = 72 cấu hình, pairwise cần ít nhất 4 × 3 = 12 |
| 5 | Exploratory testing theo charter, kèm checklist | Đặc tả mỏng; syllabus nêu exploratory hữu ích khi đặc tả ít hoặc không đủ (CTFL v4.0.1 mục 4.4.2), xem [Bài 06](../test-design-techniques/06-ky-thuat-dua-tren-kinh-nghiem.md) |

Câu 2 có thể cần thêm EP và BVA cho trường tuổi trước khi đưa tuổi vào bảng dưới dạng partition (extended-entry decision table). Kỹ thuật chính không loại trừ kỹ thuật phụ.

</details>

### Câu 6. Thuế lũy tiến theo bậc

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), [Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md)

Hệ thống tính thuế thu nhập theo biểu lũy tiến 7 bậc: phần thu nhập trong mỗi bậc chịu một thuế suất riêng. Một tester đề xuất: "Mỗi bậc lấy một giá trị giữa bậc là đủ, 7 case." Bạn đánh giá thế nào và đề xuất cách thiết kế ra sao?

<details><summary>Đáp án gợi ý</summary>

Bảy giá trị giữa bậc đạt 100% EP trên input, nhưng bỏ qua hai loại lỗi hay gặp nhất của biểu lũy tiến:

- **Biên bậc bị dời hoặc dùng sai toán tử.** Mỗi ranh giới giữa hai bậc cần BVA. Đây là logic liên quan tiền và pháp lý, nên dùng 3-value ở các biên này là hợp lý theo bảng đánh đổi ở Bài 02. Syllabus nêu 3-value có thể phát hiện lỗi mà 2-value bỏ sót, ví dụ toán tử bị cài sai (CTFL v4.0.1 mục 4.2.2).
- **Tính sai cách lũy tiến.** Lỗi kinh điển là áp thuế suất của bậc cao nhất cho toàn bộ thu nhập thay vì cho phần trong bậc. Giá trị giữa bậc 1 không bắt được lỗi này; giá trị ở bậc 3 trở lên bắt được nếu expected được tính tay theo từng phần.

Đề xuất (nhận định):

1. Partition theo output: mỗi bậc là một partition của "thuế suất biên", kiểm thêm thu nhập bằng 0 và dưới ngưỡng chịu thuế.
2. BVA tại 6 ranh giới, 3-value cho các ranh giới có tiền lớn.
3. Expected tính bằng bảng tính độc lập, không chép từ màn hình.
4. Hỏi developer có unit test cho hàm tính không; nếu có, đọc branch coverage để biết nhánh nào chưa chạy ([Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md)), rồi giữ ở tầng hệ thống các case biên và vài case end-to-end.

</details>

### Câu 7. Một tính năng, ba tầng test

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md), [Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md), [test-automation Bài 02](../test-automation/02-kim-tu-thap-va-goc-phan-tu.md)

Tính năng tính phí giao hàng có ba nơi có thể test: hàm tính phí (unit), API báo giá, màn hình checkout. Decision table của tính năng có 9 cột khả thi. Đội định viết 9 test UI cho 9 cột. Bạn phân bổ kỹ thuật và số test theo tầng thế nào?

<details><summary>Đáp án gợi ý</summary>

| Tầng | Kỹ thuật | Nội dung (nhận định) |
|---|---|---|
| Unit | Branch coverage, BVA trên biên phí | Developer phủ mọi nhánh của hàm, kiểm biên số tiền và cân nặng; nhanh, rẻ, chạy ở mỗi commit |
| API | Decision table | 9 cột khả thi thành 9 test API, mỗi test kiểm đúng số phí; đạt 100% decision table coverage theo CTFL v4.0.1 mục 4.2.3 |
| UI | 1–2 test end-to-end, cộng exploratory | Kiểm UI hiển thị đúng phí API trả về và luồng đặt hàng không gãy; không lặp lại 9 cột |

Lý do: test UI chậm và dễ flaky; 9 cột ở UI chỉ kiểm lại logic đã được kiểm ở API, thêm chi phí mà không thêm thông tin. Syllabus mô tả test ở tầng cao của pyramid chậm hơn và thường chỉ cần ít test (CTFL v4.0.1 mục 5.1.6).

Rủi ro cần giữ: nếu UI tự tính lại phí (không dùng số API trả về), logic bị nhân đôi và phải có test riêng cho UI. Câu hỏi này nên hỏi developer trước khi chốt phân bổ.

</details>

### Câu 8. Tiêu chí phủ cho hai hệ thống có trạng thái

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 04](../test-design-techniques/04-chuyen-trang-thai-va-luong-nghiep-vu.md), [Kata 03](../test-design-katas/kata-03-chuyen-trang-thai.md)

Hai đội cùng dùng state transition testing:

- Đội A làm phần mềm điều khiển cửa kho tiền của ngân hàng (đóng, mở, khóa thời gian, báo động).
- Đội B làm trạng thái đơn hàng của một shop online nhỏ.

Mỗi đội nên đặt tiêu chí phủ nào làm mức tối thiểu? Giải thích bằng syllabus và bằng rủi ro.

<details><summary>Đáp án gợi ý</summary>

Syllabus nêu ba tiêu chí: all states, valid transitions (0-switch) và all transitions. Valid transitions là tiêu chí dùng rộng rãi nhất. All transitions bảo đảm cả hai tiêu chí kia và nên là yêu cầu tối thiểu cho phần mềm mission-critical và safety-critical (CTFL v4.0.1 mục 4.2.4).

- **Đội A:** all transitions là mức tối thiểu. Một event không hợp lệ được chấp nhận ("mở" khi đang khóa thời gian) là sự cố an ninh. Mỗi test chỉ thử một transition không hợp lệ để tránh defect masking (cùng mục). Cân nhắc thêm 1-switch cho các trạng thái vào được bằng nhiều đường, như "báo động" (nhận định, 1-switch không có trong CTFL).
- **Đội B:** valid transitions, cộng một số transition không hợp lệ chọn theo rủi ro: hủy đơn đã giao, thanh toán lần hai, callback đến sau khi hủy. Bảng ưu tiên ô trống ở [Bài 04](../test-design-techniques/04-chuyen-trang-thai-va-luong-nghiep-vu.md) là cách chọn.

Điểm cần nói rõ khi báo cáo: "100% valid transitions" của đội B không có nghĩa là mọi transition không hợp lệ đã được thử.

</details>

## Phần C: Đếm số test case tối thiểu

### Câu 9. Each Choice trên form mở tài khoản tiết kiệm

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md)

Form có 4 trường độc lập:

| Trường | Partition hợp lệ | Partition invalid |
|---|---|---|
| Loại khách (dropdown) | Cá nhân, Doanh nghiệp, Hộ kinh doanh | Không có (dropdown bắt buộc chọn) |
| Kỳ hạn | 1, 3, 6, 12 tháng | Bỏ trống |
| Số tiền | 1.000.000 đ đến 5 tỷ đ | Dưới mức tối thiểu, trên mức tối đa, không phải số |
| Kênh | App, Quầy | Không có |

a) Số test case tối thiểu để đạt 100% Each Choice coverage, nếu không có ràng buộc gì về cách ghép là bao nhiêu?

b) Số test case tối thiểu nếu đội theo quy ước mỗi case chỉ chứa một giá trị invalid là bao nhiêu?

<details><summary>Đáp án gợi ý</summary>

Each Choice yêu cầu mỗi partition của mỗi tập partition được dùng ít nhất một lần (CTFL v4.0.1 mục 4.2.1). Số partition của từng trường: Loại khách 3, Kỳ hạn 5, Số tiền 4, Kênh 2.

**a) 5 case.** Trường nhiều partition nhất (Kỳ hạn) có 5 partition nên cần ít nhất 5 case, và 5 case đủ để xếp mọi partition của các trường khác vào. Nhưng khi đó một case có thể chứa cùng lúc "kỳ hạn bỏ trống" và "số tiền không phải số".

**b) 8 case.** Theo quy ước ở Bài 02 (nhận định, không phải quy tắc CTFL cho EP): số case ít nhất bằng số partition hợp lệ lớn nhất của một trường (Kỳ hạn: 4) cộng số partition invalid (1 + 3 = 4).

| Case | Loại khách | Kỳ hạn | Số tiền | Kênh |
|---|---|---|---|---|
| 1 | Cá nhân | 1 | Hợp lệ | App |
| 2 | Doanh nghiệp | 3 | Hợp lệ | Quầy |
| 3 | Hộ kinh doanh | 6 | Hợp lệ | App |
| 4 | Cá nhân | 12 | Hợp lệ | Quầy |
| 5 | Doanh nghiệp | Bỏ trống | Hợp lệ | App |
| 6 | Cá nhân | 3 | Dưới tối thiểu | App |
| 7 | Hộ kinh doanh | 6 | Trên tối đa | Quầy |
| 8 | Cá nhân | 1 | Không phải số | App |

Lý do chọn b: case chứa hai giá trị invalid có thể dừng ở lỗi đầu tiên và che lỗi thứ hai (input masking, Bài 02). Đây chưa phải BVA: số tiền còn cần các giá trị biên riêng.

</details>

### Câu 10. Giá trị biên cho số lượng vé

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), [Kata 01](../test-design-katas/kata-01-phan-vung-tuong-duong-gia-tri-bien.md)

Trường "Số lượng vé" nhận số nguyên. Quy tắc: 1–4 vé đặt bình thường; 5–10 vé phải nhập tên từng người; dưới 1 hoặc trên 10 thì từ chối.

Liệt kê tập giá trị và đếm số giá trị cho BVA 2-value và 3-value.

<details><summary>Đáp án gợi ý</summary>

Partition: ≤ 0, 1–4, 5–10, ≥ 11. Giá trị biên: 0, 1, 4, 5, 10, 11 (partition ≤ 0 và ≥ 11 chỉ có một giá trị biên ở phía hữu hạn, như cách xử lý ở Kata 01).

- **2-value:** mỗi giá trị biên có hai coverage item là chính nó và láng giềng gần nhất ở partition kề (CTFL v4.0.1 mục 4.2.2). Hợp lại: {0, 1, 4, 5, 10, 11}, **6 giá trị**.
- **3-value:** mỗi giá trị biên có ba coverage item là chính nó và hai láng giềng.

| Giá trị biên | Coverage item 3-value |
|---|---|
| 0 | -1, 0, 1 |
| 1 | 0, 1, 2 |
| 4 | 3, 4, 5 |
| 5 | 4, 5, 6 |
| 10 | 9, 10, 11 |
| 11 | 10, 11, 12 |

Hợp lại: {-1, 0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 12}, **12 giá trị**, không phải 6 × 3 = 18, vì các láng giềng dùng chung.

Mỗi giá trị là một test case vì trường chỉ nhận một số. Nếu thời gian chỉ cho phép 2-value, biên 4/5 là chỗ đáng thêm 3-value nhất vì nó đổi hành vi nghiệp vụ (phải nhập tên), không chỉ đổi kết quả chấp nhận hay từ chối (nhận định).

</details>

### Câu 11. Decision table có tổ hợp không khả thi

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 03](../test-design-techniques/03-bang-quyet-dinh-va-cay-phan-loai.md), [Kata 02](../test-design-katas/kata-02-bang-quyet-dinh.md)

Quy tắc miễn phí giao hàng có 3 điều kiện:

- C1: khách đã đăng nhập.
- C2: khách là hội viên VIP. Chỉ biết được khi đã đăng nhập.
- C3: đơn từ 500.000 đ.

Kết quả: VIP luôn được miễn phí; khách đã đăng nhập không VIP được miễn phí khi đơn từ 500.000 đ; khách chưa đăng nhập luôn tính phí.

a) Bảng đầy đủ có bao nhiêu cột? Bao nhiêu cột khả thi?

b) Bảng rút gọn có bao nhiêu cột?

c) Số test case tối thiểu để đạt 100% decision table coverage là bao nhiêu, và bạn chọn bảng nào để chạy?

<details><summary>Đáp án gợi ý</summary>

**a)** 2³ = 8 cột. Hai cột có C1 = F và C2 = T là không khả thi (chưa đăng nhập thì không xác định được VIP), còn **6 cột khả thi**.

**b)** Rút gọn:

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| C1 Đã đăng nhập | F | T | T | T |
| C2 VIP | N/A | T | F | F |
| C3 Đơn ≥ 500.000 đ | – | – | T | F |
| Miễn phí giao | | X | X | |

R1 gộp hai cột (F, F, T) và (F, F, F); R2 gộp hai cột VIP. Còn **4 cột**.

**c)** Syllabus: coverage item là các cột có tổ hợp khả thi; bảng có thể bỏ cột không khả thi và gộp cột mà một số điều kiện không ảnh hưởng kết quả (CTFL v4.0.1 mục 4.2.3). Với bảng rút gọn, tối thiểu **4 test case**; với bảng chỉ bỏ cột không khả thi, **6 test case**.

Chọn bảng nào là đánh đổi (nhận định): gộp cột dựa trên giả định "C3 không ảnh hưởng khi chưa đăng nhập". Lỗi hay gặp chính là code kiểm C3 trước C1 và miễn phí cho khách vãng lai có đơn lớn. Vì đây là logic tiền, nên chạy cột (F, F, T) riêng, tức 5 case: R1 tách thành hai, R2 giữ gộp. Phần "Gộp cột che mất lỗi" ở [Bài 03](../test-design-techniques/03-bang-quyet-dinh-va-cay-phan-loai.md) mô tả đúng rủi ro này. Thêm vào đó, biên 500.000 cần BVA riêng; decision table không chọn giá trị biên cho bạn.

</details>

### Câu 12. Đếm cho mô hình trạng thái đơn hàng

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 04](../test-design-techniques/04-chuyen-trang-thai-va-luong-nghiep-vu.md), [Kata 03](../test-design-katas/kata-03-chuyen-trang-thai.md)

Mô hình có 6 trạng thái, 5 event, 6 transition hợp lệ. Trạng thái đầu là Mới; Đã hủy và Đã hoàn tiền là trạng thái kết thúc.

| Từ | Event | Đến |
|---|---|---|
| Mới | Thanh toán | Đã thanh toán |
| Mới | Hủy | Đã hủy |
| Đã thanh toán | Giao cho vận chuyển | Đang giao |
| Đã thanh toán | Hủy | Đã hủy |
| Đang giao | Giao thành công | Đã giao |
| Đã giao | Yêu cầu hoàn | Đã hoàn tiền |

Tính: (a) số test case tối thiểu cho all states coverage; (b) cho valid transitions coverage; (c) số transition không hợp lệ; (d) số coverage item của 1-switch.

<details><summary>Đáp án gợi ý</summary>

Mỗi test case là một chuỗi event bắt đầu từ Mới; test dừng khi tới trạng thái kết thúc.

**a) 2 case.** T1: Mới → Đã thanh toán → Đang giao → Đã giao → Đã hoàn tiền phủ 5 trạng thái; Đã hủy cần một test khác, ví dụ T2: Mới → Đã hủy.

**b) 3 case.** T1 phủ 4 transition. Hai transition "Hủy" đều dẫn vào Đã hủy, trạng thái kết thúc, nên mỗi transition cần một test riêng: T2: Mới → Đã hủy; T3: Mới → Đã thanh toán → Đã hủy.

**c) 24.** State table có 6 × 5 = 30 ô; 6 ô là transition hợp lệ, còn 24 ô trống. Syllabus: state table hiển thị transition không hợp lệ dưới dạng ô trống (CTFL v4.0.1 mục 4.2.4). Để đạt all transitions coverage phải thử cả 24 ô. Mỗi test chỉ nên thử một transition không hợp lệ để tránh defect masking, nên cần ít nhất 24 test chứa một transition không hợp lệ (3 test hợp lệ ở câu b có thể kết thúc bằng một lần thử không hợp lệ, nên tổng tối thiểu là 24, không phải 27).

**d) 4.** Theo cách đếm ở Bài 04 (nhận định, 1-switch không có trong CTFL): mỗi trạng thái cho (số transition vào) × (số transition ra).

| Trạng thái | Vào | Ra | Cặp |
|---|---|---|---|
| Mới | 0 | 2 | 0 |
| Đã thanh toán | 1 | 2 | 2 |
| Đang giao | 1 | 1 | 1 |
| Đã giao | 1 | 1 | 1 |
| Đã hủy | 2 | 0 | 0 |
| Đã hoàn tiền | 1 | 0 | 0 |

Trên thực tế, không ai chạy cả 24 ô trống cho một shop nhỏ; đáp án (c) là con số để biết mình đang bỏ bao nhiêu, rồi chọn theo bảng ưu tiên ở Bài 04.

</details>

### Câu 13. Pairwise có ràng buộc

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 05](../test-design-techniques/05-pairwise-va-to-hop.md), [Kata 04](../test-design-katas/kata-04-pairwise.md)

Mô hình checkout có 5 tham số: Hệ điều hành (Android, iOS), Kênh (App, Web), Thanh toán (Thẻ, Ví, COD, Chuyển khoản), Loại giao (Thường, Nhanh, Hẹn giờ), Ngôn ngữ (VI, EN).

a) Số tổ hợp toàn bộ, số case tối thiểu cho Each Choice và cận dưới của pairwise là bao nhiêu?

b) Thêm ràng buộc "Giao nhanh không hỗ trợ COD". Các con số thay đổi thế nào?

<details><summary>Đáp án gợi ý</summary>

**a)**

- Toàn bộ: 2 × 2 × 4 × 3 × 2 = **96**.
- Each Choice: ít nhất **4**, bằng số giá trị của tham số nhiều giá trị nhất (Thanh toán).
- Pairwise: cận dưới **4 × 3 = 12**, tích số giá trị của hai tham số lớn nhất, vì mỗi cặp Thanh toán × Loại giao phải xuất hiện và mỗi case chỉ chứa một cặp như vậy (cách đếm ở Bài 05).

**b)**

- Toàn bộ: bỏ các tổ hợp có COD và Nhanh, 1 × 1 × 2 × 2 × 2 = 8 tổ hợp, còn **88**.
- Cặp Thanh toán × Loại giao khả thi còn 11, nên cận dưới pairwise còn **11**. Công cụ có thể vẫn sinh 12 case hoặc hơn vì phải xếp các cặp khác.
- Each Choice: vẫn **4**.

Điểm cần nhớ: ràng buộc phải khai báo trước khi sinh bảng. Sinh bảng không ràng buộc rồi xóa case có (COD, Nhanh) sẽ làm mất luôn các cặp hợp lệ khác nằm trong case đó ([Bài 05](../test-design-techniques/05-pairwise-va-to-hop.md), mục Ràng buộc).

</details>

### Câu 14. Statement và branch trên hàm phí đổi trả

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md)

```javascript
function phiDoiTra(ngaySauNhan, laVip) {
  let phi = 30000;
  if (ngaySauNhan > 30) {
    return -1; // từ chối đổi trả
  }
  if (laVip) {
    phi = 0;
  }
  if (ngaySauNhan <= 7) {
    phi = 0;
  }
  return phi;
}
```

a) Số test tối thiểu để đạt 100% statement coverage? Cho ví dụ dữ liệu.

b) Số test tối thiểu để đạt 100% branch coverage? Cho ví dụ dữ liệu.

c) Bộ test ở câu b có thể bỏ sót loại lỗi nào?

<details><summary>Đáp án gợi ý</summary>

**a) 2 test.** (40, bất kỳ) chạy nhánh `return -1`. (5, true) chạy mọi câu lệnh còn lại, kể cả hai lệnh `phi = 0`. Không test nào chạy được cả `return -1` lẫn phần sau, nên cần ít nhất 2.

**b) 3 test.** Có ba quyết định, mỗi quyết định có kết quả đúng và sai.

| Test | Dữ liệu | Quyết định 1 (> 30) | Quyết định 2 (VIP) | Quyết định 3 (≤ 7) |
|---|---|---|---|---|
| A | (40, false) | Đúng | Không tới | Không tới |
| B | (5, true) | Sai | Đúng | Đúng |
| C | (10, false) | Sai | Sai | Sai |

Branch coverage bao hàm statement coverage (CTFL v4.0.1 mục 4.3.2), nên 3 test này cũng đạt 100% statement.

**c)** Lỗi biên: code viết `>= 30` thay cho `> 30` hoặc `< 7` thay cho `<= 7` vẫn cho cả ba test đạt, vì 40, 5, 10 đều xa biên. Cần thêm BVA tại 7/8 và 30/31. Thêm vào đó, nếu yêu cầu có điều kiện mà code không cài (ví dụ "hàng giảm giá không được đổi"), white-box không thể chỉ ra; syllabus gọi đây là defect of omission (CTFL v4.0.1 mục 4.3.3).

</details>

## Phần D: Tìm lỗ hổng trong bộ test case cho sẵn

### Câu 15. Bộ case rút tiền về tài khoản ngân hàng

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md), [Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md), [qa-fundamentals Bài 07](../qa-fundamentals/07-static-testing-va-review.md)

Quy tắc: rút từ ví về ngân hàng, mỗi lần 50.000 đ đến 10.000.000 đ, không vượt số dư, phí 3.300 đ trừ vào số dư (không trừ vào số tiền rút). Bộ case của đồng nghiệp:

| ID | Dữ liệu | Expected |
|---|---|---|
| TC1 | Số dư 5.000.000, rút 1.000.000 | Rút thành công |
| TC2 | Số dư 5.000.000, rút 2.000.000 | Rút thành công |
| TC3 | Số dư 5.000.000, rút 10.000 | Báo lỗi |
| TC4 | Số dư 5.000.000, rút 20.000.000 | Báo lỗi |
| TC5 | Số dư 100.000, rút "abc" và tài khoản ngân hàng bỏ trống | Báo lỗi |
| TC6 | Số dư 5.000.000, rút 3.000.000 | Hệ thống hoạt động đúng |

Liệt kê lỗ hổng và đề xuất case bổ sung.

<details><summary>Đáp án gợi ý</summary>

| Lỗ hổng | Case | Đề xuất |
|---|---|---|
| TC1, TC2, TC6 cùng một partition, không thêm thông tin | TC2, TC6 | Gộp hoặc thay bằng case biên |
| Không có case biên | Toàn bộ | 40.000 hoặc 49.000 (tùy đơn vị nhỏ nhất), 50.000, 10.000.000, vượt 10.000.000 |
| Không kiểm số dư không đủ, biên số dư có tính phí | Thiếu | Số dư 1.003.300 rút 1.000.000 (vừa đủ cả phí); số dư 1.003.299 rút 1.000.000 (thiếu 1 đồng cho phí) |
| Expected mơ hồ | TC1–TC6 | Nêu số dư sau rút (số dư − số rút − 3.300), thông báo lỗi cụ thể, trạng thái giao dịch |
| TC5 có hai giá trị invalid trong một case | TC5 | Tách thành hai case; nếu hệ thống báo lỗi trường đầu tiên, lỗi trường thứ hai bị che |
| TC4 thử 20.000.000 khi số dư 5.000.000 | TC4 | Không biết bị từ chối vì vượt hạn mức hay vì thiếu số dư; cần số dư lớn hơn 10.000.000 để cô lập hạn mức |
| Không có viewpoint đồng thời | Thiếu | Hai yêu cầu rút cùng lúc khi số dư chỉ đủ cho một; bấm rút hai lần |
| Không có case ngân hàng trả lỗi hoặc timeout | Thiếu | Tiền đã trừ ví nhưng ngân hàng báo thất bại: có hoàn lại không ([Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md), mục timeout không có nghĩa là thất bại) |

Lỗ hổng nặng nhất là biên số dư có tính phí và timeout ngân hàng, vì hai chỗ này là nơi lỗi tiền xảy ra. Tiêu chí một test case tốt (expected kiểm chứng được, mỗi case một mục tiêu) có ở [Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md).

</details>

### Câu 16. Bộ case khóa tài khoản sau nhiều lần đăng nhập sai

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 04](../test-design-techniques/04-chuyen-trang-thai-va-luong-nghiep-vu.md), [non-functional-testing Bài 03](../non-functional-testing/03-bao-mat-cho-tester.md)

Quy tắc: "Sai mật khẩu 5 lần liên tiếp thì khóa 30 phút. Đăng nhập đúng thì bộ đếm về 0." Bộ case hiện có:

1. Đăng nhập đúng: thành công.
2. Sai 1 lần: báo sai mật khẩu.
3. Sai 5 lần: tài khoản bị khóa.
4. Đang khóa, nhập đúng mật khẩu: báo đang khóa.
5. Sai 10 lần: tài khoản bị khóa.

Bộ case này thiếu gì?

<details><summary>Đáp án gợi ý</summary>

| Thiếu | Case đề xuất |
|---|---|
| Biên bộ đếm | Sai 4 lần rồi đăng nhập đúng: thành công, bộ đếm về 0 |
| Kiểm reset thật sự xảy ra | Sai 4, đúng 1, sai 4 tiếp: chưa khóa. Kiểm trạng thái tài khoản sau từng lần sai, không chỉ sau lần cuối: nếu bộ đếm không về 0, tài khoản đã bị khóa ngay lần sai đầu tiên sau lần đăng nhập đúng (lần sai thứ 5 tính tổng) |
| "Liên tiếp" | Sai 2, đúng, sai 3: chưa khóa |
| Biên thời gian khóa | Thử ở phút 29:59 (còn khóa) và 30:00 (mở), cần điều khiển đồng hồ |
| Sau khi hết khóa | Sai 1 lần sau khi mở khóa: bộ đếm bắt đầu lại từ 0 hay từ 5? |
| Phạm vi bộ đếm | Sai ở web 3 lần, ở app 2 lần: có khóa không? Gọi thẳng API có bị đếm không? |
| Thông báo | Thông báo khi khóa không tiết lộ tài khoản có tồn tại hay không |

Case 5 (sai 10 lần) không thêm thông tin: sau lần thứ 5, tài khoản đã khóa, nên các lần sau đều thuộc trạng thái "đang khóa". Vẽ mô hình trạng thái (bình thường với bộ đếm 0–4, đang khóa, hết khóa) sẽ thấy ngay case 5 trùng case 4, và các transition "đúng mật khẩu khi bộ đếm 4", "hết thời gian khóa" chưa được phủ.

</details>

### Câu 17. Bảng pairwise "đủ 100%"

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-design-techniques Bài 05](../test-design-techniques/05-pairwise-va-to-hop.md), [Kata 04](../test-design-katas/kata-04-pairwise.md)

Mô hình: Thiết bị (Android, iOS, Web), Thanh toán (Thẻ, Ví), Khách (Mới, Cũ). Đồng nghiệp nộp bảng 6 case và ghi "pairwise 100%".

| # | Thiết bị | Thanh toán | Khách |
|---|---|---|---|
| 1 | Android | Thẻ | Mới |
| 2 | Android | Ví | Cũ |
| 3 | iOS | Thẻ | Cũ |
| 4 | iOS | Ví | Mới |
| 5 | Web | Thẻ | Mới |
| 6 | Web | Thẻ | Cũ |

Bảng có thật sự phủ mọi cặp không? Nếu không, sửa thế nào mà không tăng số case? Trước khi sửa, bạn hỏi đồng nghiệp câu gì?

<details><summary>Đáp án gợi ý</summary>

Kiểm từng cặp tham số:

- Thiết bị × Thanh toán: thiếu **(Web, Ví)**; (Web, Thẻ) xuất hiện hai lần.
- Thiết bị × Khách: đủ 6 cặp.
- Thanh toán × Khách: đủ 4 cặp.

Sửa: đổi case 6 thành (Web, Ví, Cũ). Kiểm lại: (Thẻ, Cũ) vẫn có ở case 3, (Web, Cũ) vẫn có ở case 6, (Ví, Cũ) có ở case 2 và 6. Đủ mọi cặp với 6 case, đúng bằng cận dưới 3 × 2.

Câu cần hỏi trước: "Web có hỗ trợ Ví không?" Nếu không, (Web, Ví) là ràng buộc, bảng hiện tại đúng, nhưng báo cáo phải ghi ràng buộc đó thay vì ghi "100%" mà không giải thích. Nếu có hỗ trợ, đây là cặp bị quên, và người đọc báo cáo đã bị đánh lừa. Mục "Bỏ case không chạy được làm mất cặp" ở Bài 05 nêu cách kiểm bằng script thay vì đếm tay.

</details>

### Câu 18. Bộ regression hoàn tiền nhiều case nhưng vẫn mỏng

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md), [Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md), [qa-fundamentals Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md)

Bộ regression cho tính năng hoàn tiền một phần có 48 case. Thống kê:

| Nhóm | Số case | Tầng |
|---|---|---|
| Kiểm từng trường trên form yêu cầu hoàn (bắt buộc, độ dài, định dạng) | 30 | UI |
| Hoàn toàn bộ đơn, mỗi phương thức thanh toán một case | 4 | UI |
| Hoàn một phần với số tiền "hợp lệ" | 10 | UI |
| Hiển thị lịch sử hoàn tiền | 4 | UI |

Báo cáo ghi "100% yêu cầu có test". Bạn chỉ ra lỗ hổng gì và sắp xếp lại thế nào?

<details><summary>Đáp án gợi ý</summary>

Lỗ hổng theo rủi ro (nhận định):

| Thiếu | Vì sao rủi ro |
|---|---|
| Biên số tiền hoàn một phần: đúng bằng số còn lại có thể hoàn, vượt 1 đồng, hoàn nhiều lần cộng dồn vượt tổng đơn | Hoàn quá số đã thu là mất tiền |
| Hoàn lần hai cho cùng đơn khi lần một đang xử lý | Transition không hợp lệ và đồng thời; nơi hay sinh hoàn tiền hai lần ([Bài 04](../test-design-techniques/04-chuyen-trang-thai-va-luong-nghiep-vu.md), mục Hoàn tiền hai lần) |
| Callback cổng thanh toán đến trùng hoặc trễ | Retry và idempotency ([Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md)) |
| Làm tròn khi hoàn theo tỉ lệ, đơn có voucher | Lệch vài đồng trên nhiều giao dịch thành lệch đối soát |
| Đối soát dữ liệu sau hoàn | Oracle là truy vấn độc lập, không phải màn hình |

"100% yêu cầu có test" chỉ là requirement coverage: mỗi yêu cầu có ít nhất một case. Nó không nói case có kiểm đúng rủi ro không ([qa-fundamentals Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md), mục Vì sao 100% coverage vẫn sót).

Sắp xếp lại:

1. 30 case kiểm trường form chuyển xuống tầng API hoặc unit, hoặc gộp thành checklist; giữ 2–3 case UI.
2. Thêm case biên tiền, đồng thời, callback ở tầng API.
3. Giữ 2–3 luồng end-to-end hoàn một phần trên UI.
4. Gắn mỗi case với rủi ro, không chỉ với yêu cầu, để lần sau thấy ngay nhóm rủi ro nào chưa có case. Cách chia tầng và dọn bộ regression ở [Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md).

Số case có thể giảm từ 48 xuống khoảng 30 mà độ phủ rủi ro tăng; đây là ví dụ cho nguyên tắc "số test case không phải thước đo".

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, các mục 4.2.1 (EP, Each Choice), 4.2.2 (BVA 2-value và 3-value), 4.2.3 (decision table), 4.2.4 (state transition), 4.3.1–4.3.3 (statement, branch, giá trị của white-box), 4.4.2 (exploratory testing), 5.1.6 (test pyramid): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Quy ước mỗi case một giá trị invalid, cách đếm 1-switch, cận dưới pairwise và các đánh đổi: theo các bài trong [`test-design-techniques/`](../test-design-techniques/README.md), ghi là nhận định ở đó
- Các tình huống và số liệu trong bộ câu hỏi là tình huống minh họa, tự dựng
