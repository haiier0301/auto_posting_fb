"""
Script để import cookies từ file vào database trên VPS

Cách dùng:
    python import_cookies_vps.py cookies_file.json email@example.com
"""

import os
import sys
import json
import django
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'facebook_auto_poster.settings')
django.setup()

from core.models import FacebookAccount
from django.utils import timezone


def import_cookies(cookies_file, email):
    """
    Import cookies từ file vào database
    
    Args:
        cookies_file: Path đến file cookies JSON
        email: Email của tài khoản Facebook
    """
    print("="*70)
    print("📦 SCRIPT IMPORT COOKIES VÀO DATABASE")
    print("="*70)
    print(f"📧 Email: {email}")
    print(f"📄 File: {cookies_file}")
    print("="*70)
    
    # Kiểm tra file tồn tại
    if not os.path.exists(cookies_file):
        print(f"\n❌ Không tìm thấy file: {cookies_file}")
        print("\n💡 Đảm bảo bạn đã upload file lên VPS:")
        print(f"   scp {cookies_file} root@YOUR_VPS_IP:/tmp/")
        return False
    
    # Đọc cookies từ file
    try:
        with open(cookies_file, 'r') as f:
            cookies = json.load(f)
        print(f"\n✅ Đọc file thành công: {len(cookies)} cookies")
    except json.JSONDecodeError:
        print(f"\n❌ File không đúng định dạng JSON")
        return False
    except Exception as e:
        print(f"\n❌ Lỗi khi đọc file: {str(e)}")
        return False
    
    # Kiểm tra cookies có hợp lệ không
    if not isinstance(cookies, list) or len(cookies) == 0:
        print(f"\n❌ Cookies không hợp lệ (phải là list và không rỗng)")
        return False
    
    # Tìm account trong database
    try:
        account = FacebookAccount.objects.get(email=email)
        print(f"✅ Tìm thấy tài khoản: {account.email}")
    except FacebookAccount.DoesNotExist:
        print(f"\n❌ Không tìm thấy tài khoản với email: {email}")
        print("\n💡 Danh sách tài khoản trong hệ thống:")
        accounts = FacebookAccount.objects.all()
        if accounts.exists():
            for acc in accounts:
                print(f"   - {acc.email}")
        else:
            print("   (Chưa có tài khoản nào)")
        return False
    
    # Import cookies vào database
    try:
        old_cookies_count = len(account.cookies) if account.cookies else 0
        account.cookies = cookies
        account.last_login = timezone.now()
        account.save()
        
        print(f"\n✅ Đã import cookies thành công!")
        print(f"   - Cookies cũ: {old_cookies_count}")
        print(f"   - Cookies mới: {len(cookies)}")
        print(f"   - Last login: {account.last_login}")
        
        print("\n" + "="*70)
        print("🎉 HOÀN TẤT!")
        print("="*70)
        print("\n📋 Bước tiếp theo:")
        print("   - Khởi động lại Gunicorn:")
        print("     sudo systemctl restart fbposter")
        print("\n   - Test đăng bài từ web interface")
        print(f"     http://YOUR_DOMAIN_OR_IP")
        print()
        
        return True
    
    except Exception as e:
        print(f"\n❌ Lỗi khi lưu vào database: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function"""
    if len(sys.argv) < 3:
        print("="*70)
        print("❌ THIẾU THAM SỐ")
        print("="*70)
        print("\nCách sử dụng:")
        print(f"  python {sys.argv[0]} <cookies_file.json> <email>")
        print("\nVí dụ:")
        print(f"  python {sys.argv[0]} /tmp/cookies_email_example_com.json email@example.com")
        print()
        
        # Hiển thị danh sách accounts
        try:
            accounts = FacebookAccount.objects.all()
            if accounts.exists():
                print("\n📋 Danh sách tài khoản trong hệ thống:")
                for acc in accounts:
                    status = "✅" if acc.is_active else "❌"
                    cookies_count = len(acc.cookies) if acc.cookies else 0
                    last_login = acc.last_login.strftime("%Y-%m-%d %H:%M") if acc.last_login else "Chưa đăng nhập"
                    print(f"   {status} {acc.email}")
                    print(f"      Cookies: {cookies_count} | Lần cuối: {last_login}")
                print()
        except Exception as e:
            print(f"⚠️  Không thể hiển thị danh sách accounts: {str(e)}")
        
        sys.exit(1)
    
    cookies_file = sys.argv[1]
    email = sys.argv[2]
    
    success = import_cookies(cookies_file, email)
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()


