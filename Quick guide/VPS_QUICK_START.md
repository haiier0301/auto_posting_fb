# ⚡ VPS Quick Start - 5 Phút Setup

## 🎯 Cấu Hình Tối Thiểu

```
✅ Khuyến nghị:  2 CPU, 2GB RAM, 20GB SSD
⚠️  Tối thiểu:   1 CPU, 1GB RAM, 10GB SSD
🚀 Tối ưu:       4 CPU, 4GB RAM, 40GB SSD

OS: Ubuntu 22.04 LTS
Chi phí: $5-12/tháng
```

---

## 🚀 Cài Đặt Tự Động (1 Lệnh)

### Bước 1: SSH vào VPS

```bash
ssh root@your-vps-ip
# Hoặc: ssh username@your-vps-ip
```

### Bước 2: Upload project lên VPS

**Từ máy local:**
```bash
scp -r "/Users/nguyenhai/Documents/Automation Posting" username@vps-ip:~/facebook-auto-poster
```

### Bước 3: SSH vào VPS và chạy script

```bash
ssh username@vps-ip
cd ~/facebook-auto-poster
bash vps_install.sh
```

**Script sẽ tự động:**
1. ✅ Update system
2. ✅ Install Python 3.11+
3. ✅ Install dependencies (50+ packages)
4. ✅ Setup virtual environment
5. ✅ Install Playwright + browsers
6. ✅ Configure `.env` file
7. ✅ Migrate database
8. ✅ Create superuser
9. ✅ Setup Gunicorn service
10. ✅ Configure Nginx
11. ✅ Setup firewall
12. ✅ Create backup script

**Thời gian:** ~10-15 phút

---

## 🛠️ Cài Đặt Thủ Công (Từng Bước)

### 1. Cài Python & Dependencies (2 phút)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Install system deps
sudo apt install -y build-essential libssl-dev libffi-dev \
    libjpeg-dev libpng-dev sqlite3 git nginx
```

### 2. Upload & Setup Project (2 phút)

```bash
# Tạo thư mục
mkdir -p ~/apps && cd ~/apps

# Upload từ local (chạy trên máy local)
# scp -r "path/to/project" user@vps:~/apps/facebook-auto-poster

# Hoặc clone từ git
git clone your-repo-url facebook-auto-poster
cd facebook-auto-poster

# Create venv
python3 -m venv venv
source venv/bin/activate

# Install deps
pip install -r requirements.txt
playwright install chromium
```

### 3. Configure & Migrate (1 phút)

```bash
# Create .env
cp .env.example .env
nano .env  # Edit: ALLOWED_HOSTS, PLAYWRIGHT_HEADLESS=True

# Migrate
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### 4. Setup Services (2 phút)

**Create Gunicorn service:**
```bash
sudo nano /etc/systemd/system/fbposter.service
```

```ini
[Unit]
Description=FB Auto Poster
After=network.target

[Service]
User=your-username
WorkingDirectory=/home/your-username/apps/facebook-auto-poster
Environment="PATH=/home/your-username/apps/facebook-auto-poster/venv/bin"
ExecStart=/home/your-username/apps/facebook-auto-poster/venv/bin/gunicorn \
    --workers 2 \
    --bind unix:/home/your-username/apps/facebook-auto-poster/fbposter.sock \
    facebook_auto_poster.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl start fbposter
sudo systemctl enable fbposter
```

**Configure Nginx:**
```bash
sudo nano /etc/nginx/sites-available/fbposter
```

```nginx
server {
    listen 80;
    server_name your-vps-ip;
    
    location / {
        proxy_pass http://unix:/home/username/apps/facebook-auto-poster/fbposter.sock;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/fbposter /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

**Open firewall:**
```bash
sudo ufw allow 80/tcp
sudo ufw enable
```

---

## ✅ Kiểm Tra

```bash
# Check services
sudo systemctl status fbposter
sudo systemctl status nginx

# Check logs
tail -f ~/apps/facebook-auto-poster/logs/gunicorn-error.log

# Truy cập
# http://your-vps-ip/
```

---

## 📝 Quản Lý

### Restart Application
```bash
sudo systemctl restart fbposter
```

### View Logs
```bash
tail -f ~/apps/facebook-auto-poster/logs/gunicorn-error.log
```

### Update Code
```bash
cd ~/apps/facebook-auto-poster
git pull
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart fbposter
```

### Backup
```bash
# Manual backup
cp db.sqlite3 db_backup_$(date +%Y%m%d).sqlite3

# Auto backup (crontab -e)
0 2 * * * cp ~/apps/facebook-auto-poster/db.sqlite3 ~/backups/db_$(date +\%Y\%m\%d).sqlite3
```

---

## 🔒 Security Checklist

- [ ] `.env` có `DEBUG=False`
- [ ] `.env` có `PLAYWRIGHT_HEADLESS=True`
- [ ] Firewall enabled (`sudo ufw status`)
- [ ] Root login disabled
- [ ] SSL certificate (nếu có domain)
- [ ] Regular backups setup
- [ ] Strong superuser password

---

## 🐛 Common Issues

### Cannot connect to display
```bash
# In .env
PLAYWRIGHT_HEADLESS=True
```

### Out of memory
```bash
# Create swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Permission denied
```bash
sudo chown -R $USER:$USER ~/apps/facebook-auto-poster
chmod -R 755 ~/apps/facebook-auto-poster
```

### Playwright browser not found
```bash
source venv/bin/activate
playwright install chromium
playwright install-deps chromium
```

---

## 💰 Chi Phí

| Provider | Config | Giá |
|----------|--------|-----|
| DigitalOcean | 2GB RAM | $12/tháng |
| Vultr | 1GB RAM | $6/tháng |
| VPS VN | 2GB RAM | 150-300k VNĐ/tháng |

---

## 📊 Performance

**Load time:** ~2 seconds  
**Memory usage:** 200-400 MB  
**Concurrent users:** 10-50  
**Posts per day:** Unlimited  

---

## 🎯 Next Steps

1. ✅ Access: `http://your-vps-ip/`
2. ✅ Login admin: `http://your-vps-ip/admin/`
3. ✅ Add Facebook accounts
4. ✅ Add groups
5. ✅ Create posts
6. ✅ Start posting!

**Setup SSL:**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

---

## 📚 Full Documentation

Chi tiết đầy đủ: `VPS_SETUP_GUIDE.md`

---

**Total setup time: ~10-15 phút với script tự động! ⚡**

