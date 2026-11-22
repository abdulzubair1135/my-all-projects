import urllib.request
import json
import asyncio
import websockets

async def trigger_send():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        # Check what happens when we dispatch Enter key or click
        js_trigger = """
        (() => {
            const ed = document.querySelector('div.ql-editor');
            const btn = document.querySelector('gem-icon-button.send-button button, button[aria-label="Send message"]');
            
            // Method 1: Dispatch Enter on editor
            if (ed) {
                ed.focus();
                const enterEvent = new KeyboardEvent('keydown', {
                    key: 'Enter',
                    code: 'Enter',
                    keyCode: 13,
                    which: 13,
                    bubbles: true,
                    cancelable: true
                });
                ed.dispatchEvent(enterEvent);
            }
            
            // Method 2: Pointer events on button
            if (btn) {
                btn.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
                btn.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                btn.dispatchEvent(new PointerEvent('pointerup', { bubbles: true }));
                btn.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
                btn.click();
            }

            return {
                edTextLen: ed ? ed.innerText.length : 0,
                btnDisabled: btn ? btn.disabled : null
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_trigger, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print("Trigger result:", res["result"]["result"]["value"])

asyncio.run(trigger_send())
