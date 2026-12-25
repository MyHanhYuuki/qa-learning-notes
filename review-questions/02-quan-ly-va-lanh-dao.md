# Ôn tập 02: Quản lý kiểm thử và dẫn dắt

Bộ câu hỏi tự kiểm cho vai trò QA lead: ước lượng, phân việc, báo cáo, quản lý rủi ro, phân tích nguyên nhân gốc và làm việc với các bên liên quan.

- **Cấp độ**: nâng cao
- **Loại**: câu hỏi tự kiểm
- **Thời gian làm**: khoảng 100 phút nếu tự làm trước từng câu
- **Cập nhật**: 2026-12-25

Cách dùng bộ câu hỏi ở [README thư mục](README.md). Nhiều câu có phần tính toán; đáp án ghi rõ phép tính để bạn đối chiếu từng bước. Công thức và khái niệm ISTQB trích theo số mục của syllabus CTFL v4.0.1; ngưỡng, thang điểm và cách làm thực tế là nhận định.

## Phần A: Ước lượng

### Câu 1. Cộng three-point cho ba gói việc

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 01](../test-management/01-uoc-luong-test.md)

Ba gói việc test, đơn vị ngày-người:

| Gói | Lạc quan (a) | Khả dĩ nhất (m) | Bi quan (b) |
|---|---|---|---|
| G1 Tích hợp cổng thanh toán | 4 | 6 | 14 |
| G2 Màn hình cấu hình | 2 | 3 | 4 |
| G3 Đối soát cuối ngày | 5 | 8 | 17 |

G1 và G3 cùng phụ thuộc sandbox của một đối tác. Tính E và SD từng gói, tổng E, tổng SD theo hai cách, rồi đề xuất con số cam kết.

<details><summary>Đáp án gợi ý</summary>

Công thức: E = (a + 4m + b) / 6, SD = (b − a) / 6 (CTFL v4.0.1 mục 5.1.4).

| Gói | E | SD |
|---|---|---|
| G1 | (4 + 24 + 14) / 6 = 7 | 10 / 6 ≈ 1,67 |
| G2 | (2 + 12 + 4) / 6 = 3 | 2 / 6 ≈ 0,33 |
| G3 | (5 + 32 + 17) / 6 = 9 | 12 / 6 = 2 |
| Tổng | 19 | |

Hai cách cộng SD (nhận định, theo [Bài 01](../test-management/01-uoc-luong-test.md) mục Three-point cho cả gói việc):

- Cộng thẳng: 1,67 + 0,33 + 2 = **4,0**, giả định mọi gói cùng trễ.
- Căn bậc hai tổng bình phương: √(2,78 + 0,11 + 4) ≈ **2,6**, giả định các gói độc lập.

G1 và G3 chung một nguyên nhân trễ (sandbox đối tác) và chiếm phần lớn sai số, nên giả định độc lập không đúng. Báo khoảng gần cách cộng thẳng: 19 ± 4.

Cam kết đề xuất: khoảng 23 ngày-người, ghi rõ hai thành phần: ước lượng 19 và buffer sai số 4 có tên, kèm giả định "sandbox đối tác sẵn sàng từ ngày X". Nếu PM cần con số nhỏ hơn, thảo luận chuyển sang phạm vi hoặc rủi ro chấp nhận, không ép ước lượng.

</details>

### Câu 2. Story point không tính công test

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 01](../test-management/01-uoc-luong-test.md), [agile-testing Bài 01](../agile-testing/01-kiem-thu-trong-agile-va-devops.md)

Trong Planning Poker, developer ra điểm theo công code. Tester ít khi giơ thẻ. Ba sprint liền, story "xong code" dồn lại cuối sprint và bị đẩy sang sprint sau vì chưa test xong. Bạn đề xuất thay đổi gì?

<details><summary>Đáp án gợi ý</summary>

Planning Poker là một biến thể của Wideband Delphi, trong đó từng chuyên gia ước lượng độc lập rồi thảo luận khi lệch (CTFL v4.0.1 mục 5.1.4). Nếu tester không giơ thẻ, ước lượng thiếu đúng phần chuyên môn mà Delphi cần.

Đề xuất (nhận định):

1. **Điểm là công của cả đội** để đưa story đạt DoD, gồm cả test. Tester ra thẻ như mọi người; khi thẻ tester lệch xa, đó là tín hiệu có rủi ro test chưa ai thấy, ví dụ cần dữ liệu đặc biệt hoặc môi trường đối tác.
2. **Dùng dữ liệu ba sprint vừa qua**: số story trượt vì chưa test, thời gian chờ ở cột "Chờ test". Đây là bằng chứng, không phải ý kiến.
3. **Giảm hiện tượng dồn cuối sprint**: chia story nhỏ hơn, test sớm từng phần, developer viết test ở tầng thấp. Xem phần "Tester bị dồn cuối sprint" ở [agile-testing Bài 01](../agile-testing/01-kiem-thu-trong-agile-va-devops.md).
4. **Đo lại sau hai sprint**: tỉ lệ story hoàn thành trong sprint có tăng không.

Không nên tách "điểm dev" và "điểm test" thành hai con số riêng, vì cách đó củng cố tư duy chuyền tay thay vì cả đội cùng hoàn thành.

</details>

### Câu 3. Ước lượng khi tiếp nhận hệ thống cũ

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 01](../test-management/01-uoc-luong-test.md), [Bài 02](../test-management/02-lap-ke-hoach-va-wbs.md), [qa-fundamentals Bài 03](../qa-fundamentals/03-cap-do-va-loai-kiem-thu.md)

Công ty nhận chuyển đổi một hệ thống quản lý kho 8 năm tuổi sang nền tảng mới. Không có tài liệu, không có test case, đội cũ đã nghỉ. Khách hàng muốn biết trong một tuần "test migration mất bao lâu". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Không có dữ liệu lịch sử thì không dùng được ratio hay extrapolation; three-point với khoảng quá rộng thì vô nghĩa. Syllabus nêu ước lượng việc nhỏ thường chính xác hơn việc lớn, nên việc lớn cần chia nhỏ (CTFL v4.0.1 mục 5.1.4).

Cách làm (nhận định):

1. **Đề xuất một giai đoạn khảo sát có thời hạn**, ví dụ 5 ngày, với đầu ra rõ: danh sách module, khối lượng dữ liệu, các luồng nghiệp vụ chính theo người dùng thật, danh sách quy tắc tính toán phải giữ nguyên.
2. **Đưa khoảng ước lượng sơ bộ kèm giả định** ngay tuần này, nói rõ đây là con số có sai số lớn và sẽ thu hẹp sau khảo sát. Ví dụ: "40–90 ngày-người, phụ thuộc số quy tắc tính tồn kho và chất lượng dữ liệu cũ".
3. **Chia WBS migration** sau khảo sát: đối soát dữ liệu (đếm, tổng, bản ghi mồ côi), regression chức năng theo luồng, hiệu năng với khối lượng thật, kiểm thử rollback. Migration không phải "chỉ là chuyển dữ liệu" ([qa-fundamentals Bài 03](../qa-fundamentals/03-cap-do-va-loai-kiem-thu.md)).
4. **Ước lượng lại tại mốc đã hẹn**, không đợi đến khi trễ.

Điều khách hàng cần là một con số có thể ra quyết định. Một khoảng có giả định và có ngày thu hẹp hữu ích hơn một con số đẹp sẽ sai.

</details>

## Phần B: Phân việc

### Câu 4. Phân bổ năm gói việc cho bốn người

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md)

Đội: An (senior, giỏi thanh toán và bảo mật), Bình (trung cấp, giỏi API), Chi (trung cấp, giỏi UI và mobile), Dũng (junior, vào được 1 tháng). Gói việc sprint này:

1. Đổi luồng hoàn tiền (rủi ro cao).
2. API báo giá phí giao hàng mới (rủi ro trung bình).
3. Màn hình hồ sơ trên app (rủi ro thấp).
4. Regression trước release.
5. Xác minh 15 bug đã sửa.

Bạn giao thế nào? Giải thích theo ba trục kỹ năng, rủi ro, phát triển.

<details><summary>Đáp án gợi ý</summary>

| Gói | Người chính | Người phụ | Lý do |
|---|---|---|---|
| 1 Hoàn tiền | An | Bình (phần API) | Rủi ro cao cần người giỏi nhất; Bình học thêm nghiệp vụ tiền để giảm phụ thuộc vào An |
| 2 API phí giao | Bình | Dũng (pair 2 buổi) | Đúng kỹ năng; Dũng học API qua việc thật, rủi ro vừa phải |
| 3 Hồ sơ app | Dũng | Chi review case | Rủi ro thấp, việc trọn vẹn để junior tự làm và được review |
| 4 Regression | Chi điều phối | Cả đội theo vùng | Chi nắm UI rộng nhất; chia theo vùng để mỗi người chạy phần mình hiểu |
| 5 Xác minh bug | Người báo bug | | Người báo hiểu bug nhất; đặt giới hạn tồn ở cột "Chờ xác minh" |

Ba trục ([Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md), mục Phân bổ theo ba trục): kỹ năng quyết định ai làm nhanh nhất; rủi ro quyết định ai không được sai; phát triển quyết định ai cần học để đội không phụ thuộc một người. Syllabus cũng nêu chọn tester có kinh nghiệm và kỹ năng phù hợp với loại rủi ro là một cách giảm product risk (CTFL v4.0.1 mục 5.2.4).

Điểm hay bị quên: An đang là điểm phụ thuộc duy nhất cho thanh toán. Phân bổ sprint này cố ý đặt Bình bên cạnh An để giảm rủi ro đó.

</details>

### Câu 5. Cột "Chờ test" luôn đầy

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md), [agile-testing Bài 01](../agile-testing/01-kiem-thu-trong-agile-va-devops.md)

Đội 6 developer, 2 tester. Board luôn có 8–10 thẻ ở cột "Chờ test". Developer vẫn kéo story mới vào "Đang code" vì "phần mình xong rồi". PM đề nghị tuyển thêm tester. Bạn phân tích và đề xuất gì trước khi đồng ý tuyển?

<details><summary>Đáp án gợi ý</summary>

Triệu chứng là nút cổ chai ở test, nhưng nguyên nhân có thể nằm ở cách cả đội làm việc (nhận định):

- Developer đo "xong" là xong code, không phải xong story.
- Không có giới hạn WIP, nên đầu vào của test không bị kiểm soát.
- Test bắt đầu muộn: tester chỉ nhận thẻ khi code xong, không tham gia từ lúc làm rõ AC.
- Tầng test thấp mỏng, nên tester tìm nhiều lỗi đơn giản, mỗi thẻ quay vòng nhiều lần.

Đề xuất theo thứ tự:

1. **Đặt WIP limit cho "Chờ test" và "Đang test"**. Khi cột đầy, developer không kéo story mới mà giúp đẩy thẻ đang tắc: viết thêm test API, chuẩn bị dữ liệu, xác minh bug dưới hướng dẫn của tester.
2. **Đo dữ liệu hai sprint**: thời gian chờ trung bình, số vòng quay lại của mỗi thẻ, tỉ lệ bug "đơn giản" mà unit test bắt được.
3. **Đưa test sớm hơn**: tester tham gia làm rõ AC; developer viết test cho AC trước khi giao.
4. **Sau đó mới quyết định tuyển**: nếu dữ liệu cho thấy thẻ đã ít quay vòng mà vẫn tắc, tuyển là đúng.

Tuyển thêm tester khi chưa sửa cách làm thường chỉ chuyển chỗ tắc, vì developer sẽ đẩy nhiều hơn. Whole team approach là cơ sở cho đề xuất này ([agile-testing Bài 01](../agile-testing/01-kiem-thu-trong-agile-va-devops.md)).

</details>

### Câu 6. Báo cáo "đúng tiến độ" nhưng giao trễ

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md), [Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md)

Một tester làm remote báo mỗi ngày trong standup "đang làm, đúng tiến độ", nhưng hai lần liền đến hạn mới báo chưa xong một nửa. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Không nên kết luận ngay về thái độ. Nguyên nhân hay gặp (nhận định): task quá to nên "đúng tiến độ" không kiểm được; tester ngại báo bị chặn; không có định nghĩa "xong" cho task.

Hành động:

1. **Nói chuyện riêng**, hỏi chuyện gì xảy ra ở hai lần trễ, tìm điểm bị chặn thật.
2. **Chia task nhỏ, mỗi task tối đa một ngày, có đầu ra kiểm được**: "viết xong 12 case cho AC1–AC3 và gửi review", không phải "test tính năng X".
3. **Đổi câu hỏi standup** từ "đúng tiến độ không" sang "hôm qua xong task nào, hôm nay xong task nào, có gì chặn".
4. **Tạo kênh báo bị chặn ngay**, không đợi standup ([Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md), mục Xử lý task bị chặn).
5. **Theo dõi hai tuần.** Nếu task nhỏ vẫn trễ đều, đó là vấn đề năng lực hoặc động lực, cần trao đổi chính thức.

Với đội phân tán, giao tiếp trang trọng hơn có thể phù hợp vì không gặp trực tiếp được (CTFL v4.0.1 mục 5.3.3); task nhỏ có đầu ra rõ là một dạng của sự trang trọng đó.

</details>

## Phần C: Theo dõi và báo cáo

### Câu 7. Viết báo cáo năm dòng cho giám đốc khối

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md)

Dữ liệu cuối ngày, còn 3 ngày làm việc đến go/no-go:

- Đã chạy 320/400 case; 290 đạt, 30 trượt.
- 80 case chưa chạy, trong đó 35 thuộc luồng thanh toán trả góp (rủi ro cao).
- 12 bug đang mở: 2 critical ở thanh toán trả góp, 4 major, 6 minor.
- Môi trường staging hỏng cả ngày hôm qua.
- Đối tác trả góp hẹn sửa lỗi sandbox vào ngày mai.

Viết báo cáo tối đa 5 dòng cho giám đốc khối.

<details><summary>Đáp án gợi ý</summary>

Một phương án:

1. **Kết luận:** Chưa đủ điều kiện go. Dự kiến đủ điều kiện nếu sandbox đối tác hoạt động lại vào ngày mai.
2. **Rủi ro chính:** Thanh toán trả góp còn 2 lỗi critical và 35/80 case chưa chạy, vì phụ thuộc sandbox đối tác.
3. **Phần còn lại:** Các luồng khác đã chạy, không có lỗi critical; 4 lỗi major đang được sửa.
4. **Cần quyết định:** Nếu sandbox chưa sẵn sàng ngày mai, chọn (a) lùi go/no-go 2 ngày hoặc (b) release và tắt trả góp bằng feature flag.
5. **Mốc báo tiếp:** 17h ngày mai.

Vì sao viết vậy (nhận định):

- Giám đốc cần quyết định và rủi ro, không cần "320/400 case".
- Tỉ lệ đạt 90,6% bỏ qua sự thật là phần rủi ro cao nhất chưa được test.
- Báo cáo cho các đối tượng khác nhau cần thông tin khác nhau (CTFL v4.0.1 mục 5.3.2). Bản chi tiết có số case, bug, môi trường gửi đội và PM.
- Dòng 4 biến báo cáo thành lựa chọn có thể quyết định, đúng tinh thần test control ([Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), mục Từ monitoring sang control).

</details>

### Câu 8. Báo cáo xanh ba tuần, đỏ tuần cuối

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), [quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md)

Dự án 4 tuần. Ba tuần đầu, báo cáo tuần ghi "Xanh: 75% case đã viết, 0 bug critical". Tuần cuối báo "Đỏ: 40 bug mở, 6 critical". Ban dự án hỏi vì sao không ai cảnh báo sớm. Phân tích nguyên nhân trong cách báo cáo và đề xuất thay đổi.

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân (nhận định):

- **Chỉ số chọn sai giai đoạn.** "Case đã viết" đo hoạt động chuẩn bị, không đo sản phẩm. "0 bug critical" khi chưa chạy test là thiếu dữ liệu, không phải tin tốt.
- **Không có chỉ báo sớm.** Tỉ lệ story đã sẵn sàng để test, số case rủi ro cao đã chạy, kết quả smoke từng build là các chỉ báo sớm. Bug mở là chỉ báo trễ ([quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md), mục Chỉ báo sớm và chỉ báo trễ).
- **Màu do người báo tự chọn**, không có tiêu chí.

Đề xuất:

1. Mỗi màu có tiêu chí viết sẵn, ví dụ: "Vàng khi build giao trễ hơn 2 ngày so với kế hoạch hoặc dưới 50% case rủi ro cao đã chạy ở mốc giữa".
2. Báo cáo tiến độ gồm tiến độ so với kế hoạch, trở ngại, rủi ro mới và metric theo rủi ro. Syllabus nêu test progress report phải đủ thông tin để điều chỉnh lịch, nguồn lực hoặc kế hoạch khi lệch (CTFL v4.0.1 mục 5.3.2).
3. Thêm một dòng "điều tôi chưa biết": phần chưa test được và vì sao.

Bài học cho người báo cáo: "chưa có bug" chỉ có nghĩa khi đi kèm "đã test được bao nhiêu phần rủi ro".

</details>

### Câu 9. Chọn cách truyền đạt cho khách hàng nước ngoài

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), [Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md)

Đội test ở Việt Nam, khách hàng ở châu Âu lệch 6 tiếng, đội developer của khách ở Ấn Độ. Khách phàn nàn "không biết test đang ở đâu". Bạn thiết kế cơ chế truyền đạt thế nào?

<details><summary>Đáp án gợi ý</summary>

Syllabus nêu cách truyền đạt tình trạng test phụ thuộc mối quan tâm quản lý, chiến lược tổ chức và chính đội; giao tiếp trang trọng hơn có thể phù hợp hơn với đội phân tán khi không gặp trực tiếp được do khoảng cách và lệch giờ; các bên khác nhau quan tâm thông tin khác nhau (CTFL v4.0.1 mục 5.3.3).

Cơ chế đề xuất (nhận định):

| Người nhận | Hình thức | Tần suất | Nội dung |
|---|---|---|---|
| Developer Ấn Độ | Ghi chú bàn giao cuối ngày theo mẫu | Hằng ngày, trước khi họ bắt đầu ngày | Bug mới có bước tái hiện đầy đủ, câu hỏi cần trả lời, việc bị chặn |
| PO phía khách | Dashboard tự cập nhật, cộng báo cáo tuần | Liên tục và hằng tuần | Tiến độ theo rủi ro, bug theo mức độ, rủi ro mới |
| Quản lý phía khách | Báo cáo tuần một trang, họp 30 phút | Hằng tuần, giờ chồng nhau | Kết luận, rủi ro, quyết định cần có |

Giờ làm việc chồng nhau rất ít, nên mọi tài liệu phải tự đứng được: người đọc không có cơ hội hỏi lại ngay. Mẫu ghi chú bàn giao cho đội offshore có ở [Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md).

</details>

## Phần D: Rủi ro

### Câu 10. Chấm điểm và chọn cách phản ứng

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md), [test-design-techniques Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md)

Thang 1–5, mức rủi ro = likelihood × impact. Ngưỡng của đội: 15–25 cần biện pháp ngay; 8–14 có biện pháp và theo dõi hằng tuần; dưới 8 chấp nhận và theo dõi.

| ID | Rủi ro | L | I |
|---|---|---|---|
| R1 | Tính sai lãi trả góp khi kỳ rơi vào ngày 29–31 | 3 | 5 |
| R2 | Màn hình giới thiệu hiển thị lệch trên máy tính bảng | 4 | 1 |
| R3 | Nhà cung cấp SMS OTP ngừng dịch vụ trong giờ cao điểm | 2 | 5 |
| R4 | Báo cáo xuất Excel chậm với hơn 100.000 dòng | 3 | 3 |

Tính mức, xếp hạng và chọn cách phản ứng cho từng rủi ro.

<details><summary>Đáp án gợi ý</summary>

| ID | Mức | Hạng | Phản ứng | Biện pháp |
|---|---|---|---|---|
| R1 | 15 | 1 | Giảm thiểu bằng test | Decision table và BVA cho ngày 28–31, tháng 2, năm nhuận; expected tính độc lập; review code tính lãi |
| R3 | 10 | 2 | Kế hoạch dự phòng, chuyển giao một phần | Nhà cung cấp SMS dự phòng, cam kết SLA; test chuyển đổi khi nhà cung cấp chính lỗi |
| R4 | 9 | 3 | Giảm thiểu bằng test | Test hiệu năng với khối lượng thật; thống nhất ngưỡng chấp nhận với PO |
| R2 | 4 | 4 | Chấp nhận | Ghi nhận, kiểm nhanh trong exploratory |

Syllabus nêu mức rủi ro trong cách định lượng bằng likelihood nhân impact (CTFL v4.0.1 mục 5.2.3). Các lựa chọn phản ứng gồm giảm thiểu bằng test, chấp nhận, chuyển giao và kế hoạch dự phòng (mục 5.2.4). Thang 1–5 và ngưỡng là nhận định ([test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md), mục Thang điểm và cách chấm).

Điểm tinh tế ở R3: test không làm nhà cung cấp SMS bớt ngừng. Test chỉ kiểm được kế hoạch dự phòng có chạy không. Chọn "test kỹ hơn" cho R3 là nhầm cách phản ứng.

</details>

### Câu 11. Project risk hay product risk

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md)

Phân loại và nêu ai xử lý chính:

1. Tester duy nhất hiểu nghiệp vụ bảo hiểm sắp nghỉ việc.
2. Thời gian phản hồi API tìm kiếm có thể vượt 3 giây khi có khuyến mãi.
3. Nhà cung cấp chậm giao bản thư viện ký số mới.
4. Người dùng lớn tuổi có thể không hiểu luồng xác thực khuôn mặt.
5. Môi trường staging dùng chung với đội khác.
6. Có thể lộ số điện thoại khách qua API danh sách đơn hàng.

<details><summary>Đáp án gợi ý</summary>

Project risk liên quan đến quản lý và kiểm soát dự án, ảnh hưởng lịch, ngân sách hoặc phạm vi. Product risk liên quan đến đặc tính chất lượng sản phẩm (CTFL v4.0.1 mục 5.2.2).

| # | Loại | Nhóm | Ai xử lý chính (nhận định) |
|---|---|---|---|
| 1 | Project | Con người, kỹ năng | QA lead, quản lý: chuyển giao kiến thức, ghép cặp |
| 2 | Product | Hiệu năng | Đội phát triển và test hiệu năng |
| 3 | Project | Nhà cung cấp bên ngoài | PM: theo dõi hợp đồng, phương án thay thế |
| 4 | Product | Khả năng sử dụng | PO, UX; usability test với người dùng thật |
| 5 | Project | Kỹ thuật, môi trường | QA lead và hạ tầng: lịch dùng chung hoặc môi trường riêng |
| 6 | Product | Bảo mật | Developer sửa; tester kiểm phân quyền và dữ liệu trả về |

Phân loại đúng giúp chọn đúng người và đúng biện pháp. Product risk thường được giảm bằng test; project risk thường được giảm bằng quyết định quản lý.

</details>

### Câu 12. Rủi ro thành vấn đề một tuần trước release

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md), [Bài 02](../test-management/02-lap-ke-hoach-va-wbs.md)

Risk register có dòng "Đối tác vận chuyển đổi phiên bản API" với likelihood thấp. Một tuần trước release, đối tác thông báo phiên bản cũ sẽ ngừng sau 10 ngày và phiên bản mới đổi định dạng mã vận đơn. Bạn làm gì trong 24 giờ đầu?

<details><summary>Đáp án gợi ý</summary>

Rủi ro đã thành vấn đề, nên chuyển từ theo dõi sang hành động. Các ví dụ test control directive trong syllabus gồm sắp xếp lại ưu tiên test khi rủi ro thành vấn đề, điều chỉnh lịch, thêm nguồn lực (CTFL v4.0.1 mục 5.3).

Trong 24 giờ (nhận định):

1. **Ghi vào nhật ký vấn đề**, cập nhật risk register: likelihood thành 1 (đã xảy ra), thêm các rủi ro kéo theo như dữ liệu mã vận đơn cũ và báo cáo đối soát.
2. **Đánh giá tác động cùng developer**: những chỗ nào đọc hoặc lưu mã vận đơn; có thể chạy song song hai phiên bản không.
3. **Đưa phương án cho PM và PO**, kèm chi phí test của từng phương án:
   - (a) Giữ release, làm phiên bản mới ở bản vá ngay sau.
   - (b) Lùi release để tích hợp phiên bản mới.
   - (c) Release với lớp chuyển đổi định dạng.
4. **Sắp lại ưu tiên test**: luồng tạo vận đơn, tra cứu, đối soát lên đầu; dời các phần ít rủi ro.
5. **Escalate có dữ liệu**: hạn 10 ngày, các phương án, quyết định cần có trước giờ nào ([Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md), mục Escalation đúng lúc và đúng cách).

Sau sự việc: hỏi vì sao likelihood bị chấm thấp. Có kênh nào nhận thông báo thay đổi của đối tác mà đội chưa theo dõi không?

</details>

## Phần E: Phân tích nguyên nhân gốc

### Câu 13. Tính leakage từ ma trận

- **Độ khó**: Nâng cao
- **Bài liên quan**: [quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md), [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md)

Ma trận defect của một release, theo nơi sinh ra (dòng) và nơi phát hiện (cột):

| Nơi sinh ra | Review yêu cầu | Code review và unit test | System test | UAT | Production | Tổng |
|---|---|---|---|---|---|---|
| Yêu cầu | 6 | 0 | 4 | 5 | 5 | 20 |
| Code | – | 10 | 25 | 3 | 2 | 40 |

a) Tính leakage của giai đoạn yêu cầu và giai đoạn code.

b) Tính escape rate ra production.

c) Chọn hai hành động ưu tiên.

<details><summary>Đáp án gợi ý</summary>

Công thức theo [quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md) (nhận định, không có trong syllabus): leakage của giai đoạn X = defect sinh ra ở X nhưng phát hiện sau X / tổng defect sinh ra ở X.

**a)**

- Yêu cầu: (4 + 5 + 5) / 20 = 14/20 = **70%**.
- Code: (25 + 3 + 2) / 40 = 30/40 = **75%**.

**b)** (5 + 2) / 60 ≈ **11,7%** (cần cửa sổ thời gian cố định sau release).

**c)** Hai hành động:

1. **Đầu tư vào review yêu cầu**: 5 trên 7 defect lọt ra production sinh ở yêu cầu, và 5 defect yêu cầu đến UAT mới lộ. Biện pháp: QA tham gia refinement có checklist, AC viết dạng ví dụ, review story có tiêu chí ([qa-fundamentals Bài 07](../qa-fundamentals/07-static-testing-va-review.md)).
2. **Tăng containment ở code review và unit test**: 25 defect code đến system test mới bị bắt. System test bắt được là tốt, nhưng mỗi defect ở đó tốn hơn nhiều so với bắt trong unit test. Phân loại 25 defect này để biết nhóm nào unit test bắt được.

Không nên đề xuất "thêm thời gian system test": system test đã bắt 29/44 defect đi qua nó; phần lọt chủ yếu là defect yêu cầu mà system test dựa trên cùng yêu cầu sai thì khó bắt.

</details>

### Câu 14. Chấm action item sau postmortem

- **Độ khó**: Nâng cao
- **Bài liên quan**: [quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md)

Sự cố: phí giao hàng tính sai cho đơn có nhiều kho, lọt production 3 ngày. Postmortem có 5 action item:

1. Nhắc developer cẩn thận hơn khi sửa hàm tính phí.
2. Thêm contract test giữa dịch vụ đơn hàng và dịch vụ phí, chạy trong pipeline.
3. Thêm cảnh báo khi phí trung bình mỗi đơn lệch quá 20% so với 7 ngày trước.
4. Thêm mục "đơn nhiều kho" vào checklist review.
5. Đổi thiết kế: dịch vụ phí nhận danh sách kho dạng có kiểu, không nhận chuỗi tự do.

Xếp các action item từ mạnh đến yếu và nhận xét bộ action item này.

<details><summary>Đáp án gợi ý</summary>

Theo thang mạnh yếu ở [quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md) (nhận định):

| Hạng | Action | Mức |
|---|---|---|
| 1 | 5 Đổi thiết kế, kiểu dữ liệu chặt | Loại bỏ khả năng sai bằng thiết kế |
| 2 | 2 Contract test trong pipeline | Tự động phát hiện |
| 3 | 3 Cảnh báo lệch phí | Giám sát và giảm thiệt hại |
| 4 | 4 Mục checklist | Bước kiểm trong quy trình |
| 5 | 1 Nhắc cẩn thận | Đào tạo, nhắc nhở |

Nhận xét:

- Bộ action item này tốt vì có cả mức 1–3. Nếu chỉ có 1 và 4, RCA chưa tới nguyên nhân gốc.
- Action 3 đáng giá riêng: sự cố lọt 3 ngày, nên phát hiện sớm giảm thiệt hại ngay cả khi lỗi khác cùng loại vẫn lọt.
- Action 1 nên bỏ. Nó không đo được và mang hàm ý đổ lỗi, đi ngược postmortem không đổ lỗi.
- Mỗi action cần người sở hữu, hạn và cách kiểm đã hiệu quả, ví dụ "contract test trượt khi gửi chuỗi kho sai định dạng".

</details>

### Câu 15. 5 Whys cho voucher hết hạn muộn

- **Độ khó**: Nâng cao
- **Bài liên quan**: [quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md), [test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md)

Dữ kiện đã xác minh:

- Voucher "hạn đến 23:59 ngày 31/12, giờ Việt Nam" vẫn dùng được đến 06:59 sáng 1/1. Khoảng 1.200 đơn dùng voucher sau hạn.
- Hạn được lưu dạng ngày giờ không kèm múi giờ: `2026-12-31 23:59`.
- Dịch vụ kiểm voucher hiểu giá trị không kèm múi giờ theo múi giờ của server.
- Server môi trường test đặt múi giờ +07:00; server production đặt UTC.
- Story có ghi "giờ Việt Nam", nhưng test case chỉ kiểm ngày 30/12 và ngày 1/1.

Viết chuỗi 5 Whys và chỉ ra chỗ nên dừng.

<details><summary>Đáp án gợi ý</summary>

1. **Vì sao voucher dùng được đến 06:59 ngày 1/1?** Vì trên production, `23:59` được hiểu là 23:59 UTC, tức 06:59 ngày 1/1 giờ Việt Nam.
2. **Vì sao cùng một giá trị lại được hiểu khác nhau?** Vì hạn lưu không kèm múi giờ, và dịch vụ lấy múi giờ của server để diễn giải.
3. **Vì sao test không phát hiện?** Có hai nhánh. Nhánh môi trường: server test đặt +07:00 nên trên môi trường test hạn được hiểu đúng. Nhánh thiết kế test: case chỉ kiểm 30/12 và 1/1, không kiểm giờ cuối ngày 31/12 và đầu ngày 1/1.
4. **Vì sao múi giờ môi trường test khác production?** Vì cấu hình môi trường không được so với production; không có kiểm tra tự động cho khác biệt cấu hình.
5. **Vì sao case không có biên giờ?** Vì đội chưa có quy ước test thời gian theo ba đồng hồ (người dùng, server, DB), và review case không có mục kiểm biên thời gian.

Chỗ dừng: ở bước 4 và 5, vì từ đây có hành động mạnh:

- Lưu thời gian kèm múi giờ hoặc chuẩn hóa về UTC ngay khi nhập (thiết kế, mức 1).
- Kiểm tự động cấu hình múi giờ giữa các môi trường (mức 2).
- Thêm biên giờ vào checklist thiết kế test (mức 4).

Không dừng ở "tester sót case biên", vì đó là triệu chứng của việc thiếu quy ước. Mục "RCA ra tester sót là RCA chưa xong" ở Bài 01 nói đúng điều này.

Lưu ý thêm: nhánh môi trường cũng là lý do một test biên đúng giờ vẫn có thể đạt trên môi trường test. Thiết kế đủ chưa đủ; môi trường cũng phải giống production ở những điểm liên quan. Cách thiết kế test múi giờ có ở [test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md), mục Múi giờ.

</details>

## Phần F: Làm việc với các bên liên quan

### Câu 16. Hợp đồng đòi "không còn bug"

- **Độ khó**: Nâng cao
- **Bài liên quan**: [qa-fundamentals Bài 04](../qa-fundamentals/04-bay-nguyen-tac-kiem-thu.md), [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md), [test-management Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md)

Bản nháp hợp đồng với khách hàng có điều khoản nghiệm thu "phần mềm không còn bug khi bàn giao". Sales nhờ bạn góp ý trước khi ký. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Testing cho thấy sự hiện diện của defect, không chứng minh được không có defect; và test toàn bộ là không khả thi (CTFL v4.0.1 mục 1.3, hai trong bảy nguyên tắc, xem [qa-fundamentals Bài 04](../qa-fundamentals/04-bay-nguyen-tac-kiem-thu.md)). Điều khoản "không còn bug" không kiểm chứng được, nên sẽ thành tranh chấp.

Đề xuất thay bằng tiêu chí đo được (nhận định):

| Thay cho | Đề xuất |
|---|---|
| Không còn bug | Không còn defect mức critical và major đang mở tại thời điểm nghiệm thu; minor tối đa N, có kế hoạch sửa |
| Phần mềm chạy đúng | 100% acceptance test đã thống nhất được chạy, tất cả đạt hoặc có ngoại lệ được khách chấp thuận |
| Định nghĩa mức độ | Bảng định nghĩa severity kèm ví dụ, đính kèm hợp đồng |
| Sau bàn giao | Thời gian bảo hành, thời gian phản hồi theo mức độ |

Đây chính là exit criteria đặt ở mức hợp đồng: thước đo độ kỹ lưỡng và tiêu chí có hoặc không (CTFL v4.0.1 mục 5.1.3). Đề xuất nên đi kèm bộ acceptance test do hai bên cùng duyệt sớm, để "đúng" có nghĩa chung từ đầu.

</details>

### Câu 17. Trưởng nhóm developer trách QA trước cả kênh

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md), [qa-fundamentals Bài 01](../qa-fundamentals/01-qa-qc-testing.md)

Release trễ 2 ngày. Trưởng nhóm developer viết trong kênh chung của dự án: "QA test chậm và báo toàn bug vặt, làm cả đội trễ." Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Không tranh luận trong kênh chung. Một phản hồi ngắn, trung tính là đủ: "Mình sẽ tổng hợp dữ liệu release này và trao đổi với anh trong hôm nay để cả hai bên cùng rút kinh nghiệm."

Sau đó (nhận định):

1. **Gom dữ liệu**: build giao test vào ngày nào so với kế hoạch; số bug theo mức độ; số bug bị mở lại; thời gian chờ sửa; số ngày môi trường hỏng.
2. **Gặp riêng**, bắt đầu bằng mục tiêu chung là release đúng hạn. Nếu bug "vặt" nhiều, thống nhất cách xử lý: gom minor vào một ticket, hoặc developer tự kiểm checklist trước khi giao.
3. **Nếu dữ liệu cho thấy test có phần chậm thật**, nhận và nêu hành động cụ thể.
4. **Đưa vào retrospective** dưới dạng câu hỏi quy trình: "Làm sao để build đến tay test sớm hơn và ít bug đơn giản hơn?"

Chất lượng là trách nhiệm của cả đội; một cuộc đối đầu công khai làm mất đúng thứ cần cho trách nhiệm chung là sự tin tưởng ([qa-fundamentals Bài 01](../qa-fundamentals/01-qa-qc-testing.md), mục Ai sở hữu chất lượng khi đội phát hành nhanh).

</details>

### Câu 18. Hai PO tranh nhau một tester

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md), [Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md)

Bạn quản lý 3 tester dùng chung cho hai sản phẩm. PO sản phẩm A và PO sản phẩm B đều nói việc của mình "gấp nhất", và đều nhắn trực tiếp cho tester nhờ "làm giúp trước". Tester bị kéo qua lại, cả hai bên đều trễ. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Vấn đề không phải tester làm chậm mà là không có một nơi quyết định ưu tiên. QA lead không nên tự chọn bên thắng, vì đó là quyết định kinh doanh.

Hành động (nhận định):

1. **Một đầu vào duy nhất**: mọi yêu cầu test qua board chung, không nhờ trực tiếp tester. Tester được phép trả lời "chị đưa vào board giúp em".
2. **Minh bạch năng lực**: 3 tester × số ngày, đã cam kết bao nhiêu cho mỗi sản phẩm, còn trống bao nhiêu.
3. **Đưa xung đột lên người có quyền quyết định cả hai sản phẩm** (trưởng khối sản phẩm hoặc PM chung), kèm hậu quả của từng thứ tự: "Ưu tiên A thì B trễ 3 ngày ở phần thanh toán; ưu tiên B thì A trễ 2 ngày ở báo cáo."
4. **Chia năng lực theo tỉ lệ thống nhất cho mỗi sprint**, có một phần dự phòng cho việc khẩn có tiêu chí rõ.
5. **Giảm chuyển ngữ cảnh**: mỗi tester gắn chính với một sản phẩm trong một sprint, thay vì ai cũng làm cả hai.

Cách trình bày giống thương lượng phạm vi: đưa lựa chọn và hậu quả, để người có quyền quyết định ([Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md), mục Thương lượng phạm vi và thời gian).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, các mục 1.3 (bảy nguyên tắc), 5.1.3 (entry và exit criteria), 5.1.4 (kỹ thuật ước lượng, công thức three-point), 5.2.2 (project risk và product risk), 5.2.3 (phân tích product risk), 5.2.4 (kiểm soát product risk), 5.3 (test control), 5.3.2 (báo cáo test), 5.3.3 (truyền đạt tình trạng test): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Cách cộng SD, buffer, thang điểm rủi ro, công thức leakage, thang hành động mạnh yếu: theo các bài trong [`test-management/`](../test-management/README.md) và [`quality-leadership/`](../quality-leadership/README.md), ghi là nhận định ở đó
- Các tình huống, tên người và số liệu trong bộ câu hỏi là tình huống minh họa, tự dựng
