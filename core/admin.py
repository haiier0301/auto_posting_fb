from django.contrib import admin
from .models import FacebookAccount, Post, FacebookGroup, PostHistory, FacebookConfig


@admin.register(FacebookAccount)
class FacebookAccountAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_active', 'last_login', 'created_at', 'created_by')
    list_filter = ('is_active', 'created_at')
    search_fields = ('email', 'notes')
    readonly_fields = ('created_at', 'last_login')
    fieldsets = (
        ('Thông tin tài khoản', {
            'fields': ('email', 'password', 'is_active')
        }),
        ('Session & Cookies', {
            'fields': ('cookies', 'last_login'),
            'classes': ('collapse',)
        }),
        ('Thông tin khác', {
            'fields': ('created_by', 'created_at', 'notes')
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:  # Nếu đang tạo mới
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'priority', 'created_by', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at', 'priority')
    search_fields = ('title', 'content')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Nội dung bài viết', {
            'fields': ('title', 'content', 'priority', 'images')
        }),
        ('Thông tin khác', {
            'fields': ('created_by', 'created_at', 'updated_at')
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:  # Nếu đang tạo mới
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(FacebookGroup)
class FacebookGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'is_active', 'created_at', 'added_by')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'url', 'group_id', 'notes')
    readonly_fields = ('created_at',)
    fieldsets = (
        ('Thông tin nhóm', {
            'fields': ('name', 'url', 'group_id', 'is_active')
        }),
        ('Thông tin khác', {
            'fields': ('added_by', 'created_at', 'notes')
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:  # Nếu đang tạo mới
            obj.added_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(PostHistory)
class PostHistoryAdmin(admin.ModelAdmin):
    list_display = ('post', 'facebook_account', 'group', 'status', 'posted_at')
    list_filter = ('status', 'posted_at')
    search_fields = ('post__title', 'group__name', 'error_message')
    readonly_fields = ('posted_at',)
    fieldsets = (
        ('Thông tin đăng bài', {
            'fields': ('post', 'facebook_account', 'group')
        }),
        ('Kết quả', {
            'fields': ('status', 'error_message', 'screenshot', 'posted_at')
        }),
    )


@admin.register(FacebookConfig)
class FacebookConfigAdmin(admin.ModelAdmin):
    list_display = ('key', 'group', 'selector_count_display', 'is_active', 'updated_at')
    list_filter = ('group', 'is_active', 'updated_at')
    search_fields = ('key', 'description', 'notes')
    readonly_fields = ('created_at', 'updated_at', 'selector_count')
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('group', 'key', 'description')
        }),
        ('CSS Selectors (thử tuần tự từ trên xuống)', {
            'fields': ('selectors', 'selector_count'),
            'description': 'Nhập danh sách selectors dạng JSON array. Ví dụ: ["selector1", "selector2", "selector3"]'
        }),
        ('Trạng thái', {
            'fields': ('is_active', 'notes')
        }),
        ('Thông tin khác', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def selector_count_display(self, obj):
        """Hiển thị số lượng selectors"""
        count = obj.selector_count
        if count == 0:
            return '⚠️ 0 selectors'
        elif count == 1:
            return f'✓ {count} selector'
        else:
            return f'✓ {count} selectors'
    selector_count_display.short_description = 'Số selectors'
    
    class Media:
        css = {
            'all': ('https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.css',)
        }
        js = (
            'https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.js',
            'https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/mode/javascript/javascript.min.js',
        )
