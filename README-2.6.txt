LUMORA MASSTER 2.6 – bản cập nhật từ 2.5
Tải đè index.html và server.py lên GitHub, giữ nguyên các file khác của repository. Nếu chưa có lịch chạy AI, xem README-2.0.txt và workflow đi kèm; không đưa khóa API vào repo.
Gemini: lỗi model 404 sẽ thử model Flash có hỗ trợ generateContent được API liệt kê. Không bỏ qua lỗi khóa API hoặc quota. Có nút Kiểm tra AI (tốn một lượt AI, cần đăng nhập và quyền sử dụng AI). Admin có thể đặt GEMINI_MODEL và GEMINI_TTS_MODEL trong Render. Không sửa khóa API tự động. Giọng thiết bị vẫn là lựa chọn khi TTS AI lỗi.
Học liệu: 916 từ, 278 mẫu ngữ pháp tích hợp, 20 câu giao tiếp riêng, chưa tính dữ liệu Supabase. Cấp độ là tham khảo, không phải danh sách TOPIK chính thức.
Kiểm thử Chromium với API/storage mô phỏng: 320/390/768/1440 px không tràn ngang, 6 lối tắt, 20 mẫu câu, bộ lọc và thông báo AI khi chưa đăng nhập. Python/JS syntax đạt. Chưa test Gemini thật, Supabase, Safari hoặc triển khai Render.
