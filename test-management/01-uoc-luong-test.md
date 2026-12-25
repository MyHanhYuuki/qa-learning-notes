# Bài 01: Ước lượng test

Bài này đi qua bốn kỹ thuật ước lượng test effort trong syllabus ISTQB, so sánh ước lượng theo số test case với ước lượng theo WBS, cách đặt buffer, ước lượng lại khi phạm vi đổi, và cách trình bày một con số kèm giả định và rủi ro để người nghe không biến nó thành cam kết.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Định nghĩa ngắn về bốn kỹ thuật và một ví dụ three-point đơn giản đã có ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md#ước-lượng-theo-dõi-và-báo-cáo). Bài này đi sâu vào cách dùng chúng trên dự án.

## Khái niệm chính

### Ước lượng test là gì và syllabus yêu cầu gì

ISTQB CTFL v4.0, mục 5.1.4: test effort estimation là dự đoán lượng công việc liên quan đến test cần để đạt test objective của một dự án test. Ba điểm syllabus nhấn mạnh:

| Điểm | Nội dung (mục 5.1.4) | Hệ quả khi làm |
|---|---|---|
| Giả định | Ước lượng dựa trên một số giả định và luôn có sai số; phải nói rõ điều này với các bên liên quan | Con số luôn đi kèm danh sách giả định |
| Độ chính xác theo kích thước | Ước lượng việc nhỏ thường chính xác hơn việc lớn | Việc lớn được chia nhỏ rồi ước lượng từng phần |
| Kỹ thuật | Bốn kỹ thuật: theo tỉ lệ, ngoại suy, Wideband Delphi, three-point | Chọn theo dữ liệu đang có |

Trong SDLC lặp, tester ước lượng test effort cho user story khi release planning, và ước lượng cho mọi testing task khi iteration planning (mục 5.1.2). Kết quả product risk analysis cũng được dùng để ước lượng test effort cho từng task (mục 5.2.3).

### Bốn kỹ thuật

| Kỹ thuật | Nhóm (mục 5.1.4) | Cách làm | Cần có | Hợp khi |
|---|---|---|---|---|
| Estimation based on ratios | Metrics-based | Lấy tỉ lệ "chuẩn" từ dự án cũ của chính tổ chức (ví dụ dev:test = 3:2) áp vào dự án mới | Dữ liệu lịch sử của dự án tương tự | Đầu dự án, có dữ liệu công ty |
| Extrapolation | Metrics-based | Đo sớm trong dự án hiện tại, đủ số liệu thì ngoại suy phần còn lại (thường bằng mô hình toán) | Vài iteration hoặc vài tuần số liệu thật | SDLC lặp; syllabus ví dụ lấy trung bình 3 iteration gần nhất |
| Wideband Delphi | Expert-based, lặp | Từng chuyên gia ước lượng riêng; nếu lệch ra ngoài biên đã thống nhất thì thảo luận rồi ước lượng lại riêng; lặp tới khi đồng thuận | 3 người trở lên có hiểu biết khác nhau (nhận định) | Việc mới, chưa có dữ liệu; Planning Poker là biến thể của Wideband Delphi, hay dùng trong Agile (mục 5.1.4) |
| Three-point estimation | Expert-based | Ước lượng lạc quan (a), khả năng cao nhất (m), bi quan (b) | Người hiểu việc và biết rủi ro của nó | Việc có độ bất định rõ, cần nói được khoảng sai số |

Công thức three-point phổ biến nhất (mục 5.1.4):

- **E = (a + 4m + b) / 6**
- **SD = (b − a) / 6**, cho phép tính sai số đo
- Ví dụ của syllabus: a = 6, m = 9, b = 18 người-giờ cho E = 10, SD = 2, tức 10 ± 2 người-giờ (8 đến 12).

Syllabus dẫn thêm các tài liệu Kan 2003, Koomen 2006, Westfall 2009 cho những kỹ thuật khác. Bài này chỉ dùng bốn kỹ thuật trên.

### Ước lượng theo số test case và theo WBS

Hai cách tiếp cận này không có trong syllabus dưới tên gọi riêng; phân biệt dưới đây là nhận định. Syllabus chỉ nêu nguyên tắc chia việc lớn thành việc nhỏ (mục 5.1.4) và các nhóm hoạt động test (mục 1.4.1).

| | Theo số test case | Theo WBS |
|---|---|---|
| Đơn vị | Số test case × thời gian trung bình mỗi case | Từng gói việc: phân tích, thiết kế, dữ liệu, môi trường, thực thi, regression, báo cáo |
| Ưu điểm | Nhanh, dễ giải thích, dễ theo dõi bằng số case đã chạy | Thấy được việc không gắn với test case: dựng môi trường, họp, chờ build, xác minh bug |
| Nhược điểm | Bỏ sót việc ngoài test case; giả định mọi case nặng như nhau; số case chỉ biết sau khi đã thiết kế | Tốn công lập; cần người hiểu toàn bộ quy trình |
| Dùng khi | Regression lặp lại, bộ case ổn định, có số liệu thời gian chạy | Tính năng mới, dự án mới, cần thương lượng phạm vi |

Nhận định: trên dự án thật, hai cách nên chạy song song để đối chiếu. Nếu chênh nhau trên 25–30%, một trong hai đang bỏ sót việc.

### Buffer

Syllabus không định nghĩa buffer. Cơ sở để đặt buffer là: ước lượng luôn có sai số (mục 5.1.4) và project risk như ước lượng sai, giao hàng chậm có thể ảnh hưởng lịch (mục 5.2.2). Các quy ước dưới đây là nhận định:

| Loại buffer | Dùng cho | Ai giữ | Cách tính gợi ý |
|---|---|---|---|
| Sai số ước lượng | Độ bất định của từng task | Trưởng nhóm test | Từ SD của three-point, hoặc chênh lệch giữa ước lượng và thực tế ở các release trước |
| Dự phòng rủi ro đã biết | Project risk có tên: môi trường đối tác chập chờn, build trễ | Trưởng nhóm test, báo cho PM | Likelihood × số ngày mất nếu xảy ra |
| Dự phòng quản lý | Việc chưa biết | PM hoặc chủ dự án | Theo chính sách dự án, không nằm trong ước lượng của đội test |

Nguyên tắc: buffer là một dòng riêng, có tên, có lý do. Buffer giấu trong từng task làm mất dữ liệu cho lần ước lượng sau và làm mất niềm tin khi bị phát hiện.

### Ước lượng lại

Test control gồm điều chỉnh lịch khi môi trường giao chậm, ưu tiên lại khi rủi ro thành sự cố, thêm nguồn lực khi cần (mục 5.3). Test progress report phải đủ thông tin để sửa lịch, nguồn lực hoặc test plan khi có lệch (mục 5.3.2). Ước lượng vì vậy là tài liệu sống: phạm vi đổi, giả định bị vi phạm, hoặc số liệu thực tế lệch xa thì phải ước lượng lại và báo cáo.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus thì ghi số mục.

### 1. Chọn kỹ thuật theo dữ liệu đang có

| Bạn đang có | Kỹ thuật chính | Kỹ thuật đối chiếu | Đánh đổi |
|---|---|---|---|
| Dữ liệu 3+ dự án tương tự của công ty | Ratio | Three-point cho phần khác biệt | Nhanh, nhưng sai nếu dự án mới khác về công nghệ hoặc độ phức tạp |
| Đã chạy 2–3 sprint | Extrapolation | Planning Poker cho story mới loại | Dựa trên số thật, nhưng giả định tương lai giống quá khứ |
| Tính năng mới, chưa có dữ liệu | Wideband Delphi | Three-point cho task lớn nhất | Tốn thời gian họp; phụ thuộc chất lượng chuyên gia |
| Cần trả lời trong 10 phút | Three-point theo WBS thô | Không có | Nói rõ độ tin cậy thấp và hẹn ngày đưa con số tốt hơn |

**Tình huống minh họa.** Một công ty outsource dùng tỉ lệ dev:test = 3:1 cho mọi dự án web. Dự án mới là app ngân hàng có tích hợp eKYC và ba đối tác thanh toán. Tỉ lệ cũ cho 40 ngày công test; thực tế dùng 71 ngày. Lỗi không nằm ở kỹ thuật ratio mà ở chỗ dự án tham chiếu không tương tự. Syllabus nói rõ tỉ lệ lấy từ dự án tương tự của chính tổ chức (mục 5.1.4). Senior lẽ ra phải hỏi: "Dự án nào trong dữ liệu có tích hợp bên ngoài và yêu cầu tuân thủ?", rồi điều chỉnh hoặc đổi kỹ thuật.

### 2. Wideband Delphi trong thực tế

**Tình huống minh họa.** Ước lượng test cho tính năng "đổi điểm thưởng lấy voucher". Bốn người ước lượng riêng (đơn vị ngày-người), biên đồng thuận thống nhất trước là các ước lượng không lệch quá 30% so với trung vị.

| Vòng | Tester A | Tester B | Developer lead | BA | Trung vị | Ngoài biên? |
|---|---|---|---|---|---|---|
| 1 | 6 | 14 | 4 | 8 | 7 | B (14) và lead (4) ngoài biên (4,9 đến 9,1) |
| Thảo luận | B: "voucher có 4 loại đối tác, mỗi loại một API, đối tác C chỉ có sandbox giờ hành chính". Lead: "tôi chỉ tính luồng đổi điểm, chưa tính hoàn điểm khi voucher lỗi" | | | | | |
| 2 | 9 | 12 | 9 | 10 | 9,5 | Tất cả trong biên (6,65 đến 12,35) |

Kết quả: 9,5 ngày-người, kèm hai giả định mới phát hiện qua thảo luận. Giá trị lớn nhất của Delphi không phải con số mà là những giả định lộ ra khi người lệch nhất giải thích (nhận định).

Đánh đổi: Delphi tốn 4 người × 1 giờ. Chỉ đáng dùng cho hạng mục lớn hoặc nhiều bất định. Với story nhỏ, Planning Poker trong refinement thường là đủ (nhận định; syllabus chỉ nêu Planning Poker là biến thể của Wideband Delphi, mục 5.1.4).

### 3. Three-point cho cả gói việc và cách cộng sai số

Syllabus cho công thức của từng ước lượng. Khi cộng nhiều task, có hai cách cộng SD (nhận định, dựa trên thống kê cơ bản):

- **Cộng thẳng các SD**: giả định mọi task cùng trễ một lúc (rủi ro chung, ví dụ cùng phụ thuộc một môi trường). Khoảng rộng, an toàn.
- **Căn bậc hai của tổng bình phương SD**: giả định các task độc lập. Khoảng hẹp hơn, nhưng sai nếu các task chung một nguyên nhân trễ.

Trên dự án thật, phần lớn task test chung phụ thuộc (cùng build, cùng môi trường), nên senior thường báo khoảng nằm giữa hai cách và ghi rõ lý do. Bảng tính đầy đủ ở phần Ví dụ thực tế.

### 4. Hai con số: ước lượng và cam kết

**Tình huống minh họa.** Trưởng nhóm test đưa "E = 20 ngày" cho PM. PM ghi vào kế hoạch là 20 ngày. Thực tế 23 ngày, PM báo khách hàng "QA trễ 15%".

Với three-point, E là giá trị kỳ vọng, nên khoảng một nửa khả năng sẽ vượt nó (nhận định, giả định phân bố gần cân). Senior tách hai con số:

| Con số | Ý nghĩa | Dùng cho |
|---|---|---|
| Ước lượng (E ± SD) | Giá trị kỳ vọng và độ bất định | Thảo luận nội bộ, so sánh phương án |
| Cam kết | E cộng buffer có tên, kèm giả định | Kế hoạch gửi PM, khách hàng |

Nếu PM cần con số nhỏ hơn cam kết, cuộc thảo luận chuyển sang giảm phạm vi hoặc chấp nhận rủi ro, không phải ép ước lượng (xem [Bài 06](06-lam-viec-voi-dev-po-va-stakeholder.md)).

### 5. Ước lượng lại khi phạm vi đổi

**Tình huống minh họa.** Giữa sprint 1, PO thêm "đổi điểm cho thành viên hạng Bạc" và đổi quy tắc làm tròn điểm. Tester đang theo kế hoạch 20 ngày.

Sai lầm hay gặp là "cố gắng" làm thêm mà không báo. Cách senior làm:

1. **Ghi thay đổi vào change log** với ngày, người yêu cầu, mô tả.
2. **Ước lượng phần thay đổi** bằng cùng kỹ thuật như ước lượng gốc để so sánh được.
3. **Đánh giá việc đã làm bị ảnh hưởng**: test case phải sửa, dữ liệu phải tạo lại, test đã chạy phải chạy lại. Phần này hay bị quên nhất.
4. **Đưa lựa chọn**: thêm thời gian, thêm người, bỏ bớt phạm vi khác, hoặc giảm độ sâu test ở phần rủi ro thấp.
5. **Cập nhật test progress report** với lệch so với kế hoạch (mục 5.3.2).

```mermaid
flowchart TD
    A["Có thay đổi phạm vi hoặc giả định bị vi phạm"] --> B["Ghi vào change log"]
    B --> C["Ước lượng phần mới bằng cùng kỹ thuật"]
    C --> D["Ước lượng việc làm lại: case, dữ liệu, test đã chạy"]
    D --> E{"Còn nằm trong buffer?"}
    E -- "Có" --> F["Trừ buffer, ghi rõ trong progress report"]
    E -- "Không" --> G["Đưa lựa chọn: thêm thời gian, thêm người, bớt phạm vi, giảm độ sâu"]
    G --> H["Bên liên quan quyết định, cập nhật kế hoạch"]
```

### 6. Học từ sai số của chính mình

Ratio và extrapolation đều dựa trên dữ liệu lịch sử (mục 5.1.4). Nhóm không ghi lại thực tế thì không bao giờ có dữ liệu. Thói quen tối thiểu (nhận định):

- Mỗi task ghi ước lượng và thực tế.
- Cuối release, tính lệch theo từng nhóm việc (phân tích, thiết kế, môi trường, thực thi, regression).
- Nhóm việc nào lệch nhiều lần liên tiếp thì đổi hệ số cho lần sau.

Test completion report có phần điểm lệch so với kế hoạch về lịch, thời lượng và công sức, và phần bài học (mục 5.3.2). Đó là nơi tự nhiên để lưu số liệu này.

## Ví dụ thực tế

Bối cảnh giả định: app thương mại điện tử "Chợ Nhanh" làm tính năng "đổi điểm thưởng lấy voucher" trong 2 sprint. Đội test 2 người. Một ngày-người tính 6 giờ làm việc hiệu quả (nhận định: phần còn lại cho họp, trao đổi, việc phát sinh).

### Cách 1: theo số test case

| Hạng mục | Số lượng | Định mức | Giờ |
|---|---|---|---|
| Thiết kế test case | 160 case | 15 phút/case | 40 |
| Thực thi vòng 1 | 160 case | 10 phút/case | 26,7 |
| Thực thi vòng 2 (sau sửa bug) | 160 case | 10 phút/case | 26,7 |
| Báo bug và confirmation test | 32 bug (dự kiến 0,2 bug/case từ release trước) | 1 giờ/bug | 32 |
| **Tổng** | | | **125,3 giờ ≈ 20,9 ngày-người** (40 + 2 × 26,67 + 32 = 125,33; cột Giờ đã làm tròn) |

Thiếu: dựng dữ liệu điểm thưởng cho nhiều hạng thành viên, phối hợp sandbox 4 đối tác voucher, regression các luồng thanh toán bị ảnh hưởng, báo cáo.

### Cách 2: theo WBS với three-point (ngày-người)

| # | Gói việc | a | m | b | E = (a+4m+b)/6 | SD = (b−a)/6 |
|---|---|---|---|---|---|---|
| 1 | Phân tích yêu cầu, test condition, rủi ro | 1 | 2 | 4 | 2,17 | 0,50 |
| 2 | Thiết kế test case | 3 | 4 | 8 | 4,50 | 0,83 |
| 3 | Dữ liệu và môi trường (4 sandbox đối tác) | 1 | 2 | 6 | 2,50 | 0,83 |
| 4 | Thực thi vòng 1 | 4 | 6 | 11 | 6,50 | 1,17 |
| 5 | Confirmation test và regression | 2 | 3 | 7 | 3,50 | 0,83 |
| 6 | Báo cáo tiến độ và completion report | 0,5 | 1 | 1,5 | 1,00 | 0,17 |
| | **Tổng** | | **18** | | **20,17** | |

Cộng SD:
- Cộng thẳng: 0,50 + 0,83 + 0,83 + 1,17 + 0,83 + 0,17 = 4,33.
- Độc lập: √(0,25 + 0,69 + 0,69 + 1,36 + 0,69 + 0,03) = √3,71 ≈ 1,93.

Kết quả: E ≈ 20,2 ngày-người, khoảng sai số từ ±1,9 (task độc lập) tới ±4,3 (task cùng trễ). Gói 3 và 4 cùng phụ thuộc sandbox đối tác nên không độc lập hoàn toàn.

Đối chiếu hai cách: 20,9 và 20,2 gần nhau, nhưng cách 1 đã dùng định mức bug cao và chưa tính môi trường; cách 2 chưa tính regression thanh toán riêng. Senior bổ sung 1,5 ngày regression thanh toán vào WBS.

### Bản ước lượng gửi PM

| Phần | Nội dung |
|---|---|
| Phạm vi | Đổi điểm lấy voucher cho hạng Vàng, Kim cương; 4 đối tác voucher; regression luồng thanh toán và ví điểm |
| Ngoài phạm vi | Performance test (đội hạ tầng phụ trách); hạng Bạc (chưa có trong backlog) |
| Ước lượng | 21,7 ngày-người (20,2 + 1,5 regression thanh toán), khoảng 19 đến 25 |
| Buffer rủi ro đã biết | 2 ngày cho sandbox đối tác C chỉ mở giờ hành chính (likelihood cao, mất khoảng 2–3 ngày nếu xảy ra) |
| Cam kết | 24 ngày-người, tức khoảng 12 ngày làm việc với 2 tester |
| Giả định | Build đầu tiên có trước ngày 4 của sprint 1; quy tắc làm tròn điểm được PO chốt trước khi thiết kế case; 4 sandbox hoạt động; tỉ lệ bug tương tự release trước |
| Rủi ro | Đối tác C đổi API giữa chừng; quy tắc hoàn điểm khi voucher lỗi chưa có trong story |
| Độ tin cậy | Trung bình: chưa có dữ liệu cho tích hợp voucher; sẽ ước lượng lại sau thực thi vòng 1 bằng extrapolation |
| Khi nào báo lại | Ngay khi một giả định bị vi phạm, và cố định cuối sprint 1 |

## Lỗi hay gặp / hiểu nhầm

- **Đưa một con số không kèm giả định.** Syllabus yêu cầu nói rõ ước lượng dựa trên giả định và có sai số (mục 5.1.4).
- **Dùng tỉ lệ của dự án không tương tự.** Ratio chỉ đáng tin khi dự án tham chiếu tương tự (mục 5.1.4).
- **Ước lượng chỉ phần thực thi.** Test gồm lập kế hoạch, phân tích, thiết kế, triển khai, thực thi, hoàn tất (mục 1.4.1); môi trường và dữ liệu thường chiếm phần đáng kể.
- **Quên confirmation và regression.** Mỗi bug tìm được sinh thêm việc xác minh và chạy lại.
- **Giấu buffer trong từng task.** Làm hỏng dữ liệu lịch sử và niềm tin (nhận định).
- **Coi E là cam kết.** Với three-point, E là giá trị kỳ vọng, khả năng vượt là đáng kể (nhận định).
- **Âm thầm "cố gắng" khi phạm vi tăng.** Thay đổi phải được ước lượng và báo trong progress report (mục 5.3, 5.3.2).
- **Không ghi thực tế.** Không có dữ liệu thì không dùng được ratio hay extrapolation ở lần sau.

## Câu hỏi tự kiểm

1. PM hỏi trong hành lang: "Test tính năng mới mất bao lâu? Cho tôi con số trước 5 giờ chiều." Bạn chưa đọc đặc tả chi tiết. Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Từ chối đưa số là không thực tế; đưa một số chính xác giả tạo thì nguy hiểm hơn.

- Chia thô theo nhóm hoạt động (phân tích, thiết kế, dữ liệu và môi trường, thực thi, regression, báo cáo), dùng three-point cho mỗi nhóm (mục 5.1.4).
- Trả lời dạng khoảng: "khoảng 15 đến 25 ngày-người, độ tin cậy thấp".
- Nêu 2–3 giả định lớn nhất, ví dụ môi trường sẵn sàng, không có tích hợp mới.
- Hẹn ngày đưa con số tốt hơn sau khi đọc đặc tả và họp với developer.

Đánh đổi: PM có thể không thích khoảng rộng. Nhưng khoảng rộng kèm ngày cập nhật vẫn dùng được cho kế hoạch, còn một số đơn lẻ sai sẽ thành "QA trễ" về sau.

</details>

2. Công ty có tỉ lệ dev:test = 3:1 từ 5 dự án web nội bộ. Dự án mới có tích hợp 3 đối tác thanh toán và yêu cầu kiểm toán bảo mật. Bạn dùng tỉ lệ này thế nào?

<details><summary>Đáp án gợi ý</summary>

Ratio chỉ đáng tin khi dự án tham chiếu tương tự (mục 5.1.4). Ở đây phần lõi web có thể tương tự, phần tích hợp và bảo mật thì không.

- Dùng ratio cho phần lõi tương tự.
- Dùng Wideband Delphi hoặc three-point cho phần tích hợp và bảo mật.
- Cộng lại, rồi đối chiếu với một ước lượng WBS thô.

Nếu công ty có dự án nào có tích hợp thanh toán, tách riêng tỉ lệ của dự án đó. Ghi rõ trong giả định rằng tỉ lệ gốc không bao gồm tích hợp. Đánh đổi: tốn thêm nửa ngày, đổi lại tránh lệch lớn kiểu 40 thành 71 ngày.

</details>

3. Ba tester ước lượng cùng một gói việc: 5, 6 và 15 ngày. Trưởng nhóm đề nghị lấy trung bình là 8,7 cho nhanh. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Lấy trung bình che mất thông tin quan trọng nhất: vì sao một người thấy 15. Theo Wideband Delphi, ước lượng ngoài biên thì thảo luận rồi ước lượng lại riêng (mục 5.1.4).

Hỏi người ước lượng 15 và người ước lượng 5 giải thích. Thường lộ ra một trong hai khả năng:
- Người 15 biết một rủi ro người khác chưa biết, như môi trường, tích hợp hay dữ liệu.
- Người 15 hiểu sai phạm vi.

Cả hai đều cần làm rõ trước khi chốt số. Sau thảo luận, ước lượng vòng 2 riêng rẽ. Đánh đổi: thêm 20–30 phút họp, đổi lại có giả định rõ ràng.

</details>

4. Bạn ước lượng E = 20 ± 4 ngày-người bằng three-point. PM muốn ghi 20 ngày vào kế hoạch gửi khách hàng. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Giải thích rằng 20 là giá trị kỳ vọng, khả năng vượt là đáng kể (nhận định). Đề xuất tách ước lượng và cam kết: cam kết khoảng 23–24 ngày, gồm buffer có tên cho rủi ro đã biết, kèm danh sách giả định.

Nếu PM cần đúng 20 vì hợp đồng, chuyển sang thương lượng phạm vi:
- Phần nào rủi ro thấp có thể test nhẹ hơn.
- Phần nào có thể dời sang release sau.
- Rủi ro nào khách hàng chấp nhận.

Không lặng lẽ cắt buffer. Đánh đổi: thảo luận khó hơn lúc đầu, nhưng tránh báo cáo "QA trễ" về sau.

</details>

5. Giữa sprint, PO thêm một loại đối tác voucher mới và nói "chỉ thêm một API thôi, chắc không ảnh hưởng mấy". Bạn ước lượng lại thế nào?

<details><summary>Đáp án gợi ý</summary>

- **Phần mới**: test condition cho API mới, dữ liệu, sandbox, mã lỗi riêng. Ước lượng bằng cùng kỹ thuật như ước lượng gốc.
- **Phần làm lại**: màn hình chọn đối tác, báo cáo đối soát, regression các đối tác cũ nếu dùng chung code.
- **Rủi ro mới**: sandbox của đối tác mới có sẵn chưa. Đây là project risk (mục 5.2.2).

Tổng hợp thành con số, so với buffer còn lại. Nếu vượt, đưa lựa chọn: lùi ngày, thêm người, bỏ bớt phạm vi khác, hoặc release đối tác mới ở sprint sau. Ghi vào change log và progress report (mục 5.3.2).

Câu "chỉ thêm một API" thường đúng với developer nhưng sai với test, vì test phải phủ cả luồng và dữ liệu xung quanh API (nhận định).

</details>

6. Sau 3 sprint, đội có số liệu: mỗi story point tốn trung bình 0,8 ngày-người test, với độ lệch giữa các sprint là 0,6 đến 1,1. Sprint tới có 25 point, trong đó 8 point là tích hợp mới chưa từng làm. Bạn ước lượng thế nào?

<details><summary>Đáp án gợi ý</summary>

Extrapolation hợp cho phần tương tự quá khứ (mục 5.1.4). 17 point thường × 0,8 = 13,6 ngày, khoảng 10,2 đến 18,7 theo độ lệch quan sát.

8 point tích hợp mới không có dữ liệu tương tự, ngoại suy dễ sai. Dùng Planning Poker hoặc three-point riêng cho phần này.

Báo cáo tách hai phần để người nghe thấy phần nào chắc, phần nào chưa chắc. Đánh đổi: phức tạp hơn một con số duy nhất, nhưng trung thực về độ bất định.

</details>

7. Ước lượng theo số test case cho 18 ngày, theo WBS cho 26 ngày. Bạn xử lý chênh lệch thế nào?

<details><summary>Đáp án gợi ý</summary>

Chênh khoảng 44%, vượt xa ngưỡng có thể bỏ qua. Đối chiếu từng dòng:
- WBS có gói việc nào không gắn với test case (môi trường, dữ liệu, chờ build, họp, báo cáo)?
- Định mức phút/case có tính case phức tạp không?
- Số bug dự kiến và công xác minh lấy từ đâu?

Thường cách theo test case bỏ sót việc ngoài case, còn WBS có thể bị đệm thừa ở từng dòng. Chốt con số sau khi giải thích được phần chênh. Ghi lại nguyên nhân chênh để chỉnh định mức cho lần sau (nhận định).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1, 5.1.2, 5.1.4, 5.2.2, 5.2.3, 5.3, 5.3.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Định nghĩa cơ bản trong repo: [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md)
