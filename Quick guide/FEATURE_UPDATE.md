# 🎉 Cập nhật tính năng mới: Phân bổ bài viết thông minh

## 📋 Tính năng đã thêm

### 1. Độ ưu tiên cho bài viết (Priority)
- Mỗi bài viết giờ có thể set **độ ưu tiên** từ 1-100
- Bài viết có độ ưu tiên cao hơn sẽ được chọn nhiều hơn khi đăng ngẫu nhiên
- Hiển thị độ ưu tiên trong danh sách bài viết

### 2. Hai chế độ đăng bài

#### Chế độ 1: Đăng 1 bài vào nhiều nhóm (Chế độ cũ)
- Chọn 1 bài viết
- Chọn nhiều nhóm
- Bài viết đó sẽ được đăng vào **tất cả các nhóm** đã chọn

#### Chế độ 2: Phân bổ ngẫu nhiên thông minh (MỚI!)
- Chọn **nhiều bài viết**
- Chọn **nhiều nhóm**
- Mỗi nhóm sẽ nhận **1 bài viết ngẫu nhiên** dựa trên độ ưu tiên
- **Weighted Random**: Bài có priority cao hơn sẽ được chọn nhiều hơn

## 🎯 Cách sử dụng

### Bước 1: Set độ ưu tiên cho bài viết

Khi tạo/sửa bài viết:
1. Nhập tiêu đề, nội dung như bình thường
2. Set **Độ ưu tiên** (1-100)
   - Ví dụ: Bài A có priority 50, Bài B có priority 10
   - → Bài A sẽ được chọn gấp 5 lần Bài B

### Bước 2: Chọn chế độ đăng bài

Trong trang **Đăng bài ngay**:

**Option 1: Đăng 1 bài vào nhiều nhóm**
- Chọn chế độ "Đăng 1 bài vào nhiều nhóm"
- Chọn 1 bài viết từ dropdown
- Chọn các nhóm cần đăng
- Bài đó sẽ đăng vào tất cả nhóm

**Option 2: Phân bổ ngẫu nhiên** ⭐ MỚI
- Chọn chế độ "Phân bổ ngẫu nhiên theo độ ưu tiên"
- Chọn **nhiều bài viết** (checkbox)
- Chọn **nhiều nhóm** (checkbox)
- Mỗi nhóm sẽ nhận 1 bài ngẫu nhiên

## 📊 Ví dụ thực tế

### Tình huống: Có 3 bài viết và 10 nhóm

**Bài viết:**
- Bài A: "Khuyến mãi 50%" - Priority: 50
- Bài B: "Sản phẩm mới" - Priority: 30
- Bài C: "Tin tức" - Priority: 20

**Kết quả (ước tính):**
- ~5 nhóm sẽ nhận Bài A (50%)
- ~3 nhóm sẽ nhận Bài B (30%)
- ~2 nhóm sẽ nhận Bài C (20%)

**Lợi ích:**
✅ Không bị spam cùng 1 nội dung vào tất cả nhóm
✅ Đa dạng nội dung cho các nhóm khác nhau
✅ Kiểm soát được tần suất xuất hiện của từng bài
✅ Tự nhiên hơn, ít bị phát hiện spam

## 🔧 Migration đã chạy

Database đã được cập nhật với field `priority`:
- Default priority = 1
- Các bài viết cũ tự động có priority = 1
- Có thể edit để thay đổi priority

## 📝 Files đã thay đổi

1. **Models** (`core/models.py`):
   - Thêm field `priority` vào Post model

2. **Views** (`core/views.py`):
   - Update `post_create()` và `post_edit()` để xử lý priority
   - Update `post_now()` để hỗ trợ 2 chế độ đăng bài

3. **Automation** (`automation/facebook_poster.py`):
   - Thêm function `post_multiple_random()` để xử lý weighted random

4. **Templates**:
   - `templates/posts/form.html`: Thêm input cho priority
   - `templates/posts/list.html`: Hiển thị badge priority
   - `templates/post_now.html`: Giao diện mới với 2 chế độ

5. **Admin** (`core/admin.py`):
   - Hiển thị priority trong list_display

## ⚠️ Lưu ý

1. **Weighted Random**: Sử dụng `random.choices()` với weights
2. **Priority mặc định**: Nếu không set, mặc định là 1
3. **Chế độ cũ vẫn hoạt động**: Chọn "Đăng 1 bài vào nhiều nhóm"
4. **Cùng delay**: Vẫn có delay 30-60s giữa các lần đăng

## 🚀 Ưu điểm của tính năng mới

1. **Linh hoạt**: 2 chế độ cho 2 nhu cầu khác nhau
2. **Thông minh**: Weighted random dựa trên priority
3. **Tự nhiên**: Mỗi nhóm nhận nội dung khác nhau
4. **Kiểm soát**: Điều chỉnh priority để ưu tiên bài quan trọng
5. **Backward compatible**: Chế độ cũ vẫn hoạt động bình thường

## 📈 Use cases

### Use case 1: Quảng cáo sản phẩm
- 3 sản phẩm: A (hot - priority 60), B (medium - 30), C (normal - 10)
- Đăng vào 50 nhóm
- Sản phẩm hot sẽ được nhiều người thấy hơn

### Use case 2: Content marketing
- 5 loại bài: Tips (40), Case study (30), News (20), Promo (5), Other (5)
- Phân bổ đa dạng vào các nhóm khác nhau
- Tránh spam 1 loại content

### Use case 3: Testing
- Bài A: Priority 1
- Bài B: Priority 1  
- Bài C: Priority 1
- → Hoàn toàn ngẫu nhiên, mỗi bài có cơ hội bằng nhau

---

**Happy posting! 🎉**

