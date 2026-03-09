import asyncio
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout


async def test_login_button():
    async with async_playwright() as p:
        # Mở Chromium, có giao diện cho dễ quan sát
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        # Vào trang Facebook
        await page.goto("https://www.facebook.com/", wait_until="domcontentloaded")

        try:
            print("🔍 Đang tìm nút đăng nhập...")
            # Selector giống trong project: button[name="login"]
            # login_button = await page.try_selectors('span:has-text("Đăng nhập")', wait_timeout=10000)
            login_button = await page.wait_for_selector('[aria-label="Log in"]', timeout=10000)
            # Nếu tìm được thì click thử
            await login_button.click()
            print("✅ Đã tìm thấy và click nút đăng nhập thành công")
        except PlaywrightTimeout:
            print("❌ Không tìm thấy nút đăng nhập trong 10 giây")
        finally:
            # Đợi một chút để bạn nhìn kết quả trên màn hình
            await asyncio.sleep(100000)
            await browser.close()


if __name__ == "__main__":
    asyncio.run(test_login_button())