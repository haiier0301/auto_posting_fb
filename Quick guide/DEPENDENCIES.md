# 📦 Dependencies - Facebook Auto Poster

## 🎯 Tổng Quan

Project này sử dụng **6 dependencies chính** để xây dựng ứng dụng tự động đăng bài lên Facebook.

---

## 📋 Danh Sách Dependencies

### 1. **Django** (>=4.2, <5.0)
```
Django>=4.2,<5.0
```

**Mục đích:** Web framework chính cho backend

**Sử dụng cho:**
- ✅ Web server và URL routing
- ✅ Database ORM (SQLite)
- ✅ Admin panel quản lý
- ✅ User authentication
- ✅ Template rendering
- ✅ Form handling

**Tại sao chọn Django 4.2?**
- LTS (Long Term Support) version
- Stable và production-ready
- Có async support
- Django <5.0 để tránh breaking changes

---

### 2. **Playwright** (>=1.40.0)
```
playwright>=1.40.0
```

**Mục đích:** Browser automation - Tự động hóa trình duyệt

**Sử dụng cho:**
- ✅ Đăng nhập Facebook
- ✅ Navigate tới groups
- ✅ Điền form và nhập content
- ✅ Upload ảnh
- ✅ Click nút "Post"
- ✅ Handle file chooser
- ✅ Screenshot khi lỗi

**Tính năng đặc biệt:**
- Auto-waiting (không cần sleep thủ công)
- Network idle detection
- FileChooser API (upload tự động không popup)
- Multiple browser support (Chromium, Firefox, WebKit)
- Headless mode

**Cài đặt thêm:**
```bash
# Sau khi pip install playwright
python -m playwright install chromium
```

---

### 3. **python-dotenv** (>=1.0.0)
```
python-dotenv>=1.0.0
```

**Mục đích:** Load environment variables từ file `.env`

**Sử dụng cho:**
- ✅ `SECRET_KEY` - Django secret key
- ✅ `DEBUG` - Debug mode on/off
- ✅ `ALLOWED_HOSTS` - Allowed hosts
- ✅ `ENCRYPTION_KEY` - Password encryption key
- ✅ `PLAYWRIGHT_HEADLESS` - Headless mode
- ✅ `PLAYWRIGHT_TIMEOUT` - Browser timeout

**Ví dụ `.env`:**
```bash
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
ENCRYPTION_KEY=your-32-char-encryption-key
PLAYWRIGHT_HEADLESS=False
PLAYWRIGHT_TIMEOUT=60000
```

---

### 4. **Pillow** (>=10.0.0)
```
Pillow>=10.0.0
```

**Mục đích:** Image processing library

**Sử dụng cho:**
- ✅ Validate image files
- ✅ Resize images nếu cần
- ✅ Convert image formats
- ✅ Get image dimensions
- ✅ Optimize images before upload

**Supported formats:**
- JPEG, PNG, GIF, WebP, BMP, TIFF

**Example usage:**
```python
from PIL import Image

# Open and validate
img = Image.open('photo.jpg')
print(f"Size: {img.size}")
print(f"Format: {img.format}")

# Resize if too large
if img.width > 1920:
    img.thumbnail((1920, 1080))
    img.save('photo_resized.jpg')
```

---

### 5. **cryptography** (>=41.0.0)
```
cryptography>=41.0.0
```

**Mục đích:** Mã hóa password và dữ liệu nhạy cảm

**Sử dụng cho:**
- ✅ Encrypt password trước khi lưu database
- ✅ Decrypt password khi cần dùng
- ✅ Sử dụng Fernet (symmetric encryption)

**Cách hoạt động:**
```python
from cryptography.fernet import Fernet

# Generate key (một lần)
key = Fernet.generate_key()

# Encrypt
f = Fernet(key)
encrypted = f.encrypt(b"my_password")

# Decrypt
decrypted = f.decrypt(encrypted)
```

**Trong project:**
```python
# core/utils.py
def encrypt_password(password):
    key = get_encryption_key()
    f = Fernet(key)
    return f.encrypt(password.encode()).decode()

def decrypt_password(encrypted_password):
    key = get_encryption_key()
    f = Fernet(key)
    return f.decrypt(encrypted_password.encode()).decode()
```

---

### 6. **asgiref** (>=3.7.0)
```
asgiref>=3.7.0
```

**Mục đích:** ASGI utilities - Giúp Django ORM hoạt động trong async context

**Sử dụng cho:**
- ✅ `sync_to_async` - Wrap Django ORM calls trong async functions
- ✅ Bridge giữa sync code (Django) và async code (Playwright)

**Tại sao cần?**
Django ORM là **synchronous**, nhưng Playwright là **asynchronous**. Không thể gọi trực tiếp Django ORM từ async function → Cần `sync_to_async`!

**Example usage:**
```python
from asgiref.sync import sync_to_async

# Django ORM call trong async function
async def get_account():
    # ❌ SAI: Gọi trực tiếp
    # account = FacebookAccount.objects.get(id=1)  # Error!
    
    # ✅ ĐÚNG: Wrap bằng sync_to_async
    account = await sync_to_async(
        FacebookAccount.objects.get
    )(id=1)
    
    return account

# Hoặc dùng decorator
@sync_to_async
def get_account_sync(account_id):
    return FacebookAccount.objects.get(id=account_id)

async def main():
    account = await get_account_sync(1)
```

**Trong project:**
- `core/utils.py`: `get_facebook_selector_async()`
- `automation/facebook_poster.py`: `account.save()`, `get_account()`

---

## 📊 Version Requirements

| Package | Minimum Version | Current Stable | Why? |
|---------|----------------|----------------|------|
| Django | 4.2 | 5.1 | LTS version, async support |
| playwright | 1.40.0 | 1.48+ | FileChooser API, stable |
| python-dotenv | 1.0.0 | 1.0.1 | Stable, no breaking changes |
| Pillow | 10.0.0 | 10.4+ | Python 3.11+ support |
| cryptography | 41.0.0 | 43.0+ | Security updates |
| asgiref | 3.7.0 | 3.8+ | Django 4.2 compatible |

---

## 🚀 Cài Đặt

### Cách 1: Pip (Recommended)
```bash
cd "/Users/nguyenhai/Documents/Automation Posting"

# Install tất cả dependencies
pip install -r requirements.txt

# Install Playwright browsers
python -m playwright install chromium
```

### Cách 2: Từng package
```bash
pip install Django>=4.2,<5.0
pip install playwright>=1.40.0
pip install python-dotenv>=1.0.0
pip install Pillow>=10.0.0
pip install cryptography>=41.0.0
pip install asgiref>=3.7.0

python -m playwright install chromium
```

### Cách 3: Virtual Environment (Best Practice)
```bash
# Create venv
python3 -m venv venv

# Activate
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Install
pip install -r requirements.txt
python -m playwright install chromium
```

---

## 🔍 Verify Installation

```bash
# Check versions
pip list | grep -E "Django|playwright|python-dotenv|Pillow|cryptography|asgiref"

# Expected output:
# Django                 4.2.x
# playwright             1.40.x
# python-dotenv          1.0.x
# Pillow                 10.x.x
# cryptography           41.x.x
# asgiref                3.7.x
```

### Test imports:
```python
# test_imports.py
import django
import playwright
import dotenv
from PIL import Image
from cryptography.fernet import Fernet
from asgiref.sync import sync_to_async

print("✅ All imports successful!")
print(f"Django: {django.VERSION}")
print(f"Playwright: {playwright.__version__}")
```

---

## 📦 Package Sizes

| Package | Size | Dependencies |
|---------|------|--------------|
| Django | ~10 MB | sqlparse, asgiref |
| playwright | ~200 MB | greenlet, pyee |
| python-dotenv | <100 KB | None |
| Pillow | ~3 MB | None |
| cryptography | ~2 MB | cffi |
| asgiref | <100 KB | None |
| **TOTAL** | **~215 MB** | |

**Note:** Playwright browsers (Chromium) chiếm ~200 MB nữa!

---

## 🔄 Update Dependencies

### Check outdated packages:
```bash
pip list --outdated
```

### Update all:
```bash
pip install --upgrade -r requirements.txt
```

### Update specific:
```bash
pip install --upgrade Django
pip install --upgrade playwright
```

**⚠️ Lưu ý:** Test kỹ sau khi update!

---

## 🛠️ Troubleshooting

### 1. Playwright browsers không được cài
```bash
# Re-install browsers
python -m playwright install --force chromium

# Check browser path
python -m playwright install --help
```

### 2. Pillow không build được
```bash
# macOS: Install dependencies
brew install libjpeg libpng

# Ubuntu/Debian
sudo apt-get install libjpeg-dev libpng-dev
```

### 3. Cryptography compile lỗi
```bash
# macOS
brew install openssl
pip install cryptography

# Ubuntu/Debian
sudo apt-get install build-essential libssl-dev libffi-dev python3-dev
```

### 4. asgiref conflict với Django
```bash
# Django 4.2 yêu cầu asgiref >=3.6.0, <4
# Nếu lỗi, cài đúng version:
pip install "asgiref>=3.7.0,<4"
```

---

## 📈 Performance Impact

| Package | Load Time | Memory Usage |
|---------|-----------|--------------|
| Django | ~0.5s | ~50 MB |
| playwright | ~1s | ~100 MB |
| Others | <0.1s | <10 MB |

**Startup time:** ~2 seconds  
**Memory usage:** ~200-300 MB (với browser)

---

## 🔒 Security

### Các package có security updates thường xuyên:

1. **Django** - Check: https://www.djangoproject.com/weblog/
2. **cryptography** - Check: https://cryptography.io/en/latest/changelog/
3. **Pillow** - Check: https://pillow.readthedocs.io/en/stable/releasenotes/

### Best practices:

```bash
# Check security vulnerabilities
pip install safety
safety check

# Update security patches
pip install --upgrade Django cryptography Pillow
```

---

## 📚 Documentation Links

- [Django](https://docs.djangoproject.com/)
- [Playwright Python](https://playwright.dev/python/)
- [python-dotenv](https://saurabh-kumar.com/python-dotenv/)
- [Pillow](https://pillow.readthedocs.io/)
- [cryptography](https://cryptography.io/)
- [asgiref](https://github.com/django/asgiref)

---

## ✅ Summary

### Core Stack:
```
Backend:    Django 4.2+
Automation: Playwright 1.40+
Database:   SQLite (built-in)
Language:   Python 3.11+
```

### Key Features Enabled:
- ✅ Web application với admin panel
- ✅ Browser automation headless/headed
- ✅ Password encryption
- ✅ Image processing
- ✅ Async/sync bridge
- ✅ Environment config

**Tất cả dependencies đều là production-ready và được maintain tích cực!** 🎉

