# Môi trường, dữ liệu và CI/CD

Bài học về những điều kiện nền giúp kiểm thử chạy được và đáng tin: quản lý dữ liệu test (tạo, cô lập, reset, che dữ liệu cá nhân, lấy mẫu từ production, seed cho automation) và CI/CD dưới góc nhìn QA (stage, phân bổ test, quality gate, đọc log pipeline, feature flag, canary).

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với tình huống minh họa, ví dụ có bảng hoặc mẫu dùng được, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Đối tượng**: người đã nắm test pyramid và CI cơ bản ở [`test-automation/`](../test-automation/README.md), DevOps và kiểm thử ở [`agile-testing/`](../agile-testing/README.md)
- **Chuẩn nguồn**: khái niệm ISTQB theo syllabus CTFL v4.0.1, dẫn theo số mục; định nghĩa pháp lý về dữ liệu cá nhân theo văn bản GDPR; feature flag theo bài *Feature Toggles* trên martinfowler.com; canary theo Google SRE Workbook; thực hành còn lại được ghi rõ là nhận định
- **Liên quan**: truy vấn kiểm toàn vẹn dữ liệu ở [`sql-for-testers/`](../sql-for-testers/README.md); vận hành bộ automation trong pipeline ở [test-automation Bài 06](../test-automation/06-van-hanh-bo-automation.md)
- **Trạng thái**: 2 bài. Số bài giữ theo lộ trình đầy đủ, nên danh sách bắt đầu từ Bài 02: Bài 01 (quản lý môi trường test: sơ đồ môi trường, độ tương đương với production, môi trường dùng chung, phụ thuộc bên thứ ba) là bài dự kiến, chưa viết
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 02](02-quan-ly-du-lieu-test.md) | Quản lý dữ liệu test: nguồn dữ liệu, cô lập, reset, che dữ liệu cá nhân (pseudonymisation và anonymisation), lấy mẫu từ production, factory và seed cho automation | Nâng cao |
| [Bài 03](03-ci-cd-cho-qa.md) | CI/CD cho QA: stage của pipeline, test nào chạy ở đâu, quality gate, đọc và phân loại log pipeline, feature flag, canary | Nâng cao |

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
