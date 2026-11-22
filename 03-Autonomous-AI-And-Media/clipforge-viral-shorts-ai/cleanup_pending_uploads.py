import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def cleanup_pending():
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
        await page.goto("https://studio.youtube.com/channel/UCn5L2xpM0COAZjc1oRmYHAQ/videos/short", wait_until="networkidle")
        await asyncio.sleep(4)

        for _ in range(10):
            cancel_btns = page.locator("button:has-text('Cancel upload'), ytcp-button:has-text('Cancel upload')")
            cnt = await cancel_btns.count()
            print(f"Pending uploads with 'Cancel upload' button: {cnt}")
            if cnt == 0:
                break
            # Click first cancel upload
            await cancel_btns.first.click()
            await asyncio.sleep(2)
            # Confirm cancel dialog if it appears
            confirm_btn = page.locator("ytcp-button:has-text('Cancel upload'), button:has-text('Cancel upload'), #confirm-button")
            if await confirm_btn.count() > 0:
                # Find the one in the confirmation dialog
                dialog_btn = page.locator("ytcp-confirmation-dialog button:has-text('Cancel upload'), ytcp-confirmation-dialog #confirm-button, [role='dialog'] button:has-text('Cancel upload')")
                if await dialog_btn.count() > 0:
                    await dialog_btn.first.click()
                    await asyncio.sleep(2)
            await asyncio.sleep(2)

        await page.screenshot(path="data/outputs/after_cleanup_content.png")
        print("Cleaned up! Screenshot saved to data/outputs/after_cleanup_content.png")
        await context.close()

if __name__ == "__main__":
    asyncio.run(cleanup_pending())
