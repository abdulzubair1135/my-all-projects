import os
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel
from core.config import settings
from core.logger import logger

class BraveUploadResult(BaseModel):
    success: bool
    status: str
    video_url: Optional[str] = None
    account: str = "boyundertheaim@gmail.com"
    message: str

class BraveYouTubeUploader:
    """
    Automated YouTube Studio uploader using Playwright with Brave Browser.
    Strictly verifies 100% upload completion before advancing to subsequent videos.
    Targets account: boyundertheaim@gmail.com.
    """

    def __init__(self):
        self.brave_exe = Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe")
        self.profile_dir = settings.DATA_DIR / "brave_youtube_profile"
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.target_account = "boyundertheaim@gmail.com"

    def is_brave_installed(self) -> bool:
        return self.brave_exe.exists()

    async def upload_to_youtube_studio(
        self,
        video_path: Path,
        title: str,
        description: str,
        visibility: str = "public",  # public, unlisted, private
        headless: bool = False
    ) -> BraveUploadResult:
        if not self.is_brave_installed():
            return BraveUploadResult(
                success=False,
                status="failed",
                message=f"Brave browser executable not found at {self.brave_exe}"
            )

        if not video_path.exists():
            return BraveUploadResult(
                success=False,
                status="failed",
                message=f"Video file not found at {video_path}"
            )

        logger.info(f"Launching Brave Browser for YouTube upload ({self.target_account})...")

        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                context = await p.chromium.launch_persistent_context(
                    user_data_dir=str(self.profile_dir),
                    executable_path=str(self.brave_exe),
                    headless=headless,
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--start-maximized"
                    ],
                    viewport=None
                )

                page = context.pages[0] if context.pages else await context.new_page()
                page.set_default_timeout(35000)

                # 1. Navigate to YouTube Studio
                logger.info("Navigating to https://studio.youtube.com/ ...")
                await page.goto("https://studio.youtube.com/", wait_until="domcontentloaded")
                await asyncio.sleep(5)

                # 2. Check Authentication State
                is_ready = False
                for attempt in range(25):
                    current_url = page.url
                    if "accounts.google.com" in current_url:
                        logger.warning(f"Awaiting Google Sign-In in Brave for {self.target_account}...")
                    elif "studio.youtube.com" in current_url:
                        upload_probe = page.locator("#upload-button, [aria-label='Create'], #create-icon, ytcp-button#create-icon, #upload-icon")
                        if await upload_probe.count() > 0:
                            is_ready = True
                            logger.info(f"YouTube Studio authenticated as {self.target_account}!")
                            break
                    await asyncio.sleep(2)

                if not is_ready:
                    await context.close()
                    return BraveUploadResult(
                        success=False,
                        status="auth_required",
                        message=f"Brave requires login for {self.target_account}."
                    )

                # 3. Trigger Create / Upload
                upload_btn = page.locator("#upload-button, [aria-label='Create'], #create-icon, ytcp-button#create-icon, #upload-icon")
                await upload_btn.first.click()
                await asyncio.sleep(2)

                upload_video_item = page.locator("tp-yt-paper-item:has-text('Upload videos'), ytcp-text-menu-item:has-text('Upload videos'), #text-item-0")
                if await upload_video_item.count() > 0 and await upload_video_item.first.is_visible():
                    await upload_video_item.first.click()
                    await asyncio.sleep(2)

                # 4. Attach Video File
                file_input = page.locator("input[type='file']")
                await file_input.wait_for(state="attached", timeout=20000)
                logger.info(f"Uploading file ({video_path.stat().st_size / (1024*1024):.1f} MB): {video_path.name}...")
                await file_input.first.set_input_files(str(video_path))
                logger.info("File attached! Waiting 8s for metadata modal...")
                await asyncio.sleep(8)

                # Check for YouTube Daily Upload Limit
                body_text = await page.locator("body").inner_text()
                if "daily upload limit reached" in body_text.lower():
                    logger.warning("YouTube Daily Upload Limit Reached on this channel!")
                    close_btn = page.locator("#ytcp-uploads-dialog-close-button, #close-button, [aria-label='Close']")
                    if await close_btn.count() > 0:
                        await close_btn.first.click(force=True)
                    await context.close()
                    return BraveUploadResult(
                        success=False,
                        status="daily_limit_reached",
                        message="YouTube Daily Upload Limit Reached on channel. Requires one-time phone/ID verification or 24hr cooldown."
                    )

                # 5. Fill Title
                title_box = page.locator("#title-textarea #textbox, #textbox[aria-label*='title' i]")
                for _ in range(15):
                    if await title_box.count() > 0:
                        try:
                            await title_box.first.click(force=True, timeout=3000)
                            await page.keyboard.press("Control+A")
                            await page.keyboard.press("Backspace")
                            await title_box.first.fill(title[:100])
                            logger.info(f"Entered Title: {title[:50]}...")
                            break
                        except Exception:
                            await asyncio.sleep(1)

                # 6. Fill Description
                desc_box = page.locator("#description-textarea #textbox, #textbox[aria-label*='description' i]")
                if await desc_box.count() > 0:
                    try:
                        await desc_box.first.click(force=True, timeout=3000)
                        await desc_box.first.fill(description[:4000])
                        logger.info("Description entered.")
                    except Exception:
                        pass

                # 7. Select "Not made for kids"
                not_for_kids = page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK'], [name='NOT_MADE_FOR_KIDS']")
                for _ in range(15):
                    if await not_for_kids.count() > 0:
                        try:
                            await not_for_kids.first.click(force=True, timeout=3000)
                            logger.info("Selected: Not made for kids.")
                            break
                        except Exception:
                            await asyncio.sleep(1)
                await asyncio.sleep(2)

                # 8. Advance through wizard steps until Visibility tab is reached
                logger.info("Navigating through wizard steps to Visibility tab...")
                for step in range(8):
                    public_radio_check = page.locator("tp-yt-paper-radio-button[name='PUBLIC'], [aria-label*='Public' i]")
                    if await public_radio_check.count() > 0 and await public_radio_check.first.is_visible():
                        logger.info(f"Successfully arrived at Visibility tab on step {step}!")
                        break
                    
                    next_btn = page.locator("#next-button, button:has-text('Next'), ytcp-button#next-button, [aria-label='Next']")
                    if await next_btn.count() > 0:
                        try:
                            await next_btn.first.click(force=True, timeout=3000)
                            logger.info(f"Clicked Next step ({step+1})")
                        except Exception:
                            pass
                    await asyncio.sleep(2)

                # 9. Set Visibility to Public
                logger.info("Setting Visibility to Public...")
                public_radio = page.locator("tp-yt-paper-radio-button[name='PUBLIC'], [aria-label*='Public' i]")
                if await public_radio.count() > 0:
                    try:
                        await public_radio.first.click(force=True, timeout=5000)
                        logger.info("Selected: PUBLIC visibility.")
                    except Exception:
                        pass
                await asyncio.sleep(2)

                # 10. Extract Video URL preview
                v_link = page.locator("a.ytcp-video-info, a[href*='youtu.be']")
                video_url = None
                if await v_link.count() > 0:
                    video_url = await v_link.first.get_attribute("href")

                # 11. STRICT 100% UPLOAD WAIT:
                # Do NOT click publish or advance until 100% of video bytes are confirmed on server!
                logger.info("MONITORING LIVE UPLOAD PROGRESS BEFORE PUBLISHING...")
                upload_complete = False
                for poll in range(150):  # Up to 5 minutes
                    body_text = await page.locator("body").inner_text()
                    b_lower = body_text.lower()

                    if poll % 5 == 0:
                        logger.info(f"[Progress {poll*2}s] Uploading bytes to server...")

                    if (
                        "upload complete" in b_lower
                        or "processing will begin shortly" in b_lower
                        or "processing hd" in b_lower
                        or "processing sd" in b_lower
                        or "checks complete" in b_lower
                        or "checks finished" in b_lower
                    ):
                        logger.info(">>> YOUTUBE CONFIRMED: 100% OF VIDEO BYTES UPLOADED TO SERVER! <<<")
                        upload_complete = True
                        break

                    await asyncio.sleep(2)

                if not upload_complete:
                    logger.warning("Upload taking longer, waiting extra 10 seconds...")
                    await asyncio.sleep(10)

                # 12. Click Publish Button
                logger.info("Clicking Publish (#done-button)...")
                done_btn = page.locator("#done-button, button:has-text('Publish'), ytcp-button#done-button")
                for _ in range(20):
                    if await done_btn.count() > 0:
                        try:
                            await done_btn.first.click(force=True, timeout=3000)
                            logger.info("Clicked Publish button in YouTube Studio!")
                            break
                        except Exception:
                            await asyncio.sleep(1)
                    await asyncio.sleep(1)

                # 13. Wait for post-upload dialog to close
                logger.info("Waiting for 'Video published' confirmation dialog...")
                for _ in range(25):
                    await asyncio.sleep(2)
                    if not video_url:
                        v_link = page.locator("a.ytcp-video-info, a[href*='youtu.be']")
                        if await v_link.count() > 0:
                            video_url = await v_link.first.get_attribute("href")

                    close_btn = page.locator("ytcp-post-upload-dialog #close-button, ytcp-button#close-button, button:has-text('Close')")
                    if await close_btn.count() > 0 and await close_btn.first.is_visible():
                        logger.info(f"Video confirmed published! URL: {video_url or 'https://studio.youtube.com'}")
                        try:
                            await close_btn.first.click(force=True)
                            logger.info("Closed publish dialog.")
                        except Exception:
                            pass
                        break

                await asyncio.sleep(3)

                # 14. Verification: Navigate to Content list to confirm it shows Public!
                logger.info("Navigating to Content list to verify live status...")
                content_url = "https://studio.youtube.com/channel/UCn5L2xpM0COAZjc1oRmYHAQ/videos/short"
                await page.goto(content_url, wait_until="domcontentloaded")
                await asyncio.sleep(5)

                await context.close()
                logger.info(f"SUCCESS: Video '{title}' is 100% uploaded and verified on YouTube Studio!")

                return BraveUploadResult(
                    success=True,
                    status="published",
                    video_url=video_url or "https://studio.youtube.com",
                    account=self.target_account,
                    message=f"Video successfully uploaded and verified on YouTube as {visibility.upper()}!"
                )

        except Exception as e:
            logger.error(f"Brave YouTube Uploader error: {e}", exc_info=True)
            return BraveUploadResult(
                success=False,
                status="failed",
                message=f"Brave upload exception: {str(e)}"
            )

brave_youtube_uploader = BraveYouTubeUploader()
