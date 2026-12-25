# Quản lý kiểm thử

Bài học về quản lý công việc kiểm thử ở vai trò trưởng nhóm hoặc QA lead: ước lượng, lập kế hoạch và WBS, phân bổ task, theo dõi và báo cáo, quản lý rủi ro, làm việc với các bên liên quan, kiểm thử release và hotfix.

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với đánh đổi và tình huống minh họa, ví dụ thực tế có bảng hoặc mẫu dùng được, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Đối tượng**: người đã nắm test plan, test strategy, entry và exit criteria, risk-based testing cơ bản ở [qa-fundamentals Bài 06](../qa-fundamentals/06-test-plan-strategy-tieu-chi.md); các bài ở đây không nhắc lại phần đó
- **Bối cảnh xuyên suốt**: các ví dụ dùng chung một release giả định, tính năng "Mua trước trả sau" của app thương mại điện tử "Chợ Nhanh", để số liệu nối được giữa các bài
- **Chuẩn thuật ngữ**: theo syllabus ISTQB CTFL v4.0.1, dẫn theo số mục (chủ yếu chương 5: 5.1 lập kế hoạch, 5.2 rủi ro, 5.3 theo dõi và báo cáo, 5.4 configuration management, 5.5 defect management); thực hành đội nhóm, WIP limit, cách phân bổ, thang điểm, ngưỡng và tình huống minh họa được ghi rõ là nhận định
- **Liên quan**: [`agile-testing/`](../agile-testing/README.md) cho DoR, DoD, acceptance criteria; [`test-automation/`](../test-automation/README.md) cho test flaky và CI
- **Trạng thái**: 7 bài
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-uoc-luong-test.md) | Ước lượng test: ratio, extrapolation, Wideband Delphi, three-point; theo số test case và theo WBS; buffer; ước lượng lại; trình bày giả định và rủi ro | Nâng cao |
| [Bài 02](02-lap-ke-hoach-va-wbs.md) | Lập kế hoạch test: WBS từ release, milestone, dependency, kế hoạch mẫu cho tính năng 2 sprint | Nâng cao |
| [Bài 03](03-phan-bo-va-quan-ly-task.md) | Phân bổ và quản lý task: chia và định cỡ task, phân bổ theo kỹ năng, rủi ro, phát triển; WIP limit; board; theo dõi hằng ngày; task bị chặn; cân bằng test mới, regression, xác minh bug | Trung bình |
| [Bài 04](04-theo-doi-bao-cao-va-metrics.md) | Theo dõi, báo cáo và metrics: monitoring và control, metric hữu ích và vanity metric, báo cáo ngày và tuần, mẫu tóm tắt go/no-go | Nâng cao |
| [Bài 05](05-quan-ly-rui-ro-va-van-de.md) | Quản lý rủi ro và vấn đề: risk register product và project, likelihood × impact, giảm thiểu, escalation, scope creep, build trễ, môi trường ngừng | Nâng cao |
| [Bài 06](06-lam-viec-voi-dev-po-va-stakeholder.md) | Làm việc với developer, PO và stakeholder: planning và refinement, thương lượng phạm vi và thời gian, bug triage, nói "chưa sẵn sàng" bằng dữ liệu, đội remote và offshore | Nâng cao |
| [Bài 07](07-kiem-thu-release-va-hotfix.md) | Kiểm thử release và hotfix: code freeze và ngoại lệ, regression theo release candidate, release checklist, smoke an toàn trên production, rollback, quy trình hotfix | Nâng cao |

## Bối cảnh chung "Mua trước trả sau"

Bộ dữ kiện dùng chung cho Bài 02 đến Bài 07 và [exploratory-testing Bài 01](../exploratory-testing/01-charter-va-sbtm.md). Bài nào cần số liệu của bối cảnh này thì lấy từ đây.

| Mục | Dữ kiện |
|---|---|
| Lịch | Sprint 1: 04/01–15/01/2027 (S1-N1 đến S1-N10); sprint 2: 18/01–29/01 (S2-N1 đến S2-N10). Code freeze và rc1 S2-N7 (26/01); go/no-go S2-N10 (29/01); release 10% người dùng ngày 29/01 |
| Story | US-1 đăng ký (eKYC, chấm điểm), US-2 chọn trả sau và phí, US-3 hạn mức, US-4 nhắc hạn và trả nợ, US-5 hoàn hạn mức khi hoàn hàng, US-6 lịch sử trả sau. Ngày S2-N5 PO bỏ US-6 khỏi release (ra ở 4.13) và cho US-4 chỉ test luồng chính |
| Số case | Thiết kế 120: US-2 và US-3 55, US-1 30, US-4 15, US-5 10, US-6 10. S2-N2 thêm 12 case thanh toán lặp sau BUG-224, thành 132 (97 rủi ro cao, 25 trung bình, 10 thấp). Sau quyết định S2-N5: bỏ 10 case US-6 và 7 case biên US-4, phạm vi cuối 115 (97 cao, 18 trung bình) |
| Môi trường | Sandbox đối tác bảo trì S2-N6. US-1 vòng 1 chạy ở sprint 1 (mock và sandbox), vòng 2 end-to-end trên sandbox ở S2-N3 đến N5 |
| Rủi ro | Mã theo risk register ở [Bài 05](05-quan-ly-rui-ro-va-van-de.md#ví-dụ-thực-tế): PR1 tính phí sai, PR2 trừ hạn mức hai lần, PR3 đối tác từ chối nhưng app báo duyệt, PR4 nhắc hạn sai; PJ1 sandbox đối tác ngừng |
| Bug chính | BUG-224 (cao, PR2): báo S2-N2, sửa S2-N4, xác minh S2-N5. B-301 (cao): phiên exploratory CH-02 ngày S2-N3, sửa và xác minh S2-N5 cho đơn hủy sau khi đối tác đã xác nhận. Bản sửa bỏ sót trường hợp xác nhận về sau lệnh hủy, thành hotfix 4.12.1 sau release |
| Build | rc1 S2-N7, rc2 S2-N8, rc3 S2-N9 (baseline cho go/no-go) |

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB, trang chứng chỉ CTFL v4.0: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
