import urllib.request
import json
import asyncio
import websockets

async def remove_error_and_send():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"], max_size=30*1024*1024) as ws:
        # 1. Click close on any failed attachments
        js_cleanup = """
        (() => {
            const closeBtns = document.querySelectorAll('button[aria-label*="close goosebumps"], .gem-attachment-close-button button');
            closeBtns.forEach(b => b.click());
            
            // Trigger input on ql-editor so Angular detects valid text
            const ed = document.querySelector('div.ql-editor');
            if (ed) {
                ed.focus();
                ed.dispatchEvent(new Event('input', { bubbles: true }));
                ed.dispatchEvent(new Event('change', { bubbles: true }));
            }

            return { closedCount: closeBtns.length };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_cleanup, "returnByValue": True}}))
        res_clean = json.loads(await ws.recv())
        print("[*] Cleaned error attachments:", res_clean["result"]["result"]["value"])

        await asyncio.sleep(1.0)

        # 2. Check Send button state
        js_check_send = """
        (() => {
            const btn = document.querySelector('button[aria-label="Send message"], gem-icon-button.send-button button');
            const parent = document.querySelector('gem-icon-button.send-button');
            return {
                btnAriaDisabled: btn ? btn.getAttribute('aria-disabled') : null,
                parentAriaDisabled: parent ? parent.getAttribute('aria-disabled') : null,
                disabled: btn ? btn.disabled : null
            };
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_check_send, "returnByValue": True}}))
        send_state = json.loads(await ws.recv())["result"]["result"]["value"]
        print("[*] Send button state:", send_state)

        # 3. If enabled, click Send button
        if send_state.get("btnAriaDisabled") != "true" and not send_state.get("disabled"):
            js_click = """
            (() => {
                const btn = document.querySelector('button[aria-label="Send message"], gem-icon-button.send-button button');
                if (btn) {
                    btn.click();
                    return true;
                }
                return false;
            })()
            """
            await ws.send(json.dumps({"id": 3, "method": "Runtime.evaluate", "params": {"expression": js_click, "returnByValue": True}}))
            click_res = json.loads(await ws.recv())["result"]["result"]["value"]
            print("[*] Send button clicked:", click_res)

        # 4. Stream response
        print("[*] Streaming response from Gemini in Chrome...")
        last_len = 0
        stable_count = 0
        final_text = ""

        for step in range(1, 90):
            await asyncio.sleep(2.0)
            js_read = """
            (() => {
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button.stop-button');
                const bubbles = Array.from(document.querySelectorAll('message-content, .message-content, model-response'));
                if (!bubbles.length) return { isStreaming: !!stopBtn, text: "" };
                const last = bubbles[bubbles.length - 1];
                return {
                    isStreaming: !!stopBtn,
                    text: last.innerText ? last.innerText.trim() : ""
                };
            })()
            """
            await ws.send(json.dumps({"id": 100 + step, "method": "Runtime.evaluate", "params": {"expression": js_read, "returnByValue": True}}))
            res_read = json.loads(await ws.recv())
            val = res_read.get("result", {}).get("result", {}).get("value", {})
            text = val.get("text", "")
            streaming = val.get("isStreaming", False)

            if text and len(text) > 80:
                if len(text) == last_len and not streaming:
                    stable_count += 1
                    if stable_count >= 3:
                        final_text = text
                        print(f"\n[SUCCESS] Response finished! Length: {len(text)} characters.")
                        break
                else:
                    stable_count = 0
                    print(f"  [Gemini Typing... {len(text)} chars]: {text[-80:].replace(chr(10), ' ')}")
                last_len = len(text)
            else:
                print(f"  [Gemini evaluating...] ({step*2}s)")

        if not final_text and text:
            final_text = text

        print("\n" + "="*80)
        print("🌟 OFFICIAL GEMINI (CHROME BROWSER) AI REVIEW & AUDIT REPORT:")
        print("="*80)
        print(final_text)
        print("="*80)

        with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
            f.write(final_text)
        print("[+] Saved to pipeline_output/gemini_chrome_official_audit.txt")

asyncio.run(remove_error_and_send())
