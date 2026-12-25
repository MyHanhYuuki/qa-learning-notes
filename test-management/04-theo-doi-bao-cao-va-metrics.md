# Bài 04: Theo dõi, báo cáo và metrics

Bài này trình bày test monitoring và test control, cách phân biệt metric hữu ích với vanity metric (tiến độ, defect density, escape rate, reopen rate, flaky rate), mẫu báo cáo hằng ngày và hằng tuần, và một mẫu tóm tắt go/no-go đầy đủ cho release.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Danh sách nhóm metric và nội dung test completion report ở mức định nghĩa đã có ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md#ước-lượng-theo-dõi-và-báo-cáo); cách trình bày "chưa sẵn sàng" ở [Bài 06](06-lam-viec-voi-dev-po-va-stakeholder.md) của thư mục này.

## Khái niệm chính

### Test monitoring, test control, test completion

ISTQB CTFL v4.0, mục 5.3 và 1.4.1:

| Hoạt động | Nội dung | Ví dụ |
|---|---|---|
| Test monitoring | Thu thập thông tin về testing; đánh giá tiến độ và đo xem exit criteria hoặc các task gắn với exit criteria đã đạt chưa, ví dụ mục tiêu coverage cho product risk, yêu cầu, acceptance criteria | So số case đã chạy với kế hoạch; coverage theo rủi ro |
| Test control | Dùng thông tin monitoring để đưa ra control directive: hướng dẫn và hành động khắc phục | Ưu tiên lại test khi rủi ro thành sự cố; đánh giá lại entry hoặc exit criteria sau khi làm lại; điều chỉnh lịch khi môi trường giao chậm; thêm nguồn lực |
| Test completion | Thu thập dữ liệu từ hoạt động đã xong để tổng kết kinh nghiệm, testware; diễn ra ở các mốc dự án | Completion report cuối release |

```mermaid
flowchart LR
    P["Test plan, exit criteria"] --> E["Thực hiện test"]
    E --> M["Test monitoring: metric, coverage, tiến độ"]
    M --> Q{"Lệch kế hoạch hoặc rủi ro mới?"}
    Q -- "Có" --> C["Test control: control directive"]
    C --> E
    Q -- "Không" --> E
    M -->|"Đến mốc dự án"| D["Test completion: completion report"]
    M -.->|"Progress report định kỳ"| R["Người nhận báo cáo"]
```

*Hình: Monitoring cung cấp dữ liệu cho control và cho progress report; completion diễn ra ở các mốc dự án (CTFL v4.0, mục 5.3 và 1.4.1).*

Traceability giữa test basis, testware, kết quả và defect là điều kiện để monitoring và control hiệu quả: nó cho phép đánh giá coverage và mức residual risk (mục 1.4.4).

### Bảy nhóm metric

ISTQB CTFL v4.0, mục 5.3.1: metric được thu thập để cho thấy tiến độ so với lịch và ngân sách, chất lượng hiện tại của test object, và hiệu quả của hoạt động test so với objective.

| Nhóm (mục 5.3.1) | Ví dụ trong syllabus |
|---|---|
| Project progress | Task completion, resource usage, test effort |
| Test progress | Tiến độ implement test case, tiến độ chuẩn bị môi trường, số case chạy/chưa chạy, đạt/không đạt, thời gian thực thi |
| Product quality | Availability, response time, mean time to failure |
| Defect | Số lượng và priority của defect tìm được/đã sửa, defect density, defect detection percentage |
| Risk | Residual risk level |
| Coverage | Requirements coverage, code coverage |
| Cost | Chi phí testing, chi phí chất lượng của tổ chức |

### Công thức các metric thường dùng

Syllabus nêu tên defect density và defect detection percentage nhưng không cho công thức. Các công thức dưới đây là cách tính phổ biến, ghi là nhận định:

| Metric | Công thức (nhận định) | Ghi chú |
|---|---|---|
| Tiến độ thực thi | Số case đã chạy / số case kế hoạch | Nên tách theo mức rủi ro |
| Tỉ lệ đạt | Số case đạt / số case đã chạy | Không phản ánh chất lượng nếu case yếu |
| Defect density | Số defect / kích thước (story point, function point, KLOC, số màn hình) | Chỉ so được trong cùng đơn vị đo, cùng đội |
| Defect detection percentage (DDP) | Defect tìm trước release / (defect tìm trước release + defect tìm sau release) | Thuộc nhóm defect metric ở mục 5.3.1 |
| Escape rate | Defect tìm sau release / tổng defect, tức 1 − DDP | Cần cửa sổ thời gian cố định, ví dụ 30 ngày sau release |
| Reopen rate | Số defect bị mở lại / số defect đã đóng trong kỳ | Phản ánh chất lượng sửa và chất lượng confirmation test |
| Flaky rate | Số test cho kết quả khác nhau trên cùng code / tổng số test tự động, trong một cửa sổ | Xem [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md#test-flaky) |

### Báo cáo tiến độ và báo cáo hoàn tất

ISTQB CTFL v4.0, mục 5.3.2:

| | Test progress report | Test completion report |
|---|---|---|
| Mục đích | Hỗ trợ test control; đủ thông tin để sửa lịch, nguồn lực, test plan khi có lệch | Tóm tắt một hoạt động test (level, cycle, iteration); thông tin cho lần test sau |
| Tần suất | Định kỳ (hằng ngày, hằng tuần) | Một lần, khi hoàn tất |
| Nội dung điển hình | Kỳ báo cáo; tiến độ (trước/sau lịch) và lệch đáng kể; trở ngại và cách xử lý; metric; rủi ro mới và thay đổi; kế hoạch kỳ tới | Tóm tắt; đánh giá testing và chất lượng theo test plan gốc; lệch so với kế hoạch; trở ngại; metric; rủi ro chưa giảm thiểu, defect chưa sửa; bài học |

Người nhận khác nhau cần thông tin khác nhau, ảnh hưởng tới mức độ trang trọng và tần suất. Báo cáo trong đội thường thường xuyên và không trang trọng; completion report theo mẫu và chỉ một lần (mục 5.3.2). ISO/IEC/IEEE 29119-3 có mẫu cho test status report và test completion report (mục 5.3.2 dẫn).

Phương tiện truyền đạt trạng thái: trao đổi trực tiếp, dashboard (CI/CD dashboard, task board, burn-down chart), email, chat, tài liệu online, báo cáo chính thức. Đội phân tán có thể cần hình thức trang trọng hơn vì không phải lúc nào cũng gặp trực tiếp được (mục 5.3.3).

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Metric hữu ích và vanity metric

Vanity metric là số trông đẹp nhưng không giúp ra quyết định. Phép thử đơn giản: **"Nếu số này tăng gấp đôi hoặc giảm một nửa, ta làm gì khác?"** Không có câu trả lời thì đó là vanity metric.

| Metric | Khi nào là vanity | Khi nào hữu ích |
|---|---|---|
| Tổng số test case | Khoe "đội có 3.000 case" | Không có dạng hữu ích riêng; dùng coverage theo rủi ro thay thế |
| Tỉ lệ đạt 98% | Không nói case nào fail, rủi ro gì | Tách theo rủi ro: "rủi ro cao 100% đạt, rủi ro trung bình 92%, 3 case fail đều ở hoàn hạn mức" |
| Số bug tìm được mỗi tester | Xếp hạng cá nhân, sinh động cơ tách bug | Không dùng cho cá nhân; xem theo module để biết chỗ yếu ([qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md)) |
| Tiến độ thực thi | Một con số chung "75%" | Theo rủi ro và theo thời gian, so với đường kế hoạch |
| Defect density | So giữa hai đội dùng đơn vị khác nhau | So giữa các module trong cùng sản phẩm để tìm vùng cần test sâu |
| Escape rate | Tính cả lỗi giao diện nhỏ, không phân severity | Theo severity và theo nguyên nhân lọt (yêu cầu, thiếu test, môi trường khác) |
| Reopen rate | Đổ lỗi developer | Theo module hoặc loại sửa, để tìm chỗ cần developer tự kiểm hay cần unit test |
| Flaky rate | Báo cáo cho có | Ngưỡng hành động: vượt 2% thì dừng thêm test mới, sửa flaky trước (ngưỡng là nhận định) |
| Code coverage 85% | Mục tiêu tự thân | Kết hợp với requirements coverage và risk coverage (mục 5.3.1 xếp chúng cùng nhóm coverage) |

**Tình huống minh họa.** Đội báo "tỉ lệ đạt 97%" ba tuần liền, PO yên tâm. Sau release, lỗi hoàn hạn mức xuất hiện ở 4% đơn hoàn hàng. Ba case fail suốt ba tuần đều là case hoàn hạn mức, bị pha loãng trong 300 case giao diện đạt. Báo cáo theo rủi ro sẽ cho thấy ngay: "rủi ro R5 hoàn hạn mức: 3/12 case fail, chưa sửa".

### 2. Metric thay đổi hành vi

Khi một metric thành mục tiêu, người ta tối ưu metric thay vì mục tiêu (nhận định). Các ví dụ hay gặp:

| Mục tiêu đặt ra | Hành vi méo |
|---|---|
| "Tỉ lệ đạt trên 95%" | Không ghi case fail, đổi kỳ vọng cho khớp |
| "Escape rate dưới 5%" | Phân loại lỗi production là "change request" |
| "Mỗi tester 20 bug/sprint" | Tách một lỗi thành nhiều report |
| "Code coverage 90%" | Test không có assertion |

Cách giữ metric trung thực: dùng metric để đặt câu hỏi, không để thưởng phạt; xem nhiều metric cùng lúc để chúng kiểm tra lẫn nhau; luôn đi kèm câu chuyện (vì sao số đổi).

### 3. Từ monitoring sang control

Monitoring mà không dẫn tới hành động thì chỉ là ghi chép. Mỗi tín hiệu nên gắn với một control directive (mục 5.3):

| Tín hiệu từ monitoring | Control directive |
|---|---|
| Rủi ro R1 có 6 bug trong 2 ngày | Ưu tiên lại: tăng độ sâu R1, chuyển một người từ phần rủi ro thấp sang |
| Môi trường trễ 2 ngày | Điều chỉnh lịch, báo lệch trong progress report |
| Build mới sửa lại phần đã test | Đánh giá lại exit criteria của phần đó, lên lịch regression theo impact |
| Burn-down lệch kế hoạch 3 ngày | Thêm người, hoặc thương lượng bớt phạm vi |
| Flaky rate tăng từ 1% lên 4% | Dừng thêm test tự động mới, dành 1 ngày sửa flaky |

### 4. Báo cáo cho đúng người nghe

Syllabus nêu người nhận khác nhau cần thông tin khác nhau (mục 5.3.2, 5.3.3). Cách chia (nhận định):

| Người nghe | Cần biết | Hình thức |
|---|---|---|
| Đội phát triển | Bug mới, blocker, thứ tự xác minh | Board, chat, standup |
| PO, PM | Tiến độ theo rủi ro, rủi ro mới, quyết định cần đưa ra | Báo cáo tuần một trang |
| Lãnh đạo, khách hàng | Sẵn sàng release hay không, rủi ro còn lại bằng ngôn ngữ kinh doanh | Tóm tắt go/no-go, 5 dòng đầu là đủ |
| Đội offshore khác múi giờ | Trạng thái đầy đủ để làm tiếp mà không cần hỏi | Báo cáo viết cuối ngày, chi tiết hơn (mục 5.3.3) |

## Ví dụ thực tế

Bối cảnh giả định: release "Mua trước trả sau" của app "Chợ Nhanh" ([Bài 02](02-lap-ke-hoach-va-wbs.md#ví-dụ-thực-tế)).

### Báo cáo hằng ngày (gửi kênh chat của đội, 5 phút đọc)

```text
[Test daily] Trả sau - S2-N4
Tiến độ: 100/132 case đã chạy (76%), kế hoạch 80%. Chậm 0,5 ngày.
  - Rủi ro cao (US-1, US-2, US-3): 90/97 đã chạy, 86 đạt, 4 fail
    (97 gồm 12 case thanh toán lặp thêm từ S2-N2 sau BUG-224)
  - Rủi ro trung bình (US-4, US-5): 8/25 đã chạy (build sprint 2 vào test từ hôm qua)
  - Rủi ro thấp (US-6): 2/10 đã chạy
Bug mới hôm nay: 2 (0 cao, 2 trung bình)
BUG-224 (cao, trừ hạn mức hai lần, báo S2-N2): developer đã sửa trên build tối nay
Chờ xác minh: 4 (WIP 6)
Blocker: thiếu máy iOS 15 cho US-6, S mượn máy đội khác, hẹn sáng mai
Ngày mai: xác minh BUG-224, BUG-219, BUG-221; exploratory thanh toán lại; bắt đầu regression thanh toán
Cần quyết định: không
```

### Báo cáo hằng tuần (gửi PO, PM)

| Phần (mục 5.3.2) | Nội dung |
|---|---|
| Kỳ báo cáo | Sprint 2, tuần 1 (gửi cuối ngày S2-N5) |
| Tiến độ | 107/115 case đã chạy (93%), kế hoạch 95%; chậm 0,5 ngày do thêm case thanh toán lặp |
| Lệch đáng kể | Thêm 12 case cho BUG-224 (thanh toán lặp); dùng 1 trong 2 ngày buffer. PO bỏ US-6 khỏi release hôm nay (ra ở 4.13, [Bài 06](06-lam-viec-voi-dev-po-va-stakeholder.md#ví-dụ-thực-tế)): bỏ 10 case US-6 và 7 case biên của US-4 (chỉ giữ luồng chính), phạm vi giảm từ 132 xuống 115 case |
| Trở ngại và cách xử lý | Sandbox đối tác bảo trì S2-N6; US-1 vòng 2 trên sandbox đã chạy xong trước đó |
| Metric | Bảng dưới |
| Rủi ro mới và thay đổi | PR2 (trừ hạn mức hai lần) tăng likelihood từ 3 lên 4 sau BUG-224 ([Bài 05](05-quan-ly-rui-ro-va-van-de.md#ví-dụ-thực-tế)) |
| Kế hoạch tuần tới | Hoàn tất thực thi, regression thanh toán, xác minh bug, chuẩn bị go/no-go |
| Cần quyết định | PO xác nhận: hạng Bạc có ngoài phạm vi release này không |

| Metric | Tuần trước | Tuần này | Xu hướng |
|---|---|---|---|
| Case rủi ro cao đã chạy | 40% | 97% (94/97) | Đúng kế hoạch |
| Bug mở severity cao | 2 | 1 | Giảm |
| Bug mới mỗi tuần (rủi ro cao) | 9 | 5 | Giảm, chưa về gần 0 |
| Reopen rate | 8% | 15% | Tăng: 3/20 bug sửa bị mở lại, đều ở US-3 |
| Flaky rate regression tự động | 1,2% | 1,5% | Dưới ngưỡng 2% |

Nhận xét kèm số: reopen rate tăng tập trung ở US-3, đề nghị developer thêm unit test cho hàm trừ hạn mức trước khi chuyển bug sang "đã sửa".

### Tóm tắt go/no-go (mẫu đầy đủ)

Phần đầu dành cho người chỉ đọc 30 giây; phần sau là căn cứ.

| Phần | Nội dung mẫu |
|---|---|
| **Khuyến nghị** | **Go có điều kiện**: release cho 10% người dùng ngày 29/01, mở rộng 100% sau 3 ngày nếu không có sự cố trừ hạn mức |
| **Lý do một dòng** | Mọi exit criteria đạt; còn 2 bug severity trung bình, đều có cách làm tạm và đã được PO chấp nhận; rủi ro còn lại thấp và theo dõi được |
| Phạm vi đã test | US-1 đến US-5; regression thanh toán, giỏ hàng, hoàn hàng |
| Ngoài phạm vi | US-6 lịch sử trả sau (PO dời sang 4.13 ngày S2-N5); performance test (đội hạ tầng, kết quả đạt ngày 27/01); hạng Bạc |
| Build | Release candidate 4.12.0-rc3, đã baseline (mục 5.4) |

**Đối chiếu exit criteria**

| Exit criteria | Mục tiêu | Thực tế | Đạt |
|---|---|---|---|
| Case rủi ro cao đã chạy và đạt | 100% | 97/97 chạy, 97 đạt | Có |
| Case rủi ro trung bình đã chạy | 100% phạm vi sau quyết định S2-N5 | 18/18 chạy, 16 đạt (2 fail ứng với 2 bug trung bình dưới đây) | Có |
| Bug severity cao mở | 0 | 0 | Có |
| Bug severity trung bình mở | ≤ 3, đã được PO chấp nhận | 2 (BUG-233, BUG-235), PO đã chấp nhận | Có |
| Regression thanh toán | 100% đạt | 100% | Có |
| Flaky rate regression tự động | < 2% | 1,5% | Có |

**Rủi ro còn lại**

| Rủi ro | Mức | Lý do còn lại | Biện pháp sau release | Người chấp nhận |
|---|---|---|---|---|
| BUG-233: nhắc hạn gửi lúc 0 giờ thay vì 9 giờ | Trung bình | Không sai tiền, gây phiền | Tắt nhắc tự động, gửi tay ngày đầu; sửa ở bản kế tiếp | PO, vận hành |
| BUG-235: email xác nhận trả nợ thiếu số kỳ còn lại | Trung bình | Không sai tiền; app vẫn hiện đúng số kỳ | Chăm sóc khách hàng có câu trả lời mẫu; sửa ở bản kế tiếp | PO |
| US-4 chỉ test luồng chính: 7 case biên đổi múi giờ chưa chạy | Thấp | PO chấp nhận khi thương lượng phạm vi ngày S2-N5 | Theo dõi khiếu nại nhắc hạn tuần đầu | PO |
| PR2: trừ hạn mức hai lần khi thanh toán lặp (đã sửa BUG-224) | Thấp | Đã sửa và xác minh, nhưng chỉ test trên sandbox, chưa test với tải thật | Release 10%; cảnh báo khi một đơn trừ hạn mức hai lần | PO, tech lead |

**Xu hướng và căn cứ**

| Căn cứ | Số liệu |
|---|---|
| Bug mới rủi ro cao | Sprint 1 tuần 2: 9; sprint 2 tuần 1: 5; 3 ngày cuối: 0 |
| Reopen rate | Giảm về 5% sau khi bổ sung unit test cho US-3 |
| Lệch so với kế hoạch | Dùng 2/2 ngày buffer; thêm 12 case thanh toán lặp; bỏ US-6 (10 case) và 7 case biên US-4 theo quyết định của PO; phạm vi cuối 115 case (97 rủi ro cao, 18 rủi ro trung bình) |
| Bài học | Môi trường iOS cũ cần chuẩn bị từ sprint 1 |

**Điều kiện rollback**: có từ 1 trường hợp trừ hạn mức hai lần đã xác nhận, hoặc tỉ lệ lỗi thanh toán trả sau trên 1%.

**Quyết định**: (người có thẩm quyền ghi tên, thời điểm, lựa chọn)

## Lỗi hay gặp / hiểu nhầm

- **Một con số tiến độ chung cho mọi thứ.** Nên tách theo rủi ro; monitoring đo theo mục tiêu coverage của product risk (mục 5.3).
- **Metric không dẫn tới hành động.** Monitoring phục vụ control (mục 5.3); số không ai dùng để quyết định thì bỏ.
- **Dùng metric để xếp hạng cá nhân.** Metric trong syllabus dùng cho tiến độ, chất lượng sản phẩm, hiệu quả hoạt động test (mục 5.3.1), không phải đánh giá người.
- **Một mẫu báo cáo cho mọi người nghe.** Người nhận khác nhau cần thông tin và hình thức khác nhau (mục 5.3.2, 5.3.3).
- **So defect density giữa các đội khác cách đo.** Chỉ so được trong cùng đơn vị, cùng cách đếm (nhận định).
- **Escape rate không có cửa sổ thời gian.** Số sẽ tăng mãi theo thời gian, không so được giữa các release (nhận định).
- **Go/no-go bắt đầu bằng 20 slide số liệu.** Khuyến nghị và lý do lên đầu, căn cứ để sau (nhận định).
- **Báo cáo không có phần "cần quyết định".** Người đọc không biết cần làm gì với báo cáo (nhận định).

## Câu hỏi tự kiểm

1. Quản lý yêu cầu đội test báo cáo "tỉ lệ đạt" mỗi ngày và đặt mục tiêu trên 95%. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Tỉ lệ đạt chung dễ thành vanity metric và có thể bị méo khi thành mục tiêu: người ta ngại ghi case fail (nhận định).

Đề xuất:
- Báo cáo tỉ lệ đạt theo mức rủi ro, kèm danh sách case fail ở rủi ro cao.
- Thay mục tiêu "trên 95%" bằng exit criteria theo rủi ro, ví dụ 100% case rủi ro cao đạt, 0 bug severity cao mở (mục 5.1.3 nêu coverage và số defect chưa xử lý là thước đo độ kỹ).
- Thêm coverage theo yêu cầu và rủi ro (mục 5.3.1).

Đánh đổi: báo cáo dài hơn một dòng, nhưng người đọc biết chỗ nào đáng lo.

</details>

2. Escape rate tháng này là 12%, tháng trước 4%. Lãnh đạo hỏi "QA làm kém đi à?". Bạn phân tích thế nào?

<details><summary>Đáp án gợi ý</summary>

Không kết luận từ một con số. Kiểm tra:
- **Cửa sổ và cách đếm** có giống nhau không (cùng 30 ngày, cùng tiêu chí đếm).
- **Phân theo severity**: 12% có phải toàn lỗi nhỏ không.
- **Phân theo nguyên nhân lọt**: yêu cầu thiếu, không có test, môi trường test khác production, bug đã biết nhưng chấp nhận hoãn.
- **Thay đổi bối cảnh**: release tháng này lớn hơn, nhiều tích hợp mới, ít thời gian test hơn.

Mỗi nguyên nhân dẫn tới hành động khác nhau, và chỉ một phần thuộc về test. Trình bày bằng bảng nguyên nhân kèm hành động đề xuất. Giọng xây dựng (mục 1.5.1).

</details>

3. Reopen rate tăng từ 5% lên 18% trong 2 sprint. Bạn làm gì với thông tin này?

<details><summary>Đáp án gợi ý</summary>

Phân tích theo module, loại bug, người sửa (không để đổ lỗi mà để tìm mẫu). Các nguyên nhân hay gặp:
- Sửa vội, thiếu unit test.
- Mô tả bug thiếu, developer sửa sai chỗ.
- Tester xác minh trên môi trường hoặc build khác (cần configuration management, mục 5.4).
- Bug thật ra là nhiều lỗi gộp.

Hành động tùy nguyên nhân: developer tự chạy lại các bước tái hiện trước khi chuyển trạng thái, bổ sung unit test cho vùng hay reopen, chuẩn hóa defect report. Theo dõi tiếp 2 sprint để xem có giảm không.

</details>

4. Bộ regression tự động có flaky rate 6%. Đội đã quen "chạy lại cho xanh". Bạn đưa vấn đề này vào báo cáo và hành động thế nào?

<details><summary>Đáp án gợi ý</summary>

Flaky 6% nghĩa là kết quả đỏ không còn đáng tin, bug thật có thể bị bỏ qua khi "chạy lại cho xanh" (nhận định).

- **Đưa vào báo cáo tuần** như một rủi ro: độ tin cậy của regression giảm.
- **Đặt ngưỡng hành động**: trên 2% thì dừng thêm test tự động mới, cách ly test flaky khỏi pipeline chặn release, dành thời gian sửa theo thứ tự test quan trọng nhất trước.
- **Theo dõi flaky rate theo tuần**.

Đánh đổi: tạm chậm mở rộng automation để lấy lại niềm tin vào kết quả. Chi tiết kỹ thuật xử lý flaky ở [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md).

</details>

5. PM muốn một báo cáo duy nhất gửi cả đội developer, PO và giám đốc khối. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Người nhận khác nhau cần thông tin khác nhau (mục 5.3.2, 5.3.3). Có thể giữ một nguồn dữ liệu nhưng nhiều tầng:
- Đầu báo cáo: 3–5 dòng khuyến nghị, rủi ro chính, quyết định cần đưa ra (cho giám đốc).
- Giữa: tiến độ theo rủi ro và metric xu hướng (cho PO).
- Cuối hoặc link: danh sách bug, blocker chi tiết (cho developer).

Đánh đổi: tốn thêm 15 phút mỗi tuần để viết phần tóm tắt, đổi lại mỗi người đọc đúng phần của mình và báo cáo thực sự được đọc.

</details>

6. Ngày go/no-go, mọi exit criteria đạt, nhưng bạn thấy bug mới ở rủi ro cao vẫn ra đều 3 bug mỗi ngày. Bạn khuyến nghị thế nào?

<details><summary>Đáp án gợi ý</summary>

Exit criteria đạt chỉ là điều kiện cần. Xu hướng bug mới ở rủi ro cao chưa giảm là tín hiệu sản phẩm chưa ổn định: còn defect chưa tìm thấy. Đây là thông tin bên liên quan cần biết.

- Đưa xu hướng vào tóm tắt go/no-go.
- Khuyến nghị go có điều kiện (release giới hạn, theo dõi sát) hoặc lùi vài ngày để test thêm vùng đó.
- Đề xuất xem lại exit criteria cho release sau, thêm tiêu chí về xu hướng.

Quyết định thuộc bên liên quan; tester bảo đảm họ quyết định với đủ thông tin (mục 1.1.1, 5.1.3). Đánh đổi: có thể bị coi là "đổi luật giữa chừng", nên nói rõ đây là khuyến nghị dựa trên dữ liệu, không phải phủ quyết.

</details>

7. (Ôn khái niệm) Một test progress report theo syllabus gồm những phần nào?

<details><summary>Đáp án gợi ý</summary>

Kỳ báo cáo; tiến độ (trước hay sau lịch) kèm lệch đáng kể; trở ngại và cách xử lý; metric; rủi ro mới và thay đổi trong kỳ; kế hoạch test kỳ tới (mục 5.3.2).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.1.1, 1.4.1, 1.4.4, 1.5.1, 5.1.3, 5.3, 5.3.1, 5.3.2, 5.3.3, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISO/IEC/IEEE 29119-3 (mẫu test status report, test completion report), được syllabus dẫn ở mục 5.3.2; bài này không trích nội dung chuẩn.
- Test flaky trong repo: [test-automation Bài 03](../test-automation/03-locator-page-object-va-test-flaky.md)
