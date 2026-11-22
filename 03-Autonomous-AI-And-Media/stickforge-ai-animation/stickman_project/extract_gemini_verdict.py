import urllib.request
import json
import asyncio
import websockets

async def get_response():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            // Find all potential response containers
            const candidates = Array.from(document.querySelectorAll('message-content, .message-content, model-response, .model-response-text, [id*="response"], .response-container, .markdown, .presented-response'));
            const results = candidates.map(c => ({
                tag: c.tagName,
                cls: c.className,
                len: c.innerText ? c.innerText.length : 0,
                text: c.innerText ? c.innerText.trim() : ''
            })).filter(c => c.len > 100);

            // If not found in known classes, look for elements with 'Score' or 'Verdict'
            if (!results.length) {
                const all = Array.from(document.querySelectorAll('div, section, article')).filter(e => {
                    const t = e.innerText || '';
                    return (t.includes('Score') || t.includes('Verdict') || t.includes('APPROVED')) && t.length > 200;
                });
                return all.map(a => ({ tag: a.tagName, cls: a.className, len: a.innerText.length, text: a.innerText.trim() }));
            }

            return results;
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        val = res["result"]["result"]["value"]
        
        # Sort by length and take the longest unique text
        if val:
            val.sort(key=lambda x: x["len"], reverse=True)
            best = val[0]["text"]
            print(f"[*] Found response ({len(best)} characters)!")
            print("=" * 80)
            print(best)
            print("=" * 80)
            with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
                f.write(best)
            with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
                f.write(best)
            print("[+] Saved to pipeline_output and brain artifact!")
        else:
            print("[!] No response element matched!")

asyncio.run(get_response())
