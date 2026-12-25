# Lãnh đạo chất lượng

Bài học cho vai trò dẫn dắt chất lượng ở cấp sản phẩm: phân tích defect để tìm chỗ hở của quy trình, phân tích nguyên nhân gốc, chỉ số chất lượng và dashboard cho lãnh đạo.

- **Mỗi bài gồm**: khái niệm chính (kèm bảng), góc nhìn thực chiến với đánh đổi và tình huống minh họa, ví dụ thực tế có bảng hoặc mẫu dùng được, lỗi hay gặp, câu hỏi tình huống có đáp án gợi ý, nguồn
- **Đối tượng**: người đã nắm vòng đời defect, theo dõi và báo cáo ở mức một release ([qa-fundamentals Bài 05](../qa-fundamentals/05-vong-doi-bug-severity-priority.md), [test-management Bài 04](../test-management/04-theo-doi-bao-cao-va-metrics.md)); các bài ở đây nhìn ở mức nhiều release, nhiều đội
- **Bối cảnh xuyên suốt**: các ví dụ dùng app thương mại điện tử giả định "Chợ Nhanh" và tính năng "Mua trước trả sau", nối với bối cảnh của [`test-management/`](../test-management/README.md)
- **Chuẩn nguồn**: khái niệm ISTQB theo syllabus CTFL v4.0.1, dẫn theo số mục; postmortem theo sách Google SRE; metric giao hàng phần mềm theo DORA; 5 Whys, fishbone, định luật Goodhart dẫn nguồn thứ cấp và ghi rõ; công thức, ngưỡng, cách làm và tình huống minh họa được ghi rõ là nhận định
- **Liên quan**: [`test-management/`](../test-management/README.md) cho báo cáo release và go/no-go; [`test-automation/`](../test-automation/README.md) cho flaky rate và đo hiệu quả bộ automation
- **Trạng thái**: đợt đầu: 2 bài
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Chủ đề | Cấp độ |
|---|---|---|
| [Bài 01](01-phan-tich-defect-va-rca.md) | Phân tích defect và nguyên nhân gốc: nơi sinh ra và nơi phát hiện, defect leakage theo giai đoạn, 5 Whys, fishbone, postmortem không đổ lỗi, hành động phòng ngừa | Nâng cao |
| [Bài 02](02-chi-so-chat-luong.md) | Chỉ số chất lượng và dashboard: metric có ý nghĩa và metric phù phiếm, định nghĩa leakage, reopen rate, thời gian xử lý defect, flaky rate, change fail rate; metric bị "chơi"; dashboard cho lãnh đạo | Nâng cao |

## Nguồn chung

- ISTQB, *Certified Tester Foundation Level Syllabus v4.0.1*: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Google, *Site Reliability Engineering*, chương "Postmortem Culture: Learning from Failure": https://sre.google/sre-book/postmortem-culture/
- DORA, *DORA's software delivery performance metrics*: https://dora.dev/guides/dora-metrics-four-keys/
