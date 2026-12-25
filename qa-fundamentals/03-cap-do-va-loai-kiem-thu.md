# Bài 03: Cấp độ và loại kiểm thử

Bài này phân biệt test level và test type, hai cách chia độc lập với nhau, đi qua confirmation testing, regression testing và maintenance testing; phần thực chiến bàn cách chọn phạm vi regression khi thiếu thời gian, test hot fix, phân bổ test giữa các level và xử lý non-functional testing bị đẩy về cuối.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Test level và test type là hai trục khác nhau

ISTQB CTFL v4.0, mục 2.2:

| | Test level | Test type |
|---|---|---|
| Định nghĩa | Nhóm hoạt động test tổ chức và quản lý cùng nhau; mỗi level là một instance của test process, gắn với một giai đoạn phát triển | Nhóm hoạt động test liên quan tới đặc tính chất lượng cụ thể |
| Trả lời | Test ở mức nào? | Test khía cạnh nào? |
| Quan hệ | Các level có thể chồng nhau về thời gian | Phần lớn test type làm được ở mọi level |

Phân biệt loại kiểm thử với kỹ thuật kiểm thử: [modern-testing-practices](../modern-testing-practices/README.md#loại-kiểm-thử-và-kỹ-thuật-kiểm-thử).

### Năm test level

ISTQB CTFL v4.0, mục 2.2.1:

| Test level | Tập trung vào | Ghi chú của syllabus |
|---|---|---|
| Component testing (unit) | Component chạy cô lập | Cần test harness hoặc unit test framework; thường do developer làm |
| Component integration testing | Giao diện và tương tác giữa component | Phụ thuộc chiến lược tích hợp: bottom-up, top-down, big-bang |
| System testing | Hành vi tổng thể của cả hệ thống | Gồm end-to-end chức năng và phi chức năng; có thể do đội test độc lập làm |
| System integration testing | Giao diện với hệ thống khác và dịch vụ bên ngoài | Cần môi trường gần môi trường vận hành |
| Acceptance testing | Validation và mức sẵn sàng triển khai | Lý tưởng do người dùng dự kiến thực hiện; gồm UAT, operational, contractual, regulatory, alpha, beta |

Các thuộc tính phân biệt test level, tránh chồng chéo: test object, test objectives, test basis, defects và failures, approach và responsibilities (mục 2.2.1).

### Bốn test type

ISTQB CTFL v4.0, mục 2.2.2:

| Test type | Đánh giá gì |
|---|---|
| Functional testing | Hệ thống làm "cái gì": functional completeness, correctness, appropriateness |
| Non-functional testing | Hệ thống hoạt động "tốt đến đâu": performance efficiency, compatibility, usability, reliability, security, maintainability, portability, safety (ISO/IEC 25010) |
| Black-box testing | Hành vi so với đặc tả, không dựa vào cấu trúc bên trong |
| White-box testing | Dựa trên cấu trúc bên trong (code, kiến trúc, luồng công việc, luồng dữ liệu) |

Cả bốn áp dụng ở mọi test level. Syllabus lưu ý: phát hiện defect phi chức năng muộn có thể đe dọa nghiêm trọng thành công dự án; nhiều test phi chức năng dẫn xuất từ test chức năng (mục 2.2.2).

### Ma trận ví dụ: level × type

Ví dụ cho một ứng dụng thương mại điện tử (minh họa, không phải nội dung syllabus):

| | Functional | Non-functional | Black-box | White-box |
|---|---|---|---|---|
| Component | Hàm tính phí ship trả đúng số tiền | Hàm tính giá xử lý 10.000 dòng giỏ hàng dưới 50 ms | Test theo bảng phí trong đặc tả | Phủ mọi nhánh `if` trong hàm tính phí |
| Component integration | Giỏ hàng gọi module khuyến mãi đúng tham số | | Test theo đặc tả giao diện | Phủ các đường gọi giữa module |
| System | Đặt hàng end-to-end | Trang thanh toán chịu 500 người dùng đồng thời | Test theo user story | Phủ các bước luồng nghiệp vụ |
| System integration | Gọi cổng thanh toán và đơn vị vận chuyển | Xử lý khi cổng thanh toán phản hồi chậm | Test theo đặc tả API đối tác | |
| Acceptance | Bộ phận bán hàng xác nhận luồng đổi trả | Người dùng đánh giá độ dễ dùng | Test theo acceptance criteria | |

### Confirmation testing và regression testing

ISTQB CTFL v4.0, mục 2.2.3:

| | Confirmation testing | Regression testing |
|---|---|---|
| Xác nhận | Defect gốc đã được sửa | Thay đổi (kể cả bản sửa đã confirmation test) không gây hậu quả xấu |
| Phạm vi | Chạy lại test đã fail, có thể thêm test cho phần code sửa; khi thiếu thời gian, tối thiểu chạy các bước tái hiện failure | Cùng component, component khác, hệ thống kết nối, cả môi trường; nên làm impact analysis trước để biết phạm vi |
| Tự động hóa | | Rất phù hợp vì chạy nhiều lần và số test tăng dần; nên bắt đầu sớm và đưa vào CI |

Cả hai cần ở mọi test level nếu có sửa defect hoặc thay đổi ở level đó.

```mermaid
flowchart TD
    A["Defect được sửa"] --> B["Confirmation test: chạy lại test đã fail"]
    B -->|Vẫn fail| A
    B -->|Pass| C["Impact analysis: thay đổi chạm tới đâu"]
    C --> D["Regression test trên phần bị ảnh hưởng"]
    D -->|Phát hiện hậu quả xấu| E["Báo defect mới"]
    D -->|Không có hậu quả xấu| F["Thay đổi được chấp nhận"]
```

*Hình: Confirmation testing xác nhận bản sửa, regression testing kiểm hậu quả của thay đổi; tóm tắt bảng trên (CTFL v4.0, mục 2.2.3).*

### Maintenance testing

ISTQB CTFL v4.0, mục 2.3: test thay đổi trên hệ thống đang vận hành, gồm đánh giá thay đổi đã cài đúng và kiểm tra regression ở phần không đổi (thường là phần lớn hệ thống). Maintenance có thể là phát hành theo kế hoạch hoặc ngoài kế hoạch (hot fix). Impact analysis có thể làm trước khi thay đổi để quyết định có nên thay đổi không.

- **Phạm vi phụ thuộc**: mức rủi ro của thay đổi, kích thước hệ thống hiện có, kích thước thay đổi.
- **Tác nhân**: modification (cải tiến, sửa lỗi, hot fix); upgrade hoặc migration môi trường (kể cả chuyển đổi dữ liệu); retirement (có thể cần test lưu trữ và khôi phục dữ liệu).

### Test pyramid

ISTQB CTFL v4.0, mục 5.1.6: tầng càng cao thì độ chi tiết và độ cô lập càng thấp, thời gian chạy càng lâu. Tầng dưới nhiều test nhỏ, nhanh; tầng trên ít test end-to-end, chậm. Số tầng và tên gọi có thể khác nhau.

![Test pyramid ba tầng: unit ở đáy, integration ở giữa, E2E ở đỉnh](../assets/qa-fundamentals/testing-pyramid.svg)

*Hình: Test pyramid với một cách đặt tên ba tầng (unit, integration, E2E); đáy rộng là nhiều test nhỏ, nhanh, đỉnh hẹp là ít test end-to-end, chậm. Nguồn: Abbe98, CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Testing_Pyramid.svg.*

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Chọn phạm vi regression khi chỉ có nửa ngày

**Tình huống minh họa.** Bộ regression thủ công đầy đủ của app bán vé cần 3 ngày. Release ngày mai có 4 thay đổi: sửa phí dịch vụ, đổi thư viện gửi email, thêm trường "mã giới thiệu", nâng phiên bản SDK thanh toán. Tester có nửa ngày.

Chạy ngẫu nhiên 15% bộ regression là cách tệ nhất. Senior chọn phạm vi bằng impact analysis (mục 2.2.3) và rủi ro (mục 5.1.5):

| Thay đổi | Vùng có thể bị ảnh hưởng | Mức rủi ro | Phạm vi regression |
|---|---|---|---|
| Nâng SDK thanh toán | Mọi luồng trả tiền, hoàn tiền, lưu thẻ | Cao | Đủ các phương thức thanh toán, hoàn tiền, lỗi từ cổng |
| Sửa phí dịch vụ | Giỏ hàng, hóa đơn, báo cáo đối soát | Cao | Test giá trị biên của phí, hóa đơn, xuất đối soát |
| Đổi thư viện email | Vé điện tử, đặt lại mật khẩu | Trung bình | Email vé, email đặt lại mật khẩu, ký tự tiếng Việt |
| Thêm "mã giới thiệu" | Form đăng ký | Thấp | Đăng ký có và không có mã |

Phần còn lại được phủ bằng smoke test tự động và một exploratory session ngắn quanh luồng mua vé. Báo cáo ghi rõ phần không chạy lại và rủi ro còn lại, để người quyết định release biết họ chấp nhận gì (mục 5.3.2).

Tín hiệu senior dùng để chọn (nhận định):

- File và module bị thay đổi, lấy từ diff hoặc từ developer.
- Lịch sử defect của từng vùng.
- Mức sử dụng thật của từng luồng.
- Những vùng có tích hợp bên ngoài.

### 2. Test hot fix lúc nửa đêm

**Tình huống minh họa.** 23 giờ, lỗi khiến khách không áp được mã giảm giá trong đợt sale. Developer có bản sửa 5 dòng và muốn phát hành ngay.

Hot fix là maintenance testing ngoài kế hoạch (mục 2.3), và phạm vi phụ thuộc rủi ro của thay đổi. Senior làm theo thứ tự:

1. **Confirmation testing**: tái hiện lỗi trên bản cũ, xác nhận hết lỗi trên bản sửa (mục 2.2.3).
2. **Regression hẹp nhưng đúng chỗ**: các luồng gọi cùng hàm bị sửa, cộng smoke test tự động của luồng mua hàng.
3. **Thống nhất trước điều kiện rollback** và tín hiệu theo dõi sau khi phát hành: tỉ lệ áp mã thành công, lỗi 5xx.
4. **Hôm sau**: chạy regression đầy đủ hơn, thêm test tự động cho lỗi này vào bộ regression.

Đánh đổi: phát hành chậm 30 phút để làm bước 1–3 thường rẻ hơn nhiều so với một hot fix gây lỗi thứ hai (nhận định).

### 3. Test trùng lặp giữa các level

**Tình huống minh họa.** Quy tắc tính lãi tiết kiệm có 40 tổ hợp. Developer test 40 tổ hợp bằng unit test, tester viết lại 40 test case UI cho đúng các tổ hợp đó, rồi UAT lại chạy 40 tổ hợp lần nữa. Bộ UI chạy mất 2 giờ và hay vỡ.

Mỗi test level nên có objective riêng để test đủ rộng mà không trùng lặp (mục 2.1.2, 2.2.1). Senior đề xuất phân bổ:
- **Component**: 40 tổ hợp tính toán.
- **System**: vài tổ hợp đại diện qua UI, kiểm hiển thị, làm tròn và luồng end-to-end.
- **Acceptance**: các tình huống nghiệp vụ người dùng quan tâm.

Đây là ý của test pyramid (mục 5.1.6): logic chi tiết đặt ở tầng dưới, tầng trên chỉ kiểm sự kết nối. Để làm được, tester cần đọc được unit test hoặc có danh sách những gì developer đã phủ (traceability, mục 1.4.4).

### 4. Non-functional testing bị đẩy về cuối

**Tình huống minh họa.** Dự án ví điện tử dự kiến test hiệu năng một tuần trước go-live. Kết quả: API lịch sử giao dịch mất 8 giây với tài khoản có 50.000 giao dịch, cần sửa cấu trúc truy vấn, go-live lùi 3 tuần.

Syllabus đã cảnh báo phát hiện defect phi chức năng muộn có thể đe dọa thành công dự án (mục 2.2.2), và gợi ý bắt đầu non-functional testing từ component level khi có thể (mục 2.1.5). Senior đưa vào kế hoạch từ đầu:
- Ngưỡng thời gian phản hồi cho API quan trọng có trong acceptance criteria.
- Test hiệu năng nhẹ cho từng API trong CI với dữ liệu lớn.
- Test tải đầy đủ ở system level khi có môi trường đại diện.

Tín hiệu sớm: thời gian phản hồi theo từng build, kích thước dữ liệu test so với dữ liệu thật.

### 5. Migration dữ liệu không phải "chỉ là chuyển dữ liệu"

**Tình huống minh họa.** Hệ thống khách hàng thân thiết chuyển từ database cũ sang nền tảng mới. Đội chỉ test giao diện mới với dữ liệu tạo tay; sau go-live, 3% khách mất điểm tích lũy vì dữ liệu cũ có định dạng ngày khác nhau.

Migration là tác nhân của maintenance testing, cần test chuyển đổi dữ liệu (mục 2.3). Senior lập kế hoạch:
- Đối chiếu số lượng và tổng giá trị trước và sau chuyển đổi.
- Chạy thử migration trên bản sao dữ liệu thật đã ẩn danh.
- Chọn mẫu các bản ghi bất thường (null, ký tự đặc biệt, định dạng cũ).
- Test luồng nghiệp vụ trên dữ liệu đã chuyển, không chỉ trên dữ liệu mới.
- Có kế hoạch rollback đã chạy thử.

## Ví dụ thực tế

Bối cảnh giả định: app "Ngân hàng B" sửa defect "phí chuyển khoản liên ngân hàng tính sai khi số tiền đúng bằng 500.000 đ".

1. Developer sửa hàm `tinhPhi()` và thêm unit test cho 499.999, 500.000, 500.001 (component testing).
2. Tester chạy lại TC-PHI-07 đã fail, đúng các bước trong defect report (confirmation testing, system level).
3. Impact analysis cho thấy `tinhPhi()` còn dùng ở chuyển khoản theo lịch và thanh toán hóa đơn. Tester chạy regression tự động của ba luồng trong CI, cộng test thủ công phần hóa đơn điện (regression testing).
4. Bản sửa phát hành dạng hot fix trên hệ thống đang chạy, nên toàn bộ hoạt động trên là maintenance testing.
5. Kiểm tra thời gian phản hồi màn hình xác nhận không chậm hơn bản trước (non-functional testing dẫn xuất từ test chức năng).

## Lỗi hay gặp / hiểu nhầm

- **Gộp level và type làm một danh sách.** Performance testing làm được ở cả component lẫn system level.
- **Nhầm confirmation với regression.** Confirmation kiểm defect gốc đã hết; regression kiểm thay đổi không làm hỏng chỗ khác.
- **"Regression chỉ cần chạy trên component vừa sửa."** Ảnh hưởng có thể lan tới component khác, hệ thống kết nối, môi trường (mục 2.2.3).
- **Chọn regression ngẫu nhiên khi thiếu thời gian.** Phạm vi nên dựa trên impact analysis và rủi ro (mục 2.2.3, 5.1.5).
- **Test cùng một logic ở mọi level.** Tốn thời gian và làm bộ test chậm, dễ vỡ; mỗi level cần objective riêng (mục 2.1.2).
- **"Acceptance testing chỉ là UAT."** Syllabus nêu sáu hình thức.
- **Để non-functional testing tới cuối.** Phát hiện muộn có thể đe dọa dự án (mục 2.2.2).

## Câu hỏi tự kiểm

1. Release ngày mai có 4 thay đổi, bộ regression thủ công đầy đủ cần 3 ngày, bạn có nửa ngày. Bạn chọn phạm vi thế nào?

<details><summary>Đáp án gợi ý</summary>

Bắt đầu bằng impact analysis cho từng thay đổi (mục 2.2.3): code nào bị sửa, luồng nào gọi tới, tích hợp nào bị chạm. Xếp hạng theo rủi ro: impact khi hỏng nhân với khả năng hỏng; lịch sử defect và độ phức tạp của thay đổi làm tăng khả năng hỏng. Chạy trước test cho vùng rủi ro cao (mục 5.1.5).

Phần còn lại phủ bằng smoke tự động và exploratory có time box. Báo cáo rõ phần không chạy lại để người quyết định release chấp nhận rủi ro có thông tin (mục 5.3.2, 5.1.3).

Đánh đổi: phủ sâu vùng rủi ro cao và chấp nhận phủ nông vùng thấp, thay vì phủ đều mỏng. Dài hạn, đây là tín hiệu cần tự động hóa regression (mục 2.2.3).

</details>

2. 23 giờ, developer muốn phát hành ngay bản sửa 5 dòng cho lỗi mã giảm giá trong đợt sale. Bạn làm gì trong 30 phút?

<details><summary>Đáp án gợi ý</summary>

1. Confirmation testing: tái hiện trên bản cũ, xác nhận hết lỗi trên bản sửa (mục 2.2.3).
2. Regression hẹp ở các luồng dùng chung hàm bị sửa, cộng smoke tự động luồng mua hàng.
3. Thống nhất điều kiện rollback và tín hiệu theo dõi sau phát hành (tỉ lệ áp mã thành công, lỗi 5xx).
4. Ghi lại để hôm sau chạy regression rộng hơn và thêm test tự động cho lỗi này.

Đánh đổi: chậm 30 phút so với rủi ro một hot fix gây lỗi mới trong lúc tải cao nhất. Nếu không thể test kịp, quyết định phát hành thuộc người chịu trách nhiệm kinh doanh, với rủi ro được nói rõ.

</details>

3. Bộ regression UI 900 test chạy 4 giờ, hay vỡ, và trùng nhiều với unit test. Bạn tái cấu trúc thế nào?

<details><summary>Đáp án gợi ý</summary>

1. **Lập bản đồ**: mỗi test UI đang kiểm điều gì, đã có unit test hoặc API test phủ chưa (traceability, mục 1.4.4).
2. **Đẩy xuống tầng dưới** test chỉ kiểm logic tính toán hoặc validate dữ liệu (test pyramid, mục 5.1.6); test UI giữ cho luồng end-to-end và tích hợp giao diện.
3. **Xử lý test flaky**: sửa hoặc cách ly.
4. **Ưu tiên lại** để test rủi ro cao chạy trước, cho phản hồi sớm.

Đánh đổi: tốn công vài sprint, cần developer cùng làm (whole team, mục 1.5.2). Tín hiệu: thời gian chạy, tỉ lệ flaky, số defect bộ UI bắt được mà tầng dưới không bắt.

</details>

4. Một tuần trước go-live, test hiệu năng cho thấy API chính chậm gấp 4 lần ngưỡng. Phân tích nguyên nhân về mặt quy trình và đề xuất cho dự án sau.

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân quy trình: non-functional testing được xếp vào cuối, trong khi syllabus cảnh báo phát hiện muộn đe dọa thành công dự án (mục 2.2.2). Thường kèm theo các dấu hiệu:
- Không có ngưỡng hiệu năng trong yêu cầu.
- Dữ liệu test nhỏ hơn nhiều so với dữ liệu thật.
- Không có môi trường đại diện.

Cho dự án sau:
- Đưa ngưỡng vào acceptance criteria.
- Test hiệu năng từng API từ component level trong CI (shift left, mục 2.1.5).
- Dữ liệu test có khối lượng gần thật.
- Test tải đầy đủ sớm nhất khi có môi trường.

Trước mắt: trình bày rủi ro go-live bằng số liệu (thời gian phản hồi theo số người dùng) để các bên quyết định lùi lịch, giảm phạm vi hay chấp nhận.

</details>

5. Hệ thống chuyển sang database mới. PM nói "chỉ chuyển dữ liệu, chức năng không đổi, test nhẹ thôi". Bạn đánh giá thế nào?

<details><summary>Đáp án gợi ý</summary>

Migration là tác nhân của maintenance testing, cần test cả môi trường mới và chuyển đổi dữ liệu (mục 2.3). Rủi ro không nằm ở chức năng mà ở dữ liệu: định dạng cũ, giá trị null, ký tự đặc biệt, mất dữ liệu, sai lệch tổng. Rủi ro này có impact cao vì ảnh hưởng mọi khách hàng.

Đề xuất:
- Đối chiếu số lượng và tổng trước và sau.
- Chạy thử migration trên bản sao dữ liệu thật đã ẩn danh.
- Chọn mẫu bản ghi bất thường.
- Test luồng nghiệp vụ trên dữ liệu đã chuyển.
- Rollback đã chạy thử.

Đánh đổi: thêm vài ngày test, so với rủi ro sửa dữ liệu khách hàng sau go-live.

</details>

6. Tester và developer cãi nhau: tester nói "đây là lỗi regression do bản sửa hôm qua", developer nói "lỗi có từ trước". Bạn xác minh thế nào?

<details><summary>Đáp án gợi ý</summary>

Không cần tranh luận nếu có dữ liệu.

- **So sánh hai bản build**: chạy cùng test trên bản trước và sau thay đổi. Cần build và môi trường được quản lý cấu hình để quay lại được baseline cũ (mục 5.4).
- **Xem lịch sử chạy test tự động** của vùng đó trong CI.
- **Đối chiếu diff** của bản sửa với luồng bị lỗi.

Phân loại đúng quan trọng vì nó quyết định hai việc: lỗi regression cho thấy impact analysis hoặc bộ regression thiếu; lỗi có từ trước cho thấy coverage ban đầu thiếu. Dù kết quả thế nào, thêm test cho lỗi này vào bộ regression.

</details>

7. (Ôn khái niệm) Component integration testing và system integration testing khác nhau ở đối tượng nào?

<details><summary>Đáp án gợi ý</summary>

Component integration testing test giao diện, tương tác giữa các component trong hệ thống; system integration testing test giao diện giữa hệ thống đang test với hệ thống khác và dịch vụ bên ngoài (mục 2.2.1).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.4, 1.5.2, 2.1.2, 2.1.5, 2.2, 2.2.1, 2.2.2, 2.2.3, 2.3, 5.1.3, 5.1.5, 5.1.6, 5.3.2, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Phân biệt loại kiểm thử và kỹ thuật kiểm thử trong repo: [modern-testing-practices](../modern-testing-practices/README.md#loại-kiểm-thử-và-kỹ-thuật-kiểm-thử)
