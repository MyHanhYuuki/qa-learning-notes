# Ôn tập 05: Tình huống tổng hợp

Bộ tình huống tự kiểm cần dùng nhiều chủ đề cùng lúc: dự án trễ, release dưới áp lực, bug nghiêm trọng trên production, đội mới, khách hàng khiếu nại.

- **Cấp độ**: nâng cao
- **Loại**: câu hỏi tự kiểm
- **Thời gian làm**: khoảng 120 phút nếu tự làm trước từng câu
- **Cập nhật**: 2026-12-25

Cách dùng bộ câu hỏi ở [README thư mục](README.md). Mỗi tình huống không có một đáp án đúng duy nhất. Đáp án gợi ý trình bày một cách tiếp cận và các đánh đổi; nếu cách của bạn khác nhưng lập luận được bằng rủi ro và dữ liệu, đó vẫn là câu trả lời tốt. Nên làm bộ này sau [01](01-ky-thuat-thiet-ke-test.md), [02](02-quan-ly-va-lanh-dao.md) và [03](03-automation-va-ci-cd.md).

## Phần A: Dự án trễ

### Câu 1. Cửa sổ test từ 3 tuần còn 1 tuần

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 01](../test-management/01-uoc-luong-test.md), [Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md), [Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md), [test-design-techniques Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md)

Dự án 10 tuần, đang ở tuần 6. Developer trễ 2 tuần; ngày go-live đã công bố với khách hàng và không đổi. Cửa sổ system test từ 3 tuần còn 1 tuần. PM nói: "Đội test tăng ca một chút là được." Bạn làm gì trong tuần này?

<details><summary>Đáp án gợi ý</summary>

**Bước 1: Định lượng khoảng hụt.** Ước lượng lại phần test còn lại với dữ liệu hiện có: 3 tuần kế hoạch so với 1 tuần thực tế, tức hụt khoảng 2/3 công. Tăng ca không bù được mức hụt đó, và làm việc mệt kéo dài làm chất lượng test giảm (nhận định).

**Bước 2: Phân loại phạm vi theo rủi ro.** Dùng risk register để chia ba nhóm:

- Phải test kỹ: thanh toán, dữ liệu khách hàng, tích hợp đối tác.
- Test mức tối thiểu: smoke cộng exploratory theo charter.
- Chưa test: ghi rõ rủi ro còn lại.

Syllabus nêu kết quả phân tích rủi ro dùng để xác định phạm vi, kỹ thuật, độ phủ và thứ tự ưu tiên (CTFL v4.0.1 mục 5.2.3).

**Bước 3: Đưa lựa chọn cho PM và PO, không chỉ báo "không kịp".**

| Phương án | Hệ quả |
|---|---|
| Giữ ngày, giảm phạm vi phát hành (tắt tính năng chưa test bằng flag) | Rủi ro thấp nhất; khách nhận ít tính năng hơn |
| Giữ ngày và phạm vi, chấp nhận rủi ro phần chưa test | Cần bên liên quan xem xét và chấp nhận rủi ro bằng văn bản |
| Giữ phạm vi, lùi ngày | Ảnh hưởng cam kết với khách |

Hết thời gian chỉ là exit criteria hợp lệ khi bên liên quan đã xem xét và chấp nhận rủi ro go-live không test thêm (CTFL v4.0.1 mục 5.1.3).

**Bước 4: Lấy lại thời gian ngay tuần này.** Test sớm các phần developer đã xong, không chờ đủ bộ. Đẩy test API cho phần logic. Chuẩn bị dữ liệu và môi trường trước khi build đến.

**Bước 5: Báo cáo hằng ngày theo rủi ro** để quyết định có thể đổi khi tình hình đổi.

Cách đưa phương án ở [test-management Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md), mục Thương lượng phạm vi và thời gian; cách chọn bộ tối thiểu ở [test-design-techniques Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md).

</details>

### Câu 2. Yêu cầu đổi liên tục, test case viết lại ba lần

- **Độ khó**: Nâng cao
- **Bài liên quan**: [agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md), [qa-fundamentals Bài 07](../qa-fundamentals/07-static-testing-va-review.md), [Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md), [test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md)

Module "Tính hoa hồng đại lý" đã đổi quy tắc ba lần trong một tháng. Mỗi lần, đội test viết lại phần lớn test case; dự án trễ 2 tuần. PO nói khách hàng "chưa chốt được". Đội developer bắt đầu đổ lỗi cho test chậm. Bạn phân tích và đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Đây là vấn đề quản lý thay đổi yêu cầu, không phải vấn đề tốc độ test. Hướng xử lý (nhận định):

**1. Làm rõ cái giá của mỗi lần đổi bằng dữ liệu**

- Số case viết lại.
- Số ngày-người mất.
- Code phải sửa.
- Số defect sinh ra do hiểu nhầm phiên bản quy tắc.

Đưa vào risk register và nhật ký vấn đề; đây là scope creep có số liệu ([test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md), mục Scope creep).

**2. Đề xuất thay đổi quy trình**

- Quy tắc hoa hồng phải đạt DoR trước khi vào sprint: có bảng ví dụ cụ thể (đầu vào, hoa hồng mong đợi) được khách hàng xác nhận ([agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md)).
- Review quy tắc bằng decision table trong refinement để lộ tổ hợp bỏ ngỏ trước khi code ([qa-fundamentals Bài 07](../qa-fundamentals/07-static-testing-va-review.md)).
- Mỗi lần đổi có phiên bản quy tắc và phân tích tác động: case nào, code nào bị ảnh hưởng ([qa-fundamentals Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md), mục Phân tích tác động khi yêu cầu đổi giữa sprint).

**3. Giảm chi phí viết lại**

- Viết test dạng bảng dữ liệu (data-driven), quy tắc đổi thì sửa bảng chứ không viết lại case.
- Phần chưa chốt test ở mức high-level, chi tiết khi đã chốt.

**4. Với đội developer**

Đưa dữ liệu vào retrospective chung, nói về nguyên nhân là yêu cầu chưa ổn định, không phải ai chậm.

</details>

### Câu 3. Thêm 3 tester ba tuần trước hạn

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 02](../test-management/02-lap-ke-hoach-va-wbs.md), [Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md)

Ba tuần trước go-live, lãnh đạo điều thêm 3 tester từ dự án khác sang để "kịp tiến độ". Họ chưa biết gì về nghiệp vụ bảo hiểm của dự án. Đội hiện tại 4 người, đang quá tải. Bạn dùng 3 người này thế nào?

<details><summary>Đáp án gợi ý</summary>

Người mới làm giảm năng suất của đội cũ trong thời gian đầu vì phải hướng dẫn. Ba tuần là ngắn, nên chỉ giao việc mà người mới làm được với ít hướng dẫn (nhận định):

| Giao cho người mới | Không giao cho người mới |
|---|---|
| Chạy bộ regression có kịch bản rõ ràng, nhất là phần ổn định | Luồng tính phí bảo hiểm, rủi ro cao |
| Test tương thích trình duyệt, thiết bị theo bảng có sẵn | Thiết kế test cho tính năng mới |
| Xác minh bug đã sửa có bước tái hiện rõ | Exploratory ở vùng nghiệp vụ phức tạp |
| Chuẩn bị dữ liệu test theo yêu cầu cụ thể | Quyết định severity khi tranh chấp |

Cách làm:

1. **Một buổi giới thiệu 2–3 giờ**: sản phẩm, quy ước báo bug, môi trường. Không cố dạy cả nghiệp vụ.
2. **Mỗi người mới có một người đầu mối** trong đội cũ, có khung giờ trả lời câu hỏi cố định để không bị cắt ngang liên tục.
3. **Đội cũ được giải phóng khỏi việc lặp lại** để tập trung vào phần rủi ro cao.
4. **Theo dõi sau 3 ngày**: nếu chi phí hướng dẫn lớn hơn phần việc người mới làm được, báo lại lãnh đạo bằng số liệu.

Nói với lãnh đạo từ đầu: thêm người giúp được phần việc lặp lại, không rút ngắn được phần phụ thuộc kiến thức. Kế hoạch cần điều chỉnh theo phân bổ mới ([test-management Bài 02](../test-management/02-lap-ke-hoach-va-wbs.md)).

</details>

## Phần B: Release dưới áp lực

### Câu 4. Chiến dịch marketing đã lên lịch, còn một bug major

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), [Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), [test-data-and-ci-cd Bài 03](../test-data-and-ci-cd/03-ci-cd-cho-qa.md), [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md)

Buổi go/no-go 18h. Release có tính năng "Mua chung giảm giá" gắn với chiến dịch quảng cáo đã trả tiền, chạy từ 8h sáng mai. Còn một bug major: khi nhóm mua chung bị hủy, khách được hoàn tiền sau 3 ngày thay vì ngay lập tức. Developer cần 2 ngày để sửa. Giám đốc kinh doanh muốn release. Bạn khuyến nghị gì?

<details><summary>Đáp án gợi ý</summary>

Không trả lời "có" hay "không" ngay. Phân tích bug trước (nhận định):

| Câu hỏi | Ý nghĩa |
|---|---|
| Tiền có mất không, hay chỉ chậm? | Chậm 3 ngày khác hẳn hoàn sai số tiền |
| Bao nhiêu nhóm có thể bị hủy trong 2 ngày? | Ước lượng số khách bị ảnh hưởng |
| Có cách giảm thiệt hại không? | Chạy hoàn tiền thủ công hằng ngày, thông báo rõ thời gian hoàn |
| Có pháp lý hay cam kết nào về thời hạn hoàn không? | Nếu có, mức độ thay đổi hẳn |

Khuyến nghị dạng có điều kiện:

- **Release được nếu** tiền không mất, có quy trình hoàn thủ công hằng ngày, CSKH được báo trước kịch bản trả lời, và hotfix được lên lịch cụ thể.
- **Không release nếu** hoàn tiền có thể sai số tiền, hoặc có quy định thời hạn hoàn tiền mà 3 ngày vi phạm.

Ghi trong biên bản: rủi ro đã biết, người chấp nhận, biện pháp giảm thiệt hại, chỉ số theo dõi sau release (số nhóm bị hủy, số khiếu nại), điều kiện dừng. Quyết định chấp nhận rủi ro thuộc về người chịu trách nhiệm kinh doanh; việc của QA là làm rủi ro rõ ràng. Cách nói "chưa sẵn sàng" và go/no-go bằng dữ liệu có ở [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md) và [Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md).

Nếu kiến trúc cho phép, tách phần hủy nhóm sau một flag (ví dụ chưa cho hủy chủ động trong 2 ngày đầu) cũng là một phương án đáng hỏi developer.

</details>

### Câu 5. Ký sign-off tối thứ Sáu với regression chưa xong

- **Độ khó**: Nâng cao
- **Bài liên quan**: [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md), [qa-fundamentals Bài 01](../qa-fundamentals/01-qa-qc-testing.md), [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md)

21h thứ Sáu. Regression đã chạy 70%, phần còn lại là báo cáo và quản trị nội bộ. PM nhắn: "Em ký sign-off QA giúp anh để sáng mai deploy, phần còn lại thứ Hai chạy nốt." Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không ký một tài liệu nói "đã test xong" khi chưa xong. Cũng không cần chặn release nếu rủi ro phần còn lại chấp nhận được. Cách làm (nhận định):

1. **Viết trạng thái đúng sự thật**: đã chạy gì, kết quả gì, còn 30% nào chưa chạy, rủi ro của phần đó (ai dùng báo cáo nội bộ, sai thì hậu quả gì, phát hiện được nhanh không).
2. **Đưa khuyến nghị**: "Phần đã test không có lỗi chặn. Phần chưa test có rủi ro thấp vì chỉ người dùng nội bộ dùng, có thể sửa nhanh. QA khuyến nghị deploy nếu PM chấp nhận rủi ro phần chưa test và có kế hoạch chạy nốt sáng thứ Hai."
3. **Người chấp nhận rủi ro là PM hoặc PO**, ghi rõ trong biên bản release. Syllabus nêu dừng test khi hết thời gian là chấp nhận được nếu bên liên quan đã xem xét và chấp nhận rủi ro go-live không test thêm (CTFL v4.0.1 mục 5.1.3).
4. **Kiểm điều kiện an toàn**: rollback đã sẵn sàng, có người trực sau deploy.

Sign-off của QA là xác nhận thông tin, không phải bảo hành ([qa-fundamentals Bài 01](../qa-fundamentals/01-qa-qc-testing.md), mục Sign-off không phải là bảo hành). Một chữ ký sai sự thật làm mất giá trị mọi chữ ký sau đó.

</details>

### Câu 6. Code freeze thủng bốn lần

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), [test-design-techniques Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md), [test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md)

Sau code freeze, 4 thay đổi "nhỏ" được đưa vào, sinh ra RC2, RC3, RC4. Mỗi RC mất 2 ngày regression tay. Còn 2 ngày đến release, RC4 vừa ra với một thay đổi ở module giỏ hàng. Bạn xử lý RC4 thế nào, và sau release đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

**Với RC4 (2 ngày):**

1. **Phân tích diff giữa RC3 và RC4** cùng developer: những file nào, module nào dùng chung code đó.
2. **Chọn regression theo tác động**:
   - Chạy đầy đủ vùng giỏ hàng và các luồng dùng giỏ hàng (checkout, khuyến mãi).
   - Chạy smoke cho phần còn lại.
   - Chạy bộ automation đầy đủ nếu có, vì máy không tốn công người.
3. **Báo rõ phạm vi đã chạy trên RC nào** trong báo cáo go/no-go: phần nào đã test trên RC4, phần nào kết quả kế thừa từ RC3 kèm lý do.

Cách chọn chạy gì trên RC nào có ở [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), mục Regression cho release candidate.

**Sau release (nhận định):**

- **Quy tắc ngoại lệ code freeze**: ai được duyệt, tiêu chí (chỉ sửa lỗi chặn, không thêm tính năng), chi phí test đi kèm được nói rõ khi xin.
- **Rút ngắn regression**: tự động hóa phần chạy mỗi RC, chia bộ theo vùng để chọn theo tác động ([test-design-techniques Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md)).
- **Đo và báo**: số thay đổi sau freeze qua các release, công regression mỗi RC. Con số này giúp lãnh đạo thấy cái giá của "chỉ một thay đổi nhỏ".

Lưu ý: chọn test theo thay đổi chỉ an toàn khi có lưới đỡ là bộ đầy đủ chạy theo lịch ([test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md), mục Chọn test theo thay đổi).

</details>

## Phần C: Bug nghiêm trọng trên production

### Câu 7. Khách bị trừ tiền hai lần

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), [sql-for-testers Bài 02](../sql-for-testers/02-doi-soat-va-kiem-du-lieu.md), [test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md)

10h sáng, CSKH báo 15 khách phản ánh bị trừ tiền hai lần cho một đơn. Release mới lên từ 22h tối qua. Bạn là QA lead. Bạn làm gì trong giờ đầu tiên, và sau khi có bản sửa?

<details><summary>Đáp án gợi ý</summary>

**Giờ đầu (nhận định):**

1. **Báo ngay người chỉ huy sự cố** (on-call, tech lead). QA không tự xử lý một mình.
2. **Xác định phạm vi bằng dữ liệu**: truy vấn tìm đơn có nhiều hơn một giao dịch thanh toán thành công từ 22h ([sql-for-testers Bài 02](../sql-for-testers/02-doi-soat-va-kiem-du-lieu.md), phần bản ghi trùng lặp và đối soát). 15 khách phản ánh có thể chỉ là phần nổi; con số thật quyết định mức độ sự cố.
3. **Tìm điểm chung** của các đơn bị trùng: phương thức thanh toán, app hay web, phiên bản app, khung giờ. Điểm chung giúp developer khoanh vùng nhanh.
4. **Tái hiện trên môi trường test** theo giả thuyết: bấm hai lần, callback đến trùng, retry khi timeout ([test-design-techniques Bài 09](../test-design-techniques/09-thiet-ke-test-du-lieu-va-dong-thoi.md), mục Double submit và retry).
5. **Đề xuất biện pháp giảm thiệt hại**: tắt flag tính năng liên quan, hoặc rollback nếu migration cho phép.

**Sau khi có bản sửa:**

- Xác minh đúng kịch bản gây lỗi và các biến thể: double submit, callback trùng, timeout rồi retry.
- Regression vùng thanh toán và hoàn tiền.
- Smoke an toàn trên production sau deploy ([test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md), mục Smoke trên production phải an toàn).
- Kiểm danh sách hoàn tiền cho khách bị trừ trùng: đối soát số đơn, số tiền, trạng thái hoàn.
- Theo dõi chỉ số: số giao dịch trùng mới phải về 0.

Đừng quên khách hàng: danh sách khách bị ảnh hưởng là đầu vào cho CSKH và kế toán, và phải chính xác.

</details>

### Câu 8. Lỗi lọt dù có test case đã đạt

- **Độ khó**: Nâng cao
- **Bài liên quan**: [quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md), [test-design-techniques Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md), [test-data-and-ci-cd Bài 02](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md)

Lỗi "không áp được voucher cho đơn có sản phẩm từ hai kho" lọt production. Hồ sơ test cho thấy TC-118 "Áp voucher cho đơn nhiều kho" đã đạt ở cả bản chạy tay và bộ automation. Liệt kê các giả thuyết và cách kiểm từng giả thuyết.

<details><summary>Đáp án gợi ý</summary>

| Giả thuyết | Cách kiểm |
|---|---|
| Dữ liệu test không giống production: sản phẩm test cùng một kho thật ra, hoặc kho test có cấu hình khác | Xem dữ liệu đã dùng trong lần chạy; so cấu hình kho giữa staging và production |
| Assertion yếu: test chỉ kiểm thông báo "áp mã thành công", không kiểm số tiền giảm | Đọc code test và bước expected của case tay |
| Test chạy trên phiên bản khác: kết quả đạt từ RC trước, thay đổi gây lỗi vào RC sau | Đối chiếu commit của lần chạy với commit đã release |
| Khác biệt cấu hình hoặc flag giữa môi trường | So cấu hình, flag, phiên bản dịch vụ phụ thuộc |
| Kịch bản production khác: lỗi chỉ xảy ra khi một kho hết hàng một phần, hoặc với loại voucher khác | Tái hiện với dữ liệu lỗi thật của khách |
| Test không thật sự chạy: bị skip, bị quarantine, hoặc đạt do retry | Xem log chạy, trạng thái passed, flaky, skipped |

Thứ tự kiểm: rẻ và nhanh trước (log, commit, code test), rồi đến tái hiện.

Bài học RCA (nhận định): kết luận không nên là "tester sót", vì case có tồn tại. Câu hỏi đúng là vì sao một case đúng tên lại không bắt được lỗi: dữ liệu, assertion, môi trường hay phiên bản. Mỗi câu trả lời dẫn tới một hành động phòng ngừa khác nhau ([quality-leadership Bài 01](../quality-leadership/01-phan-tich-defect-va-rca.md)). Tiêu chí case có expected kiểm chứng được ở [test-design-techniques Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md); dữ liệu test giống production đến mức nào ở [test-data-and-ci-cd Bài 02](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md).

</details>

### Câu 9. Khách đăng lên mạng xã hội thấy đơn hàng của người khác

- **Độ khó**: Nâng cao
- **Bài liên quan**: [non-functional-testing Bài 03](../non-functional-testing/03-bao-mat-cho-tester.md), [api-testing Bài 03](../api-testing/03-xac-thuc-va-phan-quyen.md), [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md)

Một khách đăng lên mạng xã hội: đổi số cuối trong đường link đơn hàng thì xem được đơn của người khác, có tên, địa chỉ, số điện thoại. Bài đăng đang lan. Bạn là QA lead và là người đầu tiên trong đội thấy bài. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Đây là dấu hiệu lỗi kiểm soát truy cập kiểu IDOR, làm lộ dữ liệu cá nhân ([non-functional-testing Bài 03](../non-functional-testing/03-bao-mat-cho-tester.md)).

**Ngay lập tức (nhận định):**

1. **Báo theo kênh sự cố bảo mật** của công ty: người phụ trách bảo mật, tech lead, quản lý. Không bàn chi tiết khai thác trong kênh chat đông người.
2. **Xác nhận một cách an toàn**: dùng hai tài khoản test của chính mình trên môi trường test hoặc production. Không mở thêm đơn của khách thật để "kiểm tra".
3. **Ghi bằng chứng tối thiểu**: endpoint, cách tái hiện bằng tài khoản test, thời điểm. Đây là thông tin cho developer, không phải để công bố.

**Trong lúc sửa:**

- Đề xuất biện pháp chặn tạm: tắt trang chi tiết đơn công khai, hoặc chặn ở gateway.
- Kiểm cùng lỗi ở các endpoint tương tự: hóa đơn, địa chỉ, lịch sử thanh toán, cả web, app và API. Lỗi phân quyền hiếm khi chỉ ở một chỗ ([api-testing Bài 03](../api-testing/03-xac-thuc-va-phan-quyen.md)).
- Sau khi sửa, xác minh bằng ma trận tài khoản A truy cập tài nguyên của B, cho mọi loại tài nguyên.

**Sau sự cố:**

- Đưa test phân quyền chéo vào bộ automation API cho mọi endpoint có ID.
- Việc thông báo cho người bị ảnh hưởng và cơ quan quản lý thuộc bộ phận pháp lý; QA cung cấp dữ liệu chính xác về phạm vi (bao nhiêu đơn có thể đã bị xem, trong thời gian nào, nếu log cho phép xác định).
- Bộ phận pháp lý xác định hạn thông báo theo quy định bảo vệ dữ liệu cá nhân hiện hành; hạn luật định có thể chỉ tính bằng giờ hoặc ngày tính từ lúc phát hiện. Vì vậy QA chuẩn bị số liệu phạm vi trong vài giờ đầu, không đợi bản sửa xong mới đếm. Bộ câu hỏi không dẫn số điều luật cụ thể; khi gặp tình huống thật, hỏi bộ phận pháp lý văn bản đang áp dụng.

Về mức độ: lộ dữ liệu cá nhân là severity cao nhất dù chức năng vẫn chạy ([qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md)).

</details>

## Phần D: Đội mới

### Câu 10. Ba tháng đầu làm QA lead ở đội chưa có quy trình

- **Độ khó**: Nâng cao
- **Bài liên quan**: [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md), [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), [quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md), [test-automation Bài 01](../test-automation/01-khi-nao-tu-dong-hoa.md)

Bạn nhận vai QA lead cho một sản phẩm đã chạy 2 năm. Đội có 3 tester. Không có test plan; test case nằm rải rác trong nhiều bảng tính; bug báo qua chat; release 2 tuần một lần, hay có hotfix. Lập kế hoạch cho 30, 60, 90 ngày đầu.

<details><summary>Đáp án gợi ý</summary>

Nguyên tắc (nhận định): hiểu trước khi đổi; mỗi giai đoạn có kết quả nhìn thấy được; không đổi mọi thứ cùng lúc.

| Giai đoạn | Mục tiêu | Việc chính |
|---|---|---|
| 30 ngày | Hiểu hiện trạng, có số liệu nền | Nói chuyện với tester, developer, PO, CSKH. Xem 3 tháng bug production và hotfix. Vẽ luồng release hiện tại. Đưa bug từ chat vào một công cụ với trường tối thiểu (mức độ, môi trường, bước tái hiện) |
| 60 ngày | Sửa chỗ đau nhất | Risk register cho các module chính. Bộ regression tối thiểu theo rủi ro, gom từ các bảng tính. Exit criteria đơn giản cho release. Báo cáo release một trang |
| 90 ngày | Nền cho cải tiến dài hạn | Test strategy viết ra, thống nhất với đội. Bắt đầu automation cho phần ổn định nhất. Hai hoặc ba chỉ số chất lượng (escape rate, số hotfix mỗi release) theo dõi hằng tháng |

Vì sao thứ tự này:

- Số liệu nền ở 30 ngày cho phép chứng minh cải tiến về sau.
- Bug báo qua chat là chỗ mất thông tin lớn nhất, nên sửa sớm, chi phí thấp.
- Automation để sau vì automation trên quy trình rối chỉ tự động hóa sự rối ([test-automation Bài 01](../test-automation/01-khi-nao-tu-dong-hoa.md)).
- Bắt đầu với ít chỉ số, đúng như phần "Bắt đầu nhỏ" ở [quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md).

Điều cần tránh: đến tuần đầu đã mang mẫu test plan 40 trang của công ty cũ áp vào. Syllabus liệt kê nội dung điển hình của một test plan (CTFL v4.0.1 mục 5.1.1); chọn phần nào và chi tiết đến đâu cho đội này là nhận định theo bối cảnh, không phải điền đủ một biểu mẫu ([qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md)).

</details>

### Câu 11. Tester và developer đối đầu nhau

- **Độ khó**: Trung bình
- **Bài liên quan**: [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md), [test-management Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md)

Bạn vừa nhận một đội. Bug thường bị chuyển qua lại: developer đóng "không phải lỗi" hoặc "không tái hiện được"; tester mở lại kèm bình luận gay gắt. Một số bug bị mở và đóng 5–6 lần. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân thường nằm ở quy trình, không chỉ ở con người (nhận định):

| Triệu chứng | Nguyên nhân có thể | Biện pháp |
|---|---|---|
| "Không tái hiện được" | Báo cáo thiếu môi trường, dữ liệu, phiên bản, bước | Mẫu báo cáo bug có trường bắt buộc; kèm log, ảnh, mã request |
| "Không phải lỗi" | Yêu cầu mơ hồ, mỗi bên hiểu một kiểu | Đưa về PO quyết định; sửa AC cho rõ |
| Mở đóng nhiều lần | Không có người phân xử | Triage định kỳ có PO; quy tắc: bất đồng lần thứ hai thì đưa vào triage, không mở lại nữa |
| Bình luận gay gắt | Tranh luận qua ticket thay vì nói chuyện | Quy ước: ticket ghi sự kiện; bất đồng thì gọi 10 phút |

Hành động cụ thể:

1. Gặp riêng từng bên để nghe.
2. Lấy dữ liệu: bug mở lại nhiều nhất, lý do đóng phổ biến nhất.
3. Thống nhất mẫu báo bug và quy tắc triage với tech lead.
4. Làm gương bằng cách viết bug trung tính, có bằng chứng.

Cách xử lý "không tái hiện được" và "đúng thiết kế" có ở [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md); triage gọn có quyết định có ở [test-management Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md), mục Điều phối bug triage.

</details>

### Câu 12. Chuyển một đội test tay sang automation trong 6 tháng

- **Độ khó**: Nâng cao
- **Bài liên quan**: [test-automation Bài 01](../test-automation/01-khi-nao-tu-dong-hoa.md), [Bài 02](../test-automation/02-kim-tu-thap-va-goc-phan-tu.md), [Bài 04](../test-automation/04-thiet-ke-framework.md), [test-management Bài 03](../test-management/03-phan-bo-va-quan-ly-task.md)

Đội có 4 tester giỏi nghiệp vụ nhưng chưa từng viết code. Lãnh đạo muốn "sau 6 tháng có automation". Công việc test tay hằng ngày vẫn phải chạy. Bạn lập kế hoạch thế nào?

<details><summary>Đáp án gợi ý</summary>

Hai rủi ro chính (nhận định): công việc hiện tại bị bỏ bê vì ai cũng học; và framework do người mới viết thành nợ kỹ thuật.

Kế hoạch:

| Tháng | Việc |
|---|---|
| 1 | Chốt mục tiêu đo được với lãnh đạo, ví dụ "bộ smoke và regression API cho 3 luồng chính chạy mỗi đêm". Chọn công cụ. Một người có kinh nghiệm dựng khung framework, có thể là developer hoặc người thuê ngoài |
| 2–3 | Mỗi tester dành một phần thời gian cố định mỗi tuần để học, ghép cặp với người có kinh nghiệm. Bắt đầu bằng test API, vì ít vỡ hơn UI. Review code test bắt buộc |
| 4–5 | Mở rộng regression API; vài test UI cho luồng sống còn; đưa vào pipeline chạy hằng đêm |
| 6 | Đo: thời gian regression tay giảm bao nhiêu, test bắt được lỗi gì, flaky rate. Quyết định bước tiếp |

Phân bổ người:

- Không bắt cả 4 người cùng chuyển. Một hoặc hai người có thiên hướng đi trước, rồi kèm người sau.
- Ít nhất một người giữ vai trò chính cho exploratory và nghiệp vụ. Hiểu biết nghiệp vụ là thứ automation cần để có assertion đúng.
- Giảm phạm vi test tay tương ứng với thời gian học, và nói rõ với PM.

Tránh mục tiêu "tự động hóa X% test case": chỉ số này dễ bị chơi và không nói lên giá trị ([test-automation Bài 01](../test-automation/01-khi-nao-tu-dong-hoa.md), mục Chỉ số "số test case đã tự động hóa").

</details>

## Phần E: Khách hàng khó tính và khiếu nại

### Câu 13. UAT trả về 30 "bug", một nửa là yêu cầu mới

- **Độ khó**: Nâng cao
- **Bài liên quan**: [qa-fundamentals Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md), [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md), [test-management Bài 06](../test-management/06-lam-viec-voi-dev-po-va-stakeholder.md), [agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md)

Sau một tuần UAT, khách hàng gửi danh sách 30 "bug" kèm email: "Chất lượng quá kém, đội QA của các anh làm gì?" Bạn đọc qua và thấy khoảng một nửa là tính năng không có trong yêu cầu đã ký. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Không phản bác ngay trong email. Khách đang bực; tranh luận "đó không phải bug" bằng văn bản sẽ làm căng hơn.

**Bước 1: Phân loại từng mục, có căn cứ**

| Loại | Căn cứ | Xử lý |
|---|---|---|
| Defect: sai so với yêu cầu đã ký | Truy vết tới yêu cầu và AC | Sửa theo mức độ |
| Yêu cầu mới hoặc thay đổi | Không có trong yêu cầu đã ký | Đưa vào quy trình change request |
| Yêu cầu mơ hồ, hai bên hiểu khác nhau | Yêu cầu có, nhưng diễn đạt được hai cách | Thảo luận, thống nhất, có thể chia chi phí |
| Trùng, hoặc không tái hiện được | | Làm rõ với khách |

Ma trận truy vết là công cụ chính ở bước này ([qa-fundamentals Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md)).

**Bước 2: Họp với khách**, cùng PM. Đi qua từng mục theo bảng, bắt đầu bằng phần nhận lỗi và kế hoạch sửa, rồi mới đến phần yêu cầu mới. Thái độ: "Chúng tôi muốn làm rõ mục nào cần sửa ngay, mục nào cần ước lượng thêm."

**Bước 3: Nhìn lại phía mình**

- Nhóm "yêu cầu mơ hồ" lớn cho thấy review yêu cầu chưa đủ. Vài mục defect thật cho thấy test còn lọt.
- Nhận phần đó, nêu hành động cụ thể: AC dạng ví dụ được khách duyệt cho giai đoạn sau ([agile-testing Bài 02](../agile-testing/02-dor-dod-va-acceptance-criteria.md)); demo sớm từng phần để khách thấy trước UAT.

**Bước 4: Theo dõi danh sách đến khi đóng**, cập nhật cho khách theo lịch cố định.

</details>

### Câu 14. Khách hàng đòi xem mọi kết quả test sau một sự cố

- **Độ khó**: Trung bình
- **Bài liên quan**: [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md), [quality-leadership Bài 02](../quality-leadership/02-chi-so-chat-luong.md), [qa-fundamentals Bài 08](../qa-fundamentals/08-truy-vet-va-do-phu.md)

Sau một sự cố production tháng trước, khách hàng yêu cầu nhận báo cáo chi tiết mỗi ngày gồm toàn bộ test case và kết quả. Họ đặt câu hỏi cho từng case đạt: "Sao biết là đạt thật?" Đội mất 1–2 giờ mỗi ngày để trả lời. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Yêu cầu này là biểu hiện của mất niềm tin. Từ chối thì làm mất thêm; chiều mãi thì đội kiệt sức. Mục tiêu là khôi phục niềm tin bằng thông tin đúng loại (nhận định).

1. **Hỏi khách điều họ thật sự lo**: sự cố tháng trước có lặp lại không, vùng nào rủi ro cao. Thường câu trả lời hẹp hơn "mọi test case".
2. **Đưa ra báo cáo thay thế có độ tin cậy cao hơn danh sách case**:
   - Độ phủ theo rủi ro và theo yêu cầu.
   - Bằng chứng cho các vùng rủi ro cao: log, ảnh, kết quả automation có liên kết.
   - Tiến độ của các action item sau sự cố.
3. **Mời khách tham gia**: review bộ test của vùng rủi ro cao, hoặc xem một buổi test trực tiếp. Thấy cách làm tạo niềm tin nhanh hơn đọc 400 dòng "đạt".
4. **Thỏa thuận lộ trình**: báo cáo chi tiết hằng ngày trong 2 tuần, rồi chuyển sang báo cáo tuần kèm dashboard nếu không có sự cố mới.
5. **Ghi công sức trả lời vào kế hoạch** và báo PM; đây là chi phí có thật cần được thấy.

Syllabus nêu các bên khác nhau cần thông tin khác nhau, và giao tiếp nên được điều chỉnh theo người nhận (CTFL v4.0.1 mục 5.3.2 và 5.3.3).

</details>

### Câu 15. Khách khiếu nại hệ thống chậm vào giờ cao điểm

- **Độ khó**: Nâng cao
- **Bài liên quan**: [non-functional-testing Bài 01](../non-functional-testing/01-hieu-nang-cho-tester.md), [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md), [test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md)

Ba tháng sau go-live, khách hàng chuỗi bán lẻ khiếu nại: hệ thống bán hàng chậm vào giờ cao điểm cuối tuần, thu ngân phải chờ 10–15 giây mỗi hóa đơn. Hợp đồng và yêu cầu không có chỉ tiêu hiệu năng; dự án chưa từng test hiệu năng. Khách nói "chậm thế này thì là lỗi". Bạn đóng góp gì từ góc độ QA?

<details><summary>Đáp án gợi ý</summary>

**Ngắn hạn: giúp tìm nguyên nhân bằng số liệu**

- Thu thập dữ liệu thật: thời gian phản hồi theo percentile (p50, p95), theo giờ, theo cửa hàng, theo thao tác.
- Xác định chậm ở đâu: thao tác nào, server, database hay mạng cửa hàng.
- Dựng workload model từ dữ liệu cao điểm thật: số hóa đơn mỗi phút, số cửa hàng đồng thời, tỉ lệ thao tác ([non-functional-testing Bài 01](../non-functional-testing/01-hieu-nang-cho-tester.md), mục Workload model).
- Load test trên môi trường tương đương để tái hiện, không thử tải trên production của khách.

**Về tranh luận "có phải lỗi không":** không có yêu cầu hiệu năng thì không có chuẩn để nói đạt hay trượt. Nhưng người dùng chờ 15 giây mỗi hóa đơn là vấn đề thật của sản phẩm, dù hợp đồng có ghi hay không. QA không nên dùng "không có trong yêu cầu" để đứng ngoài. Việc phân định chi phí là của PM và hợp đồng.

**Dài hạn (nhận định):**

- Thống nhất với khách chỉ tiêu đo được, ví dụ "p95 thời gian lập hóa đơn ≤ 2 giây với N hóa đơn mỗi phút trên toàn chuỗi". Viết lại yêu cầu theo dạng ở Bài 01, mục Viết lại yêu cầu hiệu năng.
- Đưa test hiệu năng vào kế hoạch test các release sau, có ngưỡng trong pipeline.
- Rút kinh nghiệm cho dự án sau: yêu cầu phi chức năng là một mục trong test plan và trong review yêu cầu. Thiếu nó là một product risk nên có trong register từ đầu ([test-management Bài 05](../test-management/05-quan-ly-rui-ro-va-van-de.md)).

Syllabus xếp hiệu năng là product risk, ví dụ thời gian phản hồi không đạt (CTFL v4.0.1 mục 5.2.2). Tester đặt câu hỏi về hiệu năng ngay khi review yêu cầu là cách rẻ nhất để tránh tình huống này.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, các mục 5.1.1 (test plan), 5.1.3 (entry và exit criteria), 5.2.2 (project risk và product risk), 5.2.3 (phân tích product risk), 5.3.2 và 5.3.3 (báo cáo và truyền đạt tình trạng test): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Các cách xử lý, thứ tự ưu tiên và kế hoạch theo giai đoạn: nhận định, dựa trên các bài được liên kết ở từng câu
- Các tình huống, tên sản phẩm và số liệu trong bộ câu hỏi là tình huống minh họa, tự dựng
