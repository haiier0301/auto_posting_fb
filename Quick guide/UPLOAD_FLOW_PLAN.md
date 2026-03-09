# 📸 Plan Upload Ảnh Facebook - Chi Tiết

## 🎯 Mục Tiêu

Click nút "Ảnh/video" → Đợi input file xuất hiện → Upload ảnh → Xong!

---

## 📋 Flow Hoàn Chỉnh (5 Bước)

### **BƯỚC 1: Tìm và Click Nút "Ảnh/video"**

```
🔍 Tìm kiếm với các selectors:
   1. //span//div[@aria-label="Ảnh/video"]  (XPath - user đã test)
   2. [aria-label="Ảnh/video"]              (CSS selector)
   3. [aria-label*="Photo/video"]           (Fallback tiếng Anh)
   4. [aria-label*="Add photo"]             (Fallback khác)

✅ Tìm thấy → Click nút
❌ Không thấy → Fallback sang tìm input file có sẵn
```

**Code:**
```python
photo_button = await self.try_selectors(photo_button_selectors, wait_timeout=5000)

if photo_button:
    await photo_button.click()
    # Tiếp bước 2
else:
    # Fallback: tìm input file có sẵn
    # (Một số page có input file luôn, không cần click)
```

---

### **BƯỚC 2: Đợi Input File Xuất hiện**

```
⏳ Sau khi click, Facebook sẽ:
   - Tạo input file mới trong DOM
   - Hoặc hiện popup file picker
   - Hoặc unhide input file có sẵn

⏰ Đợi tối đa 5 giây
```

**Code:**
```python
await self.random_delay(1, 2)  # Đợi animation

# Đợi input file xuất hiện trong DOM
await self.page.wait_for_selector(
    'input[type="file"]', 
    timeout=5000, 
    state='attached'
)
```

**Tại sao cần đợi?**
- Click nút → JavaScript chạy → DOM thay đổi → Input xuất hiện
- Nếu không đợi → Tìm input cũ → Upload fail!

---

### **BƯỚC 3: Tìm Input File MỚI**

```
🔍 Lấy TẤT CẢ input[type="file"] hiện tại
   ↓
📋 List ra từng input với attributes:
   - accept="..." 
   - multiple (có/không)
   ↓
✅ Chọn input CÓ accept="image/..." 
   (Đây mới là input đúng cho upload ảnh post)
   ↓
⚠️  Nếu không có → Dùng input CUỐI CÙNG
   (Thường input mới nhất là input vừa tạo)
```

**Code:**
```python
all_file_inputs = await self.page.query_selector_all('input[type="file"]')
print(f"Tìm thấy {len(all_file_inputs)} input[type='file']")

file_input = None
for idx, input_elem in enumerate(all_file_inputs):
    accept_attr = await input_elem.get_attribute('accept')
    print(f"Input {idx+1}: accept={accept_attr}")
    
    if accept_attr and 'image' in accept_attr:
        file_input = input_elem  # ✅ Đây là input đúng!
        break

# Fallback: dùng input cuối cùng (mới nhất)
if not file_input and all_file_inputs:
    file_input = all_file_inputs[-1]
```

**Tại sao lấy input cuối cùng?**
- Facebook thường append input mới vào cuối DOM
- Input cũ có thể là cho avatar, cover, etc.
- Input mới nhất = input vừa tạo khi click nút

---

### **BƯỚC 4: Check Multiple và Upload**

```
🔍 Check attribute "multiple"
   ↓
✅ Có multiple → Upload TẤT CẢ ảnh cùng lúc
❌ Không có → Chỉ upload ảnh ĐẦU TIÊN

⚠️  QUAN TRỌNG: File paths phải ABSOLUTE!
```

**Code:**
```python
multiple_attr = await file_input.get_attribute('multiple')

if multiple_attr is not None:
    # Upload hết
    print(f"✅ Upload {len(abs_paths)} ảnh cùng lúc")
    await file_input.set_input_files(abs_paths)
else:
    # Chỉ upload 1
    print(f"⚠️  Chỉ upload ảnh đầu tiên")
    await file_input.set_input_files([abs_paths[0]])
```

**Absolute paths:**
```python
# ❌ SAI
await file_input.set_input_files(['uploads/photo.jpg'])

# ✅ ĐÚNG
await file_input.set_input_files([
    '/Users/user/Documents/Project/media/uploads/photo.jpg'
])
```

---

### **BƯỚC 5: Đợi Ảnh Được Xử Lý**

```
⏳ Facebook sẽ:
   - Upload ảnh lên server
   - Tạo preview/thumbnail
   - Validate ảnh
   - Hiển thị trong post composer

⏰ Đợi 3-5 giây cho an toàn
```

**Code:**
```python
await self.random_delay(3, 5)
print("✅ Hoàn tất upload ảnh!")
```

**Tại sao cần đợi?**
- Upload cần thời gian (phụ thuộc kích thước ảnh)
- Nếu click "Post" quá nhanh → Ảnh chưa upload xong → Post không có ảnh!

---

## 🔄 Fallback Strategy

### Nếu Không Tìm Thấy Nút "Ảnh/video"

```python
if not photo_button:
    print("❌ Không tìm thấy nút, tìm input file có sẵn...")
    
    # Tìm input file có sẵn trên page
    all_inputs = await page.query_selector_all('input[type="file"]')
    
    for inp in all_inputs:
        accept = await inp.get_attribute('accept')
        if accept and 'image' in accept:
            # Upload trực tiếp không cần click
            await inp.set_input_files(abs_paths)
            break
```

**Khi nào dùng fallback?**
- Page layout khác (mobile view, etc.)
- Facebook A/B testing UI mới
- Input file đã có sẵn trong composer

---

## 📊 Log Chi Tiết

### Khi Mọi Thứ Hoạt Động Tốt:

```
📸 Đang upload 3 ảnh...
🔍 Bước 1: Tìm và click nút 'Ảnh/video'...
✓ Tìm thấy element với selector: //span//div[@aria-label="Ảnh/video"]
✅ Tìm thấy nút 'Ảnh/video', đang click...
⏳ Bước 2: Đợi input file xuất hiện sau khi click...
✅ Input file đã xuất hiện
🔍 Bước 3: Tìm input file để upload...
   Tìm thấy 2 input[type='file']
   Input 1: accept=image/*, multiple=True
✅ Chọn input 1 (có accept image)
🔧 Bước 4: Chuẩn bị upload 3 file...
✅ Input hỗ trợ multiple, upload 3 ảnh cùng lúc
⏳ Bước 5: Đợi ảnh được xử lý...
✅ Hoàn tất upload ảnh!
```

### Khi Gặp Vấn Đề:

```
📸 Đang upload 2 ảnh...
🔍 Bước 1: Tìm và click nút 'Ảnh/video'...
✗ Không tìm thấy với selector: //span//div[@aria-label="Ảnh/video"]
✗ Không tìm thấy với selector: [aria-label="Ảnh/video"]
⚠️  Không tìm thấy element với 4 selectors
❌ Không tìm thấy nút 'Ảnh/video', thử tìm input file trực tiếp...
✅ Tìm thấy input file có sẵn, đang upload...
✅ Đã upload ảnh
```

### Khi Upload Fail:

```
📸 Đang upload 2 ảnh...
...
🔧 Bước 4: Chuẩn bị upload 2 file...
❌ Lỗi khi upload: ElementHandle.set_input_files: Error: Node is not an HTMLInputElement
   Thử chụp screenshot để debug...
📸 Screenshot saved: debug_upload_error_1234567890.png
⚠️  Tiếp tục đăng bài không có ảnh...
```

**Screenshot tự động:** Khi lỗi → Chụp màn hình → Dễ debug!

---

## 🐛 Debug

### 1. Inspect Input Elements

Mở DevTools Console và chạy:

```javascript
// Xem tất cả input file
document.querySelectorAll('input[type="file"]').forEach((inp, i) => {
  console.log(`Input ${i}:`, {
    accept: inp.accept,
    multiple: inp.multiple,
    style: inp.style.display,
    offsetParent: inp.offsetParent !== null ? 'visible' : 'hidden'
  });
});
```

### 2. Test Click Nút

```javascript
// Tìm nút "Ảnh/video"
const btn = document.evaluate(
  '//span//div[@aria-label="Ảnh/video"]',
  document,
  null,
  XPathResult.FIRST_ORDERED_NODE_TYPE,
  null
).singleNodeValue;

console.log('Button found:', btn);
if (btn) btn.click();
```

### 3. Monitor DOM Changes

```javascript
// Xem input file xuất hiện khi nào
const observer = new MutationObserver(() => {
  const inputs = document.querySelectorAll('input[type="file"]');
  console.log(`Now have ${inputs.length} file inputs`);
});

observer.observe(document.body, {
  childList: true,
  subtree: true
});

// Giờ click nút "Ảnh/video" và xem log
```

---

## 🔧 Cấu Hình Selectors

Có thể update selectors trong Django Admin:

```
URL: /admin/core/facebookconfig/

Key: add_photo_button

Selectors JSON:
[
  "//span//div[@aria-label='Ảnh/video']",
  "[aria-label='Ảnh/video']",
  "[aria-label*='Photo/video']",
  "[aria-label*='Add photo']"
]
```

**Khi nào cần update?**
- Facebook thay đổi UI
- Selector không hoạt động
- Cần thêm fallback mới

---

## ⚠️ Common Issues

### Issue 1: "Node is not an HTMLInputElement"

**Nguyên nhân:** Đang upload vào element sai (không phải input)

**Fix:** Đã có trong code - Lọc input có `accept="image/*"`

### Issue 2: "Non-multiple file input"

**Nguyên nhân:** Input không hỗ trợ multiple files

**Fix:** Đã có trong code - Check `multiple` attribute và chỉ upload 1 ảnh

### Issue 3: Click nút nhưng không có gì xảy ra

**Nguyên nhân:** 
- Nút không clickable
- JavaScript chưa load xong
- Click vào element sai

**Debug:**
```python
# Thêm log
print(f"Is enabled: {await photo_button.is_enabled()}")
print(f"Is visible: {await photo_button.is_visible()}")

# Chụp screenshot trước khi click
await page.screenshot(path='before_click.png')
```

### Issue 4: Input file không xuất hiện

**Nguyên nhân:**
- Click không thành công
- Input đã có sẵn (không cần click)
- Facebook dùng cách khác để upload

**Fix:** Dùng fallback - tìm input file có sẵn

---

## ✅ Checklist Test

- [ ] Tìm thấy nút "Ảnh/video"
- [ ] Click nút thành công
- [ ] Input file xuất hiện sau khi click
- [ ] Tìm đúng input (có accept="image")
- [ ] Check multiple attribute
- [ ] Upload ảnh thành công
- [ ] Ảnh hiển thị trong post composer
- [ ] Click "Post" → Bài đăng có ảnh

---

## 🎯 Expected Results

### Single Image Upload:
```
Input: 1 ảnh
Output: Bài post có 1 ảnh
Time: ~5-8 giây
```

### Multiple Images Upload (với multiple support):
```
Input: 3 ảnh
Output: Bài post có 3 ảnh
Time: ~7-10 giây
```

### Multiple Images (không có multiple):
```
Input: 3 ảnh
Warning: "Input không hỗ trợ multiple, chỉ upload ảnh đầu tiên"
Output: Bài post có 1 ảnh (ảnh đầu tiên)
Time: ~5-8 giây
```

---

## 📈 Performance

| Bước | Thời gian | Có thể tối ưu? |
|------|-----------|----------------|
| 1. Tìm nút | 0-5s | ✅ Cache selector |
| 2. Click nút | 0.5s | ❌ Fixed |
| 3. Đợi input | 1-2s | ⚠️  Có thể giảm |
| 4. Tìm input | 0.5s | ✅ Optimize query |
| 5. Upload file | 1-3s | ❌ Phụ thuộc file size |
| 6. Đợi xử lý | 3-5s | ⚠️  Có thể giảm nếu chắc |
| **TỔNG** | **6-16s** | |

---

## 🚀 Future Improvements

1. **Smart Wait:** Thay vì đợi cố định 3-5s, đợi cho preview ảnh xuất hiện
2. **Parallel Upload:** Nếu có nhiều ảnh, upload parallel thay vì cùng lúc
3. **Retry Logic:** Nếu upload fail, retry 1-2 lần
4. **Progress Tracking:** Track % upload của từng ảnh

---

## 📝 Summary

**Flow cũ:** Click nút → Upload ngay → ❌ Fail (chưa có input)

**Flow mới:** 
```
Click nút 
  ↓
Đợi input xuất hiện 
  ↓
Tìm input ĐÚNG 
  ↓
Check multiple 
  ↓
Upload 
  ↓
Đợi xử lý 
  ↓
✅ Success!
```

**Key Points:**
- ⏰ Phải ĐỢI input xuất hiện sau khi click
- 🎯 Phải tìm input ĐÚNG (có accept="image")
- 🔢 Phải check multiple attribute
- 📸 Có screenshot khi lỗi để debug
- 🔄 Có fallback khi không tìm thấy nút

**Result:** Upload ảnh ổn định và reliable! 🎉

