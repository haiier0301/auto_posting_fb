#!/usr/bin/env python3
"""
Script kiểm tra timeout settings
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'facebook_auto_poster.settings')
django.setup()

from django.conf import settings

print("\n" + "="*70)
print("KIỂM TRA TIMEOUT SETTINGS")
print("="*70 + "\n")

# Kiểm tra settings
playwright_timeout = settings.PLAYWRIGHT_TIMEOUT
playwright_headless = settings.PLAYWRIGHT_HEADLESS

print(f"📊 PLAYWRIGHT_TIMEOUT: {playwright_timeout} ms")
print(f"   = {playwright_timeout / 1000} giây")

if playwright_timeout < 60000:
    print("   ⚠️  CẢNH BÁO: Timeout nhỏ hơn 60s, có thể gây lỗi!")
    print("   💡 Khuyến nghị: 60000-90000 ms (60-90 giây)")
elif playwright_timeout >= 60000 and playwright_timeout < 90000:
    print("   ✅ Timeout hợp lý cho hầu hết trường hợp")
else:
    print("   ✅ Timeout cao, phù hợp cho upload nhiều ảnh hoặc network chậm")

print()
print(f"🖥️  PLAYWRIGHT_HEADLESS: {playwright_headless}")
if playwright_headless:
    print("   → Chạy không có UI (VPS mode)")
else:
    print("   → Chạy có UI (Local mode)")

print()

# Kiểm tra biến môi trường
print("🔍 Kiểm tra biến môi trường:")
env_timeout = os.getenv('PLAYWRIGHT_TIMEOUT')
env_browser_timeout = os.getenv('BROWSER_TIMEOUT')

if env_timeout:
    print(f"   ✅ PLAYWRIGHT_TIMEOUT trong .env: {env_timeout}")
else:
    print(f"   ⚠️  PLAYWRIGHT_TIMEOUT không có trong .env")
    print(f"   💡 Thêm vào .env: echo 'PLAYWRIGHT_TIMEOUT=90000' >> .env")

if env_browser_timeout:
    print(f"   ⚠️  BROWSER_TIMEOUT (cũ) vẫn còn: {env_browser_timeout}")
    print(f"   💡 Nên xóa và chỉ dùng PLAYWRIGHT_TIMEOUT")

print()

# Khuyến nghị
print("="*70)
print("💡 KHUYẾN NGHỊ")
print("="*70)

recommendations = []

if playwright_timeout < 60000:
    recommendations.append("• Tăng PLAYWRIGHT_TIMEOUT lên ít nhất 60000 trong .env")

if not env_timeout:
    recommendations.append("• Thêm PLAYWRIGHT_TIMEOUT vào file .env")

if env_browser_timeout:
    recommendations.append("• Xóa BROWSER_TIMEOUT (biến cũ) khỏi .env")

if not recommendations:
    print("✅ Cấu hình timeout đã tối ưu!")
else:
    for rec in recommendations:
        print(rec)

print()
print("="*70)
print("📖 Xem hướng dẫn chi tiết: cat FIX_TIMEOUT.md")
print("="*70)
print()

