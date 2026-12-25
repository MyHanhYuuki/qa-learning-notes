# Bài 01: Charter và session-based test management

Bài này trình bày cách tổ chức exploratory testing để quản lý và báo cáo được: viết charter, đặt timebox, ghi session sheet, debrief, đọc metric phiên, và phối hợp exploratory với test có kịch bản trong cùng một release.

- **Cấp độ**: Nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

Định nghĩa exploratory testing theo syllabus, mẫu charter cơ bản và một session sheet rút gọn đã có ở [test-design-techniques Bài 06](../test-design-techniques/06-ky-thuat-dua-tren-kinh-nghiem.md). Bài này đi vào phần quản lý: một senior điều phối nhiều phiên, nhiều người, trong nhiều ngày thế nào.

## Khái niệm chính

### Theo syllabus

ISTQB CTFL v4.0, mục 4.4.2:

| Điểm | Nội dung |
|---|---|
| Exploratory testing | Test được thiết kế, chạy và đánh giá đồng thời trong khi tester học về test object; dùng để học thêm, khám phá sâu hơn bằng test tập trung, và tạo test cho vùng chưa được test |
| Session-based | Một cách cấu trúc exploratory: làm trong time box xác định; tester dùng test charter chứa test objective để định hướng |
| Debriefing | Thường diễn ra sau phiên: trao đổi giữa tester và các bên quan tâm tới kết quả phiên |
| Coverage | Test objective có thể xem là test condition mức cao; coverage item được xác định và chạy trong phiên |
| Ghi chép | Tester có thể dùng test session sheet ghi các bước đã làm và phát hiện |
| Hữu ích khi | Đặc tả ít hoặc không đủ; áp lực thời gian lớn; bổ sung cho kỹ thuật hình thức |
| Hiệu quả hơn khi | Tester có kinh nghiệm, hiểu nghiệp vụ, có kỹ năng phân tích, tò mò, sáng tạo |

Test charter là work product của thiết kế test (mục 1.4.3) và là một trong những work product review được bằng static testing (mục 3.1.1).

### Session-based test management (SBTM)

SBTM được Jonathan Bach mô tả trong bài báo năm 2000, dựa trên cách làm của anh và James Bach với một đội exploratory. Các điểm chính của bài báo:

| Điểm | Nội dung trong bài báo |
|---|---|
| Đơn vị công việc | Phiên (session), không phải test case hay bug report |
| Phiên là gì | Một khối công sức test không bị gián đoạn, có charter và review được. "Không gián đoạn": không email, họp, chat, điện thoại. "Review được": có session sheet để người thứ ba (ví dụ test manager) xem |
| Thời lượng | Khoảng 90 phút; gần 45 phút là phiên ngắn, gần 2 giờ là phiên dài; không bấm giờ quá chặt |
| Năng suất kỳ vọng | Không quá 3 phiên mỗi tester mỗi ngày, vì còn họp, email và việc ngoài phiên |
| Session sheet | Charter (mục tiêu và vùng test), tester, thời điểm bắt đầu, phân bổ công việc, data file, test notes, issues, bugs |
| Bugs và issues | Bug là mối lo về chất lượng sản phẩm; issue là câu hỏi hay vấn đề về quy trình test hoặc dự án |
| Debrief | Mỗi phiên đều được debrief; với tester mới thì càng sớm càng tốt. Mục tiêu: hiểu và chấp nhận báo cáo phiên, đồng thời phản hồi và kèm cặp tester |
| Hopper | Session sheet "ToDo" chỉ có charter; tester xong phiên thì chọn sheet tiếp theo. Danh sách này gọi là hopper, cũng dùng để hỏi bên yêu cầu muốn ưu tiên việc mới so với các phiên đang chờ thế nào |

### Metric phiên

Cũng theo bài báo của Bach:

| Metric | Định nghĩa |
|---|---|
| TBS | Tỉ lệ thời gian trong phiên cho ba nhóm việc: **T**est design and execution (dò sản phẩm, tìm vấn đề), **B**ug investigation and reporting (khi gặp hành vi nghi là lỗi), **S**ession setup (mọi việc khác giúp hai việc trên diễn ra: cấu hình, tìm tài liệu, đọc hướng dẫn, viết session sheet) |
| Charter vs opportunity | Tỉ lệ thời gian theo charter so với "opportunity": test ngoài charter. Được khuyến khích rời charter nếu gặp vấn đề quan trọng |
| Thời gian ngoài phiên | Ước tính từ số phiên tối đa theo lý thuyết (bài báo giả định 5,333 phiên chuẩn mỗi ngày nếu chỉ làm phiên) trừ số phiên thực tế |
| Phân tích theo vùng, người, ngày | Tổng hợp metric theo từ khóa vùng, theo tester, theo ngày |

Bài báo nêu cách đọc: nếu tester báo 50% test, 50% điều tra bug thì nghĩa là đáng lẽ đã test được gấp đôi nếu sản phẩm không nhiều lỗi làm gián đoạn. Bài báo cũng cảnh báo metric có thể bị bóp méo bởi test manager thiên lệch, tester khéo nói, hoặc nhầm lẫn về cách báo cáo.

### Chu trình phiên

```mermaid
flowchart LR
    A["Rủi ro, thay đổi, câu hỏi mở"] --> B["Hopper: danh sách charter chờ, có ưu tiên"]
    B --> C["Phiên: timebox, một charter"]
    C --> D["Session sheet: notes, bugs, issues, TBS"]
    D --> E["Debrief"]
    E -- "Charter mới, charter sửa, vùng chưa phủ" --> B
    E --> F["Metric và báo cáo coverage"]
```

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus hay bài báo của Bach thì ghi nguồn.

### 1. Charter quá rộng, quá hẹp, và vừa

**Tình huống minh họa.** Ba charter cho cùng release:
- A: "Test tính năng trả sau."
- B: "Kiểm nút Xác nhận ở màn hình trả sau chuyển sang màu xám khi chưa tích điều khoản."
- C: "Khám phá luồng hủy và hoàn đơn trả sau ở các thời điểm khác nhau (trước khi đối tác xác nhận, ngay sau, sau khi giao) với tài khoản có hạn mức gần cạn, để phát hiện lỗi hạn mức không hoàn hoặc hoàn sai."

A quá rộng: một phiên 90 phút không thể phủ, debrief không biết đã làm được gì. B quá hẹp: đó là một test case, không cần phiên. C vừa: có mục tiêu, nguồn lực, dữ liệu, loại thông tin cần tìm, và vừa một hai phiên.

Dấu hiệu charter có cỡ phù hợp (nhận định):

| Dấu hiệu | Ý nghĩa |
|---|---|
| Đọc xong biết bắt đầu từ đâu | Có điểm vào và vùng cụ thể |
| Nêu loại vấn đề cần tìm | Định hướng tester tới rủi ro, không chỉ tới chức năng |
| Hai người cùng đọc sẽ làm khác nhau nhưng cùng hướng | Còn chỗ cho khám phá |
| Debrief trả lời được "charter đã xong chưa" | Có thể kiểm soát |

Bài báo của Bach nêu hai hướng xử lý: tester không tiến được thì hủy phiên và làm phiên khác; charter lớn hơn một phiên thì thu hẹp charter ở debrief hoặc tạo thêm phiên cùng charter.

### 2. Lấy charter từ đâu

Charter tốt đến từ thông tin, không đến từ cảm hứng:

| Nguồn | Ví dụ charter |
|---|---|
| Rủi ro cao trong risk register | Khám phá thanh toán lặp khi mạng chập chờn |
| Thay đổi trong release (impact analysis) | Khám phá các màn hình dùng thư viện tính phí vừa nâng cấp |
| Bug vừa sửa | Khám phá quanh các bản sửa của sprint (bài báo của Bach dùng từ khóa vùng "strategy \| bug regression" cho loại phiên này) |
| Câu hỏi mở từ phiên trước | Phiên trước ghi "chưa rõ giá trong giỏ khóa lúc nào" |
| Heuristic | SFDIPOT, CRUD, "theo dấu tiền" ([test-design-techniques Bài 06](../test-design-techniques/06-ky-thuat-dua-tren-kinh-nghiem.md)) |
| Dữ liệu production | Thiết bị, trình duyệt, luồng hay dùng nhất; lỗi hay được báo |

Charter được ưu tiên theo rủi ro và đưa vào hopper. Khi có yêu cầu đột xuất, chỉ vào hopper và hỏi bên yêu cầu muốn nó đứng trước phiên nào, đúng cách bài báo mô tả.

### 3. Debrief là phần dễ bị cắt nhất và không được cắt

**Tình huống minh họa.** Đội 4 tester, trưởng nhóm bận họp release nên bỏ debrief một tuần. Session sheet ngày càng ngắn: "đã test luồng hủy, không có gì". Cuối tuần, trưởng nhóm không trả lời được câu hỏi của PO: "luồng hủy với đơn có voucher đã được khám phá chưa?"

Bài báo của Bach nói khi thử bỏ debrief, session sheet kém đi và metric mất ý nghĩa; nếu trưởng nhóm quá tải thì giao cho tester senior debrief cho tester junior, miễn sao buổi debrief vẫn diễn ra. Debrief theo khung PROOF trong bài báo:

| Chữ | Câu hỏi |
|---|---|
| Past | Đã xảy ra gì trong phiên? |
| Results | Đạt được gì? |
| Obstacles | Điều gì cản trở việc test? |
| Outlook | Còn gì phải làm? |
| Feelings | Tester cảm thấy thế nào về tất cả những điều này? |

Debrief 10–15 phút mỗi phiên là đủ khi đã quen (nhận định). Kết quả của debrief là quyết định: charter xong hay chưa, cần charter mới nào, bug nào cần ưu tiên, issue nào cần đưa lên.

### 4. Đọc metric để hành động, không để chấm điểm

**Tình huống minh họa.** Quản lý thấy tester X có 30% thời gian "bug investigation" trong khi người khác 10%, và hỏi vì sao X chậm.

TBS đo đặc điểm của sản phẩm và môi trường nhiều hơn đo người (nhận định, nhất quán với cách đọc trong bài báo của Bach). X có thể đang làm vùng nhiều lỗi nhất. Cách đọc hữu ích:

| Quan sát | Có thể là | Hành động |
|---|---|---|
| B cao ở một vùng | Vùng đó nhiều lỗi | Báo PO, cân nhắc thêm test ở level thấp hơn, kiểm tra build có đạt entry criteria không |
| S cao kéo dài | Môi trường, dữ liệu, công cụ kém | Đầu tư dữ liệu test, môi trường; đưa vào risk register |
| Opportunity cao | Charter không đúng thực tế, hoặc tester gặp vùng lỗi ngoài dự kiến | Sửa charter theo việc đã làm, như bài báo đề xuất |
| Số phiên mỗi ngày thấp | Họp, hỗ trợ, gián đoạn nhiều | Bảo vệ khung giờ phiên |

Metric phiên không dùng để xếp hạng tester. Khi bị dùng như vậy, session sheet sẽ được viết để đẹp số, đúng loại bóp méo bài báo cảnh báo.

### 5. Phối hợp exploratory và test có kịch bản

Syllabus nói exploratory bổ sung cho kỹ thuật hình thức và có thể dùng kỹ thuật khác ngay trong phiên (mục 4.4.2). Cách chia trong thực tế (nhận định):

| Loại việc | Hợp với |
|---|---|
| Quy tắc rõ, cần chứng minh coverage, chạy lại nhiều lần (phí, hạn mức, phân quyền) | Test có kịch bản, ưu tiên tự động |
| Vùng mới, đặc tả mỏng, tương tác phức tạp, trải nghiệm người dùng | Exploratory có charter |
| Regression sau khi sửa bug | Kịch bản cho chính bug, cộng phiên exploratory quanh vùng sửa |
| Phát hiện từ phiên exploratory cần canh lâu dài | Chuyển thành test case hoặc test tự động |

Hai chiều đều có: phiên exploratory sinh ra test case mới cho bộ regression; bộ test có kịch bản gợi ý vùng chưa phủ để làm charter.

### 6. Báo cáo coverage khi không có test case

PO hỏi "đã test đủ chưa" và quen nhìn "đã chạy 180/200 case". Với exploratory, báo cáo bằng ma trận vùng × rủi ro: mỗi ô ghi số phiên, mức độ khám phá, bug chính. Bài báo của Bach gắn mỗi phiên với từ khóa vùng để tổng hợp coverage theo vùng; cách này dùng được với bảng tính đơn giản.

## Ví dụ thực tế

Bối cảnh giả định: release "Mua trước trả sau" của app "Chợ Nhanh" (xem [test-management Bài 02](../test-management/02-lap-ke-hoach-va-wbs.md#ví-dụ-thực-tế)). Kế hoạch dành 3 ngày cho exploratory (S2-N3 đến S2-N5) với 2 tester, mỗi người 2–3 phiên mỗi ngày (12–18 phiên), phù hợp con số "không quá 3 phiên mỗi ngày" trong bài báo của Bach.

### Hopper (đầu ngày 1)

| ID | Charter | Rủi ro | Ưu tiên | Số phiên dự kiến |
|---|---|---|---|---|
| CH-01 | Khám phá thanh toán trả sau khi mạng chập chờn, bấm lại, hai tab, để phát hiện trừ hạn mức hai lần | PR2 | 1 | 2 |
| CH-02 | Khám phá hủy và hoàn đơn trả sau ở các thời điểm khác nhau với hạn mức gần cạn, để phát hiện hạn mức không hoàn hoặc hoàn sai | PR1, PR2 | 1 | 2 |
| CH-03 | Khám phá xử lý phản hồi từ đối tác (chậm, từ chối, mã lỗi lạ) bằng mock, để phát hiện app báo duyệt khi đối tác từ chối | PR3 | 1 | 1 |
| CH-04 | Khám phá màn hình trả sau trên iOS cũ và màn hình nhỏ, để phát hiện lỗi hiển thị số tiền và điều khoản | UX | 2 | 1 |
| CH-05 | Khám phá nhắc hạn và trả nợ quanh nửa đêm và cuối tháng, để phát hiện sai ngày, sai giờ | PR4 | 2 | 1 |
| CH-06 | Khám phá quanh các bản sửa của sprint 2 | Regression | 2 | 1 |

### Session sheet mẫu

| Mục | Nội dung |
|---|---|
| Charter | CH-02: khám phá hủy và hoàn đơn trả sau ở các thời điểm khác nhau với hạn mức gần cạn, để phát hiện hạn mức không hoàn hoặc hoàn sai |
| Vùng | Trả sau / Hủy đơn; Trả sau / Hạn mức; Android 14 |
| Tester, bắt đầu | T, ngày 1, 9:10 |
| Thời lượng | Bình thường (khoảng 90 phút) |
| TBS | Test 55%, Bug 35%, Setup 10% |
| Charter vs opportunity | 85/15 |
| Dữ liệu | 3 tài khoản test: hạn mức còn 50.000, 300.000, đúng bằng giá trị đơn |
| Test notes | Hủy khi đối tác chưa phản hồi (mock tắt phản hồi), ngay sau xác nhận (dưới 5 phút), sau 1 giờ, sau khi giao. Hủy một phần đơn 3 sản phẩm. Hủy khi hạn mức đúng bằng giá trị đơn. Ngoài charter: thử đặt lại ngay sau khi hủy |
| Bugs | B-301: hủy trong 5 phút đầu sau khi đối tác xác nhận thì hạn mức không hoàn (tái hiện 3/3). B-302: hủy một phần thì màn hình hạn mức cập nhật sau khoảng 2 phút, trong thời gian đó cho đặt đơn vượt hạn mức |
| Issues | I-1: đặc tả không nói hạn mức hoàn ngay hay sau khi đối tác xác nhận hủy. I-2: tài khoản test thứ ba bị khóa giữa phiên, mất 8 phút xin mở |
| Vùng chưa đi qua | Hủy do người bán; hủy khi đơn có voucher; hủy đúng lúc xác nhận của đối tác đang về (mock chưa chỉnh được độ trễ) |

TBS của phiên trên dưới dạng biểu đồ. Phần Bug lớn cho thấy vùng hủy, hoàn nhiều lỗi, không phải tester chậm:

```mermaid
pie showData
    title TBS phiên CH-02 (%)
    "Test" : 55
    "Bug" : 35
    "Setup" : 10
```

*Hình tự vẽ từ số liệu trong bài.*

### Ghi chép debrief (PROOF)

| Chữ | Ghi chép |
|---|---|
| Past | Đi qua 4 thời điểm hủy và hủy một phần; một nhánh ngoài charter về đặt lại sau khi hủy |
| Results | 2 bug, trong đó B-301 mức cao, sai tiền |
| Obstacles | Tài khoản test bị khóa; mock đối tác không cấu hình được độ trễ xác nhận |
| Outlook | Charter chưa xong. Tạo CH-02b: hủy do người bán, hủy đơn có voucher, hủy đúng lúc xác nhận đang về (chờ mock có độ trễ). Tạo CH-07 (ưu tiên 1): đặt đơn mới trong lúc hạn mức đang cập nhật, nhánh opportunity cho thấy rủi ro |
| Feelings | Tester lo B-302 có thể bị khai thác có chủ đích; đưa ý này vào báo cáo cho PO và tech lead |

Quyết định sau debrief: B-301 vào triage ngay; I-1 gửi PO; xin DevOps cấu hình mock để chỉnh độ trễ.

Diễn biến sau đó (nối với [test-management Bài 07](../test-management/07-kiem-thu-release-va-hotfix.md#nhật-ký-hotfix-4121)): B-301 được sửa và xác minh ở S2-N5 cho đơn hủy sau khi đối tác đã xác nhận. Confirmation chỉ chạy lại 3 bước tái hiện; mock có độ trễ chưa xong trước release nên phần "hủy đúng lúc xác nhận đang về" của CH-02b không được làm. Trường hợp đó lọt lên production và thành hotfix 4.12.1. Bài học cho debrief: một ô "vùng chưa đi qua" có rủi ro cao cần người phụ trách và hạn, nếu không nó sẽ âm thầm rơi khỏi kế hoạch.

### Metric sau 3 ngày

| Chỉ số | Giá trị | Đọc |
|---|---|---|
| Phiên hoàn tất | 13 (kế hoạch 12–18) | Trong khoảng; ngày 2 mất nửa ngày vì staging lỗi |
| TBS trung bình | Test 58%, Bug 27%, Setup 15% | Bug cao ở vùng hủy, hoàn: vùng nhiều lỗi |
| Opportunity trung bình | 12% | Hai phiên trên 30% do phát hiện vùng cập nhật hạn mức chậm, đã tạo charter riêng |
| Bug | 11 (3 cao, 5 trung bình, 3 thấp) | 3 bug cao đều ở hạn mức |
| Issue | 6 | 4 là câu hỏi đặc tả, 2 là môi trường |

### Ma trận coverage cho báo cáo

| Vùng \ Rủi ro | PR1 tính phí | PR2 trừ hạn mức | PR3 phản hồi đối tác | PR4 nhắc hạn |
|---|---|---|---|---|
| Đặt đơn | Kịch bản + 1 phiên | 2 phiên, 1 bug cao | 1 phiên trên mock | |
| Hủy, hoàn | 1 phiên | 3 phiên, 2 bug cao | | |
| Trả nợ | Kịch bản | 1 phiên | | 1 phiên, 1 bug trung bình |
| Nhắc hạn | | | | Kịch bản + 1 phiên |

Ô trống được ghi rõ trong báo cáo là chưa khám phá, kèm lý do và mức rủi ro, để người quyết định biết.

## Lỗi hay gặp

- **Charter là tên tính năng.** "Test trả sau" không định hướng được phiên và không debrief được.
- **Charter là một test case.** Không cần phiên 90 phút để kiểm một trạng thái nút.
- **Bỏ debrief khi bận.** Session sheet kém đi, metric mất nghĩa (bài báo của Bach).
- **Đòi 4–5 phiên mỗi người mỗi ngày.** Bài báo kỳ vọng không quá 3 vì còn việc ngoài phiên.
- **Phạt opportunity.** Rời charter khi gặp vấn đề quan trọng là được khuyến khích; sửa charter theo việc đã làm.
- **Dùng TBS để xếp hạng tester.** Metric đo sản phẩm và môi trường nhiều hơn đo người; dùng để chấm người sẽ làm số liệu bị bóp méo.
- **Không chuyển phát hiện thành test lâu dài.** Bug quan trọng từ phiên exploratory nên có test case hoặc test tự động canh lại.
- **Báo cáo "đã exploratory 3 ngày" mà không có bản đồ vùng.** Người quyết định không biết vùng nào chưa được khám phá.

## Câu hỏi tự kiểm

1. Quản lý yêu cầu "dành 2 ngày exploratory trước release" cho đội 3 tester. Bạn lên kế hoạch thế nào?

<details><summary>Đáp án gợi ý</summary>

**Năng lực**: 3 người × 2 ngày × 2–3 phiên = 12–18 phiên. Bài báo của Bach kỳ vọng không quá 3 phiên mỗi người mỗi ngày.

**Lập hopper** từ risk register, thay đổi của release, bug vừa sửa, câu hỏi mở. Ưu tiên theo rủi ro. Ước số phiên cho từng charter. Nếu tổng vượt năng lực, cho PO thấy charter nào sẽ không làm.

**Lịch**:
- Debrief 10–15 phút sau mỗi phiên, hoặc gộp cuối buổi với người đã quen.
- Cuối ngày 1 cập nhật hopper.
- Cuối ngày 2 báo cáo bằng ma trận vùng × rủi ro, kèm ô chưa khám phá.

Đánh đổi: debrief tốn khoảng 15% thời gian. Không có debrief thì 2 ngày đó không báo cáo được ra kết quả.

</details>

2. Một tester viết charter: "Test chức năng giỏ hàng." Bạn góp ý thế nào?

<details><summary>Đáp án gợi ý</summary>

Charter quá rộng. Không biết bắt đầu từ đâu, tìm loại vấn đề gì, và debrief không biết đã xong chưa.

Hỏi tester: rủi ro nào của giỏ hàng làm bạn lo nhất? Ví dụ đồng bộ nhiều thiết bị, giá đổi khi đang trong giỏ, số lượng biên.

Viết lại theo mẫu phổ biến "khám phá *mục tiêu* với *nguồn lực, dữ liệu* để phát hiện *loại thông tin*" (xem [test-design-techniques Bài 06](../test-design-techniques/06-ky-thuat-dua-tren-kinh-nghiem.md)). Ví dụ: "Khám phá giỏ hàng trên hai thiết bị cùng tài khoản khi giá sản phẩm thay đổi, để phát hiện lỗi tổng tiền và lỗi đồng bộ."

Có thể tách thành 2–3 charter cho hopper. Góp ý theo charter cụ thể và lý do, không nhận xét chung về người viết (review work product, mục 3.1.1).

</details>

3. Sau một tuần, metric cho thấy setup trung bình 35% thời gian phiên. Phân tích nguyên nhân và hành động.

<details><summary>Đáp án gợi ý</summary>

Setup gồm cấu hình, tìm tài liệu, đọc hướng dẫn, viết session sheet (theo bài báo của Bach). 35% thường là tín hiệu về môi trường và dữ liệu, không phải về người.

**Đọc chi tiết**: setup cao ở vùng nào, người nào, ngày nào? Session sheet ghi issue gì? Ví dụ tài khoản test bị khóa, phải tạo đơn tay để có trạng thái cần thiết, môi trường chập chờn.

**Hành động**:
- Script tạo dữ liệu test ở các trạng thái hay dùng.
- Bộ tài khoản test ổn định.
- Smoke môi trường đầu ngày.
- Đưa thời gian mất vào risk register và báo cáo.

Đánh đổi: đầu tư script tốn vài ngày của developer hoặc tester automation, nhưng trả lại thời gian test cho mọi phiên sau.

</details>

4. Quản lý muốn dùng tỉ lệ "test design and execution" để đánh giá năng suất từng tester. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Giải thích TBS đo phân bổ thời gian trong phiên. Tỉ lệ đó phụ thuộc nhiều vào vùng được giao và chất lượng môi trường: người làm vùng nhiều lỗi sẽ có tỉ lệ bug investigation cao. Bài báo của Bach đọc "50% test, 50% bug" là sản phẩm nhiều lỗi làm gián đoạn test, không phải tester kém.

Nếu dùng để xếp hạng, tester sẽ báo cáo cho đẹp số. Bài báo cảnh báo metric phiên dễ bị bóp méo.

Đề xuất: dùng metric để quyết định về sản phẩm và môi trường (vùng nào nhiều lỗi, môi trường nào cản trở). Đánh giá người qua chất lượng session sheet, bug report và debrief, do người debrief quan sát.

</details>

5. Trong phiên theo charter "thanh toán lặp", tester dành 60% thời gian cho một vấn đề lạ ở màn hình hạn mức. Bạn xử lý thế nào ở debrief?

<details><summary>Đáp án gợi ý</summary>

Không phạt. Rời charter khi gặp vấn đề quan trọng là được khuyến khích. Bài báo của Bach đề xuất: khi phần lớn phiên là opportunity, sửa charter của phiên cho khớp việc đã làm, và dùng lại charter gốc cho một phiên mới.

Ở debrief:
- Đánh giá vấn đề lạ: rủi ro cao không? Cần charter riêng không?
- Charter "thanh toán lặp" quay lại hopper với ưu tiên phù hợp.

Nếu một tester thường xuyên không bám charter dù không có phát hiện đáng kể, đó là việc kèm cặp trong debrief (bài báo nêu đúng ý này). Đánh đổi: linh hoạt giúp tìm lỗi bất ngờ; quá linh hoạt làm mất kiểm soát coverage.

</details>

6. PO hỏi: "Exploratory 3 ngày vừa rồi phủ được bao nhiêu? Tôi quen nhìn số test case đã chạy." Bạn trình bày thế nào?

<details><summary>Đáp án gợi ý</summary>

Trình bày ma trận vùng × rủi ro: mỗi ô ghi số phiên, bug chính, mức độ khám phá. Ô trống ghi rõ là chưa khám phá, kèm lý do và rủi ro còn lại.

Bổ sung:
- Số phiên, bug theo mức độ, issue đặc tả đã gửi PO.
- Charter còn trong hopper chưa làm.

Test objective của charter có thể xem là test condition mức cao (mục 4.4.2), nên ma trận này là một dạng báo cáo coverage theo test condition. Không quy đổi phiên thành "số test case tương đương": con số đó tạo cảm giác chính xác giả.

</details>

7. Đội muốn bỏ hẳn test case viết sẵn, chuyển toàn bộ sang exploratory vì "nhanh hơn". Bạn cân nhắc gì?

<details><summary>Đáp án gợi ý</summary>

Exploratory hữu ích khi đặc tả mỏng, áp lực thời gian lớn, và để bổ sung kỹ thuật hình thức (mục 4.4.2). Không phải thay thế toàn bộ.

**Vẫn cần kịch bản, ưu tiên tự động**:
- Quy tắc cần chứng minh coverage: phí, hạn mức, phân quyền, quy định pháp lý.
- Regression chạy lặp lại mỗi build.
- Bằng chứng cho kiểm toán hoặc khách hàng.

Exploratory hiệu quả hơn khi tester có kinh nghiệm và hiểu nghiệp vụ (mục 4.4.2). Đội nhiều người mới sẽ cần charter chi tiết hơn và debrief kỹ hơn.

Đề xuất: chuyển phần test thủ công dạng "đi theo màn hình" sang exploratory có charter. Giữ và tự động hóa phần quy tắc. Đo bằng defect lọt ra production trong vài release trước khi mở rộng.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.3, 3.1.1, 4.4.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Jonathan Bach, *Session-Based Test Management*, đăng lần đầu trên tạp chí Software Testing and Quality Engineering, 11/2000. Trang giới thiệu: https://www.satisfice.com/download/session-based-test-management. Bản PDF đã đối chiếu (bản lưu trữ): https://web.archive.org/web/2015id_/http://www.satisfice.com/articles/sbtm.pdf
