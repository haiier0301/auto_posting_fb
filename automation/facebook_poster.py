"""
Facebook Automation Module using Playwright
Xử lý login và đăng bài lên các nhóm Facebook
"""

import asyncio
import json
import os
import random
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
from django.conf import settings


class FacebookAutomation:
    """Class để tự động hóa việc đăng bài lên Facebook"""

    def __init__(self, headless=None, timeout=None):
        self.headless = headless if headless is not None else settings.PLAYWRIGHT_HEADLESS
        self.timeout = timeout if timeout is not None else settings.PLAYWRIGHT_TIMEOUT
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None
    
    async def safe_goto(self, url, max_retries=3, wait_until='domcontentloaded'):
        """
        Navigate đến URL với error handling và retry khi page crash
        
        Args:
            url: URL cần navigate
            max_retries: Số lần retry tối đa
            wait_until: 'load', 'domcontentloaded', 'networkidle', hoặc 'commit'
        
        Returns:
            True nếu thành công, False nếu thất bại
        """
        for attempt in range(max_retries):
            try:
                print(f"🌐 Đang truy cập: {url[:80]}{'...' if len(url) > 80 else ''}")
                
                # Kiểm tra page còn hoạt động không
                if self.page.is_closed():
                    print("⚠️  Page đã đóng, tạo page mới...")
                    self.page = await self.context.new_page()
                    self.page.set_default_timeout(self.timeout)
                    self.page.set_default_navigation_timeout(self.timeout)
                
                await self.page.goto(url, timeout=self.timeout, wait_until=wait_until)
                print(f"✅ Đã truy cập thành công")
                return True
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Lỗi khi navigate (lần {attempt + 1}/{max_retries}): {error_msg}")
                
                # Xử lý page crash
                if 'crashed' in error_msg.lower() or 'closed' in error_msg.lower():
                    print("💥 Page bị crash, đang tạo page mới...")
                    try:
                        await self.page.close()
                    except:
                        pass
                    self.page = await self.context.new_page()
                    self.page.set_default_timeout(self.timeout)
                    self.page.set_default_navigation_timeout(self.timeout)
                    await asyncio.sleep(2)
                
                # Retry nếu còn lần thử
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 3
                    print(f"⏳ Đợi {wait_time} giây trước khi thử lại...")
                    await asyncio.sleep(wait_time)
                else:
                    print(f"❌ Đã hết số lần thử, không thể truy cập {url}")
                    return False
        
        return False
    
    async def try_selectors(self, selectors, wait_timeout=10000):
        """
        Thử tuần tự các selectors cho đến khi tìm thấy element
        Hỗ trợ cả CSS selectors và XPath
        
        Args:
            selectors: List of CSS selectors hoặc XPath (bắt đầu bằng // hoặc /)
            wait_timeout: Timeout cho mỗi selector (ms) - default 10 seconds
        
        Returns:
            ElementHandle hoặc None
        """
        for selector in selectors:
            try:
                # Phát hiện XPath (bắt đầu bằng // hoặc /)
                if selector.startswith('//') or selector.startswith('/'):
                    # Dùng XPath
                    element = await self.page.wait_for_selector(
                        f'xpath={selector}', 
                        timeout=wait_timeout, 
                        state='visible'
                    )
                else:
                    # Dùng CSS selector
                    element = await self.page.wait_for_selector(
                        selector, 
                        timeout=wait_timeout, 
                        state='visible'
                    )
                
                if element:
                    selector_type = "XPath" if selector.startswith('//') or selector.startswith('/') else "CSS"
                    print(f"✓ Tìm thấy element với {selector_type}: {selector}")
                    return element
            except Exception:
                selector_type = "XPath" if selector.startswith('//') or selector.startswith('/') else "CSS"
                print(f"✗ Không tìm thấy với {selector_type}: {selector}")
                continue
        
        print(f"⚠️  Không tìm thấy element với {len(selectors)} selectors")
        return None

    async def initialize(self):
        """Khởi tạo browser và context"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        self.context = await self.browser.new_context(
            viewport={'width': 1366, 'height': 768},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        # Ẩn dấu hiệu automation
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        self.page = await self.context.new_page()
        # Set default timeout cho tất cả operations (tránh timeout khi đăng bài)
        self.page.set_default_timeout(self.timeout)
        self.page.set_default_navigation_timeout(self.timeout)

    async def random_delay(self, min_sec=1, max_sec=3):
        """Delay ngẫu nhiên để tránh bị phát hiện bot"""
        await asyncio.sleep(random.uniform(min_sec, max_sec))

    async def save_cookies(self, file_path):
        """Lưu cookies vào file"""
        cookies = await self.context.cookies()
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            json.dump(cookies, f)
        return cookies

    async def load_cookies(self, cookies_data):
        """Load cookies từ data hoặc file"""
        if isinstance(cookies_data, str) and os.path.exists(cookies_data):
            with open(cookies_data, 'r') as f:
                cookies = json.load(f)
        elif isinstance(cookies_data, list):
            cookies = cookies_data
        else:
            return False
        
        await self.context.add_cookies(cookies)
        return True

    async def wait_for_2fa_completion(self, max_wait_minutes=5):
        """
        Đợi người dùng hoàn thành xác thực thủ công (2FA, checkpoint, identify friends, v.v.)
        Poll URL mỗi 5 giây để check xem đã qua khỏi trang xác thực chưa
        
        Returns:
            bool: True nếu hoàn thành, False nếu timeout
        """
        print("\n" + "="*70)
        print("🔐 PHÁT HIỆN TRANG XÁC THỰC (2FA / Checkpoint)")
        print("="*70)
        print("⚠️  Vui lòng hoàn thành xác thực trong cửa sổ trình duyệt")
        print(f"⏰ Thời gian chờ tối đa: {max_wait_minutes} phút")
        print("="*70 + "\n")
        
        max_attempts = max_wait_minutes * 12  # Check mỗi 5 giây
        attempt = 0
        
        while attempt < max_attempts:
            current_url = self.page.url
            
            # Check xem đã thoát khỏi trang 2FA chưa
            if 'two_step_verification' not in current_url and 'checkpoint' not in current_url:
                # Đợi thêm vài giây cho page load
                await self.random_delay(2, 3)
                
                # Verify đã login thành công
                if await self.is_logged_in():
                    print("\n✅ ĐÃ HOÀN THÀNH XÁC THỰC THÀNH CÔNG!")
                    return True
            
            # Hiển thị progress
            elapsed = (attempt * 5) // 60
            remaining = max_wait_minutes - elapsed
            if attempt % 6 == 0:  # Hiển thị mỗi 30 giây
                print(f"⏳ Đang chờ... ({elapsed}/{max_wait_minutes} phút) - Còn {remaining} phút")
            
            await asyncio.sleep(5)
            attempt += 1
        
        print("\n❌ HẾT THỜI GIAN CHỜ - Không hoàn thành xác thực trong thời gian cho phép")
        return False

    async def login(self, email, password, cookies_data=None):
        """
        Đăng nhập vào Facebook
        Trả về: (success, cookies, error_message)
        """
        try:
            # Thử load cookies nếu có
            if cookies_data:
                print("🍪 Đang thử đăng nhập bằng cookies...")
                await self.load_cookies(cookies_data)
                
                # Dùng safe_goto để xử lý page crash
                success = await self.safe_goto('https://www.facebook.com/')
                if success:
                    # Đợi page load hoàn tất
                    try:
                        await self.page.wait_for_load_state('networkidle', timeout=20000)
                        print("✅ Page đã load xong")
                    except:
                        print("⚠️  Page load chậm, tiếp tục kiểm tra...")
                    
                    await self.random_delay(2, 3)
                    
                    # Kiểm tra xem đã login chưa
                    if await self.is_logged_in():
                        print("✅ Đăng nhập thành công bằng cookies")
                        return True, await self.context.cookies(), None
                
                print("⚠️  Cookies hết hạn hoặc không hợp lệ, chuyển sang đăng nhập bằng email/password...")

            # Nếu không có cookies hoặc cookies hết hạn, login bằng email/password
            print("Đang đăng nhập bằng email/password...")
            success = await self.safe_goto('https://www.facebook.com/')
            if not success:
                return False, None, "Không thể truy cập trang đăng nhập Facebook (Page crashed hoặc timeout)"
            
            await self.random_delay(5, 10)

            # Lấy selectors từ config
            from core.utils import get_facebook_selector_async
            
            # Nhập email
            print("🔍 Đang tìm input email...")
            email_selectors = await get_facebook_selector_async('email_input', ['input[name="email"]'])
            email_input = await self.try_selectors(email_selectors, wait_timeout=10000)
            
            if not email_input:
                return False, None, "Không tìm thấy ô nhập email"
            
            print("✅ Tìm thấy ô email, đang nhập...")
            await email_input.fill(email)
            await self.random_delay(0.5, 1)

            # Nhập password
            print("🔍 Đang tìm input password...")
            password_selectors = await get_facebook_selector_async('password_input', ['input[name="pass"]'])
            password_input = await self.try_selectors(password_selectors, wait_timeout=10000)
            
            if not password_input:
                return False, None, "Không tìm thấy ô nhập password"
            
            print("✅ Tìm thấy ô password, đang nhập...")
            await password_input.fill(password)
            await self.random_delay(0.5, 1)

            # Click nút đăng nhập
            print("🔍 Đang tìm nút đăng nhập...")
            login_button_selectors = await get_facebook_selector_async('login_button', ['button[name="login"]'])
            login_button = await self.try_selectors(login_button_selectors, wait_timeout=10000)
            
            if not login_button:
                return False, None, "Không tìm thấy nút đăng nhập"
            
            print("✅ Tìm thấy nút đăng nhập, đang click...")
            await login_button.click()
            print("⏳ Đang đợi Facebook xử lý đăng nhập...")
            
            # Bước 1: Đợi navigation/redirect khỏi trang login
            try:
                await self.page.wait_for_url(
                    lambda url: 'login' not in url.lower(),
                    timeout=30000
                )
                print("✅ Đã redirect khỏi trang login")
            except Exception as e:
                print(f"⚠️  Timeout khi đợi redirect (có thể vẫn ở trang login): {str(e)}")
            
            # Bước 2: Đợi page load hoàn tất (không còn network requests)
            try:
                await self.page.wait_for_load_state('networkidle', timeout=30000)
                print("✅ Page đã load xong (network idle)")
            except Exception as e:
                print(f"⚠️  Timeout khi đợi network idle: {str(e)}")
            
            # Bước 3: Đợi thêm một chút cho chắc chắn
            await self.random_delay(2, 3)
            print(f"📍 URL hiện tại: {self.page.url}")

            # Bước 4: Kiểm tra có phải trang xác thực không (2FA, checkpoint, identify friends, v.v.)
            current_url = self.page.url
            if 'two_step_verification' in current_url or 'checkpoint' in current_url:
                print("\n🔐 PHÁT HIỆN TRANG XÁC THỰC (2FA / Checkpoint)!")
                
                # Kiểm tra xem có đang chạy headless không
                if self.headless:
                    print("⚠️  Đang chạy ở chế độ headless, CHUYỂN SANG CHẾ ĐỘ CÓ UI...")
                    
                    # Lưu cookies hiện tại
                    temp_cookies = await self.context.cookies()
                    
                    # Đóng browser headless cũ
                    await self.close()
                    
                    # Tạo browser mới với UI (non-headless)
                    self.headless = False
                    await self.initialize()
                    
                    # Load lại cookies
                    await self.context.add_cookies(temp_cookies)
                    
                    # Navigate lại đến trang 2FA
                    await self.safe_goto(current_url)
                    await self.random_delay(2, 3)
                    
                    print("✅ Đã mở trình duyệt có giao diện!")
                else:
                    print("ℹ️  Trình duyệt đã có giao diện, bạn có thể thấy cửa sổ browser")
                
                # Chờ người dùng xử lý 2FA
                if await self.wait_for_2fa_completion(max_wait_minutes=5):
                    print("✅ Đăng nhập thành công sau khi hoàn thành 2FA")
                    cookies = await self.context.cookies()
                    return True, cookies, None
                else:
                    return False, None, "Timeout: Không hoàn thành 2FA trong thời gian cho phép"
            
            # Bước 5: Kiểm tra login thành công (không có 2FA)
            if await self.is_logged_in():
                print("✅ Đăng nhập thành công")
                cookies = await self.context.cookies()
                return True, cookies, None
            else:
                # Kiểm tra các trường hợp lỗi khác
                if 'checkpoint' in current_url:
                    return False, None, "Tài khoản bị checkpoint, cần verify"
                if 'login' in current_url.lower():
                    return False, None, "Đăng nhập thất bại, kiểm tra email/password"
                return False, None, f"Không xác định được trạng thái đăng nhập (URL: {current_url})"

        except PlaywrightTimeout:
            return False, None, "Timeout khi đăng nhập"
        except Exception as e:
            return False, None, f"Lỗi: {str(e)}"

    async def is_logged_in(self):
        """Kiểm tra xem đã đăng nhập chưa"""
        try:
            print(f"🔍 Kiểm tra đăng nhập - URL hiện tại: {self.page.url}")
            
            # Kiểm tra URL
            if 'login' in self.page.url.lower():
                print("❌ URL chứa 'login' - chưa đăng nhập")
                return False
            
            # Đợi page load
            await self.page.wait_for_load_state('domcontentloaded', timeout=10000)
            
            # Lấy selectors từ config
            from core.utils import get_facebook_selector_async
            selectors = await get_facebook_selector_async('logged_in_check', 
            [
                'svg[aria-label="Trang cá nhân của bạn"]',
                '[aria-label="Cài đặt và kiểm soát tài khoản"]',
                '[aria-label*="Account"]',
                '[aria-label*="Profile"]',
                'div[role="navigation"]',
            ])
            
            print(f"🔍 Đang thử {len(selectors)} selectors...")
            
            # Thử tìm element với timeout
            for i, selector in enumerate(selectors):
                try:
                    print(f"   [{i+1}/{len(selectors)}] Thử selector: {selector}")
                    element = await self.page.wait_for_selector(
                        selector, 
                        timeout=5000,
                        state='attached'
                    )
                    if element:
                        print(f"✅ Đã đăng nhập - tìm thấy với selector: {selector}")
                        return True
                except Exception as e:
                    print(f"   ✗ Không tìm thấy với selector này")
                    continue
            
            print("❌ Không tìm thấy element nào - chưa đăng nhập")
            return False
            
        except Exception as e:
            print(f"⚠️  Lỗi khi kiểm tra đăng nhập: {str(e)}")
            return False

    async def post_to_group(self, group_url, content, image_paths=None):
        """
        Đăng bài vào một nhóm Facebook
        Trả về: (success, error_message)
        """
        try:
            # Truy cập vào nhóm (FB có delay render, cần đợi đủ lâu)
            print(f"📍 Đang truy cập nhóm: {group_url}")
            success = await self.safe_goto(group_url)
            if not success:
                return False, "Không thể truy cập nhóm (Page crashed hoặc timeout)"
            
            # Đợi FB render xong (FB có delay, cần thời gian load dynamic content)
            await self.random_delay(3, 6)

            # Tìm và click vào ô "What's on your mind?"
            # Lấy selectors từ config DB
            from core.utils import get_facebook_selector_async
            post_box_selectors = await get_facebook_selector_async('post_box_trigger', [
                '[aria-label*="Write something"]',
                '[aria-label*="What\'s on your mind"]',
                '[role="button"][aria-label*="Create"]',
                'div[role="button"]:has-text("Write something")',
            ])

            post_box = await self.try_selectors(post_box_selectors, wait_timeout=min(30000, self.timeout))
            if not post_box:
                return False, "Không tìm thấy ô đăng bài"

            await post_box.click()
            await self.random_delay(2, 3)

            # Nhập nội dung
            # Tìm text area để nhập nội dung (lấy từ config)
            text_selectors = await get_facebook_selector_async('post_text_area', [
                '[aria-label*="What\'s on your mind"]',
                '[contenteditable="true"]',
                'div[role="textbox"]',
            ])

            text_area = await self.try_selectors(text_selectors, wait_timeout=min(30000, self.timeout))
            if not text_area:
                return False, "Không tìm thấy ô nhập nội dung"

            # Nhập nội dung từng ký tự để giống người dùng thật
            await text_area.click()
            await self.random_delay(0.5, 1)
            await text_area.type(content, delay=random.randint(50, 150))
            await self.random_delay(1, 2)

            # Upload ảnh nếu có
            if image_paths and len(image_paths) > 0:
                print(f"📸 Đang upload {len(image_paths)} ảnh...")
                
                # Convert relative paths to absolute ngay từ đầu
                abs_paths = []
                for path in image_paths:
                    if not os.path.isabs(path):
                        abs_path = os.path.join(settings.MEDIA_ROOT, path)
                    else:
                        abs_path = path
                    if os.path.exists(abs_path):
                        abs_paths.append(abs_path)
                    else:
                        print(f"⚠️  File không tồn tại: {path}")
                
                if not abs_paths:
                    print("⚠️  Không có file hợp lệ để upload")
                else:
                    try:
                        print("🎯 Phương pháp upload: TỰ ĐỘNG (không hiện cửa sổ file picker)")
                        print("")
                        
                        # === PHƯƠNG PHÁP 1: Dùng FileChooser Event (Tự động chọn file) ===
                        print("🔧 Cách 1: Thiết lập FileChooser listener...")
                        
                        # Biến để track xem đã upload chưa
                        upload_success = False
                        
                        # Setup listener để tự động chọn file khi cửa sổ file picker mở
                        async def handle_filechooser(filechooser):
                            nonlocal upload_success
                            print("✅ FileChooser detected! Tự động chọn file...")
                            try:
                                # Check xem có hỗ trợ multiple không
                                is_multiple = filechooser.is_multiple()
                                
                                if is_multiple:
                                    print(f"   → Upload {len(abs_paths)} file (hỗ trợ multiple)")
                                    await filechooser.set_files(abs_paths)
                                else:
                                    print(f"   → Upload 1 file (không hỗ trợ multiple)")
                                    await filechooser.set_files([abs_paths[0]])
                                
                                upload_success = True
                                print("✅ File đã được chọn tự động!")
                            except Exception as e:
                                print(f"❌ Lỗi khi set files: {str(e)}")
                        
                        # Đăng ký listener
                        self.page.on("filechooser", handle_filechooser)
                        print("✅ Listener đã sẵn sàng (cửa sổ file picker sẽ KHÔNG hiện)")
                        
                        # === BƯỚC 2: Click nút "Ảnh/video" ===
                        print("")
                        print("🔍 Bước 2: Tìm và click nút 'Ảnh/video'...")
                        photo_button_selectors = await get_facebook_selector_async('add_photo_button', [
                            '//span//div[@aria-label="Ảnh/video"]',
                            '[aria-label="Ảnh/video"]',
                            '[aria-label*="Photo/video"]',
                            '[aria-label*="Add photo"]',
                        ])
                        
                        photo_button = await self.try_selectors(photo_button_selectors, wait_timeout=min(30000, self.timeout))
                        
                        if not photo_button:
                            print("❌ Không tìm thấy nút 'Ảnh/video'")
                            print("🔧 Fallback: Tìm input file trực tiếp...")
                            
                            # Remove listener vì không cần nữa
                            self.page.remove_listener("filechooser", handle_filechooser)
                            
                            # Tìm input file có sẵn
                            all_inputs = await self.page.query_selector_all('input[type="file"]')
                            file_input = None
                            for inp in all_inputs:
                                accept = await inp.get_attribute('accept')
                                if accept and 'image' in accept:
                                    file_input = inp
                                    break
                            
                            if file_input:
                                print("✅ Tìm thấy input file, đang set files trực tiếp...")
                                try:
                                    multiple_attr = await file_input.get_attribute('multiple')
                                    if multiple_attr is not None:
                                        await file_input.set_input_files(abs_paths)
                                        print(f"✅ Đã upload {len(abs_paths)} ảnh")
                                    else:
                                        await file_input.set_input_files([abs_paths[0]])
                                        print(f"✅ Đã upload 1 ảnh (input không hỗ trợ multiple)")
                                    
                                    await self.random_delay(3, 5)
                                    upload_success = True
                                except Exception as e:
                                    print(f"❌ Lỗi khi upload: {str(e)}")
                            else:
                                print("❌ Không tìm thấy input file nào")
                        else:
                            print("✅ Tìm thấy nút 'Ảnh/video', đang click...")
                            print("")
                            
                            # Click nút - FileChooser listener sẽ tự động xử lý
                            await photo_button.click()
                            
                            # Đợi listener xử lý xong (1-2 giây là đủ)
                            print("⏳ Bước 3: Đợi FileChooser listener xử lý...")
                            await self.random_delay(1, 2)
                            
                            # Check xem upload có thành công không
                            if upload_success:
                                print("")
                                print("⏳ Bước 4: Đợi ảnh được xử lý bởi Facebook...")
                                await self.random_delay(5, 8)
                                print("✅ Hoàn tất upload ảnh!")
                            else:
                                print("⚠️  FileChooser không được trigger, thử fallback...")
                                
                                # Fallback: Tìm và set input trực tiếp
                                all_inputs = await self.page.query_selector_all('input[type="file"]')
                                file_input = None
                                for inp in all_inputs:
                                    accept = await inp.get_attribute('accept')
                                    if accept and 'image' in accept:
                                        file_input = inp
                                        break
                                
                                if file_input:
                                    print("✅ Tìm thấy input file, set trực tiếp...")
                                    try:
                                        multiple_attr = await file_input.get_attribute('multiple')
                                        if multiple_attr is not None:
                                            await file_input.set_input_files(abs_paths)
                                        else:
                                            await file_input.set_input_files([abs_paths[0]])
                                        
                                        await self.random_delay(3, 5)
                                        print("✅ Đã upload ảnh qua fallback!")
                                    except Exception as e:
                                        print(f"❌ Fallback cũng thất bại: {str(e)}")
                            
                            # Remove listener sau khi dùng xong
                            try:
                                self.page.remove_listener("filechooser", handle_filechooser)
                            except:
                                pass
                    
                    except Exception as e:
                        print(f"❌ Lỗi trong quá trình upload ảnh: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        print("⚠️  Tiếp tục đăng bài không có ảnh...")

            # Click nút Post (lấy từ config)
            post_button_selectors = await get_facebook_selector_async('post_button', [
                '[aria-label="Post"]',
                '[aria-label="Đăng"]',
                'div[role="button"]:has-text("Post")',
                'div[role="button"]:has-text("Đăng")',
            ])

            post_button = await self.try_selectors(post_button_selectors, wait_timeout=min(30000, self.timeout))
            if not post_button or not await post_button.is_enabled():
                return False, "Không tìm thấy nút Đăng hoặc nút chưa enabled"

            print("📤 Đang click nút Đăng...")
            await post_button.click()
            # FB có delay xử lý, đợi đủ lâu để bài được đăng
            print("⏳ Đợi Facebook xử lý và đăng bài...")
            await self.random_delay(8, 12)

            print("Đăng bài thành công!")
            return True, None

        except PlaywrightTimeout:
            return False, "Timeout khi đăng bài"
        except Exception as e:
            return False, f"Lỗi: {str(e)}"

    async def post_to_multiple_groups(self, groups, content, image_paths=None):
        """
        Đăng bài vào nhiều nhóm
        Trả về: list[(group_url, success, error_message)]
        """
        results = []
        for i, group in enumerate(groups):
            print(f"\n[{i+1}/{len(groups)}] Đang đăng vào nhóm: {group.name}")
            
            success, error = await self.post_to_group(
                group.url,
                content,
                image_paths
            )
            
            results.append({
                'group': group,
                'success': success,
                'error': error
            })
            
            # Delay giữa các lần đăng để tránh spam
            if i < len(groups) - 1:
                delay_time = random.randint(30, 60)
                print(f"Chờ {delay_time} giây trước khi đăng bài tiếp...")
                await asyncio.sleep(delay_time)
        
        return results

    async def take_screenshot(self, file_path):
        """Chụp màn hình"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            await self.page.screenshot(path=file_path)
            return True
        except Exception as e:
            print(f"Lỗi khi chụp màn hình: {str(e)}")
            return False

    async def close(self):
        """Đóng browser"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
        except Exception as e:
            print(f"Lỗi khi đóng browser: {str(e)}")


# Helper function để sử dụng từ Django views
async def post_to_facebook(account, post, groups):
    """
    Helper function để đăng bài từ Django views
    
    Args:
        account: FacebookAccount instance
        post: Post instance
        groups: List of FacebookGroup instances
    
    Returns:
        results: List of dicts with posting results
    """
    automation = FacebookAutomation()
    results = []
    
    try:
        await automation.initialize()
        
        # Đăng nhập
        print(f"Đang đăng nhập với tài khoản: {account.email}")
        from core.utils import decrypt_password
        password = decrypt_password(account.password)

        success, cookies, error = await automation.login(
            account.email,
            password,
            account.cookies
        )
        if not success:
            return [{
                'group': None,
                'success': False,
                'error': f"Đăng nhập thất bại: {error}"
            }]
        
        # Cập nhật cookies
        from asgiref.sync import sync_to_async
        account.cookies = cookies
        account.last_login = datetime.now()
        await sync_to_async(account.save)()
        
        # Đợi FB ổn định sau login (tránh race condition khi redirect)
        print("⏳ Đợi Facebook ổn định sau đăng nhập...")
        await automation.random_delay(3, 5)
        
        # Lấy danh sách ảnh
        image_paths = post.images if isinstance(post.images, list) else []
        
        # Đăng bài vào các nhóm
        results = await automation.post_to_multiple_groups(
            groups,
            post.content,
            image_paths
        )
        
    except Exception as e:
        results = [{
            'group': None,
            'success': False,
            'error': f"Lỗi không xác định: {str(e)}"
        }]
    finally:
        await automation.close()
    
    return results


async def post_multiple_random(account, posts, groups):
    """
    Helper function để đăng nhiều bài ngẫu nhiên vào các nhóm
    Mỗi nhóm sẽ nhận 1 bài ngẫu nhiên dựa trên priority (weighted random)
    
    Args:
        account: FacebookAccount instance
        posts: QuerySet of Post instances
        groups: List of FacebookGroup instances
    
    Returns:
        results: List of dicts with posting results (includes 'post' field)
    """
    automation = FacebookAutomation()
    results = []
    
    try:
        await automation.initialize()
        
        # Đăng nhập
        print(f"Đang đăng nhập với tài khoản: {account.email}")
        from core.utils import decrypt_password
        password = decrypt_password(account.password)
 
        success, cookies, error = await automation.login(
            account.email,
            password,
            account.cookies
        )
        if not success:
            return [{
                'group': None,
                'post': None,
                'success': False,
                'error': f"Đăng nhập thất bại: {error}"
            }]
        
        # Cập nhật cookies
        from asgiref.sync import sync_to_async
        account.cookies = cookies
        account.last_login = datetime.now()
        await sync_to_async(account.save)()
        
        # Đợi FB ổn định sau login
        print("⏳ Đợi Facebook ổn định sau đăng nhập...")
        await automation.random_delay(3, 5)
        
        # Chuẩn bị weighted random cho posts
        posts_list = list(posts)
        weights = [post.priority for post in posts_list]
        
        # Đăng bài vào từng nhóm
        for i, group in enumerate(groups):
            # Chọn ngẫu nhiên 1 bài theo priority
            selected_post = random.choices(posts_list, weights=weights, k=1)[0]
            
            print(f"\n[{i+1}/{len(groups)}] Đang đăng vào nhóm: {group.name}")
            print(f"Bài viết được chọn: {selected_post.title} (Priority: {selected_post.priority})")
            
            # Lấy danh sách ảnh
            image_paths = selected_post.images if isinstance(selected_post.images, list) else []
            
            # Đăng bài
            success, error = await automation.post_to_group(
                group.url,
                selected_post.content,
                image_paths
            )
            
            results.append({
                'group': group,
                'post': selected_post,
                'success': success,
                'error': error
            })
            
            # Delay giữa các lần đăng
            if i < len(groups) - 1:
                delay_time = random.randint(30, 60)
                print(f"Chờ {delay_time} giây trước khi đăng bài tiếp...")
                await asyncio.sleep(delay_time)
        
    except Exception as e:
        results = [{
            'group': None,
            'post': None,
            'success': False,
            'error': f"Lỗi không xác định: {str(e)}"
        }]
    finally:
        await automation.close()
    
    return results


async def post_with_multiple_accounts(accounts, posts, groups, mode='single'):
    """
    Helper function để đăng bài với nhiều tài khoản
    Chia đều groups cho các accounts và đăng tuần tự
    
    Args:
        accounts: QuerySet of FacebookAccount instances
        posts: QuerySet of Post instances
        groups: List of FacebookGroup instances
        mode: 'single' hoặc 'random'
    
    Returns:
        results: List of dicts with posting results (includes 'account', 'post', 'group')
    """
    from core.utils import divide_groups_among_accounts
    
    # Chia đều groups cho các accounts
    distribution = divide_groups_among_accounts(accounts, groups)
    
    all_results = []
    accounts_list = list(accounts)
    posts_list = list(posts)
    
    # Đăng bài tuần tự cho từng account
    for account_index, (account, assigned_groups) in enumerate(distribution.items()):
        print(f"\n{'='*60}")
        print(f"[Account {account_index + 1}/{len(accounts_list)}] Đang xử lý: {account.email}")
        print(f"Đã gán {len(assigned_groups)} nhóm cho tài khoản này")
        print(f"{'='*60}")
        
        automation = FacebookAutomation()
        
        try:
            await automation.initialize()
            
            # Đăng nhập
            print(f"Đang đăng nhập với tài khoản: {account.email}")
            from core.utils import decrypt_password
            password = decrypt_password(account.password)
            
            success, cookies, error = await automation.login(
                account.email,
                password,
                account.cookies
            )
            
            if not success:
                # Nếu login thất bại, báo lỗi cho tất cả groups của account này
                for group in assigned_groups:
                    all_results.append({
                        'account': account,
                        'group': group,
                        'post': posts_list[0] if posts_list else None,
                        'success': False,
                        'error': f"Đăng nhập thất bại: {error}"
                    })
                continue
            
            # Cập nhật cookies
            from asgiref.sync import sync_to_async
            account.cookies = cookies
            account.last_login = datetime.now()
            await sync_to_async(account.save)()
            
            # Đợi FB ổn định sau login
            print("⏳ Đợi Facebook ổn định sau đăng nhập...")
            await automation.random_delay(3, 5)
            
            # Đăng bài vào các nhóm được gán
            if mode == 'random':
                # Random mode: mỗi nhóm nhận 1 bài ngẫu nhiên theo priority
                weights = [post.priority for post in posts_list]
                
                for i, group in enumerate(assigned_groups):
                    selected_post = random.choices(posts_list, weights=weights, k=1)[0]
                    
                    print(f"\n[{i+1}/{len(assigned_groups)}] Đang đăng vào nhóm: {group.name}")
                    print(f"Bài viết được chọn: {selected_post.title} (Priority: {selected_post.priority})")
                    
                    image_paths = selected_post.images if isinstance(selected_post.images, list) else []
                    
                    success, error = await automation.post_to_group(
                        group.url,
                        selected_post.content,
                        image_paths
                    )
                    
                    all_results.append({
                        'account': account,
                        'group': group,
                        'post': selected_post,
                        'success': success,
                        'error': error
                    })
                    
                    # Delay giữa các lần đăng
                    if i < len(assigned_groups) - 1:
                        delay_time = random.randint(30, 60)
                        print(f"Chờ {delay_time} giây trước khi đăng bài tiếp...")
                        await asyncio.sleep(delay_time)
            
            else:
                # Single mode: đăng 1 bài vào tất cả nhóm
                post = posts_list[0]
                image_paths = post.images if isinstance(post.images, list) else []
                
                for i, group in enumerate(assigned_groups):
                    print(f"\n[{i+1}/{len(assigned_groups)}] Đang đăng vào nhóm: {group.name}")
                    
                    success, error = await automation.post_to_group(
                        group.url,
                        post.content,
                        image_paths
                    )
                    
                    all_results.append({
                        'account': account,
                        'group': group,
                        'post': post,
                        'success': success,
                        'error': error
                    })
                    
                    # Delay giữa các lần đăng
                    if i < len(assigned_groups) - 1:
                        delay_time = random.randint(30, 60)
                        print(f"Chờ {delay_time} giây trước khi đăng bài tiếp...")
                        await asyncio.sleep(delay_time)
        
        except Exception as e:
            # Nếu có lỗi với account này, báo lỗi cho tất cả groups
            for group in assigned_groups:
                all_results.append({
                    'account': account,
                    'group': group,
                    'post': posts_list[0] if posts_list else None,
                    'success': False,
                    'error': f"Lỗi không xác định: {str(e)}"
                })
        finally:
            await automation.close()
        
        # Delay giữa các accounts
        if account_index < len(accounts_list) - 1:
            delay_time = random.randint(60, 120)
            print(f"\n{'='*60}")
            print(f"Hoàn thành account {account.email}")
            print(f"Chờ {delay_time} giây trước khi chuyển sang account tiếp theo...")
            print(f"{'='*60}\n")
            await asyncio.sleep(delay_time)
    
    return all_results

