# Prompt: Tạo chương trình tương tự (Django + Ubuntu, dễ triển khai, dễ debug)

Dùng prompt này khi muốn tạo một dự án web mới có **cùng kiến trúc** với Facebook Auto Poster: Django, deploy trên Ubuntu, ưu tiên dễ triển khai, ít lỗi, dễ debug.

---

## Cách dùng

1. Copy toàn bộ **“Prompt gửi cho AI”** (phần cuối file).
2. Thay các **placeholder** trong `[ ... ]` bằng nội dung của dự án bạn (tên dự án, chức năng, entity, v.v.).
3. Gửi cho AI (Cursor, ChatGPT, Claude, …) để nó tạo code + cấu trúc + tài liệu theo đúng yêu cầu.

---

## Các placeholder cần thay

| Placeholder | Ý nghĩa | Ví dụ |
|------------|--------|--------|
| `[TÊN_DỰ_ÁN]` | Tên dự án (slug, dùng cho thư mục, service) | `instagram-scheduler`, `telegram-bot-dashboard` |
| `[TÊN_SERVICE_SYSTEMD]` | Tên unit systemd (1 từ, thường) | `fbposter`, `igscheduler`, `botdashboard` |
| `[MÔ_TẢ_NGẮN]` | 1–2 câu mô tả dự án làm gì | "Ứng dụng lên lịch đăng bài lên các nhóm Facebook, có dashboard quản lý tài khoản và bài viết." |
| `[CHỨC_NĂNG_CHI_TIẾT]` | Liệt kê chức năng chính (bullet) | Đăng nhập, CRUD tài khoản, CRUD bài viết, đăng bài ngay / lên lịch, xem lịch sử |
| `[CÁC_ENTITY/MODEL]` | Các đối tượng dữ liệu chính | Tài khoản Facebook, Bài viết, Nhóm, Lịch sử đăng bài |
| `[CÔNG_NGHỆ_ĐẶC_THÙ]` | Thư viện/API đặc thù (nếu có) | Playwright (automation browser), Facebook Graph API, ... |
| `[BIẾN_MÔI_TRƯỜNG_ĐẶC_THÙ]` | Các biến .env ngoài Django chuẩn | ENCRYPTION_KEY, PLAYWRIGHT_HEADLESS, API_KEY_XXX |

---

## Prompt gửi cho AI

```
Hãy tạo một dự án web có kiến trúc và cách vận hành giống với mẫu "Facebook Auto Poster" dưới đây, nhưng thay nội dung thành dự án của tôi.

---

## 1. Thông tin dự án của tôi

- **Tên dự án (slug):** [TÊN_DỰ_ÁN]
- **Tên service systemd trên server:** [TÊN_SERVICE_SYSTEMD]
- **Mô tả ngắn:** [MÔ_TẢ_NGẮN]
- **Chức năng chính:**  
  [CHỨC_NĂNG_CHI_TIẾT]
- **Các entity/model dữ liệu chính:** [CÁC_ENTITY/MODEL]
- **Công nghệ/ thư viện đặc thù (nếu có):** [CÔNG_NGHỆ_ĐẶC_THÙ]
- **Biến môi trường đặc thù (ngoài SECRET_KEY, DEBUG, ALLOWED_HOSTS):** [BIẾN_MÔI_TRƯỜNG_ĐẶC_THÙ]

---

## 2. Yêu cầu tech stack (bắt buộc giống mẫu)

- **Backend:** Django 4.2 (Python), 1 app chính (ví dụ `core`).
- **Database:** SQLite (file `db.sqlite3`), dùng Django ORM.
- **Production server:** Gunicorn (WSGI), chạy qua systemd (unit name = [TÊN_SERVICE_SYSTEMD]).
- **Reverse proxy:** Nginx (proxy pass tới Unix socket hoặc 127.0.0.1).
- **Môi trường:** Python venv, không bắt buộc Docker.
- **Cấu hình:** python-dotenv + file `.env`, có `env.example` mẫu.
- **Deploy:** Triển khai trên **Ubuntu** (VPS), đường dẫn app: `/var/www/[TÊN_DỰ_ÁN]/`.
- **Ưu tiên:** Dễ triển khai, ít lỗi, dễ debug (log tập trung qua journalctl).

---

## 3. Cấu trúc dự án cần tạo

- Django project: `[tên_project]/` (settings, urls, wsgi).
- App chính: `core/` (models, views, urls, admin).
- Templates: `templates/` (base, auth, dashboard, CRUD cho từng entity).
- Static/Media: cấu hình trong settings, có MEDIA_ROOT/STATIC_ROOT.
- File: `requirements.txt` (Django, gunicorn, python-dotenv, và các thư viện đặc thù như [CÔNG_NGHỆ_ĐẶC_THÙ]).
- File: `manage.py`, `.gitignore`, `env.example`.

---

## 4. Chức năng tối thiểu

- Đăng nhập / đăng xuất (Django auth).
- Dashboard (trang chủ sau khi đăng nhập).
- CRUD cho từng entity chính (list, create, edit, delete) với giao diện HTML đơn giản, rõ ràng.
- Nếu có “thao tác đặc thù” (ví dụ: đăng bài ngay, chạy job): 1 view/URL riêng và logic tương ứng.
- Trang lịch sử (nếu có) để xem trạng thái thành công/thất bại.
- Django Admin đăng ký các model quan trọng.

---

## 5. Deploy và vận hành (Ubuntu)

- **systemd:** Tạo unit file mẫu `[TÊN_SERVICE_SYSTEMD].service` (chạy gunicorn, user `www-data`, working directory `/var/www/[TÊN_DỰ_ÁN]/`).
- **Nginx:** Đoạn config mẫu (server_name, location /, static/media, proxy pass tới socket hoặc port).
- **Log:** Ứng dụng log ra stdout/stderr để dùng `journalctl -u [TÊN_SERVICE_SYSTEMD] -f`.

---

## 6. Tài liệu cần tạo

Tạo file **LENH_QUAN_TRI_SERVER.md** (bằng tiếng Việt) gồm:

1. Mục lục: Kiểm tra logs, Quản lý service, Kiểm tra lỗi, Khởi động lại, Kiểm tra trạng thái, Quản lý database, Cập nhật code, Backup & Restore, Performance, Troubleshooting.
2. Các lệnh cụ thể: `journalctl -u [TÊN_SERVICE_SYSTEMD] -f`, `systemctl start/stop/restart [TÊN_SERVICE_SYSTEMD]`, xem log theo thời gian, filter error, hard restart (pkill gunicorn + xóa socket nếu dùng socket), kiểm tra process/port, Django shell, migrate, backup/restore SQLite và media.
3. Phần “Lệnh hay dùng nhất” (top 10).
4. Phần “Gợi ý tech stack” ngắn: giữ Django + Gunicorn + Nginx + systemd + SQLite + venv trên Ubuntu; ưu tiên dễ triển khai, ít lỗi, dễ debug.

Đường dẫn trong tài liệu: `/var/www/[TÊN_DỰ_ÁN]/`, service `[TÊN_SERVICE_SYSTEMD]`.

---

## 7. Lưu ý khi viết code

- Dùng Django 4.2, cú pháp rõ ràng, có comment tiếng Việt hoặc tiếng Anh cho phần quan trọng.
- Bảo mật: mật khẩu hoặc dữ liệu nhạy cảm lưu DB nên mã hóa (ví dụ Fernet); không hardcode secret trong code.
- Form: dùng Django form, có CSRF, validate; thông báo lỗi hiển thị trên cùng trang.
- URL: đặt tên có ý nghĩa (ví dụ `accounts/`, `posts/`, `history/`), dùng `name=` trong urlpatterns.

Hãy tạo đầy đủ cấu trúc thư mục, file cần thiết, và nội dung LENH_QUAN_TRI_SERVER.md theo đúng tên dự án và service tôi đã điền ở trên.
```

---

## Ví dụ điền placeholder (minh họa)

- **Tên dự án:** `instagram-scheduler`
- **Tên service:** `igscheduler`
- **Mô tả:** Ứng dụng lên lịch đăng ảnh/video lên Instagram, có dashboard quản lý tài khoản và hàng đợi bài.
- **Chức năng:** Đăng nhập; CRUD tài khoản Instagram; CRUD hàng đợi bài (ảnh, caption, thời gian đăng); chạy cron/job đăng theo lịch; xem lịch sử đăng.
- **Entity:** InstagramAccount, ScheduledPost, PostHistory.
- **Công nghệ đặc thù:** Thư viện Instagram API hoặc automation (Playwright/Selenium).
- **Biến môi trường:** INSTAGRAM_API_KEY, ENCRYPTION_KEY (nếu lưu password).

Sau khi điền xong, copy lại cả khối prompt và gửi cho AI để nhận bộ code + tài liệu tương tự dự án hiện tại.
