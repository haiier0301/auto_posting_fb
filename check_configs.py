#!/usr/bin/env python
"""
Script kiểm tra các FacebookConfig trong database
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'facebook_auto_poster.settings')
django.setup()

from core.models import FacebookConfig

print("\n" + "="*70)
print("KIỂM TRA FACEBOOK CONFIGS TRONG DATABASE")
print("="*70 + "\n")

configs = FacebookConfig.objects.all().order_by('group', 'key')

if not configs.exists():
    print("⚠️  KHÔNG CÓ CONFIG NÀO TRONG DATABASE!")
    print("\n🔧 Giải pháp: Chạy seed command:")
    print("   python manage.py seed_facebook_config")
else:
    print(f"✅ Tìm thấy {configs.count()} configs:\n")
    
    for config in configs:
        status = "✓ ACTIVE" if config.is_active else "✗ INACTIVE"
        print(f"[{config.group}] {config.key}")
        print(f"  Status: {status}")
        print(f"  Selectors: {len(config.selectors)} items")
        if config.selectors:
            for i, sel in enumerate(config.selectors[:3], 1):
                print(f"    {i}. {sel}")
            if len(config.selectors) > 3:
                print(f"    ... và {len(config.selectors) - 3} selectors khác")
        print()

print("="*70)
print("\n💡 Lưu ý: Chỉ configs có status=ACTIVE mới được sử dụng!")
print("="*70 + "\n")

