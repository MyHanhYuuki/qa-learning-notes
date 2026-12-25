# Kỹ thuật thiết kế test

Bài học chuyên sâu về kỹ thuật thiết kế test và cách chuyển yêu cầu thành test case: từ đọc test basis, rút test condition, chọn kỹ thuật, đến ưu tiên và thu gọn bộ test theo rủi ro.

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với tình huống minh họa, ví dụ có bảng đầy đủ, lỗi hay gặp, câu hỏi tự kiểm dạng tình huống có đáp án gợi ý, nguồn
- **Chuẩn thuật ngữ**: định nghĩa, tiêu chí coverage và chiến lược ưu tiên theo syllabus ISTQB CTFL v4.0.1, dẫn theo số mục; kỹ thuật ngoài syllabus (1-switch, pairwise, classification tree, heuristic) được ghi rõ là nhận định hoặc dẫn nguồn đã kiểm
- **Cách học**: đọc Bài 01 trước, vì các bài sau dùng lại khung "test basis, test condition, kỹ thuật, test case"; làm câu hỏi tự kiểm trước khi mở đáp án
- **Liên quan**: khái niệm nền (test process, test level, rủi ro cơ bản) ở [`qa-fundamentals/`](../qa-fundamentals/README.md); bài luyện có lời giải cho từng kỹ thuật ở [`test-design-katas/`](../test-design-katas/README.md)
- **Trạng thái**: 10 bài
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-tu-yeu-cau-den-test-case.md) | Từ yêu cầu đến test case: phân tích test basis, viewpoint, test condition, chọn kỹ thuật, độ chi tiết, traceability | Trung bình |
| [Bài 02](02-phan-vung-va-gia-tri-bien-nang-cao.md) | Phân vùng tương đương và giá trị biên nâng cao: nhiều input, trường phụ thuộc, ngày giờ, tiền tệ, chuỗi, 2-value và 3-value | Nâng cao |
| [Bài 03](03-bang-quyet-dinh-va-cay-phan-loai.md) | Bảng quyết định (gộp cột, rule coverage), cause-effect thinking, classification tree | Nâng cao |
| [Bài 04](04-chuyen-trang-thai-va-luong-nghiep-vu.md) | Chuyển trạng thái (0-switch, 1-switch, transition không hợp lệ), use case, scenario, luồng end-to-end | Nâng cao |
| [Bài 05](05-pairwise-va-to-hop.md) | Pairwise và kiểm thử tổ hợp: ràng buộc, seeding, khi nào pairwise không đủ | Nâng cao |
| [Bài 06](06-ky-thuat-dua-tren-kinh-nghiem.md) | Error guessing, fault attack, checklist, exploratory có charter, heuristic SFDIPOT và CRUD | Trung bình |
| [Bài 07](07-hop-trang-statement-branch.md) | Hộp trắng: statement và branch coverage, đọc coverage report, vì sao 100% chưa đủ | Trung bình |
| [Bài 08](08-chon-ky-thuat-va-uu-tien.md) | Chọn và kết hợp kỹ thuật theo rủi ro, ưu tiên test case, bộ tối thiểu và bộ đầy đủ | Nâng cao |
| [Bài 09](09-thiet-ke-test-du-lieu-va-dong-thoi.md) | Thiết kế test cho dữ liệu, tích hợp và đồng thời: import file, batch job, báo cáo, đồng bộ hệ thống, múi giờ, double submit, lost update, retry | Nâng cao |
| [Bài 10](10-chat-luong-bo-test-va-regression.md) | Chất lượng bộ test và bảo trì regression: tiêu chí test case tốt, review bộ test, dọn trùng, gắn rủi ro, chia tầng, giữ bộ regression gọn | Nâng cao |

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
