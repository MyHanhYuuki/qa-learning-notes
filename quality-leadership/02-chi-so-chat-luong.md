# Bài 02: Chỉ số chất lượng và dashboard

Bài này trình bày cách xây một bộ chỉ số chất lượng ở cấp sản phẩm và cấp tổ chức: chọn metric có ý nghĩa thay vì metric phù phiếm, định nghĩa chặt từng metric (leakage, reopen rate, thời gian xử lý defect, flaky rate, change fail rate), nhận ra khi metric bị "chơi", và dựng dashboard cho lãnh đạo.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Bảy nhóm metric theo syllabus, công thức DDP, escape rate, reopen rate, flaky rate, phép thử vanity metric và bảng hành vi méo khi metric thành mục tiêu đã có ở [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md). Bài đó nhìn metric ở mức một release và một đội. Bài này nhìn ở mức nhiều release, nhiều đội, và người đọc là lãnh đạo kỹ thuật hoặc lãnh đạo sản phẩm. Ma trận leakage theo giai đoạn ở [Bài 01](01-phan-tich-defect-va-rca.md).

## Khái niệm chính

### Metric test và metric chất lượng

ISTQB CTFL v4.0, mục 5.3.1 tách metric thành bảy nhóm, trong đó có project progress, test progress, product quality, defect, risk, coverage, cost. Ở cấp lãnh đạo, câu hỏi đổi khác (nhận định):

| Cấp | Câu hỏi | Nhóm metric chính |
|---|---|---|
| Release | Release candidate này có đủ tốt để phát hành? | Test progress, coverage, defect mở, residual risk |
| Sản phẩm, theo quý | Chất lượng đang tốt lên hay xấu đi? Quy trình hở ở đâu? | Defect, product quality, leakage theo giai đoạn |
| Tổ chức | Đầu tư vào chất lượng có đáng không? Đội nào cần hỗ trợ? | Cost, độ ổn định khi phát hành, xu hướng |

### Đặc tính của một metric có ý nghĩa

Phép thử "nếu số này đổi, ta làm gì khác?" ở [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md#1-metric-hữu-ích-và-vanity-metric) là điều kiện cần. Ở cấp sản phẩm, một metric còn cần (nhận định):

| Đặc tính | Ý nghĩa | Metric thiếu đặc tính này |
|---|---|---|
| Gắn với quyết định | Có người dùng số này để quyết định đầu tư, ưu tiên, phát hành | "Số test case đã viết trong quý" |
| Định nghĩa chặt | Tử số, mẫu số, cửa sổ thời gian, nguồn dữ liệu được viết ra | "Tỉ lệ bug" không rõ chia cho gì |
| Có ngưỡng hành động | Vượt ngưỡng thì ai làm gì | Số được báo cáo nhưng không ai phản ứng |
| So được theo thời gian | Định nghĩa không đổi giữa các kỳ | Đổi cách tính giữa quý, xu hướng vô nghĩa |
| Có metric đối trọng | Một metric khác sẽ xấu đi nếu metric này bị tối ưu giả | Chỉ đo tốc độ, không đo độ ổn định |
| Ở đúng cấp | Đo đội hoặc sản phẩm, không đo cá nhân | "Số bug mỗi tester" |

### Định nghĩa các metric chất lượng thường dùng

Syllabus nêu tên một số metric nhưng không cho công thức; phần định nghĩa dưới đây là nhận định, trừ chỗ dẫn DORA.

| Metric | Định nghĩa | Đối trọng nên xem cùng |
|---|---|---|
| Escape rate theo severity | Defect severity cao phát hiện ở production trong 30 ngày sau release / tổng defect severity cao của release | Số defect tìm được trước release (nếu cả hai cùng giảm, có thể test ít đi chứ không phải chất lượng tốt lên) |
| Leakage theo giai đoạn | Xem [Bài 01](01-phan-tich-defect-va-rca.md#defect-leakage-theo-giai-đoạn) | Chi phí sửa theo giai đoạn phát hiện |
| Reopen rate | Defect mở lại ít nhất một lần / defect đóng trong kỳ | Thời gian xử lý defect (ép đóng nhanh thường làm reopen tăng) |
| Thời gian xử lý defect | Trung vị và phân vị 90 của khoảng từ lúc mở tới lúc đóng, tách theo severity | Reopen rate; số defect bị đóng là "không sửa" |
| Tuổi defect mở | Số defect mở lâu hơn N ngày, theo severity | Số defect hoãn sang release sau |
| Flaky rate | Test có kết quả khác nhau trên cùng code / tổng test tự động, trong cửa sổ cố định | Số test bị quarantine, thời gian pipeline |
| Change fail rate | Tỉ lệ deployment cần can thiệp ngay sau khi triển khai, thường dẫn tới rollback hoặc hotfix ([DORA](https://dora.dev/guides/dora-metrics-four-keys/)) | Deployment frequency |
| Failed deployment recovery time | Thời gian khôi phục sau một deployment hỏng cần can thiệp ngay ([DORA](https://dora.dev/guides/dora-metrics-four-keys/)) | Change fail rate |
| Deployment rework rate | Tỉ lệ deployment không theo kế hoạch, phát sinh do sự cố production ([DORA](https://dora.dev/guides/dora-metrics-four-keys/)) | Change fail rate |

Ghi chú về thời gian xử lý: dùng trung vị và phân vị 90, không dùng trung bình. Một defect treo 120 ngày kéo trung bình lên rất xa và che hình dạng thật của phân bố (nhận định).

```mermaid
flowchart LR
    E["Escape rate theo severity"] <-->|đối trọng| E2["Số defect tìm trước release"]
    R["Reopen rate"] <-->|đối trọng| R2["Thời gian xử lý defect"]
    F["Flaky rate"] <-->|đối trọng| F2["Số test bị quarantine"]
    C["Change fail rate"] <-->|đối trọng| C2["Deployment frequency"]
```

*Hình: Một số cặp metric và đối trọng lấy từ bảng trên; tối ưu giả một bên thì bên kia thường xấu đi.*

DORA chia các metric giao hàng phần mềm thành hai nhóm: throughput (change lead time, deployment frequency, failed deployment recovery time) và instability (change fail rate, deployment rework rate), và xem chúng vừa là chỉ báo sớm vừa là chỉ báo trễ ([DORA, Software delivery performance metrics](https://dora.dev/guides/dora-metrics-four-keys/)). Với QA, nhóm instability là cầu nối giữa chất lượng test và chất lượng phát hành.

### Chỉ báo sớm và chỉ báo trễ

| Loại | Đặc điểm | Ví dụ |
|---|---|---|
| Chỉ báo trễ | Đo kết quả đã xảy ra; khó chơi nhưng biết muộn | Escape rate, change fail rate, số sự cố production |
| Chỉ báo sớm | Đo điều kiện dẫn tới kết quả; biết sớm nhưng dễ chơi hơn | Leakage giai đoạn yêu cầu, tỉ lệ story có AC đủ biên, flaky rate, tuổi defect mở |

Dashboard tốt có cả hai: chỉ báo trễ để biết có vấn đề, chỉ báo sớm để biết sửa ở đâu (nhận định).

### Metric bị "chơi"

Định luật Goodhart thường được phát biểu: khi một thước đo trở thành mục tiêu, nó không còn là thước đo tốt (Wikipedia, *Goodhart's law*, nguồn thứ cấp). DORA liệt kê các bẫy khi dùng metric của họ, trong đó có: đặt metric làm mục tiêu (làm tăng khả năng đội "chơi" metric); chỉ dùng một metric duy nhất, trong khi nên có nhiều metric có độ căng với nhau; so sánh giữa các ứng dụng quá khác nhau; và biến metric thành cuộc thi giữa các đội ([DORA, Common pitfalls](https://dora.dev/guides/dora-metrics-four-keys/)).

Các mẫu "chơi" ở cấp tổ chức và dấu hiệu nhận ra (nhận định). Bảng hành vi méo ở cấp đội đã có ở [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md#2-metric-thay-đổi-hành-vi).

| Mẫu | Dấu hiệu trong dữ liệu |
|---|---|
| Đổi phân loại | Số "change request", "improvement", "không tái hiện được" tăng đúng lúc escape rate giảm |
| Hạ severity | Phân bố severity dịch về thấp trong khi số ticket hỗ trợ khách hàng không đổi |
| Đóng sớm | Thời gian xử lý giảm, reopen rate tăng |
| Gộp hoặc tách defect | Số defect mỗi report thay đổi bất thường; số defect trùng tăng |
| Né cửa sổ đo | Defect production được ghi vào ngày 31 sau release |
| Tắt test để giữ xanh | Pass rate tăng, số test chạy giảm; số test bị skip hoặc quarantine tăng |
| Lách cổng | Số lần bỏ qua cổng chất lượng (override) tăng gần cuối quý |

Cách chống: metric dùng để đặt câu hỏi chứ không để thưởng phạt; luôn xem metric theo cặp đối trọng; rà định kỳ một mẫu ngẫu nhiên dữ liệu thô (ví dụ 10 defect bị đóng là "không sửa"); đối chiếu với nguồn độc lập như ticket hỗ trợ khách hàng.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Lãnh đạo xin "một con số chất lượng"

**Tình huống minh họa.** Giám đốc kỹ thuật muốn một chỉ số chất lượng duy nhất cho mỗi sản phẩm, xếp hạng đỏ, vàng, xanh để họp hằng tháng.

Đánh đổi:

| Phương án | Được | Mất |
|---|---|---|
| Một chỉ số tổng hợp có trọng số | Dễ đọc, dễ so | Che nguyên nhân; trọng số tùy tiện; dễ bị tối ưu phần có trọng số lớn |
| Bộ 4–6 metric không tổng hợp | Trung thực, chỉ ra chỗ hở | Lãnh đạo phải đọc nhiều hơn |
| Màu tổng thể do người đánh giá, kèm 4–6 metric | Một tín hiệu nhanh, vẫn giữ chi tiết | Phụ thuộc phán đoán; cần lý do viết ra |

Senior thường chọn phương án ba: màu tổng do QA lead đánh giá với một câu lý do, dưới là bộ metric có xu hướng. Lý do: DORA cảnh báo bẫy "một metric duy nhất", và một chỉ số tổng hợp rất khó giải thích khi nó đổi màu.

### 2. So sánh giữa các đội

Lãnh đạo hay muốn đặt các đội cạnh nhau. Escape rate của đội ví điện tử 4% và của đội trang tin tức 12% không nói đội nào giỏi hơn: rủi ro, kiến trúc, tần suất phát hành khác nhau. DORA cũng cảnh báo so sánh các ứng dụng quá khác nhau và biến metric thành cuộc thi.

Cách trả lời: mỗi đội so với chính mình theo thời gian; nếu buộc phải xem cạnh nhau thì chỉ hiển thị xu hướng (tốt lên, đi ngang, xấu đi), không xếp hạng.

### 3. Metric lộ ra lúc bị "chơi"

**Tình huống minh họa.** Ban lãnh đạo đặt mục tiêu "escape rate dưới 5% trước cuối năm", gắn với đánh giá hiệu suất. Hai quý sau, escape rate giảm từ 9% xuống 4%. Số ticket hỗ trợ khách hàng về lỗi không đổi; số defect production bị phân loại "change request" tăng gấp ba.

Phân tích: mục tiêu gắn với đánh giá cá nhân tạo động cơ đổi phân loại. Dữ liệu đối trọng (ticket hỗ trợ) lộ ra ngay.

Hành động của senior:
- Báo lãnh đạo bằng dữ liệu: hai đường đặt cạnh nhau, không nêu tên người.
- Đề xuất bỏ gắn metric với đánh giá cá nhân, giữ làm metric quan sát.
- Thêm metric đối trọng vào dashboard: số defect production theo mọi phân loại, số ticket hỗ trợ về lỗi.
- Đặt quy tắc phân loại rõ, triage có người ngoài đội phát triển tham gia.

Đánh đổi: nói ra có thể làm lãnh đạo và vài đội phật ý; không nói thì dashboard mất giá trị và quyết định đầu tư sai.

### 4. Bắt đầu nhỏ

Dashboard 30 biểu đồ không ai đọc. Bắt đầu với 4–6 metric trả lời được câu hỏi lãnh đạo đang có, chạy ba tháng, bỏ metric không ai dùng, thêm metric khi có câu hỏi mới. Mỗi metric có một thẻ định nghĩa (xem ví dụ) để mọi người đọc cùng một nghĩa.

### 5. Chi phí thu thập

Metric cần dữ liệu mà người ta phải nhập tay (nơi sinh ra defect, nguyên nhân lọt) sẽ thiếu và sai nếu chi phí nhập cao. Ưu tiên metric lấy tự động từ công cụ (tracker, CI, hệ thống triển khai). Với metric cần nhập tay, giới hạn số giá trị và rà trong triage.

## Ví dụ thực tế

Bối cảnh giả định: sản phẩm "Chợ Nhanh", 3 đội phát triển, phát hành hai tuần một lần. Dashboard chất lượng hằng tháng gửi giám đốc kỹ thuật và giám đốc sản phẩm.

### Thẻ định nghĩa metric (mẫu cho một metric)

| Trường | Nội dung |
|---|---|
| Tên | Escape rate severity cao |
| Câu hỏi trả lời | Lỗi nghiêm trọng lọt tới khách hàng nhiều hay ít, và đang tốt lên hay xấu đi? |
| Công thức | Defect severity 1–2 phát hiện ở production trong 30 ngày sau release / tổng defect severity 1–2 của release |
| Nguồn dữ liệu | Tracker, trường "phát hiện ở", "release", "severity"; lọc tự động |
| Cửa sổ | Theo release; hiển thị 6 release gần nhất |
| Ngưỡng hành động | Hai release liên tiếp trên 10% thì mở phân tích theo tập ([Bài 01](01-phan-tich-defect-va-rca.md)) |
| Đối trọng | Số defect severity 1–2 tìm trước release; số ticket hỗ trợ về lỗi |
| Người sở hữu | QA lead sản phẩm |
| Không dùng cho | Đánh giá cá nhân, so sánh giữa sản phẩm khác loại |

### Dashboard tháng (một trang)

**Tổng quan: Vàng.** Lý do: change fail rate tăng hai release liền do lỗi cấu hình; chất lượng chức năng ổn định.

| Metric | 4 release trước → nay | Xu hướng | Ghi chú và hành động |
|---|---|---|---|
| Escape rate severity cao | 12% → 9% → 8% → 7% | Tốt lên | Hiệu quả của danh sách câu hỏi biên từ RCA release 3.4 |
| Leakage giai đoạn yêu cầu | 78% → 70% → 61% → 58% | Tốt lên | Tester tham gia đủ refinement epic rủi ro cao |
| Reopen rate | 6% → 7% → 6% → 6% | Đi ngang | Không cần hành động |
| Thời gian xử lý defect sev 1–2 (trung vị / P90) | 2 / 6 ngày → 2 / 5 → 3 / 9 → 3 / 11 ngày | Xấu đi ở P90 | 4 defect tích hợp đối tác thanh toán treo; cần lãnh đạo hỗ trợ làm việc với đối tác |
| Change fail rate | 5% → 4% → 10% → 14% | Xấu đi | 3/4 lần hỏng do khác biệt cấu hình; action item đang làm, hạn sprint 24 |
| Flaky rate regression | 3,1% → 2,4% → 1,8% → 1,5% | Tốt lên | Quarantine có hạn đang chạy ([test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md)) |

```mermaid
xychart-beta
    title "Change fail rate qua 4 kỳ (%)"
    x-axis ["Kỳ 1", "Kỳ 2", "Kỳ 3", "Nay"]
    y-axis "Phần trăm" 0 --> 16
    bar [5, 4, 10, 14]
    line [5, 4, 10, 14]
```

*Hình: Change fail rate trong dashboard trên, metric khiến tổng quan chuyển sang Vàng; số liệu giả định của ví dụ.*

**Quyết định cần lãnh đạo:** hỗ trợ escalation với đối tác thanh toán về 4 defect treo quá 9 ngày.

**Đối trọng đã kiểm:** ticket hỗ trợ về lỗi giảm 15%, khớp với escape rate giảm; số defect phân loại "change request" không đổi.

### Cách trình bày trong 5 phút họp

1. Màu tổng và một câu lý do.
2. Hai metric xấu đi và hành động đang làm.
3. Một quyết định cần lãnh đạo.
4. Một điểm tốt lên và nguyên nhân (để lãnh đạo thấy đầu tư nào có hiệu quả).

## Lỗi hay gặp / hiểu nhầm

- **Lặp lại báo cáo release ở cấp lãnh đạo.** Lãnh đạo cần xu hướng và quyết định, không cần số case đã chạy.
- **Metric không có định nghĩa viết ra.** Mỗi người hiểu một kiểu; đổi người tính là đổi số.
- **Dùng trung bình cho thời gian xử lý.** Vài defect treo lâu làm số vô nghĩa.
- **Một metric không đối trọng.** Đo tốc độ mà không đo độ ổn định, đo escape rate mà không đo số defect tìm trước release.
- **Gắn metric với đánh giá cá nhân.** Mời gọi đổi phân loại và làm méo dữ liệu.
- **Xếp hạng các đội khác loại.** Kết luận sai và tạo cạnh tranh không lành mạnh.
- **Dashboard quá nhiều biểu đồ.** Không ai đọc; tín hiệu thật bị chìm.
- **Không có ngưỡng hành động.** Số xấu đi ba tháng mà không ai phản ứng.

## Câu hỏi tự kiểm

1. Giám đốc muốn đặt mục tiêu "reopen rate dưới 3%" cho mọi đội và đưa vào đánh giá cuối năm. Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Đồng ý với mục đích (giảm sửa lỗi không đạt) nhưng đề xuất đổi cách dùng. Gắn metric với đánh giá cá nhân sẽ kéo theo hành vi méo: không mở lại mà tạo defect mới, hoặc xác minh qua loa. DORA cũng nêu bẫy đặt metric làm mục tiêu.

Đề xuất: giữ reopen rate là metric quan sát, xem cùng thời gian xử lý và số defect trùng; đặt ngưỡng hành động (vượt 8% hai sprint thì phân tích) thay vì mục tiêu. Đánh đổi: lãnh đạo mất một con số "cam kết" dễ quản lý; đổi lại dữ liệu còn trung thực để ra quyết định.

</details>

2. Escape rate của sản phẩm giảm từ 10% xuống 3% trong một quý. Mọi người vui. Bạn kiểm tra gì trước khi báo cáo đây là thành công?

<details><summary>Đáp án gợi ý</summary>

Kiểm các đối trọng và dấu hiệu "chơi":
- Số defect tìm trước release có giảm theo không (có thể test ít đi, hoặc release nhỏ đi).
- Số defect production bị phân loại khác (change request, không tái hiện được) có tăng không.
- Ticket hỗ trợ khách hàng về lỗi có giảm tương ứng không.
- Định nghĩa hoặc cửa sổ đo có đổi giữa kỳ không.
- Số release và kích thước release có đổi không.

Nếu các đối trọng khớp thì báo thành công kèm nguyên nhân. Đánh đổi: kiểm tốn vài giờ và có thể làm mất niềm vui; báo sai thì lãnh đạo nhân rộng một "thành công" không có thật.

</details>

3. Lãnh đạo yêu cầu dashboard xếp hạng 5 đội theo escape rate. Một đội làm ví điện tử, một đội làm trang tin tức nội bộ. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Giải thích bằng ví dụ cụ thể: rủi ro, kiến trúc, tần suất phát hành khác nhau làm con số không so được. DORA cảnh báo so sánh các ứng dụng quá khác nhau và biến metric thành cuộc thi.

Đề xuất thay thế: mỗi đội một hàng, hiển thị xu hướng so với chính mình; đánh dấu đội nào xấu đi để hỗ trợ. Đánh đổi: lãnh đạo mất bảng xếp hạng dễ đọc; nếu vẫn muốn so, chỉ so các đội cùng loại sản phẩm và cùng định nghĩa.

</details>

4. Thời gian xử lý defect trung bình là 9 ngày, nhưng developer nói phần lớn bug được sửa trong 2 ngày. Phân tích nguyên nhân chênh lệch và cách trình bày lại.

<details><summary>Đáp án gợi ý</summary>

Phân bố lệch: vài defect treo rất lâu (chờ đối tác, bị hoãn nhưng không đổi trạng thái) kéo trung bình lên. Developer nhìn trung vị, báo cáo nhìn trung bình; cả hai đúng nhưng nói về hai điều khác nhau.

Trình bày lại: trung vị và P90, tách theo severity; danh sách các defect treo lâu nhất với lý do. Tách riêng defect "hoãn" bằng trạng thái riêng. Đánh đổi: thêm một con số làm báo cáo dài hơn một chút; đổi lại hết tranh cãi và lộ ra nhóm defect treo cần escalation.

</details>

5. Bạn mới về làm QA lead cho một sản phẩm có dashboard 28 biểu đồ, không ai đọc. Bạn làm gì trong tháng đầu?

<details><summary>Đáp án gợi ý</summary>

Hỏi người đọc (giám đốc kỹ thuật, giám đốc sản phẩm, tech lead) họ đang cần quyết định gì. Chọn 4–6 metric trả lời các câu hỏi đó, mỗi metric một thẻ định nghĩa có ngưỡng hành động và đối trọng. Giữ dashboard cũ chạy song song một tháng, rồi tắt các biểu đồ không ai hỏi tới.

Đánh đổi: bỏ biểu đồ có thể làm người từng xây nó phật ý; giữ tất cả thì tín hiệu thật tiếp tục bị chìm. Nói rõ biểu đồ bị bỏ vẫn có thể khôi phục khi có câu hỏi cần nó.

</details>

6. Change fail rate tăng từ 4% lên 14% trong hai release, trong khi mọi metric test đều tốt. Bạn giải thích với lãnh đạo thế nào và đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Metric test đo chất lượng của thứ được test; change fail rate đo cả những gì nằm ngoài phạm vi test: cấu hình, hạ tầng, quy trình triển khai, khác biệt môi trường. Đây là dấu hiệu lớp hở nằm sau giai đoạn test.

Đề xuất: phân tích các deployment hỏng theo nguyên nhân (theo [Bài 01](01-phan-tich-defect-va-rca.md)); nếu do cấu hình thì đưa kiểm tra cấu hình vào pipeline, thêm smoke test sau triển khai. Đánh đổi: QA có thể bị nói là "không phải việc của QA"; nhưng chất lượng người dùng nhận được mới là mục tiêu, và lãnh đạo cần thấy bức tranh đầy đủ.

</details>

7. Để đo leakage theo giai đoạn, bạn cần developer điền "nơi sinh ra" cho mọi defect. Sau một tháng, 60% defect bỏ trống trường này. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Tìm nguyên nhân trước khi ép: trường có quá nhiều giá trị, đặt ở chỗ khó thấy, hay người điền không thấy lợi ích? Giảm chi phí: ít giá trị, bắt buộc khi đóng, gợi ý mặc định theo loại defect. Cho thấy lợi ích: chia sẻ ma trận đầu tiên và một quyết định đã được đưa ra từ nó.

Trong lúc chờ, không báo metric từ dữ liệu thiếu 60% như thể đầy đủ; ghi rõ độ phủ dữ liệu. Đánh đổi: chậm có metric vài tuần; báo số từ dữ liệu thiếu thì dẫn tới kết luận sai.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 5.3.1: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- DORA, *DORA's software delivery performance metrics* (định nghĩa throughput và instability, chỉ báo sớm và trễ, các bẫy khi dùng metric): https://dora.dev/guides/dora-metrics-four-keys/
- Wikipedia, *Goodhart's law* (nguồn thứ cấp, dùng cho cách phát biểu định luật): https://en.wikipedia.org/wiki/Goodhart%27s_law
- Metric và bảng hành vi méo ở cấp đội trong repo: [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md)
- Đặc tính metric có ý nghĩa, định nghĩa metric (trừ chỗ dẫn DORA), mẫu "chơi" và dấu hiệu, thẻ định nghĩa, số liệu dashboard: nhận định.
