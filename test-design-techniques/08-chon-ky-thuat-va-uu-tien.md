# Bài 08: Chọn kỹ thuật và ưu tiên test

Bài cuối của thư mục ghép các kỹ thuật lại: chọn và kết hợp kỹ thuật theo rủi ro và bối cảnh, ưu tiên test case để chạy, và thu gọn bộ test khi thời gian không đủ mà vẫn biết rõ mình đang chấp nhận rủi ro gì.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Bối cảnh quyết định cách test

ISTQB CTFL v4.0.1, mục 1.4.2: cách test phụ thuộc bối cảnh, gồm các bên liên quan, thành viên đội, lĩnh vực nghiệp vụ (độ quan trọng của test object, rủi ro, quy định), yếu tố kỹ thuật, ràng buộc dự án (phạm vi, thời gian, ngân sách, nguồn lực), tổ chức, SDLC và công cụ. Những yếu tố này ảnh hưởng đến test strategy, **kỹ thuật được dùng**, mức tự động hóa, **mức coverage cần đạt**, **mức chi tiết của testware** và báo cáo.

### Rủi ro quyết định kỹ thuật và độ sâu

Mục 5.2.1 và 5.2.3:

| Điểm | Nội dung |
|---|---|
| Risk level | Đo bằng risk likelihood và risk impact; mức càng cao càng cần xử lý |
| Cách đánh giá | Định lượng (likelihood × impact) hoặc định tính (risk matrix), hoặc kết hợp |
| Kết quả phân tích rủi ro dùng để | Xác định phạm vi test; test level và test type; **kỹ thuật và coverage cần đạt**; ước lượng công sức; **ưu tiên test để tìm defect quan trọng sớm nhất**; xem có cần hoạt động ngoài testing để giảm rủi ro không |

Mục 5.2.4 liệt kê các biện pháp giảm rủi ro bằng testing, trong đó có chọn tester phù hợp với loại rủi ro, mức độc lập phù hợp, review và static analysis, **kỹ thuật và mức coverage phù hợp**, test type phù hợp, dynamic testing gồm cả regression. Các lựa chọn khác ngoài testing gồm chấp nhận rủi ro, chuyển giao rủi ro, kế hoạch dự phòng.

### Ma trận chọn kỹ thuật

Bảng dưới là nhận định, ghép hình dạng của test condition ([Bài 01](01-tu-yeu-cau-den-test-case.md)) với mức rủi ro:

| Hình dạng condition | Rủi ro thấp | Rủi ro trung bình | Rủi ro cao |
|---|---|---|---|
| Miền giá trị có ngưỡng | EP, mỗi partition một case | EP + BVA 2-value | EP + BVA 3-value, kiểm ở tầng API |
| Tổ hợp điều kiện | Gộp cột mạnh, chạy cột chính | Bảng gộp, 100% cột khả thi | Bảng đầy đủ hoặc gộp thận trọng, chọn giá trị "–" ít đặc quyền |
| Vòng đời đối tượng | All states | 0-switch | 0-switch + transition không hợp lệ ưu tiên; 1-switch cho trạng thái nhiều đường vào; all transitions nếu safety-critical (mục 4.2.4) |
| Nhiều tham số cấu hình | Each Choice | Pairwise | Pairwise + seed + 3-way cho nhóm tương tác |
| Đặc tả mỏng, vùng mới | Checklist | Exploratory có charter | Exploratory nhiều phiên + error guessing từ dữ liệu defect |
| Code logic phức tạp | | Branch coverage ở unit test | Branch coverage + review code, biên, điều kiện ghép |

Syllabus nêu kỹ thuật dựa trên kinh nghiệm bổ sung cho black-box và white-box (mục 4.1). Trong thực tế, vùng rủi ro cao gần như luôn cần ít nhất một kỹ thuật hệ thống và một kỹ thuật kinh nghiệm.

### Ưu tiên test case

Mục 5.1.5: sau khi test case và test procedure được gom vào test suite, sắp xếp chúng trong test execution schedule. Ba chiến lược phổ biến nhất:

| Chiến lược | Cách sắp xếp |
|---|---|
| Risk-based | Theo kết quả phân tích rủi ro (mục 5.2.3); test phủ rủi ro quan trọng nhất chạy trước |
| Coverage-based | Theo coverage (ví dụ statement coverage); test có coverage cao nhất chạy trước. Biến thể additional coverage: chạy test có coverage cao nhất trước, mỗi test tiếp theo là test bổ sung nhiều coverage nhất |
| Requirements-based | Theo độ ưu tiên của yêu cầu mà test trace về; độ ưu tiên do các bên liên quan đặt |

Hai giới hạn syllabus nêu:

- **Phụ thuộc**: nếu test ưu tiên cao phụ thuộc test ưu tiên thấp, test ưu tiên thấp phải chạy trước.
- **Nguồn lực**: thứ tự phải tính đến công cụ, môi trường, con người chỉ có trong một khung giờ.

### Bộ tối thiểu và bộ đầy đủ

Nhận định: nên thiết kế bộ test theo tầng ngay từ đầu, để khi bị cắt thời gian chỉ cần chọn tầng, không phải chọn lại từng case.

| Tầng | Nội dung | Khi nào chạy |
|---|---|---|
| T1: tối thiểu | Luồng chính của tính năng rủi ro cao; biên và quy tắc liên quan tiền, pháp lý, bảo mật; smoke của tính năng liên quan | Luôn chạy, kể cả khi chỉ còn vài giờ |
| T2: tiêu chuẩn | Đủ coverage item theo kỹ thuật đã chọn cho rủi ro trung bình trở lên; transition không hợp lệ ưu tiên; exploratory theo charter rủi ro | Lịch bình thường |
| T3: đầy đủ | 3-value cho mọi biên, bảng đầy đủ, pairwise mở rộng, rủi ro thấp, kiểm giao diện chi tiết | Khi có thời gian, release lớn, hoặc thay đổi kiến trúc |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Bị cắt một nửa thời gian test

**Tình huống minh họa.** Release dời sớm 3 ngày; thời gian test còn 2 ngày thay vì 5. PO hỏi "có test kịp không?".

Senior không trả lời "có" hoặc "không". Senior trả lời bằng phạm vi và rủi ro: "Trong 2 ngày chạy được T1 và một nửa T2. Phần chưa chạy gồm: giao diện tiếng Anh, pairwise thiết bị cũ, 3-value cho các biên không liên quan tiền. Rủi ro còn lại: lỗi hiển thị tiếng Anh, lỗi trên Android 10 trở xuống. Nếu chấp nhận thì release; nếu không, cần thêm 1 ngày cho phần Android." Quyết định thuộc về PO, dựa trên thông tin cụ thể.

### 2. Ưu tiên theo thứ tự trong tài liệu

**Tình huống minh họa.** Tester chạy test theo thứ tự trong bộ test (đăng ký, đăng nhập, hồ sơ, giỏ hàng, thanh toán). Đến ngày cuối mới tới thanh toán, phát hiện lỗi chặn release; developer không kịp sửa.

Senior sắp xếp lại theo rủi ro (mục 5.1.5): thanh toán và voucher chạy ngày đầu để defect nghiêm trọng lộ ra sớm, còn thời gian sửa và test lại. Phụ thuộc kỹ thuật (đăng nhập phải chạy được) xử lý bằng một smoke ngắn đầu ngày, không bằng cách chạy hết module đăng nhập trước.

### 3. Môi trường chỉ có trong khung giờ

**Tình huống minh họa.** Sandbox của cổng thanh toán đối tác chỉ mở 14h–17h. Kế hoạch xếp test thanh toán vào buổi sáng theo độ ưu tiên; cả buổi sáng bị chặn.

Syllabus nêu thứ tự chạy phải tính đến nguồn lực chỉ có trong khung giờ nhất định (mục 5.1.5). Senior xếp test thanh toán vào 14h–17h, buổi sáng chạy phần rủi ro cao không cần sandbox, và chuẩn bị dữ liệu trước để không lãng phí khung giờ.

### 4. Cùng kỹ thuật cho mọi thứ

**Tình huống minh họa.** Đội quy định "mọi trường nhập liệu phải có 3-value BVA và mọi tính năng phải có decision table". Bộ test phình ra, tester mất thời gian cho màn hình cấu hình nội bộ, trong khi luồng hoàn tiền chỉ có vài case.

Quy định cứng bỏ qua bối cảnh (mục 1.4.2) và rủi ro (mục 5.2.3). Senior đổi quy định thành hướng dẫn theo ma trận rủi ro: kỹ thuật và độ sâu được chọn theo mức rủi ro của từng vùng, ghi lý do trong test plan.

## Ví dụ: release "Voucher và thanh toán mới" trong 2 ngày

Bối cảnh giả định: Shop A phát hành voucher ([Bài 01](01-tu-yeu-cau-den-test-case.md)) cùng trang thanh toán viết lại. Thời gian test: 2 ngày, 2 tester.

### Bước 1: risk register rút gọn

Likelihood và impact chấm 1–5, risk level = likelihood × impact (cách định lượng, mục 5.2.3).

| ID | Rủi ro | Likelihood | Impact | Level |
|---|---|---|---|---|
| R1 | Tính sai số tiền giảm (làm tròn, trần) | 4 | 5 | 20 |
| R2 | Callback thanh toán lặp gây trừ tiền hoặc hoàn tiền hai lần | 3 | 5 | 15 |
| R3 | Voucher dùng quá số lượt khi nhiều người dùng cùng lúc | 3 | 4 | 12 |
| R4 | Trang thanh toán lỗi trên thiết bị hoặc trình duyệt cũ | 3 | 3 | 9 |
| R5 | Thông báo lỗi sai nội dung, sai ngôn ngữ | 3 | 2 | 6 |
| R6 | Giao diện lệch trên màn hình nhỏ | 2 | 2 | 4 |

```mermaid
quadrantChart
    title Risk register theo likelihood và impact
    x-axis Likelihood thấp --> Likelihood cao
    y-axis Impact thấp --> Impact cao
    R1 level 20: [0.7, 0.9]
    R2 level 15: [0.5, 0.9]
    R3 level 12: [0.5, 0.7]
    R4 level 9: [0.5, 0.5]
    R5 level 6: [0.5, 0.3]
    R6 level 4: [0.3, 0.3]
```

*Hình: Sáu rủi ro của bảng trên đặt theo likelihood và impact (thang 1–5, mỗi bậc là 0,2 trên trục). Vạch chia giữa mỗi trục là bậc 3 (trung bình), nên các điểm có likelihood 3 (R2–R5) nằm đúng trên vạch dọc; hình không xếp loại theo góc phần tư. Tầng ở bước 2 xếp theo ngưỡng level đội tự đặt trong ví dụ: level ≥ 12 vào T1 (R1, R2, R3), 6–11 vào T2 (R4, R5), dưới 6 vào T3 (R6).*

### Bước 2: kỹ thuật và tầng theo rủi ro

| Rủi ro | Kỹ thuật | Coverage mục tiêu | Tầng |
|---|---|---|---|
| R1 | EP + BVA 3-value cho ngưỡng tối thiểu và trần; case làm tròn | 100% partition, 100% coverage item 3-value | T1 |
| R2 | State transition: 0-switch + transition không hợp lệ "callback lặp"; test tích hợp với service virtualization | 100% valid transitions; 3 transition không hợp lệ ưu tiên | T1 |
| R3 | Error guessing (đồng thời): hai phiên cùng dùng lượt cuối | 1 kịch bản đồng thời | T1 |
| R4 | Pairwise thiết bị × trình duyệt × thanh toán, có ràng buộc | 100% cặp hợp lệ | T2 (T1 chỉ seed 2 tổ hợp phổ biến nhất) |
| R5 | Checklist thông báo, EP theo loại lỗi | Mỗi loại lỗi một case | T2 |
| R6 | Exploratory ngắn trên 2 kích thước màn hình | 1 phiên 45 phút | T3 |

### Bước 3: lịch chạy

| Thời gian | Nội dung | Lý do thứ tự |
|---|---|---|
| Ngày 1, 8h30–9h | Smoke: đăng nhập, thêm giỏ, mở trang thanh toán | Phụ thuộc kỹ thuật của mọi test sau (mục 5.1.5) |
| Ngày 1, 9h–12h | R1: biên và làm tròn; R3: kịch bản đồng thời | Rủi ro cao nhất, không cần sandbox |
| Ngày 1, 14h–17h | R2: luồng thanh toán và callback | Sandbox đối tác chỉ mở 14h–17h (ràng buộc nguồn lực) |
| Ngày 2, 9h–12h | Test lại defect ngày 1; R4 pairwise | Defect T1 cần được xác nhận sớm |
| Ngày 2, 14h–16h | R5; R2 test lại nếu cần (trong khung sandbox) | |
| Ngày 2, 16h–17h | R6 nếu còn thời gian; báo cáo | T3 là phần có thể cắt |

### Bước 4: additional coverage prioritization cho regression

Bốn test regression tự động phủ các coverage item A–G (ví dụ các nhánh code hoặc các AC):

| Test | Coverage item | Số item |
|---|---|---|
| T-a | A, B, C | 3 |
| T-b | C, D | 2 |
| T-c | D, E, F, G | 4 |
| T-d | A, E | 2 |

- Coverage-based: T-c (4), T-a (3), T-b (2), T-d (2).
- Additional coverage: T-c trước (4 item). Còn lại A, B, C: T-a bổ sung 3, T-b bổ sung 1, T-d bổ sung 1, nên chọn T-a. Sau 2 test đã phủ đủ 7/7 item; T-b và T-d không bổ sung gì (mục 5.1.5).

Khi chỉ còn thời gian cho 2 test, additional coverage cho 100% item; thứ tự coverage-based thuần cũng chọn đúng T-c và T-a ở đây, nhưng trong bộ lớn hai cách thường khác nhau nhiều vì coverage-based không tính phần trùng lặp.

### Bước 5: báo cáo khi bị cắt

Nếu chỉ chạy được T1 và một phần T2, báo cáo nêu: rủi ro đã giảm (R1, R2, R3 với coverage đạt được), rủi ro còn lại (R4 chỉ phủ 2 tổ hợp phổ biến, R5 chưa chạy, R6 chưa chạy), defect còn mở theo severity. Trace từ kết quả test về rủi ro giúp đánh giá rủi ro còn lại (mục 1.4.4).

## Lỗi hay gặp

- **Chọn kỹ thuật theo thói quen, không theo rủi ro.** Một kỹ thuật cho mọi thứ lãng phí ở vùng thấp, thiếu ở vùng cao.
- **Chạy theo thứ tự tài liệu.** Defect nghiêm trọng lộ ra muộn, không còn thời gian sửa (mục 5.1.5).
- **Bỏ qua phụ thuộc và khung giờ của môi trường.** Lịch theo ưu tiên lý thuyết nhưng không chạy được.
- **Mọi case đều "High".** Không còn khả năng ưu tiên khi bị cắt thời gian.
- **Cắt test mà không nói rủi ro còn lại.** Người ra quyết định không biết mình đang chấp nhận gì.
- **Risk register làm một lần rồi để đó.** Rủi ro thay đổi khi có defect mới, khi phạm vi đổi; cần theo dõi (risk monitoring, mục 5.2.4).
- **Chỉ dùng coverage-based cho regression.** Không tính phần trùng lặp; additional coverage hoặc risk-based thường hợp lý hơn khi thời gian ít.

## Câu hỏi tự kiểm

1. Thời gian test bị cắt từ 5 ngày xuống 2 ngày. PO hỏi "có kịp không?". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Trả lời bằng phạm vi và rủi ro, không bằng "có" hoặc "không":
- Trong 2 ngày chạy được những tầng nào (T1, một phần T2).
- Phần nào không chạy, tương ứng rủi ro nào còn lại, mức độ ra sao.
- Phương án: thêm thời gian cho phần cụ thể, giảm phạm vi release (tắt tính năng rủi ro bằng feature flag), hoặc chấp nhận rủi ro.

Tester cung cấp thông tin, PO quyết định. Nếu bộ test đã được thiết kế theo tầng từ đầu, câu trả lời này mất vài phút thay vì vài giờ.

</details>

2. Bạn có 3 chiến lược ưu tiên trong syllabus. Với regression trước một bản vá khẩn cho lỗi tính phí, bạn chọn chiến lược nào?

<details><summary>Đáp án gợi ý</summary>

Risk-based là chính: test quanh vùng tính phí và các vùng gọi chung code bị sửa chạy trước (mục 5.1.5, 5.2.3). Kết hợp additional coverage nếu có dữ liệu coverage: chọn test bổ sung nhiều nhánh nhất trong module bị sửa để phủ rộng nhanh.

Requirements-based ít hữu ích trong tình huống này vì độ ưu tiên yêu cầu không phản ánh vùng code vừa thay đổi. Đừng quên confirmation testing cho chính defect đã sửa, chạy đầu tiên.

</details>

3. Test ưu tiên cao nhất (thanh toán) cần tài khoản đã xác thực eKYC, việc mà bộ test xếp ở mức ưu tiên thấp. Xếp lịch thế nào?

<details><summary>Đáp án gợi ý</summary>

Theo mục 5.1.5: test ưu tiên cao phụ thuộc test ưu tiên thấp thì test ưu tiên thấp phải chạy trước. Nhưng chỉ cần phần tối thiểu: tạo tài khoản đã xác thực (bằng dữ liệu chuẩn bị sẵn hoặc một case eKYC thành công), không cần chạy toàn bộ module eKYC trước.

Cách tốt hơn về lâu dài: chuẩn bị dữ liệu test (tài khoản đã xác thực) trong bước test implementation, để giảm phụ thuộc giữa các test.

</details>

4. Đội quy định "mọi trường nhập liệu phải có 3-value BVA". Bạn có đồng ý không?

<details><summary>Đáp án gợi ý</summary>

Không đồng ý với quy định cứng. Syllabus nêu kỹ thuật và mức coverage nên phụ thuộc bối cảnh (mục 1.4.2) và rủi ro (mục 5.2.3, 5.2.4). 3-value cho trường ít rủi ro tốn công mà ít giá trị; công đó nên dồn vào vùng tiền, quyền truy cập, pháp lý.

Đề xuất: hướng dẫn theo ma trận rủi ro (3-value cho biên rủi ro cao, 2-value cho trung bình, EP cho thấp), ghi lý do lựa chọn trong test plan để người review kiểm được.

</details>

5. Risk register được lập đầu dự án, 2 tháng không cập nhật. Giữa sprint, một defect nghiêm trọng xuất hiện ở module xuất hóa đơn vốn được chấm rủi ro thấp. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Đây là tín hiệu rủi ro đã thay đổi. Risk monitoring (mục 5.2.4) nhằm phát hiện rủi ro mới và cải thiện đánh giá.

- Chấm lại likelihood của module hóa đơn (defect cluster: chỗ có một defect thường có thêm).
- Nâng kỹ thuật và độ sâu cho module này (từ checklist lên EP, BVA, decision table cho quy tắc thuế).
- Sắp xếp lại lịch chạy: đưa test hóa đơn lên trước (syllabus nêu ví dụ control directive là ưu tiên lại test khi rủi ro đã xác định trở thành vấn đề thật, mục 5.3).
- Đặt lịch rà risk register định kỳ, ví dụ mỗi sprint.

</details>

6. Bộ regression có 400 test tự động, chạy 6 giờ. Đội muốn có bản chạy 30 phút cho mỗi pull request. Bạn chọn test thế nào?

<details><summary>Đáp án gợi ý</summary>

- Additional coverage prioritization (mục 5.1.5): chọn tập test nhỏ phủ nhiều nhánh hoặc AC nhất, bỏ test trùng lặp.
- Cộng risk-based: luôn có test cho luồng tiền, đăng nhập, phân quyền.
- Nếu công cụ hỗ trợ, chọn thêm test liên quan đến file thay đổi trong pull request (nhận định: test impact analysis, ngoài CTFL).

Bộ 400 test chạy đầy đủ hằng đêm. Theo dõi defect mà bộ 30 phút bỏ sót nhưng bộ đầy đủ bắt được, để điều chỉnh tập con.

</details>

7. Trong buổi lập kế hoạch, developer đề xuất bỏ exploratory vì "đã có đủ test case theo kỹ thuật hệ thống". Với tính năng thanh toán mới viết lại, bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Kỹ thuật hệ thống phủ những gì đặc tả nói; tính năng viết lại có rủi ro ở những gì đặc tả không nói: hành vi cũ bị mất, tương tác mới, tình huống gián đoạn. Syllabus nêu kỹ thuật kinh nghiệm phát hiện được defect mà black-box và white-box bỏ sót (mục 4.1).

Đề xuất giữ 1–2 phiên exploratory có charter nhắm rủi ro cụ thể (gián đoạn mạng khi thanh toán, so sánh hành vi với bản cũ), time box rõ, có debriefing. Chi phí nhỏ so với rủi ro tiền thật.

</details>

8. Bạn được hỏi "bộ test tối thiểu" cho tính năng voucher là gì. Bạn dựa vào tiêu chí nào để chọn?

<details><summary>Đáp án gợi ý</summary>

Bộ tối thiểu (T1) không phải là "ít case nhất", mà là ít case nhất vẫn giảm được các rủi ro không chấp nhận được:
- Luồng chính áp mã thành công.
- Biên tối thiểu và trần giảm giá, làm tròn (rủi ro tiền).
- Một lần dùng mỗi tài khoản và hết lượt (rủi ro lạm dụng).
- Hết hạn theo giờ đúng múi giờ.

Tiêu chí: risk level cao nhất (mục 5.2.3), yêu cầu PO đánh giá quan trọng nhất (requirements-based, mục 5.1.5), và defect cũ từng gặp ở tính năng tương tự. Ghi rõ những gì nằm ngoài T1 để người ra quyết định biết phần chưa phủ.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.2 (bối cảnh), 1.4.4 (traceability và rủi ro còn lại), 4.1, 4.2.4, 5.1.5 (Test Case Prioritization), 5.2.1, 5.2.3 (Product Risk Analysis), 5.2.4 (Product Risk Control), 5.3 (control directive): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Nhận định (không có trong syllabus): ma trận chọn kỹ thuật theo rủi ro, mô hình bộ test theo tầng T1–T3, test impact analysis, cách viết báo cáo khi bị cắt thời gian.
