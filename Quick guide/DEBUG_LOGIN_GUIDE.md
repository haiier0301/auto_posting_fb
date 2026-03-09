# 🔍 Hướng Dẫn Kiểm Tra và Debug Lỗi Đăng Nhập

## 1. Chạy Test Đăng Nhập

```bash
cd "/Users/nguyenhai/Documents/Automation Posting"
python test_login.py
```

Script này sẽ:
- ✅ Test đăng nhập với tài khoản đầu tiên trong database
- ✅ Hiển thị chi tiết từng bước với emoji rõ ràng
- ✅ Tự động chụp screenshot nếu lỗi
- ✅ Lưu cookies nếu đăng nhập thành công

---

## 2. Các Log Để Theo Dõi

### Khi Kiểm Tra Đăng Nhập (`is_logged_in`)

```
🔍 Kiểm tra đăng nhập - URL hiện tại: https://www.facebook.com/
🔍 Đang thử 5 selectors...
   [1/5] Thử selector: svg[aria-label="Trang cá nhân của bạn"]
   ✗ Không tìm thấy với selector này
   [2/5] Thử selector: [aria-label="Cài đặt và kiểm soát tài khoản"]
✅ Đã đăng nhập - tìm thấy với selector: [aria-label="Cài đặt và kiểm soát tài khoản"]
```

### Khi Đăng Nhập (`login`)

```
🔍 Đang tìm input email...
✓ Tìm thấy element với selector: input[name="email"]
✅ Tìm thấy ô email, đang nhập...

🔍 Đang tìm input password...
✓ Tìm thấy element với selector: input[name="pass"]
✅ Tìm thấy ô password, đang nhập...

🔍 Đang tìm nút đăng nhập...
✓ Tìm thấy element với selector: button[name="login"]
✅ Tìm thấy nút đăng nhập, đang click...
```

---

## 3. Các Lỗi Thường Gặp và Cách Khắc Phục

### ❌ Lỗi: "Không tìm thấy ô nhập email"

**Nguyên nhân:** Facebook thay đổi selector của input email

**Cách khắc phục:**

1. Mở Chrome/Edge, vào https://www.facebook.com/
2. Bấm F12 để mở DevTools
3. Click vào nút "Select element" (hoặc Ctrl+Shift+C)
4. Click vào ô nhập email
5. Xem thuộc tính của element (name, id, aria-label...)
6. Cập nhật selector trong Django Admin:
   - Vào `/admin/core/facebookconfig/`
   - Tìm key: `email_input`
   - Thêm selector mới vào đầu list

### ❌ Lỗi: "Không tìm thấy element nào - chưa đăng nhập"

**Nguyên nhân:** Các selector kiểm tra đăng nhập không còn chính xác

**Cách khắc phục:**

1. Đăng nhập thủ công vào Facebook trên trình duyệt
2. Mở DevTools (F12)
3. Tìm các element CHẮC CHẮN chỉ xuất hiện khi đã đăng nhập:
   - Icon profile/avatar
   - Menu account settings
   - Navigation bar
4. Copy selector của các element đó
5. Cập nhật trong Django Admin:
   - Vào `/admin/core/facebookconfig/`
   - Tìm key: `logged_in_check`
   - Thêm selector mới vào đầu list

### ❌ Lỗi: "Tài khoản bị checkpoint, cần verify"

**Nguyên nhân:** Facebook yêu cầu verify (OTP, nhận diện ảnh, ...)

**Cách khắc phục:**

1. Đăng nhập thủ công vào Facebook bằng trình duyệt thường
2. Hoàn thành các bước verify của Facebook
3. Sau khi account hoạt động bình thường, thử lại

### ❌ Lỗi: "Đăng nhập thất bại, kiểm tra email/password"

**Có thể là:**
- ❌ Sai email/password
- ❌ Facebook chặn do đăng nhập từ IP lạ
- ❌ Facebook yêu cầu verify nhưng không redirect đến /checkpoint

**Cách khắc phục:**

1. Kiểm tra lại email/password trong database
2. Xem screenshot `debug_login_failed.png` để biết trang nào đang hiển thị
3. Thử đăng nhập thủ công trên trình duyệt thường để verify account

---

## 4. Cập Nhật Selectors Qua Django Admin

### Bước 1: Vào trang admin

```
http://127.0.0.1:8000/admin/core/facebookconfig/
```

### Bước 2: Chọn config cần sửa

Các key quan trọng:
- `email_input` - Ô nhập email
- `password_input` - Ô nhập password
- `login_button` - Nút đăng nhập
- `logged_in_check` - Kiểm tra đã đăng nhập

### Bước 3: Sửa JSON selectors

Format JSON array:
```json
[
  "selector-moi-nhat",
  "selector-backup-1",
  "selector-backup-2",
  "selector-cu"
]
```

**Lưu ý:** Hệ thống sẽ thử tuần tự từ trên xuống dưới.

---

## 5. Các Selector Hiện Tại

### Default Selectors (nếu chưa có trong DB)

**Email Input:**
```
input[name="email"]
```

**Password Input:**
```
input[name="pass"]
```

**Login Button:**
```
button[name="login"]
```

**Logged In Check:**
```
svg[aria-label="Trang cá nhân của bạn"]
[aria-label="Cài đặt và kiểm soát tài khoản"]
[aria-label*="Account"]
[aria-label*="Profile"]
div[role="navigation"]
```

---

## 6. Tìm Selector Mới Trên Facebook

### Cách 1: Dùng DevTools Inspector

1. Mở https://www.facebook.com/ trong Chrome
2. Bấm F12 → Tab "Elements"
3. Bấm Ctrl+Shift+C (hoặc icon mũi tên góc trái)
4. Click vào element cần tìm
5. Bấm phải vào HTML → Copy → Copy selector

### Cách 2: Dùng Console

Mở Console (F12 → Tab Console) và test selector:

```javascript
// Test 1 selector
document.querySelector('input[name="email"]')

// Test nhiều selectors
[
  'input[name="email"]',
  '#email',
  '[type="email"]'
].forEach(selector => {
  const el = document.querySelector(selector);
  console.log(selector, el ? '✅ Found' : '❌ Not found');
});
```

---

## 7. Tips Debug Nâng Cao

### Chạy với Headless = False

Trong file `.env`:
```
PLAYWRIGHT_HEADLESS=false
```

Điều này sẽ hiển thị trình duyệt, giúp bạn thấy chính xác điều gì đang xảy ra.

### Tăng Timeout

Nếu mạng chậm, tăng timeout trong `settings.py`:
```python
PLAYWRIGHT_TIMEOUT = 60000  # 60 giây
```

### Xem Full Error Trace

Trong file `test_login.py`, error sẽ được print đầy đủ:
```python
import traceback
traceback.print_exc()
```

---

## 8. Khi Nào Cần Seed Lại Config

Nếu bạn muốn reset về selectors mặc định:

```bash
cd "/Users/nguyenhai/Documents/Automation Posting"
python manage.py seed_facebook_config
```

**Lưu ý:** Lệnh này sẽ overwrite config hiện tại!

---

## 9. Checklist Debug

- [ ] Chạy `python test_login.py` để xem log chi tiết
- [ ] Kiểm tra screenshot `debug_login_failed.png` nếu có
- [ ] Xem URL hiện tại trong log (có chứa 'login', 'checkpoint'?)
- [ ] Test selectors trên DevTools của browser thường
- [ ] Cập nhật selectors mới trong Django Admin
- [ ] Thử lại với `python test_login.py`
- [ ] Nếu vẫn lỗi, đăng nhập thủ công và verify account

---

## 10. Liên Hệ & Hỗ Trợ

Nếu vẫn gặp vấn đề:
1. Copy toàn bộ log từ terminal
2. Chụp screenshot `debug_login_failed.png`
3. Ghi lại các bước đã thử

**Chúc may mắn! 🍀**

