import sys
import asyncio
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import settings
from core.logger import logger
from playwright.async_api import async_playwright

async def setup_brave_session():
    brave_exe = Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe")
    profile_dir = settings.DATA_DIR / "brave_youtube_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("CLIPFORGE AI - BRAVE BROWSER YOUTUBE STUDIO SESSION SETUP")
    print(f"Target Gmail: boyundertheaim@gmail.com")
    print(f"Brave Profile: {profile_dir.resolve()}")
    print("=" * 60)
    print("Launching Brave Browser...")
    print("Please make sure you are logged into YouTube Studio with:")
    print("  boyundertheaim@gmail.com")
    print("Once logged in, simply close the browser window. Session will persist permanently.")
    print("=" * 60)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            executable_path=str(brave_exe),
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--start-maximized"
            ],
            viewport=None
        )

        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://studio.youtube.com", wait_until="domcontentloaded")
        
        print("\nBrave Browser opened. Press Ctrl+C in this terminal when finished.")
        try:
            while not context.pages[0].is_closed():
                await asyncio.sleep(2)
        except Exception:
            pass
        finally:
            await context.close()
            print("Session saved successfully!")

if __name__ == "__main__":
    asyncio.run(setup_brave_session())
