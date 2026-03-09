from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class FacebookAccount(models.Model):
    """Model để lưu thông tin tài khoản Facebook"""
    email = models.EmailField(unique=True, verbose_name="Email/Username")
    password = models.CharField(max_length=500, verbose_name="Mật khẩu (Encrypted)")
    cookies = models.JSONField(null=True, blank=True, verbose_name="Cookies Session")
    is_active = models.BooleanField(default=True, verbose_name="Đang hoạt động")
    last_login = models.DateTimeField(null=True, blank=True, verbose_name="Đăng nhập lần cuối")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người tạo")
    notes = models.TextField(blank=True, verbose_name="Ghi chú")

    class Meta:
        verbose_name = "Tài khoản Facebook"
        verbose_name_plural = "Tài khoản Facebook"
        ordering = ['-created_at']

    def __str__(self):
        return self.email


class Post(models.Model):
    """Model để lưu nội dung bài viết"""
    title = models.CharField(max_length=200, verbose_name="Tiêu đề")
    content = models.TextField(verbose_name="Nội dung")
    images = models.JSONField(default=list, blank=True, verbose_name="Danh sách ảnh")
    priority = models.IntegerField(default=1, verbose_name="Độ ưu tiên")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người tạo")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Cập nhật lần cuối")

    class Meta:
        verbose_name = "Bài viết"
        verbose_name_plural = "Bài viết"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class FacebookGroup(models.Model):
    """Model để lưu thông tin nhóm Facebook"""
    name = models.CharField(max_length=200, verbose_name="Tên nhóm")
    url = models.URLField(verbose_name="URL nhóm")
    group_id = models.CharField(max_length=100, blank=True, verbose_name="Group ID")
    is_active = models.BooleanField(default=True, verbose_name="Đang hoạt động")
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người thêm")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày thêm")
    notes = models.TextField(blank=True, verbose_name="Ghi chú")

    class Meta:
        verbose_name = "Nhóm Facebook"
        verbose_name_plural = "Nhóm Facebook"
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class PostHistory(models.Model):
    """Model để lưu lịch sử đăng bài"""
    STATUS_CHOICES = [
        ('pending', 'Đang chờ'),
        ('success', 'Thành công'),
        ('failed', 'Thất bại'),
    ]

    post = models.ForeignKey(Post, on_delete=models.CASCADE, verbose_name="Bài viết")
    facebook_account = models.ForeignKey(FacebookAccount, on_delete=models.CASCADE, verbose_name="Tài khoản FB")
    group = models.ForeignKey(FacebookGroup, on_delete=models.CASCADE, verbose_name="Nhóm")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Trạng thái")
    error_message = models.TextField(blank=True, verbose_name="Thông báo lỗi")
    posted_at = models.DateTimeField(auto_now_add=True, verbose_name="Thời gian đăng")
    screenshot = models.CharField(max_length=500, blank=True, verbose_name="Screenshot")

    class Meta:
        verbose_name = "Lịch sử đăng bài"
        verbose_name_plural = "Lịch sử đăng bài"
        ordering = ['-posted_at']

    def __str__(self):
        return f"{self.post.title} - {self.group.name} ({self.status})"


class FacebookConfig(models.Model):
    """Model để lưu cấu hình CSS selectors và HTML patterns cho Facebook"""
    
    GROUP_CHOICES = [
        ('login', 'Login Elements'),
        ('posting', 'Posting Elements'),
        ('navigation', 'Navigation Elements'),
        ('profile', 'Profile Elements'),
        ('other', 'Other'),
    ]
    
    group = models.CharField(max_length=50, choices=GROUP_CHOICES, verbose_name="Nhóm")
    key = models.CharField(max_length=100, unique=True, verbose_name="Key (unique)")
    selectors = models.JSONField(default=list, verbose_name="CSS Selectors (thử tuần tự)")
    description = models.TextField(verbose_name="Mô tả")
    is_active = models.BooleanField(default=True, verbose_name="Đang sử dụng")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Cập nhật lần cuối")
    notes = models.TextField(blank=True, verbose_name="Ghi chú")

    class Meta:
        verbose_name = "Cấu hình Facebook"
        verbose_name_plural = "Cấu hình Facebook"
        ordering = ['group', 'key']

    def __str__(self):
        return f"{self.get_group_display()} - {self.key}"
    
    @property
    def selector_count(self):
        """Số lượng selectors"""
        return len(self.selectors) if isinstance(self.selectors, list) else 0
