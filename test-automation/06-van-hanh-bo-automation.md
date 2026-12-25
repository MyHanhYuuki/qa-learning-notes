# Bài 06: Vận hành bộ automation

Bài này trình bày việc vận hành một bộ automation đã lớn: chạy song song và sharding, chọn test theo thay đổi, quarantine test không ổn định, đo hiệu quả của bộ test, và cứu một bộ test cũ không ai còn tin.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 40 phút
- **Cập nhật**: 2026-12-25

Nguyên nhân test flaky, retry, trace, và sơ đồ tầng nhanh và tầng chậm trong CI ở [Bài 03](03-locator-page-object-va-test-flaky.md#test-flaky); thiết kế fixture và báo cáo ở [Bài 04](04-thiet-ke-framework.md). Bài này không nhắc lại các phần đó. Sự kiện công cụ dẫn theo tài liệu chính thức của Playwright, pytest và pytest-xdist; phần vận hành là nhận định.

## Khái niệm chính

### Song song trong một máy

Sự kiện từ tài liệu Playwright ([Parallelism](https://playwright.dev/docs/test-parallel)):

| Sự kiện | Hệ quả thiết kế |
|---|---|
| Test chạy trong nhiều worker process chạy đồng thời; mặc định các file chạy song song, test trong cùng một file chạy tuần tự trong cùng một worker | Test trong một file có thể vô tình phụ thuộc nhau mà không lộ ra |
| `fullyParallel` cho phép mọi test trong mọi file chạy song song; `test.describe.configure()` bật song song cho một file | Bật lên sẽ làm lộ phụ thuộc ẩn giữa test |
| Worker luôn bị tắt sau một test trượt để bảo đảm môi trường sạch cho test sau | Test trượt nhiều làm tốn thời gian khởi động lại worker |
| Mỗi worker có `workerIndex` và `parallelIndex`, đọc được qua biến môi trường hoặc `testInfo` | Dùng để cấp dữ liệu riêng theo worker (tài khoản, tiền tố) |

CLI có tùy chọn `--workers`, nhận số hoặc phần trăm số nhân logic, mặc định 50% ([Command line](https://playwright.dev/docs/test-cli)). Trang CI khuyến nghị đặt `workers` bằng 1 trên CI để ưu tiên ổn định và tái hiện được, và dùng sharding để song song qua nhiều job ([Continuous Integration](https://playwright.dev/docs/ci)).

Với pytest, plugin pytest-xdist chạy test trên nhiều process ([pytest-xdist, Running tests across multiple CPUs](https://pytest-xdist.readthedocs.io/en/stable/distribution.html)):

| Tùy chọn | Ý nghĩa |
|---|---|
| `-n auto` | Số process bằng số nhân vật lý |
| `-n logical` | Số nhân logic (cần Python 3.13 trở lên hoặc gói `psutil`) |
| `--dist load` (mặc định) | Gửi test cho worker nào rảnh, không bảo đảm thứ tự |
| `--dist loadscope` | Gom theo module với hàm test, theo class với method; cả nhóm chạy cùng một process, hữu ích khi fixture cấp module hoặc class tốn kém |
| `--dist loadfile` | Gom theo file |
| `--dist loadgroup` | Gom theo mark `xdist_group` |
| `--dist worksteal` | Chia đều ban đầu, worker rảnh lấy bớt việc của worker khác |

### Sharding qua nhiều máy

Sự kiện từ tài liệu Playwright ([Sharding](https://playwright.dev/docs/test-sharding)):

- Truyền `--shard=x/y` để chia bộ test, ví dụ `--shard=1/4` đến `--shard=4/4`.
- Có `fullyParallel`, test được chia theo từng test, mỗi shard nhận số test đều nhau. Không có, chia theo file, nên số test mỗi file ảnh hưởng mạnh tới độ cân bằng giữa các shard.
- Mỗi shard xuất blob report; sau đó gộp bằng `npx playwright merge-reports`.

Chọn số shard là đánh đổi (nhận định):

| Nhiều shard | Ít shard |
|---|---|
| Thời gian chờ ngắn | Ít chi phí khởi động máy, cài trình duyệt, dựng dữ liệu |
| Chi phí máy CI cao; overhead mỗi shard (cài đặt, khởi động) có thể chiếm phần lớn | Tận dụng máy tốt hơn |
| Shard chậm nhất quyết định tổng thời gian | |

Cách chọn: đo thời gian overhead cố định mỗi shard và thời gian chạy test; tăng shard tới khi tổng thời gian giảm ít hơn chi phí tăng thêm.

### Chọn test theo thay đổi

Không phải mọi thay đổi cần chạy mọi test. Các cơ chế:

| Cơ chế | Công cụ | Lưu ý |
|---|---|---|
| Chỉ chạy file test thay đổi | Playwright `--only-changed [ref]`: chạy các file test thay đổi giữa `HEAD` và `ref`, mặc định là thay đổi chưa commit, chỉ hỗ trợ Git ([Command line](https://playwright.dev/docs/test-cli)) | Hợp khi viết test; không thay cho regression vì thay đổi ở code sản phẩm không làm file test đổi |
| Chạy lại test trượt lần trước | Playwright `--last-failed`; pytest `--lf` (chỉ chạy lại test trượt), `--ff` (chạy test trượt trước rồi tới phần còn lại) ([Playwright CLI](https://playwright.dev/docs/test-cli); [pytest, cache](https://docs.pytest.org/en/stable/how-to/cache.html)) | Dùng khi sửa lỗi; không dùng để "chạy lại cho xanh" |
| Theo tag | Playwright `--grep @smoke` ([Annotations](https://playwright.dev/docs/test-annotations)); pytest `-m` | Cần quy ước tag rõ và được review |
| Theo vùng code thay đổi | Ánh xạ thư mục code sang nhóm test, hoặc phân tích phụ thuộc, coverage theo test | Tự xây hoặc dùng công cụ; ánh xạ cũ sẽ bỏ sót |

Nguyên tắc an toàn (nhận định): chọn test theo thay đổi chỉ áp dụng cho tầng chạy trên pull request. Nhánh chính và release candidate vẫn chạy bộ đầy đủ theo lịch, để bắt phần mà cơ chế chọn bỏ sót.

### Quarantine

Quarantine là đưa test không ổn định ra khỏi tầng chặn merge nhưng vẫn theo dõi, để một test hỏng không chặn cả đội và không bị quên. Cơ chế công cụ:

| Cơ chế | Hành vi theo tài liệu | Dùng cho quarantine |
|---|---|---|
| Playwright `test.fixme()` | Đánh dấu test đang hỏng; Playwright không chạy test này ([Annotations](https://playwright.dev/docs/test-annotations)) | Test làm treo hoặc rất chậm; nhưng không còn dữ liệu nó đã ổn chưa |
| Playwright `test.fail()` | Vẫn chạy và bảo đảm test thật sự trượt; nếu test lại đạt, Playwright báo lỗi ([Annotations](https://playwright.dev/docs/test-annotations)) | Test trượt do defect sản phẩm đã biết; báo ngay khi defect được sửa |
| Playwright tag + `--grep` / `--grep-invert` | Lọc test theo tiêu đề hoặc tag ([Command line](https://playwright.dev/docs/test-cli)) | Gắn `@quarantine`, loại khỏi tầng chặn merge, chạy riêng một job không chặn |
| Playwright `--fail-on-flaky-tests` | Trượt nếu có test bị gắn cờ flaky ([Command line](https://playwright.dev/docs/test-cli)) | Ở nhánh chính, không cho flaky lặng lẽ qua cổng |
| pytest `xfail(strict=False)` | Tài liệu pytest gọi đây có thể xem như một kiểu quarantine thủ công, và nguy hiểm nếu dùng lâu dài ([pytest, Flaky tests](https://docs.pytest.org/en/stable/explanation/flaky.html)) | Tạm thời, có hạn |
| pytest `xfail(strict=True)` | XPASS (đạt bất ngờ) làm bộ test trượt ([pytest, skip and xfail](https://docs.pytest.org/en/stable/how-to/skipping.html)) | Tương tự `test.fail()`: biết ngay khi đã sửa |
| Plugin chạy lại test trượt | Tài liệu pytest nêu chạy lại test trượt giảm tác động tiêu cực của flaky bằng cách cho thêm cơ hội đạt ([pytest, Flaky tests](https://docs.pytest.org/en/stable/explanation/flaky.html)) | Giảm triệu chứng, không sửa nguyên nhân |

Quy trình quarantine (nhận định):

```mermaid
stateDiagram-v2
    [*] --> ChanMerge: test mới qua repeat-each
    ChanMerge --> Quarantine: bị gắn cờ flaky hoặc trượt không do sản phẩm
    Quarantine --> ChanMerge: đã sửa, đạt N lần liên tiếp
    Quarantine --> XoaHoacVietLai: quá hạn, không ai sửa
    XoaHoacVietLai --> [*]
    ChanMerge --> [*]: test bị bỏ vì không còn giá trị
```

Mỗi test trong quarantine cần ticket, người sở hữu, hạn, và lý do. Danh sách quarantine được báo cáo hằng tuần cùng số lượng và tuổi.

### Đo hiệu quả bộ test

Bốn nhóm số đo (nhận định, trừ chỗ có dẫn nguồn). Syllabus nêu test automation giúp tiếp cận dễ hơn thông tin về testing như thống kê tiến độ, tỉ lệ trượt, thời gian thực thi (CTFL mục 6.2); phần dưới đây là cách dùng thông tin đó.

| Nhóm | Số đo | Cách tính | Câu hỏi trả lời |
|---|---|---|---|
| Tốc độ | Thời gian phản hồi trên pull request | Trung vị và P90 từ lúc đẩy code tới khi có kết quả tầng chặn merge | Developer có chờ hay bỏ qua kết quả? |
| Độ tin cậy | Flaky rate | Test có kết quả khác nhau trên cùng code / tổng test, trong 7 hoặc 30 ngày | Màu đỏ có đáng tin? |
| | Tỉ lệ đỏ do sản phẩm | Lần đỏ do defect sản phẩm / tổng lần đỏ | Bao nhiêu lần đỏ là tín hiệu thật? |
| Giá trị | Defect bắt được | Số defect được tìm bởi automation trước khi merge hoặc trước release, theo severity | Bộ test có bắt lỗi thật không? |
| | Defect lọt mà lẽ ra automation bắt được | Defect production có test tương ứng đáng lẽ phải trượt | Test có đang kiểm đúng không? |
| Chi phí | Công bảo trì | Giờ sửa test hỏng không do sản phẩm thay đổi hành vi, mỗi tuần | Bộ test có đang ăn hết thời gian của đội? |
| | Chi phí hạ tầng | Phút máy CI mỗi ngày | Sharding và tần suất chạy có hợp lý? |

Muốn có "tỉ lệ đỏ do sản phẩm", mỗi lần đỏ trên nhánh chính cần được phân loại: defect sản phẩm, lỗi test, lỗi môi trường, flaky. Phân loại mất vài phút mỗi lần nhưng là dữ liệu quý nhất về bộ test.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Bật fullyParallel và một nửa bộ test trượt

**Tình huống minh họa.** Đội bật `fullyParallel: true` để rút thời gian chạy từ 40 xuống 12 phút. 90 trên 500 test bắt đầu trượt ngẫu nhiên.

Phân tích: các test trong cùng file trước đây chạy tuần tự và vô tình dựa vào nhau (test sau dùng dữ liệu test trước tạo, hoặc cùng sửa một tài khoản). Song song không gây lỗi, chỉ làm lộ lỗi có sẵn.

Lựa chọn:

| Phương án | Được | Mất |
|---|---|---|
| Tắt lại fullyParallel | Xanh ngay | Giữ nguyên phụ thuộc ẩn, mất 28 phút mỗi lần chạy |
| Bật cho từng thư mục đã sửa, giữ tuần tự cho phần còn lại | Tiến dần, đo được | Hai chế độ cùng tồn tại một thời gian |
| Sửa hết rồi mới bật | Sạch | Mất nhiều sprint không có lợi ích |

Senior chọn phương án hai: mỗi sprint sửa một nhóm (dữ liệu riêng theo test, tài khoản riêng theo `parallelIndex`), bật song song cho nhóm đó.

### 2. Chọn test theo thay đổi bỏ sót lỗi

**Tình huống minh họa.** Đội chỉ chạy test liên quan tới thư mục code thay đổi trên pull request. Một thay đổi ở thư viện định dạng tiền dùng chung làm sai hiển thị ở trang thanh toán; ánh xạ không biết trang thanh toán dùng thư viện đó, test thanh toán không chạy, lỗi vào nhánh chính.

Cách giảm rủi ro:
- Thay đổi ở code dùng chung (thư viện, cấu hình, phụ thuộc) kích hoạt bộ đầy đủ.
- Nhánh chính chạy bộ đầy đủ sau mỗi lần merge hoặc theo lịch dày.
- Mỗi lần cơ chế chọn bỏ sót lỗi là một dữ liệu để sửa ánh xạ.

Đánh đổi: thêm luật "code dùng chung chạy đầy đủ" làm một phần pull request chậm lại; chấp nhận vì loại thay đổi đó có phạm vi ảnh hưởng rộng nhất.

### 3. Quarantine thành nghĩa địa

**Tình huống minh họa.** Sau một năm, 140 trên 900 test nằm trong quarantine. Không ai nhớ vì sao; chạy riêng thì 60 test đạt ổn định, 50 test trượt vì tính năng đã đổi, 30 test kiểm tính năng đã bỏ.

Quy tắc giữ quarantine sống:
- Giới hạn số lượng: vượt ngưỡng (ví dụ 3% bộ test) thì dừng viết test mới cho tới khi giảm.
- Hạn mặc định một sprint; quá hạn thì người sở hữu chọn sửa, viết lại hay xóa, không gia hạn ngầm.
- Báo cáo tuần có danh sách quarantine với tuổi.
- Test đã ổn định (đạt N lần liên tiếp trong job quarantine) tự được đề xuất đưa lại.

Xóa test là quyết định đúng khi test không còn kiểm rủi ro nào đáng kể; giữ test không ai chạy chỉ tạo cảm giác bao phủ giả.

### 4. Cứu một bộ test cũ không ai tin

**Tình huống minh họa.** Bạn nhận một bộ 1.200 test UI, chạy 3 giờ, mỗi lần 8–15% trượt, đội đã quen bỏ qua kết quả. Lãnh đạo hỏi nên cứu hay viết lại.

Cách làm theo giai đoạn:

| Giai đoạn | Việc | Kết quả mong đợi |
|---|---|---|
| 1. Đo (1–2 tuần) | Chạy hằng ngày, ghi kết quả từng test; phân loại các lần trượt | Danh sách test ổn định, test flaky, test luôn trượt, thời gian từng test |
| 2. Lọc | Test luôn trượt vì tính năng đổi: xóa hoặc đưa vào backlog viết lại; test trùng nhau: gộp; test kiểm điều đã có ở tầng API hoặc unit: cân nhắc xóa | Bộ nhỏ lại đáng kể |
| 3. Dựng tầng tin được | Chọn các test ổn định bao phủ luồng rủi ro cao làm bộ chặn merge nhỏ | Một bộ xanh có ý nghĩa, chạy dưới 15 phút |
| 4. Sửa dần | Mỗi sprint chuyển một nhóm từ quarantine về sau khi sửa (dựng qua API, locator ổn định, bỏ chờ cố định) | Bộ chặn merge lớn dần |
| 5. Đo lại | So các số đo hiệu quả trước và sau | Bằng chứng cho lãnh đạo |

Viết lại toàn bộ hiếm khi là lựa chọn tốt: tốn nhiều tháng không có lưới an toàn, và lặp lại lỗi thiết kế cũ nếu không hiểu vì sao bộ cũ hỏng. Ngoại lệ: công cụ cũ không còn được hỗ trợ, hoặc thiết kế cũ khiến mọi test đều phải sửa.

### 5. Đo hiệu quả để bảo vệ ngân sách

Bộ automation tốn phút CI và giờ công. Khi lãnh đạo hỏi "bộ test này đáng giá bao nhiêu", câu trả lời mạnh nhất là defect bắt được theo severity và thời gian phản hồi, đặt cạnh chi phí bảo trì. "Chúng tôi có 1.200 test" không trả lời được câu hỏi đó ([Bài 01](01-khi-nao-tu-dong-hoa.md) về chỉ số số test case).

## Ví dụ thực tế

Bối cảnh giả định: bộ automation của "Chợ Nhanh", 620 test (80 API, 540 UI), Playwright, CI chạy trên pull request và nhánh chính.

### Cấu hình pipeline theo tầng

| Tầng | Khi nào | Phạm vi | Cách chạy | Chặn merge |
|---|---|---|---|---|
| PR nhanh | Mỗi lần đẩy code | Test API + test UI có tag `@critical`; thêm bộ đầy đủ nếu đổi code dùng chung | 4 shard, `fullyParallel` | Có |
| Nhánh chính | Sau mỗi merge | Toàn bộ trừ `@quarantine` | 8 shard, gộp blob report, `--fail-on-flaky-tests` | Chặn release candidate |
| Quarantine | Hằng đêm | Chỉ `@quarantine` | 2 shard, `--repeat-each=5` | Không |
| Hằng đêm đầy đủ | Hằng đêm | Toàn bộ, mọi trình duyệt | 8 shard | Không, báo cáo sáng |

Lệnh cho một shard ở tầng nhánh chính (minh họa):

```bash
npx playwright test --grep-invert @quarantine --shard=3/8 --fail-on-flaky-tests
# sau khi 8 shard xong, job gộp:
npx playwright merge-reports --reporter html ./all-blob-reports
```

### Sổ quarantine

| Test | Vào ngày | Lý do | Ticket | Người sở hữu | Hạn | Trạng thái |
|---|---|---|---|---|---|---|
| checkout › đổi địa chỉ giữa chừng | 02/12 | Trượt 3/20 lần, trace cho thấy chờ danh sách quận chưa tải | QA-881 | Tester A | 16/12 | Đang sửa: chờ theo phản hồi API thay vì cố định |
| voucher › áp mã hết hạn lúc nửa đêm | 05/12 | Phụ thuộc giờ hệ thống | QA-890 | Tester B | 19/12 | Đã sửa, đạt 5/5 đêm, chờ đưa về |
| bnpl › phí trả chậm kỳ 31 | 08/12 | Defect sản phẩm đã biết, đánh dấu `test.fail()` | BUG-412 | Dev C | Theo bug | Báo ngay khi bug được sửa |

### Báo cáo hiệu quả tháng

| Số đo | Tháng trước | Tháng này | Ghi chú |
|---|---|---|---|
| Thời gian phản hồi PR (trung vị / P90) | 19 / 34 phút | 11 / 17 phút | Bật `fullyParallel` cho thư mục checkout, tăng 2 lên 4 shard |
| Flaky rate (30 ngày) | 3,4% | 1,6% | 14 test sửa và đưa về từ quarantine |
| Số test trong quarantine | 31 | 12 | Xóa 9 test kiểm tính năng đã bỏ |
| Lần đỏ nhánh chính: sản phẩm / test / môi trường / flaky | 9 / 6 / 4 / 21 | 11 / 3 / 2 / 6 | Tỉ lệ đỏ do sản phẩm tăng từ 23% lên 50% |
| Defect bắt trước merge (sev 1–2 / tổng) | 4 / 17 | 5 / 19 | |
| Defect production lẽ ra automation bắt được | 2 | 0 | |
| Công bảo trì (giờ/tuần) | 22 | 13 | |
| Phút CI mỗi ngày | 1.900 | 2.300 | Tăng do thêm shard; chấp nhận đổi lấy phản hồi nhanh |

## Lỗi hay gặp / hiểu nhầm

- **Song song bị coi là nguyên nhân flaky.** Song song chỉ làm lộ phụ thuộc có sẵn.
- **Tăng shard không đo overhead.** Thêm máy mà tổng thời gian gần như không giảm.
- **Shard theo file khi file không đều.** Một file 200 test làm một shard chạy gấp ba các shard khác.
- **Chọn test theo thay đổi cho mọi nhánh.** Không còn nơi nào chạy bộ đầy đủ để bắt phần bị bỏ sót.
- **Retry hoặc chạy lại thay cho quarantine.** Che lỗi, kể cả lỗi thật của sản phẩm.
- **Quarantine không hạn, không người sở hữu.** Thành nghĩa địa test.
- **`test.fixme()` hoặc `skip` cho mọi trường hợp.** Không còn dữ liệu để biết test đã ổn chưa; với defect đã biết, `test.fail()` hoặc `xfail(strict=True)` cho tín hiệu khi được sửa.
- **Đo bằng số test.** Không nói gì về giá trị hay chi phí.
- **Không phân loại các lần đỏ.** Không biết màu đỏ có đáng tin không.

## Câu hỏi tự kiểm

1. Pipeline PR mất 45 phút; developer bắt đầu merge trước khi có kết quả. Bạn có ngân sách thêm máy CI. Bạn sẽ làm gì?

<details><summary>Đáp án gợi ý</summary>

Đo trước khi thêm máy: thời gian từng test, overhead mỗi shard, số test thật sự cần ở tầng PR. Thường có ba đòn bẩy, theo thứ tự: thu nhỏ tầng PR (chỉ test quan trọng, phần còn lại chuyển sang nhánh chính), bật song song cho phần đã cô lập, rồi mới thêm shard.

Đánh đổi: thu nhỏ tầng PR làm một số lỗi chỉ được bắt sau merge; bù bằng bộ đầy đủ chạy sau mỗi merge và quy tắc sửa ngay khi nhánh chính đỏ. Thêm máy mà không thu nhỏ thì chi phí tăng tuyến tính nhưng thời gian bị chặn dưới bởi overhead và shard chậm nhất.

</details>

2. Sau khi chia 6 shard, một shard chạy 25 phút trong khi các shard khác chạy 8 phút. Phân tích nguyên nhân và cách sửa.

<details><summary>Đáp án gợi ý</summary>

Khả năng cao là đang chia theo file (không bật `fullyParallel`) và có một file rất lớn hoặc chứa test rất chậm. Tài liệu Playwright nêu khi không có `fullyParallel`, shard chia theo file nên số test mỗi file ảnh hưởng mạnh tới cân bằng.

Cách sửa: bật `fullyParallel` nếu test đã cô lập; nếu chưa, tách file lớn, hoặc tìm và tối ưu các test chậm nhất (thường dựng trạng thái qua UI). Đánh đổi: bật `fullyParallel` có thể làm lộ phụ thuộc ẩn, cần làm theo từng nhóm.

</details>

3. Tech lead đề xuất chỉ chạy test liên quan tới thư mục code thay đổi, cho mọi nhánh kể cả release candidate, để tiết kiệm phút CI. Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Đồng ý cho tầng PR, không đồng ý cho nhánh chính và release candidate. Ánh xạ thư mục sang test luôn bỏ sót phụ thuộc gián tiếp (thư viện dùng chung, cấu hình); cần ít nhất một nơi chạy bộ đầy đủ để bắt phần đó.

Đề xuất: PR chạy theo thay đổi, kèm luật "đổi code dùng chung thì chạy đầy đủ"; nhánh chính chạy đầy đủ sau merge; release candidate chạy đầy đủ. Đánh đổi: tiết kiệm ít hơn đề xuất gốc; đổi lại có lưới an toàn. Theo dõi số lần cơ chế chọn bỏ sót để sửa ánh xạ.

</details>

4. Một test trượt vì defect sản phẩm đã biết, sửa dự kiến trong 3 sprint. Đội đang dùng `skip`. Bạn có đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

`skip` không cho biết khi nào defect được sửa, và dễ bị quên. Dùng `test.fail()` (Playwright) hoặc `xfail(strict=True)` (pytest): test vẫn chạy, bộ test báo ngay khi test lại đạt, nghĩa là defect đã được sửa và cần gỡ đánh dấu. Gắn ticket defect vào chú thích của test.

Đánh đổi: test vẫn tốn thời gian chạy; nếu test chậm hoặc làm treo, `test.fixme()` hợp lý hơn nhưng phải có ticket và hạn rà lại.

</details>

5. Lãnh đạo hỏi bộ automation 900 test có đáng chi phí bảo trì 25 giờ mỗi tuần không. Bạn trả lời bằng dữ liệu gì?

<details><summary>Đáp án gợi ý</summary>

Không trả lời bằng số test. Đưa ra: defect bắt được trước merge và trước release theo severity trong 3 tháng; số lần đỏ do sản phẩm so với do test và flaky; thời gian phản hồi trên PR; công bảo trì theo nguyên nhân (UI đổi, flaky, dữ liệu). Nếu có, ước tính công kiểm thử thủ công tương đương cho regression.

Nếu dữ liệu cho thấy phần lớn công bảo trì đổ vào test ít giá trị, đề xuất cắt bớt. Đánh đổi: dữ liệu có thể không đẹp; nói thật và kèm kế hoạch cải thiện giữ được niềm tin lâu dài hơn một con số được tô vẽ.

</details>

6. Bạn tiếp nhận bộ 1.200 test UI, 12% trượt mỗi lần, không ai tin. Lãnh đạo hỏi có nên viết lại từ đầu bằng công cụ mới. Bạn phân tích thế nào?

<details><summary>Đáp án gợi ý</summary>

Trước khi quyết, đo 1–2 tuần để biết test nào ổn định, test nào flaky, test nào luôn trượt và vì sao. Nếu nguyên nhân chính là thiết kế (chờ cố định, phụ thuộc dữ liệu, dựng qua UI), công cụ mới không tự sửa được; viết lại mà không đổi thiết kế sẽ lặp lại vấn đề.

Thường đề xuất cứu theo giai đoạn: lọc, dựng một tầng nhỏ tin được, sửa dần. Viết lại chỉ hợp lý khi công cụ cũ hết hỗ trợ hoặc kiến trúc cũ buộc phải sửa mọi test. Đánh đổi: cứu dần ít hào hứng và kéo dài, nhưng giữ được lưới an toàn trong suốt quá trình.

</details>

7. Danh sách quarantine tăng từ 10 lên 70 test trong 4 tháng. Phân tích nguyên nhân và hành động.

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân thường gặp: không có hạn và người sở hữu; đưa vào quarantine dễ hơn sửa; test mới không qua kiểm tra ổn định trước khi vào tầng chặn merge; không ai báo cáo con số này.

Hành động: rà toàn bộ 70 test, phân loại sửa, viết lại, xóa; đặt hạn và người sở hữu cho số còn lại; giới hạn tối đa (vượt thì dừng viết test mới); bắt buộc `--repeat-each` cho test mới; đưa số lượng và tuổi quarantine vào báo cáo tuần. Đánh đổi: tạm dừng mở rộng bộ test một thời gian để lấy lại kỷ luật.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 6.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Playwright, *Parallelism*: https://playwright.dev/docs/test-parallel
- Playwright, *Sharding*: https://playwright.dev/docs/test-sharding
- Playwright, *Command line*: https://playwright.dev/docs/test-cli
- Playwright, *Continuous Integration*: https://playwright.dev/docs/ci
- Playwright, *Annotations*: https://playwright.dev/docs/test-annotations
- pytest, *How to re-run failed tests and maintain state between test runs*: https://docs.pytest.org/en/stable/how-to/cache.html
- pytest, *How to use skip and xfail*: https://docs.pytest.org/en/stable/how-to/skipping.html
- pytest, *Flaky tests*: https://docs.pytest.org/en/stable/explanation/flaky.html
- pytest-xdist, *Running tests across multiple CPUs*: https://pytest-xdist.readthedocs.io/en/stable/distribution.html
- Cách chọn số shard, nguyên tắc chọn test theo thay đổi, quy trình quarantine, số đo hiệu quả, cách cứu bộ test cũ, số liệu ví dụ: nhận định.
