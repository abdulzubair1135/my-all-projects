import urllib.request
import json
import asyncio
import websockets
import time

async def stream_live_review():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"], max_size=30*1024*1024) as ws:
        print("[*] Monitoring Gemini Chrome response...")
        last_len = 0
        stable_count = 0
        final_text = ""

        for step in range(1, 120):
            await asyncio.sleep(2.0)
            js = """
            (() => {
                const md = document.querySelector('div.markdown-main-panel, div.markdown, message-content .markdown');
                const busy = md ? md.getAttribute('aria-busy') : null;
                const text = md && md.innerText ? md.innerText.trim() : '';
                return { busy, len: text.length, text };
            })()
            """
            await ws.send(json.dumps({"id": step, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
            res = json.loads(await ws.recv())
            val = res["result"]["result"]["value"]
            text = val.get("text", "")
            busy = val.get("busy")

            if text and len(text) > 30:
                if len(text) == last_len and busy != "true":
                    stable_count += 1
                    if stable_count >= 2:
                        final_text = text
                        print(f"\n[DONE] Generation finished! Length: {len(text)} characters.")
                        break
                else:
                    stable_count = 0
                    print(f"  [Gemini Typing... {len(text)} chars]: {text[-100:].replace(chr(10), ' ')}")
                last_len = len(text)
            else:
                print(f"  [Gemini Thinking / Synthesizing in Chrome...] ({step*2}s, busy={busy})")

        if not final_text and text:
            final_text = text

        print("\n" + "="*80)
        print("🌟 OFFICIAL GEMINI (CHROME BROWSER) AI REVIEW & AUDIT REPORT:")
        print("="*80)
        print(final_text)
        print("="*80)

        out_f1 = "pipeline_output/gemini_chrome_official_audit.txt"
        with open(out_f1, "w", encoding="utf-8") as f:
            f.write(final_text)

        out_f2 = r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt"
        with open(out_f2, "w", encoding="utf-8") as f:
            f.write(final_text)

        print(f"[+] Saved to: {out_f1} & {out_f2}")

asyncio.run(stream_live_review())
