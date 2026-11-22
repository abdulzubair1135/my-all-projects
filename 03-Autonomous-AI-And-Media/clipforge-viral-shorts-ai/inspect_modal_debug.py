import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def inspect_upload_modal():
    brave_exe = Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe")
    profile_dir = Path("data/brave_youtube_profile")
    video_path = Path("data/outputs/autonomous_viral_latest.mp4")
    
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            executable_path=str(brave_exe),
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else await context.new_page()
        print("Navigating to YouTube Studio...")
        await page.goto("https://studio.youtube.com/", wait_until="domcontentloaded")
        await asyncio.sleep(5)
        
        upload_btn = page.locator("#upload-button, [aria-label='Create'], #create-icon, ytcp-button#create-icon, #upload-icon")
        await upload_btn.first.click()
        await asyncio.sleep(2)
        
        upload_video_item = page.locator("tp-yt-paper-item:has-text('Upload videos'), ytcp-text-menu-item:has-text('Upload videos'), #text-item-0")
        if await upload_video_item.count() > 0 and await upload_video_item.first.is_visible():
            await upload_video_item.first.click()
            await asyncio.sleep(2)
            
        file_input = page.locator("input[type='file']")
        await file_input.wait_for(state="attached", timeout=20000)
        await file_input.first.set_input_files(str(video_path))
        print("File attached! Waiting 8 seconds...")
        await asyncio.sleep(8)
        
        # Take screenshot of the modal
        await page.screenshot(path="data/outputs/upload_modal_debug.png")
        print("Screenshot saved to data/outputs/upload_modal_debug.png")
        
        # Inspect all buttons inside modal or dialog
        buttons = await page.locator("ytcp-button, button, #next-button").all()
        print(f"Total buttons found: {len(buttons)}")
        for b in buttons:
            try:
                b_id = await b.get_attribute("id")
                b_text = await b.inner_text()
                b_vis = await b.is_visible()
                b_en = await b.is_enabled()
                if b_vis or "next" in str(b_id).lower() or "next" in str(b_text).lower():
                    print(f"Button: id={b_id}, text='{b_text.strip()}', visible={b_vis}, enabled={b_en}")
            except Exception:
                pass
                
        # Close without publishing
        close_icon = page.locator("#close-button, [aria-label='Close']")
        if await close_icon.count() > 0 and await close_icon.first.is_visible():
            await close_icon.first.click()
            await asyncio.sleep(2)
            
        await context.close()

if __name__ == "__main__":
    asyncio.run(inspect_upload_modal())
