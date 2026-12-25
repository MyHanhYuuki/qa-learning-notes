# Test automation basics

Bài học về quyết định và thực hành test automation: tự động hóa gì và khi nào, phân bổ test theo test pyramid và testing quadrants, viết test UI bền (locator, Page Object), xử lý test flaky và chạy automation trong CI; thiết kế framework, tự động hóa test API, vận hành bộ automation lớn (song song, sharding, chọn test theo thay đổi, quarantine, đo hiệu quả).

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với tình huống minh họa, ví dụ thực tế trong bối cảnh thương mại điện tử hoặc ngân hàng giả định, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Đối tượng**: người đã viết được test tự động cơ bản; định nghĩa cơ bản chỉ nhắc một dòng
- **Chuẩn nguồn**: khái niệm ISTQB theo syllabus CTFL v4.0.1, dẫn theo số mục; sự kiện về công cụ theo tài liệu chính thức của Playwright, pytest, pytest-xdist, jsonschema, Requests; phần thực hành còn lại được ghi rõ là nhận định
- **Liên quan**: [`agile-testing/`](../agile-testing/README.md); tổng quan flaky test, Page Object, CI/CD quality gate ở [`modern-testing-practices/`](../modern-testing-practices/README.md); thiết kế test API ở [`api-testing/`](../api-testing/README.md); metric chất lượng cấp sản phẩm ở [`quality-leadership/`](../quality-leadership/README.md)
- **Trạng thái**: 6 bài
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-khi-nao-tu-dong-hoa.md) | Lợi ích và rủi ro của test automation và công cụ; tự động hóa gì trước; ROI | Trung bình đến nâng cao |
| [Bài 02](02-kim-tu-thap-va-goc-phan-tu.md) | Test pyramid, testing quadrants; đặt chiến lược automation cho đội | Trung bình đến nâng cao |
| [Bài 03](03-locator-page-object-va-test-flaky.md) | Locator ổn định, Page Object, test flaky, automation trong CI | Trung bình đến nâng cao |
| [Bài 04](04-thiet-ke-framework.md) | Thiết kế framework: các lớp, fixture, nhiều môi trường, báo cáo, quy ước review code test | Nâng cao |
| [Bài 05](05-automation-api.md) | Tự động hóa test API: client, kiểm schema, dữ liệu và chuỗi gọi, dựng trạng thái cho test UI qua API | Nâng cao |
| [Bài 06](06-van-hanh-bo-automation.md) | Vận hành bộ automation: song song và sharding, chọn test theo thay đổi, quarantine, đo hiệu quả, cứu bộ test cũ | Nâng cao |

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Playwright, tài liệu chính thức: https://playwright.dev/docs/intro
- pytest, tài liệu chính thức: https://docs.pytest.org/en/stable/
