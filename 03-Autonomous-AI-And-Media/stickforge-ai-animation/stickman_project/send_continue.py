import urllib.request
import json
import asyncio
import websockets

async def send_continue():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"], max_size=30*1024*1024) as ws:
        # Type 'Continue your review'
        prompt = "Continue your review exactly from: 'ऐसे दानेदार होकर तुम खुद', and provide Question 4 (Polish & Debugging recommendations) and Question 5 (Final Verdict & Score out of 100)."
        js_type = f"""
        (() => {{
            const ed = document.querySelector('div.ql-editor');
            if (!ed) return false;
            ed.focus();
            document.execCommand('selectAll', false, null);
            document.execCommand('insertText', false, {json.dumps(prompt)});
            ed.dispatchEvent(new Event('input', {{ bubbles: true }}));
            return true;
        }})()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_type, "returnByValue": True}}))
        await ws.recv()
        await asyncio.sleep(0.5)

        # Get coordinates of send button and click
        js_rect = """
        (() => {
            const b = document.querySelector('gem-icon-button.send-button');
            if (!b) return null;
            const r = b.getBoundingClientRect();
            return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) };
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_rect, "returnByValue": True}}))
        pos = json.loads(await ws.recv())["result"]["result"]["value"]
        x, y = pos["x"], pos["y"]

        await ws.send(json.dumps({"id": 3, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": x, "y": y}}))
        await ws.recv()
        await asyncio.sleep(0.05)
        await ws.send(json.dumps({"id": 4, "method": "Input.dispatchMouseEvent", "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1}}))
        await ws.recv()
        await asyncio.sleep(0.05)
        await ws.send(json.dumps({"id": 5, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}}))
        await ws.recv()
        print(f"[*] Clicked Send button at ({x}, {y}) for continuation!")

asyncio.run(send_continue())
