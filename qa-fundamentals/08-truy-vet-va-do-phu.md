# Bài 08: Truy vết và độ phủ

Bài này trình bày traceability giữa test basis và testware (CTFL 1.4.4), requirements traceability matrix (RTM), ba loại độ phủ hay dùng trên dự án (yêu cầu, rủi ro, code) và lý do "100% coverage" vẫn để lọt defect; phần thực chiến đi vào giữ traceability ở mức bảo trì được và đọc số coverage cho đúng.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm và thực chiến
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Traceability theo syllabus

ISTQB CTFL v4.0.1, mục 1.4.4: để test monitoring và test control hiệu quả, cần thiết lập và duy trì traceability suốt quy trình test giữa phần tử test basis, testware gắn với chúng (test condition, rủi ro, test case), kết quả test và defect.

| Syllabus nêu | Ý nghĩa trên dự án |
|---|---|
| Traceability chính xác hỗ trợ đánh giá coverage; nên định nghĩa coverage criteria đo được ngay trong test basis | Coverage criteria làm KPI cho thấy test objective đạt tới đâu |
| Trace test case về yêu cầu để kiểm yêu cầu đã được test case phủ | Requirements coverage |
| Trace kết quả test về rủi ro để đánh giá residual risk của test object | Risk coverage, residual risk |
| Xác định tác động của thay đổi | Yêu cầu đổi thì biết case nào phải sửa, chạy lại |
| Hỗ trợ audit, đáp ứng tiêu chí IT governance | Chứng minh đã test yêu cầu bắt buộc |
| Báo cáo tiến độ và hoàn thành dễ hiểu hơn nhờ có trạng thái của phần tử test basis | Báo theo yêu cầu và rủi ro, không chỉ theo số case |
| Cung cấp thông tin đánh giá chất lượng sản phẩm, năng lực quy trình, tiến độ so với mục tiêu kinh doanh | Dữ liệu cho go/no-go |

Chuỗi truy vết đầy đủ:

```mermaid
flowchart LR
    R["Yêu cầu / AC"] --> TC["Test condition"]
    RK["Rủi ro"] --> TC
    TC --> T["Test case"]
    T --> KQ["Kết quả chạy"]
    KQ --> D["Defect"]
    D -. "trace ngược" .-> R
```

Trace theo hai chiều: xuôi (yêu cầu nào đã có test, test nào đã chạy) và ngược (defect này ảnh hưởng yêu cầu và rủi ro nào, test case này còn cần không khi yêu cầu bị bỏ).

### Requirements traceability matrix (RTM)

RTM là cách trình bày traceability dạng bảng: mỗi hàng là một phần tử test basis, các cột là testware và trạng thái. Syllabus không quy định mẫu RTM; mẫu dưới đây là nhận định.

| Cột | Nội dung | Vì sao cần |
|---|---|---|
| ID yêu cầu, AC | `US-41/AC2` | Đơn vị trace |
| Mức ưu tiên yêu cầu | Do stakeholder định | Requirements-based prioritization (mục 5.1.5) |
| Rủi ro liên quan | `R3` | Nối với risk register |
| Test case | `TC-110, TC-111` | Requirements coverage |
| Trạng thái chạy mới nhất | Passed / Failed / Blocked / Not run | Tiến độ theo yêu cầu |
| Defect mở | `BUG-880 (S2)` | Chất lượng theo yêu cầu |
| Ghi chú | "Chỉ test trên staging, chưa test với đối tác thật" | Giới hạn của coverage |

### Ba loại độ phủ hay dùng

Mục 5.3.1 liệt kê coverage metric (ví dụ requirements coverage, code coverage) và risk metric (ví dụ residual risk level) trong các metric test phổ biến.

| Loại | Cách tính | Trả lời câu hỏi | Không trả lời |
|---|---|---|---|
| Requirements coverage | Số yêu cầu (hoặc AC) có ít nhất một test đã chạy đạt / tổng số yêu cầu | Yêu cầu nào chưa được test? | Mỗi yêu cầu được test sâu đến đâu |
| Risk coverage | Số rủi ro đã có test chạy đạt theo mức độ đã định / tổng số rủi ro, kèm residual risk level | Rủi ro nào còn mở? | Rủi ro chưa ai nhận ra |
| Code coverage | Statement coverage: số statement đã chạy / tổng statement thực thi được (mục 4.3.1). Branch coverage: số branch đã chạy / tổng branch (mục 4.3.2) | Phần code nào chưa được test nào chạm tới? | Code có làm đúng yêu cầu không; yêu cầu nào chưa được code |

Ngoài ra, mỗi kỹ thuật black-box có coverage item và cách đo riêng (partition, giá trị biên, cột bảng quyết định, transition), xem [test-design-techniques](../test-design-techniques/README.md). Mục 4.3.3: chỉ làm black-box testing thì không có số đo code coverage thật; white-box coverage cung cấp phép đo khách quan.

### Vì sao 100% coverage vẫn sót

| Nguyên nhân | Theo syllabus | Mục |
|---|---|---|
| Chạy qua statement chưa chắc lộ defect | Defect phụ thuộc dữ liệu, ví dụ chia cho 0 chỉ fail khi mẫu số bằng 0 | 4.3.1 |
| 100% statement không bảo đảm mọi logic quyết định | Có thể chưa chạy hết branch | 4.3.1 |
| 100% branch chưa phủ mọi path | Defect cần chạy đúng một path cụ thể có thể lọt | 4.3.2 |
| Code coverage không thấy chức năng bị thiếu | Nếu phần mềm không cài đặt một yêu cầu, white-box testing có thể không phát hiện defect thiếu sót đó | 4.3.3 |
| Không thể test hết | Exhaustive testing là không thể, trừ trường hợp tầm thường | 1.3 |
| Không có defect chưa phải là đạt | Absence-of-defects fallacy: kiểm đúng mọi yêu cầu chưa đủ để hệ thống đáp ứng nhu cầu người dùng | 1.3 |

Thêm ba nguyên nhân thực tế (nhận định):

- **Requirements coverage chỉ đo theo test basis**: yêu cầu thiếu hoặc sai trong đặc tả thì 100% của một danh sách sai vẫn là 100%. Đây là lý do review yêu cầu ([Bài 07](07-static-testing-va-review.md)) đi trước traceability.
- **Mẫu số do người chọn**: "100% AC" khi mỗi AC chỉ có một case luồng chính, không có case âm.
- **Coverage trên môi trường khác production**: đạt trên staging với dữ liệu mẫu, chưa từng chạy với dữ liệu thật hoặc đối tác thật.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Traceability ở mức bảo trì được

**Tình huống minh họa.** Một dự án ngân hàng yêu cầu RTM cho audit. Đội đầu tiên làm bảng tính trace tới từng câu trong đặc tả, 1.500 dòng, cập nhật tay. Sau hai tháng bảng lệch với công cụ quản lý test, và trước đợt audit cả đội mất 4 ngày đối chiếu lại.

Senior chọn độ mịn theo mục đích:

| Mục đích | Độ mịn trace đủ dùng |
|---|---|
| Đội sản phẩm thông thường | Story và AC; rủi ro mức tính năng |
| Có yêu cầu hợp đồng hoặc pháp lý (mục 1.4.4: audit, IT governance) | Từng yêu cầu có mã trong đặc tả; lưu bằng chứng chạy (log, ảnh, phiên bản build) |
| Chỉ cần phân tích tác động khi đổi yêu cầu | Story; tag test case theo module |

Nguyên tắc: trace ghi tại nguồn (trường "Yêu cầu" và "Rủi ro" trên test case, link defect với test case), RTM được xuất tự động. Bảng tính nhập tay chỉ hợp với dự án rất nhỏ và ngắn.

### 2. Đọc số coverage trước khi báo cáo

**Tình huống minh họa.** Báo cáo tuần ghi "Requirements coverage 100%". Ba ngày sau release được duyệt thì phát hiện luồng hoàn tiền một phần chưa từng được test. Rà lại: yêu cầu "Hoàn tiền" có một test case duy nhất cho hoàn toàn bộ.

Trước khi báo một con số coverage, senior tự hỏi bốn câu:

1. **Mẫu số là gì?** Yêu cầu, AC, hay rủi ro? Đã có đủ chưa?
2. **"Được phủ" nghĩa là gì?** Có test, đã chạy, hay đã chạy đạt?
3. **Độ sâu bao nhiêu?** Chỉ luồng chính, hay đủ coverage item theo kỹ thuật đã chọn cho mức rủi ro đó?
4. **Ở đâu?** Môi trường nào, dữ liệu nào, phiên bản build nào?

Báo cáo tốt ghi coverage kèm giới hạn: "AC: 42/42 có test đạt; trong đó 8 AC rủi ro cao đã phủ đủ biên và case âm; hoàn tiền một phần chưa có test vì đặc tả chưa mô tả, đã hỏi PO". Mục 1.4.4 nói traceability làm báo cáo dễ hiểu nhờ trạng thái của phần tử test basis; một con số không kèm định nghĩa thì không làm được điều đó.

### 3. Code coverage: dùng để tìm chỗ hở, không làm mục tiêu

**Tình huống minh họa.** Ban quản lý đặt KPI "unit test coverage 80%". Ba tháng sau đạt 82%, nhưng số defect lọt không giảm. Rà lại: nhiều test gọi hàm mà không assert gì, chỉ để tăng số.

Cách senior dùng code coverage:

- **Nhìn phần chưa phủ, không nhìn phần trăm**: báo cáo coverage theo file cho biết module tính phí chưa có test nào chạm nhánh "khách VIP". Đó là thông tin để sinh thêm test, đúng như mục 4.3.3 mô tả.
- **Ưu tiên branch coverage ở code rủi ro cao**: branch coverage bao hàm statement coverage (mục 4.3.2).
- **Kết hợp với black-box**: code coverage cao không thấy yêu cầu bị thiếu (mục 4.3.3); requirements coverage cao không thấy nhánh code chưa chạy. Hai số trả lời hai câu hỏi khác nhau.
- **Không đặt KPI trần cho mọi module như nhau**: module cấu hình đơn giản không cần cùng mức với module tính tiền.

### 4. Phân tích tác động khi yêu cầu đổi giữa sprint

**Tình huống minh họa.** Ngày thứ 7 của sprint 10 ngày, PO đổi quy tắc: voucher không được cộng dồn với khuyến mãi theo hạng thành viên. Nhờ test case có trường "Yêu cầu" và "Rủi ro", tester lọc được ngay 14 case liên quan, trong đó 9 case đã chạy đạt cần cập nhật kết quả mong đợi và chạy lại, 3 case thành không còn giá trị, 2 case mới cần viết. Ước lượng thêm 0,5 ngày, báo PO trong 30 phút.

Không có traceability, câu trả lời sẽ là "để em xem lại toàn bộ", và quyết định của PO được đưa ra mà không biết chi phí. Đây là lợi ích "xác định tác động của thay đổi" ở mục 1.4.4.

### 5. Risk coverage trong buổi go/no-go

Báo "đã chạy 95% test case" không cho biết 5% còn lại là gì. Báo theo rủi ro thì có: "Rủi ro R1 (tính sai tiền) và R2 (trừ tiền hai lần) đã phủ đủ và đạt; R5 (thông báo gửi sai giờ) mới chạy luồng chính". Mục 1.4.4 nêu trace kết quả về rủi ro để đánh giá residual risk; đây là thông tin các bên liên quan cần để quyết định chấp nhận rủi ro (xem [Bài 06](06-test-plan-strategy-tieu-chi.md)).

## Ví dụ: RTM và báo cáo độ phủ cho release "Đổi điểm thưởng"

Bối cảnh giả định: tiếp nối story trong [Bài 07](07-static-testing-va-review.md), sau review có 6 AC. Risk register rút gọn:

| Rủi ro | Mô tả | Mức |
|---|---|---|
| R1 | Trừ điểm nhưng không tạo voucher, hoặc tạo hai voucher | Cao |
| R2 | Tính sai số điểm còn lại khi có điểm sắp hết hạn | Cao |
| R3 | Voucher áp sai ngành hàng | Trung bình |
| R4 | Hiển thị sai khi dịch vụ điểm chậm | Thấp |

### RTM

| Yêu cầu | Ưu tiên | Rủi ro | Test case | Trạng thái | Defect mở | Ghi chú |
|---|---|---|---|---|---|---|
| AC1 bảng đổi, tối thiểu 1.000 điểm | Cao | | TC-01 (999 điểm), TC-02 (1.000), TC-03 (5.000) | Passed | | Biên 999/1.000 |
| AC2 trừ điểm, thêm voucher | Cao | R1 | TC-04 | Passed | | |
| AC3 cùng thành công hoặc cùng thất bại, chống bấm hai lần | Cao | R1 | TC-05 (lỗi tạo voucher), TC-06 (bấm 2 lần), TC-07 (2 thiết bị cùng lúc) | TC-05, 06 Passed; TC-07 Failed | BUG-31 (S1): hai thiết bị tạo hai voucher | |
| AC4 trừ điểm sắp hết hạn trước | Trung bình | R2 | TC-08, TC-09 | Passed | | |
| AC5 hạn 30 ngày, trừ thẻ cào | Trung bình | R3 | TC-10, TC-11 | TC-10 Passed; TC-11 Not run | | Chờ dữ liệu ngành hàng thẻ cào trên staging |
| AC6 dịch vụ điểm lỗi hoặc chậm | Thấp | R4 | TC-12 | Passed | | Dùng stub giả lập timeout |

### Đo độ phủ

| Thước đo | Cách tính | Kết quả |
|---|---|---|
| AC có test | 6/6 | 100% |
| AC có toàn bộ test đã chạy | AC5 còn TC-11 chưa chạy: 5/6 | 83% |
| AC đạt hoàn toàn | AC3 có TC-07 fail, AC5 chưa chạy xong: 4/6 | 67% |
| Rủi ro cao đã phủ và đạt | R1 còn BUG-31 mở; R2 đạt: 1/2 | 50% |
| Test case đã chạy | 11/12 | 92% |

Cùng một bộ dữ liệu cho ra năm con số từ 50% đến 100%. Con số "92% test case đã chạy" nghe gần xong, nhưng con số quan trọng cho quyết định phát hành là "rủi ro cao R1 chưa đạt, có defect S1 mở".

### Báo cáo gửi các bên (trích)

> - **Kết luận**: chưa đạt exit criteria. R1 (trừ điểm hai lần, hai voucher) có BUG-31 mức S1 mở: hai thiết bị đổi cùng lúc tạo hai voucher và trừ điểm một lần.
> - **Theo yêu cầu**: 6/6 AC có test; 4/6 đạt hoàn toàn; AC5 chờ dữ liệu thẻ cào trên staging (dự kiến thứ Năm).
> - **Giới hạn**: AC6 test bằng stub, chưa test với dịch vụ điểm thật khi quá tải.
> - **Cần**: sửa BUG-31 (dev ước lượng 1 ngày), chạy lại TC-05 đến TC-07 và regression nhóm đổi điểm (0,5 ngày).

## Lỗi hay gặp

- **Báo coverage không kèm định nghĩa mẫu số và tử số.** "100%" của AC có test khác hẳn "100%" của AC đạt.
- **RTM nhập tay tách khỏi công cụ quản lý test.** Sau vài sprint bảng lệch và không ai tin.
- **Trace quá mịn khi không có lý do.** Chi phí bảo trì vượt giá trị; chọn độ mịn theo mục đích.
- **Coi code coverage là bằng chứng đã test đủ.** Mục 4.3.3: không thấy được yêu cầu bị thiếu.
- **Đặt KPI code coverage rồi thưởng phạt theo đó.** Test không assert xuất hiện để tăng số.
- **Chỉ trace yêu cầu, quên rủi ro.** Không đánh giá được residual risk, là thứ mục 1.4.4 nêu rõ.
- **Không trace defect về yêu cầu.** Không biết yêu cầu nào hay lỗi để tăng độ sâu test lần sau, và không thấy defect cluster (mục 1.3).

## Câu hỏi tự kiểm

1. PM hỏi: "Coverage bao nhiêu rồi?" Bạn có số requirements coverage 100%, test case đã chạy 88%, rủi ro cao đạt 3/5. Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Không chọn con số đẹp nhất. Trả lời bằng thứ quyết định phát hành: "Tất cả yêu cầu đã có test; 88% test đã chạy; nhưng 2 trong 5 rủi ro cao chưa đạt, cụ thể là ... ". Mục 1.4.4: trace kết quả về rủi ro để đánh giá residual risk.

Đánh đổi: câu trả lời dài hơn một con số. Có thể chuẩn hóa thành 3 dòng cố định trong mọi báo cáo (yêu cầu, rủi ro, giới hạn) để PM quen đọc và không phải hỏi lại.

</details>

2. Khách hàng yêu cầu RTM trace tới từng câu trong đặc tả 300 trang, nhưng dự án không có yêu cầu pháp lý nào. Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Hỏi mục đích trước: audit, kiểm soát thay đổi, hay chỉ muốn thấy tiến độ? Nếu là tiến độ và tác động thay đổi, trace tới mức yêu cầu có mã (hoặc tính năng) là đủ, và xuất RTM tự động từ công cụ.

Nếu khách vẫn cần độ mịn đó (hợp đồng ghi rõ), nêu chi phí bảo trì bằng ngày công mỗi sprint để đưa vào ước lượng, không âm thầm gánh. Đánh đổi: trace mịn cho phân tích tác động chính xác hơn nhưng tốn công; trace thô rẻ nhưng phân tích tác động phải đọc thêm.

</details>

3. Unit test đạt 95% branch coverage ở module tính phí, nhưng production vẫn tính sai phí cho khách doanh nghiệp. Phân tích nguyên nhân có thể có.

<details><summary>Đáp án gợi ý</summary>

Các giả thuyết, mỗi cái có cách kiểm:

- **Yêu cầu phí doanh nghiệp không được cài đặt hoặc cài thiếu**: code coverage không thấy được thiếu sót (mục 4.3.3). Kiểm: đối chiếu đặc tả với code.
- **Defect phụ thuộc dữ liệu**: nhánh đã chạy nhưng với giá trị không gây lỗi (mục 4.3.1). Kiểm: dữ liệu test có khách doanh nghiệp với đúng điều kiện production không.
- **Defect theo path**: mỗi branch đã chạy nhưng tổ hợp các branch gây lỗi chưa (mục 4.3.2).
- **Test không assert đúng kết quả**: test chạy code nhưng không kiểm số phí.

Hành động: thêm test black-box từ quy tắc phí (bảng quyết định), trace về yêu cầu phí doanh nghiệp. Bài học: báo cáo code coverage đi kèm requirements coverage.

</details>

4. Giữa sprint, PO bỏ một yêu cầu và thêm hai yêu cầu mới. Bạn dùng traceability thế nào để trả lời trong 30 phút?

<details><summary>Đáp án gợi ý</summary>

Lọc test case theo yêu cầu bị bỏ: đánh dấu không còn dùng (không xóa ngay nếu yêu cầu có thể quay lại). Lọc theo module và rủi ro liên quan để tìm case cần sửa kết quả mong đợi. Với hai yêu cầu mới, ước lượng số test condition và case theo mức rủi ro.

Trả lời PO: số case sửa, số case mới, công thêm, ảnh hưởng tới ngày hoàn thành. Mục 1.4.4: xác định tác động của thay đổi. Đánh đổi: nếu không đủ thời gian, đề xuất cái gì giảm độ sâu, để PO chọn.

</details>

5. Một tester trong đội báo "100% AC đã pass" nhưng bạn thấy mỗi AC chỉ có đúng một test case luồng chính. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Con số đúng nhưng gây hiểu sai về độ sâu. Không công khai phê bình; ngồi với tester xem lại theo mức rủi ro: AC rủi ro cao cần đủ coverage item của kỹ thuật đã chọn (biên, case âm, transition không hợp lệ), AC rủi ro thấp một case luồng chính có thể chấp nhận.

Thay đổi cách báo cáo của đội: thêm dòng "AC rủi ro cao đã phủ đủ theo kỹ thuật". Mục 4.5.2: AC mô tả cả kịch bản positive và negative, nên AC có kịch bản âm mà không có case âm là chưa phủ AC.

</details>

6. Ban quản lý muốn đặt KPI "code coverage 90% cho mọi service". Bạn góp ý thế nào?

<details><summary>Đáp án gợi ý</summary>

Đồng ý dùng code coverage, không đồng ý một ngưỡng chung làm KPI thưởng phạt. Lập luận: số được đặt làm mục tiêu sẽ bị tối ưu (test không assert); code coverage không phát hiện yêu cầu bị thiếu (mục 4.3.3); chi phí đạt 90% ở service cấu hình đơn giản không đáng.

Đề xuất thay: ngưỡng theo mức rủi ro (cao hơn cho service tính tiền, xác thực), không cho phép coverage giảm ở code mới thay đổi, và theo dõi defect lọt theo module để đánh giá hiệu quả thật. Đánh đổi: khó so sánh giữa các đội hơn một ngưỡng chung.

</details>

7. Bạn tiếp nhận một dự án đang chạy, không có traceability nào, còn 4 tuần tới release. Bạn bắt đầu từ đâu?

<details><summary>Đáp án gợi ý</summary>

Không dựng RTM đầy đủ ngược về quá khứ. Bắt đầu với rủi ro: cùng PO lập danh sách 10–15 rủi ro hoặc tính năng quan trọng nhất, gắn test case hiện có vào từng mục, tìm mục chưa có test. Từ nay mọi test case mới và defect mới bắt buộc có trường yêu cầu hoặc rủi ro.

Đánh đổi: phần ít rủi ro không có trace trong đợt phát hành này; ghi rõ trong báo cáo là giới hạn. Sau khi phát hành, mở rộng dần nếu cần audit.

</details>

8. (Ôn khái niệm) Vì sao 100% branch coverage bảo đảm 100% statement coverage, nhưng ngược lại thì không?

<details><summary>Đáp án gợi ý</summary>

Mục 4.3.2: branch coverage bao hàm statement coverage. Mọi statement nằm trên ít nhất một branch, nên chạy hết branch là chạy hết statement. Ngược lại, có thể chạy hết statement mà chưa chạy nhánh "false" của một `if` không có `else`, vì nhánh đó không chứa statement nào (mục 4.3.1).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.3, 1.4.4, 4.3.1, 4.3.2, 4.3.3, 4.5.2, 5.1.5, 5.3.1: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Bài liên quan trong repo: [test-design-techniques, Bài 01](../test-design-techniques/01-tu-yeu-cau-den-test-case.md) (traceability khi viết test case); [test-design-techniques, Bài 07](../test-design-techniques/07-hop-trang-statement-branch.md) (statement và branch coverage); [test-management, Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md) (metrics và báo cáo)
