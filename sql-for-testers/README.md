# SQL for testers

Truy vấn SQL dùng để kiểm dữ liệu trong công việc kiểm thử: truy vấn có điều kiện, JOIN để tìm bản ghi thiếu, gộp nhóm, subquery, đối soát UI hoặc API với cơ sở dữ liệu, tìm bản ghi mồ côi và trùng lặp, đối soát tổng tiền, window function cơ bản và truy vấn an toàn trên môi trường dùng chung.

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với tình huống minh họa, ví dụ có truy vấn và bảng kết quả, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Bộ dữ liệu mẫu**: [`schema-mau.sql`](schema-mau.sql), bốn bảng `customers`, `orders`, `order_items`, `payments` với dữ liệu tự dựng, cố ý chứa lỗi để luyện truy vấn kiểm. Mọi truy vấn trong bài đã chạy thật trên SQLite; bảng kết quả là kết quả thật
- **Phương ngữ**: câu lệnh theo SQL chuẩn, chạy được trên SQLite 3.25+, PostgreSQL và MySQL 8.0; khác biệt (FULL OUTER JOIN, GROUP BY, collation, giao dịch chỉ đọc) được ghi chú trong bài
- **Thực hành thêm**: đồ án [qa-database-sql-by-template](https://github.com/MyHanhYuuki/qa-database-sql-by-template)
- **Liên quan**: dữ liệu test và che dữ liệu cá nhân ở [`test-data-and-ci-cd/`](../test-data-and-ci-cd/README.md)
- **Trạng thái**: 2 bài
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-truy-van-cho-kiem-thu.md) | Truy vấn SQL cho kiểm thử: SELECT, thứ tự thực thi logic, các loại JOIN, LEFT JOIN tìm bản ghi thiếu, điều kiện ở ON hay WHERE, GROUP BY, HAVING, các hàm đếm, subquery và bẫy NOT IN với NULL | Trung bình |
| [Bài 02](02-doi-soat-va-kiem-du-lieu.md) | Đối soát và kiểm dữ liệu: đối soát API với DB, bảng đầu với bảng chi tiết, bản ghi mồ côi, trùng lặp, đối soát tổng tiền và bẫy nhân bản dòng, window function (ROW_NUMBER, RANK, DENSE_RANK, tổng lũy kế, LAG), truy vấn an toàn | Nâng cao |

## Nguồn chung

- PostgreSQL Documentation: https://www.postgresql.org/docs/current/
- MySQL 8.0 Reference Manual: https://dev.mysql.com/doc/refman/8.0/en/
- SQLite Documentation: https://www.sqlite.org/docs.html
