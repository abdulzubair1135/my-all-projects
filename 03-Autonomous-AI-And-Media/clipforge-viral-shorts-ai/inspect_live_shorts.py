import asyncio
import sys
from pathlib import Path
from playwright.async_api import async_playwright

async def inspect_shorts():
    brave_exe = Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe")
    profile_dir = Path("data/brave_youtube_profile")
    
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            executable_path=str(brave_exe),
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else await context.new_page()
        print("Navigating to YouTube Studio Shorts tab...", flush=True)
        await page.goto("https://studio.youtube.com/channel/UCn5L2xpM0COAZjc1oRmYHAQ/videos/short", wait_until="domcontentloaded")
        await asyncio.sleep(6)
        
        # Take screenshot of the Content -> Shorts page
        screenshot_path = Path("data/outputs/current_studio_shorts.png")
        await page.screenshot(path=str(screenshot_path), full_page=False)
        print(f"Screenshot saved to {screenshot_path}", flush=True)
        
        # Extract video rows/titles
        rows = await page.locator("ytcp-video-row, #row-container").all()
        print(f"Total video rows found: {len(rows)}", flush=True)
        for i, row in enumerate(rows[:10]):
            text = await row.inner_text()
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            print(f"Row {i+1}: {lines[:4]}", flush=True)
            
        await context.close()

if __name__ == "__main__":
    asyncio.run(inspect_shorts())
