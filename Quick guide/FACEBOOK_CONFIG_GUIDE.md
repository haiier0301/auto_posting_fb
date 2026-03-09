# 📝 Hướng dẫn cấu hình Facebook Selectors

## 🎯 Tính năng

Khi Facebook thay đổi giao diện (thay đổi HTML/CSS), tool sẽ không tìm thấy elements và không hoạt động. **Facebook Config** cho phép bạn cập nhật CSS selectors mà không cần sửa code!

## ✨ Điểm nổi bật

- ✅ **Multiple fallback selectors**: Thử tuần tự nhiều selectors cho đến khi tìm thấy
- ✅ **Không cần sửa code**: Chỉ cần update trong admin panel
- ✅ **Grouped config**: Nhóm theo chức năng (Login, Posting, etc.)
- ✅ **Seed defaults**: Đã có sẵn config mặc định

## 🚀 Cách sử dụng

### 1. Truy cập Admin Panel

```
http://127.0.0.1:8000/admin/core/facebookconfig/
```

Đăng nhập bằng superuser account.

### 2. Xem danh sách Config

Bạn sẽ thấy các config đã được seed:

| Key | Group | Số Selectors | Trạng thái |
|-----|-------|--------------|------------|
| email_input | Login Elements | ✓ 4 selectors | ✅ Active |
| password_input | Login Elements | ✓ 4 selectors | ✅ Active |
| login_button | Login Elements | ✓ 4 selectors | ✅ Active |
| logged_in_check | Profile Elements | ✓ 4 selectors | ✅ Active |
| post_box_trigger | Posting Elements | ✓ 5 selectors | ✅ Active |
| post_text_area | Posting Elements | ✓ 4 selectors | ✅ Active |
| file_input | Posting Elements | ✓ 2 selectors | ✅ Active |
| post_button | Posting Elements | ✓ 4 selectors | ✅ Active |

### 3. Edit một Config

Click vào config muốn sửa, ví dụ: `post_button`

**Selectors (JSON Array):**
```json
[
  "[aria-label='Post']",
  "[aria-label='Đăng']",
  "div[role='button']:has-text('Post')",
  "div[role='button']:has-text('Đăng')"
]
```

**Cách hoạt động:**
1. Tool sẽ thử selector đầu tiên: `[aria-label='Post']`
2. Nếu không tìm thấy → thử selector thứ 2: `[aria-label='Đăng']`
3. Nếu không tìm thấy → thử selector thứ 3...
4. Cho đến khi tìm thấy hoặc hết selectors

## 🛠️ Khi nào cần update?

### Case 1: Tool báo lỗi "Không tìm thấy ô đăng bài"

Facebook đã thay đổi selector cho post box!

**Cách fix:**
1. Mở Facebook trong browser
2. Click F12 (DevTools)
3. Click icon "Select element" (Ctrl+Shift+C)
4. Click vào ô "Bạn đang nghĩ gì?"
5. DevTools sẽ highlight HTML element
6. Copy selector (Right click → Copy → Copy selector)
7. Vào admin, edit `post_box_trigger`
8. Thêm selector mới vào đầu list JSON

**Ví dụ:**
```json
[
  "div[data-new-attribute='create-post']",  ← Thêm mới vào đầu
  "[aria-label*='Write something']",
  "[aria-label*='What's on your mind']",
  "[role='button'][aria-label*='Create']",
  "div[role='button']:has-text('Write something')"
]
```

### Case 2: Tool không tìm thấy nút "Đăng"

Tương tự, update config `post_button` với selector mới.

### Case 3: Login thất bại

Update configs: `email_input`, `password_input`, `login_button`

## 📋 Danh sách Config Keys

### Login Elements (`group: login`)
- **email_input**: Input để nhập email
- **password_input**: Input để nhập password
- **login_button**: Nút đăng nhập

### Profile Elements (`group: profile`)
- **logged_in_check**: Element để kiểm tra đã login (icon profile)

### Posting Elements (`group: posting`)
- **post_box_trigger**: Ô để click vào khi muốn tạo bài
- **post_text_area**: Text area để nhập nội dung
- **file_input**: Input để upload ảnh
- **post_button**: Nút "Đăng" để post bài

## 🎓 Tips & Best Practices

### 1. Thứ tự Selectors quan trọng

Đặt selector **cụ thể nhất** lên đầu, **chung chung nhất** xuống cuối:

```json
[
  "[data-specific-id='post-button']",     ← Rất cụ thể
  "[aria-label='Post']",                  ← Trung bình
  "button[type='submit']",                ← Chung chung
  "button"                                ← Quá chung (không nên)
]
```

### 2. Sử dụng nhiều loại selectors

- **Attribute selectors**: `[aria-label='...']`, `[data-id='...']`
- **Class selectors**: `.btn-primary`
- **Text selectors**: `:has-text('Post')`
- **Role selectors**: `[role='button']`

### 3. Test trước khi save

1. Copy selector
2. Mở Facebook trong browser
3. Mở Console (F12)
4. Test selector:
   ```javascript
   document.querySelector('[aria-label="Post"]')
   ```
5. Nếu trả về element → selector hợp lệ

### 4. Backup config

Export config trước khi sửa:
1. Vào admin panel
2. Chọn config muốn backup
3. Copy JSON selectors
4. Lưu vào file text

### 5. Tắt config tạm thời

Nếu một selector không hoạt động, thay vì xóa:
- Uncheck "Đang sử dụng" (is_active)
- Tool sẽ skip config này và dùng default

## 🔧 Re-seed Default Config

Nếu muốn reset về config mặc định:

```bash
python manage.py seed_facebook_config
```

Command sẽ update tất cả configs về giá trị mặc định.

## 📊 Monitoring

Khi tool chạy, nó sẽ log selector nào được sử dụng:

```
✓ Tìm thấy element với selector: [aria-label="Post"]
✗ Không tìm thấy với selector: [aria-label="Đăng"]
✓ Tìm thấy element với selector: div[role="button"]:has-text("Post")
```

Theo dõi logs để biết selector nào hoạt động tốt.

## ❓ FAQ

**Q: Tôi có thể thêm config mới không?**
A: Có! Click "Add Facebook Config" trong admin. Nhưng bạn cũng cần update code automation để sử dụng config đó.

**Q: Làm sao biết selector nào đúng?**
A: Dùng DevTools của browser (F12), inspect element, copy selector.

**Q: Config có apply ngay không?**
A: Có! Không cần restart server. Lần chạy tiếp theo sẽ dùng config mới.

**Q: Có thể có bao nhiêu selectors?**
A: Không giới hạn! Nhưng khuyến nghị 3-5 selectors cho mỗi config.

**Q: Tool có cache config không?**
A: Không! Mỗi lần chạy sẽ query DB để lấy config mới nhất.

## 🆘 Troubleshooting

### Lỗi: "Không tìm thấy element với X selectors"

**Nguyên nhân**: Tất cả selectors đều không match.

**Giải pháp**:
1. Mở Facebook, tìm element đúng
2. Copy selector mới
3. Update config trong admin
4. Test lại

### Config không hoạt động

**Checklist**:
- [ ] Config có `is_active = True`?
- [ ] Selectors là JSON array hợp lệ?
- [ ] Key đúng với code? (email_input, post_button, etc.)
- [ ] Selector đúng syntax?

### Cú pháp JSON sai

```json
❌ Sai:
['selector1', "selector2"]  ← Mixed quotes

✅ Đúng:
["selector1", "selector2"]   ← Consistent double quotes
```

---

**🎉 Happy configuring!**

Nếu gặp vấn đề, check logs và update selectors theo hướng dẫn trên.

