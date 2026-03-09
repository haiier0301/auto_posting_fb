"""
Management command để seed default Facebook config
"""

from django.core.management.base import BaseCommand
from core.models import FacebookConfig


class Command(BaseCommand):
    help = 'Seed default Facebook configuration selectors'

    def handle(self, *args, **options):
        self.stdout.write('Đang seed Facebook config...')
        
        configs = [
            # Login Elements
            {
                'group': 'login',
                'key': 'email_input',
                'selectors': [
                    'input[name="email"]',
                    'input[type="email"]',
                    'input[id="email"]',
                    'input[placeholder*="Email"]',
                ],
                'description': 'Input để nhập email khi đăng nhập',
            },
            {
                'group': 'login',
                'key': 'password_input',
                'selectors': [
                    'input[name="pass"]',
                    'input[type="password"]',
                    'input[id="password"]',
                    'input[placeholder*="Password"]',
                ],
                'description': 'Input để nhập mật khẩu',
            },
            {
                'group': 'login',
                'key': 'login_button',
                'selectors': [
                    'button[name="login"]',
                    'button[type="submit"]',
                    'button:has-text("Log in")',
                    'button:has-text("Đăng nhập")',
                ],
                'description': 'Nút đăng nhập',
            },
            
            # Profile/Logged in Check
            {
                'group': 'profile',
                'key': 'logged_in_check',
                'selectors': [
                    '[aria-label*="Profile"]',
                    '[aria-label*="Account"]',
                    'svg[aria-label="Trang cá nhân của bạn"]',
                    '[data-visualcompletion="ignore-dynamic"]',
                ],
                'description': 'Selector để kiểm tra đã đăng nhập (tìm profile icon)',
            },
            
            # Posting Elements
            {
                'group': 'posting',
                'key': 'post_box_trigger',
                'selectors': [
                    '[aria-label*="Write something"]',
                    '[aria-label*="What\'s on your mind"]',
                    '[role="button"][aria-label*="Create"]',
                    'div[role="button"]:has-text("Write something")',
                    'div[role="button"]:has-text("Bạn đang nghĩ gì?")',
                ],
                'description': 'Ô để click vào khi muốn tạo bài viết',
            },
            {
                'group': 'posting',
                'key': 'post_text_area',
                'selectors': [
                    '[aria-label*="What\'s on your mind"]',
                    '[contenteditable="true"]',
                    'div[role="textbox"]',
                    '[aria-label*="Bạn đang nghĩ gì"]',
                ],
                'description': 'Text area để nhập nội dung bài viết',
            },
            {
                'group': 'posting',
                'key': 'add_photo_button',
                'selectors': [
                    '//span//div[@aria-label="Ảnh/video"]',
                    '[aria-label="Ảnh/video"]',
                    '[aria-label*="Photo/video"]',
                    '[aria-label*="Add photo"]',
                ],
                'description': 'Nút để thêm ảnh/video vào bài viết',
            },
            {
                'group': 'posting',
                'key': 'file_input',
                'selectors': [
                    'input[type="file"]',
                    'input[accept*="image"]',
                ],
                'description': 'Input để upload ảnh',
            },
            {
                'group': 'posting',
                'key': 'post_button',
                'selectors': [
                    '[aria-label="Post"]',
                    '[aria-label="Đăng"]',
                    'div[role="button"]:has-text("Post")',
                    'div[role="button"]:has-text("Đăng")',
                ],
                'description': 'Nút để đăng bài',
            },
        ]
        
        created_count = 0
        updated_count = 0
        
        for config_data in configs:
            config, created = FacebookConfig.objects.update_or_create(
                key=config_data['key'],
                defaults={
                    'group': config_data['group'],
                    'selectors': config_data['selectors'],
                    'description': config_data['description'],
                    'is_active': True,
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created: {config.key}'))
            else:
                updated_count += 1
                self.stdout.write(self.style.WARNING(f'↻ Updated: {config.key}'))
        
        self.stdout.write(self.style.SUCCESS(f'\nĐã hoàn thành!'))
        self.stdout.write(f'Created: {created_count} | Updated: {updated_count}')
        self.stdout.write(f'\nTruy cập /admin/core/facebookconfig/ để quản lý')

