# Kata 03: Chuyển trạng thái

Bài luyện kiểm thử chuyển trạng thái (state transition testing) trên vòng đời của một đơn hàng trực tuyến: đọc sơ đồ trạng thái, lập bảng trạng thái, thiết kế bộ test phủ mọi chuyển trạng thái hợp lệ và chọn các chuyển trạng thái không hợp lệ cần thử.

- **Kỹ thuật**: sơ đồ trạng thái, bảng trạng thái, valid transitions coverage (0-switch), thử chuyển trạng thái không hợp lệ
- **Độ khó**: trung bình
- **Thời gian gợi ý**: 30–40 phút

## Đề bài

Đơn hàng của một cửa hàng trực tuyến đi qua các trạng thái trong sơ đồ dưới. Nhãn chuyển trạng thái theo cú pháp `sự kiện [điều kiện chặn] / hành động`; phần điều kiện chặn (guard) và hành động chỉ ghi khi có.

```mermaid
stateDiagram-v2
    state "Chờ thanh toán" as ChoThanhToan
    state "Đã thanh toán" as DaThanhToan
    state "Đang giao" as DangGiao
    state "Đã giao" as DaGiao
    state "Đã hủy" as DaHuy

    [*] --> ChoThanhToan : dat_hang
    ChoThanhToan --> DaThanhToan : T1 thanh_toan_thanh_cong
    ChoThanhToan --> DaHuy : T2 huy_don
    ChoThanhToan --> DaHuy : T3 het_han_thanh_toan [quá 30 phút chưa thanh toán]
    DaThanhToan --> DangGiao : T4 ban_giao_van_chuyen
    DaThanhToan --> DaHuy : T5 huy_don / hoan_tien
    DangGiao --> DaGiao : T6 xac_nhan_da_giao
    DangGiao --> DaHuy : T7 giao_that_bai / hoan_tien
    DaGiao --> [*]
    DaHuy --> [*]
```

Mô tả bằng lời:

- Đơn mới tạo ở trạng thái **Chờ thanh toán**. Khách có 30 phút để thanh toán; quá hạn, hệ thống tự hủy đơn.
- Khách được hủy đơn khi đơn đang chờ thanh toán hoặc đã thanh toán nhưng chưa giao cho đơn vị vận chuyển. Hủy sau khi đã thanh toán thì hệ thống hoàn tiền.
- Đơn vị vận chuyển xác nhận đã giao, hoặc báo giao thất bại; giao thất bại thì đơn bị hủy và hoàn tiền.
- **Đã giao** và **Đã hủy** là trạng thái kết thúc.

## Giả định

- Sự kiện `dat_hang` chỉ tạo đơn ở trạng thái ban đầu và có mặt trong mọi test, nên không tính vào danh sách chuyển trạng thái cần phủ.
- Môi trường test cho phép phát từng sự kiện theo ý muốn, ví dụ qua API nội bộ hoặc công cụ giả lập cổng thanh toán và đơn vị vận chuyển.
- Một sự kiện không hợp lệ ở trạng thái hiện tại thì bị từ chối kèm thông báo lỗi; trạng thái đơn không đổi và không có hành động nào xảy ra (không hoàn tiền, không trừ tiền, không gửi đơn đi).
- Bảng trạng thái xét cả hai trạng thái kết thúc, vì sự kiện đến muộn (callback thanh toán, thông báo của đơn vị vận chuyển) vẫn có thể tới khi đơn đã kết thúc.

## Nhiệm vụ

1. Lập bảng trạng thái: hàng là trạng thái, cột là sự kiện, ô là trạng thái đích và hành động. Đếm số chuyển trạng thái hợp lệ và không hợp lệ.
2. Thiết kế bộ test đạt 100% valid transitions coverage (còn gọi là 0-switch coverage) với số test ít nhất. Giải thích vì sao không thể ít hơn.
3. Chọn ít nhất 5 chuyển trạng thái không hợp lệ đáng thử nhất theo rủi ro và viết test cho chúng.
4. Tính độ phủ đạt được theo ba tiêu chí của CTFL v4.0: all states, valid transitions, all transitions.

Làm xong hết rồi mới đọc phần lời giải.

---

## Lời giải

### 1. Bảng trạng thái

Theo CTFL v4.0, bảng trạng thái tương đương sơ đồ trạng thái nhưng thể hiện rõ chuyển trạng thái không hợp lệ dưới dạng ô trống. Ở đây ô không hợp lệ ghi "—" cho dễ đọc.

| Trạng thái \ Sự kiện | thanh_toan_thanh_cong | huy_don | het_han_thanh_toan | ban_giao_van_chuyen | xac_nhan_da_giao | giao_that_bai |
|---|---|---|---|---|---|---|
| Chờ thanh toán | T1 → Đã thanh toán | T2 → Đã hủy | T3 → Đã hủy | — | — | — |
| Đã thanh toán | — | T5 → Đã hủy / hoan_tien | — | T4 → Đang giao | — | — |
| Đang giao | — | — | — | — | T6 → Đã giao | T7 → Đã hủy / hoan_tien |
| Đã giao | — | — | — | — | — | — |
| Đã hủy | — | — | — | — | — | — |

5 trạng thái × 6 sự kiện = 30 ô: **7 chuyển trạng thái hợp lệ** (T1–T7) và **23 chuyển trạng thái không hợp lệ**.

### 2. Bộ test đạt 100% valid transitions coverage

Mỗi test là một chuỗi sự kiện bắt đầu từ đơn mới tạo.

| ID | Chuỗi sự kiện | Chuyển trạng thái phủ | Kết quả mong đợi |
|---|---|---|---|
| ST-01 | dat_hang, thanh_toan_thanh_cong, ban_giao_van_chuyen, xac_nhan_da_giao | T1, T4, T6 | Chờ thanh toán → Đã thanh toán → Đang giao → Đã giao |
| ST-02 | dat_hang, huy_don | T2 | Chờ thanh toán → Đã hủy; không có giao dịch hoàn tiền |
| ST-03 | dat_hang, chờ quá 30 phút (het_han_thanh_toan) | T3 | Chờ thanh toán → Đã hủy; không có giao dịch hoàn tiền |
| ST-04 | dat_hang, thanh_toan_thanh_cong, huy_don | T1, T5 | Chờ thanh toán → Đã thanh toán → Đã hủy; có đúng một giao dịch hoàn tiền bằng số đã trả |
| ST-05 | dat_hang, thanh_toan_thanh_cong, ban_giao_van_chuyen, giao_that_bai | T1, T4, T7 | Chờ thanh toán → Đã thanh toán → Đang giao → Đã hủy; có đúng một giao dịch hoàn tiền |

Vì sao 5 là ít nhất: đơn đi vào trạng thái kết thúc là dừng, nên mỗi test dùng được tối đa một chuyển trạng thái đi vào trạng thái kết thúc. Có 5 chuyển trạng thái như vậy (T2, T3, T5, T6, T7), nên cần ít nhất 5 test.

Với mỗi bước, kết quả mong đợi gồm trạng thái mới và hành động đi kèm (có hay không có hoàn tiền). Chỉ kiểm trạng thái cuối là chưa đủ.

### 3. Chuyển trạng thái không hợp lệ chọn theo rủi ro

23 ô không hợp lệ không quan trọng như nhau. Các ô dưới được chọn vì tương ứng với tình huống có thật trong hệ thống thanh toán và giao hàng: callback đến muộn hoặc lặp, hai tiến trình chạy cùng lúc, thao tác của người dùng ở sai thời điểm.

| ID | Trạng thái đầu | Sự kiện không hợp lệ | Tình huống thực tế | Kết quả mong đợi |
|---|---|---|---|---|
| IT-01 | Đã hủy (qua T3) | thanh_toan_thanh_cong | Cổng thanh toán gửi xác nhận sau khi đơn đã hết hạn | Bị từ chối; đơn vẫn Đã hủy, không chuyển sang Đã thanh toán, không được giao |
| IT-02 | Đã thanh toán | thanh_toan_thanh_cong | Cổng thanh toán gửi lặp callback | Bị từ chối; đơn vẫn Đã thanh toán, không ghi nhận khoản thu thứ hai |
| IT-03 | Đã thanh toán | het_han_thanh_toan | Bộ hẹn giờ hết hạn chạy ngay sau khi khách vừa thanh toán | Bị từ chối; đơn vẫn Đã thanh toán |
| IT-04 | Chờ thanh toán | ban_giao_van_chuyen | Kho bàn giao đơn chưa thanh toán | Bị từ chối; đơn vẫn Chờ thanh toán |
| IT-05 | Đang giao | huy_don | Khách bấm hủy khi hàng đã rời kho | Bị từ chối, hiện thông báo không thể hủy; đơn vẫn Đang giao, không hoàn tiền |
| IT-06 | Đã giao | huy_don | Khách cố hủy đơn đã nhận | Bị từ chối; đơn vẫn Đã giao, không hoàn tiền |

Mỗi test chỉ thử một chuyển trạng thái không hợp lệ. CTFL v4.0 khuyến nghị cách này để tránh che lỗi (defect masking): một lỗi ở bước trước có thể khiến lỗi ở bước sau không lộ ra.

IT-01 còn để lộ một khoảng trống trong đặc tả: khách đã bị trừ tiền nhưng đơn đã hủy thì tiền được xử lý thế nào. Đây là câu hỏi cần gửi người viết yêu cầu, không phải điều tester tự quyết.

### 4. Độ phủ đạt được

| Tiêu chí (CTFL v4.0) | Coverage item | Đã phủ | Độ phủ |
|---|---|---|---|
| All states coverage | 5 trạng thái | 5 | 100% |
| Valid transitions coverage (0-switch) | 7 chuyển trạng thái hợp lệ | 7 (ST-01 đến ST-05) | 100% |
| All transitions coverage | 30 ô của bảng trạng thái | 7 hợp lệ + 6 không hợp lệ = 13 | 43,3% |

Đạt 100% valid transitions coverage thì chắc chắn đạt 100% all states coverage, chiều ngược lại không đúng. Muốn đạt 100% all transitions coverage phải thử thêm 17 ô không hợp lệ còn lại; syllabus CTFL v4.0 xem mức này là yêu cầu tối thiểu cho phần mềm an toàn hoặc nhiệm vụ trọng yếu.

### Tự rà soát độ phủ

- Đánh dấu từng ô T1–T7 trong bảng trạng thái theo test đã phủ nó. Ô nào chưa có dấu là còn thiếu test.
- Mỗi test có kiểm cả hành động (hoan_tien) chứ không chỉ trạng thái không?
- Mỗi test không hợp lệ có kiểm cả ba điều: bị từ chối, trạng thái không đổi, không có hành động phụ?

### Lỗi thường gặp

- **Nhầm 0-switch coverage với việc thử chuyển trạng thái không hợp lệ.** Theo CTFL v4.0, 0-switch coverage chính là valid transitions coverage: coverage item là từng chuyển trạng thái hợp lệ. Thử các ô không hợp lệ thuộc về all transitions coverage.
- **Chỉ test luồng chính.** ST-01 đi hết luồng "đặt, trả, giao, nhận" nhưng chỉ phủ 3 trên 7 chuyển trạng thái.
- **Gộp nhiều sự kiện không hợp lệ vào một test.** Lỗi ở sự kiện đầu có thể làm sự kiện sau không còn được kiểm, kết quả test khó đọc.
- **Bỏ qua trạng thái kết thúc trong bảng trạng thái.** Callback đến muộn ở trạng thái Đã hủy (IT-01) là lỗi hay gặp trong hệ thống thanh toán.
- **Quên điều kiện chặn.** T3 chỉ xảy ra khi quá 30 phút. Có thể kết hợp BVA từ [Kata 01](kata-01-phan-vung-tuong-duong-gia-tri-bien.md) để thử sát mốc 30 phút, với điều kiện đã làm rõ đơn vị thời gian (giây hay phút) trong đặc tả.

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 4.2.4 (State Transition Testing): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
- ISTQB Glossary, *state transition testing*: https://glossary.istqb.org/en_US/term/state-transition-testing
- Mermaid, cú pháp sơ đồ trạng thái: https://mermaid.js.org/syntax/stateDiagram.html
