# Kiểm thử phi chức năng

Bài học về kiểm thử các đặc tính chất lượng phi chức năng ở mức tester áp dụng được trong dự án: hiệu năng (loại test, chỉ số, yêu cầu đo được, workload model) và bảo mật (OWASP Top 10, OWASP API Security Top 10, IDOR, input, session, vị trí của SAST và DAST).

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với tình huống minh họa, ví dụ có bảng hoặc mẫu dùng được, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Đối tượng**: người đã nắm các loại kiểm thử ở [qa-fundamentals Bài 03](../qa-fundamentals/03-cap-do-va-loai-kiem-thu.md) và kiểm thử API ở [`api-testing/`](../api-testing/README.md)
- **Chuẩn nguồn**: khái niệm ISTQB theo syllabus CTFL v4.0.1, dẫn theo số mục; OWASP theo trang chính thức trên owasp.org (Top 10:2025, API Security Top 10:2023, Cheat Sheet Series); loại test hiệu năng và cú pháp theo tài liệu Grafana k6; thực hành còn lại được ghi rõ là nhận định
- **Phạm vi**: chỉ áp dụng trên hệ thống và môi trường được phép kiểm thử; không tải-test hay quét hệ thống không thuộc phạm vi
- **Thực hành thêm**: [qa-performance-k6-by-template](https://github.com/MyHanhYuuki/qa-performance-k6-by-template), [qa-security-zap-playwright-by-template](https://github.com/MyHanhYuuki/qa-security-zap-playwright-by-template)
- **Trạng thái**: 2 bài. Số bài giữ theo lộ trình đầy đủ, nên danh sách đi từ Bài 01 sang Bài 03: Bài 02 (đọc kết quả hiệu năng và tìm điểm nghẽn), Bài 04 (accessibility) và Bài 05 (tương thích và đa ngôn ngữ) là bài dự kiến, chưa viết
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-hieu-nang-cho-tester.md) | Kiểm thử hiệu năng: smoke, load, stress, spike, soak, breakpoint; latency theo percentile, throughput, error rate; workload model, mô hình đóng và mở; viết yêu cầu hiệu năng đo được | Nâng cao |
| [Bài 03](03-bao-mat-cho-tester.md) | Bảo mật trong công việc của tester: OWASP Top 10:2025 và API Security Top 10:2023 ở mức áp dụng; IDOR, input, session; lồng kiểm bảo mật vào test chức năng; SAST, DAST, pentest | Nâng cao |

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- OWASP Top 10:2025: https://owasp.org/Top10/2025/
- OWASP API Security Top 10:2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- Grafana k6 documentation: https://grafana.com/docs/k6/latest/
