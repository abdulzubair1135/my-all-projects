import urllib.request
import json
import asyncio
import websockets

async def inspect_listeners():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        # Get ObjectId of button
        js = "document.querySelector('button[aria-label=\"Send message\"], gem-icon-button.send-button button')"
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js}}))
        res = json.loads(await ws.recv())
        obj_id = res["result"]["result"]["objectId"]
        
        await ws.send(json.dumps({"id": 2, "method": "DOMDebugger.getEventListeners", "params": {"objectId": obj_id}}))
        listeners_res = json.loads(await ws.recv())
        listeners = listeners_res.get("result", {}).get("listeners", [])
        print("Listeners on button:", [l.get("type") for l in listeners])

        # Also get listeners on gem-icon-button
        js2 = "document.querySelector('gem-icon-button.send-button')"
        await ws.send(json.dumps({"id": 3, "method": "Runtime.evaluate", "params": {"expression": js2}}))
        res2 = json.loads(await ws.recv())
        obj_id2 = res2["result"]["result"]["objectId"]
        await ws.send(json.dumps({"id": 4, "method": "DOMDebugger.getEventListeners", "params": {"objectId": obj_id2}}))
        listeners_res2 = json.loads(await ws.recv())
        listeners2 = listeners_res2.get("result", {}).get("listeners", [])
        print("Listeners on gem-icon-button:", [l.get("type") for l in listeners2])

        # Also get listeners on input-area-v2 / form / fieldset
        js3 = "document.querySelector('div.ql-editor')"
        await ws.send(json.dumps({"id": 5, "method": "Runtime.evaluate", "params": {"expression": js3}}))
        res3 = json.loads(await ws.recv())
        obj_id3 = res3["result"]["result"]["objectId"]
        await ws.send(json.dumps({"id": 6, "method": "DOMDebugger.getEventListeners", "params": {"objectId": obj_id3}}))
        listeners_res3 = json.loads(await ws.recv())
        listeners3 = listeners_res3.get("result", {}).get("listeners", [])
        print("Listeners on ql-editor:", [l.get("type") for l in listeners3])

asyncio.run(inspect_listeners())
