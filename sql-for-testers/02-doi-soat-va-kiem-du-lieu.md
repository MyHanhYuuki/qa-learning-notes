# Bài 02: Đối soát và kiểm dữ liệu

Bài này trình bày cách dùng SQL để đối soát số liệu UI hoặc API với cơ sở dữ liệu, tìm bản ghi mồ côi và trùng lặp, đối soát tổng tiền, dùng window function cơ bản, và truy vấn an toàn trên môi trường dùng chung.

- **Cấp độ**: nâng cao
- **Loại**: khái niệm
- **Thời gian đọc**: 35 phút
- **Cập nhật**: 2026-12-25

Bài dùng lại bộ dữ liệu [`schema-mau.sql`](schema-mau.sql) và nối tiếp [Bài 01](01-truy-van-cho-kiem-thu.md) (JOIN, GROUP BY, subquery, bẫy NULL). Mọi truy vấn đã chạy thật trên SQLite 3.49.1; bảng kết quả là kết quả thật. Câu lệnh theo SQL chuẩn, chạy được trên PostgreSQL và MySQL 8.0; khác biệt phương ngữ được ghi chú.

## Khái niệm chính

### Đối soát là gì trong kiểm thử

Đối soát (reconciliation) là so cùng một sự thật ở hai nơi lưu hoặc hai cách tính, rồi giải thích từng chênh lệch. Trong kiểm thử, các cặp thường gặp:

| Cặp đối soát | Câu hỏi | Ví dụ trong bài |
|---|---|---|
| UI hoặc API với DB | Màn hình, response có hiển thị đúng dữ liệu đã lưu không | Ví dụ 1 |
| Bảng đầu (header) với bảng chi tiết | Tổng đơn có bằng tổng các dòng hàng không | Ví dụ 2 |
| Bảng cha với bảng con | Có bản ghi con trỏ tới cha không tồn tại không | Ví dụ 3 |
| Một thực thể với chính nó | Có bản ghi trùng không | Ví dụ 4 |
| Nghiệp vụ với tài chính | Doanh thu theo đơn có bằng tiền thực thu không | Ví dụ 5 |
| Hệ thống với hệ thống ngoài | Giao dịch nội bộ có khớp file đối soát của cổng thanh toán không | Tình huống ở Góc nhìn thực chiến |

### Các loại lỗi dữ liệu và truy vấn phát hiện

| Loại lỗi | Định nghĩa | Mẫu truy vấn |
|---|---|---|
| Bản ghi mồ côi (orphan) | Bản ghi con có khóa ngoại trỏ tới bản ghi cha không tồn tại | LEFT JOIN cha, `WHERE cha.khoa IS NULL AND con.khoa_ngoai IS NOT NULL` |
| Khóa ngoại NULL bất thường | Cột lẽ ra bắt buộc nhưng để trống | `WHERE cot IS NULL` |
| Trùng lặp | Nhiều bản ghi cùng biểu diễn một thực thể hoặc sự kiện | `GROUP BY khoa_nghiep_vu HAVING COUNT(*) > 1` |
| Lệch tổng | Tổng hai nơi khác nhau | So hai `SUM`, rồi đi xuống từng bản ghi |
| Sai trạng thái | Trạng thái không khớp dữ liệu liên quan | Kết hợp điều kiện trạng thái với LEFT JOIN |

Mồ côi tồn tại khi không có ràng buộc `FOREIGN KEY` (bảng nạp qua ETL, hệ thống cũ, cơ sở dữ liệu tách theo service) hoặc khi ràng buộc bị tắt lúc nạp dữ liệu. Có ràng buộc thì không cần kiểm mồ côi trên bảng đó, nhưng vẫn cần kiểm giữa các service không chung cơ sở dữ liệu (nhận định).

### Window function cơ bản

Window function tính trên một tập dòng liên quan tới dòng hiện tại mà **không gộp các dòng lại** như `GROUP BY`; mỗi dòng giữ nguyên danh tính (tài liệu PostgreSQL, *Window Functions*).

| Hàm | Trả về | Dùng khi kiểm dữ liệu |
|---|---|---|
| `ROW_NUMBER()` | Số thứ tự 1, 2, 3… trong mỗi nhóm | Đánh dấu bản ghi trùng: giữ dòng 1, báo các dòng còn lại |
| `RANK()` | Hạng, đồng hạng thì nhảy số (1, 1, 1, 4) | Xếp hạng có đồng hạng |
| `DENSE_RANK()` | Hạng không nhảy số (1, 1, 1, 2) | "Top N giá trị khác nhau" |
| `SUM(...) OVER (ORDER BY ...)` | Tổng lũy kế | Đối soát số dư lũy kế, doanh thu cộng dồn |
| `LAG()` / `LEAD()` | Giá trị của dòng trước / sau | Kiểm chuỗi trạng thái, khoảng cách giữa hai sự kiện |

Cú pháp: `ham() OVER (PARTITION BY nhom ORDER BY thu_tu)`. `PARTITION BY` chia nhóm; `ORDER BY` trong `OVER` quyết định thứ tự tính.

Phương ngữ: window function có trong PostgreSQL từ lâu, trong SQLite từ bản 3.25.0 (2018-09-15), trong MySQL từ 8.0. MySQL 5.7 không có.

### Truy vấn an toàn

| Biện pháp | PostgreSQL | MySQL 8.0 | SQLite |
|---|---|---|---|
| Giao dịch chỉ đọc | `BEGIN READ ONLY;` hoặc `SET TRANSACTION READ ONLY;` | `START TRANSACTION READ ONLY;` | Mở file ở chế độ chỉ đọc: URI `file:ten.db?mode=ro` |
| Giới hạn thời gian chạy | `SET statement_timeout = '30s';` | `SET SESSION max_execution_time = 30000;` (mili giây, chỉ áp cho SELECT) | Không có tham số tương đương ở mức SQL |
| Giới hạn số dòng | `LIMIT 100` hoặc `FETCH FIRST 100 ROWS ONLY` | `LIMIT 100` | `LIMIT 100` |
| Tài khoản | Tài khoản chỉ có quyền SELECT | Như trên | Quyền file của hệ điều hành |

Theo tài liệu PostgreSQL, giao dịch READ ONLY chặn INSERT, UPDATE, DELETE, MERGE, các lệnh CREATE, ALTER, DROP, TRUNCATE…, nhưng đây là khái niệm chỉ đọc "mức cao", không ngăn mọi thao tác ghi xuống đĩa. Lớp bảo vệ chính vẫn là **tài khoản chỉ có quyền đọc**; giao dịch chỉ đọc là lớp thứ hai chống gõ nhầm.

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Đối soát từ tổng xuống chi tiết

Tổng khớp chưa chắc đúng: hai lỗi ngược dấu có thể triệt tiêu nhau. Trong Ví dụ 5, chênh lệch tổng chỉ 20.000 đồng nhưng thực chất là hai lỗi nghiêm trọng: một đơn thiếu 80.000, một đơn thu thừa 60.000. Quy trình nên là: so tổng để biết có vấn đề, rồi **luôn** đi xuống mức từng bản ghi để liệt kê chênh lệch, kể cả khi tổng khớp với những luồng có rủi ro tài chính.

```mermaid
flowchart TD
    A["So tổng hai nơi<br/>(SUM đơn PAID với SUM tiền thu)"] --> B{"Tổng khớp?"}
    B -- "Lệch" --> D["Đi xuống từng bản ghi:<br/>liệt kê chênh lệch theo đơn"]
    B -- "Khớp" --> C{"Luồng có rủi ro<br/>tài chính?"}
    C -- "Có" --> D
    C -- "Không" --> OK["Ghi nhận khớp"]
    D --> E["Giải thích từng chênh lệch<br/>(thiếu tiền, thu thừa, trùng, mồ côi)"]
```

### 2. Định nghĩa "trùng" là quyết định nghiệp vụ

Hai khách cùng email khác hoa thường có phải một người? Hai giao dịch cùng số tiền cho cùng đơn trong cùng ngày có phải trừ tiền hai lần, hay khách mua thêm? Tester không tự quyết định khóa trùng; tester đề xuất khóa nghiệp vụ (email chuẩn hóa, mã giao dịch của cổng thanh toán, idempotency key) và xác nhận với PO hoặc người nắm nghiệp vụ. Ghi khóa đã thống nhất vào truy vấn kiểm.

### 3. Đối soát với hệ thống ngoài

**Tình huống minh họa.** Cổng thanh toán gửi file đối soát mỗi ngày. Đội test chỉ kiểm callback cập nhật trạng thái đơn, chưa từng so file đối soát với bảng `payments`. Sau release, kế toán phát hiện 0,3% giao dịch có ở cổng nhưng không có trong hệ thống (callback bị timeout, không có cơ chế thử lại). Bài học: với luồng tiền, test case phải gồm cả bước đối soát với nguồn bên ngoài, ít nhất trên môi trường sandbox, và phải có test cho callback bị mất hoặc đến trễ.

### 4. An toàn: giá trị của dữ liệu lớn hơn giá trị của câu truy vấn

Quy tắc đội nên thống nhất từ đầu dự án:
- Mặc định dùng tài khoản chỉ đọc. Câu lệnh ghi (sửa dữ liệu test) chỉ chạy trên môi trường được phép, có người thứ hai xem trước nếu là môi trường dùng chung.
- **Không truy vấn production nếu chưa được phê duyệt** theo quy trình của tổ chức (người phê duyệt, mục đích, phạm vi, thời gian). Production chứa dữ liệu cá nhân thật và phục vụ người dùng thật; một truy vấn nặng có thể làm chậm hệ thống.
- Kết quả có dữ liệu cá nhân không dán vào bug report, chat hay tài liệu công khai; chỉ ghi mã bản ghi. Xem thêm [Quản lý dữ liệu test](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md).
- Câu lệnh UPDATE, DELETE luôn viết dạng SELECT trước với cùng điều kiện `WHERE`, đếm số dòng, rồi mới đổi thành lệnh ghi trong một giao dịch có thể ROLLBACK.

## Ví dụ

### Ví dụ 1: Đối soát API với DB

API `GET /customers/1/summary` trên môi trường test trả về (response minh họa):

```json
{ "customerId": 1, "orderCount": 2, "totalSpent": 470000 }
```

Đặc tả: `orderCount` là số đơn PAID, `totalSpent` là tổng tiền các đơn PAID. Truy vấn kết quả mong đợi:

```sql
SELECT c.customer_id,
       COUNT(o.order_id)                 AS order_count,
       COALESCE(SUM(o.total_amount), 0)  AS total_spent
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id AND o.status = 'PAID'
WHERE c.customer_id = 1
GROUP BY c.customer_id;
```

| customer_id | order_count | total_spent |
|---|---|---|
| 1 | 2 | 470000 |

Bảng đối soát:

| Trường | API | DB | Kết luận |
|---|---|---|---|
| `orderCount` | 2 | 2 | Khớp |
| `totalSpent` | 470000 | 470000 | Khớp |

Ba chi tiết của truy vấn mong đợi:
- LEFT JOIN để khách chưa có đơn vẫn ra một dòng; INNER JOIN sẽ trả 0 dòng thay vì `0, 0`.
- `COUNT(o.order_id)` thay vì `COUNT(*)`: với khách chưa có đơn, `COUNT(*)` trả 1 (dòng NULL của LEFT JOIN), sai.
- `COALESCE(SUM(...), 0)` vì `SUM` trên tập rỗng trả NULL. Nếu API trả `0` còn truy vấn trả NULL, so sánh tự động sẽ báo lệch giả.

Khi so tự động, cũng cần thống nhất kiểu số: API có thể trả `470000.0` hoặc chuỗi `"470000"`. Tiền nên được so bằng số nguyên hoặc decimal, không bằng số thực dấu phẩy động (nhận định).

### Ví dụ 2: Bảng đầu và bảng chi tiết

Tổng đơn phải bằng tổng `quantity * unit_price` của các dòng hàng (giả định đặc tả không có phí ship, giảm giá):

```sql
SELECT o.order_id,
       o.total_amount,
       COALESCE(SUM(i.quantity * i.unit_price), 0) AS tong_dong_hang,
       o.total_amount - COALESCE(SUM(i.quantity * i.unit_price), 0) AS chenh_lech
FROM orders o
LEFT JOIN order_items i ON i.order_id = o.order_id
GROUP BY o.order_id, o.total_amount
HAVING o.total_amount <> COALESCE(SUM(i.quantity * i.unit_price), 0)
ORDER BY o.order_id;
```

| order_id | total_amount | tong_dong_hang | chenh_lech |
|---|---|---|---|
| 103 | 500000 | 450000 | 50000 |
| 109 | 40000 | 0 | 40000 |

Hai lỗi khác loại: đơn 103 tính sai tổng; đơn 109 không có dòng hàng nào. Nếu dùng INNER JOIN, đơn 109 sẽ không xuất hiện. Ở hệ thống thật, công thức tổng thường có thêm phí ship, giảm giá, thuế; truy vấn phải tính theo đúng công thức trong đặc tả, và nếu đặc tả không rõ công thức thì đó là một phát hiện cần hỏi.

### Ví dụ 3: Bản ghi mồ côi và khóa ngoại NULL

Gom mọi kiểm tra mồ côi vào một truy vấn để chạy định kỳ:

```sql
SELECT 'orders.customer_id' AS cot, o.order_id AS ban_ghi, o.customer_id AS khoa_tro_toi
FROM orders o
LEFT JOIN customers c ON c.customer_id = o.customer_id
WHERE o.customer_id IS NOT NULL AND c.customer_id IS NULL
UNION ALL
SELECT 'order_items.order_id', i.item_id, i.order_id
FROM order_items i
LEFT JOIN orders o ON o.order_id = i.order_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'payments.order_id', p.payment_id, p.order_id
FROM payments p
LEFT JOIN orders o ON o.order_id = p.order_id
WHERE o.order_id IS NULL;
```

| cot | ban_ghi | khoa_tro_toi |
|---|---|---|
| orders.customer_id | 106 | 99 |
| order_items.order_id | 10 | 999 |

Không có thanh toán mồ côi; hai kiểm tra kia mỗi cái bắt một lỗi. Điều kiện `o.customer_id IS NOT NULL` tách riêng hai vấn đề: mồ côi (trỏ tới khách không tồn tại) và thiếu khóa (NULL). Khóa NULL kiểm riêng:

```sql
SELECT order_id, status, total_amount
FROM orders
WHERE customer_id IS NULL;
```

| order_id | status | total_amount |
|---|---|---|
| 110 | PENDING | 30000 |

Hai vấn đề có nguyên nhân khác nhau (xóa khách mà không xử lý đơn, so với luồng khách vãng lai không gán khách), nên báo thành hai bug riêng.

### Ví dụ 4: Bản ghi trùng

**Khách trùng email.** So khớp chính xác:

```sql
SELECT email, COUNT(*) AS so_ban_ghi
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;
```

| email | so_ban_ghi |
|---|---|

Không có dòng nào trên SQLite (và trên PostgreSQL). Chuẩn hóa trước khi so:

```sql
SELECT LOWER(email) AS email_chuan_hoa,
       COUNT(*)      AS so_ban_ghi,
       MIN(customer_id) AS id_nho_nhat,
       MAX(customer_id) AS id_lon_nhat
FROM customers
GROUP BY LOWER(email)
HAVING COUNT(*) > 1;
```

| email_chuan_hoa | so_ban_ghi | id_nho_nhat | id_lon_nhat |
|---|---|---|---|
| binh@example.com | 2 | 2 | 5 |

Phương ngữ quan trọng: collation mặc định của MySQL 8.0 là `utf8mb4_0900_ai_ci`, so sánh chuỗi không phân biệt hoa thường. Trên MySQL, truy vấn so khớp chính xác ở trên đã trả về dòng trùng, và `WHERE email = 'binh@example.com'` khớp cả hai khách. Cùng truy vấn kiểm có thể cho kết quả khác nhau giữa môi trường SQLite cục bộ và MySQL staging. Ở thực tế, chuẩn hóa email còn có thể cần cắt khoảng trắng (`TRIM`).

**Trừ tiền hai lần.** Một đơn có hơn một giao dịch SUCCESS:

```sql
SELECT order_id,
       COUNT(*)    AS so_giao_dich,
       SUM(amount) AS tong_da_tru
FROM payments
WHERE status = 'SUCCESS'
GROUP BY order_id
HAVING COUNT(*) > 1;
```

| order_id | so_giao_dich | tong_da_tru |
|---|---|---|
| 108 | 2 | 120000 |

Đơn 108 giá 60.000 bị trừ 120.000. Nguyên nhân thường gặp (nhận định): người dùng bấm thanh toán hai lần, client thử lại khi timeout mà API không có idempotency key. Đây là lý do test case thanh toán nên có bước "gửi lại cùng request" và kiểm DB sau đó.

### Ví dụ 5: Đối soát tổng tiền

So tổng doanh thu theo đơn với tổng tiền thực thu:

```sql
SELECT
  (SELECT SUM(total_amount) FROM orders   WHERE status = 'PAID')    AS doanh_thu_theo_don,
  (SELECT SUM(amount)       FROM payments WHERE status = 'SUCCESS') AS tien_thu_theo_payment;
```

| doanh_thu_theo_don | tien_thu_theo_payment |
|---|---|
| 1260000 | 1240000 |

Chênh 20.000. Đi xuống từng đơn, gộp `payments` theo đơn **trước** khi JOIN:

```sql
SELECT o.order_id,
       o.total_amount,
       COALESCE(p.da_thu, 0)                  AS da_thu,
       COALESCE(p.da_thu, 0) - o.total_amount AS chenh_lech
FROM orders o
LEFT JOIN (
  SELECT order_id, SUM(amount) AS da_thu
  FROM payments
  WHERE status = 'SUCCESS'
  GROUP BY order_id
) p ON p.order_id = o.order_id
WHERE o.status = 'PAID'
  AND COALESCE(p.da_thu, 0) <> o.total_amount
ORDER BY o.order_id;
```

| order_id | total_amount | da_thu | chenh_lech |
|---|---|---|---|
| 105 | 80000 | 0 | -80000 |
| 108 | 60000 | 120000 | 60000 |

Chênh 20.000 ở mức tổng là −80.000 + 60.000. Hai lỗi cùng lớn hơn chênh lệch tổng.

**Bẫy nhân bản dòng khi JOIN một-nhiều.** Tính doanh thu sau khi JOIN với `order_items`:

```sql
SELECT SUM(o.total_amount) AS tong_sai
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
WHERE o.status = 'PAID';
```

| tong_sai |
|---|
| 1610000 |

So với cách đúng:

```sql
SELECT SUM(total_amount) AS tong_dung
FROM orders
WHERE status = 'PAID';
```

| tong_dung |
|---|
| 1260000 |

Đơn 101 có hai dòng hàng nên `total_amount` 350.000 bị cộng hai lần: 1.260.000 + 350.000 = 1.610.000. Quy tắc: cộng cột của bảng cha thì không JOIN với bảng con, hoặc gộp bảng con trước trong bảng dẫn xuất như truy vấn đi xuống từng đơn ở trên.

### Ví dụ 6: Window function

**ROW_NUMBER đánh dấu giao dịch trùng:**

```sql
SELECT payment_id, order_id, amount,
       ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY payment_id) AS lan_thu
FROM payments
WHERE status = 'SUCCESS'
ORDER BY order_id, payment_id;
```

| payment_id | order_id | amount | lan_thu |
|---|---|---|---|
| 1 | 101 | 350000 | 1 |
| 2 | 102 | 120000 | 1 |
| 3 | 103 | 500000 | 1 |
| 5 | 106 | 150000 | 1 |
| 6 | 108 | 60000 | 1 |
| 7 | 108 | 60000 | 2 |

Chỉ lấy các giao dịch thừa (để đưa vào bug report hoặc danh sách hoàn tiền):

```sql
SELECT payment_id, order_id, amount
FROM (
  SELECT payment_id, order_id, amount,
         ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY payment_id) AS rn
  FROM payments
  WHERE status = 'SUCCESS'
) t
WHERE rn > 1;
```

| payment_id | order_id | amount |
|---|---|---|
| 7 | 108 | 60000 |

So với `GROUP BY ... HAVING` ở Ví dụ 4: `GROUP BY` cho biết đơn nào bị trùng; `ROW_NUMBER` chỉ ra chính xác bản ghi nào là bản thừa. Không lọc được `rn` ngay trong `WHERE` của cùng câu, vì window function được tính sau `WHERE`; cần bọc trong bảng dẫn xuất.

**Tổng lũy kế theo ngày:**

```sql
SELECT order_date,
       SUM(total_amount) AS doanh_thu_ngay,
       SUM(SUM(total_amount)) OVER (ORDER BY order_date) AS luy_ke
FROM orders
WHERE status = 'PAID'
GROUP BY order_date
ORDER BY order_date;
```

| order_date | doanh_thu_ngay | luy_ke |
|---|---|---|
| 2026-12-01 | 350000 | 350000 |
| 2026-12-02 | 500000 | 850000 |
| 2026-12-03 | 120000 | 970000 |
| 2026-12-05 | 230000 | 1200000 |
| 2026-12-06 | 60000 | 1260000 |

Dùng để đối soát biểu đồ doanh thu cộng dồn trên dashboard. Dòng cuối phải bằng tổng doanh thu ở Ví dụ 5. Ngày 4 không có dòng vì không có đơn PAID; nếu dashboard hiển thị ngày 4 với giá trị 0, đó là khác biệt về cách trình bày, không phải lệch số.

**ROW_NUMBER, RANK và DENSE_RANK khi đồng hạng:**

```sql
SELECT customer_id, so_don,
       ROW_NUMBER() OVER (ORDER BY so_don DESC, customer_id) AS so_thu_tu,
       RANK()       OVER (ORDER BY so_don DESC) AS hang_rank,
       DENSE_RANK() OVER (ORDER BY so_don DESC) AS hang_dense
FROM (
  SELECT customer_id, COUNT(*) AS so_don
  FROM orders
  WHERE customer_id IS NOT NULL
  GROUP BY customer_id
) t
ORDER BY so_don DESC, customer_id;
```

| customer_id | so_don | so_thu_tu | hang_rank | hang_dense |
|---|---|---|---|---|
| 1 | 2 | 1 | 1 | 1 |
| 2 | 2 | 2 | 1 | 1 |
| 3 | 2 | 3 | 1 | 1 |
| 5 | 1 | 4 | 4 | 2 |
| 6 | 1 | 5 | 4 | 2 |
| 99 | 1 | 6 | 4 | 2 |

Khi kiểm tính năng "top 3 khách", câu hỏi cho PO là: đồng hạng xử lý thế nào? `ROW_NUMBER` cắt cứng 3 dòng (chọn ai trong số đồng hạng phụ thuộc tiêu chí phụ), `RANK` giữ cả ba khách hạng 1, `DENSE_RANK <= 3` trả cả sáu khách. Đây là ca biên tốt để thiết kế test.

**LAG kiểm chuỗi sự kiện:**

```sql
SELECT customer_id, order_id, order_date,
       LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS don_truoc
FROM orders
WHERE customer_id IN (1, 2)
ORDER BY customer_id, order_date, order_id;
```

| customer_id | order_id | order_date | don_truoc |
|---|---|---|---|
| 1 | 101 | 2026-12-01 | NULL |
| 1 | 102 | 2026-12-03 | 2026-12-01 |
| 2 | 103 | 2026-12-02 | NULL |
| 2 | 109 | 2026-12-06 | 2026-12-02 |

Ứng dụng: kiểm quy tắc kiểu "voucher khách quay lại chỉ áp cho đơn cách đơn trước ít nhất N ngày", hoặc kiểm lịch sử trạng thái không đi ngược (đơn CANCELLED không thể có trạng thái sau là PAID).

### Ví dụ 7: Truy vấn chỉ đọc

Mở cơ sở dữ liệu mẫu ở chế độ chỉ đọc bằng Python `sqlite3` (đã chạy thật):

```python
import sqlite3
ro = sqlite3.connect("file:demo.db?mode=ro", uri=True)
ro.execute("SELECT COUNT(*) FROM orders").fetchone()   # (10,)
ro.execute("UPDATE orders SET status = 'PAID' WHERE order_id = 107")
# sqlite3.OperationalError: attempt to write a readonly database
```

Tương đương trên PostgreSQL và MySQL (chưa chạy trong bài; cú pháp theo tài liệu chính thức):

```sql
-- PostgreSQL
BEGIN READ ONLY;
SET LOCAL statement_timeout = '30s';
SELECT ...;
COMMIT;

-- MySQL 8.0
SET SESSION max_execution_time = 30000;
START TRANSACTION READ ONLY;
SELECT ...;
COMMIT;
```

### Bảng tổng hợp phát hiện

| # | Phát hiện | Truy vấn | Bug riêng? |
|---|---|---|---|
| 1 | Đơn 103 tổng lệch dòng hàng 50.000 | Ví dụ 2 | Có |
| 2 | Đơn 109 không có dòng hàng | Ví dụ 2 | Có |
| 3 | Đơn 106 trỏ tới khách không tồn tại | Ví dụ 3 | Có |
| 4 | Dòng hàng 10 trỏ tới đơn không tồn tại | Ví dụ 3 | Có |
| 5 | Đơn 110 không có khách | Ví dụ 3 | Có, cần hỏi nghiệp vụ |
| 6 | Khách 2 và 5 trùng email | Ví dụ 4 | Có |
| 7 | Đơn 108 bị trừ tiền hai lần | Ví dụ 4, 6 | Có, mức nghiêm trọng cao |
| 8 | Đơn 105 PAID chưa thu tiền | Ví dụ 5 (và Bài 01) | Có, mức nghiêm trọng cao |

## Lỗi hay gặp

- So tổng thấy khớp rồi dừng, không đi xuống từng bản ghi; bỏ sót lỗi bù trừ nhau.
- `SUM` cột của bảng cha sau khi JOIN với bảng con, tổng bị nhân lên.
- Dùng `COUNT(*)` sau LEFT JOIN, đếm 1 cho bản ghi không có dữ liệu liên quan.
- Không `COALESCE` kết quả `SUM`, so sánh NULL với 0 và báo lệch giả.
- Kiểm trùng bằng so khớp chính xác mà không hỏi khóa nghiệp vụ; hoặc quên collation của MySQL làm kết quả khác môi trường cục bộ.
- So tiền bằng số thực dấu phẩy động.
- Chạy UPDATE, DELETE trên môi trường dùng chung mà không SELECT kiểm số dòng trước.
- Truy vấn production "chỉ xem một chút" không qua phê duyệt; dán kết quả có dữ liệu cá nhân vào bug report.
- Lọc kết quả window function ngay trong `WHERE` của cùng câu.

## Câu hỏi tự kiểm

1. Dashboard doanh thu tháng khớp đúng với tổng tiền thực thu từ cổng thanh toán. PM muốn bỏ bước đối soát chi tiết vì "tổng đã khớp". Bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Tổng khớp không loại trừ lỗi bù trừ. Dẫn chứng từ dữ liệu thử: chênh tổng 20.000 thực chất là một đơn thiếu 80.000 và một đơn thu thừa 60.000 (Ví dụ 5); nếu hai lỗi bằng nhau, tổng sẽ khớp tuyệt đối. Với khách hàng, mỗi lỗi vẫn là tiền thật: một người bị trừ hai lần, một đơn giao hàng chưa thu tiền.

Đề xuất cân bằng chi phí: giữ đối soát chi tiết tự động (một truy vấn chạy sau mỗi đợt test hoặc mỗi đêm trên staging), chỉ cần người xem khi có dòng chênh lệch. Chi phí thấp, còn rủi ro tài chính và uy tín thì cao.

</details>

2. Truy vấn kiểm khách trùng email của bạn trả 0 dòng trên SQLite cục bộ, nhưng đồng nghiệp chạy cùng câu trên staging MySQL ra 37 dòng. Phân tích nguyên nhân và bạn chuẩn hóa truy vấn thế nào?

<details><summary>Đáp án gợi ý</summary>

Collation mặc định của MySQL 8.0 (`utf8mb4_0900_ai_ci`) không phân biệt hoa thường nên `GROUP BY email` gộp `binh@` với `BINH@`; SQLite và PostgreSQL so chính xác (Ví dụ 4). Không bên nào "sai", truy vấn chưa nói rõ định nghĩa trùng.

Chuẩn hóa: xác nhận với PO khóa trùng (email không phân biệt hoa thường, đã cắt khoảng trắng), viết tường minh `GROUP BY LOWER(TRIM(email))` để mọi hệ quản trị cho cùng kết quả. Đồng thời đây là một phát hiện về sản phẩm: hệ thống cho đăng ký hai tài khoản chỉ khác hoa thường. Cần hỏi đó có phải hành vi mong muốn, và test đăng ký cần thêm ca này.

</details>

3. Bạn tìm thấy 15 giao dịch trừ tiền hai lần trên staging sau đợt test tải. Developer nói "staging thôi, test tải bắn trùng request". Bạn làm gì?

<details><summary>Đáp án gợi ý</summary>

Phân biệt hai giả thuyết bằng dữ liệu:
- Kịch bản test tải có gửi trùng request không (xem script, log của công cụ).
- Nếu có: hệ thống có idempotency key không. Nếu không có, người dùng thật bấm hai lần hoặc client thử lại khi timeout cũng gây ra đúng lỗi này. Đây vẫn là bug.
- Nếu không gửi trùng: có lỗi đồng thời (race condition) ở phía server, mức nghiêm trọng cao.

Dùng `ROW_NUMBER` liệt kê chính xác giao dịch thừa kèm thời điểm (Ví dụ 6) để developer tái hiện. Đánh đổi: điều tra mất thời gian trong đợt test tải; nhưng lỗi trừ tiền trùng trên production tốn chi phí hoàn tiền và uy tín lớn hơn nhiều.

</details>

4. Bạn cần kiểm tính năng xuất báo cáo cho kế toán từ dữ liệu production, vì staging không có dữ liệu đủ đa dạng. Bạn tiến hành thế nào?

<details><summary>Đáp án gợi ý</summary>

Không tự truy vấn production. Các bước:
- Xin phê duyệt theo quy trình của tổ chức: mục đích, phạm vi bảng và cột, thời gian, ai chạy.
- Đề xuất phương án ít rủi ro hơn trước: bản sao production đã che dữ liệu cá nhân, hoặc tạo dữ liệu tổng hợp đa dạng hơn trên staging (xem [Quản lý dữ liệu test](../test-data-and-ci-cd/02-quan-ly-du-lieu-test.md)).
- Nếu được duyệt truy vấn production: tài khoản chỉ đọc, bản sao đọc (read replica) nếu có, giao dịch chỉ đọc, giới hạn thời gian chạy, tránh giờ cao điểm, chỉ lấy cột cần thiết, không lưu kết quả có dữ liệu cá nhân ra ngoài.

Đánh đổi: phê duyệt làm chậm vài ngày; nhưng một truy vấn nặng làm chậm production, hay một file kết quả có dữ liệu khách hàng bị lộ, là sự cố thật.

</details>

5. Tính năng "Top 10 sản phẩm bán chạy" cho kết quả mỗi lần tải lại khác nhau ở vị trí 9 và 10, dù dữ liệu không đổi. Phân tích nguyên nhân có thể và bạn thiết kế test thế nào?

<details><summary>Đáp án gợi ý</summary>

Nguyên nhân có thể: các sản phẩm ở vị trí 9, 10, 11 đồng hạng; truy vấn dùng `ORDER BY so_luong DESC LIMIT 10` hoặc `ROW_NUMBER` mà không có tiêu chí phụ, nên hệ quản trị trả thứ tự bất kỳ giữa các dòng đồng hạng.

Test: tạo dữ liệu có đồng hạng đúng ở ranh giới vị trí 10 (ca biên). Hỏi PO quy tắc mong muốn: thêm tiêu chí phụ (tên, mã sản phẩm), hiển thị tất cả sản phẩm đồng hạng (`RANK`), hay chấp nhận cắt. Viết truy vấn mong đợi bằng hàm tương ứng (Ví dụ 6) để so. Đây là lỗi yêu cầu chưa rõ hơn là lỗi code, nên báo kèm câu hỏi cho PO.

</details>

6. Đồng nghiệp cần xóa 200 đơn test cũ trên staging dùng chung và nhờ bạn xem câu `DELETE FROM orders WHERE order_date < '2026-11-01'`. Bạn góp ý gì?

<details><summary>Đáp án gợi ý</summary>

- Điều kiện chỉ theo ngày sẽ xóa cả đơn của đội khác cũng nằm trong khoảng đó. Cần điều kiện nhận diện dữ liệu của đội mình (tiền tố mã, tài khoản test, cột đánh dấu dữ liệu test).
- Viết SELECT COUNT với cùng `WHERE` trước, so với con số 200 mong đợi.
- Xóa bảng con trước (`order_items`, `payments`) hoặc dùng cơ chế xóa có sẵn của ứng dụng; nếu không sẽ tạo đúng loại bản ghi mồ côi ở Ví dụ 3, vì các bảng này không có `FOREIGN KEY`.
- Chạy trong giao dịch, kiểm số dòng bị ảnh hưởng trước khi COMMIT; báo các đội khác trước.

Đánh đổi: thêm vài bước, nhưng xóa nhầm dữ liệu dùng chung có thể làm mất hàng ngày công của đội khác.

</details>

7. (Ôn khái niệm) Khi nào dùng `GROUP BY ... HAVING COUNT(*) > 1` và khi nào dùng `ROW_NUMBER()` để xử lý bản ghi trùng?

<details><summary>Đáp án gợi ý</summary>

`GROUP BY ... HAVING` trả một dòng mỗi nhóm trùng: trả lời "khóa nào bị trùng, bao nhiêu lần". `ROW_NUMBER() OVER (PARTITION BY khoa ORDER BY ...)` giữ mọi dòng và đánh số trong nhóm: trả lời "bản ghi cụ thể nào là bản thừa", dùng để liệt kê hoặc làm danh sách cần xử lý (Ví dụ 4, 6). Kết quả window function phải lọc ở truy vấn bọc ngoài vì nó được tính sau `WHERE`.

</details>

## Nguồn

- Truy vấn và kết quả: chạy thật trên SQLite 3.49.1 với [`schema-mau.sql`](schema-mau.sql) (dữ liệu tự dựng)
- PostgreSQL, *Window Functions* (tutorial): https://www.postgresql.org/docs/current/tutorial-window.html
- PostgreSQL, *SET TRANSACTION* (chế độ READ ONLY và giới hạn của nó): https://www.postgresql.org/docs/current/sql-set-transaction.html
- PostgreSQL, *Client Connection Defaults* (`statement_timeout`): https://www.postgresql.org/docs/current/runtime-config-client.html
- SQLite, *Window Functions* (có từ 3.25.0): https://www.sqlite.org/windowfunctions.html
- SQLite, *Uniform Resource Identifiers* (`mode=ro`): https://www.sqlite.org/uri.html
- MySQL 8.0 Reference Manual, *Window Functions*: https://dev.mysql.com/doc/refman/8.0/en/window-functions.html
- MySQL 8.0 Reference Manual, *START TRANSACTION, COMMIT, and ROLLBACK* (`READ ONLY`): https://dev.mysql.com/doc/refman/8.0/en/commit.html
- MySQL 8.0 Reference Manual, *Case Sensitivity in String Searches* (collation mặc định `utf8mb4_0900_ai_ci`): https://dev.mysql.com/doc/refman/8.0/en/case-sensitivity.html
- MySQL 8.0 Reference Manual, *Server System Variables* (`max_execution_time`): https://dev.mysql.com/doc/refman/8.0/en/server-system-variables.html
- Đồ án thực hành kiểm thử cơ sở dữ liệu bằng SQL: https://github.com/MyHanhYuuki/qa-database-sql-by-template
