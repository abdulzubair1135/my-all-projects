import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def test_jump_visibility():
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
        print("File attached! Waiting 6s...")
        await asyncio.sleep(6)
        
        # Select not made for kids
        not_kids = page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK'], [name='NOT_MADE_FOR_KIDS']")
        await not_kids.first.scroll_into_view_if_needed()
        await not_kids.first.click()
        print("Clicked not for kids")
        await asyncio.sleep(1)
        
        # Click step-badge-3 (Visibility)
        badge = page.locator("#step-badge-3")
        if await badge.count() > 0:
            print("Clicking step-badge-3 (Visibility)...")
            await badge.first.click()
            await asyncio.sleep(2)
            
        # Check if public radio is visible
        public_radio = page.locator("tp-yt-paper-radio-button[name='PUBLIC'], [aria-label*='Public' i]")
        is_pub_vis = await public_radio.first.is_visible()
        print(f"Public radio visible after step-badge-3 click: {is_pub_vis}")
        
        # If not, try next-button with scroll_into_view
        if not is_pub_vis:
            next_btn = page.locator("#next-button")
            for i in range(3):
                await next_btn.first.scroll_into_view_if_needed()
                await next_btn.first.click()
                print(f"Clicked next-button {i+1}")
                await asyncio.sleep(2)
            is_pub_vis = await public_radio.first.is_visible()
            print(f"Public radio visible after next-button clicks: {is_pub_vis}")
            
        # Close
        close_icon = page.locator("#ytcp-uploads-dialog-close-button, #close-button")
        if await close_icon.count() > 0:
            await close_icon.first.click()
            
        await context.close()

if __name__ == "__main__":
    asyncio.run(test_jump_visibility())
