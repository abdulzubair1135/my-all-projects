import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def check_studio():
    brave_exe = Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe")
    profile_dir = Path("data/brave_youtube_profile")
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            executable_path=str(brave_exe),
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else await context.new_page()
        print("Navigating to https://studio.youtube.com/ ...")
        await page.goto("https://studio.youtube.com/", wait_until="domcontentloaded")
        await asyncio.sleep(6)
        print(f"Current URL: {page.url}")
        
        # Click on Content in sidebar if present
        content_btn = page.locator("#menu-item-1, a[test-id='content'], ytcp-navigation-item:has-text('Content'), [aria-label*='Content' i]")
        if await content_btn.count() > 0:
            print("Clicking Content menu...")
            await content_btn.first.click()
            await asyncio.sleep(4)
            print(f"After Content click URL: {page.url}")

        # Check Shorts tab
        shorts_tab = page.locator("tp-yt-paper-tab:has-text('Shorts')")
        if await shorts_tab.count() > 0:
            print("Clicking Shorts tab...")
            await shorts_tab.first.click()
            await asyncio.sleep(3)

        rows = page.locator("#video-title, ytcp-video-list-cell-video #video-title, a#video-title, [id='video-title']")
        count = await rows.count()
        print(f"Found {count} video rows in YouTube Studio:")
        for i in range(min(count, 15)):
            txt = await rows.nth(i).inner_text()
            print(f" - {txt.strip()}")
        
        ss_path = Path("data/outputs/studio_dashboard_check.png")
        await page.screenshot(path=str(ss_path))
        print(f"Screenshot saved to {ss_path}")
        await context.close()

if __name__ == "__main__":
    asyncio.run(check_studio())
