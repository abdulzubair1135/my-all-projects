import urllib.request
import json
import asyncio
import websockets

async def inspect_chat_window():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const container = document.querySelector('chat-window, .chat-container');
            if (!container) return 'no container';
            
            // Collect all elements with text
            const nodes = Array.from(container.querySelectorAll('*')).filter(el => {
                return el.children.length === 0 && el.innerText && el.innerText.trim().length > 0;
            });
            return nodes.map(n => n.innerText.trim());
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        nodes = res["result"]["result"]["value"]
        print(f"Total leaf text nodes: {len(nodes)}")
        # Print lines that appear after 'Gemini said'
        found = False
        after_gemini = []
        for n in nodes:
            if "Gemini said" in n:
                found = True
                continue
            if found:
                after_gemini.append(n)
        print("After Gemini said (count: " + str(len(after_gemini)) + "):")
        print("\n".join(after_gemini[:30]))

asyncio.run(inspect_chat_window())
