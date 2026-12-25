# Kata 07: Băm case checkout có khuyến mãi

Bài luyện băm case cho luồng checkout có nhiều voucher chồng nhau, giữ tồn kho, thanh toán thất bại hoặc quá thời gian, và chống xử lý trùng (idempotency); cuối bài rút bộ đầy đủ thành một bộ regression gọn để chạy mỗi lần thay đổi.

- **Cấp độ**: nâng cao
- **Loại**: kata
- **Kỹ thuật**: bảng quyết định, giá trị biên trên số tiền, chuyển trạng thái, error guessing cho đồng thời và tích hợp, chọn bộ regression theo rủi ro và additional coverage
- **Thời gian gợi ý**: 75–90 phút
- **Cập nhật**: 2026-12-25

## Đề bài

Sàn thương mại điện tử giả định "Chợ Xanh" làm lại bước checkout. Đặc tả gồm:

| Mã | Quy tắc |
|---|---|
| V1 | Mỗi đơn dùng tối đa ba voucher, mỗi loại một: voucher shop, voucher sàn, voucher freeship |
| V2 | Thứ tự tính: voucher shop trừ trên tạm tính tiền hàng; voucher sàn trừ trên số còn lại; voucher freeship trừ trên phí ship |
| V3 | Voucher có đơn tối thiểu; loại giảm theo % có mức giảm tối đa; số tiền giảm làm tròn xuống tới đồng |
| V4 | Phí ship sau giảm không âm |
| V5 | Mỗi khách dùng mỗi voucher một lần; voucher có tổng số lượt |
| S1 | Khi tạo đơn, hệ thống giữ hàng và giữ lượt voucher trong 15 phút; quá 15 phút chưa thanh toán thành công thì hủy đơn, nhả hàng, hoàn lượt voucher |
| P1 | Thanh toán qua cổng thanh toán: thành công, thất bại, hoặc không phản hồi trong 30 giây (timeout) |
| P2 | Thanh toán thất bại: đơn sang "Thanh toán thất bại", vẫn giữ hàng; khách được thử lại trong thời gian giữ hàng |
| P3 | Timeout: đơn sang "Đang xác nhận thanh toán"; hệ thống hỏi trạng thái giao dịch ở cổng mỗi phút cho tới khi có kết quả |
| I1 | API tạo đơn và API thanh toán nhận header `Idempotency-Key`; request lặp lại cùng khóa không được tạo đơn hay trừ tiền thêm lần nữa |

Dữ liệu dùng trong bài (một shop, phí ship 30.000 đ):

| Voucher | Loại | Giá trị | Đơn tối thiểu | Lượt |
|---|---|---|---|---|
| SHOP10 | Shop | Giảm 10%, tối đa 40.000 đ | 300.000 đ | 1.000 |
| SAN50 | Sàn | Giảm 50.000 đ | 400.000 đ | 500 |
| SHIP25 | Freeship | Giảm phí ship tối đa 25.000 đ | Không | Không giới hạn |

## Giả định

- Cổng thanh toán trên staging là stub: trả thành công, thất bại, trễ hơn 30 giây, gửi callback muộn hoặc gửi lặp theo cấu hình.
- Có API nội bộ chỉnh thời gian giữ hàng hoặc dịch đồng hồ trên staging.
- Giỏ hàng chỉ có hàng của một shop; giỏ nhiều shop là story khác.
- Hành vi `Idempotency-Key` theo hợp đồng API của dự án, lấy cách xử lý lỗi của Internet-Draft IETF làm tham chiếu (xem mục Nguồn).

## Nhiệm vụ

1. Viết câu hỏi làm rõ, mỗi câu kèm đề xuất.
2. Thiết kế test cho bốn nhóm: tính tiền và kết hợp voucher; tồn kho và giữ hàng; thanh toán; idempotency. Nêu kỹ thuật cho từng nhóm.
3. Tính tay kết quả mong đợi cho các case tính tiền.
4. Rút bộ đầy đủ thành bộ regression không quá 15 case, giải thích tiêu chí chọn và tầng chạy (UI hay API).

Làm xong hết rồi mới đọc phần lời giải.

---

## Lời giải

### 1. Câu hỏi làm rõ

| # | Chỗ hở | Câu hỏi và đề xuất | Trả lời (giả định) |
|---|---|---|---|
| Q1 | Đơn tối thiểu của voucher sàn | Tính trên tạm tính gốc hay trên số còn lại sau voucher shop? Đề xuất: sau voucher shop, để tránh khách được hai lần ưu đãi trên cùng ngưỡng | Sau voucher shop |
| Q2 | Thời điểm giữ lượt voucher | Trừ lượt khi tạo đơn hay khi thanh toán thành công? | Giữ khi tạo đơn, hoàn khi đơn hủy |
| Q3 | Voucher hết hạn hoặc hết lượt lúc khách đang ở trang thanh toán | Chặn khi bấm "Đặt hàng"? | Chặn, gỡ voucher, tính lại và báo khách |
| Q4 | Thử lại sau thất bại | Mỗi lần thử lại là giao dịch mới với khóa mới? | Có: thử lại do khách chủ động dùng khóa mới; client tự retry do lỗi mạng dùng lại khóa cũ |
| Q5 | Đang xác nhận thanh toán | Khách có được bấm thanh toán lại không? | Không, cho tới khi có kết quả, để tránh trừ tiền hai lần |
| Q6 | Callback thành công đến sau khi đơn đã hủy | Khôi phục đơn hay hoàn tiền? | Tự hoàn tiền, đơn vẫn hủy, ghi vào danh sách đối soát |
| Q7 | Callback lặp hoặc đến sai thứ tự | Callback thất bại đến sau callback thành công thì sao? | Trạng thái cuối "Đã thanh toán" không bị ghi đè |
| Q8 | Cùng khóa nhưng nội dung request khác | Trả lỗi gì? | 422, theo hợp đồng API |
| Q9 | Khóa idempotency hết hạn | Lưu khóa bao lâu? | 24 giờ; sau đó request được xử lý như request mới |
| Q10 | Hai khách cùng mua sản phẩm cuối cùng | Ai được? | Người tạo đơn trước; người sau nhận "Hết hàng", giỏ giữ nguyên |
| Q11 | Hết 15 phút đúng lúc cổng đang xử lý | Đơn ở "Đang xác nhận thanh toán" có bị hủy khi hết giờ giữ hàng không? | Không hủy khi đang xác nhận; chờ kết quả từ cổng |

Q1, Q5 và Q6 ảnh hưởng trực tiếp tới tiền của khách và của sàn, nên hỏi trước.

### 2. Kỹ thuật cho từng nhóm

| Nhóm | Kỹ thuật | Coverage item |
|---|---|---|
| A: tính tiền, kết hợp voucher | Bảng quyết định cho tổ hợp voucher và điều kiện; giá trị biên cho đơn tối thiểu, mức giảm tối đa, làm tròn | Cột bảng, biên |
| B: tồn kho, giữ hàng | Giá trị biên thời gian; error guessing cho đồng thời | Biên 15 phút, tranh chấp tài nguyên cuối |
| C: thanh toán | Chuyển trạng thái của đơn; error guessing cho callback muộn, lặp, sai thứ tự | Transition hợp lệ và không hợp lệ |
| D: idempotency | Phân vùng theo (khóa, nội dung, trạng thái request gốc) | Mỗi tổ hợp có hành vi khác nhau |

Mô hình trạng thái của đơn:

```mermaid
stateDiagram-v2
    state "Chờ thanh toán" as Cho
    state "Thanh toán thất bại" as ThatBai
    state "Đang xác nhận thanh toán" as XacNhan
    state "Đã thanh toán" as DaTT
    state "Đã hủy" as Huy

    [*] --> Cho : tạo đơn / giữ hàng, giữ lượt voucher
    Cho --> DaTT : cổng trả thành công
    Cho --> ThatBai : cổng trả thất bại
    Cho --> XacNhan : quá 30 giây không phản hồi
    ThatBai --> DaTT : thử lại thành công [còn thời gian giữ]
    XacNhan --> DaTT : hỏi cổng: thành công
    XacNhan --> ThatBai : hỏi cổng: thất bại
    Cho --> Huy : hết 15 phút / nhả hàng, hoàn lượt
    ThatBai --> Huy : hết 15 phút / nhả hàng, hoàn lượt
    Huy --> Huy : callback thành công đến muộn / hoàn tiền
```

### 3. Bộ test case

Ưu tiên: **P1** sai tiền, trừ tiền hai lần, bán quá tồn kho; **P2** quy tắc chính còn lại; **P3** trường hợp hiếm, hậu quả nhỏ.

**Nhóm A: tính tiền và kết hợp voucher**

Cách tính mong đợi: tiền hàng = tạm tính − giảm shop − giảm sàn; ship = 30.000 − giảm freeship (không âm); tổng = tiền hàng + ship.

| ID | Tạm tính | Voucher | Tính tay | Tổng mong đợi | Ưu tiên |
|---|---|---|---|---|---|
| A01 | 500.000 | Không | 500.000 + 30.000 | 530.000 | P2 |
| A02 | 500.000 | SHOP10 | 10% = 50.000, giới hạn 40.000; 460.000 + 30.000 | 490.000 | P1 |
| A03 | 500.000 | SHOP10, SAN50, SHIP25 | 460.000; còn 460.000 ≥ 400.000 nên trừ 50.000 = 410.000; ship 5.000 | 415.000 | P1 |
| A04 | 500.000 | SHOP10 rồi chọn thêm một voucher shop khác | Không cho chọn voucher shop thứ hai | Thông báo chỉ một voucher mỗi loại | P2 |
| A05 | 299.999 | SHOP10 | Dưới đơn tối thiểu | Voucher không áp được, tổng 329.999 | P2 |
| A06 | 300.000 | SHOP10 | 30.000; 270.000 + 30.000 | 300.000 | P2 |
| A07 | 400.000 | SHOP10 | 40.000, đúng bằng mức tối đa | 390.000 | P2 |
| A08 | 410.000 | SHOP10 | 41.000, giới hạn 40.000; 370.000 + 30.000 | 400.000 | P1 |
| A09 | 440.000 | SHOP10, SAN50 | 40.000; còn 400.000 = đơn tối thiểu sàn; 350.000 + 30.000 | 380.000 | P1 |
| A10 | 439.000 | SHOP10, SAN50 | 40.000; còn 399.000 < 400.000, SAN50 không áp được; 399.000 + 30.000 | 429.000 | P1 |
| A11 | 300.005 | SHOP10 | 30.000,5 làm tròn xuống 30.000; 270.005 + 30.000 | 300.005 | P3 |
| A12 | 500.000, phí ship 20.000 | SHIP25 | Ship 20.000 − 25.000 → 0, không âm | 500.000 | P2 |
| A13 | 500.000 | SHOP10 hết hạn trong lúc khách ở trang thanh toán | Chặn khi bấm "Đặt hàng" | Báo lỗi, gỡ voucher, tổng tính lại 530.000 | P2 |
| A14 | 500.000 | SHOP10, khách đã dùng ở đơn trước | Không áp được | Thông báo đã dùng | P2 |
| A15 | 500.000 | SAN50 không kèm SHOP10 | 500.000 ≥ 400.000; 450.000 + 30.000 | 480.000 | P2 |

A09 và A10 là cặp biên quan trọng nhất của bài: hai đơn cách nhau 1.000 đ tạm tính nhưng tổng lệch 49.000 đ. Nếu developer tính đơn tối thiểu sàn trên tạm tính gốc (hiểu khác Q1), A10 sẽ ra 379.000 thay vì 429.000.

**Nhóm B: tồn kho và giữ hàng**

| ID | Bước | Kết quả mong đợi | Ưu tiên |
|---|---|---|---|
| B01 | Tạo đơn 2 sản phẩm, tồn kho 10 | Tồn kho khả dụng còn 8; lượt SHOP10 giảm 1 | P2 |
| B02 | Tạo đơn, không thanh toán, chờ hết 15 phút | Đơn hủy; tồn kho khả dụng về 10; lượt voucher được hoàn; khách dùng lại được SHOP10 | P1 |
| B03 | Thanh toán thành công ở phút 14:59 | Đơn "Đã thanh toán" | P2 |
| B04 | Bấm thanh toán ở phút 15:00 | Từ chối, báo đơn đã hết hạn | P2 |
| B05 | Còn 1 sản phẩm, hai khách tạo đơn cùng lúc | Một đơn được tạo; người còn lại nhận "Hết hàng" | P1 |
| B06 | SAN50 còn 1 lượt, hai khách dùng cùng lúc | Một người áp được; người kia nhận thông báo hết lượt, tổng tính lại | P1 |
| B07 | Đặt 11 sản phẩm khi tồn kho 10 | Báo không đủ hàng, không tạo đơn | P2 |

**Nhóm C: thanh toán**

| ID | Bước | Kết quả mong đợi | Ưu tiên |
|---|---|---|---|
| C01 | Thanh toán thành công | "Đã thanh toán"; tồn kho trừ hẳn; voucher tính là đã dùng; một email xác nhận | P1 |
| C02 | Thất bại (thẻ bị từ chối), thử lại thành công | "Thanh toán thất bại" rồi "Đã thanh toán"; chỉ một giao dịch thành công | P1 |
| C03 | Thất bại hai lần, rồi hết 15 phút | Đơn hủy, nhả hàng, hoàn lượt voucher | P2 |
| C04 | Cổng không phản hồi quá 30 giây, lần hỏi sau trả thành công | "Đang xác nhận" rồi "Đã thanh toán" | P1 |
| C05 | Cổng không phản hồi, lần hỏi sau trả thất bại | "Đang xác nhận" rồi "Thanh toán thất bại", cho thử lại | P2 |
| C06 | Đang xác nhận, khách bấm thanh toán lại | Bị chặn, hiển thị "Đang xác nhận thanh toán" | P1 |
| C07 | Đơn đã hủy vì hết giờ, callback thành công đến muộn | Đơn vẫn hủy; lệnh hoàn tiền được tạo; ghi vào danh sách đối soát | P1 |
| C08 | Callback thành công đến hai lần | Xử lý một lần: không gửi hai email, không ghi nhận hai khoản thu | P1 |
| C09 | Callback thất bại đến sau callback thành công | Vẫn "Đã thanh toán" | P2 |
| C10 | Đang xác nhận khi hết 15 phút giữ hàng | Không hủy đơn; chờ kết quả cổng | P2 |

**Nhóm D: idempotency**

| ID | Request | Kết quả mong đợi | Ưu tiên |
|---|---|---|---|
| D01 | Tạo đơn, rồi gửi lại cùng khóa, cùng nội dung | Trả cùng mã đơn; không có đơn thứ hai; tồn kho và lượt voucher chỉ trừ một lần | P1 |
| D02 | Cùng khóa, nội dung khác (đổi số lượng) | 422; không tạo đơn mới | P2 |
| D03 | Gửi lại cùng khóa khi request đầu chưa xử lý xong | 409; sau khi request đầu xong chỉ có một đơn | P2 |
| D04 | Bấm "Đặt hàng" hai lần thật nhanh trên giao diện | Một đơn | P1 |
| D05 | Thanh toán, mất mạng phía client, client tự retry cùng khóa | Chỉ trừ tiền một lần; response lần hai trả kết quả của lần đầu | P1 |
| D06 | Gọi API tạo đơn không có khóa | 400 | P3 |
| D07 | Dùng lại khóa sau 24 giờ | Xử lý như request mới | P3 |

Tổng: 15 + 7 + 10 + 7 = **39 test case**: 17 P1, 19 P2, 3 P3.

### 4. Tự rà soát độ phủ

| Mục | Phủ bởi |
|---|---|
| V1 | A03, A04 |
| V2 | A03, A09, A10 |
| V3 | A05–A08, A11 |
| V4 | A12 |
| V5 | A14, B06 |
| S1 | B01–B04, C03 |
| P1–P3 | C01–C06, C10 |
| I1 | D01–D07 |
| Transition hợp lệ (10 trong sơ đồ, 10/10 có case) | tạo đơn: B01; thành công: C01; thất bại: C02; timeout: C04; thử lại thành công: C02; hỏi cổng thành công: C04; hỏi cổng thất bại: C05; hết 15 phút từ Chờ: B02; hết 15 phút từ Thất bại: C03; callback thành công đến muộn khi đã hủy (Đã hủy → Đã hủy, hoàn tiền): C07 |
| Sự kiện ở trạng thái không cho phép | Thanh toán khi đang xác nhận: C06; callback lặp khi đã thanh toán: C08; callback thất bại khi đã thanh toán: C09; hết giờ khi đang xác nhận: C10 |

### 5. Bộ regression rút gọn

Tiêu chí chọn (nhận định, dựa trên ưu tiên theo rủi ro và additional coverage prioritization ở CTFL mục 5.1.5):

1. **Rủi ro tiền trước**: sai số tiền, trừ tiền hai lần, hoàn tiền thiếu.
2. **Mỗi case phải phủ thêm một rủi ro chưa có trong bộ**: không giữ hai case cùng bắt một lỗi.
3. **Giữ biên dễ hỏng khi sửa code**: mức giảm tối đa, đơn tối thiểu sau voucher shop.
4. **Chạy ở tầng thấp nhất kiểm được**: hầu hết ở tầng API với stub cổng thanh toán; chỉ một case qua giao diện.

| # | Case gốc | Rủi ro bắt được | Tầng |
|---|---|---|---|
| RG-01 | A03 + C01 | Luồng chính đủ ba voucher, thanh toán thành công, email xác nhận | UI (E2E duy nhất) |
| RG-02 | A08 | Không áp mức giảm tối đa | API |
| RG-03 | A10 | Tính đơn tối thiểu sàn trên tạm tính gốc | API |
| RG-04 | A13 | Voucher hết hạn vẫn được áp khi đặt hàng | API |
| RG-05 | B02 | Không nhả hàng, không hoàn lượt khi hết giờ | API, dịch đồng hồ |
| RG-06 | B05 | Bán quá tồn kho khi tranh chấp | API, request song song |
| RG-07 | B06 | Voucher vượt tổng lượt khi tranh chấp | API, request song song |
| RG-08 | C02 | Thử lại sau thất bại tạo hai giao dịch thành công | API |
| RG-09 | C04 | Timeout xử lý sai trạng thái | API |
| RG-10 | C06 | Cho thanh toán lại khi đang xác nhận | API |
| RG-11 | C07 | Callback muộn không được hoàn tiền | API |
| RG-12 | C08 | Callback lặp ghi nhận hai lần | API |
| RG-13 | D01 | Tạo đơn trùng khi retry | API |
| RG-14 | D05 | Trừ tiền hai lần khi client retry | API |

14 case của bộ regression phủ 14 trong 17 case P1 (RG-01 gộp A03 và C01) và thêm một case P2 là A13, vì voucher hết hạn vẫn được áp là lỗi tiền dễ tái diễn mỗi khi sửa logic voucher. Ba case P1 bỏ ra: A02 (rủi ro đã nằm trong A03 và A08), A09 (cặp của A10; A10 bắt được lỗi hiểu sai Q1, A09 chỉ thêm biên bằng) và D04 (cùng rủi ro với D01, khác tầng; giữ ở tầng API rẻ hơn).

Cách dùng (nhận định):

| Khi nào | Chạy gì |
|---|---|
| Mỗi build chạm vào checkout, voucher, thanh toán | RG-02 đến RG-14 ở tầng API |
| Release candidate | Toàn bộ bộ regression, gồm RG-01 |
| Thay đổi lớn ở module voucher hoặc tích hợp cổng mới | Toàn bộ 39 case, cộng exploratory theo charter rủi ro |
| Sau mỗi sự cố production ở checkout | Thêm case tái hiện vào bộ regression; xem có case nào hết giá trị để bỏ, giữ bộ gọn |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Kết quả mong đợi tính tay, không chép từ màn hình

**Tình huống minh họa.** Tester viết case "áp SHOP10 + SAN50 cho tạm tính 439.000, kiểm tổng đúng", chạy, thấy 379.000 và ghi đạt. Thực ra developer hiểu khác Q1. Senior luôn ghi con số mong đợi tính sẵn trong case, và với quy tắc tiền phức tạp thì nhờ BA hoặc kế toán xác nhận bảng ví dụ trước khi code. Đánh đổi: tốn thời gian chuẩn bị, đổi lấy việc oracle không phụ thuộc vào chính phần mềm đang test.

### 2. Đồng thời và callback là nơi lỗi tiền xuất hiện

Các case luồng chính hiếm khi phát hiện lỗi mất tiền; lỗi thường nằm ở callback lặp, callback muộn, retry và tranh chấp tài nguyên cuối. Những case này cần stub cổng thanh toán có cấu hình và công cụ gửi request song song. Senior nêu yêu cầu này ngay khi ước lượng, vì nếu chỉ có cổng sandbox thật của đối tác thì hầu như không giả lập được callback muộn hay callback lặp.

### 3. Thử lại do khách khác retry do mạng

Q4 tách hai việc hay bị lẫn: khách chủ động thanh toán lại sau thất bại là một giao dịch mới, còn client tự retry khi mất mạng là cùng một yêu cầu. Nếu dùng chung khóa cho cả hai, khách không thể thanh toán lại sau khi thẻ bị từ chối; nếu dùng khóa mới cho cả hai, retry mạng có thể trừ tiền hai lần. Hỏi rõ điều này trước khi viết D05 và C02.

### 4. Giữ bộ regression gọn có chủ đích

Bộ regression phình dần vì mỗi sự cố thêm một case mà không ai bỏ case nào. CTFL mục 1.3 nêu nguyên tắc tests wear out: test lặp lại nhiều lần kém dần hiệu quả. Senior xem lại bộ regression mỗi quý: case nào trùng rủi ro, case nào chưa từng fail và vùng code không còn đổi, case nào nên hạ xuống tầng thấp hơn. Đánh đổi: bỏ case luôn có chút rủi ro; ghi lý do bỏ để có thể khôi phục.

## Lỗi thường gặp

- **Chỉ test mỗi voucher riêng lẻ.** Lỗi nằm ở thứ tự trừ và đơn tối thiểu sau khi trừ (A09, A10).
- **Không kiểm phía tồn kho và lượt voucher khi đơn hủy.** Đơn hủy đúng nhưng hàng không được nhả là lỗi khó thấy trên giao diện.
- **Coi timeout là thất bại.** Timeout chưa phải thất bại; cho khách thanh toán lại ngay có thể trừ tiền hai lần.
- **Không test callback.** Phần lớn lỗi trạng thái thanh toán đến từ callback lặp, muộn hoặc sai thứ tự.
- **Assert idempotency bằng response giống hệt.** Điều cần kiểm là hiệu ứng trên server (số đơn, số giao dịch, tồn kho), xem [api-testing, Bài 01](../api-testing/01-http-va-rest.md).
- **Bộ regression là toàn bộ P1 và P2.** Không phải bộ rút gọn; chạy chậm và sẽ bị bỏ qua khi gấp.

## Câu hỏi tự kiểm

1. Developer nói tính đơn tối thiểu voucher sàn trên tạm tính gốc "cho khách lợi hơn". A10 fail. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không tự quyết ai đúng; đây là quy tắc nghiệp vụ có hậu quả tiền. Đưa lại câu trả lời Q1 đã ghi, kèm con số: mỗi đơn trong khoảng tạm tính từ 400.000 đến dưới 440.000 sẽ được giảm thêm 50.000 đ. Nếu PO đổi quyết định, cập nhật A09, A10 và bảng ví dụ; nếu không, ghi defect. Đánh đổi: hỏi lại tốn vài giờ, nhưng chi phí khuyến mãi sai trên toàn sàn lớn hơn nhiều.

</details>

2. Đối tác cổng thanh toán chỉ có sandbox thật, không giả lập được callback muộn. Bạn xử lý các case C07, C08 thế nào?

<details><summary>Đáp án gợi ý</summary>

Đề xuất developer làm stub cổng thanh toán cho môi trường test, hoặc API nội bộ để phát callback giả theo đúng định dạng của đối tác. Trong lúc chờ, test bằng cách gọi thẳng endpoint nhận callback với payload hợp lệ (nếu có cách ký hợp lệ trên staging). Báo rõ rủi ro nếu không test được: C07 và C08 liên quan trực tiếp tới tiền. Đánh đổi: tốn công dev, nhưng stub dùng lại được cho mọi lần regression.

</details>

3. Còn 4 giờ trước release, bộ regression 14 case. Một case (RG-06, tranh chấp tồn kho) fail không ổn định: 1 trong 5 lần. Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Không coi là "test flaky" rồi bỏ qua: tranh chấp đồng thời fail không ổn định đúng là dấu hiệu của race condition. Chạy lại có kiểm soát (nhiều lần, ghi log tồn kho), xem lần fail là bán quá tồn kho hay lỗi của script. Nếu là bán quá tồn kho, đó là defect P1; báo các bên với số liệu, đề xuất lựa chọn (giới hạn số lượng mỗi đơn cho sản phẩm tồn ít, lùi ngày phát hành). Nếu là lỗi script, sửa script và ghi rõ trong báo cáo.

</details>

4. PM muốn bỏ toàn bộ nhóm D (idempotency) khỏi regression vì "chưa bao giờ fail". Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Chưa fail không có nghĩa là rủi ro thấp; hậu quả của tạo đơn trùng hay trừ tiền hai lần rất lớn, và lỗi dễ quay lại khi đổi thư viện HTTP, đổi cơ chế retry hay đổi cổng thanh toán. Đề xuất giữ D01 và D05 (hai case P1, chạy ở tầng API, vài giây mỗi case), bỏ D02, D03, D06, D07 khỏi regression thường xuyên. Đánh đổi: chi phí chạy rất nhỏ so với rủi ro.

</details>

5. Sau khi phát hành, kế toán báo 0,3% đơn có tiền đã thu nhưng đơn ở trạng thái "Đã hủy". Phân tích nguyên nhân và case nào lẽ ra bắt được.

<details><summary>Đáp án gợi ý</summary>

Giả thuyết chính: callback thành công đến sau khi đơn đã hủy vì hết 15 phút, nhưng hệ thống không tạo lệnh hoàn tiền (C07). Giả thuyết khác: đơn ở "Đang xác nhận" vẫn bị hủy khi hết giờ giữ hàng (C10). Kiểm log: thời điểm callback so với thời điểm hủy, trạng thái trước khi hủy. Hành động: hoàn tiền các đơn bị ảnh hưởng, thêm case tái hiện vào regression nếu chưa có, xem lại vì sao C07 hoặc C10 không bắt được (không chạy, hay stub khác hành vi thật).

</details>

6. Bạn có thời gian viết tự động thêm đúng 3 case. Chọn case nào và vì sao?

<details><summary>Đáp án gợi ý</summary>

Chọn theo hậu quả tiền và chi phí chạy tay: D05 (trừ tiền hai lần khi retry), C08 (callback lặp) và B05 (bán quá tồn kho). Cả ba khó chạy tay chính xác (cần request song song, callback giả) nhưng tự động ở tầng API thì rẻ và ổn định. A08, A10 cũng quan trọng nhưng chạy tay nhanh và dễ; nếu còn thời gian, đưa vào sau dưới dạng test dữ liệu bảng.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.3 (tests wear out), 4.2.2 (giá trị biên), 4.2.3 (bảng quyết định), 4.2.4 (chuyển trạng thái), 4.4.1 (error guessing), 5.1.5 (ưu tiên theo rủi ro, additional coverage prioritization): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- IETF, *RFC 9110 HTTP Semantics*, mục 9.2.2 (idempotent methods; POST không idempotent): https://www.rfc-editor.org/rfc/rfc9110
- IETF, *The Idempotency-Key HTTP Header Field*, Internet-Draft draft-ietf-httpapi-idempotency-key-header-09 (chưa phải RFC tại thời điểm viết), mục 2.7 (thiếu khóa: 400; cùng khóa khác nội dung: 422; request gốc đang xử lý: 409): https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- Bài liên quan trong repo: [api-testing, Bài 01](../api-testing/01-http-va-rest.md) (safe và idempotent), [api-testing, Bài 04](../api-testing/04-thiet-ke-test-api.md) (idempotency trong thiết kế test API), [test-design-techniques, Bài 08](../test-design-techniques/08-chon-ky-thuat-va-uu-tien.md) (bộ tối thiểu và bộ đầy đủ)
