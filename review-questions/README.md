# Ôn tập

Bộ câu hỏi tự kiểm theo chủ đề, dùng để kiểm tra mình đã thật sự vận dụng được các bài học hay chưa. Câu hỏi là mới, không lặp lại câu hỏi cuối mỗi bài, và phần lớn là tình huống cần ra quyết định.

- **Mỗi bộ gồm**: 15–18 câu chia theo nhóm chủ đề; mỗi câu ghi độ khó (Trung bình hoặc Nâng cao), liên kết tới bài học dạy điểm đó và có đáp án gợi ý nằm trong phần thu gọn
- **Đối tượng**: người đã đọc các bài học liên quan và muốn tự đánh giá ở mức senior
- **Chuẩn nguồn**: khái niệm và công thức ISTQB theo syllabus CTFL v4.0.1, dẫn theo số mục; hành vi công cụ theo tài liệu chính thức; cách làm, ngưỡng và số liệu thực tế là nhận định; tình huống là tình huống minh họa, tự dựng
- **Trạng thái**: 4 bộ; bộ 04 dành cho nền tảng và chuyên đề (SQL, API và các chủ đề khác), chưa viết
- **Cập nhật**: 2026-12-25

## Cách dùng

1. **Tự làm trước.** Đọc câu hỏi, viết câu trả lời ra giấy hoặc file nháp: con số, bảng, hoặc vài gạch đầu dòng quyết định và lý do. Không mở đáp án trước khi viết xong. Với câu đếm, ghi cả phép tính.
2. **Mở đáp án gợi ý và so sánh.** Bấm vào "Đáp án gợi ý" ở cuối câu. Đáp án là một lời giải hợp lý, không phải lời giải duy nhất. Với câu tình huống, so lập luận và các đánh đổi bạn đã cân nhắc, không so từng chữ.
3. **Đọc lại bài liên quan ở chỗ mình sai hoặc thiếu.** Mỗi câu có dòng "Bài liên quan" trỏ tới bài dạy điểm đó; nhiều đáp án còn chỉ tới mục cụ thể trong bài.
4. **Đánh dấu và làm lại.** Ghi lại các câu sai, làm lại sau một đến hai tuần mà không xem đáp án.

Gợi ý thứ tự: làm 01, 02, 03 theo chủ đề bạn đang học; làm 05 sau cùng, vì mỗi tình huống ở đó cần kết hợp nhiều chủ đề.

## Danh sách bộ câu hỏi

| Bộ | Chủ đề | Cấp độ |
|---|---|---|
| [01](01-ky-thuat-thiet-ke-test.md) | Kỹ thuật thiết kế test: băm case từ đặc tả ngắn, chọn kỹ thuật, đếm số test case tối thiểu (EP, BVA, decision table, state transition, pairwise, statement và branch), tìm lỗ hổng trong bộ test case cho sẵn (18 câu) | Nâng cao |
| [02](02-quan-ly-va-lanh-dao.md) | Quản lý kiểm thử và dẫn dắt: ước lượng, phân việc, báo cáo, rủi ro, phân tích nguyên nhân gốc, làm việc với các bên liên quan (18 câu) | Nâng cao |
| [03](03-automation-va-ci-cd.md) | Automation và CI/CD: chiến lược, thiết kế framework, test flaky, pipeline, quality gate (18 câu) | Nâng cao |
| 04 | Nền tảng và chuyên đề: SQL, API và các chủ đề khác (chưa viết) | |
| [05](05-tinh-huong-tong-hop.md) | Tình huống tổng hợp: dự án trễ, release dưới áp lực, bug nghiêm trọng trên production, đội mới, khách hàng khiếu nại (15 câu) | Nâng cao |

## Bài học được dùng

Các bộ câu hỏi dựa trên bài trong [`test-design-techniques/`](../test-design-techniques/README.md), [`test-design-katas/`](../test-design-katas/README.md), [`test-management/`](../test-management/README.md), [`quality-leadership/`](../quality-leadership/README.md), [`test-automation/`](../test-automation/README.md), [`test-data-and-ci-cd/`](../test-data-and-ci-cd/README.md), [`qa-fundamentals/`](../qa-fundamentals/README.md), [`agile-testing/`](../agile-testing/README.md), [`non-functional-testing/`](../non-functional-testing/README.md), [`api-testing/`](../api-testing/README.md) và [`sql-for-testers/`](../sql-for-testers/README.md).

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Playwright, tài liệu chính thức: https://playwright.dev/docs/intro
