-- Schema và dữ liệu mẫu cho các bài trong sql-for-testers/
-- Dữ liệu tự dựng, không lấy từ hệ thống thật. Số tiền tính bằng đồng (VND), lưu số nguyên.
-- Chạy được trên SQLite 3.25+, PostgreSQL 12+, MySQL 8.0+.
--
-- Bộ dữ liệu cố ý chứa lỗi để luyện truy vấn kiểm dữ liệu:
--   - orders.customer_id và payments.order_id, order_items.order_id KHÔNG khai báo FOREIGN KEY,
--     mô phỏng bảng nạp qua ETL hoặc hệ thống cũ; vì vậy có bản ghi mồ côi
--   - một khách hàng bị tạo hai lần (email khác hoa thường)
--   - một đơn có tổng tiền lệch tổng các dòng hàng, một đơn không có dòng hàng
--   - một đơn PAID không có giao dịch thanh toán, một đơn bị trừ tiền hai lần
--   - một đơn có customer_id NULL (lỗi luồng khách vãng lai)

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(255) NOT NULL,
    city        VARCHAR(50)
);

CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER,                -- cố ý không có FOREIGN KEY, cho phép NULL
    status       VARCHAR(20) NOT NULL,   -- PENDING, PAID, CANCELLED
    total_amount BIGINT NOT NULL,
    order_date   DATE NOT NULL
);

CREATE TABLE order_items (
    item_id      INTEGER PRIMARY KEY,
    order_id     INTEGER NOT NULL,       -- cố ý không có FOREIGN KEY
    product_name VARCHAR(100) NOT NULL,
    quantity     INTEGER NOT NULL,
    unit_price   BIGINT NOT NULL
);

CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY,
    order_id   INTEGER NOT NULL,         -- cố ý không có FOREIGN KEY
    amount     BIGINT NOT NULL,
    status     VARCHAR(20) NOT NULL,     -- SUCCESS, REFUNDED
    paid_date  DATE NOT NULL
);

INSERT INTO customers (customer_id, full_name, email, city) VALUES
    (1, 'An Nguyen',  'an@example.com',   'HCM'),
    (2, 'Binh Tran',  'binh@example.com', 'HN'),
    (3, 'Chi Le',     'chi@example.com',  'DN'),
    (4, 'Dung Pham',  'dung@example.com', 'HCM'),
    (5, 'Binh Tran',  'BINH@example.com', 'HN'),
    (6, 'Hoa Vo',     'hoa@example.com',  'HN');

INSERT INTO orders (order_id, customer_id, status, total_amount, order_date) VALUES
    (101, 1,    'PAID',      350000, '2026-12-01'),
    (102, 1,    'PAID',      120000, '2026-12-03'),
    (103, 2,    'PAID',      500000, '2026-12-02'),
    (104, 3,    'CANCELLED', 200000, '2026-12-04'),
    (105, 3,    'PAID',       80000, '2026-12-05'),
    (106, 99,   'PAID',      150000, '2026-12-05'),
    (107, 6,    'PENDING',    90000, '2026-12-06'),
    (108, 5,    'PAID',       60000, '2026-12-06'),
    (109, 2,    'PENDING',    40000, '2026-12-06'),
    (110, NULL, 'PENDING',    30000, '2026-12-06');

INSERT INTO order_items (item_id, order_id, product_name, quantity, unit_price) VALUES
    (1,  101, 'Ao thun', 2, 100000),
    (2,  101, 'Mu',      1, 150000),
    (3,  102, 'Tat',     4,  30000),
    (4,  103, 'Giay',    1, 450000),
    (5,  104, 'Tui',     1, 200000),
    (6,  105, 'But',     2,  40000),
    (7,  106, 'So',      3,  50000),
    (8,  107, 'Ao thun', 1,  90000),
    (9,  108, 'Tat',     2,  30000),
    (10, 999, 'Mu',      1, 150000),
    (11, 110, 'Tat',     1,  30000);

INSERT INTO payments (payment_id, order_id, amount, status, paid_date) VALUES
    (1, 101, 350000, 'SUCCESS',  '2026-12-01'),
    (2, 102, 120000, 'SUCCESS',  '2026-12-03'),
    (3, 103, 500000, 'SUCCESS',  '2026-12-02'),
    (4, 104, 200000, 'REFUNDED', '2026-12-04'),
    (5, 106, 150000, 'SUCCESS',  '2026-12-05'),
    (6, 108,  60000, 'SUCCESS',  '2026-12-06'),
    (7, 108,  60000, 'SUCCESS',  '2026-12-06');
