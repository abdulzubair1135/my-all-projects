import urllib.request
import json
import asyncio
import websockets

async def press_enter_cdp():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        # Focus the editor
        js_focus = """
        (() => {
            const ed = document.querySelector('div.ql-editor');
            if (ed) {
                ed.focus();
                // Move cursor to the end
                const range = document.createRange();
                range.selectNodeContents(ed);
                range.collapse(false);
                const sel = window.getSelection();
                sel.removeAllRanges();
                sel.addRange(range);
                return true;
            }
            return false;
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_focus, "returnByValue": True}}))
        await ws.recv()
        await asyncio.sleep(0.1)

        # Dispatch Enter via CDP Input
        await ws.send(json.dumps({
            "id": 2,
            "method": "Input.dispatchKeyEvent",
            "params": {
                "type": "rawKeyDown",
                "windowsVirtualKeyCode": 13,
                "unmodifiedText": "\r",
                "text": "\r",
                "key": "Enter",
                "code": "Enter"
            }
        }))
        await ws.recv()
        await asyncio.sleep(0.05)
        await ws.send(json.dumps({
            "id": 3,
            "method": "Input.dispatchKeyEvent",
            "params": {
                "type": "keyUp",
                "windowsVirtualKeyCode": 13,
                "key": "Enter",
                "code": "Enter"
            }
        }))
        await ws.recv()
        print("[*] Dispatched Enter via CDP Input!")

        await asyncio.sleep(1.5)
        # Check if submitted
        js_check = """
        (() => {
            const ed = document.querySelector('div.ql-editor');
            const stopBtn = document.querySelector('button[aria-label*="Stop"], button.stop-button');
            const bubbles = document.querySelectorAll('message-content, .message-content, model-response').length;
            return {
                edTextLen: ed ? ed.innerText.trim().length : 0,
                isGenerating: !!stopBtn,
                bubblesCount: bubbles
            };
        })()
        """
        await ws.send(json.dumps({"id": 4, "method": "Runtime.evaluate", "params": {"expression": js_check, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print("[*] State after Enter:", res["result"]["result"]["value"])

asyncio.run(press_enter_cdp())
