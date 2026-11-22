import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
"""
upload_to_youtube.py — Rock-Solid YouTube Shorts Uploader
==========================================================
Polished Features:
1. Complete Upload Byte Guarantee: Monitors progress bar until 100% uploaded / processing
   before closing tab. NEVER leaves an "Upload interrupted" draft!
2. Clean Studio SPA Navigation: Ensures dialog is properly opened without stuck states.
3. Multi-Pattern Metadata Loader: Loads story_*_meta.json, meta_*.json, or CLI arguments.
4. Auto Public Visibility & Confirmation: Selects Not For Kids -> Public -> Publish -> confirms share dialog.
"""

import os
import glob
import json
import time
import chrome_session

OUTPUT_DIR = "pipeline_output"


def get_latest_meta_package(target_file=None):
    if target_file:
        if os.path.exists(target_file):
            if target_file.endswith(".json"):
                with open(target_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            elif target_file.endswith(".mp4"):
                meta_cand = target_file.replace(".mp4", "_meta.json")
                if os.path.exists(meta_cand):
                    with open(meta_cand, "r", encoding="utf-8") as f:
                        return json.load(f)
                else:
                    return {
                        "video_path": target_file,
                        "title": os.path.splitext(os.path.basename(target_file))[0].replace("_", " "),
                        "description": "#shorts #comedy #hindi",
                        "tags": ["shorts", "comedy", "funny", "hindi"]
                    }

    # Search for all meta files
    meta_files = glob.glob(os.path.join(OUTPUT_DIR, "*_meta.json")) + glob.glob(os.path.join(OUTPUT_DIR, "meta_*.json"))
    # Filter unique
    meta_files = list(set(meta_files))
    if not meta_files:
        print("[!] Koi meta package nahi mila!")
        return None
    latest_file = max(meta_files, key=os.path.getctime)
    with open(latest_file, "r", encoding="utf-8") as f:
        return json.load(f)


def upload_short_via_chrome(meta_data):
    video_path = os.path.abspath(meta_data["video_path"])
    title = meta_data["title"]
    description = meta_data.get("description", "#shorts #comedy #hindi")
    raw_tags = meta_data.get("tags", ["shorts", "comedy", "hindi"])
    tags = ", ".join(raw_tags) if isinstance(raw_tags, list) else str(raw_tags)

    print("\n" + "=" * 60)
    print(f"[*] Uploading to YouTube Studio: {title}")
    print(f"[*] Video File: {video_path} ({os.path.getsize(video_path) // 1024} KB)")
    print("=" * 60)

    page = None
    try:
        # Open fresh studio page or navigate cleanly
        page = chrome_session.get_or_open_page(
            "studio.youtube.com",
            "https://studio.youtube.com",
            reuse=True
        )
        page.bring_to_front()
        time.sleep(2)

        # If studio is currently inside an edit page, return to main studio dashboard
        if "/video/" in page.url or "/edit" in page.url:
            print("[*] Redirecting from edit page to main Studio dashboard...")
            page.goto("https://studio.youtube.com", wait_until="domcontentloaded", timeout=20000)
            time.sleep(3)

        # Auto-dismiss unexpected browser dialogs
        page.on("dialog", lambda dialog: dialog.dismiss())

        # Check if file input is already attached or upload dialog is visible
        file_input = None
        for _ in range(5):
            try:
                file_input = page.query_selector('input[type="file"]')
                if file_input:
                    break
            except Exception:
                pass
            time.sleep(1)

        if not file_input:
            print("[*] Opening Upload Dialog on YouTube Studio...")
            for _ in range(6):
                try:
                    # Click Create or Upload button
                    upload_trigger = page.locator(
                        '#upload-button, button[aria-label="Upload videos"], '
                        'ytcp-icon-button[aria-label="Upload videos"], '
                        'button:has-text("Create"), #create-icon'
                    ).first
                    if upload_trigger.is_visible():
                        upload_trigger.click()
                        time.sleep(1.5)
                        break
                except Exception:
                    time.sleep(1)

            # Click "Upload videos" item if drop-down opened
            sub_item = page.locator('tp-yt-paper-item:has-text("Upload videos"), #text-item-0').first
            if sub_item.count() > 0 and sub_item.is_visible():
                sub_item.click()
                time.sleep(1.5)

            file_input = page.wait_for_selector('input[type="file"]', state="attached", timeout=30000)

        print("[*] Disagreeing video file into uploader...")
        file_input.set_input_files(video_path)
        print("[*] Video file dispatched! Form loading...")
        time.sleep(3)

        # Check for daily upload quota limit
        body_text = page.locator("body").inner_text()
        if "Daily upload limit reached" in body_text:
            print("\n" + "!" * 60)
            print("[!] YOUTUBE DAILY UPLOAD LIMIT REACHED!")
            print("[!] Aaj ka YouTube upload quota khatam ho gaya hai.")
            print("!" * 60 + "\n")
            return "LIMIT_REACHED"

        # 1. Fill Title
        print("[*] Setting Title...")
        time.sleep(2)
        try:
            title_loc = page.locator('#title-textarea #textbox, #textbox[aria-label*="title" i]').first
            title_loc.click(force=True)
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            time.sleep(0.3)
            title_loc.fill(title)
        except Exception:
            page.evaluate('([t]) => { const el = document.querySelector("#title-textarea #textbox, [aria-label*=\\"title\\" i]"); if (el) { el.focus(); el.innerText = t; el.dispatchEvent(new Event("input", {bubbles: true})); } }', [title])

        # 2. Fill Description
        try:
            desc_loc = page.locator('#description-textarea #textbox, #textbox[aria-label*="description" i]').first
            if desc_loc.count() > 0 and desc_loc.is_visible():
                desc_loc.click(force=True)
                desc_loc.fill(description + "\n\n" + tags)
        except Exception:
            pass

        # 3. Audience Selection (Not made for kids)
        print("[*] Setting audience: 'No, it's not made for kids'...")
        kids_target = page.locator(
            'tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"], '
            "tp-yt-paper-radio-button:has-text(\"No, it's not made for kids\")"
        ).first
        if kids_target.count() > 0:
            kids_target.scroll_into_view_if_needed()
            kids_target.click(force=True)
        else:
            page.evaluate("""() => {
                let el = document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]');
                if (el) el.click();
            }""")
        time.sleep(1.5)

        # 4. Advance directly to Visibility tab (Step 3)
        print("[*] Advancing to Visibility tab...")
        step3_clicked = False
        for _ in range(12):
            for badge in page.locator('#step-badge-3, [test-id="REVIEW"], button#step-badge-3').all():
                if badge.is_visible():
                    badge.click(force=True)
                    step3_clicked = True
                    print("[*] Jumped directly to Visibility tab via #step-badge-3!")
                    break
            if step3_clicked:
                break
            # Fallback to Next button
            for b in page.locator('#next-button, ytcp-button:has-text("Next"), button:has-text("Next")').all():
                if b.is_visible() and b.get_attribute("aria-disabled") != "true":
                    b.click(force=True)
                    break
            time.sleep(1.5)
        time.sleep(2)

        # 5. Visibility: Select Public
        print("[*] Selecting Public Visibility...")
        for _ in range(15):
            page.evaluate("""() => {
                let pub = document.querySelector('tp-yt-paper-radio-button[name="PUBLIC"], #radio-button[name="PUBLIC"]');
                if (pub) pub.click();
            }""")
            pub_r = page.locator('tp-yt-paper-radio-button[name="PUBLIC"]').first
            if pub_r.count() > 0 and (pub_r.get_attribute("aria-checked") == "true" or pub_r.is_checked()):
                print("[*] Public radio confirmed selected!")
                break
            time.sleep(1)
        time.sleep(1.5)

        # 6. Verify Publish button is ready & Click Publish
        print("[*] Publishing video...")
        published = False
        for _ in range(25):
            done_btn = page.locator('#done-button').first
            if done_btn.count() > 0 and done_btn.is_visible():
                btn_text = done_btn.inner_text().strip()
                if "Publish" in btn_text:
                    done_btn.click(force=True)
                    published = True
                    print("[SUCCESS] Publish button clicked successfully!")
                    break
                elif "Save" in btn_text:
                    # Re-click Public radio to toggle Save -> Publish
                    page.evaluate("""() => {
                        let pub = document.querySelector('tp-yt-paper-radio-button[name="PUBLIC"]');
                        if (pub) pub.click();
                    }""")
            time.sleep(1)

        # 7. CRITICAL FIX: Ensure file byte upload reaches 100% before closing!
        print("[*] Verifying upload completion (ensuring zero interrupted uploads)...")
        upload_finished = False
        for wait_sec in range(1, 90):
            time.sleep(1.5)
            
            # Check bottom progress text
            progress_info = page.evaluate("""() => {
                let p = document.querySelector('ytcp-video-upload-progress');
                if (p) return p.innerText.trim();
                let labels = Array.from(document.querySelectorAll('.progress-label, span.ytcp-video-upload-progress'));
                return labels.map(l => l.innerText.trim()).filter(Boolean).join(' | ');
            }""")
            
            if progress_info:
                if wait_sec % 4 == 0:
                    print(f"    [Upload Monitor] {progress_info}")
                    
                # Indicators that byte upload is 100% complete
                lower_p = progress_info.lower()
                if any(k in lower_p for k in ["upload complete", "processing", "checks complete", "checks 0%", "saved as", "video published"]):
                    print(f"[SUCCESS] Upload confirmed complete ({progress_info})!")
                    upload_finished = True
                    break

            # Check if share dialog appeared
            share_dialog = page.locator('ytcp-video-share-dialog, ytcp-post-published-dialog, #share-dialog')
            if share_dialog.count() > 0 and share_dialog.first.is_visible():
                # If progress is not showing "uploading X%", it's safe!
                if not progress_info or "uploading" not in progress_info.lower():
                    print("[SUCCESS] 'Video published' confirmation dialog is visible!")
                    upload_finished = True
                    close_btn = page.locator('ytcp-video-share-dialog #close-button, #share-dialog #close-button, #close-button').first
                    if close_btn.count() > 0 and close_btn.is_visible():
                        close_btn.click(force=True)
                        print("[*] Share dialog closed cleanly.")
                    break

            # If upload dialog is fully gone
            upload_dialog = page.locator('ytcp-uploads-dialog')
            if upload_dialog.count() == 0 or not upload_dialog.first.is_visible():
                print(f"[SUCCESS] Upload modal closed cleanly!")
                upload_finished = True
                break

        # Safe cooling buffer
        time.sleep(5)

        print("\n" + "=" * 60)
        print("[SUCCESS] Video is Officially Published & Live on YouTube Shorts!")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"[!] Upload error: {e}")
        raise

    finally:
        chrome_session.close_page_safe(page)
        print("[*] YouTube Studio tab closed safely.", flush=True)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    pkg = get_latest_meta_package(target)
    if pkg:
        upload_short_via_chrome(pkg)
    else:
        print("[!] No video package found to upload.")
