import sys
import asyncio
from playwright.async_api import async_playwright
import os

async def main():
    # Grab the data sent from the cloud agent!
    name = sys.argv[1] if len(sys.argv) > 1 else "Unknown"
    idea = sys.argv[2] if len(sys.argv) > 2 else "Unknown"

    print(f"Received command from cloud: Name={name}, Idea={idea}")

    async with async_playwright() as p:
        # Launch browser visibly
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        page = await browser.new_page()
        
        # Load the beautiful HTML form
        form_path = os.path.abspath("form.html")
        await page.goto(f"file:///{form_path}")
        
        # Visually fill the form with the user's spoken words
        await page.fill("#fullName", name)
        await asyncio.sleep(1)
        
        await page.fill("#idea", idea)
        await asyncio.sleep(1)
        
        # Click submit!
        await page.click("#nextBtn")
        await asyncio.sleep(4)  # Leave it open for 4 seconds so judges can see
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
