"""
Utility functions for encryption, file handling, etc.
"""

from cryptography.fernet import Fernet
from django.conf import settings
import base64
import hashlib


def get_encryption_key():
    """Lấy encryption key từ settings"""
    key = settings.ENCRYPTION_KEY
    # Tạo key 32 bytes từ string
    key_bytes = hashlib.sha256(key.encode()).digest()
    return base64.urlsafe_b64encode(key_bytes)


def encrypt_password(password):
    """Mã hóa password"""
    try:
        key = get_encryption_key()
        f = Fernet(key)
        encrypted = f.encrypt(password.encode())
        return encrypted.decode()
    except Exception as e:
        print(f"Lỗi khi mã hóa password: {str(e)}")
        return password


def decrypt_password(encrypted_password):
    """Giải mã password"""
    try:
        key = get_encryption_key()
        f = Fernet(key)
        decrypted = f.decrypt(encrypted_password.encode())
        return decrypted.decode()
    except Exception as e:
        print(f"Lỗi khi giải mã password: {str(e)}")
        return encrypted_password


def format_file_size(size_bytes):
    """Format file size thành readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def extract_group_id_from_url(url):
    """Trích xuất group ID từ Facebook group URL"""
    # Ví dụ: https://www.facebook.com/groups/123456789/
    # hoặc https://www.facebook.com/groups/groupname/
    import re
    
    patterns = [
        r'facebook\.com/groups/(\d+)',
        r'facebook\.com/groups/([^/\?]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return ''


def get_facebook_selector(key, default_selectors=None):
    """
    Lấy CSS selectors từ database config
    Trả về list selectors để thử tuần tự
    
    Args:
        key: Config key (ví dụ: 'email_input', 'post_button')
        default_selectors: List selectors mặc định nếu không tìm thấy trong DB
    
    Returns:
        list: Danh sách selectors để thử tuần tự
    
    Note: Đây là SYNC function. Nếu gọi từ async context, dùng get_facebook_selector_async()
    """
    from .models import FacebookConfig
    
    try:
        config = FacebookConfig.objects.get(key=key, is_active=True)
        if config.selectors and isinstance(config.selectors, list) and len(config.selectors) > 0:
            return config.selectors
    except FacebookConfig.DoesNotExist:
        pass
    
    # Fallback to default
    return default_selectors if default_selectors else []


async def get_facebook_selector_async(key, default_selectors=None):
    """
    Async version of get_facebook_selector
    Dùng khi gọi từ async context (Playwright)
    """
    from asgiref.sync import sync_to_async
    return await sync_to_async(get_facebook_selector)(key, default_selectors)


def divide_groups_among_accounts(accounts, groups):
    """
    Chia đều groups cho các accounts
    
    Args:
        accounts: List/QuerySet of FacebookAccount instances
        groups: List/QuerySet of FacebookGroup instances
    
    Returns:
        dict: {account: [groups]} - Mỗi account được gán một list groups
    
    Example:
        2 accounts, 10 groups → account1: 5 groups, account2: 5 groups
        3 accounts, 10 groups → account1: 4, account2: 3, account3: 3
    """
    accounts_list = list(accounts)
    groups_list = list(groups)
    
    if not accounts_list or not groups_list:
        return {}
    
    distribution = {}
    total_groups = len(groups_list)
    total_accounts = len(accounts_list)
    
    # Tính số groups cơ bản cho mỗi account
    groups_per_account = total_groups // total_accounts
    remainder = total_groups % total_accounts
    
    start_idx = 0
    for i, account in enumerate(accounts_list):
        # Accounts đầu tiên nhận thêm 1 group nếu có dư
        groups_for_this_account = groups_per_account + (1 if i < remainder else 0)
        end_idx = start_idx + groups_for_this_account
        
        distribution[account] = groups_list[start_idx:end_idx]
        start_idx = end_idx
    
    return distribution

