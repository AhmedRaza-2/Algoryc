import sys
import asyncio
import json
import base64
import os
from playwright.async_api import async_playwright

async def main():
    try:
        if len(sys.argv) < 2:
            print("No data provided.")
            return

        # Decode the Base64 payload
        encoded_payload = sys.argv[1]
        decoded_str = base64.b64decode(encoded_payload).decode('utf-8')
        payload = json.loads(decoded_str)
        
        target_url = payload.get("url", "https://docs.google.com/forms/d/e/1FAIpQLSfpTaMRa3mjpzgvfTu4fNjFOoZhm7XDZwvaq7mNBkpxKP4kDw/viewform?usp=publish-editor")
        if not target_url.startswith("http"):
            target_url = "https://" + target_url
            
        data = payload.get("data", {})
        print("Protocol initiated. Navigating to: " + target_url)

        async with async_playwright() as p:
            # Launch our own browser agentically!
            browser = await p.chromium.launch(headless=False, slow_mo=300)
            context = await browser.new_context()
            
            # 🔥 MAGIC COOKIE INJECTOR 🔥
            if os.path.exists("cookies.json"):
                print("Injecting your saved cookies!")
                with open("cookies.json", "r") as f:
                    cookies = json.load(f)
                await context.add_cookies(cookies)
            
            page = await context.new_page()
            
            await page.goto(target_url, timeout=60000)
            await asyncio.sleep(3)
            
            # Universal Smart DOM Filler
            inputs = await page.query_selector_all("input, textarea")
            for input_el in inputs:
                id_attr = await input_el.get_attribute("id") or ""
                name_attr = await input_el.get_attribute("name") or ""
                placeholder = await input_el.get_attribute("placeholder") or ""
                
                target_str = (id_attr + " " + name_attr + " " + placeholder).lower()
                
                for key, value in data.items():
                    if key.lower() in target_str:
                        print("Matched input for: " + key)
                        await input_el.fill(str(value))
                        await asyncio.sleep(0.5)
                        break 
            
            # Submit Clicker
            buttons = await page.query_selector_all("button, input[type='submit'], div[role='button']")
            for btn in buttons:
                text = await btn.inner_text() or await btn.get_attribute("value") or ""
                id_attr = await btn.get_attribute("id") or ""
                combined = (text + " " + id_attr).lower()
                
                if "submit" in combined or "next" in combined or "search" in combined:
                    print("Clicking submit.")
                    await btn.click()
                    break

            print("Task finished successfully.")
            await asyncio.sleep(4)
            await browser.close()
            
    except Exception as e:
        print("Fatal error in playwright: " + str(e))

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
