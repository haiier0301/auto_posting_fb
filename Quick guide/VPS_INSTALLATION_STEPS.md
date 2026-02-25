# 🚀 Hướng Dẫn Cài Đặt Facebook Auto Poster Trên VPS

## 📊 Thông Tin VPS

```
OS: Ubuntu 22.04.1 LTS
IP: 103.15.222.69
RAM: ~40GB (hiện dùng 5%)
Storage: 39.28GB
CPU: x86_64
```

---

## 📋 Các Bước Cài Đặt

### BƯỚC 1: Update System & Install Python

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Check Python version
python3 --version

# Nếu < 3.11, install Python 3.11
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
#sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Install essential tools
sudo apt install -y git curl wget vim nano build-essential
```

**Verify:**
```bash
python3 --version  # Should be 3.11+
pip3 --version
```

---

### BƯỚC 2: Install System Dependencies

```bash
# SSL libraries (cho cryptography)
sudo apt install -y libssl-dev libffi-dev

# Image libraries (cho Pillow)
sudo apt install -y libjpeg-dev libpng-dev zlib1g-dev

# SQLite
sudo apt install -y sqlite3 libsqlite3-dev

# Playwright dependencies
sudo apt install -y \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libdbus-1-3 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2
```

**Thời gian:** ~3-5 phút

---

### BƯỚC 3: Upload Project Lên VPS

**Từ máy local (Mac), mở Terminal mới:**

```bash
# Upload toàn bộ project
scp -r "/Users/nguyenhai/Documents/Automation Posting" root@103.15.222.69:~/facebook-auto-poster
```

**Nhập password VPS khi được hỏi**

**Alternative:** Dùng FileZilla hoặc tool FTP khác để upload.

**Thời gian:** ~2-5 phút (tùy tốc độ mạng)

---

### BƯỚC 4: Setup Virtual Environment

**Quay lại terminal VPS:**

```bash
# Di chuyển vào thư mục project
cd ~/facebook-auto-poster

# Tạo virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Verify (terminal sẽ có prefix (venv))
which python  # Should point to venv/bin/python
```

---

### BƯỚC 5: Install Python Dependencies

```bash
# Make sure venv is activated
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install all Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
playwright install-deps chromium
```

**Thời gian:** ~5-10 phút

**Verify:**
```bash
pip list | grep -E "Django|playwright|cryptography"
```

---

### BƯỚC 6: Configure Environment Variables

```bash
# Copy env example
cp env.example .env

# Edit .env file
nano .env
```

**Update các giá trị sau:**

```bash
# Generate SECRET_KEY (chạy command này để get key)
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Paste kết quả vào .env:
SECRET_KEY=paste-secret-key-here

# QUAN TRỌNG: Set DEBUG=False
DEBUG=False

# Add VPS IP (quan trọng!)
ALLOWED_HOSTS=103.15.222.69,localhost,127.0.0.1

# Generate ENCRYPTION_KEY
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Paste kết quả:
ENCRYPTION_KEY=paste-encryption-key-here

# MUST be True trên VPS
PLAYWRIGHT_HEADLESS=True

# Timeout
PLAYWRIGHT_TIMEOUT=60000
```

**Ví dụ file .env hoàn chỉnh:**

```bash
SECRET_KEY=rej#-39baixv30p2k#7o-bk+r-vl_@de88ik%ew6%=b5$j-!^5
DEBUG=False
ALLOWED_HOSTS=103.15.222.69,localhost,127.0.0.1
ENCRYPTION_KEY=vo7b3RLjEi26X6gdlwWk0IncZ_VYCjD1qwq8ID0bW_g=
PLAYWRIGHT_HEADLESS=True
PLAYWRIGHT_TIMEOUT=60000
```

**Lưu file:**
- `Ctrl + O` → Enter → `Ctrl + X`

---

### BƯỚC 7: Setup Database

```bash
# Make sure venv is activated
source venv/bin/activate

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (admin account)
python manage.py createsuperuser
```
root
admin123
nt.haiier0310@gmail.com
**Nhập thông tin admin:**
```
Username: admin
Email: your-email@example.com
Password: [nhập password mạnh]
Password (again): [nhập lại password]
```

```bash
# Collect static files
python manage.py collectstatic --noinput

# Seed Facebook config (optional)
python manage.py seed_facebook_config

# Create logs directory
mkdir -p logs
```

**Verify database:**
```bash
ls -lh db.sqlite3  # Should see database file
```

---

### BƯỚC 8: Test Development Server

```bash
# Test server
python manage.py runserver 0.0.0.0:8000
```

**Mở firewall (terminal mới):**
```bash
ssh root@103.15.222.69

sudo ufw allow 8000/tcp
sudo ufw enable
sudo ufw status
```

**Truy cập browser:** `http://103.15.222.69:8000`

**Nếu thấy trang web → SUCCESS! ✅**

**Dừng server:** `Ctrl + C`

---

### BƯỚC 9: Install & Configure Gunicorn

```bash
# Make sure venv is activated
source venv/bin/activate

# Install Gunicorn
pip install gunicorn

# Test Gunicorn
gunicorn facebook_auto_poster.wsgi:application --bind 0.0.0.0:8000
```

**Test trong browser:** `http://103.15.222.69:8000`

**Nếu OK, dừng:** `Ctrl + C`

**Create Gunicorn service:**
```bash
sudo nano /etc/systemd/system/fbposter.service
```

**Paste nội dung sau:**

```ini
[Unit]
Description=Facebook Auto Poster Gunicorn Service
After=network.target

[Service]
Type=notify
User=root
Group=root
WorkingDirectory=/root/facebook-auto-poster
Environment="PATH=/root/facebook-auto-poster/venv/bin"
ExecStart=/root/facebook-auto-poster/venv/bin/gunicorn \
    --workers 2 \
    --bind unix:/root/facebook-auto-poster/fbposter.sock \
    --timeout 120 \
    --access-logfile /root/facebook-auto-poster/logs/gunicorn-access.log \
    --error-logfile /root/facebook-auto-poster/logs/gunicorn-error.log \
    facebook_auto_poster.wsgi:application

[Install]
WantedBy=multi-user.target
```

**Lưu:** `Ctrl + O` → Enter → `Ctrl + X`

**Start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl start fbposter
sudo systemctl enable fbposter

# Check status
sudo systemctl status fbposter
```

**Expected output:** `Active: active (running)`

---

### BƯỚC 10: Install & Configure Nginx

```bash
# Install Nginx
sudo apt install -y nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/fbposter
```

**Paste nội dung:**

```nginx
server {
    listen 80;
    server_name 103.15.222.69;

    client_max_body_size 100M;

    location = /favicon.ico { 
        access_log off; 
        log_not_found off; 
    }
    
    location /static/ {
        alias /root/facebook-auto-poster/staticfiles/;
    }

    location /media/ {
        alias /root/facebook-auto-poster/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/root/facebook-auto-poster/fbposter.sock;
        proxy_read_timeout 120;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
    }
}
```

**Lưu:** `Ctrl + O` → Enter → `Ctrl + X`

**Enable site:**
```bash
# Link config
sudo ln -s /etc/nginx/sites-available/fbposter /etc/nginx/sites-enabled/

# Remove default site
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx config
sudo nginx -t
```

**Expected:** `test is successful`

```bash
# Restart Nginx
sudo systemctl restart nginx
sudo systemctl enable nginx

# Check status
sudo systemctl status nginx
```

---

### BƯỚC 11: Configure Firewall

```bash
# Allow HTTP
sudo ufw allow 80/tcp

# Allow HTTPS (for future SSL)
sudo ufw allow 443/tcp

# Allow SSH (important!)
sudo ufw allow 22/tcp

# Enable firewall
sudo ufw --force enable

# Check status
sudo ufw status
```

**Expected output:**
```
Status: active

To                         Action      From
--                         ------      ----
22/tcp                     ALLOW       Anywhere
80/tcp                     ALLOW       Anywhere
443/tcp                    ALLOW       Anywhere
```

---

### BƯỚC 12: Truy Cập Application

**Mở browser và truy cập:**

- **Homepage:** http://103.15.222.69/
- **Admin Panel:** http://103.15.222.69/admin/

**Đăng nhập Admin Panel:**
- Username: `admin123` (hoặc username bạn đã tạo)
- Password: admin123(password đã tạo ở Bước 7)

---

## ✅ Kiểm Tra & Verify

### Check Services Status:

```bash
# Application status
sudo systemctl status fbposter

# Nginx status
sudo systemctl status nginx

# Both should show: Active: active (running)
```

### View Logs:

```bash
# Application logs
tail -f ~/facebook-auto-poster/logs/gunicorn-error.log
tail -f ~/facebook-auto-poster/logs/gunicorn-access.log

# Nginx logs
tail -f /var/log/nginx/error.log
tail -f /var/log/nginx/access.log
```

### Check System Resources:

```bash
# Memory usage
free -h

# Disk usage
df -h

# Processes
htop  # or: top
```

---

## 🔧 Quản Lý Application

### Restart Services:

```bash
# Restart application
sudo systemctl restart fbposter

# Restart Nginx
sudo systemctl restart nginx

# Restart both
sudo systemctl restart fbposter nginx
```

### Stop/Start Services:

```bash
# Stop application
sudo systemctl stop fbposter

# Start application
sudo systemctl start fbposter
```

### View Real-time Logs:

```bash
# Follow error logs
tail -f ~/facebook-auto-poster/logs/gunicorn-error.log

# Follow access logs
tail -f ~/facebook-auto-poster/logs/gunicorn-access.log
```

---

## 🔄 Update Application

Khi có code mới:

```bash
# SSH to VPS
ssh root@103.15.222.69

# Go to project
cd ~/facebook-auto-poster

# Activate venv
source venv/bin/activate

# Pull new code (if using git)
git pull origin main

# Or upload new files from local:
# scp -r "local/path" root@103.15.222.69:~/facebook-auto-poster/

# Update dependencies (if changed)
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart application
sudo systemctl restart fbposter

# Check status
sudo systemctl status fbposter
```

---

## 💾 Backup

### Create Backup Script:

```bash
nano ~/backup.sh
```

**Paste:**

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$HOME/backups"
PROJECT_DIR="$HOME/facebook-auto-poster"

mkdir -p $BACKUP_DIR

# Backup database
cp $PROJECT_DIR/db.sqlite3 $BACKUP_DIR/db_$DATE.sqlite3

# Backup media
tar -czf $BACKUP_DIR/media_$DATE.tar.gz $PROJECT_DIR/media/

# Keep only last 7 days
find $BACKUP_DIR -name "*.sqlite3" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

**Make executable:**
```bash
chmod +x ~/backup.sh
```

**Manual backup:**
```bash
~/backup.sh
```

**Auto backup (cron):**
```bash
crontab -e

# Add this line (backup daily at 2 AM):
0 2 * * * /root/backup.sh >> /root/backup.log 2>&1
```

---

## 🐛 Troubleshooting

### Lỗi: Permission denied

```bash
sudo chmod -R 755 ~/facebook-auto-poster
sudo chmod -R 777 ~/facebook-auto-poster/media
sudo chown -R root:root ~/facebook-auto-poster
```

### Lỗi: Cannot find module

```bash
cd ~/facebook-auto-poster
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart fbposter
```

### Lỗi: Database locked

```bash
# Stop services
sudo systemctl stop fbposter

# Wait a moment
sleep 5

# Start again
sudo systemctl start fbposter
```

### Lỗi: Playwright browser not found

```bash
source venv/bin/activate
playwright install chromium
playwright install-deps chromium
sudo systemctl restart fbposter
```

### Lỗi: 502 Bad Gateway (Nginx)

```bash
# Check if Gunicorn is running
sudo systemctl status fbposter

# Check socket file exists
ls -l ~/facebook-auto-poster/fbposter.sock

# Restart both
sudo systemctl restart fbposter nginx
```

### Lỗi: Out of memory

```bash
# Create swap file
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Verify
free -h
```

---

## 🔒 Security Recommendations

### 1. Change SSH Port (Optional)

```bash
sudo nano /etc/ssh/sshd_config

# Change: Port 22 → Port 2222
# Save and exit

sudo systemctl restart sshd
sudo ufw allow 2222/tcp
```

### 2. Disable Root Login (After creating user)

```bash
sudo nano /etc/ssh/sshd_config

# Set: PermitRootLogin no
# Save and exit

sudo systemctl restart sshd
```

### 3. Install Fail2Ban

```bash
sudo apt install -y fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### 4. Regular Updates

```bash
# Check for updates weekly
sudo apt update
sudo apt list --upgradable

# Upgrade
sudo apt upgrade -y
```

---

## 📝 Important Commands Cheat Sheet

```bash
# Check status
sudo systemctl status fbposter
sudo systemctl status nginx

# Restart services
sudo systemctl restart fbposter
sudo systemctl restart nginx

# View logs
tail -f ~/facebook-auto-poster/logs/gunicorn-error.log
tail -f /var/log/nginx/error.log

# Check ports
sudo netstat -tulpn | grep :80
sudo netstat -tulpn | grep gunicorn

# Check firewall
sudo ufw status

# Check disk space
df -h

# Check memory
free -h

# Backup
~/backup.sh

# Update code
cd ~/facebook-auto-poster
source venv/bin/activate
git pull
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart fbposter
```

---

## 🎯 URL Access

| Service | URL |
|---------|-----|
| Homepage | http://103.15.222.69/ |
| Admin Panel | http://103.15.222.69/admin/ |
| Login | http://103.15.222.69/login/ |
| Dashboard | http://103.15.222.69/dashboard/ |

---

## 📞 Support

Nếu gặp vấn đề:

1. Check logs: `tail -f ~/facebook-auto-poster/logs/gunicorn-error.log`
2. Check service status: `sudo systemctl status fbposter`
3. Restart services: `sudo systemctl restart fbposter nginx`
4. Check firewall: `sudo ufw status`

---

## ✅ Completion Checklist

- [ ] Python 3.11+ installed
- [ ] System dependencies installed
- [ ] Project uploaded to VPS
- [ ] Virtual environment created
- [ ] Python packages installed
- [ ] Playwright browsers installed
- [ ] .env file configured
- [ ] Database migrated
- [ ] Superuser created
- [ ] Static files collected
- [ ] Gunicorn service running
- [ ] Nginx configured and running
- [ ] Firewall configured
- [ ] Can access http://103.15.222.69/
- [ ] Can login to admin panel
- [ ] Backup script created

---

**🎉 Chúc mừng! Application đã sẵn sàng chạy 24/7 trên VPS!**

**Next Steps:**
1. ✅ Login vào admin panel
2. ✅ Thêm Facebook accounts
3. ✅ Thêm Facebook groups
4. ✅ Tạo posts
5. ✅ Bắt đầu đăng bài!

**Optional:**
- Setup SSL certificate (Let's Encrypt)
- Configure domain name
- Setup monitoring
- Configure auto-restart on failure

