# Bài 02: Phân vùng tương đương và giá trị biên nâng cao

Bài này đi sâu vào equivalence partitioning (EP) và boundary value analysis (BVA) ở những chỗ bài tập cơ bản bỏ qua: nhiều input, trường phụ thuộc nhau, ngày giờ, tiền tệ và làm tròn, chuỗi ký tự, cách đưa partition không hợp lệ vào test case, và khi nào chọn BVA 2-value hay 3-value.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Bài luyện nền tảng cho EP và BVA một input có ở [Kata 01](../test-design-katas/kata-01-phan-vung-tuong-duong-gia-tri-bien.md); bài này không lặp lại phần đó.

## Khái niệm chính

### Nhắc lại những điểm syllabus nói rõ

ISTQB CTFL v4.0.1, mục 4.2.1 và 4.2.2:

| Điểm | Nội dung | Mục |
|---|---|---|
| Phạm vi của partition | Mọi phần tử dữ liệu liên quan đến test object: input, output, cấu hình, giá trị nội bộ, giá trị thời gian, tham số giao diện | 4.2.1 |
| Tính chất | Partition liên tục hoặc rời rạc, có thứ tự hoặc không, hữu hạn hoặc vô hạn; không chồng lấn, không rỗng | 4.2.1 |
| Valid và invalid | Định nghĩa "hợp lệ" khác nhau giữa các đội: giá trị được xử lý, hoặc giá trị mà đặc tả định nghĩa cách xử lý | 4.2.1 |
| Coverage EP | Số partition đã chạy (kể cả invalid) chia tổng số partition đã xác định | 4.2.1 |
| Nhiều tập partition | Each Choice coverage: mỗi partition của mỗi tập được chạy ít nhất một lần; không xét tổ hợp | 4.2.1 |
| Điều kiện dùng BVA | Chỉ cho partition có thứ tự | 4.2.2 |
| 2-value BVA | Mỗi giá trị biên có 2 coverage item: chính nó và láng giềng gần nhất ở partition kề | 4.2.2 |
| 3-value BVA | Mỗi giá trị biên có 3 coverage item: chính nó và cả hai láng giềng | 4.2.2 |
| Defect điển hình | Ranh giới bị đặt lệch lên hoặc xuống, hoặc bị bỏ sót | 4.2.2 |

Syllabus cảnh báo: với test item đơn giản thì EP dễ, nhưng trên thực tế hiểu được hệ thống xử lý các giá trị khác nhau ra sao thường phức tạp, nên phải phân vùng cẩn thận (mục 4.2.1). Phần còn lại của bài là những chỗ phức tạp đó.

### Nhiều input: Each Choice và hơn thế

Với nhiều trường, Each Choice là mức tối thiểu syllabus nêu. Cách ghép partition thành test case (nhận định):

| Chiến lược | Số case | Khi nào dùng |
|---|---|---|
| Each Choice: ghép các partition hợp lệ vào cùng case, mỗi partition invalid một case riêng | Ít nhất bằng số partition hợp lệ lớn nhất của một trường, cộng số partition invalid | Các trường độc lập, xử lý không tương tác |
| Pairwise | Vừa phải | Nghi có tương tác giữa hai trường ([Bài 05](05-pairwise-va-to-hop.md)) |
| Decision table | Theo số quy tắc | Tổ hợp điều kiện cho kết quả khác nhau ([Bài 03](03-bang-quyet-dinh-va-cay-phan-loai.md)) |

### Partition invalid: mỗi case một partition

Nhận định (thực hành phổ biến, không có trong CTFL dưới dạng quy tắc cho EP): mỗi test case chỉ chứa một giá trị thuộc partition invalid; các trường còn lại lấy giá trị hợp lệ.

Lý do: nếu một case chứa hai giá trị invalid, hệ thống có thể dừng ở lỗi đầu tiên và không bao giờ kiểm trường thứ hai. Tài liệu của công cụ PICT gọi hiện tượng này là input masking (nguồn ở cuối bài). Đây cũng chính là defect masking mà syllabus nêu ở state transition testing: một defect ngăn việc phát hiện defect khác, nên mỗi test case chỉ thử một transition invalid (mục 4.2.4). Cùng lý lẽ áp dụng cho partition invalid.

Ngoại lệ hợp lý: khi chính tổ hợp invalid là điều cần kiểm (ví dụ form phải hiển thị đồng thời tất cả lỗi), thì thêm một case có nhiều lỗi, ngoài các case một lỗi.

### Trường phụ thuộc nhau

Khi ranh giới của trường này phụ thuộc giá trị trường khác, phân vùng trên quan hệ, không phải trên từng trường riêng lẻ.

| Quan hệ | Phân vùng sai | Phân vùng đúng hơn (nhận định) |
|---|---|---|
| Ngày trả phòng sau ngày nhận phòng | Phân vùng riêng từng ngày | Phân vùng trên hiệu số: ≤ 0 đêm (invalid), 1 đêm (biên), 2–30 đêm, > 30 đêm |
| Số lượng mua ≤ tồn kho | 1–50 cố định | Biên động: tồn kho − 1, tồn kho, tồn kho + 1; thêm tồn kho = 0 |
| Giá khuyến mãi < giá gốc | Phân vùng giá khuyến mãi theo khoảng cố định | Biên trên tỉ lệ hoặc hiệu: bằng giá gốc, thấp hơn 1 đơn vị nhỏ nhất |
| Trường bắt buộc khi chọn "Xuất hóa đơn công ty" | Kiểm mã số thuế độc lập | Phân vùng theo cặp (có chọn, không chọn) × (trống, sai định dạng, đúng) |

### Ngày và giờ

| Khía cạnh | Câu hỏi và giá trị cần thử |
|---|---|
| Độ phân giải | Biên tính theo ngày, giây hay mili giây? Biên cuối ngày là 23:59:59 nếu độ phân giải là giây, hoặc 23:59:59.999 nếu là mili giây; láng giềng phía sau luôn là 00:00:00 (00:00:00.000) ngày kế |
| Biên bao gồm hay loại trừ | "Đến hết ngày 31/12" là 31/12 23:59:59 hay trước 31/12 00:00? |
| Cuối tháng, năm nhuận | 28, 29/2 năm nhuận, 30, 31; "cùng ngày tháng sau" của 31/1 là ngày nào? |
| Múi giờ | Server lưu UTC, người dùng ở UTC+7: đơn lúc 06:30 sáng 01/01 giờ Việt Nam là 23:30 ngày 31/12 UTC |
| Giờ mùa hè (DST) | Với thị trường có DST: một giờ bị lặp hoặc bị mất trong ngày chuyển giờ |
| Thời điểm xét | Hạn xét lúc thêm vào giỏ, lúc đặt hàng hay lúc thanh toán xong? |
| Đồng hồ môi trường test | Có chỉnh được thời gian hệ thống không? Không chỉnh được thì không test được biên thời gian |

### Tiền tệ và làm tròn

| Khía cạnh | Câu hỏi và giá trị cần thử |
|---|---|
| Đơn vị nhỏ nhất | VND thường dùng số nguyên đồng; USD có 2 chữ số thập phân. Láng giềng của biên là biên ± một đơn vị nhỏ nhất |
| Quy tắc làm tròn | Xuống, lên, gần nhất, hay làm tròn kiểu ngân hàng (half-even)? Thử giá trị có phần lẻ đúng bằng 0,5 |
| Thứ tự làm tròn | Làm tròn từng dòng rồi cộng, hay cộng rồi mới làm tròn? Ba dòng 33.333,33 cho hai kết quả khác nhau |
| Chia tiền | Chia 100.000 đ cho 3 người: tổng các phần có bằng 100.000 đ không? |
| Ngưỡng sau làm tròn | Phí miễn khi đơn ≥ 300.000 đ: so sánh trước hay sau làm tròn, trước hay sau giảm giá? |
| Biểu diễn số thực | Phép tính dấu phẩy động có thể ra 0,30000000000000004; kiểm giá trị hiển thị và giá trị lưu |

### Chuỗi ký tự

| Khía cạnh | Câu hỏi và giá trị cần thử |
|---|---|
| Đơn vị đo độ dài | Ký tự người dùng thấy, code point, UTF-16 code unit hay byte? Trong JavaScript, `length` đếm UTF-16 code unit, nên một emoji như 😀 có độ dài 2 |
| Tiếng Việt và chuẩn hóa | "ế" có thể là 1 code point (dạng dựng sẵn, NFC) hoặc 3 code point (e + dấu mũ + dấu sắc, NFD). Cùng chữ nhìn giống nhau nhưng độ dài và so sánh chuỗi khác nhau nếu hệ thống không chuẩn hóa |
| Byte trong database | Cột giới hạn theo byte: 50 chữ tiếng Việt có dấu chiếm nhiều hơn 50 byte ở UTF-8 |
| Khoảng trắng | Đầu, cuối, giữa liên tiếp; chỉ toàn khoảng trắng; non-breaking space; zero-width space; tab, xuống dòng |
| Rỗng | Chuỗi rỗng, chỉ khoảng trắng, không gửi trường (null) là ba partition khác nhau với API |
| Hoa thường | So sánh mã, email có phân biệt hoa thường không? |

Biên độ dài chỉ có nghĩa khi đã chốt đơn vị đo. "Tên tối đa 50 ký tự" cần câu hỏi: 50 theo đơn vị nào, đếm trước hay sau khi cắt khoảng trắng.

### BVA 2-value và 3-value: đánh đổi

Syllabus (mục 4.2.2): 3-value chặt hơn 2-value vì có thể phát hiện defect mà 2-value bỏ sót. Ví dụ của syllabus: điều kiện đúng là `x ≤ 10` nhưng bị cài thành `x = 10`; dữ liệu 2-value (10, 11) không phát hiện được, còn x = 9 của 3-value nhiều khả năng phát hiện.

| Tiêu chí | 2-value | 3-value |
|---|---|---|
| Coverage item mỗi giá trị biên | 2 | 3 (một số trùng nhau giữa hai biên kề) |
| Phát hiện ranh giới bị dời | Có | Có |
| Phát hiện toán tử sai kiểu `≤` thành `=` | Không chắc | Nhiều khả năng |
| Chi phí | Thấp | Cao hơn, đặc biệt khi mỗi case cần dữ liệu đắt (tạo đơn, đổi đồng hồ) |
| Hợp khi (nhận định) | Biên ít rủi ro, case đắt, đã có unit test cho logic so sánh | Biên liên quan tiền, pháp lý, an toàn; không có unit test; code viết lại |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Biên bị đặt ở tầng khác với nơi bạn test

**Tình huống minh họa.** Ô nhập tên người nhận chặn ở 50 ký tự trên giao diện. Test qua giao diện 49, 50, 51 đều đúng. Ba tuần sau, ứng dụng mobile gọi thẳng API gửi tên 80 ký tự, database cắt còn 50 mà không báo lỗi, phiếu giao hàng in tên bị cụt.

Một biên có thể được cài ở ba nơi: giao diện, API, database. Senior hỏi "biên này được kiểm ở đâu?" và test biên ở tầng thấp nhất mà người dùng hoặc hệ thống khác có thể chạm tới, thường là API. Biên trên giao diện chỉ là lớp tiện dụng.

### 2. Lệch múi giờ ở biên hạn khuyến mãi

**Tình huống minh họa.** Chương trình "giảm giá đến hết 30/11". Server lưu và so sánh theo UTC. Khách đặt hàng lúc 06:30 sáng 01/12 giờ Việt Nam (tức 23:30 ngày 30/11 UTC) vẫn được giảm; khách khiếu nại ngược lại vào tối 30/11 giờ Việt Nam thì không thấy vấn đề. Lỗi chỉ lộ ra khi đối soát.

Bộ test chỉ dùng dữ liệu ngày, không có giờ, nên không có case ở biên giờ. Senior luôn thêm cặp case biên theo giờ địa phương của người dùng (23:59:59 và 00:00:00) và hỏi rõ "hết ngày theo giờ nào".

### 3. Không làm 3-value cho mọi biên

**Tình huống minh họa.** Một tester làm 3-value cho tất cả 40 biên của màn hình cấu hình, tốn hai ngày; trong khi biên phí phạt trễ hạn (tiền thật của khách) chỉ được thử một lần vì hết thời gian.

Senior chọn độ chặt theo rủi ro: 3-value cho biên tính tiền, giới hạn pháp lý, quyền truy cập; 2-value cho biên hiển thị hoặc cấu hình nội bộ. Nếu developer đã có unit test cho phép so sánh, tester có thể hạ xuống 2-value ở tầng hệ thống.

### 4. Partition theo output

Nhiều người chỉ phân vùng input. Syllabus nêu partition áp dụng cho cả output (mục 4.2.1). Với bảng phí, mỗi mức phí đầu ra là một partition; nếu có mức phí không có case nào tạo ra, đó là lỗ hổng coverage, dù input đã đủ partition.

## Ví dụ: form "Đặt lịch giao hàng"

Bối cảnh giả định: Shop A cho khách đặt lịch giao hàng cồng kềnh.

| Trường | Quy tắc (đã hỏi rõ với PO) |
|---|---|
| Số lượng | Số nguyên 1–20, và không vượt tồn kho hiện tại |
| Ngày giao | Từ ngày mai đến 14 ngày kể từ hôm nay, theo giờ Việt Nam |
| Tên người nhận | 2–50 ký tự người dùng thấy, sau khi cắt khoảng trắng đầu cuối; lưu dạng NFC |
| Phí giao | Đơn ≥ 2.000.000 đ: miễn phí; dưới mức: 150.000 đ |

### Partition và giá trị biên

Giả sử hôm nay là 10/03/2027, tồn kho sản phẩm là 8.

| Trường | Partition | Loại | Giá trị biên (2-value) |
|---|---|---|---|
| Số lượng | ≤ 0 | Invalid | 0 |
| | 1 đến min(20, tồn kho) = 1–8 | Valid | 1; 8 |
| | > tồn kho (9–20, vẫn ≤ 20) | Invalid theo tồn kho | 9 |
| | > 20 | Invalid theo giới hạn cứng | 21 (chỉ test được khi tồn kho > 20, dùng sản phẩm khác) |
| | Không phải số nguyên ("2,5", "abc") | Invalid | |
| Ngày giao (hiệu số so với hôm nay) | ≤ 0 (hôm nay hoặc quá khứ) | Invalid | 0 (10/03) |
| | 1–14 | Valid | 1 (11/03); 14 (24/03) |
| | > 14 | Invalid | 15 (25/03) |
| Tên (sau khi cắt) | < 2 | Invalid | 1 |
| | 2–50 | Valid | 2; 50 |
| | > 50 | Invalid | 51 |
| | Chỉ khoảng trắng | Invalid (thành rỗng sau khi cắt) | |
| Phí (output) | Tạm tính < 2.000.000 | 150.000 đ | 1.999.999 |
| | Tạm tính ≥ 2.000.000 | 0 đ | 2.000.000 |

Hai điểm cần chú ý: biên của số lượng là biên động (phụ thuộc tồn kho), và biên ngày tính trên hiệu số so với "hôm nay" chứ không phải ngày cố định.

```mermaid
flowchart LR
    subgraph I1["Invalid: ≤ 0 ngày"]
        a0["0 = 10/03"]
    end
    subgraph V["Valid: 1 đến 14 ngày"]
        a1["1 = 11/03"] ~~~ a14["14 = 24/03"]
    end
    subgraph I2["Invalid: > 14 ngày"]
        a15["15 = 25/03"]
    end
    a0 <-->|biên dưới| a1
    a14 <-->|biên trên| a15
```

*Hình: Ba partition của trường Ngày giao, tính trên hiệu số so với hôm nay (10/03/2027), và bốn giá trị 2-value BVA ở hai biên.*

### Test case

| ID | Số lượng | Ngày giao | Tên | Tạm tính | Expected | Phủ |
|---|---|---|---|---|---|---|
| TC-01 | 1 | 11/03 | "An" (2) | 1.999.999 | Đặt thành công, phí 150.000 | SL biên dưới, ngày biên dưới, tên biên dưới, phí mức 1 |
| TC-02 | 8 | 24/03 | 50 ký tự có dấu, ví dụ lặp "Nguyễn Thị Ánh..." | 2.000.000 | Thành công, phí 0, tên lưu đủ 50 ký tự | SL = tồn kho, ngày biên trên, tên biên trên, phí mức 2 |
| TC-03 | 0 | 11/03 | "An" | 500.000 | Báo lỗi số lượng | SL invalid ≤ 0 |
| TC-04 | 9 | 11/03 | "An" | 500.000 | Báo vượt tồn kho | SL > tồn kho |
| TC-05 | "2,5" | 11/03 | "An" | 500.000 | Báo lỗi định dạng | SL không nguyên |
| TC-06 | 1 | 10/03 | "An" | 500.000 | Báo ngày không hợp lệ | Ngày = hôm nay |
| TC-07 | 1 | 25/03 | "An" | 500.000 | Báo quá 14 ngày | Ngày > 14 |
| TC-08 | 1 | 11/03 | "A" | 500.000 | Báo tên quá ngắn | Tên < 2 |
| TC-09 | 1 | 11/03 | 51 ký tự | 500.000 | Báo tên quá dài | Tên > 50 |
| TC-10 | 1 | 11/03 | "   " | 500.000 | Báo thiếu tên | Chỉ khoảng trắng |
| TC-11 | 1 | 11/03 | "  An  " | 500.000 | Thành công, lưu "An" | Cắt khoảng trắng |
| TC-12 | 1 | 11/03 | 50 ký tự tiếng Việt nhập ở dạng NFD | 500.000 | Thành công, lưu NFC, không bị tính quá 50 | Chuẩn hóa Unicode |

Nhận xét:

- TC-01 và TC-02 gom nhiều partition hợp lệ, đúng tinh thần Each Choice (mục 4.2.1).
- TC-03 đến TC-10 mỗi case chỉ một giá trị invalid; các trường khác hợp lệ.
- TC-12 là case từ error guessing ([Bài 06](06-ky-thuat-dua-tren-kinh-nghiem.md)): tiếng Việt gõ bằng một số bộ gõ hoặc dán từ nguồn khác có thể ở dạng tổ hợp.
- Biên "> 20" cần sản phẩm có tồn kho lớn hơn 20; nếu không có dữ liệu như vậy trên môi trường test thì ghi rõ là chưa phủ, không coi như đã phủ.

Muốn nâng lên 3-value cho số lượng (rủi ro bán vượt tồn kho), thêm 2 và 7 (láng giềng trong partition hợp lệ). Biên phí có thể thêm 2.000.001.

## Lỗi hay gặp

- **Phân vùng từng trường khi biên phụ thuộc trường khác.** Bỏ sót biên động như tồn kho, khoảng giữa hai ngày.
- **Gộp nhiều giá trị invalid vào một case.** Lỗi đầu tiên che lỗi sau (defect masking, cùng lý lẽ mục 4.2.4).
- **Chọn láng giềng sai bước.** Láng giềng của 200.000 đ là 199.999 đ chỉ khi đơn vị nhỏ nhất là 1 đ; với giá luôn là bội số 1.000 đ, cần hỏi hệ thống có chấp nhận giá trị lẻ không.
- **Dùng BVA cho partition không có thứ tự.** Phương thức thanh toán, loại khách không có biên (mục 4.2.2).
- **Biên độ dài không rõ đơn vị.** 50 ký tự, 50 code unit và 50 byte là ba biên khác nhau.
- **Chỉ thử ngày, không thử giờ và múi giờ.** Lỗi hạn khuyến mãi thường nằm ở giờ, không ở ngày.
- **Không phân vùng output.** Một mức phí hoặc một thông báo lỗi không bao giờ được tạo ra trong bộ test.
- **Coi partition đã phủ khi môi trường không có dữ liệu.** Ghi rõ partition chưa phủ và lý do.

## Câu hỏi tự kiểm

1. Form có 6 trường, mỗi trường có 1 partition hợp lệ và 2 partition invalid. Đồng nghiệp viết 2 case: một case toàn giá trị hợp lệ, một case toàn giá trị invalid, và nói đã đạt 100% coverage EP. Đúng không, và có vấn đề gì?

<details><summary>Đáp án gợi ý</summary>

Về con số thì chưa: 6 trường × 2 partition invalid = 12 partition invalid; một case chỉ chứa được một giá trị mỗi trường nên chỉ phủ 6 trong 12. Coverage là 12/18 ≈ 67% (mục 4.2.1).

Kể cả khi đủ partition, case toàn invalid gặp defect masking: hệ thống dừng ở lỗi đầu tiên, các trường sau không được kiểm. Cách đúng: 1 case hợp lệ và 12 case, mỗi case một giá trị invalid. Nếu cần kiểm hiển thị nhiều lỗi cùng lúc, thêm một case riêng cho yêu cầu đó.

</details>

2. Khuyến mãi "đến hết 31/12". Server lưu thời gian UTC, khách ở Việt Nam. Bạn chọn giá trị biên nào và cần hỏi gì trước?

<details><summary>Đáp án gợi ý</summary>

Hỏi trước:
- "Hết 31/12" theo giờ nào (Việt Nam hay UTC)?
- Xét tại thời điểm nào (thêm vào giỏ, đặt hàng, thanh toán xong)?
- Độ phân giải là giây hay mili giây?

Nếu PO chốt giờ Việt Nam, độ phân giải giây, xét lúc đặt hàng: biên là 31/12 23:59:59 (+07:00) và 01/01 00:00:00 (+07:00), tương ứng 16:59:59 và 17:00:00 ngày 31/12 UTC. Thêm case với đơn tạo trước hạn nhưng thanh toán sau hạn để kiểm "thời điểm xét". Điều kiện tiên quyết: môi trường test phải chỉnh được đồng hồ; nếu không, ghi rõ rủi ro chưa phủ.

</details>

3. Trường "Họ tên" tối đa 50 ký tự. Database dùng cột giới hạn 50 byte, UTF-8. Bạn thiết kế giá trị biên thế nào?

<details><summary>Đáp án gợi ý</summary>

Có ít nhất hai biên khác đơn vị: 50 ký tự (yêu cầu) và 50 byte (lưu trữ). Chữ tiếng Việt có dấu chiếm 2–3 byte ở UTF-8, nên 50 ký tự có dấu vượt 50 byte; đây là defect thiết kế, nên báo ngay từ khi đọc đặc tả.

Giá trị thử: 50 ký tự không dấu (50 byte); 50 ký tự có dấu (nhiều hơn 50 byte); 49, 51 ký tự; tên có emoji nếu cho phép; tên nhập ở dạng NFD. Kiểm cả ba tầng: giao diện chặn gì, API trả gì, database lưu gì (có cắt âm thầm không).

</details>

4. Biên "đơn ≥ 2.000.000 đ được miễn phí giao". Giá sản phẩm trong hệ thống luôn là bội số của 1.000 đ. Láng giềng của 2.000.000 là 1.999.999 hay 1.999.000?

<details><summary>Đáp án gợi ý</summary>

Phụ thuộc vào miền giá trị thật của tạm tính. Nếu tạm tính có thể lẻ (giảm theo %, phí lẻ), láng giềng là 1.999.999. Nếu mọi con đường đều cho bội số 1.000 đ, giá trị 1.999.999 không thể xảy ra qua giao diện; láng giềng thực tế là 1.999.000.

Senior làm cả hai việc: hỏi developer tạm tính có thể có giá trị lẻ không (giảm %, voucher), và nếu có thì tạo dữ liệu cho 1.999.999 qua voucher hoặc qua API. Ranh giới bị đặt lệch (`>` thay vì `≥`) là defect điển hình của BVA (mục 4.2.2), nên ít nhất cặp 2.000.000 và giá trị lẻ ngay dưới phải có.

</details>

5. Thời gian còn lại chỉ đủ chạy 15 case cho màn hình có 12 biên. Bạn chọn 2-value hay 3-value?

<details><summary>Đáp án gợi ý</summary>

Không chọn một kiểu cho cả màn hình. 12 biên × 2 = 24 case đã vượt ngân sách, nên phải ưu tiên theo rủi ro (mục 5.2.3, 5.1.5).

- Xếp biên theo impact: tiền, pháp lý, quyền truy cập trước.
- Biên rủi ro cao: 3-value nếu không có unit test phủ phép so sánh; 2-value nếu đã có.
- Biên rủi ro thấp: một case tại biên, hoặc gộp vào case khác.
- Ghi rõ trong báo cáo biên nào chưa phủ đủ.

Đánh đổi: 3-value phát hiện được lỗi toán tử kiểu `≤` thành `=` (ví dụ mục 4.2.2) nhưng tốn gấp rưỡi; dồn chi phí đó vào nơi lỗi gây thiệt hại thật.

</details>

6. API nhận trường `note` không bắt buộc. Bạn có cần phân biệt chuỗi rỗng, chỉ khoảng trắng và không gửi trường không?

<details><summary>Đáp án gợi ý</summary>

Có. Đây là ba partition khác nhau với API: không gửi trường (thiếu key hoặc null), gửi chuỗi rỗng, gửi chuỗi chỉ có khoảng trắng. Code xử lý chúng theo nhánh khác nhau: kiểm null, kiểm rỗng, cắt khoảng trắng. Lỗi hay gặp là null gây exception, hoặc chỉ khoảng trắng được lưu và hiển thị như một ghi chú trống.

Expected cần hỏi PO: có lưu chuỗi rỗng không, hay quy về null? Đây cũng là ví dụ cho việc partition áp dụng cho tham số giao diện, không chỉ ô nhập trên màn hình (mục 4.2.1).

</details>

7. Giảm 15% cho mỗi dòng sản phẩm, rồi cộng tổng. Kế toán phàn nàn tổng hóa đơn lệch vài đồng so với tính tay. Bạn thiết kế test thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là vấn đề thứ tự làm tròn. Trước tiên hỏi quy tắc: làm tròn từng dòng rồi cộng, hay cộng rồi mới làm tròn; làm tròn lên, xuống hay gần nhất; có half-even không.

Thiết kế dữ liệu để hai cách cho kết quả khác nhau. Ví dụ ba dòng mỗi dòng 10.003 đ: giảm 15% mỗi dòng là 1.500,45 đ. Làm tròn từng dòng xuống được 1.500 × 3 = 4.500 đ; cộng trước rồi làm tròn được 4.501 đ. Thêm giá trị có phần lẻ đúng 0,5 để phân biệt làm tròn gần nhất với half-even. Expected lấy từ quy tắc kế toán, không lấy từ kết quả hệ thống đang ra.

</details>

8. Dev nói "biên số lượng đã được chặn trên giao diện, không cần test qua API". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Giao diện không phải đường vào duy nhất: app mobile, đối tác, script đều gọi API trực tiếp. Biên chỉ chặn ở giao diện cho phép dữ liệu sai đi qua đường khác và có thể là lỗ hổng bảo mật.

Đề xuất: test biên ở tầng API (0, 1, tồn kho, tồn kho + 1, giá trị âm, kiểu sai), giữ ở giao diện một hai case kiểm thông báo. Nếu API có unit test hoặc contract test phủ validation, tester có thể giảm số case hệ thống tương ứng. Đánh đổi là thời gian, không phải chất lượng.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.1 (Equivalence Partitioning, Each Choice coverage), 4.2.2 (Boundary Value Analysis, 2-value và 3-value), 4.2.4 (defect masking), 5.1.5, 5.2.3: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Unicode Consortium, *UAX #15: Unicode Normalization Forms* (NFC, NFD): https://unicode.org/reports/tr15/
- Microsoft, tài liệu PICT, phần Negative Testing (input masking, một giá trị invalid mỗi case): https://github.com/microsoft/pict/blob/main/doc/pict.md
- MDN Web Docs, `String.prototype.length` (đếm UTF-16 code unit): https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/length
- Nhận định (không có trong syllabus): quy tắc một partition invalid mỗi case cho EP, phân vùng trên quan hệ giữa các trường, bảng câu hỏi ngày giờ, tiền tệ, chuỗi, tiêu chí chọn 2-value hay 3-value.
