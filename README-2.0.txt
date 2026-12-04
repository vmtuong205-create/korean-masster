LUMORA MASSTER 2.0 — BẢN CẬP NHẬT THỬ NGHIỆM
1. Giữ nguyên toàn bộ file khác trên GitHub. Chỉ thay index.html và server.py từ ZIP.
2. Kiểm tra bản cập nhật trên môi trường test trước khi triển khai chính thức. Không xóa DB hoặc biến môi trường.
3. AI hằng ngày: trong Admin > Nhật ký AI hằng ngày, chạy thử và kiểm tra danh sách chờ duyệt. Năm lượt mỗi ngày, tối đa 20 từ và 6 mẫu mỗi lượt. Mục trùng hoặc lỗi bị bỏ qua; không tự xuất bản học liệu chưa được kiểm tra.
4. Muốn tự chạy lúc 06:17 giờ Hàn: đặt một token ngẫu nhiên dài ít nhất 32 ký tự trong Render Environment, tên UPDATE_TOKEN; đặt cùng giá trị trong GitHub Settings > Secrets and variables > Actions, tên LUMORA_UPDATE_TOKEN. Không chia sẻ token. Thêm file .github/workflows/lumora-daily.yml vào đúng vị trí trong repo, bật Actions, thử Run workflow. Lịch GitHub có thể chạy trễ, cần theo dõi lịch và quota. Không bắt buộc thêm dịch vụ trả phí. Không đặt token trong mã nguồn. Nếu chưa cấu hình, chỉ chạy thủ công.
5. Lộ trình, trò chơi, sổ tay, thống kê luyện tập mới lưu theo tài khoản/thiết bị bằng localStorage, không đồng bộ và không cộng XP xếp hạng. Lộ trình theo nhóm từ, không phải giáo trình TOPIK chính thức. Chế độ tối mới chỉ đổi nền và các khu vực mới. Gia sư tình huống dùng API Gemini đã có.
6. Kiểm thử: Python compile, Node syntax, Chromium với API/localStorage mô phỏng; chưa kiểm thử PostgreSQL, Gemini, Safari thật, âm thanh thiết bị hoặc lịch Actions thực tế. Không triển khai tự động.

BẢN 2.1 – EXCEL MÀN HÌNH DỌC
- Tích hợp thêm 48 từ và 8 mẫu ngữ pháp không trùng theo bộ lọc hiện hành; tổng tích hợp 897 mục từ và 276 mẫu (chưa tính dữ liệu Supabase). Cấp độ là tham khảo, không phải danh sách TOPIK chính thức.
- Excel tự chuyển thành thẻ câu hỏi khi vùng nội dung hẹp; màn hình rộng giữ bảng. Không cần cuộn ngang trên kích thước đã kiểm thử. Cuộn dọc để xem các câu còn lại.
- Kiểm thử Chromium mô phỏng API, chiều rộng 320, 375, 390, 430, 768, 1440 px; 4 chế độ chấm đúng/sai, lưu, Enter, ẩn đáp án, phân trang. Chưa kiểm thử Safari thiết bị thật, âm thanh, tải CSV, Gemini và Supabase thật. Không thay đổi dữ liệu người dùng.
