# Bài 01: Truy vấn SQL cho kiểm thử

Bài này trình bày những câu truy vấn tester dùng hằng ngày để kiểm dữ liệu sau khi chạy test: SELECT có điều kiện, các loại JOIN (đặc biệt LEFT JOIN để tìm bản ghi thiếu), GROUP BY với HAVING, và subquery, kèm các bẫy làm câu truy vấn trả kết quả "sạch" trong khi dữ liệu đang sai.

- **Cấp độ**: trung bình
- **Loại**: khái niệm
- **Thời gian đọc**: 30 phút
- **Cập nhật**: 2026-12-25

Mọi truy vấn trong bài đã được chạy thật trên SQLite 3.49 với bộ dữ liệu [`schema-mau.sql`](schema-mau.sql); bảng kết quả dưới mỗi truy vấn là kết quả thật. Câu lệnh viết theo SQL chuẩn, chạy được trên PostgreSQL và MySQL 8.0; chỗ nào khác phương ngữ thì có ghi chú.

## Khái niệm chính

### Bộ dữ liệu mẫu

Bối cảnh: hệ thống đặt hàng của một app thương mại điện tử giả định. Bốn bảng:

| Bảng | Cột chính | Ghi chú |
|---|---|---|
| `customers` | `customer_id`, `full_name`, `email`, `city` | 6 khách |
| `orders` | `order_id`, `customer_id`, `status` (PENDING, PAID, CANCELLED), `total_amount`, `order_date` | 10 đơn; `customer_id` cho phép NULL |
| `order_items` | `item_id`, `order_id`, `product_name`, `quantity`, `unit_price` | 11 dòng hàng |
| `payments` | `payment_id`, `order_id`, `amount`, `status` (SUCCESS, REFUNDED), `paid_date` | 7 giao dịch |

Ba cột khóa ngoại cố ý **không** khai báo `FOREIGN KEY`, mô phỏng bảng được nạp qua ETL hoặc kế thừa từ hệ thống cũ. Đây là tình trạng thường gặp ở dự án thật (nhận định), và là lý do tester phải tự kiểm toàn vẹn dữ liệu bằng truy vấn. Bộ dữ liệu cũng cố ý chứa một số lỗi; bài này và [Bài 02](02-doi-soat-va-kiem-du-lieu.md) sẽ lần lượt tìm ra chúng.

Quan hệ logic giữa bốn bảng (đường nối là quan hệ theo nghiệp vụ, không có ràng buộc `FOREIGN KEY` trong schema):

```mermaid
erDiagram
    customers |o--o{ orders : "customer_id (cho phép NULL)"
    orders ||--o{ order_items : "order_id"
    orders ||--o{ payments : "order_id"
    customers {
        INTEGER customer_id PK
        VARCHAR full_name
        VARCHAR email
        VARCHAR city
    }
    orders {
        INTEGER order_id PK
        INTEGER customer_id
        VARCHAR status
        BIGINT total_amount
        DATE order_date
    }
    order_items {
        INTEGER item_id PK
        INTEGER order_id
        VARCHAR product_name
        INTEGER quantity
        BIGINT unit_price
    }
    payments {
        INTEGER payment_id PK
        INTEGER order_id
        BIGINT amount
        VARCHAR status
        DATE paid_date
    }
```

Cách chạy lại: tạo cơ sở dữ liệu trống rồi nạp file, ví dụ `sqlite3 mau.db < schema-mau.sql` hoặc `psql -d mau -f schema-mau.sql`.

### Thứ tự thực thi logic của SELECT

Câu SELECT được viết theo một thứ tự nhưng được đánh giá theo thứ tự khác. Hiểu thứ tự này giải thích phần lớn lỗi truy vấn của tester.

| Thứ tự logic | Mệnh đề | Hệ quả khi kiểm dữ liệu |
|---|---|---|
| 1 | `FROM`, `JOIN ... ON` | Ghép bảng trước. Điều kiện trong `ON` quyết định dòng nào được ghép |
| 2 | `WHERE` | Lọc từng dòng sau khi ghép. Không dùng được hàm gộp (`COUNT`, `SUM`) |
| 3 | `GROUP BY` | Gom nhóm |
| 4 | `HAVING` | Lọc nhóm, dùng được hàm gộp |
| 5 | `SELECT` | Tính cột, đặt alias |
| 6 | `ORDER BY` | Sắp xếp; không có `ORDER BY` thì thứ tự dòng không được bảo đảm |
| 7 | `LIMIT` / `FETCH FIRST` | Cắt số dòng |

Thứ tự này là mô hình logic chung của SQL; bộ tối ưu của từng hệ quản trị có thể thực thi khác miễn kết quả tương đương.

### Các loại JOIN

| JOIN | Trả về | Dùng trong kiểm thử để |
|---|---|---|
| `INNER JOIN` | Chỉ các dòng khớp ở cả hai bảng | Xem dữ liệu đầy đủ của các bản ghi hợp lệ |
| `LEFT JOIN` | Mọi dòng bảng trái, cột bảng phải là NULL nếu không khớp | **Tìm bản ghi thiếu**: khách chưa có đơn, đơn PAID chưa có thanh toán |
| `RIGHT JOIN` | Ngược lại của LEFT JOIN | Hiếm dùng; đổi chỗ hai bảng rồi viết LEFT JOIN dễ đọc hơn |
| `FULL OUTER JOIN` | Mọi dòng hai bên, NULL ở phía không khớp | Đối soát hai nguồn (bản ghi chỉ có ở A hoặc chỉ có ở B) |
| `CROSS JOIN` | Tích Descartes | Sinh tổ hợp dữ liệu test; hiếm khi dùng để kiểm |

Phương ngữ: PostgreSQL hỗ trợ đủ cả năm loại. SQLite hỗ trợ `RIGHT` và `FULL OUTER JOIN` từ bản 3.39.0. Cú pháp JOIN của MySQL 8.0 không có `FULL OUTER JOIN`; cách thay thế thường dùng là `LEFT JOIN ... UNION ... RIGHT JOIN`.

### GROUP BY, HAVING và các hàm đếm

| Biểu thức | Đếm gì | Ghi chú |
|---|---|---|
| `COUNT(*)` | Mọi dòng | Kể cả dòng có NULL |
| `COUNT(cot)` | Dòng mà `cot` khác NULL | Khác `COUNT(*)` khi cột có NULL |
| `COUNT(DISTINCT cot)` | Giá trị khác nhau, bỏ NULL | Dùng để phát hiện trùng: so với `COUNT(cot)` |
| `SUM`, `AVG`, `MIN`, `MAX` | Bỏ qua NULL | `SUM` trên tập rỗng trả NULL, không trả 0 |

### Subquery

| Dạng | Ví dụ dùng khi kiểm |
|---|---|
| Subquery vô hướng (trả một giá trị) | So từng đơn với trung bình |
| `IN` / `NOT IN` | Lọc theo danh sách; **`NOT IN` gặp NULL sẽ trả rỗng** |
| `EXISTS` / `NOT EXISTS` | Kiểm có hay không có bản ghi liên quan; an toàn với NULL |
| Bảng dẫn xuất (subquery trong `FROM`) | Gộp hai bước: đếm theo nhóm rồi lọc trên kết quả đếm. MySQL và PostgreSQL bắt buộc đặt alias cho bảng dẫn xuất |

## Góc nhìn thực chiến

Phần này là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành. Các tình huống là minh họa tự dựng, không phải số liệu dự án thật.

### 1. Truy vấn không trả dòng nào chưa chắc là dữ liệu đúng

Một truy vấn kiểm "không có lỗi" chỉ có giá trị khi chính truy vấn đó đúng. Thói quen của người có kinh nghiệm: trước khi tin một kết quả rỗng, cho truy vấn chạy trên một trường hợp **biết chắc là có lỗi** (tự tạo một bản ghi hỏng trong dữ liệu test, hoặc bỏ điều kiện lọc để thấy nó bắt được gì). Đây là cùng ý tưởng với kiểm tra một test có thể fail.

**Tình huống minh họa.** Tester viết `NOT IN` để tìm khách chưa có đơn, nhận về 0 dòng và báo "dữ liệu sạch" trong ba sprint. Thực tế có khách chưa có đơn; một đơn khách vãng lai mang `customer_id` NULL đã làm `NOT IN` luôn trả rỗng (xem Ví dụ 6).

### 2. Chọn loại JOIN theo câu hỏi, không theo thói quen

Câu hỏi "đơn này thuộc khách nào" dùng INNER JOIN. Câu hỏi "có gì bị thiếu không" luôn cần LEFT JOIN hoặc `NOT EXISTS`. INNER JOIN che mất đúng những dòng tester cần thấy: trong Ví dụ 2, đơn có khách không tồn tại biến mất khỏi kết quả mà không có cảnh báo nào.

### 3. Đối chiếu số dòng trước khi đọc nội dung

Sau mỗi JOIN, so số dòng với số dòng mong đợi. Ít hơn: JOIN đang lọc mất dữ liệu. Nhiều hơn: quan hệ một-nhiều đang nhân bản dòng (sẽ làm sai `SUM`, xem [Bài 02](02-doi-soat-va-kiem-du-lieu.md)). Một dòng `COUNT(*)` tốn vài giây nhưng chặn được kết luận sai.

### 4. Truy vấn kiểm nên lưu lại như testware

Truy vấn dùng nhiều lần (kiểm mồ côi, kiểm trùng, đối soát tổng tiền) nên được lưu trong repo test, có mô tả, có kết quả mong đợi, và được review như code test. Khi schema đổi, các truy vấn này cũng cần cập nhật. Đánh đổi: thêm việc bảo trì, nhưng tránh mỗi người tự viết một phiên bản với một kiểu bẫy riêng.

## Ví dụ

### Ví dụ 1: SELECT có điều kiện và ORDER BY

Đơn đã thanh toán trong khoảng 1 đến 5 tháng 12:

```sql
SELECT order_id, customer_id, total_amount, order_date
FROM orders
WHERE status = 'PAID'
  AND order_date BETWEEN '2026-12-01' AND '2026-12-05'
ORDER BY order_date, order_id;
```

| order_id | customer_id | total_amount | order_date |
|---|---|---|---|
| 101 | 1 | 350000 | 2026-12-01 |
| 103 | 2 | 500000 | 2026-12-02 |
| 102 | 1 | 120000 | 2026-12-03 |
| 105 | 3 | 80000 | 2026-12-05 |
| 106 | 99 | 150000 | 2026-12-05 |

`BETWEEN` bao gồm cả hai đầu. Ở đây cột là `DATE` nên an toàn. Nếu cột là `TIMESTAMP`, `BETWEEN '2026-12-01' AND '2026-12-05'` sẽ bỏ sót mọi bản ghi sau 00:00 ngày 5; cách an toàn là `>= '2026-12-01' AND < '2026-12-06'`. Đây là lỗi biên kinh điển, cùng loại với phân tích giá trị biên ở [test-design-techniques Bài 02](../test-design-techniques/02-phan-vung-va-gia-tri-bien-nang-cao.md).

Khách 99 trông lạ. Ví dụ tiếp theo cho thấy vì sao.

### Ví dụ 2: INNER JOIN làm mất dòng

```sql
SELECT o.order_id, c.full_name, o.status, o.total_amount
FROM orders o
INNER JOIN customers c ON c.customer_id = o.customer_id
ORDER BY o.order_id;
```

| order_id | full_name | status | total_amount |
|---|---|---|---|
| 101 | An Nguyen | PAID | 350000 |
| 102 | An Nguyen | PAID | 120000 |
| 103 | Binh Tran | PAID | 500000 |
| 104 | Chi Le | CANCELLED | 200000 |
| 105 | Chi Le | PAID | 80000 |
| 107 | Hoa Vo | PENDING | 90000 |
| 108 | Binh Tran | PAID | 60000 |
| 109 | Binh Tran | PENDING | 40000 |

Đối chiếu số dòng:

```sql
SELECT
  (SELECT COUNT(*) FROM orders) AS tong_don,
  (SELECT COUNT(*) FROM orders o
     INNER JOIN customers c ON c.customer_id = o.customer_id) AS don_sau_inner_join;
```

| tong_don | don_sau_inner_join |
|---|---|
| 10 | 8 |

Hai đơn biến mất: 106 (khách 99 không tồn tại, bản ghi mồ côi) và 110 (`customer_id` NULL; NULL không bằng bất cứ giá trị nào nên không khớp). Báo cáo doanh thu theo khách dựng trên INNER JOIN sẽ thiếu đơn 106 mà không ai biết.

### Ví dụ 3: LEFT JOIN tìm bản ghi thiếu

**Khách chưa có đơn nào** (mẫu "LEFT JOIN ... WHERE phía phải IS NULL", còn gọi là anti-join):

```sql
SELECT c.customer_id, c.full_name, c.email
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

| customer_id | full_name | email |
|---|---|---|
| 4 | Dung Pham | dung@example.com |

**Đơn PAID nhưng không có giao dịch thanh toán SUCCESS**, một kiểm tra quan trọng sau test luồng thanh toán:

```sql
SELECT o.order_id, o.customer_id, o.total_amount
FROM orders o
LEFT JOIN payments p ON p.order_id = o.order_id AND p.status = 'SUCCESS'
WHERE o.status = 'PAID'
  AND p.payment_id IS NULL;
```

| order_id | customer_id | total_amount |
|---|---|---|
| 105 | 3 | 80000 |

Điều kiện `p.status = 'SUCCESS'` nằm trong `ON`: một đơn PAID chỉ có giao dịch FAILED hoặc REFUNDED vẫn là đơn chưa được thanh toán thành công, nên phải lọt vào kết quả. Nếu chỉ nối theo `order_id`, đơn đó có một dòng `payments` và bị bỏ qua. Trên dữ liệu mẫu, kết quả vẫn là đơn 105 (đã chạy thật bằng SQLite 3.49.1). Vì sao điều kiện này phải ở `ON` chứ không ở `WHERE`: xem Ví dụ 4.

Đơn 105 đã chuyển PAID mà không có tiền vào: đây là bug nghiêm trọng (hàng có thể đã giao mà chưa thu tiền). Kiểm `IS NULL` trên cột khóa chính của bảng phải (`p.payment_id`), vì cột này không bao giờ NULL ở dòng khớp thật.

### Ví dụ 4: Điều kiện đặt ở ON hay ở WHERE

Muốn liệt kê ba đơn 101, 104, 105 kèm giao dịch SUCCESS nếu có. Cách viết sai, đặt điều kiện bảng phải ở `WHERE`:

```sql
SELECT o.order_id, o.status, p.payment_id, p.status AS pay_status
FROM orders o
LEFT JOIN payments p ON p.order_id = o.order_id
WHERE p.status = 'SUCCESS'
  AND o.order_id IN (101, 104, 105)
ORDER BY o.order_id;
```

| order_id | status | payment_id | pay_status |
|---|---|---|---|
| 101 | PAID | 1 | SUCCESS |

Cách viết đúng, đặt điều kiện vào `ON`:

```sql
SELECT o.order_id, o.status, p.payment_id, p.status AS pay_status
FROM orders o
LEFT JOIN payments p ON p.order_id = o.order_id AND p.status = 'SUCCESS'
WHERE o.order_id IN (101, 104, 105)
ORDER BY o.order_id;
```

| order_id | status | payment_id | pay_status |
|---|---|---|---|
| 101 | PAID | 1 | SUCCESS |
| 104 | CANCELLED | NULL | NULL |
| 105 | PAID | NULL | NULL |

`WHERE` chạy sau JOIN (bảng thứ tự logic ở trên). Dòng không khớp có `p.status` là NULL, `NULL = 'SUCCESS'` không đúng, nên `WHERE` loại nó: LEFT JOIN bị biến thành INNER JOIN. Quy tắc: điều kiện trên bảng bên phải của LEFT JOIN đặt ở `ON`; chỉ đặt ở `WHERE` khi cố ý kiểm `IS NULL`.

### Ví dụ 5: GROUP BY và HAVING

Số đơn và tổng tiền đã thanh toán theo khách:

```sql
SELECT o.customer_id,
       COUNT(*)            AS so_don,
       SUM(o.total_amount) AS tong_tien
FROM orders o
WHERE o.status = 'PAID'
GROUP BY o.customer_id
ORDER BY o.customer_id;
```

| customer_id | so_don | tong_tien |
|---|---|---|
| 1 | 2 | 470000 |
| 2 | 1 | 500000 |
| 3 | 1 | 80000 |
| 5 | 1 | 60000 |
| 99 | 1 | 150000 |

Chỉ giữ khách có từ 2 đơn trở lên. `WHERE` lọc dòng trước khi gom; `HAVING` lọc nhóm sau khi gom:

```sql
SELECT o.customer_id,
       COUNT(*)            AS so_don,
       SUM(o.total_amount) AS tong_tien
FROM orders o
WHERE o.status = 'PAID'
GROUP BY o.customer_id
HAVING COUNT(*) >= 2;
```

| customer_id | so_don | tong_tien |
|---|---|---|
| 1 | 2 | 470000 |

Ba cách đếm trên cùng bảng `orders`:

```sql
SELECT COUNT(*) AS count_sao,
       COUNT(customer_id) AS count_cot,
       COUNT(DISTINCT customer_id) AS count_distinct
FROM orders;
```

| count_sao | count_cot | count_distinct |
|---|---|---|
| 10 | 9 | 6 |

`COUNT(*)` khác `COUNT(customer_id)` một đơn: đơn có `customer_id` NULL. Nếu dashboard đếm "số đơn" bằng `COUNT(customer_id)`, số liệu sẽ lệch với số đơn thật.

Phương ngữ: SQL chuẩn yêu cầu mọi cột không gộp trong `SELECT` phải nằm trong `GROUP BY`. PostgreSQL và MySQL 8.0 (mặc định bật `ONLY_FULL_GROUP_BY`) báo lỗi nếu vi phạm, trừ khi cột đó phụ thuộc hàm vào cột đã nhóm (ví dụ nhóm theo khóa chính); SQLite thì chấp nhận và trả một giá trị bất kỳ trong nhóm. Truy vấn chạy được trên SQLite chưa chắc chạy được trên hệ thống thật.

### Ví dụ 6: Subquery, và bẫy NOT IN với NULL

**Subquery vô hướng**: đơn PAID có giá trị cao hơn trung bình các đơn PAID:

```sql
SELECT order_id, customer_id, total_amount
FROM orders
WHERE status = 'PAID'
  AND total_amount > (SELECT AVG(total_amount) FROM orders WHERE status = 'PAID')
ORDER BY order_id;
```

| order_id | customer_id | total_amount |
|---|---|---|
| 101 | 1 | 350000 |
| 103 | 2 | 500000 |

**Bẫy NOT IN.** Tìm khách chưa có đơn bằng `NOT IN`:

```sql
SELECT customer_id, full_name
FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM orders);
```

| customer_id | full_name |
|---|---|

Kết quả: 0 dòng, trong khi Ví dụ 3 đã chỉ ra khách 4 chưa có đơn. Lý do: subquery trả về cả NULL (đơn 110). Tài liệu PostgreSQL nêu rõ: nếu không có giá trị bằng và có ít nhất một giá trị NULL ở vế phải, kết quả `NOT IN` là NULL chứ không phải true, nên dòng bị loại. Hành vi này là của SQL chuẩn, giống nhau trên cả ba hệ quản trị.

Cách đúng, dùng `NOT EXISTS`:

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE NOT EXISTS (
  SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
);
```

| customer_id | full_name |
|---|---|
| 4 | Dung Pham |

**Bảng dẫn xuất**: khách có nhiều đơn PAID nhất (gộp hai bước trong một câu):

```sql
SELECT t.customer_id, t.so_don
FROM (
  SELECT customer_id, COUNT(*) AS so_don
  FROM orders
  WHERE status = 'PAID'
  GROUP BY customer_id
) t
WHERE t.so_don = (SELECT MAX(so_don) FROM (
  SELECT COUNT(*) AS so_don FROM orders WHERE status = 'PAID' GROUP BY customer_id
) x);
```

| customer_id | so_don |
|---|---|
| 1 | 2 |

Câu này viết gọn hơn bằng window function (`RANK()`), trình bày ở [Bài 02](02-doi-soat-va-kiem-du-lieu.md).

### Tổng hợp các lỗi dữ liệu đã tìm thấy

| Truy vấn | Phát hiện | Mức nghiêm trọng (nhận định) |
|---|---|---|
| Ví dụ 2 | Đơn 106 trỏ tới khách 99 không tồn tại | Cao: báo cáo theo khách thiếu doanh thu |
| Ví dụ 2, 5 | Đơn 110 có `customer_id` NULL | Trung bình: cần biết luồng nào tạo ra |
| Ví dụ 3 | Đơn 105 PAID không có thanh toán | Rất cao: giao hàng chưa thu tiền |
| Ví dụ 3 | Khách 4 chưa có đơn | Không phải lỗi; dữ liệu hợp lệ dùng để kiểm truy vấn |

## Lỗi hay gặp

- Đặt điều kiện bảng phải của LEFT JOIN vào `WHERE`, vô tình biến thành INNER JOIN (Ví dụ 4).
- Dùng `NOT IN` với subquery có thể chứa NULL, nhận kết quả rỗng và kết luận "không có lỗi" (Ví dụ 6).
- Dùng INNER JOIN để đếm hoặc tính tổng, mất dòng mồ côi mà không biết (Ví dụ 2).
- Viết `= NULL` thay vì `IS NULL`. `= NULL` không bao giờ đúng.
- Lọc `TIMESTAMP` bằng `BETWEEN` với ngày, bỏ sót dữ liệu ngày cuối (Ví dụ 1).
- Dựa vào thứ tự dòng khi không có `ORDER BY`, so sánh kết quả hai lần chạy rồi báo lệch.
- Tin một kết quả rỗng mà chưa thử truy vấn trên dữ liệu biết chắc có lỗi.
- Viết truy vấn trên SQLite hoặc công cụ dễ dãi rồi mang sang PostgreSQL, MySQL thì lỗi `GROUP BY`.

## Câu hỏi tự kiểm

1. Bạn kiểm tính năng "xuất danh sách khách hàng chưa từng mua hàng" và viết `NOT IN` để lấy kết quả mong đợi. Truy vấn trả 0 dòng, file xuất của hệ thống có 12 dòng. Bạn sẽ làm gì trước khi báo bug?

<details><summary>Đáp án gợi ý</summary>

Nghi ngờ truy vấn của mình trước. Ba bước:
- Kiểm subquery có trả NULL không: `SELECT COUNT(*) FROM orders WHERE customer_id IS NULL`. Nếu có, `NOT IN` luôn trả rỗng (Ví dụ 6).
- Viết lại bằng `NOT EXISTS` hoặc LEFT JOIN ... IS NULL, so với 12 dòng của hệ thống.
- Nếu hai bên khớp, không có bug tính năng. Nhưng đơn có `customer_id` NULL là một phát hiện riêng cần hỏi: luồng nào tạo ra, có hợp lệ không.

Đánh đổi: mất thêm 10 phút kiểm truy vấn, đổi lại tránh một bug report sai làm giảm uy tín của đội test với developer.

</details>

2. Báo cáo doanh thu theo khách trên màn hình quản trị cho tổng 1.110.000, còn tổng doanh thu các đơn PAID là 1.260.000. Developer nói "báo cáo theo khách thì chỉ tính khách hợp lệ, lệch là bình thường". Phân tích nguyên nhân có thể và bạn phản hồi thế nào?

<details><summary>Đáp án gợi ý</summary>

Chênh 150.000 đúng bằng đơn 106 của khách 99 không tồn tại. Báo cáo nhiều khả năng dùng INNER JOIN với `customers` (Ví dụ 2), nên đơn mồ côi bị loại.

Phản hồi: lệch có thể chấp nhận về mặt hiển thị, nhưng có hai vấn đề cần tách ra:
- Dữ liệu: tại sao có đơn trỏ tới khách không tồn tại. Đây là bug toàn vẹn dữ liệu, cần tìm luồng sinh ra.
- Báo cáo: nếu tổng doanh thu theo khách không cộng lại bằng tổng doanh thu, kế toán sẽ hỏi. Cần quyết định của PO: thêm dòng "khách không xác định" hay chú thích rõ phần loại trừ.

Không chấp nhận "lệch là bình thường" khi chưa giải thích được từng đồng chênh lệch.

</details>

3. Bạn cần liệt kê mọi đơn của tháng 12 kèm thông tin hoàn tiền nếu có. Đồng nghiệp viết `LEFT JOIN payments p ON p.order_id = o.order_id WHERE p.status = 'REFUNDED'`. Kết quả chỉ có 1 dòng. Bạn giải thích và sửa thế nào?

<details><summary>Đáp án gợi ý</summary>

`WHERE p.status = 'REFUNDED'` chạy sau JOIN, loại mọi dòng có `p.status` NULL (đơn không có thanh toán) và mọi dòng thanh toán khác REFUNDED. LEFT JOIN thành INNER JOIN có thêm bộ lọc. Sửa: chuyển điều kiện vào `ON`: `LEFT JOIN payments p ON p.order_id = o.order_id AND p.status = 'REFUNDED'` (Ví dụ 4).

Lưu ý thêm: một đơn có thể có nhiều dòng thanh toán, nên LEFT JOIN có thể trả nhiều dòng cho một đơn. Nếu cần một dòng mỗi đơn, gộp `payments` trước trong bảng dẫn xuất.

</details>

4. Sau khi chạy bộ test thanh toán tự động, bạn muốn thêm một bước kiểm dữ liệu cuối mỗi lần chạy. Bạn chọn những truy vấn nào, và làm sao biết chính các truy vấn đó có tác dụng?

<details><summary>Đáp án gợi ý</summary>

Chọn theo rủi ro của luồng thanh toán:
- Đơn PAID không có thanh toán SUCCESS (Ví dụ 3).
- Thanh toán không có đơn tương ứng (mồ côi).
- Đơn có nhiều hơn một thanh toán SUCCESS (trừ tiền hai lần, xem [Bài 02](02-doi-soat-va-kiem-du-lieu.md)).

Để biết truy vấn có tác dụng: tạo dữ liệu hỏng có chủ đích trong môi trường test (một đơn PAID không có payment) và xác nhận truy vấn bắt được. Đây là cùng nguyên tắc "test phải có khả năng fail".

Đánh đổi: mỗi truy vấn thêm thời gian chạy và cần bảo trì khi schema đổi. Chỉ giữ truy vấn gắn với rủi ro thật; đừng biến bước kiểm thành danh sách 50 câu không ai đọc kết quả.

</details>

5. Truy vấn đếm khách theo thành phố của bạn chạy tốt trên SQLite cục bộ nhưng báo lỗi trên PostgreSQL staging: "column must appear in the GROUP BY clause or be used in an aggregate function". Bạn xử lý thế nào và rút ra bài học gì?

<details><summary>Đáp án gợi ý</summary>

SQLite cho phép cột không gộp nằm ngoài `GROUP BY` và trả một giá trị bất kỳ trong nhóm; PostgreSQL theo chuẩn nên từ chối (Ví dụ 5). Sửa: thêm cột vào `GROUP BY`, hoặc bọc bằng hàm gộp nếu thật sự chỉ cần một giá trị đại diện.

Bài học: kết quả trên SQLite khi đó có thể đã sai lặng lẽ (giá trị bất kỳ). Truy vấn kiểm nên được chạy thử trên cùng loại hệ quản trị với hệ thống thật trước khi lưu thành testware.

</details>

6. Bảng `orders` có 2 triệu dòng trên môi trường staging dùng chung. Bạn cần tìm đơn PAID không có thanh toán. Bạn viết và chạy truy vấn thế nào để không ảnh hưởng đến các đội khác?

<details><summary>Đáp án gợi ý</summary>

- Thu hẹp phạm vi: lọc theo khoảng ngày của đợt test (`order_date >= ...`) thay vì quét toàn bảng.
- Thử trước với `LIMIT` (hoặc `FETCH FIRST 100 ROWS ONLY`) để xem truy vấn đúng ý chưa.
- Kiểm có index trên `payments.order_id` không; nếu không, LEFT JOIN trên bảng lớn có thể rất chậm. Có thể xem kế hoạch thực thi bằng `EXPLAIN`.
- Đặt giới hạn thời gian chạy (PostgreSQL: `statement_timeout`) và chạy trong giao dịch chỉ đọc.
- Tránh giờ cao điểm của đội khác nếu môi trường yếu.

Chi tiết về truy vấn an toàn ở [Bài 02](02-doi-soat-va-kiem-du-lieu.md). Đánh đổi: thu hẹp phạm vi nhanh hơn và an toàn hơn, nhưng có thể bỏ sót lỗi ngoài khoảng ngày; ghi rõ phạm vi đã kiểm trong báo cáo.

</details>

7. (Ôn khái niệm) Giải thích vì sao `COUNT(*)` và `COUNT(customer_id)` trên bảng `orders` cho kết quả khác nhau, và khi nào bạn dùng `COUNT(DISTINCT ...)`.

<details><summary>Đáp án gợi ý</summary>

`COUNT(*)` đếm mọi dòng; `COUNT(customer_id)` bỏ qua dòng có `customer_id` NULL. Trong dữ liệu mẫu: 10 so với 9 (Ví dụ 5). `COUNT(DISTINCT customer_id)` đếm số khách khác nhau có đơn (6). So `COUNT(cot)` với `COUNT(DISTINCT cot)` là cách nhanh để phát hiện giá trị trùng ở cột lẽ ra phải duy nhất.

</details>

## Nguồn

- Truy vấn và kết quả: chạy thật trên SQLite 3.49.1 với [`schema-mau.sql`](schema-mau.sql) (dữ liệu tự dựng)
- PostgreSQL, *Subquery Expressions* (hành vi `NOT IN` với NULL): https://www.postgresql.org/docs/current/functions-subquery.html
- SQLite, *Release 3.39.0* (thêm `RIGHT` và `FULL OUTER JOIN`): https://www.sqlite.org/releaselog/3_39_0.html
- MySQL 8.0 Reference Manual, *JOIN Clause*: https://dev.mysql.com/doc/refman/8.0/en/join.html
- MySQL 8.0 Reference Manual, *MySQL Handling of GROUP BY* (`ONLY_FULL_GROUP_BY`): https://dev.mysql.com/doc/refman/8.0/en/group-by-handling.html
- Đồ án thực hành kiểm thử cơ sở dữ liệu bằng SQL: https://github.com/MyHanhYuuki/qa-database-sql-by-template
