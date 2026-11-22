import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def inspect_current_channel():
    brave_exe = Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe")
    profile_dir = Path("data/brave_youtube_profile")
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            executable_path=str(brave_exe),
            headless=False,
            args=["--disable-blink-features=AutomationControlled", "--start-maximized"],
            viewport=None
        )
        page = context.pages[0] if context.pages else await context.new_page()
        print("Navigating to https://studio.youtube.com/ ...")
        await page.goto("https://studio.youtube.com/", wait_until="networkidle")
        await asyncio.sleep(4)
        
        # Navigate to Content
        content_url = page.url.rstrip("/") + "/videos/short"
        if "channel/" in page.url:
            parts = page.url.split("/")
            for i, part in enumerate(parts):
                if part == "channel" and i + 1 < len(parts):
                    cid = parts[i+1].split("?")[0]
                    content_url = f"https://studio.youtube.com/channel/{cid}/videos/short"
                    break
        print(f"Going to Content page: {content_url}")
        await page.goto(content_url, wait_until="networkidle")
        await asyncio.sleep(4)
        
        titles = []
        rows = page.locator("#video-title, ytcp-video-list-cell-video #video-title, a#video-title")
        count = await rows.count()
        print(f"Total videos listed: {count}")
        for i in range(count):
            t = await rows.nth(i).inner_text()
            titles.append(t.strip())
            print(f"[{i+1}] {t.strip()}")
            
        await page.screenshot(path="data/outputs/verified_channel_videos.png")
        print("Screenshot saved to data/outputs/verified_channel_videos.png")
        await context.close()
        return titles

if __name__ == "__main__":
    asyncio.run(inspect_current_channel())
