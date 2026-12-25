# Bài 01: Kiểm thử hiệu năng: khái niệm và yêu cầu

Bài này trình bày các loại kiểm thử hiệu năng (load, stress, spike, soak), ba nhóm chỉ số cốt lõi (latency theo percentile, throughput, error rate), cách dựng workload model và cách viết yêu cầu hiệu năng đo được, để tester có thể tham gia từ khâu yêu cầu thay vì chỉ chạy công cụ.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Bài không hướng dẫn công cụ cụ thể. Ví dụ cú pháp dùng k6 vì tài liệu của k6 định nghĩa rõ các loại test; đồ án thực hành ở [qa-performance-k6-by-template](https://github.com/MyHanhYuuki/qa-performance-k6-by-template).

## Khái niệm chính

### Hiệu năng trong phân loại chất lượng

ISTQB CTFL v4.0.1, mục 2.2.2: performance efficiency là một đặc tính chất lượng phi chức năng theo ISO/IEC 25010. Cùng mục lưu ý: phát hiện lỗi phi chức năng muộn có thể đe dọa nghiêm trọng sự thành công của dự án, và test phi chức năng đôi khi cần môi trường rất riêng. Mục 2.1.4 ghi một lợi ích của DevOps với testing là tăng khả năng quan sát các đặc tính phi chức năng như performance efficiency và reliability.

### Các loại test hiệu năng

Định nghĩa theo tài liệu k6 (*Load test types*). Cột "Câu hỏi trả lời" và "Khi nào cần" là nhận định.

| Loại | Định nghĩa (k6) | Câu hỏi trả lời | Khi nào cần |
|---|---|---|---|
| Smoke | Xác nhận script chạy được và hệ thống hoạt động ổn với tải tối thiểu | Script và môi trường có dùng được không | Trước mọi lần chạy lớn |
| Average-load (load test) | Đánh giá hệ thống dưới điều kiện bình thường mong đợi | Tải thường ngày có đạt yêu cầu không | Mỗi release có thay đổi đáng kể |
| Stress | Đánh giá hệ thống ở giới hạn, khi tải vượt mức trung bình mong đợi | Giờ cao điểm, đợt khuyến mãi có trụ được không | Trước sự kiện có tải cao biết trước |
| Spike | Kiểm hành vi và khả năng sống sót khi hoạt động tăng đột ngột, ngắn, rất lớn | Mở bán, thông báo đẩy tới mọi người dùng cùng lúc | Tính năng có lưu lượng dồn vào một thời điểm |
| Soak | Đánh giá độ tin cậy và hiệu năng trong thời gian dài | Có rò bộ nhớ, đầy kết nối, log làm đầy đĩa sau nhiều giờ không | Hệ thống chạy liên tục, sau thay đổi về tài nguyên |
| Breakpoint | Tăng tải dần để tìm giới hạn năng lực | Hệ thống chịu tối đa bao nhiêu | Lập kế hoạch năng lực |

Tài liệu k6 cũng lưu ý: stress test của ứng dụng này có thể chỉ là average-load test của ứng dụng khác. Loại test được định nghĩa theo **mức tải so với tải mong đợi của chính hệ thống**, không theo con số tuyệt đối.

### Ba nhóm chỉ số cốt lõi

| Chỉ số | Định nghĩa | Lưu ý khi đọc |
|---|---|---|
| Latency (response time) | Thời gian từ lúc gửi request đến lúc nhận đủ response | Báo cáo theo **percentile**, không theo trung bình |
| Throughput | Số request (hoặc giao dịch nghiệp vụ) hoàn thành mỗi đơn vị thời gian, ví dụ req/s | Phải đi kèm latency và error rate; throughput cao với 30% lỗi là vô nghĩa |
| Error rate | Tỷ lệ request lỗi trên tổng request | Định nghĩa "lỗi" phải rõ: chỉ 5xx, hay cả 4xx, timeout, response 200 nhưng nội dung sai |

**Percentile.** p95 = 500 ms nghĩa là 95% request có latency không quá 500 ms; 5% còn lại chậm hơn. Trung bình che giấu phần đuôi: vài request rất chậm kéo trung bình lên, còn phần lớn request nhanh làm trung bình trông ổn. Phần đuôi (p95, p99) là trải nghiệm của những người dùng gặp vấn đề, và với hệ thống có nhiều lượt gọi mỗi phiên, phần lớn người dùng sẽ gặp phần đuôi ít nhất một lần (nhận định).

Các công cụ có thể tính percentile theo phương pháp khác nhau (nearest-rank, nội suy), nên cùng dữ liệu có thể ra số hơi khác nhau. Khi so kết quả giữa hai công cụ, kiểm phương pháp tính trước khi kết luận.

### Workload model

Workload model mô tả **ai làm gì, bao nhiêu, với nhịp nào** trong bài test. Thiếu nó, con số "chịu được 1.000 người dùng" không có nghĩa.

| Thành phần | Câu hỏi | Nguồn dữ liệu |
|---|---|---|
| Luồng nghiệp vụ và tỷ lệ | Bao nhiêu phần trăm tìm kiếm, xem sản phẩm, đặt hàng | Analytics, log truy cập production |
| Mức tải | Bao nhiêu request/giây hoặc phiên đồng thời ở mức bình thường và cao điểm | Số liệu giờ cao điểm, dự báo kinh doanh |
| Think time | Người dùng dừng bao lâu giữa hai thao tác | Analytics phiên |
| Dữ liệu | Bao nhiêu tài khoản, sản phẩm khác nhau; dữ liệu nóng và lạnh | Kích thước DB production |
| Hình dạng tải | Tăng dần, giữ, giảm; đột biến | Loại test (bảng trên) |

**Mô hình đóng và mở.** Theo tài liệu k6: ở mô hình đóng (closed model), một VU chỉ bắt đầu vòng lặp mới khi vòng trước kết thúc; ở mô hình mở (open model), request mới đến độc lập với việc request trước đã xong hay chưa. Với mô hình đóng, hệ thống chậm đi thì tốc độ gửi request cũng giảm theo, nên bài test tự "nương tay" đúng lúc hệ thống gặp vấn đề; tài liệu k6 gọi hiện tượng này là coordinated omission. Hệ thống công khai (người dùng đến bất kể server đang chậm) thường gần với mô hình mở hơn (nhận định).

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Yêu cầu hiệu năng là việc của tester từ đầu

Yêu cầu dạng "hệ thống phải nhanh" hoặc "chịu được nhiều người dùng" không kiểm được. Tester có giá trị nhất ở khâu review yêu cầu: đặt câu hỏi để biến mong muốn thành tiêu chí đo được. Câu hỏi phải hỏi: luồng nào, mức tải bao nhiêu, đo ở đâu (server hay trình duyệt), percentile nào, error rate tối đa, môi trường nào.

### 2. Kết quả chỉ có nghĩa khi môi trường tương đương

**Tình huống minh họa.** Đội chạy stress test trên staging có một phần tư tài nguyên production, cơ sở dữ liệu 5.000 dòng thay vì 20 triệu dòng. Kết quả đẹp. Sau release, câu tìm kiếm không có index chạy rất chậm trên dữ liệu thật. Kết quả test trên môi trường không tương đương phải ghi rõ giới hạn đó trong báo cáo, và kích thước dữ liệu thường quan trọng không kém tài nguyên máy (xem [Quản lý dữ liệu test](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md)).

### 3. Không tải-test hệ thống không thuộc quyền mình

Không bắn tải vào production, hệ thống bên thứ ba (cổng thanh toán, SMS, bản đồ) hay môi trường dùng chung khi chưa có thỏa thuận. Với phụ thuộc bên ngoài, dùng mock hoặc sandbox có cho phép test tải. Tải-test không được phép có thể bị coi như tấn công từ chối dịch vụ.

### 4. Chọn loại test theo rủi ro, không theo danh sách

Không cần chạy cả sáu loại cho mọi release. Ví dụ: ứng dụng nội bộ 200 người dùng, chạy average-load sau thay đổi lớn là đủ; trang bán vé mở bán theo giờ thì spike là bắt buộc; dịch vụ xử lý hàng đợi chạy 24/7 cần soak. Cách chọn cùng tinh thần với test theo rủi ro ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md).

### 5. Ngưỡng tự động trong pipeline nên khiêm tốn

Đưa một bài load test ngắn vào pipeline với ngưỡng (threshold) giúp phát hiện suy giảm sớm. Nhưng môi trường CI dao động; ngưỡng quá chặt tạo cảnh báo giả và đội sẽ bỏ qua. Cách cân bằng: ngưỡng CI rộng để bắt suy giảm lớn, bài test đầy đủ chạy theo lịch trên môi trường ổn định (xem [CI/CD cho QA](../test-data-and-ci-cd/03-ci-cd-cho-qa.md)).

## Ví dụ

### Ví dụ 1: Đọc percentile từ một mẫu nhỏ

20 request đo được (ms), đã sắp xếp:

```
120 135 140 142 150 155 160 165 170 175
180 185 190 200 210 230 260 320 900 2400
```

Tính bằng Python (phương pháp nearest-rank cho percentile):

| Chỉ số | Giá trị (ms) |
|---|---|
| Trung bình | 329,35 |
| Trung vị (p50) | 175 (nearest-rank); 177,5 nếu lấy trung bình hai giá trị giữa |
| p90 | 320 |
| p95 | 900 |
| p99 | 2400 |
| Max | 2400 |

Biểu đồ 20 giá trị trên, cột là từng request theo thứ tự đã sắp xếp, đường ngang là ngưỡng yêu cầu 500 ms. Hai cột cuối là phần đuôi kéo trung bình lên:

```mermaid
xychart-beta
    title "20 request (ms), ngưỡng p95 ≤ 500 ms"
    x-axis "Thứ tự request sau khi sắp xếp" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    y-axis "Latency (ms)" 0 --> 2500
    bar [120, 135, 140, 142, 150, 155, 160, 165, 170, 175, 180, 185, 190, 200, 210, 230, 260, 320, 900, 2400]
    line [500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 500]
```

*Hình tự vẽ từ số liệu trong bài.* Request thứ 19 (900 ms) là p95 theo nearest-rank, nằm trên ngưỡng.

Đọc kết quả:
- Trung bình 329 ms "trông ổn" so với yêu cầu 500 ms, nhưng không đại diện cho ai: 85% request không quá 260 ms (17/20 mẫu ≤ 260 ms), còn 2 request rất chậm.
- p95 = 900 ms vượt yêu cầu "p95 ≤ 500 ms". Kết luận: không đạt.
- Cùng 20 mẫu, nội suy tuyến tính (mặc định của `numpy.percentile`) cho p50 = 177,5, p90 = 378, p95 = 975, p99 = 2115 ms, so với 175, 320, 900, 2400 ms theo nearest-rank. Trên mẫu nhỏ, chênh lệch giữa hai phương pháp là đáng kể; luôn ghi phương pháp cạnh con số.
- Với 20 mẫu, p99 theo nearest-rank chính là giá trị lớn nhất; percentile cao cần đủ số mẫu mới có ý nghĩa. Muốn đánh giá p99 tin cậy cần hàng nghìn mẫu trở lên (nhận định).

### Ví dụ 2: Viết lại yêu cầu hiệu năng

Yêu cầu gốc: "Trang thanh toán phải tải nhanh và chịu được lượng truy cập lớn trong đợt khuyến mãi."

Câu hỏi tester gửi PO và kỹ thuật:

| Câu hỏi | Trả lời (giả định) |
|---|---|
| Luồng nào? | Tạo đơn và gọi API thanh toán: `POST /api/checkout` |
| Tải bình thường và cao điểm? | Bình thường 5 req/s; cao điểm năm ngoái 40 req/s; dự báo năm nay ×1,5 = 60 req/s |
| Đo ở đâu? | Thời gian phản hồi ở API gateway (phía server), chưa gồm mạng người dùng |
| Lỗi tính thế nào? | 5xx, timeout quá 10 giây, và response 200 nhưng không tạo đơn |
| Phụ thuộc ngoài? | Cổng thanh toán dùng mock có độ trễ 300 ms, vì sandbox không cho phép tải |
| Môi trường? | Môi trường perf, cấu hình bằng 50% production, dữ liệu 2 triệu đơn |

Yêu cầu viết lại:

| ID | Yêu cầu | Loại test |
|---|---|---|
| PERF-01 | Ở 5 req/s trong 30 phút: p95 ≤ 800 ms, p99 ≤ 1.500 ms, error rate < 0,5% | Average-load |
| PERF-02 | Ở 60 req/s trong 15 phút: p95 ≤ 1.500 ms, error rate < 1% | Stress |
| PERF-03 | Tăng từ 5 lên 60 req/s trong 30 giây, giữ 5 phút: không có lỗi 5xx kéo dài quá 1 phút; sau khi tải giảm, p95 về mức PERF-01 trong 5 phút | Spike |
| PERF-04 | Ở 5 req/s trong 8 giờ: p95 không tăng quá 20% giữa giờ đầu và giờ cuối; bộ nhớ dịch vụ không tăng liên tục | Soak |
| Giới hạn | Kết quả trên môi trường 50% tài nguyên; cổng thanh toán là mock; không đại diện cho mạng người dùng cuối | |

Các ngưỡng trên là giả định cho ví dụ; ngưỡng thật đến từ quyết định sản phẩm và số liệu thật.

### Ví dụ 3: Từ yêu cầu đến cấu hình công cụ

PERF-01 diễn đạt bằng threshold của k6, theo cú pháp trong tài liệu k6 (*Thresholds*):

```javascript
export const options = {
  scenarios: {
    checkout_average: {
      executor: 'constant-arrival-rate', // mô hình mở: 5 vòng lặp mỗi giây bất kể server chậm
      rate: 5,
      timeUnit: '1s',
      duration: '30m',
      preAllocatedVUs: 20,
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<800', 'p(99)<1500'],
    http_req_failed: ['rate<0.005'],
  },
};
```

Đoạn trên minh họa cách ánh xạ yêu cầu sang cấu hình; chưa chạy trên hệ thống nào. `http_req_failed` của k6 mặc định chỉ xét lỗi ở mức HTTP; điều kiện "response 200 nhưng không tạo đơn" trong định nghĩa lỗi của Ví dụ 2 cần thêm `check` trên nội dung response.

### Ví dụ 4: Workload model cho đợt khuyến mãi

| Luồng | Tỷ lệ | Think time | Ghi chú |
|---|---|---|---|
| Xem trang khuyến mãi | 50% | 5–10 giây | Dữ liệu nóng, có cache |
| Tìm kiếm sản phẩm | 25% | 3–8 giây | Từ khóa lấy từ log tìm kiếm thật (đã ẩn danh) |
| Thêm vào giỏ | 15% | 2–5 giây | Cần tài khoản đăng nhập |
| Thanh toán | 10% | – | Mock cổng thanh toán |

Ước lượng nhanh mối quan hệ giữa người dùng đồng thời và throughput: người dùng đồng thời ≈ throughput × (thời gian phản hồi + think time), thường gọi là định luật Little (quy tắc ước lượng, nhận định). Với 400 người dùng, think time trung bình 20 giây, phản hồi 0,5 giây: 400 / 20,5 ≈ 19,5 req/s. Con số này giúp kiểm tra chéo: nếu PO nói "4.000 người dùng đồng thời" nhưng log production cao điểm chỉ 20 req/s, một trong hai con số cần xem lại.

## Lỗi hay gặp

- Báo cáo latency trung bình thay vì percentile.
- Yêu cầu chỉ nêu "số người dùng đồng thời" mà không có think time, luồng, tỷ lệ.
- Chạy test trên dữ liệu rất nhỏ rồi kết luận cho production.
- Dùng mô hình đóng cho hệ thống công khai, không thấy suy giảm vì tải tự giảm theo.
- Không định nghĩa lỗi; chỉ đếm 5xx và bỏ qua response 200 sai nội dung.
- Kết luận từ một lần chạy duy nhất, không chạy lặp để biết độ dao động.
- Bắn tải vào cổng thanh toán, dịch vụ bên thứ ba hoặc môi trường dùng chung khi chưa được phép.
- Bỏ smoke test, chạy ngay bài lớn rồi mất một giờ vì script sai.

## Câu hỏi tự kiểm

1. Developer báo "API tìm kiếm trung bình 250 ms, đạt yêu cầu 500 ms". Bạn sẽ hỏi gì trước khi đồng ý?

<details><summary>Đáp án gợi ý</summary>

- Yêu cầu là trung bình hay percentile? Nếu yêu cầu viết "500 ms" không rõ, đề xuất làm rõ thành p95.
- p95, p99 là bao nhiêu, số mẫu bao nhiêu (Ví dụ 1: trung bình 329 ms nhưng p95 900 ms).
- Đo ở mức tải nào, trong bao lâu, trên dữ liệu kích thước nào.
- Error rate bao nhiêu; request lỗi có bị loại khỏi phép tính latency không (lỗi trả nhanh có thể kéo trung bình xuống).

Đánh đổi: hỏi thêm mất thời gian của developer, nhưng con số trung bình đơn lẻ không đủ để quyết định.

</details>

2. PO yêu cầu "hệ thống chịu được 10.000 người dùng đồng thời" cho đợt mở bán. Bạn biến yêu cầu này thành gì có thể test được?

<details><summary>Đáp án gợi ý</summary>

Làm rõ: "đồng thời" là đang mở app, hay đang gửi request cùng giây? Mỗi người làm gì (luồng, tỷ lệ), think time bao nhiêu. Dùng quan hệ người dùng đồng thời ≈ throughput × (phản hồi + think time) để chuyển sang req/s (Ví dụ 4), và đối chiếu với số liệu thật của đợt mở bán trước.

Kết quả là các yêu cầu dạng PERF-02, PERF-03 (Ví dụ 2): mức req/s, thời gian, p95, p99, error rate, môi trường, giới hạn. Mở bán theo giờ nghĩa là spike test là bắt buộc, không chỉ stress.

</details>

3. Bài stress test cho p95 ổn định ở 600 ms suốt 15 phút, nhưng throughput thực đạt chỉ 35 req/s thay vì 60 req/s như cấu hình. Phân tích nguyên nhân có thể.

<details><summary>Đáp án gợi ý</summary>

Nhiều khả năng là mô hình đóng hoặc thiếu VU: mỗi VU chờ response xong mới gửi tiếp, hệ thống chậm thì tải tự giảm, nên latency trông ổn trong khi hệ thống không đạt mức tải yêu cầu (coordinated omission theo tài liệu k6). Khả năng khác: máy chạy công cụ tải bị nghẽn CPU hoặc mạng.

Hành động: kiểm executor (dùng arrival-rate cho mô hình mở), số VU cấp phát, tài nguyên máy chạy tải. Kết luận đúng là "chưa kiểm được ở 60 req/s", không phải "đạt".

</details>

4. Ngày mai là đợt khuyến mãi lớn, hôm nay bạn mới được yêu cầu "test hiệu năng". Bạn làm gì trong một ngày?

<details><summary>Đáp án gợi ý</summary>

Không thể làm đầy đủ; mục tiêu là giảm rủi ro lớn nhất và nói rõ phần còn lại:
- Chọn 1–2 luồng có rủi ro cao nhất (thanh toán, trang khuyến mãi).
- Smoke, rồi một bài stress ngắn ở mức cao điểm dự báo trên môi trường gần production nhất được phép.
- Theo dõi chỉ số máy chủ cùng lúc để tìm điểm nghẽn rõ ràng.
- Báo cáo: kết quả, giới hạn (môi trường, dữ liệu, thời gian), rủi ro còn lại, đề xuất giảm thiểu không cần test (tăng tài nguyên dự phòng, giới hạn tốc độ, hàng đợi, chuẩn bị phương án tắt tính năng).

Sau đợt, đề xuất đưa test hiệu năng vào kế hoạch sớm cho các sự kiện sau, dựa trên bài học lần này.

</details>

5. Soak test 8 giờ: p95 tăng dần từ 400 ms lên 1.100 ms, error rate vẫn dưới 0,1%. Developer nói "không có lỗi thì đạt". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Xu hướng tăng liên tục là dấu hiệu tài nguyên bị tích tụ (rò bộ nhớ, kết nối không trả, bảng tạm phình to, cache không giới hạn). Ở production chạy nhiều ngày, latency sẽ tiếp tục tăng tới khi lỗi. Nếu yêu cầu có tiêu chí dạng PERF-04 (p95 không tăng quá 20%), kết quả là không đạt.

Đề nghị đối chiếu với chỉ số máy chủ (bộ nhớ, số kết nối DB, GC) trong cùng khoảng thời gian để định vị. Nếu yêu cầu chưa có tiêu chí xu hướng, đây là phát hiện để bổ sung yêu cầu.

</details>

6. Đội muốn thêm load test vào pipeline mỗi lần merge, ngưỡng p95 ≤ 300 ms. Sau một tuần, pipeline đỏ ngẫu nhiên 3 lần mà không có thay đổi liên quan. Bạn đề xuất gì?

<details><summary>Đáp án gợi ý</summary>

Môi trường CI dùng chung, tài nguyên dao động, nên ngưỡng chặt tạo cảnh báo giả, đội sẽ quen bỏ qua và mất giá trị của gate.

Đề xuất:
- Ngưỡng CI rộng hơn, dùng để bắt suy giảm lớn (ví dụ so với đường cơ sở của các lần chạy gần nhất, không phải một con số cố định chặt).
- Chạy lặp hoặc lấy median của nhiều lần để giảm dao động.
- Bài test đầy đủ với ngưỡng thật chạy theo lịch trên môi trường perf ổn định.

Đánh đổi: ngưỡng rộng có thể bỏ sót suy giảm nhỏ, nhưng bài chạy theo lịch sẽ bắt được.

</details>

7. (Ôn khái niệm) Phân biệt stress, spike và soak test theo mục đích và hình dạng tải.

<details><summary>Đáp án gợi ý</summary>

Theo tài liệu k6:
- **Stress**: tải vượt mức trung bình mong đợi, giữ trong một khoảng; đánh giá hệ thống ở giới hạn.
- **Spike**: tăng đột ngột, ngắn, rất lớn; kiểm hành vi và khả năng sống sót, gồm cả khả năng phục hồi sau đó.
- **Soak**: tải bình thường trong thời gian dài; đánh giá độ tin cậy và hiệu năng theo thời gian (rò rỉ, tích tụ).

Loại test xác định theo mức tải so với tải mong đợi của chính hệ thống, không theo con số tuyệt đối.

</details>

## Nguồn

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*, mục 2.1.4, 2.2.2: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Grafana k6 documentation, *Load test types*: https://grafana.com/docs/k6/latest/testing-guides/test-types/
- Grafana k6 documentation, *Thresholds*: https://grafana.com/docs/k6/latest/using-k6/thresholds/
- Grafana k6 documentation, *Open and closed models* (coordinated omission): https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/
- Số liệu Ví dụ 1: mẫu tự dựng, tính bằng Python
- Đồ án thực hành kiểm thử hiệu năng với k6: https://github.com/MyHanhYuuki/qa-performance-k6-by-template
