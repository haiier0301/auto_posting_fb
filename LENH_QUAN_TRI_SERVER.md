# 📚 TẤT CẢ LỆNH QUẢN TRỊ SERVER - FACEBOOK AUTO POSTER

## 🎯 Mục lục nhanh

1. **Kiểm tra logs** - Xem logs realtime, theo thời gian, tìm kiếm
2. **Quản lý service** - Start, stop, restart, enable/disable
3. **Kiểm tra lỗi** - Xem errors, warnings, debug
4. **Khởi động lại** - Restart service, hard restart, reboot
5. **Kiểm tra trạng thái** - Status, processes, ports, firewall
6. **Quản lý database** - Shell, migrations, backup
7. **Cập nhật code** - Upload, deploy, update deps
8. **Backup & Restore** - Backup DB, auto backup, restore
9. **Performance** - CPU, RAM, disk, monitoring
10. **Troubleshooting** - Fix common issues

---

## 1️⃣ KIỂM TRA LOGS

### Xem logs realtime

```bash
# Logs application (DÙNG NHIỀU NHẤT)
sudo journalctl -u fbposter -f

# Logs Nginx
sudo tail -f /var/log/nginx/error.log

# Logs Gunicorn
sudo tail -f /var/www/facebook-auto-poster/logs/gunicorn-error.log
```

### Xem logs gần nhất

```bash
# 20 dòng gần nhất
sudo journalctl -u fbposter -n 20

# 50 dòng
sudo journalctl -u fbposter -n 50

# 100 dòng (không phân trang)
sudo journalctl -u fbposter -n 100 --no-pager
```

### Xem logs theo thời gian

```bash
# Hôm nay
sudo journalctl -u fbposter --since today

# 1 giờ qua
sudo journalctl -u fbposter --since "1 hour ago"

# 30 phút qua
sudo journalctl -u fbposter --since "30 minutes ago"

# Từ ngày cụ thể
sudo journalctl -u fbposter --since "2026-01-15"
```

---

## 2️⃣ QUẢN LÝ SERVICE

### Khởi động/Dừng

```bash
# Start
sudo systemctl start fbposter

# Stop
sudo systemctl stop fbposter

# Restart (DÙNG NHIỀU NHẤT)
sudo systemctl restart fbposter

# Reload (không downtime)
sudo systemctl reload fbposter
```

### Auto-start

```bash
# Enable auto-start khi boot
sudo systemctl enable fbposter

# Disable auto-start
sudo systemctl disable fbposter

# Check enabled?
sudo systemctl is-enabled fbposter
```

---

## 3️⃣ KIỂM TRA LỖI

### Xem errors

```bash
# Chỉ errors
sudo journalctl -u fbposter -p err

# Errors trong 1 giờ qua
sudo journalctl -u fbposter -p err --since "1 hour ago"

# Count số errors
sudo journalctl -u fbposter -p err | wc -l

# Tìm "Timeout"
sudo journalctl -u fbposter | grep -i timeout

# Tìm "ERROR"
sudo journalctl -u fbposter | grep -i error | tail -20
```

---

## 4️⃣ KHỞI ĐỘNG LẠI

### Restart thông thường

```bash
# Restart application
sudo systemctl restart fbposter

# Restart Nginx
sudo systemctl restart nginx

# Restart cả hai
sudo systemctl restart fbposter nginx
```

### Hard restart

```bash
# Kill processes
sudo pkill -9 gunicorn

# Xóa socket
sudo rm -f /var/www/facebook-auto-poster/fbposter.sock

# Restart
sudo systemctl restart fbposter
```

### Reload daemon

```bash
# Sau khi sửa service file
sudo systemctl daemon-reload
sudo systemctl restart fbposter
```

---

## 5️⃣ KIỂM TRA TRẠNG THÁI

### Status

```bash
# Xem status
sudo systemctl status fbposter

# Check đang chạy?
sudo systemctl is-active fbposter

# Output: "active" hoặc "inactive"
```

### Processes

```bash
# Xem Gunicorn processes
ps aux | grep gunicorn

# Xem số workers
ps aux | grep gunicorn | wc -l

# Xem ports
sudo netstat -tulpn | grep :80

# Xem socket
ls -la /var/www/facebook-auto-poster/fbposter.sock
```

### Firewall

```bash
# Status
sudo ufw status

# Chi tiết
sudo ufw status verbose
```

---

## 6️⃣ QUẢN LÝ DATABASE

### Django shell

```bash
cd /var/www/facebook-auto-poster
source venv/bin/activate
python manage.py shell
```

### Migrations

```bash
# Tạo migrations
python manage.py makemigrations

# Áp dụng
python manage.py migrate

# Xem status
python manage.py showmigrations
```

---

## 7️⃣ CẬP NHẬT CODE

### Upload từ local

```bash
# Upload files
scp file.py root@103.15.222.69:/var/www/facebook-auto-poster/

# Sau khi upload
ssh root@103.15.222.69
cd /var/www/facebook-auto-poster
sudo chown -R www-data:www-data .
sudo systemctl restart fbposter
```

---

## 8️⃣ BACKUP & RESTORE

### Backup

```bash
# Backup database
cp db.sqlite3 ~/backups/db-$(date +%Y%m%d).sqlite3

# Backup media
tar -czf ~/backups/media-$(date +%Y%m%d).tar.gz media/
```

### Restore

```bash
# Stop service
sudo systemctl stop fbposter

# Restore
cp ~/backups/db-YYYYMMDD.sqlite3 db.sqlite3

# Start
sudo systemctl start fbposter
```

---

## 9️⃣ PERFORMANCE

```bash
# CPU, RAM
htop

# RAM
free -h

# Disk
df -h

# Disk usage project
du -sh /var/www/facebook-auto-poster
```

---

## 🔟 TROUBLESHOOTING

### Service không start

```bash
sudo systemctl status fbposter -l
sudo journalctl -u fbposter -n 100
```

### 502 Bad Gateway

```bash
sudo systemctl restart fbposter nginx
ls -la /var/www/facebook-auto-poster/fbposter.sock
```

### Permission errors

```bash
sudo chown -R www-data:www-data /var/www/facebook-auto-poster
sudo chmod -R 755 /var/www/facebook-auto-poster
```

---

## ⚡ LỆNH HAY DÙNG NHẤT

```bash
# 1. Restart sau khi update code
sudo systemctl restart fbposter

# 2. Xem logs realtime
sudo journalctl -u fbposter -f

# 3. Xem 50 logs gần nhất
sudo journalctl -u fbposter -n 50

# 4. Check status
sudo systemctl status fbposter

# 5. Xem errors
sudo journalctl -u fbposter -p err

# 6. Fix permissions
sudo chown -R www-data:www-data /var/www/facebook-auto-poster

# 7. Hard restart
sudo pkill gunicorn && sudo systemctl restart fbposter

# 8. Check disk
df -h

# 9. Check RAM
free -h

# 10. Test Nginx
sudo nginx -t
```

---

## 🛠 GỢI Ý TECH STACK (Ubuntu – dễ triển khai, ít lỗi, dễ debug)

### Đã dùng – nên giữ

| Thành phần | Công nghệ | Lý do |
|------------|-----------|--------|
| **Web framework** | Django 4.2 | Ổn định, tài liệu nhiều, dễ debug với `DEBUG` và shell. |
| **WSGI server** | Gunicorn | Đơn giản, tích hợp tốt với systemd, log rõ. |
| **Reverse proxy** | Nginx | Mặc định trên Ubuntu, `nginx -t` kiểm tra config nhanh. |
| **Process manager** | systemd | Có sẵn, `journalctl` xem log tập trung, không cần thêm PM2/supervisor. |
| **Database** | SQLite | Không cần cài DB riêng, backup = copy 1 file, phù hợp single-server. |
| **Python env** | venv | Có sẵn trong Python, không phụ thuộc Docker/conda. |
| **Biến môi trường** | python-dotenv + `.env` | Cấu hình tách khỏi code, dễ đổi giữa môi trường. |

### Nên bổ sung (theo mức độ)

**1. Gunicorn trong `requirements.txt` (bắt buộc khi deploy)**

```txt
gunicorn>=21.0.0
```

- Chạy rõ ràng qua systemd, log lỗi dễ đọc.

**2. Logging có cấu trúc (dễ debug)**

- Giữ log ra stdout/stderr để `journalctl -u fbposter` bắt hết.
- Trong Django: dùng `logging` với level `INFO` (production) và format có thời gian + level.
- Tránh log rải rác nhiều file; một nguồn `journalctl` là đủ cho phần lớn trường hợp.

**3. Health check đơn giản (dễ phát hiện lỗi)**

- Một URL dạng `/health` hoặc `/ping` trả 200 + vài thông tin (DB ok, version).
- Dùng để: kiểm tra tay, hoặc Nginx `health_check` / script cron gọi `curl`.

**4. Database: khi nào nên đổi**

- **Giữ SQLite** nếu: 1 server, traffic vừa, không cần concurrent write lớn.
- **Chuyển PostgreSQL** khi: nhiều worker ghi đồng thời, cần backup/restore chắc chắn hơn. Trên Ubuntu: `apt install postgresql`, dễ cài, nhưng tăng bước vận hành.

**5. Deploy (ưu tiên đơn giản)**

- **Cách hiện tại (scp/rsync + script):** phù hợp “dễ triển khai, ít lỗi”. Giữ 1 script bash: rsync → venv → migrate → restart.
- **Docker:** chỉ nên dùng khi cần môi trường giống nhau nhiều máy hoặc nhiều service; với 1 app Django + Nginx, không bắt buộc và tăng độ phức tạp.

**6. Giám sát lỗi (tùy chọn)**

- **Sentry** (hoặc tương tự): gửi exception từ Django lên web, rất tiện debug production. Cài bằng `pip`, thêm vài dòng trong `settings.py`.
- Không bắt buộc nhưng giảm đáng kể thời gian tìm lỗi.

**7. Playwright trên server**

- Đã dùng Playwright cho automation: trên Ubuntu cần cài dependency và browser (ví dụ `playwright install chromium` trong venv). Ghi rõ trong README/VPS setup để tránh lỗi “browser not found”.

### Tóm tắt ưu tiên

1. **Dễ triển khai:** Giữ stack hiện tại (Django + Gunicorn + Nginx + systemd + SQLite + venv); thêm Gunicorn vào `requirements.txt`; 1 script deploy (rsync + migrate + restart).
2. **Ít lỗi:** Một nguồn log (journalctl); health endpoint; quyền thư mục `www-data` rõ ràng; hạn chế thay đổi nhiều công nghệ cùng lúc.
3. **Dễ debug:** `journalctl -u fbposter -f`; logging có level và format; optional Sentry; tài liệu lệnh (file này) luôn cập nhật.

---

**Lưu file này để tham khảo khi cần!** 📖✨
