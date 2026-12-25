# Bài 07: Kiểm thử release và hotfix

Bài này đi qua những ngày cuối của một release, từ code freeze tới khi bản mới chạy ổn trên production: kế hoạch regression cho release candidate, release checklist, smoke trên production, rollback, và quy trình hotfix khi có sự cố sau release.

- **Cấp độ**: Nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Bài tiếp nối release "Mua trước trả sau" của app "Chợ Nhanh": kế hoạch và milestone ở [Bài 02](02-lap-ke-hoach-va-wbs.md#ví-dụ-thực-tế), mẫu tóm tắt go/no-go ở [Bài 04](04-theo-doi-bao-cao-va-metrics.md#tóm-tắt-gono-go-mẫu-đầy-đủ). Khái niệm maintenance testing và tình huống hot fix nửa đêm đã có ở [qa-fundamentals Bài 03](../qa-fundamentals/03-cap-do-va-loai-kiem-thu.md); bài này đi vào quy trình cho cả đội.

## Khái niệm chính

### Cơ sở trong syllabus

| Điểm | Nội dung | Mục |
|---|---|---|
| Maintenance testing | Thay đổi trên hệ thống đang vận hành có thể là phát hành theo kế hoạch hoặc ngoài kế hoạch (hot fix). Test gồm đánh giá thay đổi đã cài thành công và kiểm regression ở phần không đổi, thường là phần lớn hệ thống | 2.3 |
| Phạm vi maintenance testing | Phụ thuộc mức rủi ro của thay đổi, kích thước hệ thống hiện có, kích thước thay đổi | 2.3 |
| Impact analysis | Có thể làm trước khi thay đổi để quyết định có nên thay đổi không; nên làm trước regression để biết phạm vi | 2.3, 2.2.3 |
| Confirmation và regression | Confirmation testing xác nhận defect gốc đã sửa; khi thiếu thời gian, tối thiểu chạy lại các bước tái hiện failure. Regression testing xác nhận thay đổi (kể cả bản sửa) không gây hậu quả xấu | 2.2.3 |
| Entry criteria | Ví dụ điển hình: mọi smoke test đã đạt | 5.1.3 |
| Exit criteria khi hết thời gian | Hết thời gian hoặc ngân sách là exit criteria hợp lệ nếu bên liên quan đã xem xét và chấp nhận rủi ro go live mà không test thêm | 5.1.3 |
| Baseline | Configuration item được duyệt cho test trở thành baseline, chỉ đổi qua change control chính thức; có thể quay về baseline trước để tái hiện kết quả test | 5.4 |
| Test completion | Diễn ra ở các mốc như phát hành hệ thống hoặc hoàn tất một maintenance release | 5.3 |
| Acceptance testing | Gồm cả operational acceptance testing; nhằm chứng minh sẵn sàng triển khai | 2.2.1 |

### Thuật ngữ thực hành

Các thuật ngữ sau không định nghĩa trong syllabus CTFL. Cách dùng là thực hành phổ biến (nhận định), trừ chỗ có dẫn nguồn.

| Thuật ngữ | Nghĩa trong bài |
|---|---|
| Code freeze | Mốc sau đó nhánh release chỉ nhận sửa bug đã duyệt, không nhận tính năng hay thay đổi khác |
| Release candidate (RC) | Build được chọn để phát hành nếu đạt, đã baseline, đánh số (ví dụ `4.12.0-rc3`) |
| Release checklist | Danh sách kiểm có người chịu trách nhiệm, dùng trước, trong và sau khi triển khai |
| Smoke trên production | Bộ kiểm ngắn, an toàn, chạy ngay sau khi triển khai để xác nhận luồng chính hoạt động |
| Rollback | Đưa hệ thống về trạng thái trước release. Có thể là triển khai lại bản cũ, tắt feature flag, hoặc khôi phục dữ liệu |
| Hotfix | Bản sửa khẩn ngoài kế hoạch cho sự cố đang ảnh hưởng production (syllabus gọi là hot fix, mục 2.3) |
| Canary release | Triển khai cho một phần nhỏ production hoặc người dùng trước, so sánh với phần còn lại. Google SRE Workbook mô tả canarying về bản chất là một quá trình A/B |
| Release toggle | Feature flag cho phép đưa code chưa hoàn tất lên production ở trạng thái tắt. Bài "Feature Toggles" của Hodgson trên martinfowler.com mô tả release toggle là tạm thời, thường không nên tồn tại lâu hơn một hai tuần |

### Ba cách quay lại và cái giá của mỗi cách

| Cách | Nhanh | Giới hạn |
|---|---|---|
| Tắt feature flag | Thường vài phút, không cần triển khai | Chỉ áp dụng cho phần nằm sau flag; dữ liệu đã ghi vẫn còn |
| Triển khai lại bản trước | Phụ thuộc pipeline | Không đảo được migration dữ liệu không tương thích ngược; client mobile đã cập nhật không quay lại được |
| Khôi phục dữ liệu từ bản sao lưu | Chậm, có thể mất dữ liệu phát sinh sau thời điểm sao lưu | Là phương án cuối; cần đã chạy thử |

Google SRE Workbook nêu: release nhỏ và thường xuyên làm từng artifact chứa ít thay đổi hơn, nên rẻ và dễ roll back hơn khi có bug. Hệ quả cho tester: release càng gom nhiều thay đổi, kế hoạch rollback càng phải được test kỹ (nhận định).

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus hay tài liệu khác thì ghi nguồn.

### 1. Code freeze bị thủng

**Tình huống minh họa.** Ngày S2-N8, sau code freeze một ngày, PO xin đưa thêm "đổi chữ trên nút xác nhận" vì marketing cần. Developer nói chỉ là một dòng text. Tester chạy lại smoke, đạt. Trên production, nút đổi chữ nhưng file ngôn ngữ mới thiếu một khóa khác, làm màn hình lỗi với người dùng chọn tiếng Anh.

Code freeze có giá trị vì nó cho phép kết quả test áp dụng cho build sẽ phát hành. Mỗi ngoại lệ làm kết quả cũ mất một phần giá trị. Senior không cấm tuyệt đối, mà đặt quy trình ngoại lệ:

| Câu hỏi | Ai trả lời |
|---|---|
| Không đưa vào thì hậu quả gì? Có chờ được bản sau không? | PO |
| Thay đổi chạm vào file, module nào? (impact analysis, mục 2.2.3) | Developer |
| Test lại gì, mất bao lâu? Có cần RC mới không? | Senior QA |
| Ai chấp nhận rủi ro nếu vẫn đưa vào? | Người có thẩm quyền release |

Mọi ngoại lệ tạo RC mới (`rc4`), không sửa đè lên RC đã baseline (mục 5.4). Tổng số ngoại lệ sau freeze đưa vào báo cáo hoàn tất để bàn ở retrospective.

### 2. Regression cho release candidate: chạy gì trên RC nào

**Tình huống minh họa.** Đội chạy regression đầy đủ 2 ngày trên `rc1`. Có 3 bug, sửa thành `rc2`, rồi 1 bug nữa, thành `rc3`. PM hỏi: "rc3 có cần chạy lại 2 ngày không?"

Câu trả lời dựa vào impact analysis (mục 2.2.3) và mức rủi ro của thay đổi (mục 2.3), không phải "luôn luôn" hay "không bao giờ":

| Giữa hai RC thay đổi gì | Chạy trên RC mới |
|---|---|
| Chỉ sửa text, cấu hình hiển thị | Confirmation + smoke |
| Sửa logic trong một module, không đổi giao diện với module khác | Confirmation + regression module đó + smoke luồng chính |
| Sửa ở thành phần dùng chung (thanh toán, xác thực, thư viện) | Confirmation + regression tầng R1 toàn hệ thống |
| Nâng thư viện, đổi cấu hình hạ tầng, migration dữ liệu | Regression R1 + R2 của vùng liên quan, cân nhắc chạy lại toàn bộ tự động |

Điều kiện để làm được như vậy: regression tự động chạy trên mọi RC (mục 2.2.3 khuyến nghị đưa regression tự động vào CI), và bộ test đã chia tầng ([test-design-techniques Bài 10](../test-design-techniques/10-chat-luong-bo-test-va-regression.md)).

### 3. Smoke trên production phải an toàn

**Tình huống minh họa.** Sau triển khai lúc 22 giờ, tester đặt một đơn thật bằng tài khoản cá nhân để smoke luồng trả sau. Đơn đi vào hệ thống kho, kế toán và báo cáo doanh thu của đối tác tài chính. Hôm sau ba bộ phận phải xử lý tay.

Smoke trên production có ràng buộc mà staging không có (nhận định):

| Nguyên tắc | Ví dụ |
|---|---|
| Ưu tiên kiểm chỉ đọc | Trang chủ, tìm kiếm, xem chi tiết sản phẩm, xem hạn mức |
| Thao tác ghi dùng tài khoản test đã thỏa thuận | Tài khoản được đánh dấu để bị loại khỏi báo cáo, kho, đối soát |
| Không tạo giao dịch tiền thật, trừ khi có quy trình hoàn và người duyệt | Đơn 1.000 đồng có quy trình hủy và hoàn, kế toán biết trước |
| Kiểm cả tín hiệu, không chỉ giao diện | Tỉ lệ lỗi 5xx, tỉ lệ thanh toán thành công, log lỗi mới |
| Có thời hạn và người chịu trách nhiệm | 15 phút sau triển khai; người trực ghi kết quả vào checklist |

Smoke trên production không thay thế test trên staging. Nó chỉ trả lời câu hỏi: bản vừa triển khai có chạy trong môi trường thật không.

### 4. Rollback chưa từng chạy thử là rollback không tồn tại

**Tình huống minh họa.** Release có migration thêm cột và đổi kiểu dữ liệu hạn mức. Sự cố xảy ra sau 2 giờ, đội quyết rollback. Bản cũ không đọc được kiểu dữ liệu mới. Mất 4 giờ để viết script đảo migration giữa đêm.

Senior đưa rollback vào phạm vi test:

- **Trước release**: hỏi "rollback bằng cách nào, mất bao lâu, mất dữ liệu gì?" cho từng thay đổi lớn. Migration không tương thích ngược là một rủi ro cần đưa vào risk register ([Bài 05](05-quan-ly-rui-ro-va-van-de.md)).
- **Trên staging**: chạy thử triển khai bản mới, tạo dữ liệu, rollback về bản cũ, kiểm bản cũ còn đọc được dữ liệu. Đây là test, có case và kết quả.
- **Điều kiện rollback ghi trước**, bằng số, trong tóm tắt go/no-go ([Bài 04](04-theo-doi-bao-cao-va-metrics.md#tóm-tắt-gono-go-mẫu-đầy-đủ)): ví dụ "có từ 1 trường hợp trừ hạn mức hai lần đã xác nhận, hoặc tỉ lệ lỗi thanh toán trả sau trên 1%". Quyết định lúc nửa đêm dựa trên tiêu chí đã thống nhất lúc tỉnh táo.
- **Ưu tiên feature flag cho tính năng rủi ro cao**: tắt nhanh hơn triển khai lại. Nhưng bản thân flag cũng cần test: cả trạng thái bật và tắt, và cả chuyển từ bật sang tắt khi có giao dịch đang dở. Hodgson gọi feature toggle là "inventory" có chi phí duy trì; flag tồn tại lâu làm số tổ hợp cần test tăng.

Client mobile là trường hợp đặc biệt: bản đã lên cửa hàng ứng dụng và người dùng đã cập nhật thì không rollback được. Cách giảm rủi ro là flag phía server và tương thích ngược của API (nhận định).

### 5. Hotfix: nhanh nhưng không bỏ bước

**Tình huống minh họa.** Ngày thứ hai sau release 10%, khách hủy đơn trả sau nhưng hạn mức không được hoàn lại. 140 khách bị ảnh hưởng. Developer có bản sửa sau 1 giờ và muốn triển khai ngay.

Phạm vi test hotfix phụ thuộc rủi ro của thay đổi (mục 2.3). Bước không được bỏ, chỉ được thu gọn:

```mermaid
flowchart TD
    A["Sự cố production được xác nhận"] --> B{"Giảm thiệt hại ngay được không? (tắt flag, thu hẹp rollout, rollback)"}
    B -- "Được" --> C["Giảm thiệt hại trước, sau đó sửa theo lịch bình thường hoặc hotfix"]
    B -- "Không" --> D["Quyết định hotfix: người có thẩm quyền, mức độ, khung giờ"]
    C --> D
    D --> E["Nhánh hotfix từ đúng bản đang chạy trên production"]
    E --> F["Confirmation: tái hiện trên bản cũ, hết lỗi trên bản sửa"]
    F --> G["Regression hẹp theo impact analysis + smoke tự động luồng chính"]
    G --> H{"Đạt?"}
    H -- "Không" --> E
    H -- "Có" --> I["Triển khai, smoke production, theo dõi tín hiệu theo điều kiện rollback"]
    I --> J["Gộp bản sửa về nhánh chính, thêm test vào regression, xử lý dữ liệu bị ảnh hưởng, RCA"]
```

Ba lỗi hay gặp nhất của hotfix (nhận định):

| Lỗi | Hậu quả | Phòng |
|---|---|---|
| Nhánh hotfix tạo từ nhánh chính thay vì từ bản đang chạy | Hotfix mang theo tính năng chưa test | Tạo từ tag của bản production; kiểm danh sách commit |
| Không gộp bản sửa về nhánh chính | Release sau làm lỗi xuất hiện lại | Mục bắt buộc trong checklist hotfix |
| Chỉ sửa code, quên dữ liệu đã hỏng | 140 khách vẫn bị kẹt hạn mức sau khi hotfix | Script xử lý dữ liệu là một phần của hotfix, cũng cần test |

Giảm thiệt hại thường đến trước sửa lỗi: thu hẹp rollout từ 10% về 0%, hoặc tắt tính năng, trong lúc chuẩn bị hotfix. Senior nêu lựa chọn này ngay trong cuộc gọi sự cố, vì nhóm đang áp lực thường chỉ nghĩ tới sửa code.

## Ví dụ thực tế

Bối cảnh giả định: release `4.12.0` "Mua trước trả sau" của "Chợ Nhanh". Code freeze S2-N7, go/no-go S2-N10, khuyến nghị go có điều kiện cho 10% người dùng ([Bài 04](04-theo-doi-bao-cao-va-metrics.md#tóm-tắt-gono-go-mẫu-đầy-đủ)).

### Kế hoạch regression cho release candidate

| RC | Ngày | Thay đổi so với RC trước | Chạy | Kết quả |
|---|---|---|---|---|
| rc1 | S2-N7 | Build code freeze | Regression tự động toàn bộ; regression thủ công R1 + R2 thanh toán, giỏ hàng, hoàn hàng; 4 phiên exploratory | 3 bug (1 cao) |
| rc2 | S2-N8 | Sửa 3 bug; 1 bug nằm trong module hạn mức dùng chung | Tự động toàn bộ; confirmation 3 bug; regression thủ công R1 hạn mức và thanh toán | 1 bug trung bình |
| rc3 | S2-N9 | Sửa 1 bug hiển thị phí trên màn xác nhận đơn | Tự động toàn bộ; confirmation; smoke thủ công | Đạt; baseline cho go/no-go |

### Release checklist (trích)

| Giai đoạn | Mục | Người chịu trách nhiệm | Trạng thái |
|---|---|---|---|
| Trước | RC đã baseline, số build khớp với build sẽ triển khai (mục 5.4) | DevOps | Xong |
| Trước | Exit criteria đối chiếu, rủi ro còn lại có người chấp nhận (mục 5.1.3) | Senior QA, PO | Xong |
| Trước | Rollback đã chạy thử trên staging, kể cả migration cột hạn mức | DevOps, QA | Xong: 12 phút |
| Trước | Feature flag `bnpl_enabled` test cả bật, tắt, chuyển khi có đơn dở | QA | Xong |
| Trước | Tài khoản test production đã đánh dấu loại khỏi báo cáo, đối soát | Vận hành | Xong |
| Trước | Đối tác tài chính biết lịch triển khai, có đầu mối trực | PM | Xong |
| Trong | Triển khai backend, chạy migration, kiểm log migration | DevOps | |
| Trong | Bật flag cho 10% người dùng | PO | |
| Sau 15 phút | Smoke production: chỉ đọc (xem hạn mức, xem điều kiện); ghi bằng tài khoản test (đơn trả sau 1.000 đồng, hủy, kiểm hạn mức hoàn lại) | QA trực | |
| Sau 15 phút | Tín hiệu: 5xx, tỉ lệ thanh toán trả sau thành công, cảnh báo trừ hạn mức hai lần | DevOps, QA | |
| Sau 24 giờ | So chỉ số nhóm 10% với nhóm còn lại; quyết định mở rộng | PO, Senior QA | |
| Sau release | Báo cáo hoàn tất, bài học, xóa flag sau khi mở 100% ổn định (mục 5.3) | Senior QA | |

### Nhật ký hotfix 4.12.1

| Thời điểm | Sự kiện | Ghi chú |
|---|---|---|
| N+1, 10:05 | Chăm sóc khách hàng báo 6 khách hủy đơn nhưng hạn mức chưa hoàn | |
| 10:20 | QA tái hiện trên production bằng tài khoản test: hủy đơn khi đối tác chưa xác nhận xong, xác nhận về sau lệnh hủy, thì hạn mức không hoàn | Severity cao: sai tiền, không có cách làm tạm cho khách. Cùng vùng với B-301 đã sửa trước release ([exploratory-testing Bài 01](../exploratory-testing/01-charter-va-sbtm.md#ví-dụ-thực-tế)) |
| 10:30 | Cuộc gọi sự cố. Senior QA đề xuất thu hẹp rollout về 0% trong lúc sửa | PO đồng ý; flag tắt cho người dùng mới lúc 10:34 |
| 11:40 | Developer có bản sửa trên nhánh hotfix tạo từ tag `4.12.0` | QA kiểm danh sách commit: chỉ 2 file |
| 11:45–12:40 | Confirmation (bản cũ lỗi, bản sửa hết lỗi; hủy trước, trong và sau lúc xác nhận về, dùng mock có độ trễ); regression hẹp: đặt, hủy, hoàn hàng, trả nợ; smoke tự động thanh toán | Đạt |
| 12:40 | Script hoàn hạn mức cho 140 khách bị ảnh hưởng: test trên bản sao dữ liệu staging, đối soát trước và sau bằng truy vấn | Đạt: 140/140 |
| 13:10 | Triển khai 4.12.1, smoke production, chạy script dữ liệu | Đạt |
| 13:30 | Bật lại flag 10%; theo dõi 24 giờ | Không tái diễn |
| N+2 | Gộp sửa về nhánh chính; thêm 3 case hủy quanh lúc xác nhận về (mock có độ trễ) vào R1. RCA: bug đã được báo nhưng bản sửa bỏ sót một trường hợp. B-301 (phiên CH-02, S2-N3) được sửa và xác minh cho đơn hủy sau khi đối tác đã xác nhận; bản sửa bỏ sót trường hợp xác nhận về sau lệnh hủy. Confirmation chỉ chạy lại đúng 3 bước tái hiện cũ; mock không chỉnh được độ trễ xác nhận và yêu cầu cấu hình sau debrief chưa xong trước release, nên trường hợp này không được thử | Hành động: confirmation cho bug sai tiền phải kèm biến thể quanh điều kiện gây lỗi; yêu cầu môi trường từ debrief có hạn và người phụ trách |

## Lỗi hay gặp / hiểu nhầm

- **Nhận thay đổi sau code freeze mà không tạo RC mới.** Kết quả test không còn áp dụng cho build phát hành (baseline, mục 5.4).
- **Chạy lại toàn bộ regression cho mọi RC, hoặc không chạy lại gì.** Phạm vi theo impact analysis và mức rủi ro của thay đổi (mục 2.2.3, 2.3).
- **Smoke production bằng giao dịch thật, tài khoản cá nhân.** Dữ liệu rác đi vào kho, kế toán, đối tác.
- **Có kế hoạch rollback trên giấy nhưng chưa chạy thử.** Migration không tương thích ngược lộ ra đúng lúc cần quay lại.
- **Điều kiện rollback không có số.** Tranh luận lúc nửa đêm thay vì hành động.
- **Hotfix tạo từ nhánh chính.** Mang theo code chưa test lên production.
- **Quên dữ liệu đã hỏng.** Sửa code không tự sửa bản ghi đã sai.
- **Không gộp hotfix về nhánh chính.** Lỗi quay lại ở release sau.
- **Để release toggle sống mãi.** Mỗi flag làm tăng số trạng thái phải test (Hodgson: toggle là inventory có chi phí).

## Câu hỏi tự kiểm

1. Một ngày sau code freeze, PO xin đưa thêm một thay đổi "nhỏ" vào release vì đối tác yêu cầu. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Không từ chối ngay, cũng không nhận ngay. Chạy quy trình ngoại lệ:
- **PO**: không đưa vào thì hậu quả gì, chờ bản sau được không?
- **Developer**: impact analysis, thay đổi chạm vào đâu (mục 2.2.3)?
- **QA**: test lại gì, bao lâu, có cần RC mới không?
- **Người có thẩm quyền**: chấp nhận rủi ro bằng tên.

Nếu nhận: tạo RC mới, không sửa đè RC đã baseline (mục 5.4); chạy confirmation và regression theo phạm vi ảnh hưởng.

Nếu đối tác chỉ cần trước một ngày cụ thể: đề xuất phương án khác như flag, hoặc bản phát hành nhỏ ngay sau. Ghi ngoại lệ vào báo cáo hoàn tất.

Đánh đổi: cứng nhắc làm mất quan hệ đối tác; dễ dãi làm kết quả test mất giá trị.

</details>

2. RC3 chỉ khác RC2 ở một bản sửa trong thư viện tính phí dùng chung. PM muốn chỉ chạy smoke để kịp go/no-go chiều nay. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Thư viện dùng chung là thành phần rủi ro cao: mọi luồng tính phí đều đi qua nó. Smoke không đủ.

Đề xuất tối thiểu:
- Regression tự động toàn bộ (nếu có trong CI, thường xong trong một hai giờ).
- Confirmation bản sửa.
- Regression thủ công tầng R1 của các luồng có phí: đặt đơn trả sau, hoàn, trả nợ.
- Ước lượng thời gian cụ thể cho PM.

Nếu vẫn không kịp: hai lựa chọn. (a) Lùi go/no-go vài giờ. (b) Go có điều kiện với rollout hẹp, theo dõi chỉ số phí, người có thẩm quyền chấp nhận rủi ro bằng tên. Hết thời gian chỉ là exit criteria hợp lệ khi rủi ro đã được chấp nhận (mục 5.1.3).

</details>

3. Bạn cần smoke luồng thanh toán trên production sau triển khai, nhưng mọi thanh toán đều là tiền thật. Bạn thiết kế smoke thế nào?

<details><summary>Đáp án gợi ý</summary>

Chia ba lớp:
- **Chỉ đọc**: trang thanh toán tải được, phương thức hiển thị đúng, phí tính đúng trên giỏ mẫu.
- **Tín hiệu**: tỉ lệ thanh toán thành công của người dùng thật trong 15–30 phút đầu so với trước triển khai; lỗi 5xx; log lỗi mới.
- **Ghi có kiểm soát**: nếu cần, dùng tài khoản test đã thỏa thuận, giao dịch giá trị nhỏ, quy trình hoàn đã có người duyệt, kế toán và đối soát biết trước để loại khỏi số liệu.

Không dùng tài khoản cá nhân, không tạo đơn đi vào kho thật.

Đánh đổi: lớp tín hiệu cần đủ lưu lượng để có ý nghĩa. Vào giờ thấp điểm, có thể cần lớp ghi có kiểm soát để chắc chắn.

</details>

4. Release có migration đổi kiểu dữ liệu một cột quan trọng. Tech lead nói "rollback thì deploy lại bản cũ là xong". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Hỏi: bản cũ có đọc được dữ liệu sau migration không? Dữ liệu ghi theo kiểu mới trong thời gian chạy bản mới thì sao? Nếu migration không tương thích ngược, triển khai lại bản cũ không phải rollback.

Đề xuất:
- Chạy thử rollback trên staging như một test case: triển khai bản mới, tạo dữ liệu, quay về bản cũ, kiểm đọc và ghi.
- Nếu không tương thích: tách migration thành bước tương thích ngược (thêm cột mới, ghi cả hai) và bước dọn ở release sau. Hoặc chuẩn bị script đảo đã test.
- Ghi rủi ro vào register, đưa thời gian rollback thực đo vào checklist.

Đánh đổi: tách migration tốn thêm một release. Bù lại có đường lui thật.

</details>

5. Sự cố production: khách bị trừ tiền nhưng đơn không tạo. Developer có bản sửa và muốn triển khai trong 20 phút. Bạn làm gì trong 20 phút đó?

<details><summary>Đáp án gợi ý</summary>

**Trước hết**: hỏi có giảm thiệt hại ngay được không (tắt tính năng, thu hẹp rollout, chuyển phương thức thanh toán). Nếu được, áp lực thời gian giảm và hotfix được test kỹ hơn.

**Trong thời gian có**:
- Kiểm nhánh hotfix tạo từ bản đang chạy, danh sách commit đúng phạm vi.
- Confirmation: tái hiện trên bản cũ, hết lỗi trên bản sửa (mục 2.2.3). Thiếu thời gian thì tối thiểu chạy lại các bước tái hiện failure.
- Regression hẹp các luồng gọi cùng hàm.
- Smoke tự động thanh toán.
- Thống nhất điều kiện rollback của chính hotfix.

**Song song, nhờ người khác**: xác định khách bị ảnh hưởng và cách hoàn tiền. Đây là một phần của hotfix.

Nếu 20 phút không đủ cho confirmation: nói rõ với người quyết định. Hotfix gây lỗi thứ hai lúc sự cố còn tệ hơn chậm 30 phút.

</details>

6. Ba tháng sau, lỗi đã hotfix ở 4.12.1 xuất hiện lại ở 4.14.0. Phân tích nguyên nhân có thể và đề xuất thay đổi quy trình.

<details><summary>Đáp án gợi ý</summary>

**Nguyên nhân có thể**:
- Bản sửa không được gộp về nhánh chính.
- Đã gộp nhưng bị ghi đè khi giải quyết conflict.
- Không có test tự động cho lỗi, nên regression không bắt được.
- Có test nhưng nằm ở tầng không chạy trong release đó.

**Đề xuất**:
- Checklist hotfix có mục bắt buộc "gộp về nhánh chính" kèm link commit và người xác nhận.
- Mỗi hotfix thêm ít nhất một test tự động vào regression chạy mọi build. Defect đã lọt ra production thuộc tầng R1.
- Báo cáo hoàn tất của mỗi release liệt kê hotfix từ release trước và trạng thái gộp.

Truy vết defect với test case (mục 1.4.4) giúp trả lời ngay "lỗi này đã có test chưa".

</details>

7. (Ôn khái niệm) Theo syllabus, phạm vi maintenance testing phụ thuộc gì, và maintenance testing gồm hai phần kiểm nào?

<details><summary>Đáp án gợi ý</summary>

Phạm vi phụ thuộc (mục 2.3):
- Mức rủi ro của thay đổi.
- Kích thước hệ thống hiện có.
- Kích thước thay đổi.

Hai phần kiểm:
- Đánh giá thay đổi đã được cài thành công.
- Kiểm regression ở phần hệ thống không đổi, thường là phần lớn hệ thống.

Maintenance có thể là phát hành theo kế hoạch hoặc ngoài kế hoạch (hot fix).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.4, 2.2.1, 2.2.3, 2.3, 5.1.3, 5.3, 5.4: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Google, *The Site Reliability Workbook*, chương "Canarying Releases": https://sre.google/workbook/canarying-releases/
- Pete Hodgson, *Feature Toggles (aka Feature Flags)*, martinfowler.com: https://martinfowler.com/articles/feature-toggles.html
