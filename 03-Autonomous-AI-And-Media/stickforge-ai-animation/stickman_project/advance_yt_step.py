import urllib.request
import json
import asyncio
import websockets

async def advance_to_visibility():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    yt = next(t for t in tabs if "studio.youtube.com" in t.get("url", ""))
    async with websockets.connect(yt["webSocketDebuggerUrl"]) as ws:
        # Click Visibility step badge directly
        js_step = """
        (() => {
            const step3 = document.querySelector('#step-badge-3, button[test-id="REVIEW"]');
            if (step3) {
                step3.click();
                return { clicked: true, text: step3.innerText };
            }
            return { clicked: false };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_step, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print("Click step 3:", res["result"]["result"]["value"])

        await asyncio.sleep(2.0)

        # Click Public radio button and Publish
        js_pub = """
        (() => {
            // Find public radio
            const pubRadio = document.querySelector('tp-yt-paper-radio-button[name="PUBLIC"], tp-yt-paper-radio-button:has-text("Public")');
            if (pubRadio) {
                pubRadio.click();
            }

            // Find done / publish button
            const doneBtn = document.querySelector('#done-button button, button:has-text("Publish"), ytcp-button#done-button');
            const doneDisabled = doneBtn ? (doneBtn.disabled || doneBtn.getAttribute('aria-disabled') === 'true') : 'not found';

            return {
                pubClicked: !!pubRadio,
                doneBtnFound: !!doneBtn,
                doneDisabled: doneDisabled
            };
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_pub, "returnByValue": True}}))
        res2 = json.loads(await ws.recv())
        print("Visibility state:", res2["result"]["result"]["value"])

asyncio.run(advance_to_visibility())
