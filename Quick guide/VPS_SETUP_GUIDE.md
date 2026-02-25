# 🖥️ Hướng Dẫn Cài Đặt Trên VPS

## 📊 Cấu Hình VPS Tối Thiểu

### ✅ Recommended (Khuyến nghị)
```
CPU:     2 cores
RAM:     2 GB
Storage: 20 GB SSD
OS:      Ubuntu 22.04 LTS
Network: 100 Mbps
```

### ⚠️ Minimum (Tối thiểu - có thể chậm)
```
CPU:     1 core
RAM:     1 GB
Storage: 10 GB
OS:      Ubuntu 20.04+
Network: 50 Mbps
```

### 🚀 Optimal (Tối ưu - nhiều accounts)
```
CPU:     4 cores
RAM:     4 GB
Storage: 40 GB SSD
OS:      Ubuntu 22.04 LTS
Network: 200 Mbps
```

---

## 💰 Chi Phí Ước Tính

| VPS Provider | Cấu hình | Giá/tháng |
|-------------|----------|-----------|
| DigitalOcean | 2 CPU, 2GB RAM | $12/tháng |
| Vultr | 1 CPU, 1GB RAM | $6/tháng |
| Linode | 2 CPU, 2GB RAM | $12/tháng |
| AWS Lightsail | 1 CPU, 1GB RAM | $5/tháng |
| VPS Việt Nam | 2 CPU, 2GB RAM | 150k-300k VNĐ/tháng |

---

## 📋 Các Bước Cài Đặt

### BƯỚC 1: Chuẩn Bị VPS

#### 1.1. Mua VPS và SSH vào

```bash
# SSH vào VPS
ssh root@your-vps-ip

# Hoặc với user khác
ssh username@your-vps-ip
```

#### 1.2. Update hệ thống

```bash
# Update package list
sudo apt update

# Upgrade packages
sudo apt upgrade -y

# Install essential tools
sudo apt install -y git curl wget vim nano htop
```

---

### BƯỚC 2: Cài Đặt Python 3.11+

```bash
# Check Python version hiện tại
python3 --version

# Nếu < 3.11, cài Python 3.11
sudo apt install -y software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# Set Python 3.11 làm default (optional)
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1

# Install pip
sudo apt install -y python3-pip

# Verify
python3 --version  # Should be 3.11+
pip3 --version
```

---

### BƯỚC 3: Cài Đặt System Dependencies

```bash
# Build tools
sudo apt install -y build-essential

# SSL/TLS libraries (cho cryptography)
sudo apt install -y libssl-dev libffi-dev

# Image libraries (cho Pillow)
sudo apt install -y libjpeg-dev libpng-dev zlib1g-dev

# SQLite3 (nếu chưa có)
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

---

### BƯỚC 4: Tạo User cho Application

```bash
# Tạo user mới (không dùng root)
sudo adduser fbposter
sudo usermod -aG sudo fbposter

# Switch sang user mới
su - fbposter

# Tạo thư mục project
mkdir -p ~/apps
cd ~/apps
```

---

### BƯỚC 5: Clone Project

```bash
# Clone từ GitHub (nếu có)
git clone https://github.com/yourusername/facebook-auto-poster.git
cd facebook-auto-poster

# Hoặc upload từ local
# Dùng scp từ máy local:
# scp -r "/Users/nguyenhai/Documents/Automation Posting" fbposter@your-vps-ip:~/apps/
```

---

### BƯỚC 6: Setup Python Virtual Environment

```bash
# Tạo virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate

# Verify
which python  # Should point to venv/bin/python
```

---

### BƯỚC 7: Install Python Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Verify installations
pip list
```

---

### BƯỚC 8: Cấu Hình Environment Variables

```bash
# Copy .env example
cp .env.example .env

# Edit .env
nano .env
```

**Nội dung `.env` cho VPS:**

```bash
# Django Settings
SECRET_KEY=your-very-long-random-secret-key-here
DEBUG=False  # QUAN TRỌNG: False trên production!
ALLOWED_HOSTS=your-vps-ip,yourdomain.com

# Encryption
ENCRYPTION_KEY=your-32-character-encryption-key

# Playwright Settings
PLAYWRIGHT_HEADLESS=True  # MUST be True trên VPS (không có display)
PLAYWRIGHT_TIMEOUT=60000

# Database (SQLite - default)
DATABASE_PATH=/home/fbposter/apps/facebook-auto-poster/db.sqlite3

# Media
MEDIA_ROOT=/home/fbposter/apps/facebook-auto-poster/media
```

**Generate SECRET_KEY:**
```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

### BƯỚC 9: Setup Database

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
# Username: admin
# Email: admin@example.com
# Password: [your-secure-password]

# Collect static files
python manage.py collectstatic --noinput

# Seed Facebook config (optional)
python manage.py seed_facebook_config
```

---

### BƯỚC 10: Test Chạy Development Server

```bash
# Test chạy
python manage.py runserver 0.0.0.0:8000

# Truy cập từ browser:
# http://your-vps-ip:8000
```

**Nếu không truy cập được, mở firewall:**
```bash
sudo ufw allow 8000/tcp
sudo ufw enable
sudo ufw status
```

---

### BƯỚC 11: Setup Production Server (Gunicorn + Nginx)

#### 11.1. Install Gunicorn

```bash
pip install gunicorn
```

**Test Gunicorn:**
```bash
gunicorn facebook_auto_poster.wsgi:application --bind 0.0.0.0:8000
```

#### 11.2. Create Gunicorn Service

```bash
sudo nano /etc/systemd/system/fbposter.service
```

**Nội dung:**
```ini
[Unit]
Description=Facebook Auto Poster Gunicorn Service
After=network.target

[Service]
Type=notify
User=fbposter
Group=fbposter
WorkingDirectory=/home/fbposter/apps/facebook-auto-poster
Environment="PATH=/home/fbposter/apps/facebook-auto-poster/venv/bin"
ExecStart=/home/fbposter/apps/facebook-auto-poster/venv/bin/gunicorn \
    --workers 2 \
    --bind unix:/home/fbposter/apps/facebook-auto-poster/fbposter.sock \
    --timeout 120 \
    --access-logfile /home/fbposter/apps/facebook-auto-poster/logs/gunicorn-access.log \
    --error-logfile /home/fbposter/apps/facebook-auto-poster/logs/gunicorn-error.log \
    facebook_auto_poster.wsgi:application

[Install]
WantedBy=multi-user.target
```

**Tạo thư mục logs:**
```bash
mkdir -p ~/apps/facebook-auto-poster/logs
```

**Start service:**
```bash
sudo systemctl start fbposter
sudo systemctl enable fbposter
sudo systemctl status fbposter
```

#### 11.3. Install Nginx

```bash
sudo apt install -y nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/fbposter
```

**Nội dung:**
```nginx
server {
    listen 80;
    server_name your-vps-ip yourdomain.com;

    client_max_body_size 100M;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /home/fbposter/apps/facebook-auto-poster/staticfiles/;
    }

    location /media/ {
        alias /home/fbposter/apps/facebook-auto-poster/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/fbposter/apps/facebook-auto-poster/fbposter.sock;
        proxy_read_timeout 120;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
    }
}
```

**Enable site:**
```bash
# Enable config
sudo ln -s /etc/nginx/sites-available/fbposter /etc/nginx/sites-enabled/

# Test config
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
sudo systemctl enable nginx

# Open firewall
sudo ufw allow 'Nginx Full'
```

**Truy cập:** `http://your-vps-ip/`

---

### BƯỚC 12: Setup SSL (Optional nhưng khuyến nghị)

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate (cần domain name)
sudo certbot --nginx -d yourdomain.com

# Auto-renewal
sudo systemctl status certbot.timer
```

---

## 🔧 Cấu Hình Bổ Sung

### 1. Tăng File Upload Limit

**Nginx:**
```nginx
# In /etc/nginx/nginx.conf
http {
    client_max_body_size 100M;
}
```

**Django:**
```python
# In settings.py
DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100MB
```

### 2. Setup Logs Rotation

```bash
sudo nano /etc/logrotate.d/fbposter
```

```
/home/fbposter/apps/facebook-auto-poster/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    missingok
    sharedscripts
    postrotate
        systemctl reload fbposter
    endscript
}
```

### 3. Setup Backup

```bash
# Create backup script
nano ~/backup.sh
```

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/fbposter/backups"
PROJECT_DIR="/home/fbposter/apps/facebook-auto-poster"

mkdir -p $BACKUP_DIR

# Backup database
cp $PROJECT_DIR/db.sqlite3 $BACKUP_DIR/db_$DATE.sqlite3

# Backup media
tar -czf $BACKUP_DIR/media_$DATE.tar.gz $PROJECT_DIR/media/

# Keep only last 7 days
find $BACKUP_DIR -name "*.sqlite3" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

```bash
chmod +x ~/backup.sh

# Add to crontab (daily backup at 2am)
crontab -e
# Add: 0 2 * * * /home/fbposter/backup.sh
```

---

## 📊 Monitoring & Maintenance

### Check Status

```bash
# Application status
sudo systemctl status fbposter

# Nginx status
sudo systemctl status nginx

# View logs
tail -f ~/apps/facebook-auto-poster/logs/gunicorn-error.log
tail -f /var/log/nginx/error.log

# Check disk space
df -h

# Check memory
free -h

# Check processes
htop
```

### Restart Services

```bash
# Restart application
sudo systemctl restart fbposter

# Restart Nginx
sudo systemctl restart nginx

# Reload application (no downtime)
sudo systemctl reload fbposter
```

---

## 🚨 Troubleshooting

### Lỗi: Cannot connect to display

**Nguyên nhân:** Playwright cần display để chạy browser

**Giải pháp:** Set `PLAYWRIGHT_HEADLESS=True` trong `.env`

```bash
# In .env
PLAYWRIGHT_HEADLESS=True
```

### Lỗi: Browser executable not found

```bash
# Re-install browsers
source venv/bin/activate
playwright install chromium

# Install system dependencies
playwright install-deps chromium
```

### Lỗi: Permission denied

```bash
# Fix permissions
sudo chown -R fbposter:fbposter ~/apps/facebook-auto-poster
chmod -R 755 ~/apps/facebook-auto-poster
chmod -R 777 ~/apps/facebook-auto-poster/media
```

### Lỗi: Out of memory

**Giải pháp 1:** Tạo swap file

```bash
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

**Giải pháp 2:** Giảm số workers Gunicorn

```bash
# In fbposter.service
--workers 1  # Instead of 2
```

---

## 🔒 Security Best Practices

### 1. Firewall Rules

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### 2. Change SSH Port (Optional)

```bash
sudo nano /etc/ssh/sshd_config
# Change: Port 22 → Port 2222

sudo systemctl restart sshd
sudo ufw allow 2222/tcp
```

### 3. Disable Root Login

```bash
sudo nano /etc/ssh/sshd_config
# Set: PermitRootLogin no

sudo systemctl restart sshd
```

### 4. Setup Fail2Ban

```bash
sudo apt install -y fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

---

## 📝 Update Application

```bash
# SSH vào VPS
ssh fbposter@your-vps-ip

# Navigate to project
cd ~/apps/facebook-auto-poster

# Pull latest code
git pull origin main

# Activate venv
source venv/bin/activate

# Update dependencies (if changed)
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart service
sudo systemctl restart fbposter
```

---

## ✅ Checklist Hoàn Chỉnh

- [ ] VPS có đủ cấu hình (2GB RAM+)
- [ ] Ubuntu 22.04 đã cài đặt
- [ ] Python 3.11+ đã cài
- [ ] System dependencies đã cài
- [ ] User `fbposter` đã tạo
- [ ] Project đã clone/upload
- [ ] Virtual environment đã tạo
- [ ] Dependencies đã install
- [ ] Playwright browsers đã cài
- [ ] `.env` đã cấu hình đúng
- [ ] Database đã migrate
- [ ] Superuser đã tạo
- [ ] Static files đã collect
- [ ] Gunicorn service đang chạy
- [ ] Nginx đã cấu hình
- [ ] Firewall đã setup
- [ ] Backup đã setup
- [ ] SSL đã cài (optional)
- [ ] Monitoring đã setup

---

## 🎯 Kết Luận

### Tổng Chi Phí:

- VPS: $5-12/tháng
- Domain: $10-15/năm (optional)
- SSL: Free (Let's Encrypt)
- **TOTAL:** ~$5-12/tháng

### Timeline:

- Setup VPS: 30 phút
- Cài đặt dependencies: 20 phút
- Deploy application: 15 phút
- Configure Nginx: 10 phút
- Testing: 15 phút
- **TOTAL:** ~90 phút

**Sau khi setup xong, application sẽ chạy 24/7 trên VPS!** 🚀

