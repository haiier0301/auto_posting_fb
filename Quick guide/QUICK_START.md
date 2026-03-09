# 🚀 Hướng dẫn chạy nhanh

## Đã cài đặt sẵn:
✅ Django project và database đã được setup  
✅ Tất cả dependencies đã được cài đặt  
✅ Playwright Chromium đã được cài đặt  
✅ Database migrations đã chạy xong  
✅ Superuser admin đã được tạo  

## Chạy ngay:

### 1. Tạo file .env

Tạo file `.env` trong thư mục gốc với nội dung:

```env
SECRET_KEY=django-insecure-#5qy84^8wz#w9vd3e!q-gisutt2q1ui-l$h=lep98k)f#7)zq@
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
HEADLESS=False
BROWSER_TIMEOUT=30000
ENCRYPTION_KEY=facebook-auto-poster-encryption-key-change-me
```

### 2. Chạy server

```bash
python3 manage.py runserver
```

### 3. Đăng nhập

Truy cập: http://127.0.0.1:8000

**Tài khoản đã tạo sẵn:**
- Username: `admin`
- Password: `admin123`

### 4. Bắt đầu sử dụng

1. **Thêm tài khoản Facebook**: Menu → Tài khoản FB → Thêm tài khoản
2. **Tạo bài viết**: Menu → Bài viết → Tạo bài viết  
3. **Thêm nhóm**: Menu → Nhóm → Thêm nhóm
4. **Đăng bài**: Menu → Đăng bài ngay

## 🎯 Các tính năng chính:

- ✅ Quản lý tài khoản Facebook (mật khẩu được mã hóa)
- ✅ Quản lý bài viết với upload ảnh
- ✅ Quản lý danh sách nhóm Facebook
- ✅ Tự động đăng bài vào nhiều nhóm
- ✅ Theo dõi lịch sử đăng bài
- ✅ Dashboard thống kê
- ✅ Django Admin panel

## 📱 Admin Panel

Truy cập: http://127.0.0.1:8000/admin
- Username: `admin`
- Password: `admin123`

## ⚠️ Lưu ý:

- Lần đầu chạy, set `HEADLESS=False` để xem browser hoạt động
- Browser sẽ mở tự động khi đăng bài
- Có delay giữa các lần đăng để tránh spam
- Không đóng browser khi đang đăng bài

## 🐛 Nếu gặp lỗi:

**Lỗi port đã được sử dụng:**
```bash
python3 manage.py runserver 8001
```

**Cần cài lại Playwright:**
```bash
python3 -m playwright install chromium
```

**Reset database:**
```bash
rm db.sqlite3
python3 manage.py migrate
python3 manage.py createsuperuser
```

---

Xem thêm chi tiết trong file `README.md`

