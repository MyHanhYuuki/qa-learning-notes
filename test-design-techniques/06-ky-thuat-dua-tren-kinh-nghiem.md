# Bài 06: Kỹ thuật dựa trên kinh nghiệm

Bài này nói về các kỹ thuật dựa trên kinh nghiệm: error guessing, fault attack, checklist-based testing, exploratory testing có charter, và các heuristic giúp nghĩ ra test nhanh. Trọng tâm là làm cho kinh nghiệm thành thứ có cấu trúc, lặp lại được và báo cáo được.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### Vị trí của nhóm kỹ thuật này

ISTQB CTFL v4.0.1, mục 4.1: kỹ thuật dựa trên kinh nghiệm dùng kiến thức và kinh nghiệm của tester; hiệu quả phụ thuộc nhiều vào kỹ năng của tester; có thể phát hiện defect mà kỹ thuật black-box và white-box bỏ sót, nên là bổ sung cho hai nhóm kia, không thay thế.

### Error guessing và fault attack

Mục 4.4.1:

| Điểm | Nội dung |
|---|---|
| Định nghĩa | Dự đoán error, defect, failure sẽ xảy ra, dựa trên kiến thức của tester |
| Nguồn kiến thức | Ứng dụng đã hoạt động thế nào trước đây; loại error developer hay mắc và defect tương ứng; loại failure đã xảy ra ở ứng dụng tương tự |
| Nhóm lỗi điển hình | Input (input đúng không được nhận, tham số sai hoặc thiếu); output (sai định dạng, sai kết quả); logic (thiếu trường hợp, sai toán tử); tính toán (sai toán hạng, tính sai); interface (tham số không khớp, kiểu không tương thích); data (khởi tạo sai, sai kiểu) |
| Fault attack | Cách triển khai error guessing: lập hoặc thu thập danh sách error, defect, failure có thể xảy ra, rồi thiết kế test để lộ ra chúng. Danh sách xây từ kinh nghiệm, dữ liệu defect và failure, hoặc hiểu biết chung về vì sao phần mềm hỏng |

### Exploratory testing

Mục 4.4.2:

| Điểm | Nội dung |
|---|---|
| Định nghĩa | Test được thiết kế, chạy và đánh giá đồng thời trong khi tester học về test object |
| Session-based | Làm trong time box; dùng test charter chứa test objective để định hướng; sau phiên thường có debriefing với các bên quan tâm |
| Coverage | Test objective có thể xem là test condition mức cao; coverage item được xác định và chạy trong phiên; ghi lại bằng test session sheet |
| Hữu ích khi | Đặc tả ít hoặc không đủ; áp lực thời gian lớn; bổ sung cho kỹ thuật hình thức |
| Điều kiện hiệu quả | Tester có kinh nghiệm, hiểu nghiệp vụ, có kỹ năng phân tích, tò mò, sáng tạo |
| Kết hợp | Có thể dùng kỹ thuật khác trong phiên, ví dụ EP |

Mẫu charter phổ biến (nhận định, theo cách trình bày trong sách của Hendrickson, 2013, được syllabus liệt kê ở mục 4.4.2): "Khám phá *mục tiêu* với *nguồn lực, công cụ, dữ liệu* để phát hiện *loại thông tin*".

### Checklist-based testing

Mục 4.4.3:

| Điểm | Nội dung |
|---|---|
| Nguồn checklist | Kinh nghiệm, hiểu biết về điều quan trọng với người dùng, hiểu biết vì sao và thế nào phần mềm hỏng |
| Không nên có | Mục kiểm được tự động; mục hợp làm entry hoặc exit criteria hơn; mục quá chung chung |
| Cách viết mục | Thường ở dạng câu hỏi; mỗi mục kiểm được riêng và trực tiếp |
| Bảo trì | Mục cũ kém hiệu quả dần vì developer học cách tránh lỗi; thêm mục mới từ defect severity cao; cập nhật đều theo phân tích defect; tránh checklist quá dài |
| Đánh đổi | Checklist mức cao: biến thiên khi chạy, coverage có thể rộng hơn nhưng kém lặp lại |
| Ví dụ syllabus nêu | 10 heuristic cho usability testing (Nielsen 1994) |

### Heuristic thực hành

Các heuristic dưới đây không có trong syllabus CTFL; đây là nhận định, dùng như công cụ gợi ý nhanh khi viết charter hoặc checklist.

**SFDIPOT (product factors).** Bảy nhóm yếu tố sản phẩm, xuất phát từ phần "product factors" của Heuristic Test Strategy Model do James Bach duy trì (nguồn ở cuối bài; viết tắt thường gặp là SFDPOT hoặc SFDIPOT):

| Chữ | Nhóm | Câu hỏi gợi ý cho tính năng giỏ hàng |
|---|---|---|
| S | Structure (cấu trúc) | Giỏ hàng gồm những thành phần nào: client, API, cache, database? |
| F | Function (chức năng) | Thêm, xóa, sửa số lượng, áp mã, tính tổng |
| D | Data (dữ liệu) | Giỏ trống, 1 sản phẩm, 100 sản phẩm; giá 0 đ; sản phẩm bị xóa khỏi catalog |
| I | Interfaces (giao diện) | API giỏ hàng, đồng bộ giữa web và app |
| P | Platform (nền tảng) | Trình duyệt, hệ điều hành, phiên bản app, mạng yếu |
| O | Operations (vận hành) | Người dùng thật dùng thế nào: mở nhiều tab, để giỏ qua đêm, dùng lại sau 1 tháng |
| T | Time (thời gian) | Giá đổi trong lúc sản phẩm nằm trong giỏ; flash sale kết thúc giữa chừng; timeout phiên |

**CRUD.** Với mỗi thực thể dữ liệu, kiểm Create, Read, Update, Delete, và chéo giữa chúng:

| Câu hỏi | Ví dụ |
|---|---|
| Tạo xong đọc được ở mọi nơi hiển thị không? | Địa chỉ mới có hiện ở trang thanh toán và ở app không? |
| Sửa xong, nơi đang dùng dữ liệu cũ thì sao? | Sửa địa chỉ khi đơn đang "Chờ giao" |
| Xóa xong, cái gì còn tham chiếu? | Xóa sản phẩm khỏi catalog khi đang nằm trong giỏ của 2.000 khách |
| Ai được làm thao tác nào? | Khách A sửa được địa chỉ của khách B qua API không? |

**Một số heuristic ngắn khác (nhận định):**

| Heuristic | Ý tưởng |
|---|---|
| 0, 1, nhiều | Thử không có phần tử, một phần tử, rất nhiều phần tử |
| Làm lại, quay lại | Bấm hai lần, nút back, F5 giữa lúc xử lý, gửi lại form |
| Gián đoạn | Mất mạng, chuyển app, hết pin, hết phiên giữa luồng |
| Đồng thời | Hai người, hai tab, hai thiết bị cùng sửa một thứ |
| Theo dấu tiền | Ở mỗi bước, tiền nằm ở đâu, có khớp ở mọi hệ thống không |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Exploratory không phải "test tự do"

**Tình huống minh họa.** Quản lý yêu cầu "dành 2 ngày exploratory trước release". Hai tester bấm khắp ứng dụng, tìm được 3 bug giao diện, không ghi lại đã đi qua những gì. Sau release, lỗi ở luồng đổi địa chỉ khi đơn đang giao lọt ra; không ai biết vùng đó đã được khám phá hay chưa.

Senior tổ chức exploratory theo session-based (mục 4.4.2): mỗi phiên 60–90 phút, một charter, một session sheet ghi vùng đã đi qua, bug, câu hỏi, ý tưởng cho phiên sau; debriefing ngắn sau phiên. Charter được chọn theo rủi ro. Cuối hai ngày, có bản đồ vùng đã và chưa khám phá để báo cáo.

### 2. Checklist phình to rồi không ai đọc

**Tình huống minh họa.** Checklist regression của đội tăng lên 240 mục qua hai năm; mỗi sự cố thêm một mục, không bao giờ bỏ mục nào. Tester tích "đạt" hàng loạt mà không thực sự kiểm.

Syllabus cảnh báo đúng điều này: checklist cần cập nhật theo phân tích defect và tránh quá dài (mục 4.4.3). Senior rà checklist mỗi quý: bỏ mục đã được tự động hóa (syllabus nói không nên đưa mục kiểm tự động được vào checklist), bỏ mục nhiều tháng không phát hiện được gì, gộp mục trùng, chuyển mục "có tài liệu release note" sang exit criteria.

### 3. Danh sách fault attack từ dữ liệu defect của chính dự án

**Tình huống minh họa.** Phân tích 120 defect của nửa năm cho thấy 30% liên quan đến làm tròn tiền và múi giờ, 20% liên quan đến thao tác lặp (bấm hai lần, gửi lại). Đội vẫn dùng một danh sách error guessing chung chung tải từ mạng.

Senior xây danh sách fault attack riêng từ dữ liệu defect của dự án (mục 4.4.1 nêu dữ liệu defect và failure là nguồn của danh sách), xếp nhóm lỗi hay gặp nhất lên đầu, và đưa thành checklist bắt buộc khi review story có liên quan đến tiền và thời gian.

### 4. Khi đặc tả gần như không có

**Tình huống minh họa.** Một tính năng nội bộ được giao test với tài liệu duy nhất là một ảnh chụp màn hình. Không thể làm EP hay decision table nghiêm túc.

Đây là tình huống syllabus nêu exploratory hữu ích (đặc tả ít, mục 4.4.2). Senior chạy 2–3 phiên exploratory đầu tiên với charter "học tính năng", ghi lại hành vi quan sát được thành mô hình tạm (danh sách quy tắc, state diagram nháp), mang mô hình đó đi hỏi PO. Kết quả của phiên vừa là bug, vừa là test basis tạm cho các kỹ thuật hình thức sau này.

## Ví dụ: kết hợp ba kỹ thuật cho tính năng "Giỏ hàng trên app"

Bối cảnh giả định: app Shop A vừa viết lại tính năng giỏ hàng.

```mermaid
flowchart LR
    D["Dữ liệu defect của dự án"] --> FA["Fault attack: FA-01 đến FA-05"]
    FA -->|"Chọn rủi ro FA-02, 03, 04"| CH["Charter, time box 90 phút"]
    CH --> SS["Phiên exploratory"]
    SS --> SH["Session sheet: bug, câu hỏi, ý tưởng"]
    SH -.->|"Ý tưởng phiên sau"| CH
    SH -.->|"Defect severity cao thành mục mới"| CL["Checklist màn hình có số tiền"]
    D -.-> CL
```

*Hình: Cách ba kỹ thuật dựa trên kinh nghiệm nối với nhau trong ví dụ giỏ hàng; nguồn checklist và việc cập nhật checklist theo mục 4.4.3.*

### Danh sách fault attack (từ dữ liệu defect giả định của dự án)

| ID | Lỗi dự đoán | Nhóm (mục 4.4.1) | Test để lộ lỗi |
|---|---|---|---|
| FA-01 | Bấm "Thêm vào giỏ" hai lần nhanh tạo hai dòng hoặc số lượng gấp đôi | Input | Bấm liên tiếp, mạng chậm |
| FA-02 | Giá trong giỏ không cập nhật khi giá sản phẩm đổi | Data | Đổi giá trong admin khi sản phẩm đang trong giỏ |
| FA-03 | Tổng tiền làm tròn lệch với trang thanh toán | Tính toán | Giỏ có giá lẻ và giảm % |
| FA-04 | Giỏ không đồng bộ giữa web và app | Interface | Thêm trên web, mở app |
| FA-05 | Sản phẩm bị xóa khỏi catalog vẫn đặt được | Logic | Xóa sản phẩm trong admin, rồi thanh toán |

### Charter cho phiên exploratory

| Thành phần | Nội dung |
|---|---|
| Charter | Khám phá giỏ hàng trên app với mạng yếu (giả lập 3G), hai thiết bị cùng tài khoản và dữ liệu giá thay đổi, để phát hiện lỗi đồng bộ và lỗi tổng tiền |
| Time box | 90 phút |
| Rủi ro nhắm tới | FA-02, FA-03, FA-04 |
| Kỹ thuật dùng trong phiên | Heuristic "đồng thời", "gián đoạn", "theo dấu tiền"; BVA cho số lượng |

### Session sheet (rút gọn)

| Mục | Ghi chép |
|---|---|
| Thời gian | 90 phút: 70% test, 20% điều tra bug, 10% ghi chép |
| Vùng đã đi qua | Thêm, xóa, sửa số lượng trên hai thiết bị; đổi giá khi đang trong giỏ; mất mạng khi bấm thanh toán |
| Bug | B-1: sửa số lượng trên thiết bị A, thiết bị B vẫn hiển thị số cũ cho đến khi khởi động lại app. B-2: mất mạng lúc bấm thanh toán, có mạng lại thì giỏ bị nhân đôi một dòng |
| Câu hỏi | Giá trong giỏ nên khóa tại lúc thêm hay luôn lấy giá hiện tại? (đặc tả không nói) |
| Ý tưởng phiên sau | Giỏ có trên 50 sản phẩm; flash sale kết thúc khi đang thanh toán |
| Chưa đi qua | Ngôn ngữ EN, khách chưa đăng nhập |

### Checklist (trích, cho mọi màn hình có số tiền)

| Mục kiểm (dạng câu hỏi) |
|---|
| Tổng tiền trên màn hình này có khớp với màn hình kế tiếp trong luồng không? |
| Số tiền có đúng đơn vị, dấu phân cách hàng nghìn theo ngôn ngữ đang chọn không? |
| Giá trị 0 đ hiển thị thế nào? |
| Sau khi quay lại (back) rồi tiến tiếp, số tiền có giữ đúng không? |

Không đưa vào checklist: "API trả về 200" (kiểm tự động được), "đã có release note" (hợp làm exit criteria hơn), "giao diện đẹp" (quá chung chung), theo hướng dẫn mục 4.4.3.

## Lỗi hay gặp

- **Exploratory không có charter và không ghi chép.** Không báo được coverage, không lặp lại được, không biết vùng nào chưa đi qua.
- **Error guessing chỉ dựa vào trí nhớ.** Nên có danh sách fault attack từ dữ liệu defect thật (mục 4.4.1).
- **Checklist chứa mục kiểm tự động được hoặc quá chung.** Mất thời gian, giảm sự chú ý vào mục quan trọng (mục 4.4.3).
- **Checklist không bao giờ được rà.** Mục cũ hết tác dụng, danh sách dài đến mức bị tích bừa.
- **Dùng kỹ thuật kinh nghiệm thay hoàn toàn cho kỹ thuật hệ thống.** Syllabus coi chúng là bổ sung (mục 4.1).
- **Giao exploratory cho người mới mà không kèm cặp.** Hiệu quả phụ thuộc nhiều vào kỹ năng (mục 4.4.2).
- **Bỏ qua debriefing.** Mất cơ hội chuyển phát hiện thành rủi ro, câu hỏi và charter tiếp theo.

## Câu hỏi tự kiểm

1. Quản lý giao "2 ngày exploratory trước release" cho hai tester. Bạn tổ chức thế nào để cuối hai ngày có thông tin báo cáo được?

<details><summary>Đáp án gợi ý</summary>

Session-based (mục 4.4.2):
- Lập danh sách rủi ro, chọn 8–10 charter theo rủi ro, mỗi charter một phiên 60–90 phút.
- Mỗi phiên có session sheet: vùng đã đi qua, bug, câu hỏi, ý tưởng, vùng chưa đi qua.
- Debriefing 10–15 phút sau mỗi phiên hoặc cuối ngày để điều chỉnh charter tiếp theo.

Cuối hai ngày báo cáo: charter đã chạy, rủi ro đã khám phá, bug theo severity, vùng chưa đi qua. Đánh đổi: dành khoảng 10–20% thời gian cho ghi chép, đổi lại có thông tin để ra quyết định release.

</details>

2. Checklist regression có 240 mục, tester tích "đạt" hàng loạt. Bạn rút gọn theo tiêu chí nào?

<details><summary>Đáp án gợi ý</summary>

Theo mục 4.4.3 và dữ liệu defect:
- Bỏ mục đã có test tự động.
- Chuyển mục kiểu "có tài liệu" sang entry hoặc exit criteria.
- Viết lại mục quá chung thành câu hỏi kiểm được trực tiếp.
- Bỏ hoặc gộp mục nhiều tháng không phát hiện gì và mục trùng.
- Thêm mục từ defect severity cao gần đây.

Đặt giới hạn mềm (ví dụ 40–60 mục cho một lần regression) và lịch rà định kỳ. Mục tiêu là checklist được đọc thật, không phải checklist dài.

</details>

3. Tính năng nội bộ chỉ có một ảnh chụp màn hình làm tài liệu. PO nói "cứ test đi". Bạn bắt đầu thế nào?

<details><summary>Đáp án gợi ý</summary>

Exploratory là lựa chọn hợp lý khi đặc tả ít (mục 4.4.2), nhưng mục tiêu phiên đầu là học, không chỉ tìm bug.

- Phiên 1–2: charter "khám phá tính năng X để xây mô hình hành vi". Ghi lại quy tắc quan sát được, trạng thái, thông báo lỗi.
- Mang mô hình tạm đi hỏi PO: hành vi nào đúng ý, hành vi nào là bug, chỗ nào chưa có quyết định.
- Từ mô hình đã xác nhận, áp kỹ thuật hệ thống (EP, decision table) cho phần rủi ro cao.

Đánh đổi: tốn thêm một vòng hỏi đáp, nhưng tránh tình trạng báo bug dựa trên kỳ vọng của riêng tester.

</details>

4. Đồng nghiệp đề xuất bỏ hết test case, chỉ dùng exploratory vì "nhanh và tìm nhiều bug hơn". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Exploratory tìm được loại lỗi mà kịch bản bỏ sót, nhưng có điểm yếu: phụ thuộc kỹ năng người làm, khó lặp lại cho regression, khó chứng minh coverage cho phần bắt buộc (tính tiền, quy định).

Đề xuất kết hợp: test case (thủ công hoặc tự động) cho quy tắc nghiệp vụ quan trọng và regression; exploratory có charter cho vùng mới, vùng rủi ro, vùng đặc tả mỏng. Syllabus định vị kỹ thuật kinh nghiệm là bổ sung (mục 4.1). Có thể đo trong vài sprint: loại bug nào mỗi cách tìm được, để phân bổ thời gian dựa trên dữ liệu.

</details>

5. Bạn có dữ liệu 120 defect trong 6 tháng. Bạn biến dữ liệu đó thành công cụ test thế nào?

<details><summary>Đáp án gợi ý</summary>

- Phân loại defect theo nhóm lỗi (input, output, logic, tính toán, interface, data; mục 4.4.1) và theo vùng chức năng.
- Nhóm đông nhất thành danh sách fault attack có ví dụ cụ thể, xếp theo tần suất và severity.
- Đưa vào ba chỗ: checklist review story (để hỏi sớm), checklist test cho vùng liên quan, charter exploratory cho vùng tập trung nhiều defect (defect cluster).
- Rà lại sau mỗi quý: nhóm lỗi nào giảm (developer đã học cách tránh, mục 4.4.3), nhóm nào mới xuất hiện.

</details>

6. Bạn dùng SFDIPOT để nghĩ test cho tính năng "đặt lịch giao hàng". Hãy nêu một ý cho mỗi chữ cái và chọn hai ý ưu tiên nhất.

<details><summary>Đáp án gợi ý</summary>

Ví dụ:
- **S**: dịch vụ lịch giao gọi sang hệ thống đối tác vận chuyển.
- **F**: chọn ngày, đổi ngày, hủy lịch.
- **D**: ngày lễ, ngày đã kín chỗ, địa chỉ vùng xa.
- **I**: API của đối tác vận chuyển trả lỗi hoặc chậm.
- **P**: app phiên bản cũ, trình duyệt di động.
- **O**: khách đổi lịch nhiều lần, đặt lúc nửa đêm.
- **T**: hết chỗ trong lúc đang chọn; múi giờ; ngày giao rơi vào ngày nghỉ được công bố sau khi đặt.

Ưu tiên (theo rủi ro): T (hết chỗ đồng thời, ảnh hưởng nhiều khách) và I (đối tác lỗi làm đơn kẹt). Đây là nhận định; SFDIPOT là công cụ gợi ý, việc chọn ưu tiên vẫn theo rủi ro (mục 5.2.3).

</details>

7. Người mới vào đội được giao một phiên exploratory cho module thanh toán. Bạn có đồng ý không, và với điều kiện gì?

<details><summary>Đáp án gợi ý</summary>

Có thể, nhưng không để người mới làm một mình ở vùng rủi ro cao, vì hiệu quả exploratory phụ thuộc nhiều vào kinh nghiệm và hiểu biết nghiệp vụ (mục 4.4.2).

Điều kiện: charter cụ thể và hẹp; kèm danh sách fault attack và checklist "theo dấu tiền"; ghép cặp với người có kinh nghiệm (pair testing) ở phiên đầu; debriefing kỹ để người mới học cách đặt câu hỏi. Đây vừa là test, vừa là đào tạo; chấp nhận phiên đầu tìm ít bug hơn.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.1, 4.4.1 (Error Guessing, fault attack), 4.4.2 (Exploratory Testing, session-based, charter), 4.4.3 (Checklist-Based Testing), 5.2.3; danh mục tài liệu tham khảo của syllabus gồm Whittaker (2002, 2009), Hendrickson (2013), Nielsen (1994), Gawande (2009): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- J. Bach, *Heuristic Test Strategy Model* (v6.3, gồm phần product factors): https://www.satisfice.com/download/heuristic-test-strategy-model
- Nhận định (không có trong syllabus CTFL): mẫu charter, cách gọi SFDIPOT và bảng câu hỏi theo từng chữ cái, heuristic CRUD và các heuristic ngắn, cách tổ chức session sheet và rà checklist.
