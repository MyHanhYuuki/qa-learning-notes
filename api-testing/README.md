# API testing basics

Kiến thức và cách làm kiểm thử API REST ở mức thực chiến: ngữ nghĩa HTTP, status code và header, xác thực và phân quyền, thiết kế test từ hợp đồng, công cụ và các lỗi hay gặp.

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến (đánh đổi, ưu tiên khi thiếu thời gian, tín hiệu bộ test yếu, sự cố minh họa giả định), ví dụ thực tế, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Chuẩn dẫn nguồn**: sự kiện về chuẩn lấy từ nguồn gốc và dẫn theo số mục: RFC 9110 (HTTP), RFC 9111 (cache), RFC 6585 (429), RFC 7519 (JWT), RFC 6749 và RFC 6750 (OAuth 2.0), OpenAPI Specification 3.1.0, OWASP API Security Top 10 2023; ý kiến thực hành được ghi rõ là nhận định
- **Người đọc**: đã biết gửi request bằng Postman hoặc curl và nắm kỹ thuật thiết kế test cơ bản
- **Cách học**: đọc theo thứ tự bài; tự trả lời câu hỏi tình huống trước khi mở đáp án; ví dụ dùng host giả định `https://api.example.test`
- **Liên quan**: kỹ thuật thiết kế test ở [`test-design-katas/`](../test-design-katas/README.md); khái niệm nền ở [`qa-fundamentals/`](../qa-fundamentals/README.md)
- **Trạng thái**: đợt đầu: 5 bài
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-http-va-rest.md) | HTTP và REST: cấu trúc request/response, method safe và idempotent, query và body, retry | Trung bình |
| [Bài 02](02-status-code-va-header.md) | Status code và header: các code hằng ngày, Content-Type, Accept, Authorization, Cache-Control, ETag, assert đến mức nào | Trung bình |
| [Bài 03](03-xac-thuc-va-phan-quyen.md) | Xác thực và phân quyền: cookie, API key, JWT (decode khác verify), OAuth 2.0, BOLA và BFLA | Nâng cao |
| [Bài 04](04-thiet-ke-test-api.md) | Thiết kế test API: validation, boundary theo JSON Schema, contract với OpenAPI, idempotency, pagination, định dạng lỗi, dọn dữ liệu; ví dụ API orders | Nâng cao |
| [Bài 05](05-cong-cu-va-loi-hay-gap.md) | curl và Postman cho điều tra; các lỗi API hay gặp; hướng contract testing và fuzz API | Trung bình |

## Nguồn chung

- RFC 9110, *HTTP Semantics*: https://www.rfc-editor.org/rfc/rfc9110
- OpenAPI Specification 3.1.0: https://spec.openapis.org/oas/v3.1.0
- OWASP API Security Top 10 2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
