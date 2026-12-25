# QA Learning Notes

Ghi chép tự học kiểm thử phần mềm: tổng quan khái niệm, bài luyện thiết kế test, SQL, kiểm thử thăm dò và kiểm thử API.

- **Mục đích**: hệ thống hóa kiến thức kiểm thử đang dùng trong ngành và luyện tập theo từng chủ đề
- **Ngôn ngữ**: tiếng Việt, thuật ngữ chuyên ngành giữ tiếng Anh
- **Nguyên tắc**: sự kiện có ngày tháng, luật, phiên bản chuẩn đều dẫn nguồn; nhận định cá nhân được ghi rõ là nhận định
- **Trạng thái**: đang xây dựng; đã có nội dung ở `modern-testing-practices/`, `qa-fundamentals/` (8 bài), `test-design-katas/` (6 bài), `agile-testing/` (đợt đầu), `test-automation/` (6 bài), `api-testing/` (đợt đầu), `test-management/` (7 bài), `test-design-techniques/` (10 bài), `exploratory-testing/` (1 bài), `quality-leadership/` (2 bài), `sql-for-testers/` (2 bài), `non-functional-testing/` (2 bài), `test-data-and-ci-cd/` (2 bài) và `review-questions/` (4 bộ câu hỏi tự kiểm)
- **Trang học**: https://myhanhyuuki.github.io/qa-learning-notes/ (sẽ bật); bản web có lọc theo chủ đề, cấp độ, loại bài, tìm kiếm và đánh dấu bài đã đọc
- **Cách build trang**: `python scripts/build_site.py` (Python 3.12, chỉ thư viện chuẩn), rồi xem bằng `python -m http.server -d site`; kiểm tra nhanh bằng `python scripts/build_site.py --selftest`
- **Cập nhật**: 2026-12-25

## Thư mục

- [`qa-fundamentals/`](qa-fundamentals/README.md): bài học nền tảng theo syllabus ISTQB CTFL v4.0, gồm static testing, review, traceability và độ phủ (8 bài)
- [`modern-testing-practices/`](modern-testing-practices/README.md): danh mục tra cứu nhanh 56 khái niệm kiểm thử hiện đại (mức junior đến mid), kèm mức phổ biến, cấp độ kỳ vọng, cách luyện tập và link sang bài sâu khi có
- [`test-design-katas/`](test-design-katas/README.md): bài luyện kỹ thuật thiết kế test, gồm kata băm case trọn tính năng đăng ký có OTP và checkout có khuyến mãi (6 bài)
- [`test-design-techniques/`](test-design-techniques/README.md): bài học chuyên sâu về kỹ thuật thiết kế test và chuyển yêu cầu thành test case: EP và BVA nâng cao, bảng quyết định, chuyển trạng thái, pairwise, kỹ thuật dựa trên kinh nghiệm, hộp trắng, chọn kỹ thuật và ưu tiên theo rủi ro, test dữ liệu và đồng thời, chất lượng bộ test và regression (10 bài)
- [`agile-testing/`](agile-testing/README.md): kiểm thử trong Agile và DevOps, DoR, DoD, acceptance criteria, TDD, ATDD, BDD (đợt đầu: 3 bài)
- [`test-automation/`](test-automation/README.md): khi nào tự động hóa, test pyramid và testing quadrants, locator, Page Object, test flaky, CI, thiết kế framework, tự động hóa test API, vận hành bộ automation (song song, sharding, quarantine, đo hiệu quả) (6 bài)
- [`test-management/`](test-management/README.md): quản lý kiểm thử ở vai trò QA lead: ước lượng, kế hoạch và WBS, phân bổ task, theo dõi và metrics, rủi ro và escalation, làm việc với các bên liên quan, kiểm thử release và hotfix (7 bài)
- [`quality-leadership/`](quality-leadership/README.md): dẫn dắt chất lượng ở cấp sản phẩm: phân tích defect và nguyên nhân gốc, defect leakage, postmortem không đổ lỗi, chỉ số chất lượng và dashboard cho lãnh đạo (2 bài)
- [`sql-for-testers/`](sql-for-testers/README.md): SQL dùng cho kiểm thử dữ liệu: JOIN tìm bản ghi thiếu, GROUP BY, subquery, đối soát UI hoặc API với DB, bản ghi mồ côi và trùng lặp, tổng tiền, window function, truy vấn an toàn; kèm bộ dữ liệu mẫu chạy được (2 bài)
- [`non-functional-testing/`](non-functional-testing/README.md): kiểm thử phi chức năng ở mức tester áp dụng: hiệu năng (loại test, percentile, yêu cầu đo được, workload model) và bảo mật (OWASP Top 10, API Security Top 10, IDOR, input, session) (2 bài)
- [`test-data-and-ci-cd/`](test-data-and-ci-cd/README.md): quản lý dữ liệu test (cô lập, reset, che dữ liệu cá nhân, lấy mẫu production, seed) và CI/CD cho QA (stage, quality gate, đọc log pipeline, feature flag, canary) (2 bài)
- [`exploratory-testing/`](exploratory-testing/README.md): kiểm thử thăm dò theo session-based test management: charter, session sheet, debrief, metric phiên (1 bài)
- [`api-testing/`](api-testing/README.md): kiểm thử API REST ở mức thực chiến: HTTP, status code và header, xác thực và phân quyền, thiết kế test từ hợp đồng, công cụ và lỗi hay gặp (đợt đầu: 5 bài)
- [`review-questions/`](review-questions/README.md): bộ câu hỏi tự kiểm theo chủ đề, có đáp án gợi ý và liên kết tới bài học: thiết kế test, quản lý và dẫn dắt, automation và CI/CD, tình huống tổng hợp (4 bộ, 69 câu)
