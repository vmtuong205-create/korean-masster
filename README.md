# Korean Masster – bản gộp

Tải **index.html, server.py, requirements.txt** vào thư mục gốc của repository hiện tại trong một commit. Các tệp icon, manifest và render.yaml hiện có giữ nguyên. Render: Manual Deploy > Deploy latest commit.

Biến môi trường cần có: DATABASE_URL (Supabase Session pooler, mật khẩu URL-encoded), PUBLIC_ORIGIN (không có / cuối), ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_PASSWORD (>=12), GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GEMINI_API_KEY. GEMINI_MODEL tùy chọn. Không đưa bí mật vào GitHub. Khóa session ngẫu nhiên được lưu trong schema riêng nếu SESSION_SECRET chưa có.

Bản này tạo schema km_private, lưu tài khoản và danh sách từ đã thuộc bằng PostgreSQL. Không tự di chuyển SQLite cũ: cần sao lưu và nhập dữ liệu cũ nếu còn trước khi triển khai. Tài khoản Admin được khởi tạo từ cấu hình; tài khoản thường cũ không tự chuyển. Không tự động đồng bộ kết quả thi hoặc đáp án Excel.

AI tạo bài mỗi ngày UTC khi admin mở màn hình quản trị, tối đa 10 từ + 3 mẫu ngữ pháp cho một cấp luân phiên. Admin kiểm tra và duyệt để xuất bản cho người học. Không chạy khi không có admin truy cập, trừ khi cấu hình lịch ngoài gọi POST /api/admin/daily với JSON {} và header X-Update-Token (biến UPDATE_TOKEN >=32 ký tự). Không có lịch ngoài được bật sẵn. Không tự động kích hoạt dịch vụ trả phí. Hạn mức AI 8 yêu cầu/tài khoản/ngày, 40 tổng/ngày (bao gồm lượt cập nhật). Nếu tạo lỗi, ngày đó không tự thử lại.

Các bài TOPIK là bài tự biên soạn; không phải đề thi thật. Giọng nghe tùy thiết bị. Kiểm thử mới chỉ kiểm tra cú pháp, chưa kiểm tra PostgreSQL, Gemini, Google hoặc Safari thật. Sau deploy: kiểm tra /api/me (JSON), đăng nhập admin, đăng ký thử, Google OAuth, Gemini chấm bài, tạo/duyệt bài, lưu tiến độ rồi đăng nhập lại. Không sử dụng ảnh nhạy cảm với AI.
