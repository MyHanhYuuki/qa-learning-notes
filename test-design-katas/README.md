# Test design katas

Bài luyện ngắn cho các kỹ thuật thiết kế test, mỗi bài một đề và một lời giải có giải thích.

- **Mỗi bài gồm**: đề bài, giả định, nhiệm vụ cho người đọc, sau đó là phần lời giải tách riêng (phân vùng hoặc bảng, bảng test case, tự rà soát độ phủ, lỗi thường gặp) và nguồn; kata băm case trọn tính năng có thêm góc nhìn thực chiến và câu hỏi tự kiểm
- **Chuẩn thuật ngữ**: định nghĩa và tiêu chí độ phủ theo syllabus ISTQB CTFL v4.0.1 và ISTQB Glossary. Pairwise không có trong CTFL v4.0.1 (syllabus chỉ nêu Each Choice coverage, mục 4.2.1); Kata 04 ghi nguồn ngoài CTFL cho phần này
- **Cách làm**: tự giải phần nhiệm vụ trước, rồi mới đọc lời giải để so
- **Trạng thái**: 6 bài, gồm hai kata băm case trọn tính năng (Kata 06, Kata 07). Số 05 đang để trống: giữ chỗ cho một kata kỹ thuật đơn lẻ chưa viết, để các kata băm case trọn tính năng bắt đầu từ 06
- **Cập nhật**: 2026-12-25

## Danh sách bài

| Bài | Kỹ thuật | Bối cảnh | Độ khó |
|---|---|---|---|
| [Kata 01](kata-01-phan-vung-tuong-duong-gia-tri-bien.md) | Phân vùng tương đương, giá trị biên 2-value và 3-value | Giảm giá thuê xe theo số ngày | Cơ bản |
| [Kata 02](kata-02-bang-quyet-dinh.md) | Bảng quyết định, gộp cột | Phí giao hàng theo thành viên, giá trị đơn, khu vực | Cơ bản |
| [Kata 03](kata-03-chuyen-trang-thai.md) | Chuyển trạng thái, 0-switch coverage, chuyển trạng thái không hợp lệ | Vòng đời đơn hàng trực tuyến | Trung bình |
| [Kata 04](kata-04-pairwise.md) | Pairwise có ràng buộc | Cấu hình HĐH, trình duyệt, thanh toán, ngôn ngữ, loại khách | Trung bình |
| [Kata 06](kata-06-bam-case-tinh-nang-dang-ky.md) | Băm case trọn tính năng: câu hỏi làm rõ, test condition, EP, BVA, bảng quyết định, chuyển trạng thái, error guessing, ưu tiên, ước lượng | Đăng ký tài khoản bằng số điện thoại có OTP | Nâng cao |
| [Kata 07](kata-07-bam-case-checkout-khuyen-mai.md) | Bảng quyết định, giá trị biên trên số tiền, chuyển trạng thái, đồng thời, idempotency, rút bộ regression | Checkout có voucher chồng, giữ tồn kho, thanh toán thất bại và timeout | Nâng cao |
