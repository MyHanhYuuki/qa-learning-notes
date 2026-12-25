# Bài 07: Hộp trắng: statement và branch coverage

Bài này trình bày phần white-box testing mà một tester cần nắm dù không viết unit test hằng ngày: statement coverage, branch coverage, cách đọc coverage report, và vì sao 100% coverage vẫn chưa đủ.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

## Khái niệm chính

### White-box testing theo syllabus

ISTQB CTFL v4.0.1, mục 4.1: kỹ thuật white-box (structure-based) dựa trên phân tích cấu trúc bên trong và cách xử lý của test object; vì test case phụ thuộc vào thiết kế, chúng chỉ được tạo sau khi có thiết kế hoặc code.

Mục 4.3 tập trung vào hai kỹ thuật vì phổ biến và đơn giản. Syllabus cũng nêu có các kỹ thuật white-box chặt hơn dùng trong môi trường safety-critical, mission-critical, high-integrity, và các kỹ thuật white-box ở test level cao hơn (ví dụ API testing); những kỹ thuật này nằm ngoài CTFL.

### Statement coverage

Mục 4.3.1:

| Điểm | Nội dung |
|---|---|
| Coverage item | Câu lệnh thực thi được (executable statement) |
| Công thức | Số câu lệnh đã chạy / tổng số câu lệnh thực thi được, tính theo % |
| 100% bảo đảm | Mọi câu lệnh chạy ít nhất một lần, nên câu lệnh chứa defect sẽ được thực thi và có thể gây failure |
| Không bảo đảm | Phát hiện defect phụ thuộc dữ liệu (ví dụ chia cho 0 chỉ lỗi khi mẫu số bằng 0); kiểm hết logic quyết định, vì có thể chưa chạy hết các branch |

### Branch coverage

Mục 4.3.2:

| Điểm | Nội dung |
|---|---|
| Branch | Một lần chuyển điều khiển giữa hai node trong control flow graph; có thể vô điều kiện (code thẳng) hoặc có điều kiện (kết quả của quyết định) |
| Branch có điều kiện | Kết quả true hoặc false của `if...then`; một nhánh của `switch/case`; quyết định thoát hay tiếp tục vòng lặp |
| Công thức | Số branch đã chạy / tổng số branch, tính theo % |
| Không bảo đảm | Phát hiện defect chỉ lộ ra khi chạy một path cụ thể |
| Quan hệ | Branch coverage bao hàm (subsume) statement coverage: 100% branch thì 100% statement, nhưng không ngược lại |

Phần release notes của CTFL v4.0.1 giải thích vì sao syllabus đổi từ decision coverage sang branch coverage: branch coverage phổ biến hơn trong thực tế; các chuẩn định nghĩa "decision" khác nhau; và câu cũ "100% decision coverage thì 100% statement coverage" sai với chương trình không có quyết định nào.

### Giá trị của white-box testing

Mục 4.3.3:

| Điểm mạnh | Điểm yếu |
|---|---|
| Xét toàn bộ phần code đã cài, nên phát hiện được defect kể cả khi đặc tả mơ hồ, lỗi thời hoặc thiếu | Nếu phần mềm không cài một yêu cầu, white-box không phát hiện được defect do thiếu sót đó (defect of omission) |
| Dùng được trong static testing: dry run code, review code chưa chạy được, pseudocode, logic mô hình hóa bằng control flow graph | |
| Cho số đo coverage khách quan và thông tin để sinh thêm test | Chỉ làm black-box thì không đo được coverage code thật |

### Đọc coverage report

Công cụ đo coverage khác nhau đặt tên cột khác nhau. Bảng dưới là định dạng minh họa, gần với các công cụ phổ biến (nhận định):

| Cột | Ý nghĩa | Đọc thế nào |
|---|---|---|
| Statements | % câu lệnh đã chạy | Tương ứng statement coverage (mục 4.3.1) |
| Branches | % branch đã chạy | Tương ứng branch coverage (mục 4.3.2); thường thấp hơn statements |
| Functions | % hàm được gọi ít nhất một lần | Hàm 0% là vùng hoàn toàn chưa test |
| Lines | % dòng có code đã chạy | Gần statements; một dòng có thể chứa nhiều câu lệnh |
| Uncovered lines | Dòng chưa chạy | Chỗ bắt đầu đọc code để tìm test còn thiếu |

Câu hỏi senior đặt khi đọc report (nhận định):

- Phần nào có branches thấp hơn hẳn statements? Đó thường là `if` không có `else` hoặc nhánh xử lý lỗi chưa từng chạy.
- Dòng chưa chạy là gì: xử lý lỗi, nhánh nghiệp vụ hiếm, hay code chết?
- Coverage được đo từ bộ test nào (unit, API, end-to-end)? Con số gộp từ mọi tầng che mất tầng nào yếu.
- Test chạm vào code đó có assertion kiểm kết quả không, hay chỉ chạy qua?

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. 100% coverage, không có assertion

**Tình huống minh họa.** Đội đặt quality gate "coverage ≥ 85%" trong CI. Sau vài tháng, coverage đạt 91%, nhưng defect lọt ra production không giảm. Review ngẫu nhiên 30 unit test: 11 test gọi hàm rồi không kiểm kết quả, hoặc chỉ kiểm "không ném exception".

Coverage đo code đã được chạy, không đo code đã được kiểm. Senior đề xuất review chất lượng test song song với chỉ số coverage: mỗi test có assertion về kết quả nghiệp vụ; theo dõi defect lọt theo module, không chỉ theo con số coverage. Công cụ mutation testing có thể giúp đo khả năng phát hiện lỗi của bộ test, nhưng nằm ngoài CTFL.

### 2. Coverage chỉ ra vùng chưa test, không chỉ ra yêu cầu bị thiếu

**Tình huống minh họa.** Module tính phí có 100% branch coverage. Sau release, phát hiện quy định mới "miễn phí giao cho đơn quà tặng doanh nghiệp" chưa hề được cài. Không có dòng code nào, nên không có gì để coverage báo là chưa chạy.

Đúng như mục 4.3.3: white-box không phát hiện defect of omission. Senior dùng white-box để tìm phần code chưa test, và dùng traceability từ yêu cầu (mục 1.4.4) cùng kỹ thuật black-box để tìm yêu cầu chưa được cài.

### 3. Tester dùng coverage report thế nào

**Tình huống minh họa.** Tester system test hỏi developer: "Bộ test của tôi chạm vào bao nhiêu phần code?" Đội bật đo coverage trên môi trường test trong một vòng regression thủ công. Kết quả cho thấy toàn bộ nhánh xử lý "hoàn tiền một phần" chưa từng chạy, dù bộ test có 300 case.

Tester không cần viết unit test để hưởng lợi từ white-box. Đo coverage trong lúc chạy test hệ thống cho biết vùng nào bộ test black-box bỏ sót (mục 4.3.3 nói chỉ làm black-box thì không có số đo coverage code thật). Senior dùng kết quả để thêm test cho vùng rủi ro, không để chạy theo con số.

### 4. Đặt mục tiêu coverage theo rủi ro

**Tình huống minh họa.** Quản lý yêu cầu 90% branch coverage cho mọi module, kể cả màn hình cấu hình nội bộ ít dùng, trong khi module thanh toán chỉ đạt 70%.

Một con số cho mọi module dẫn đến dồn công vào chỗ dễ tăng số. Senior đề xuất mục tiêu khác nhau theo rủi ro (mục 5.2.3: kết quả phân tích rủi ro quyết định kỹ thuật và mức coverage cần đạt): module tiền và phân quyền mục tiêu cao, kèm review test; module ít rủi ro mục tiêu thấp hơn.

## Ví dụ: hàm tính phí giao hàng

Yêu cầu: phí cơ bản 30.000 đ; đơn từ 500.000 đ trở lên hoặc khách VIP thì miễn phí cơ bản; giao ngoại thành cộng thêm 20.000 đ.

```javascript
function phiGiao(tongTien, laVip, noiThanh) {
  let phi = 30000;                          // S1
  if (tongTien >= 500000 || laVip) {        // D1
    phi = 0;                                // S2
  }
  if (!noiThanh) {                          // D2
    phi = phi + 20000;                      // S3
  }
  return phi;                               // S4
}
```

### Control flow graph

```mermaid
flowchart TD
    A["S1: phi = 30000"] -- "e1" --> D1{"D1: tongTien >= 500000<br/>hoặc laVip?"}
    D1 -- "e2: true" --> S2["S2: phi = 0"]
    D1 -- "e3: false" --> D2{"D2: ngoại thành?"}
    S2 -- "e4" --> D2
    D2 -- "e5: true" --> S3["S3: phi += 20000"]
    D2 -- "e6: false" --> S4["S4: return phi"]
    S3 -- "e7" --> S4
```

Mỗi cạnh của graph là một branch (mục 4.3.2). Graph có 7 branch:

| Branch | Cạnh | Loại |
|---|---|---|
| e1 | S1 → D1 | Vô điều kiện |
| e2 | D1 → S2 (true) | Có điều kiện |
| e3 | D1 → D2 (false) | Có điều kiện |
| e4 | S2 → D2 | Vô điều kiện |
| e5 | D2 → S3 (true) | Có điều kiện |
| e6 | D2 → S4 (false) | Có điều kiện |
| e7 | S3 → S4 | Vô điều kiện |

Theo CTFL, mẫu số branch coverage là tổng số branch, gồm cả 3 branch vô điều kiện, nên mẫu số là 7. Nhiều công cụ đo coverage phổ biến chỉ đếm branch có điều kiện (ở đây là 4: e2, e3, e5, e6), nên cột Branches trong report có thể khác con số tính tay theo CTFL (nhận định). Khi làm bài thi CTFL, đếm theo định nghĩa của syllabus.

### Từ statement đến branch

| Test | tongTien | laVip | noiThanh | Expected | Statement | Branch |
|---|---|---|---|---|---|---|
| T1 | 600.000 | false | false | 20.000 | S1, S2, S3, S4 (4/4 = 100%) | e1, e2, e4, e5, e7 (5/7 ≈ 71%) |
| T2 | 100.000 | false | true | 30.000 | S1, S4 (2/4 = 50%) | e1, e3, e6 (3/7 ≈ 43%) |

- Chỉ T1: 100% statement, 5/7 ≈ 71% branch theo CTFL (e3, e6 chưa chạy). Nếu công cụ chỉ đếm branch có điều kiện, T1 đạt 2/4 = 50%. Hai con số khác nhau vì khác mẫu số, không phải vì khác số cạnh đã chạy: cả hai cách đều cho thấy nhánh false của D1 và D2 chưa chạy. Đây là minh họa cho mục 4.3.1: 100% statement không bảo đảm đã kiểm hết logic quyết định.
- T1 + T2: 7/7 = 100% branch (và vì thế 100% statement, mục 4.3.2).

### Vì sao 100% branch vẫn chưa đủ

Giả sử developer cài sai theo ba cách. Bộ T1 + T2 có bắt được không?

| Defect giả định | T1 + T2 có bắt được? | Lý do | Kỹ thuật bổ sung |
|---|---|---|---|
| `tongTien > 500000` thay cho `>=` | Không | Cả hai test cách xa biên | BVA: 500.000 và 499.999 ([Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md)) |
| Bỏ hẳn điều kiện `laVip` khỏi D1 | Không | Không test nào có laVip = true; branch D1-true vẫn được phủ nhờ tongTien | Kiểm từng điều kiện trong quyết định ghép; decision table cho các tổ hợp ([Bài 03](03-bang-quyet-dinh-va-cay-phan-loai.md)) |
| Yêu cầu "đơn quà tặng doanh nghiệp miễn phí" chưa được cài | Không | Không có code nên không có branch nào chưa phủ | Traceability yêu cầu (mục 1.4.4), black-box |

Thêm T3 (500.000, false, true, expected 0) và T4 (100.000, true, true, expected 0) bắt được hai defect đầu. Defect thứ ba chỉ bắt được từ phía yêu cầu.

Về path: có 4 path (D1 true/false × D2 true/false), branch coverage chỉ cần 2. Defect chỉ lộ ở một path cụ thể (ví dụ VIP ngoại thành) có thể lọt dù 100% branch, đúng như mục 4.3.2 nêu.

### Đọc một coverage report (minh họa)

| File | Statements | Branches | Functions | Lines | Uncovered lines |
|---|---|---|---|---|---|
| phi-giao.js | 100% | 100% | 100% | 100% | |
| hoan-tien.js | 88% | 61% | 100% | 88% | 42–47, 63 |
| khuyen-mai.js | 45% | 30% | 50% | 45% | 12–80 |

Đọc:

- `phi-giao.js` 100% mọi cột, nhưng như trên, vẫn có thể còn defect biên và điều kiện ghép.
- `hoan-tien.js`: branches thấp hơn statements nhiều, nhiều khả năng các nhánh xử lý lỗi hoặc hoàn tiền một phần chưa chạy. Mở dòng 42–47 trước, vì liên quan tiền.
- `khuyen-mai.js`: một nửa số hàm chưa được gọi. Hỏi: code chết hay tính năng chưa test? Nếu là tính năng đang chạy trên production, đây là rủi ro lớn nhất trong báo cáo.

## Lỗi hay gặp

- **Coi 100% coverage là "không còn bug".** Coverage cho biết code đã chạy, không cho biết kết quả đã được kiểm đúng.
- **Nhầm statement với branch.** 100% statement có thể chưa đạt 100% branch; ở ví dụ phí giao, T1 đạt 100% statement nhưng chỉ 5/7 branch (mục 4.3.1, 4.3.2).
- **Quên defect of omission.** Code không có thì coverage không báo thiếu (mục 4.3.3).
- **Chỉ xem con số tổng.** Con số gộp che mất module rủi ro cao có coverage thấp.
- **Test không có assertion để tăng coverage.** Tăng số mà không tăng khả năng phát hiện lỗi.
- **Một mục tiêu coverage cho mọi module.** Mục tiêu nên theo rủi ro (mục 5.2.3).
- **Nghĩ white-box chỉ dành cho developer.** Tester dùng được coverage đo trong lúc chạy system test để tìm vùng bộ test bỏ sót, và dùng control flow để review logic (mục 4.3.3).

## Câu hỏi tự kiểm

1. Một hàm có 10 câu lệnh và 3 câu lệnh `if` không có `else`. Bộ test đạt 100% statement coverage. Bạn có thể kết luận gì về branch coverage?

<details><summary>Đáp án gợi ý</summary>

Không kết luận được là 100%. Với `if` không có `else`, một test đi qua nhánh true chạy hết mọi câu lệnh, nhưng nhánh false (bỏ qua thân `if`) có thể chưa bao giờ chạy. Mục 4.3.1: 100% statement không bảo đảm đã chạy hết các branch.

Chiều ngược lại thì chắc chắn: 100% branch luôn kéo theo 100% statement (mục 4.3.2). Muốn biết branch coverage thì đo, hoặc thêm test đi qua nhánh false của từng `if`.

</details>

2. CI có quality gate "coverage ≥ 85%", coverage đang 91%, nhưng defect lọt production không giảm. Bạn điều tra thế nào?

<details><summary>Đáp án gợi ý</summary>

- Xem coverage là statements hay branches; branches thường thấp hơn đáng kể.
- Lấy mẫu test để kiểm assertion: test có kiểm kết quả nghiệp vụ hay chỉ chạy qua code.
- Đối chiếu defect lọt với code: defect nằm ở dòng đã được phủ (test yếu), dòng chưa phủ (thiếu test), hay yêu cầu chưa cài (omission, mục 4.3.3)?
- Xem coverage theo module rủi ro, không chỉ con số tổng.

Đề xuất: giữ gate nhưng thêm review chất lượng test và chỉ số defect lọt theo module. Con số coverage là điều kiện cần, không phải điều kiện đủ.

</details>

3. Developer nói: "Module này đạt 100% branch coverage rồi, tester không cần test nữa." Bạn trả lời thế nào?

<details><summary>Đáp án gợi ý</summary>

100% branch không bảo đảm:
- Defect phụ thuộc dữ liệu, như biên lệch (`>` thay `>=`) hay chia cho 0 (mục 4.3.1).
- Defect chỉ lộ ở một path cụ thể (mục 4.3.2).
- Defect do điều kiện ghép, khi một điều kiện con không bao giờ được thử.
- Defect do yêu cầu chưa được cài (mục 4.3.3).
- Unit test không kiểm tích hợp, dữ liệu thật và luồng người dùng.

Cách phối hợp tốt hơn: dựa vào coverage để biết tầng unit đã chắc ở đâu, tester giảm test trùng lặp ở đó và dồn sang biên, tổ hợp điều kiện, tích hợp, luồng end-to-end.

</details>

4. Bạn là tester system test, không viết unit test. Coverage report giúp gì cho công việc của bạn?

<details><summary>Đáp án gợi ý</summary>

- Bật đo coverage trong lúc chạy regression thủ công hoặc tự động ở tầng hệ thống: thấy nhánh nào bộ test black-box chưa từng chạm (mục 4.3.3 nói chỉ làm black-box thì không có số đo coverage thật).
- Đọc dòng chưa phủ cùng developer: là xử lý lỗi, nhánh nghiệp vụ hiếm hay code chết. Nhánh nghiệp vụ hiếm có rủi ro thì thêm test.
- Dùng coverage để ưu tiên regression: syllabus có chiến lược coverage-based prioritization, chạy trước test có coverage cao hoặc coverage bổ sung cao nhất (mục 5.1.5).

</details>

5. Hàm có điều kiện `if (tuoi >= 18 && daXacThuc)`. Hai test (20, true) và (15, false) đạt 100% branch. Có vấn đề gì không?

<details><summary>Đáp án gợi ý</summary>

Có. Hai test phủ cả nhánh true và false nhưng không bao giờ thử trường hợp chỉ một điều kiện sai: (20, false) và (17, true). Nếu developer viết nhầm `||`, test (20, true) vẫn true, test (15, false) vẫn false: cả hai pass.

Bổ sung: mỗi điều kiện con được thử riêng khi điều kiện kia đúng, cộng BVA cho tuổi (17, 18). Các tiêu chí kiểm điều kiện ghép một cách chặt hơn (dùng trong môi trường safety-critical) nằm ngoài CTFL (mục 4.3); ở mức CTFL, decision table và BVA đã giúp phát hiện loại lỗi này.

</details>

6. Quản lý muốn đặt mục tiêu 90% branch coverage cho mọi module. Bạn góp ý gì?

<details><summary>Đáp án gợi ý</summary>

Một mục tiêu chung dẫn đến dồn công vào module dễ tăng số (code đơn giản, ít rủi ro), trong khi module khó và quan trọng vẫn thấp.

Đề xuất mục tiêu theo rủi ro (mục 5.2.3: phân tích rủi ro quyết định kỹ thuật và mức coverage): tiền, phân quyền, dữ liệu cá nhân mục tiêu cao, kèm review test và test biên; cấu hình nội bộ ít dùng mục tiêu thấp hơn. Theo dõi xu hướng (coverage code mới không thấp hơn ngưỡng) thay vì con số tuyệt đối cho code cũ.

</details>

7. Coverage report cho thấy một file 0% functions, đang chạy trên production. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Trước tiên xác định file đó có thật sự được dùng không: hỏi developer, tìm nơi gọi, xem log production.

- Nếu là code chết: đề xuất xóa; code chết vẫn có thể bị kích hoạt nhầm và làm nhiễu báo cáo.
- Nếu đang được dùng: đây là vùng hoàn toàn chưa test. Đánh giá rủi ro (chức năng gì, ảnh hưởng ai), thêm test theo mức rủi ro, và ghi vào báo cáo như một rủi ro còn lại cho đến khi có test.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.4.4, 4.1, 4.3 (White-Box Test Techniques), 4.3.1 (statement coverage), 4.3.2 (branch coverage), 4.3.3 (value of white-box testing), 5.1.5, 5.2.3, và phần release notes (decision coverage đổi thành branch coverage): https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Nhận định (không có trong syllabus CTFL): tên cột và cách đọc coverage report, mutation testing, chất lượng assertion, mục tiêu coverage theo rủi ro áp vào CI.
