# Bài 01: Phân tích defect và nguyên nhân gốc

Bài này trình bày cách phân tích một tập defect để hiểu quy trình đang hở ở đâu: phân loại defect theo nơi sinh ra và nơi phát hiện, tính defect leakage theo giai đoạn, phân tích nguyên nhân gốc bằng 5 Whys và fishbone, tổ chức postmortem không đổ lỗi, và viết hành động phòng ngừa đo được.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Chuỗi error, defect, failure, root cause ở mức định nghĩa đã có ở [qa-fundamentals Bài 01](../qa-fundamentals/01-qa-qc-testing.md); vòng đời defect và triage ở [qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md); công thức DDP và escape rate ở [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md#công-thức-các-metric-thường-dùng). Bài này không nhắc lại các phần đó.

## Khái niệm chính

### Nền tảng từ syllabus

ISTQB CTFL v4.0, mục 1.2.3: root cause là lý do nền tảng khiến một vấn đề xảy ra, ví dụ một tình huống dẫn tới error. Root cause được xác định qua root cause analysis, thường làm khi có failure hoặc khi phát hiện defect. Xử lý root cause, ví dụ loại bỏ nó, được cho là ngăn hoặc giảm tần suất các failure và defect tương tự.

Ba ý khác của syllabus làm nền cho bài này:

| Ý | Mục | Liên quan đến phân tích defect |
|---|---|---|
| Defect ở work product sinh ra sớm, nếu không bị phát hiện, thường dẫn tới work product sai về sau | 1.2.3 | Lý do phải biết defect sinh ra ở đâu, không chỉ bị bắt ở đâu |
| Early testing tiết kiệm thời gian và tiền; defect gỡ sớm không sinh defect ở sản phẩm dẫn xuất | 1.3, nguyên tắc 3 | Leakage theo giai đoạn đo đúng điều này |
| Defect tụ thành cụm; cụm dự đoán và cụm quan sát được là đầu vào cho risk-based testing | 1.3, nguyên tắc 4 | Phân tích theo module tìm ra cụm |
| Một mục tiêu của defect report là cung cấp ý tưởng cải tiến quy trình phát triển và quy trình test | 5.5 | RCA là cách biến defect report thành cải tiến |

### Nơi sinh ra và nơi phát hiện

Mỗi defect có hai mốc. Ghi cả hai thì mới phân tích được (nhận định):

| Thuộc tính | Câu hỏi | Giá trị thường dùng |
|---|---|---|
| Nơi sinh ra (origin, injection phase) | Sai lầm nằm trong work product nào? | Yêu cầu, thiết kế, code, cấu hình và hạ tầng, dữ liệu, test (test sai) |
| Nơi phát hiện (detection phase) | Hoạt động nào bắt được nó? | Review yêu cầu, review code, unit test, integration test, system test, UAT, production |
| Loại defect | Bản chất lỗi là gì? | Logic, tính toán, xử lý dữ liệu, tích hợp, giao diện, hiệu năng, bảo mật, thiếu chức năng |
| Trigger | Điều kiện nào làm nó lộ ra? | Giá trị biên, đồng thời, dữ liệu thật, cấu hình môi trường, chuỗi thao tác hiếm |

Nơi sinh ra thường chỉ xác định được sau khi developer sửa, vì lúc đó mới biết sai ở đâu. Vì vậy trường này nên do người sửa điền khi đóng defect, và được kiểm lại trong triage (nhận định).

### Defect leakage theo giai đoạn

Leakage của một giai đoạn là tỉ lệ defect sinh ra ở giai đoạn đó mà giai đoạn đó không bắt được, phải đến giai đoạn sau mới lộ. Công thức (nhận định, không có trong syllabus):

| Chỉ số | Công thức |
|---|---|
| Leakage của giai đoạn X | Số defect sinh ra ở X nhưng phát hiện sau X / tổng defect sinh ra ở X |
| Containment của giai đoạn X | 1 − leakage của X |
| Escape ra production | Số defect phát hiện ở production / tổng defect của release, trong một cửa sổ cố định |

Công cụ tính là ma trận nơi sinh ra × nơi phát hiện. Với mỗi hàng, ô "tại chỗ" là cột của hoạt động kiểm tra đầu tiên có thể bắt loại defect đó; mọi ô bên phải ô tại chỗ là leakage. Khi số hàng bằng số cột, các ô tại chỗ nằm trên đường chéo; ma trận thực tế thường không vuông, nên phải ghi rõ ô tại chỗ của từng hàng. Ví dụ đầy đủ ở phần [Ví dụ thực tế](#ví-dụ-thực-tế).

### 5 Whys

Kỹ thuật hỏi "vì sao" lặp lại cho tới khi chạm nguyên nhân có thể xử lý. Kỹ thuật gắn với Toyota: được Taiichi Ohno mô tả, gốc từ Sakichi Toyoda, và cũng bị chính người trong Toyota phê bình là quá đơn giản (Wikipedia, *Five whys*, nguồn thứ cấp). Các điểm yếu được nêu: người điều tra hay dừng ở triệu chứng; không vượt được hiểu biết sẵn có của người hỏi; người khác nhau hỏi ra kết quả khác nhau.

Cách dùng cho phần mềm (nhận định):

| Quy tắc | Vì sao |
|---|---|
| Hỏi hai nhánh: vì sao defect được sinh ra, và vì sao nó lọt qua các lớp kiểm | Một nhánh sửa sản phẩm, nhánh kia sửa quy trình test |
| Mỗi câu trả lời phải kiểm chứng được bằng dữ liệu (log, commit, ticket, test case) | Tránh chuỗi suy diễn hợp lý nhưng sai |
| Dừng khi tới nguyên nhân mà đội có quyền và khả năng sửa | Đi tiếp thành "vì thị trường cạnh tranh" là vô ích |
| Câu trả lời là "con người sơ suất" thì hỏi tiếp "vì sao hệ thống cho phép sơ suất đó gây hậu quả" | Đây là điểm chuyển sang blameless |
| Không nhất thiết đúng năm lần | Số năm là quy ước, không phải luật |

### Fishbone (biểu đồ Ishikawa)

Biểu đồ nhân quả do Kaoru Ishikawa phổ biến, xếp các nguyên nhân tiềm năng của một sự kiện theo nhóm. Trong sản xuất hay dùng nhóm 5M: Manpower, Machine, Material, Method, Measurement; có nơi mở rộng thành 8M (Wikipedia, *Ishikawa diagram*, nguồn thứ cấp).

Nhóm điều chỉnh cho phần mềm (nhận định):

| Nhóm | Câu hỏi gợi ý |
|---|---|
| Yêu cầu | Yêu cầu có mơ hồ, thiếu, mâu thuẫn? Có acceptance criteria cho trường hợp này không? |
| Thiết kế và code | Có review không? Có unit test cho nhánh này không? |
| Test | Test case có bao phủ điều kiện này không? Dữ liệu test có giống thật không? |
| Môi trường và cấu hình | Staging có khác production về cấu hình, dữ liệu, phiên bản dịch vụ phụ thuộc? |
| Quy trình và lịch | Có bị ép lịch, bỏ bước review, gộp nhiều thay đổi cuối sprint? |
| Con người và kiến thức | Người làm có đủ hiểu nghiệp vụ? Có bàn giao giữa người cũ và mới? |
| Công cụ và giám sát | Có cảnh báo nào lẽ ra phát hiện sớm hơn? |

5 Whys đi sâu theo một chuỗi; fishbone mở rộng ra nhiều nhánh. Hay dùng fishbone để liệt kê trước, rồi 5 Whys cho hai, ba nhánh có bằng chứng mạnh nhất (nhận định).

```mermaid
flowchart LR
    A["Defect hoặc cụm defect"] --> B["Ghi nơi sinh ra, nơi phát hiện"]
    B --> C["Ma trận, leakage theo giai đoạn"]
    C --> D["Fishbone: liệt kê nhánh"]
    D --> E["5 Whys cho 2, 3 nhánh có bằng chứng mạnh"]
    E --> F["Action item: người sở hữu, hạn, cách kiểm"]
    F --> G["Đo lại ở các release sau"]
    G -.->|"Chưa cải thiện"| D
```

*Hình: Trình tự phân tích dùng trong bài, từ dữ liệu defect tới action item được đo lại (nhận định, theo các mục ở trên và phần Ví dụ thực tế).*

### Postmortem không đổ lỗi

Google SRE định nghĩa: một postmortem thực sự blameless phải tập trung xác định các nguyên nhân góp phần gây ra sự cố mà không quy kết cá nhân hay đội nào có hành vi sai, và giả định mọi người liên quan đều có ý tốt. Việc bỏ đổ lỗi giúp mọi người tự tin báo vấn đề mà không sợ ([Google SRE Book, Postmortem Culture](https://sre.google/sre-book/postmortem-culture/)). Tài liệu SRE Workbook nêu xác định root cause và trigger là một trong những lý do quan trọng nhất để viết postmortem, và phê bình một bản postmortem mẫu vì action item thiếu các đặc điểm cần có ([Google SRE Workbook, Postmortem Culture](https://sre.google/workbook/postmortem-culture/)).

Một bản postmortem gọn gồm (nhận định, tham khảo cấu trúc của SRE Workbook):

| Phần | Nội dung |
|---|---|
| Tóm tắt | Chuyện gì, ảnh hưởng bao nhiêu người dùng hoặc tiền, kéo dài bao lâu |
| Dòng thời gian | Thời điểm đưa vào, phát hiện, xử lý, khắc phục; ai làm gì (theo vai trò, không theo tên để chê) |
| Nguyên nhân gốc và trigger | Nguyên nhân gốc thường nhiều hơn một; trigger là điều kiện làm nó lộ ra |
| Vì sao không phát hiện sớm hơn | Từng lớp kiểm: review, unit, integration, system, giám sát |
| Điều đã làm tốt | Để giữ lại, đúng tinh thần retrospective (CTFL mục 2.1.6) |
| Action item | Mỗi mục có người sở hữu, hạn, loại (ngăn, phát hiện, giảm thiệt hại), cách kiểm là đã xong |

### Hành động phòng ngừa: mạnh và yếu

Không phải hành động nào cũng ngăn được lần sau. Thứ tự từ mạnh đến yếu (nhận định):

| Mức | Loại hành động | Ví dụ |
|---|---|---|
| 1 | Loại bỏ khả năng sai bằng thiết kế | Dùng kiểu tiền tệ thập phân thay cho số thực; ràng buộc ở database |
| 2 | Tự động phát hiện | Thêm unit test, contract test, rule lint, kiểm tra trong pipeline |
| 3 | Giám sát và giảm thiệt hại | Cảnh báo khi tỉ lệ lỗi thanh toán tăng; feature flag để tắt nhanh |
| 4 | Bước kiểm trong quy trình | Checklist review cho mọi thay đổi về phí |
| 5 | Đào tạo, nhắc nhở | "Developer cần cẩn thận hơn với làm tròn" |

Action item chỉ có mức 4 và 5 là dấu hiệu RCA chưa tới nguyên nhân gốc.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật; chỗ nào dựa trên syllabus hoặc tài liệu thì ghi nguồn.

### 1. Không phải defect nào cũng đáng làm RCA

RCA đầy đủ cho một defect tốn 2–4 giờ công của 3–5 người. Làm cho mọi defect thì đội không còn thời gian test. Tiêu chí chọn hay dùng:

| Làm RCA đầy đủ | Làm RCA nhẹ (15 phút trong triage) | Không làm |
|---|---|---|
| Lỗi lọt production có ảnh hưởng tiền, dữ liệu, bảo mật | Defect severity cao bắt được muộn (UAT) | Lỗi giao diện nhỏ bắt đúng giai đoạn |
| Lỗi cùng loại lặp lại lần thứ ba | Defect bị reopen hai lần | Defect từ chối vì đúng thiết kế |
| Hotfix khẩn | Cụm defect mới nổi ở một module | |

Thay vì RCA từng con, gom định kỳ: mỗi release lấy toàn bộ defect, lập ma trận leakage, tìm hai, ba cụm lớn nhất rồi mới đào sâu. Một phân tích theo tập thường cho nhiều cải tiến hơn mười phân tích lẻ, vì nó cho thấy mẫu (nguyên tắc 4, mục 1.3).

### 2. RCA ra "tester sót" là RCA chưa xong

**Tình huống minh họa.** Ở app "Chợ Nhanh", phí trả chậm của tính năng "Mua trước trả sau" tính sai cho kỳ hạn rơi vào ngày 31. Lỗi lọt production, 212 khách bị thu thừa. Họp nhanh kết luận "tester không test ngày 31", action item là "bổ sung test case ngày 31".

Senior không dừng ở đó. Đặt câu hỏi theo hai nhánh:

| Nhánh | Câu hỏi | Kết quả khi kiểm |
|---|---|---|
| Vì sao sinh ra | Vì sao code tính sai? | Hàm cộng tháng tự viết, không dùng thư viện ngày |
| | Vì sao tự viết? | Không có quy ước dùng thư viện chung; module do đội mới làm |
| | Vì sao review không thấy? | Reviewer không có checklist cho logic ngày tháng |
| Vì sao lọt | Vì sao unit test không bắt? | Unit test chỉ có ngày 15 |
| | Vì sao system test không bắt? | Yêu cầu không nêu quy tắc ngày cuối tháng; tester thiết kế theo yêu cầu |
| | Vì sao yêu cầu không nêu? | Không ai hỏi trong refinement; không có danh sách điều kiện biên nghiệp vụ cho tính năng tài chính |

Action item mạnh nhất ở đây là mức 1 (dùng thư viện ngày, cấm tự cộng tháng bằng rule lint) và một mục về yêu cầu (bổ sung danh sách câu hỏi biên cho mọi tính năng có kỳ hạn). "Thêm test case ngày 31" vẫn cần, nhưng chỉ chặn đúng một lỗi.

Đánh đổi: phân tích sâu thì chạm tới đội khác (BA, developer). Cách giữ hòa khí là trình bày bằng câu hỏi và dữ liệu, mời họ cùng trả lời, và có ít nhất một action item cho chính đội test.

### 3. Giữ cho postmortem thực sự không đổ lỗi

Blameless không có nghĩa là không ai chịu trách nhiệm. Nó có nghĩa là trách nhiệm chuyển từ "ai sai" sang "ai sở hữu việc sửa hệ thống". Những dấu hiệu postmortem đang đổ lỗi:

| Dấu hiệu | Cách sửa |
|---|---|
| Tên người xuất hiện cùng động từ tiêu cực ("A quên…") | Viết theo vai trò và hành động: "bản cấu hình được áp dụng thủ công" |
| Người gây ra không được mời hoặc không dám nói | Người điều phối nói rõ mục đích từ đầu, quản lý trực tiếp không chủ trì |
| Action item là "nhắc nhở cá nhân" | Đổi thành thay đổi hệ thống ở mức 1–3 |
| Postmortem chỉ viết khi có người cần bị kỷ luật | Viết theo tiêu chí cố định (ảnh hưởng, severity), không theo cảm xúc |

**Tình huống minh họa.** Một bản cấu hình sai được áp dụng tay lên production. Quản lý muốn ghi tên người làm. Người điều phối hỏi: "Nếu ngày mai một người khác làm đúng thao tác đó, hệ thống có ngăn được không?" Câu trả lời là không, vì không có kiểm tra cấu hình tự động và không có môi trường thử cấu hình. Action item chuyển thành: cấu hình đi qua pipeline có kiểm tra, cấm áp dụng tay.

### 4. Theo dõi action item tới khi đo được

Syllabus nhấn mạnh cải tiến được đề xuất phải được theo dõi (mục 2.1.6). Thực tế hay gặp là action item nằm trong tài liệu postmortem rồi bị quên. Cách giữ:

- Action item thành ticket trong backlog thật, có người sở hữu và hạn.
- Mỗi tháng QA lead rà danh sách action item mở, báo trong báo cáo tháng.
- Mỗi action item có chỉ số kiểm: "leakage của giai đoạn yêu cầu với tính năng tài chính giảm" thay vì "đã họp phổ biến".
- Lỗi cùng loại tái diễn là tín hiệu RCA lần trước sai hướng; mở lại phân tích cũ thay vì viết bản mới.

## Ví dụ thực tế

Bối cảnh giả định: release 3.4 của "Chợ Nhanh", tính năng "Mua trước trả sau". Tổng 60 defect, gồm cả 6 defect phát hiện trong 30 ngày sau release.

### Ma trận nơi sinh ra × nơi phát hiện

| Sinh ra \ Phát hiện | Review yêu cầu | Review code, unit | Integration | System | UAT | Production | Tổng sinh ra |
|---|---|---|---|---|---|---|---|
| Yêu cầu | 4 | 0 | 1 | 6 | 4 | 3 | 18 |
| Thiết kế và code | – | 9 | 5 | 14 | 2 | 2 | 32 |
| Cấu hình, môi trường | – | – | 2 | 3 | 0 | 1 | 6 |
| Dữ liệu | – | – | 0 | 3 | 1 | 0 | 4 |
| Tổng phát hiện | 4 | 9 | 8 | 26 | 7 | 6 | 60 |

Tính leakage:

| Giai đoạn sinh ra | Bắt tại chỗ | Lọt | Leakage |
|---|---|---|---|
| Yêu cầu | 4 | 14 | 14/18 = 78% |
| Thiết kế và code | 9 | 23 | 23/32 = 72% |
| Cấu hình, môi trường | 2 | 4 | 4/6 = 67% |

Cách chọn ô tại chỗ trong ví dụ này: yêu cầu → cột Review yêu cầu; thiết kế và code → cột Review code, unit; cấu hình, môi trường → cột Integration, vì đây là lần đầu cấu hình được dựng và chạy cùng hệ thống. Hàng Dữ liệu không tính leakage: quy trình của đội không có hoạt động kiểm tra riêng cho dữ liệu (dữ liệu nạp xong là dùng luôn cho integration và system), nên không có ô tại chỗ để so. 4 defect dữ liệu vẫn được tính trong tổng 60 và trong escape. Việc không có cột tại chỗ cho dữ liệu tự nó là một phát hiện: nên thêm bước kiểm dữ liệu sau khi nạp.

Escape ra production: 6/60 = 10%. Trong 6 defect production, 3 sinh ra ở yêu cầu.

Đọc ma trận:
- Leakage của yêu cầu 78% và một nửa số lỗi production sinh ra ở yêu cầu: điểm yếu lớn nhất nằm ở review yêu cầu, không ở system test.
- System test bắt 26 defect, phần lớn sinh ra từ trước. System test đang làm việc của các lớp trước; điều này tốn kém vì defect càng muộn càng đắt sửa (nguyên tắc 3, mục 1.3).
- Lớp review code và unit test chỉ bắt 9/32 defect code. Câu hỏi cho developer: unit test có bao phủ logic tính phí không?

### Fishbone cho cụm "defect yêu cầu lọt"

| Nhóm | Nguyên nhân tiềm năng | Bằng chứng |
|---|---|---|
| Yêu cầu | Acceptance criteria chỉ có luồng chính | 11/14 defect lọt là trường hợp biên không có trong AC |
| Quy trình | Refinement 30 phút cho cả epic, tester tham gia 1/3 buổi | Biên bản refinement |
| Con người | BA mới, chưa làm nghiệp vụ tín dụng | Phỏng đoán, cần hỏi lại (chưa có bằng chứng) |
| Công cụ | Không có mẫu yêu cầu cho tính năng tài chính | Kiểm tra wiki |
| Test | Review yêu cầu không dùng checklist | Không có checklist trong repo |

```mermaid
flowchart LR
    Y["Yêu cầu: AC chỉ có luồng chính"] --> E(["Defect yêu cầu lọt: 14/18"])
    Q["Quy trình: refinement 30 phút cho cả epic"] --> E
    N["Con người: BA mới, chưa có bằng chứng"] -.-> E
    T["Công cụ: không có mẫu yêu cầu tài chính"] --> E
    K["Test: review yêu cầu không có checklist"] --> E
```

*Hình: Fishbone của bảng trên vẽ dạng sơ đồ nhánh; nét đứt là nhánh chưa có bằng chứng, chưa đưa vào 5 Whys.*

### 5 Whys cho nhánh có bằng chứng mạnh nhất

1. Vì sao 11 defect lọt khỏi giai đoạn yêu cầu? Acceptance criteria không có trường hợp biên.
2. Vì sao AC thiếu trường hợp biên? Refinement không có thời gian và người hỏi về biên.
3. Vì sao không có? Tester chỉ được mời một phần, và không có danh sách câu hỏi chuẩn.
4. Vì sao không có danh sách? Đội chưa từng tổng hợp các loại lỗi biên của tính năng tài chính.
5. Dừng: đội có quyền tạo danh sách và đổi cách mời refinement.

### Action item

| # | Hành động | Mức | Người sở hữu | Hạn | Cách kiểm |
|---|---|---|---|---|---|
| 1 | Danh sách 25 câu hỏi biên cho tính năng tài chính (kỳ hạn, làm tròn, múi giờ, ngày cuối tháng, hoàn tiền một phần) | 4 | QA lead | Sprint 22 | Danh sách có trong repo, được dùng ở 3 refinement tiếp theo |
| 2 | Tester tham gia đủ refinement của epic có rủi ro cao | 4 | PO | Sprint 22 | Biên bản ghi tên |
| 3 | Unit test bắt buộc cho hàm tính phí, kiểm trong pipeline bằng coverage riêng cho module | 2 | Tech lead | Sprint 23 | Pipeline đỏ khi thiếu |
| 4 | Dùng thư viện ngày chung, rule lint cấm tự cộng tháng | 1 | Tech lead | Sprint 23 | Rule có trong cấu hình lint |
| 5 | Cảnh báo khi phí thu khác phí dự kiến quá 0,5% | 3 | DevOps | Sprint 24 | Cảnh báo kích hoạt được trong thử nghiệm |

Đo lại sau release 3.5 và 3.6: leakage của giai đoạn yêu cầu với tính năng tài chính, số defect production sinh ra ở yêu cầu.

## Lỗi hay gặp / hiểu nhầm

- **Chỉ ghi nơi phát hiện, không ghi nơi sinh ra.** Khi đó mọi phân tích chỉ nói được "system test bắt nhiều", không nói được lớp nào đang hở.
- **Dừng RCA ở con người.** "Tester sót", "developer quên" là triệu chứng của hệ thống thiếu lớp kiểm.
- **Một nguyên nhân gốc duy nhất.** Sự cố thực tế thường có nhiều nguyên nhân góp phần; ép về một nguyên nhân làm mất các hành động còn lại.
- **5 Whys không kiểm chứng.** Mỗi câu trả lời hợp lý nhưng không có dữ liệu, chuỗi suy diễn đi sai hướng.
- **Action item yếu.** Toàn "nhắc nhở", "cẩn thận hơn", "phổ biến lại quy trình".
- **Không theo dõi action item.** Lỗi cùng loại quay lại sau hai release.
- **Dùng ma trận leakage để chấm điểm đội.** Ma trận dùng để tìm lớp hở; dùng để phạt thì người ta sẽ điền sai nơi sinh ra.

## Câu hỏi tự kiểm

1. Một lỗi tính sai thuế lọt production. Trong buổi họp, trưởng phòng hỏi thẳng "Ai test chức năng này?". Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Không né tránh và không đẩy lỗi. Chuyển câu hỏi từ "ai" sang "lớp nào": đề nghị một postmortem không đổ lỗi theo tiêu chí đã có (lỗi production ảnh hưởng tiền). Trả lời ngắn ngay tại chỗ bằng dữ liệu đang có: test case nào tồn tại, có bao phủ điều kiện gây lỗi không, lỗi sinh ra ở yêu cầu hay code.

Đánh đổi: nhận lỗi thay cả đội nghe có vẻ "trách nhiệm" nhưng làm RCA dừng ở con người và không sửa được hệ thống. Đổ lỗi cho developer hay BA thì mất niềm tin giữa các đội. Cách đi giữa là cam kết một bản phân tích có hạn (ví dụ 3 ngày) với action item cho mọi lớp, kể cả lớp test.

</details>

2. Ma trận leakage cho thấy 70% defect production sinh ra ở yêu cầu. PM đề xuất tăng thêm 1 tuần system test cho release sau. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Thêm system test xử lý ở lớp muộn và đắt. Defect yêu cầu nên được bắt ở review yêu cầu (static testing, early testing, mục 1.3 nguyên tắc 3). Đề xuất thay thế: dành một phần thời gian đó cho tester tham gia refinement và review yêu cầu có checklist.

Đánh đổi: thêm system test cho cảm giác an toàn ngay và dễ được duyệt; đầu tư vào review yêu cầu cần thay đổi cách làm của BA và PO, khó hơn. Có thể đề xuất làm cả hai cho một release, rồi so leakage giai đoạn yêu cầu để quyết định release sau.

</details>

3. Đội làm RCA cho mọi defect severity cao. Sau 2 tháng, tester than không còn thời gian test. Bạn điều chỉnh thế nào?

<details><summary>Đáp án gợi ý</summary>

Chuyển từ RCA từng defect sang phân tích theo tập. Giữ RCA đầy đủ cho lỗi lọt production có ảnh hưởng lớn và lỗi tái diễn; với các defect khác chỉ ghi đủ nơi sinh ra, loại, trigger trong triage (vài phút). Mỗi release lập ma trận và đào sâu hai, ba cụm lớn nhất.

Đánh đổi: bỏ RCA lẻ có thể mất chi tiết của một vài defect đặc biệt; đổi lại thấy được mẫu mà RCA lẻ không thấy, và tốn ít công hơn nhiều. Điều kiện để cách này chạy là dữ liệu phân loại phải được điền đều và đúng.

</details>

4. Trong postmortem, chuỗi 5 Whys dừng ở "vì developer không chạy unit test trước khi merge". Bạn dẫn dắt tiếp thế nào?

<details><summary>Đáp án gợi ý</summary>

Đây là câu trả lời dừng ở con người. Hỏi tiếp: vì sao hệ thống cho phép merge khi chưa chạy unit test? Pipeline có chạy unit test bắt buộc không? Nếu có thì vì sao không chặn? Nếu test chạy quá lâu khiến developer bỏ qua thì đó là nguyên nhân tiếp theo.

Hành động mạnh hơn: pipeline chặn merge khi unit test đỏ (mức 2), tối ưu thời gian chạy. "Nhắc developer chạy test" là mức 5 và sẽ không bền. Đánh đổi: thêm cổng chặn làm chậm merge; cần đo thời gian chạy để cổng không thành gánh nặng.

</details>

5. Bạn muốn ghi trường "nơi sinh ra" cho defect. Developer phản đối vì "thêm việc". Bạn thuyết phục thế nào?

<details><summary>Đáp án gợi ý</summary>

Giảm chi phí và cho thấy lợi ích. Trường chỉ có 5–6 giá trị, chọn khi đóng defect, mất vài giây. Cho xem một ví dụ ma trận từ dữ liệu mẫu và câu hỏi nó trả lời được: lớp nào hở, nên đầu tư review yêu cầu hay unit test. Cam kết dữ liệu không dùng để chấm điểm cá nhân.

Đánh đổi: dữ liệu do developer tự điền có thể thiếu chính xác. Kiểm lại trong triage hằng tuần, chấp nhận sai số nhỏ, vì mẫu lớn vẫn đúng hướng. Chạy thử một release trước khi đề xuất bắt buộc.

</details>

6. Ba release liền có lỗi lọt liên quan khác biệt cấu hình giữa staging và production. Mỗi lần postmortem đều có action item "kiểm tra cấu hình kỹ hơn". Phân tích nguyên nhân và đề xuất của bạn.

<details><summary>Đáp án gợi ý</summary>

Lỗi tái diễn nghĩa là RCA trước dừng sai chỗ và action item ở mức yếu (mức 4–5). Nguyên nhân gốc có thể là cấu hình hai môi trường được quản lý riêng, không có nguồn sự thật chung và không có kiểm tra khác biệt tự động.

Đề xuất: mở lại ba bản postmortem, phân tích chung như một cụm. Hành động mức 1–2: cấu hình quản lý trong repo, sinh cho từng môi trường từ một nguồn, pipeline so khác biệt và báo khi có khác biệt ngoài danh sách cho phép (configuration management, mục 5.4). Đánh đổi: tốn công hạ tầng ban đầu, cần DevOps tham gia; đổi lại cắt cả một loại lỗi.

</details>

7. Postmortem kết luận nguyên nhân gốc là "yêu cầu thay đổi muộn". PO không đồng ý và cho rằng QA đang đổ lỗi. Bạn xử lý thế nào?

<details><summary>Đáp án gợi ý</summary>

Quay lại dữ liệu và dòng thời gian: thay đổi được đưa vào khi nào, ai được báo, test case có được cập nhật không, có đánh giá impact không. "Yêu cầu thay đổi muộn" thường không phải lỗi của một người mà là thiếu quy trình xử lý thay đổi (đánh giá impact, cập nhật AC, thông báo cho test).

Viết lại nguyên nhân theo hướng hệ thống: "thay đổi yêu cầu sau ngày X không có bước đánh giá impact lên test". Mời PO đề xuất action item cho phần của mình. Đánh đổi: nhượng bộ câu chữ để giữ hợp tác, nhưng không bỏ nội dung có dữ liệu; nếu bỏ, lỗi sẽ lặp lại.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 1.2.3, 1.3, 2.1.6, 5.4, 5.5: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Google, *Site Reliability Engineering*, chương "Postmortem Culture: Learning from Failure": https://sre.google/sre-book/postmortem-culture/
- Google, *The Site Reliability Workbook*, chương "Postmortem Culture": https://sre.google/workbook/postmortem-culture/
- Wikipedia, *Five whys* (nguồn thứ cấp, dùng cho nguồn gốc và phê bình kỹ thuật): https://en.wikipedia.org/wiki/Five_whys
- Wikipedia, *Ishikawa diagram* (nguồn thứ cấp, dùng cho nguồn gốc và nhóm 5M/8M): https://en.wikipedia.org/wiki/Ishikawa_diagram
- Công thức leakage, nhóm fishbone cho phần mềm, thang hành động phòng ngừa, số liệu ví dụ: nhận định.
