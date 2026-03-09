# Facebook Auto Poster

Ứng dụng web tự động đăng bài lên các nhóm Facebook sử dụng Django và Playwright.
sudo root
passwd haiier0301
username: admin
pass: admin123
## ✨ Tính năng

- 🔐 **Quản lý tài khoản Facebook**: Lưu trữ và quản lý nhiều tài khoản Facebook với mã hóa mật khẩu
- 📝 **Quản lý bài viết**: Tạo và lưu trữ nội dung bài viết, hỗ trợ upload nhiều ảnh
- 👥 **Quản lý nhóm**: Lưu danh sách các nhóm Facebook để đăng bài
- 🚀 **Đăng bài tự động**: Tự động đăng bài vào nhiều nhóm cùng lúc
- 📊 **Lịch sử đăng bài**: Theo dõi kết quả đăng bài (thành công/thất bại)
- 🎨 **Giao diện đẹp**: Sử dụng Bootstrap 5, responsive, dễ sử dụng
- 🔒 **Bảo mật**: Mã hóa mật khẩu, CSRF protection, environment variables

## 🛠️ Công nghệ sử dụng

- **Backend**: Django 4.2
- **Frontend**: Bootstrap 5 + Bootstrap Icons
- **Automation**: Playwright (Chromium)
- **Database**: SQLite
- **Security**: Cryptography (Fernet encryption)

## 📋 Yêu cầu hệ thống

- Python 3.8+
- pip (Python package manager)
- 2GB RAM trở lên (cho Playwright browser)
- Hệ điều hành: Windows, macOS, hoặc Linux

## 🚀 Cài đặt

### 1. Clone hoặc tải project

```bash
cd /path/to/project
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. Cài đặt Playwright browser

```bash
python -m playwright install chromium
```

### 4. Cấu hình môi trường

Tạo file `.env` trong thư mục gốc:

```env
# Django Settings
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Playwright Settings
HEADLESS=False
BROWSER_TIMEOUT=30000

# Security
ENCRYPTION_KEY=your-encryption-key-change-me
```

**Lưu ý**: Thay đổi `SECRET_KEY` và `ENCRYPTION_KEY` trong môi trường production!

### 5. Chạy migrations

```bash
python manage.py migrate
```

### 6. Tạo superuser (admin)

```bash
python manage.py createsuperuser
```

Làm theo hướng dẫn để tạo tài khoản admin.

### 7. Chạy server

```bash
python manage.py runserver
```

Truy cập: http://127.0.0.1:8000

## 📖 Hướng dẫn sử dụng

### Bước 1: Đăng nhập

- Truy cập http://127.0.0.1:8000
- Đăng nhập bằng tài khoản đã tạo

### Bước 2: Thêm tài khoản Facebook

1. Vào menu **Tài khoản FB**
2. Click **Thêm tài khoản**
3. Nhập email và mật khẩu Facebook
4. Lưu lại

### Bước 3: Tạo bài viết

1. Vào menu **Bài viết**
2. Click **Tạo bài viết**
3. Nhập tiêu đề và nội dung
4. Upload ảnh (nếu có)
5. Lưu lại

### Bước 4: Thêm nhóm Facebook

1. Vào menu **Nhóm**
2. Click **Thêm nhóm**
3. Nhập tên nhóm và URL nhóm
4. Lưu lại

### Bước 5: Đăng bài

1. Vào menu **Đăng bài ngay**
2. Chọn tài khoản Facebook
3. Chọn bài viết muốn đăng
4. Chọn các nhóm cần đăng
5. Click **Đăng bài ngay**
6. Chờ quá trình hoàn tất

### Bước 6: Xem lịch sử

- Vào menu **Lịch sử** để xem kết quả đăng bài
- Lọc theo trạng thái (Thành công/Thất bại)

## 🔧 Cấu hình nâng cao

### Chạy ở chế độ Headless

Trong file `.env`, đặt:

```env
HEADLESS=True
```

Browser sẽ chạy ẩn, không hiển thị giao diện.

### Tăng timeout

Nếu mạng chậm, tăng timeout trong `.env`:

```env
BROWSER_TIMEOUT=60000
```

(đơn vị: milliseconds)

### Admin Panel

Truy cập http://127.0.0.1:8000/admin để quản lý dữ liệu trực tiếp từ Django Admin.

## ⚠️ Lưu ý quan trọng

### Về bảo mật

- ⚠️ **KHÔNG** commit file `.env` lên Git
- ⚠️ **LUÔN** thay đổi `SECRET_KEY` và `ENCRYPTION_KEY` trong production
- ⚠️ **KHÔNG** chia sẻ mật khẩu Facebook với người khác
- ⚠️ Database chứa mật khẩu đã mã hóa, cần bảo vệ file `db.sqlite3`

### Về Facebook

- ⚠️ Facebook có thể phát hiện bot và khóa tài khoản nếu đăng spam quá nhiều
- ⚠️ Nên để delay giữa các lần đăng (đã tích hợp sẵn trong code)
- ⚠️ Không nên đăng quá nhiều bài trong thời gian ngắn
- ⚠️ Sử dụng tài khoản dự phòng, không dùng tài khoản chính
- ⚠️ Tuân thủ quy tắc của từng nhóm Facebook

### Về hiệu năng

- Browser Chromium sẽ tốn ~200-300MB RAM
- Quá trình đăng bài có thể mất vài phút tùy số lượng nhóm
- Không đóng browser trong quá trình đăng bài

## 🐛 Xử lý lỗi thường gặp

### Lỗi: "Đăng nhập thất bại"

- Kiểm tra email/password Facebook có đúng không
- Facebook có thể yêu cầu verify (2FA, checkpoint)
- Thử đăng nhập thủ công trước để verify

### Lỗi: "Không tìm thấy ô đăng bài"

- Facebook thay đổi giao diện → cần update selectors trong code
- Kiểm tra xem tài khoản có bị khóa chức năng đăng bài không

### Lỗi: "Timeout"

- Tăng `BROWSER_TIMEOUT` trong `.env`
- Kiểm tra kết nối internet

### Lỗi: Browser không mở được

- Chạy lại: `python -m playwright install chromium`
- Kiểm tra quyền truy cập folder

## 📁 Cấu trúc thư mục

```
Automation Posting/
├── facebook_auto_poster/    # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── core/                     # Main app
│   ├── models.py            # Database models
│   ├── views.py             # Views & business logic
│   ├── urls.py              # URL routing
│   ├── admin.py             # Admin configuration
│   └── utils.py             # Utility functions
├── automation/               # Playwright automation module
│   ├── __init__.py
│   └── facebook_poster.py   # Facebook automation logic
├── templates/                # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── auth/
│   ├── accounts/
│   ├── posts/
│   ├── groups/
│   ├── post_now.html
│   └── history.html
├── static/                   # Static files (CSS, JS, images)
├── media/                    # Uploaded files
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🤝 Đóng góp

Nếu bạn muốn đóng góp vào project:

1. Fork repository
2. Tạo branch mới (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📄 License

Project này được tạo cho mục đích học tập và nghiên cứu. Sử dụng có trách nhiệm và tuân thủ điều khoản của Facebook.

## 🆘 Hỗ trợ

Nếu gặp vấn đề, vui lòng:

1. Kiểm tra phần "Xử lý lỗi thường gặp" ở trên
2. Xem logs trong terminal
3. Tạo issue trên GitHub (nếu có)

## 📮 Liên hệ

- Tạo issue trên GitHub để báo lỗi hoặc đề xuất tính năng mới

---

**⚠️ DISCLAIMER**: Tool này chỉ dành cho mục đích học tập và nghiên cứu. Người dùng hoàn toàn chịu trách nhiệm về việc sử dụng tool này. Tác giả không chịu trách nhiệm về bất kỳ hậu quả nào phát sinh từ việc sử dụng tool.

