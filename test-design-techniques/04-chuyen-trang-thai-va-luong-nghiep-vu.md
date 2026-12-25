# Bài 04: Chuyển trạng thái và luồng nghiệp vụ

Bài này đi sâu vào state transition testing (các mức coverage, 1-switch, transition không hợp lệ), rồi mở rộng sang use case, scenario testing và luồng nghiệp vụ end-to-end, nơi một đối tượng đi qua nhiều hệ thống và trạng thái của các hệ thống phải khớp nhau.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Bài luyện cơ bản (vòng đời đơn hàng, 0-switch, transition không hợp lệ) có ở [Kata 03](../test-design-katas/kata-03-chuyen-trang-thai.md).

## Khái niệm chính

### State transition theo syllabus

ISTQB CTFL v4.0.1, mục 4.2.4:

| Điểm | Nội dung |
|---|---|
| State diagram | Mô hình các trạng thái và transition hợp lệ; transition do event kích hoạt, có thể có guard condition; transition xem như tức thời và có thể kèm action |
| Cú pháp nhãn | `event [guard condition] / action` |
| State table | Tương đương state diagram: hàng là trạng thái, cột là event (kèm guard nếu có), ô là trạng thái đích và action. Khác diagram ở chỗ thể hiện rõ transition không hợp lệ bằng ô trống |
| Test case | Thường là một chuỗi event, dẫn tới chuỗi thay đổi trạng thái; một case thường phủ nhiều transition |
| All states coverage | Coverage item là trạng thái |
| Valid transitions coverage (0-switch) | Coverage item là từng transition hợp lệ đơn lẻ; là tiêu chí được dùng rộng rãi nhất |
| All transitions coverage | Coverage item là mọi transition trong state table: chạy mọi transition hợp lệ và thử mọi transition không hợp lệ |
| Defect masking | Mỗi test case chỉ thử một transition không hợp lệ, để một defect không che defect khác |
| Quan hệ | Đạt đủ valid transitions bảo đảm đủ all states; đạt đủ all transitions bảo đảm cả hai. All transitions nên là yêu cầu tối thiểu cho phần mềm mission-critical và safety-critical |

### 1-switch coverage

1-switch coverage không có trong CTFL v4.0.1; phần này là nhận định, theo cách dùng phổ biến của họ tiêu chí N-switch.

| Tiêu chí | Coverage item | Phát hiện được |
|---|---|---|
| 0-switch | Một transition | Transition sai đích, thiếu action |
| 1-switch | Một cặp transition liên tiếp (vào một trạng thái rồi ra khỏi nó) | Lỗi phụ thuộc lịch sử: hành vi ở bước sau sai vì trạng thái đến bằng con đường khác |

Cách đếm 1-switch: với mỗi trạng thái, số cặp = (số transition đi vào) × (số transition đi ra). Tổng các trạng thái là số coverage item.

Khi nào đáng làm 1-switch (nhận định): khi một trạng thái có thể được vào bằng nhiều đường và dữ liệu đi kèm khác nhau theo đường vào. Ví dụ quay lại "Đang xét" sau khi khách bổ sung hồ sơ khác với vào "Đang xét" lần đầu: bộ đếm hạn, người xử lý, lịch sử thay đổi có thể khác.

### Transition không hợp lệ: chọn thế nào

All transitions coverage đòi thử mọi ô trống của state table. Với 6 trạng thái và 7 event, có thể có hơn 30 ô trống. Cách ưu tiên (nhận định):

| Ưu tiên | Loại ô trống | Ví dụ |
|---|---|---|
| Cao | Event lặp lại ở trạng thái đích của chính nó, gây tác dụng kép | "Xác nhận hoàn tiền" lần hai khi đã hoàn: hoàn tiền hai lần |
| Cao | Event "nhảy cóc" bỏ qua bước kiểm soát | "Duyệt" khi đang chờ khách bổ sung |
| Cao | Event đến từ hệ thống ngoài, không kiểm soát được thời điểm | Callback thanh toán đến sau khi yêu cầu đã bị hủy |
| Trung bình | Event từ người dùng khác vai trò | Khách tự gửi "duyệt" qua API |
| Thấp | Event mà giao diện không cho phép và API cũng không mở | Chỉ cần kiểm một đại diện |

Ô trống không có nghĩa là "không có gì xảy ra" là đủ: expected cần nêu hệ thống từ chối thế nào (thông báo, mã lỗi) và trạng thái giữ nguyên.

### Use case và scenario testing

Use case testing đã bị bỏ khỏi CTFL v4.0 và vẫn còn trong syllabus Advanced Test Analyst (theo phần release notes của CTFL v4.0.1). Phần dưới là nhận định về cách dùng trong dự án.

| Khái niệm | Ý nghĩa thực hành |
|---|---|
| Main success scenario | Luồng chính khi mọi thứ đúng |
| Alternative flow | Biến thể vẫn đạt mục tiêu: trả bằng ví thay vì thẻ |
| Exception flow | Không đạt mục tiêu: thẻ bị từ chối, hết hàng giữa chừng |
| Scenario test | Một câu chuyện cụ thể của người dùng đi qua nhiều bước, có dữ liệu thật và mục tiêu nghiệp vụ |

Liên hệ với syllabus: ATDD khuyến nghị viết test positive trước, rồi negative, rồi non-functional (mục 4.5.3), gần với thứ tự main → exception → chất lượng.

### Luồng nghiệp vụ end-to-end

Luồng end-to-end đi qua nhiều hệ thống: web, dịch vụ đơn hàng, cổng thanh toán, kho, vận chuyển, kế toán. Mỗi hệ thống có state machine riêng; defect hay nằm ở chỗ chúng không khớp nhau.

| Khía cạnh cần kiểm (nhận định) | Câu hỏi |
|---|---|
| Khớp trạng thái | Đơn "Đã hủy" ở hệ thống đơn hàng thì kho đã nhả hàng, thanh toán đã hoàn chưa? |
| Bất đồng bộ | Event đến chậm, đến sai thứ tự, đến hai lần thì sao? |
| Idempotency | Gửi lại cùng một yêu cầu có tạo tác dụng kép không? |
| Dữ liệu chuyển giao | Mã đơn, số tiền, địa chỉ có giữ nguyên qua từng hệ thống không? |
| Bù trừ (compensation) | Bước 4 thất bại thì bước 1–3 có được hoàn tác không? |

Syllabus về test pyramid (mục 5.1.6): test ở tầng trên là end-to-end, phức tạp, chậm hơn, kiểm một phần chức năng lớn, nên thường chỉ cần ít test. Luồng end-to-end cần được chọn lọc, không phủ mọi tổ hợp.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Hoàn tiền hai lần

**Tình huống minh họa.** Cổng thanh toán gửi callback "hoàn tiền thành công" hai lần do retry mạng. Hệ thống xử lý cả hai: ví của khách được cộng tiền hai lần. Bộ test có đủ 0-switch, nhưng không có case nào thử event "xác nhận hoàn tiền" ở trạng thái "Đã hoàn tiền", vì đó là một ô trống trong state table.

Senior đọc state table theo câu hỏi "event nào có thể đến lại?", đặc biệt event từ hệ thống ngoài. Những ô đó được ưu tiên cao nhất trong số transition không hợp lệ, kể cả khi không làm đủ all transitions coverage.

### 2. Quay lại một trạng thái bằng đường khác

**Tình huống minh họa.** Yêu cầu hoàn tiền bị "yêu cầu bổ sung", khách bổ sung, quay về "Đang xét". Lần này người duyệt yêu cầu bổ sung thêm lần nữa, và hệ thống tự từ chối ngay vì bộ đếm 3 ngày không được đặt lại từ lần đầu.

0-switch không bắt được lỗi này: từng transition riêng lẻ đều đúng. Cặp "khách bổ sung → yêu cầu bổ sung" (một cặp 1-switch) mới bắt được. Senior chỉ làm 1-switch cho các trạng thái có nhiều đường vào và có dữ liệu thay đổi theo đường vào, không làm cho toàn bộ mô hình.

### 3. Mô hình trạng thái do tester vẽ, không có trong đặc tả

**Tình huống minh họa.** Đặc tả chỉ có danh sách màn hình và nút. Tester tự vẽ state diagram cho yêu cầu hoàn tiền rồi mang đến buổi refinement; PO và developer phát hiện họ hiểu khác nhau về việc khách có được hủy yêu cầu khi đang xét hay không.

Vẽ mô hình là một dạng static testing của test basis. Senior không đợi đặc tả có sẵn diagram; mô hình do tester vẽ được review với PO và developer trước khi viết case.

### 4. End-to-end quá nhiều

**Tình huống minh họa.** Đội có 180 test end-to-end tự động qua giao diện, chạy 3 giờ, 15% fail ngẫu nhiên mỗi lần. Không ai tin kết quả.

Senior giữ ít luồng end-to-end, chọn theo rủi ro và tần suất (ví dụ: mua và trả thẻ, mua và trả COD, hủy và hoàn tiền), chuyển phần kiểm logic chi tiết xuống tầng API và component, đúng tinh thần test pyramid (mục 5.1.6).

## Ví dụ: yêu cầu hoàn tiền trên ví điện tử

Bối cảnh giả định: ví điện tử "Ví B" xử lý yêu cầu hoàn tiền của khách.

### State diagram

```mermaid
stateDiagram-v2
    [*] --> DaGui
    DaGui --> DangXet: T1 nhận xử lý
    DangXet --> ChoBoSung: T2 yêu cầu bổ sung
    ChoBoSung --> DangXet: T3 khách bổ sung [trong 3 ngày]
    ChoBoSung --> TuChoi: T4 hết hạn bổ sung
    DangXet --> DaDuyet: T5 duyệt
    DangXet --> TuChoi: T6 từ chối / gửi thông báo
    DaDuyet --> DaHoan: T7 xác nhận hoàn tiền / cộng ví
    TuChoi --> [*]
    DaHoan --> [*]
```

Tên trạng thái: DaGui (Đã gửi), DangXet (Đang xét), ChoBoSung (Chờ bổ sung), DaDuyet (Đã duyệt), TuChoi (Từ chối), DaHoan (Đã hoàn tiền).

### State table

E1 nhận xử lý, E2 yêu cầu bổ sung, E3 khách bổ sung, E4 hết hạn, E5 duyệt, E6 từ chối, E7 xác nhận hoàn tiền. Ô "–" là transition không hợp lệ.

| Trạng thái | E1 | E2 | E3 | E4 | E5 | E6 | E7 |
|---|---|---|---|---|---|---|---|
| Đã gửi | Đang xét | – | – | – | – | – | – |
| Đang xét | – | Chờ bổ sung | – | – | Đã duyệt | Từ chối | – |
| Chờ bổ sung | – | – | Đang xét | Từ chối | – | – | – |
| Đã duyệt | – | – | – | – | – | – | Đã hoàn |
| Từ chối | – | – | – | – | – | – | – |
| Đã hoàn | – | – | – | – | – | – | – |

6 × 7 = 42 ô: 7 transition hợp lệ, 35 transition không hợp lệ.

### 0-switch: 3 test case phủ 7 transition

| ID | Chuỗi | Transition |
|---|---|---|
| TC-01 | Đã gửi → Đang xét → Đã duyệt → Đã hoàn | T1, T5, T7 |
| TC-02 | Đã gửi → Đang xét → Chờ bổ sung → Đang xét → Từ chối | T1, T2, T3, T6 |
| TC-03 | Đã gửi → Đang xét → Chờ bổ sung → Từ chối (hết hạn) | T1, T2, T4 |

Coverage: 7/7 transition hợp lệ (100% 0-switch), 6/6 trạng thái.

### 1-switch: 9 cặp

| Trạng thái giữa | Đường vào | Đường ra | Cặp |
|---|---|---|---|
| Đang xét | T1, T3 | T2, T5, T6 | T1-T2, T1-T5, T1-T6, T3-T2, T3-T5, T3-T6 |
| Chờ bổ sung | T2 | T3, T4 | T2-T3, T2-T4 |
| Đã duyệt | T5 | T7 | T5-T7 |

Ba case 0-switch phủ 6 cặp: T1-T5, T5-T7 (TC-01); T1-T2, T2-T3, T3-T6 (TC-02); T2-T4 (TC-03). Còn thiếu T1-T6, T3-T2, T3-T5. Thêm:

| ID | Chuỗi | Cặp mới | Điều cần kiểm thêm |
|---|---|---|---|
| TC-04 | Đã gửi → Đang xét → Từ chối | T1-T6 | Thông báo từ chối gửi đúng |
| TC-05 | Đã gửi → Đang xét → Chờ bổ sung → Đang xét → Chờ bổ sung → Đang xét → Đã duyệt → Đã hoàn | T3-T2, T3-T5 | Hạn 3 ngày được đặt lại ở lần bổ sung thứ hai; người duyệt thấy hồ sơ bổ sung mới nhất |

5 case đạt 9/9 cặp (100% 1-switch theo cách đếm ở trên).

### Transition không hợp lệ ưu tiên

Không chạy đủ 35 ô; chọn theo bảng ưu tiên ở phần khái niệm, mỗi case một transition không hợp lệ:

| ID | Trạng thái | Event | Lý do ưu tiên | Expected |
|---|---|---|---|---|
| TC-06 | Đã hoàn | E7 (callback lặp) | Tác dụng kép về tiền | Bỏ qua, không cộng ví lần hai, ghi log |
| TC-07 | Chờ bổ sung | E5 duyệt | Nhảy cóc bỏ qua kiểm soát | Từ chối thao tác, trạng thái giữ nguyên |
| TC-08 | Từ chối | E3 khách bổ sung muộn | Hệ thống ngoài hoặc người dùng gửi muộn | Báo yêu cầu đã đóng |
| TC-09 | Đang xét | E7 | Callback đến trước khi duyệt | Từ chối, cảnh báo vận hành |
| TC-10 | Đã duyệt | E6 từ chối | Đổi quyết định sau khi duyệt | Theo quy tắc (cần hỏi PO): chặn hoặc yêu cầu cấp duyệt cao hơn |

TC-10 lộ ra một câu hỏi cho test basis: sau khi duyệt có được đổi ý không. Đây là giá trị của việc nhìn vào từng ô trống.

### Luồng end-to-end liên quan

Một scenario end-to-end chọn theo rủi ro: khách mua hàng bằng ví → shop hủy đơn → yêu cầu hoàn tiền tự động tạo → duyệt → ví được cộng tiền → sổ kế toán ghi nhận khoản hoàn. Kiểm: số tiền khớp ở 3 hệ thống, mã đơn xuyên suốt, callback lặp không cộng hai lần, báo cáo đối soát cuối ngày khớp.

## Lỗi hay gặp

- **Chỉ test luồng chính và gọi đó là state transition testing.** Cần đo coverage theo trạng thái, transition hoặc cặp transition.
- **Quên transition không hợp lệ.** Ô trống trong state table là nơi chứa lỗi tác dụng kép và bỏ qua kiểm soát.
- **Nhiều transition không hợp lệ trong một case.** Gây defect masking (mục 4.2.4).
- **Không kiểm action và dữ liệu, chỉ kiểm trạng thái.** Đúng trạng thái nhưng email không gửi, ví không cộng vẫn là lỗi.
- **Bỏ qua guard condition.** "Khách bổ sung [trong 3 ngày]" cần biên: đúng 3 ngày và quá 3 ngày (kết hợp BVA).
- **Làm 1-switch cho toàn bộ mô hình.** Tốn nhiều, ít giá trị ở trạng thái chỉ có một đường vào.
- **End-to-end thay cho mọi tầng test.** Chậm, dễ flaky, khó chẩn đoán (mục 5.1.6).
- **Không kiểm khớp trạng thái giữa các hệ thống.** Mỗi hệ thống đúng riêng nhưng sai khi ghép.

## Câu hỏi tự kiểm

1. State table có 5 trạng thái, 6 event, 8 transition hợp lệ. Có bao nhiêu transition không hợp lệ? Thời gian chỉ đủ thử 6 trong số đó. Bạn chọn thế nào?

<details><summary>Đáp án gợi ý</summary>

5 × 6 = 30 ô, 30 − 8 = 22 transition không hợp lệ.

Chọn 6 theo rủi ro:
- Event có thể lặp lại gây tác dụng kép (thanh toán, hoàn tiền, gửi mã).
- Event bỏ qua bước kiểm soát (duyệt khi chưa đủ hồ sơ).
- Event từ hệ thống ngoài đến sai thời điểm.
- Event từ vai trò không có quyền.

Mỗi case một transition không hợp lệ (mục 4.2.4). Báo cáo ghi rõ: đạt 100% valid transitions, all transitions coverage là (8 + 6)/30 ≈ 47%, và lý do chọn. Nếu là phần mềm safety-critical, syllabus nói all transitions nên là tối thiểu, nên phải xin thêm thời gian, không cắt.

</details>

2. Bộ test đạt 100% 0-switch, nhưng production vẫn có lỗi: lần bổ sung hồ sơ thứ hai bị tự từ chối vì hạn không được đặt lại. Vì sao 0-switch không bắt được, và bạn sẽ thay đổi gì?

<details><summary>Đáp án gợi ý</summary>

0-switch kiểm từng transition riêng; lỗi nằm ở tổ hợp "vào Đang xét bằng T3 rồi ra bằng T2", tức phụ thuộc lịch sử. Cặp đó là coverage item của 1-switch.

Thay đổi: với các trạng thái có nhiều đường vào và có dữ liệu đi kèm (bộ đếm, người xử lý), thêm 1-switch cho cặp liên quan. Không cần 1-switch cho toàn mô hình. Thêm vào checklist error guessing: "trạng thái lặp lại: bộ đếm, hạn có được đặt lại không".

</details>

3. Đặc tả không có state diagram, chỉ có mô tả màn hình. Có nên tự vẽ mô hình không, và vẽ xong làm gì?

<details><summary>Đáp án gợi ý</summary>

Nên, nếu đối tượng có vòng đời. Vẽ mô hình buộc mình trả lời các câu hỏi đặc tả bỏ ngỏ: event nào hợp lệ ở trạng thái nào, ai được kích hoạt, có quay lại được không.

Vẽ xong mang đi review với PO và developer trước khi viết case: mô hình là cách đánh giá test basis (mục 1.4.1). Bất đồng giữa các bên là defect của yêu cầu, tìm được trước khi code. Sau đó mới thiết kế case theo tiêu chí coverage đã thống nhất.

</details>

4. Developer nói: "Callback thanh toán đến hai lần là lỗi của cổng thanh toán, không phải của mình." Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

Retry là hành vi bình thường của hệ thống phân tán; nhiều cổng thanh toán còn chủ động gửi lại callback khi không nhận được phản hồi. Hệ thống nhận callback phải xử lý idempotent: callback lặp không tạo tác dụng kép.

Đề xuất: thêm case transition không hợp lệ "xác nhận hoàn tiền ở trạng thái Đã hoàn", và test tích hợp có service virtualization gửi callback trùng, trễ, sai thứ tự. Đây là rủi ro tiền thật; trách nhiệm thuộc về ai không thay đổi việc khách bị ảnh hưởng.

</details>

5. Đội có 180 test end-to-end, chạy 3 giờ, 15% fail ngẫu nhiên. Quản lý muốn thêm 50 test nữa cho tính năng mới. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Không thêm. Bộ test không ai tin thì thêm test chỉ thêm nhiễu.

- Phân loại 180 test: luồng nào là luồng nghiệp vụ quan trọng xuyên hệ thống (giữ), luồng nào kiểm logic có thể kiểm ở API hoặc component (chuyển xuống).
- Sửa hoặc cách ly test flaky.
- Với tính năng mới: 2–3 luồng end-to-end theo rủi ro, phần còn lại ở tầng dưới.

Syllabus về test pyramid: tầng trên chậm, kiểm phần lớn, nên chỉ cần ít test (mục 5.1.6). Đánh đổi: chuyển xuống tầng dưới cần thời gian của developer; bù lại là phản hồi nhanh và tin được.

</details>

6. Guard "khách bổ sung [trong 3 ngày]". Bạn kết hợp state transition với kỹ thuật nào, và chọn dữ liệu ra sao?

<details><summary>Đáp án gợi ý</summary>

Kết hợp với BVA trên thời gian. Hỏi trước: 3 ngày tính theo 72 giờ hay đến hết ngày thứ 3, theo giờ nào, đếm từ lúc chuyển trạng thái hay lúc gửi thông báo.

Giả sử 72 giờ, độ phân giải phút: bổ sung ở 71:59 (vẫn trong hạn, T3), 72:00 (biên, theo quy tắc ≤ hay <), 72:01 (đã hết hạn, T4 lẽ ra đã xảy ra). Thêm case event hết hạn và event bổ sung đến gần như cùng lúc: hệ thống chọn thế nào. Môi trường test cần chỉnh được đồng hồ hoặc cấu hình được thời hạn.

</details>

7. PO hỏi: "Use case testing không còn trong CTFL v4, vậy mình bỏ được không?"

<details><summary>Đáp án gợi ý</summary>

Syllabus là phạm vi của một chứng chỉ, không phải danh sách kỹ thuật được phép dùng. Use case testing bị bỏ khỏi CTFL v4.0 và vẫn còn ở syllabus Advanced Test Analyst (release notes của CTFL v4.0.1).

Câu hỏi đúng là: tính năng này có luồng người dùng nhiều bước, có nhánh thay thế và ngoại lệ không? Nếu có, scenario và use case vẫn là cách hiệu quả để tìm lỗi ở chỗ các bước nối nhau. Với Agile, cùng ý này được thể hiện qua acceptance criteria dạng scenario và ATDD (mục 4.5.2, 4.5.3).

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.1, 4.2.4 (State Transition Testing, defect masking), 4.5.2, 4.5.3, 5.1.6 (test pyramid), và phần release notes (use case testing bị bỏ, vẫn có ở Advanced Test Analyst): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Mermaid, cú pháp state diagram: https://mermaid.js.org/syntax/stateDiagram.html
- Nhận định (không có trong syllabus CTFL): 1-switch coverage và cách đếm, bảng ưu tiên transition không hợp lệ, cách dùng use case và scenario testing, các khía cạnh kiểm của luồng end-to-end.
