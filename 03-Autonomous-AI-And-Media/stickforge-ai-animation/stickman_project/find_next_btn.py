import time
import chrome_session

def check_next():
    page = chrome_session.get_or_open_page("studio.youtube.com", "https://studio.youtube.com", reuse=True)
    time.sleep(2)
    
    # Check dialog and buttons
    btns = page.locator('#next-button').all()
    print(f"Total #next-button elements: {len(btns)}")
    for i, b in enumerate(btns):
        print(f"Btn {i}: visible={b.is_visible()}, hiddenAttr={b.get_attribute('hidden')}, innerText={b.inner_text()}")

    # Find the visible one
    for i, b in enumerate(btns):
        if b.is_visible():
            print(f"--> FOUND VISIBLE NEXT BUTTON AT INDEX {i}!")
            b.click(force=True)
            print("--> Clicked successfully!")
            break

if __name__ == "__main__":
    check_next()
