"""
Script helper để xử lý 2FA trên máy local và xuất cookies
Sử dụng khi tài khoản Facebook có bật xác thực 2 bước

Cách dùng:
    python handle_2fa_local.py your_email@example.com
"""

import os
import sys
import json
import django
import asyncio
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'facebook_auto_poster.settings')
django.setup()

from core.models import FacebookAccount
from core.utils import decrypt_password
from automation.facebook_poster import FacebookAutomation


async def handle_2fa_login(email):
    """
    Xử lý đăng nhập với 2FA trên máy local (có UI)
    
    Args:
        email: Email của tài khoản Facebook cần xử lý
    """
    print("="*70)
    print("🔐 SCRIPT XỬ LÝ XÁC THỰC 2 BƯỚC (2FA)")
    print("="*70)
    print(f"📧 Email: {email}")
    print("="*70)
    
    # Lấy account từ database
    try:
        account = FacebookAccount.objects.get(email=email)
        print(f"✅ Tìm thấy tài khoản: {account.email}")
    except FacebookAccount.DoesNotExist:
        print(f"❌ Không tìm thấy tài khoản với email: {email}")
        print("\n💡 Vui lòng thêm tài khoản vào hệ thống trước:")
        print("   - Truy cập: http://localhost:8000")
        print("   - Đăng nhập và thêm tài khoản mới")
        return False
    
    # Giải mã password
    password = decrypt_password(account.password)
    
    # Khởi tạo automation với NON-HEADLESS (có UI)
    print("\n🌐 Đang khởi tạo trình duyệt...")
    automation = FacebookAutomation(headless=False)  # MỞ BROWSER CÓ GIAO DIỆN
    
    try:
        await automation.initialize()
        print("✅ Đã khởi tạo trình duyệt thành công")
        
        print("\n🔑 Đang đăng nhập vào Facebook...")
        print("ℹ️  Nếu gặp 2FA, bạn sẽ thấy cửa sổ browser để nhập mã")
        print("ℹ️  Thời gian chờ tối đa: 5 phút")
        print()
        
        success, cookies, error = await automation.login(
            account.email,
            password,
            account.cookies  # Thử cookies cũ trước (nếu có)
        )
        
        if success:
            print("\n" + "="*70)
            print("✅ ĐĂNG NHẬP THÀNH CÔNG!")
            print("="*70)
            print(f"📦 Số lượng cookies: {len(cookies)}")
            
            # Lưu cookies vào database
            print("\n💾 Đang lưu cookies vào database...")
            from django.utils import timezone
            account.cookies = cookies
            account.last_login = timezone.now()
            account.save()
            print("✅ Đã lưu cookies vào database")
            
            # Xuất cookies ra file
            output_file = f"cookies_{email.replace('@', '_').replace('.', '_')}.json"
            with open(output_file, 'w') as f:
                json.dump(cookies, f, indent=2)
            print(f"✅ Đã xuất cookies ra file: {output_file}")
            
            print("\n" + "="*70)
            print("🎉 HOÀN TẤT!")
            print("="*70)
            print("\n📋 Bước tiếp theo (nếu cần upload lên VPS):")
            print(f"   1. Upload file cookies lên VPS:")
            print(f"      scp {output_file} root@YOUR_VPS_IP:/tmp/")
            print(f"\n   2. SSH vào VPS và import:")
            print(f"      ssh root@YOUR_VPS_IP")
            print(f"      cd /var/www/facebook-auto-poster")
            print(f"      source venv/bin/activate")
            print(f"      python manage.py shell")
            print(f"\n   3. Trong Django shell trên VPS:")
            print(f"      import json")
            print(f"      from core.models import FacebookAccount")
            print(f"      with open('/tmp/{output_file}', 'r') as f:")
            print(f"          cookies = json.load(f)")
            print(f"      account = FacebookAccount.objects.get(email='{email}')")
            print(f"      account.cookies = cookies")
            print(f"      account.save()")
            print(f"      print('✅ Đã import cookies')")
            print()
            
            return True
        else:
            print("\n" + "="*70)
            print("❌ ĐĂNG NHẬP THẤT BẠI")
            print("="*70)
            print(f"🔴 Lỗi: {error}")
            print()
            
            if "2FA" in error or "Timeout" in error:
                print("💡 Gợi ý:")
                print("   - Đảm bảo bạn nhập mã 2FA trong vòng 5 phút")
                print("   - Chạy lại script này để thử lại")
            elif "checkpoint" in error:
                print("💡 Gợi ý:")
                print("   - Tài khoản bị Facebook checkpoint")
                print("   - Đăng nhập thủ công vào Facebook để verify")
            else:
                print("💡 Gợi ý:")
                print("   - Kiểm tra lại email/password")
                print("   - Kiểm tra kết nối internet")
            
            return False
    
    except Exception as e:
        print(f"\n❌ Lỗi không xác định: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        print("\n🔒 Đang đóng trình duyệt...")
        await automation.close()
        print("✅ Đã đóng trình duyệt")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("="*70)
        print("❌ THIẾU THAM SỐ")
        print("="*70)
        print("\nCách sử dụng:")
        print(f"  python {sys.argv[0]} <email>")
        print("\nVí dụ:")
        print(f"  python {sys.argv[0]} your_email@example.com")
        print()
        
        # Hiển thị danh sách accounts có trong database
        try:
            accounts = FacebookAccount.objects.all()
            if accounts.exists():
                print("\n📋 Danh sách tài khoản trong hệ thống:")
                for acc in accounts:
                    status = "✅" if acc.is_active else "❌"
                    last_login = acc.last_login.strftime("%Y-%m-%d %H:%M") if acc.last_login else "Chưa đăng nhập"
                    print(f"   {status} {acc.email} - Lần cuối: {last_login}")
                print()
        except:
            pass
        
        sys.exit(1)
    
    email = sys.argv[1]
    
    # Chạy async function
    success = asyncio.run(handle_2fa_login(email))
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()


