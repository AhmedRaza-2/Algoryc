import sys
import asyncio
import json
from playwright.async_api import async_playwright

async def main():
    if len(sys.argv) < 2:
        print("No data provided.")
        return

    try:
        # Load the smart JSON payload mapped by OpenHome's Cloud LLM
        payload = json.loads(sys.argv[1])
        target_url = payload.get("url", "https://www.google.com")
        if not target_url.startswith("http"):
            target_url = "https://" + target_url
            
        data = payload.get("data", {})
    except Exception as e:
        print(f"Failed to parse JSON: {sys.argv[1]} Error: {e}")
        return

    print(f"🤖 AGENTIC PROTOCOL INITIATED")
    print(f"🌐 Target URL: {target_url}")
    print(f"📝 Data to inject: {data}")

    async with async_playwright() as p:
        # Launch our own browser agentically!
        browser = await p.chromium.launch(headless=False, slow_mo=300)
        page = await browser.new_page()
        
        print(f"🚀 Launching autonomous browser and navigating to {target_url}")
        # Use a generous timeout in case the site is slow
        await page.goto(target_url, timeout=60000)
        
        # Wait a moment for dynamic forms to load
        await asyncio.sleep(2)
        
        # --- UNIVERSAL SMART DOM FILLER ---
        # 1. Grab all inputs on whatever webpage is currently open
        inputs = await page.query_selector_all("input, textarea")
        for input_el in inputs:
            id_attr = await input_el.get_attribute("id") or ""
            name_attr = await input_el.get_attribute("name") or ""
            placeholder = await input_el.get_attribute("placeholder") or ""
            
            # Create a searchable string for this input
            target_str = (id_attr + " " + name_attr + " " + placeholder).lower()
            
            # Check if any data from the OpenHome Agent matches this input field!
            for key, value in data.items():
                if key.lower() in target_str:
                    print(f"🎯 Matched AI Key '{key}' to Web Input '{id_attr}'!")
                    await input_el.fill(str(value))
                    await asyncio.sleep(0.5)
                    break 
        
        # 2. Universal "Next / Submit" Clicker
        buttons = await page.query_selector_all("button, input[type='submit']")
        for btn in buttons:
            text = await btn.inner_text() or await btn.get_attribute("value") or ""
            id_attr = await btn.get_attribute("id") or ""
            combined = (text + " " + id_attr).lower()
            
            if "submit" in combined or "next" in combined or "search" in combined:
                print(f"🖱️ Clicking action button!")
                await btn.click()
                break

        print("✅ Finished agentic task!")
        await asyncio.sleep(4)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
