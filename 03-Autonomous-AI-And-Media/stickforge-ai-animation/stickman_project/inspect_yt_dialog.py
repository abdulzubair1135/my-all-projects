import time
import chrome_session

def inspect_dialog():
    page = chrome_session.get_or_open_page("studio.youtube.com", "https://studio.youtube.com", reuse=True)
    time.sleep(2)
    upload_btn = page.wait_for_selector('#create-icon, button:has-text("Create"), [aria-label*="Create" i]', timeout=15000)
    upload_btn.click()
    time.sleep(1)
    page.click('text="Upload videos", #text-item-0')
    time.sleep(2)

    file_input = page.wait_for_selector('input[type="file"]', timeout=10000)
    file_input.set_input_files(r"pipeline_output\auto_1794387093_1.mp4")
    print("[*] Upload started, waiting 6 seconds...")
    time.sleep(6)

    # Inspect all radio buttons and next button
    radios = page.locator('tp-yt-paper-radio-button').all()
    print(f"Total radio buttons: {len(radios)}")
    for i, r in enumerate(radios):
        print(f"Radio {i}: name={r.get_attribute('name')}, text={r.inner_text().strip()[:40]}, checked={r.get_attribute('aria-checked')}")

    next_btns = page.locator('#next-button').all()
    print(f"Total next buttons: {len(next_btns)}")
    for i, b in enumerate(next_btns):
        print(f"Next {i}: hidden={b.get_attribute('hidden')}, aria-disabled={b.get_attribute('aria-disabled')}, visible={b.is_visible()}")

    page.screenshot(path="yt_studio_inspect.png")
    print("[*] Screenshot saved: yt_studio_inspect.png")

if __name__ == "__main__":
    inspect_dialog()
