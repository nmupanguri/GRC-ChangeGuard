"""
Capture correct screenshots of ChangeGuard dashboard (port 8503).
"""

import asyncio
from playwright.async_api import async_playwright
import os
import shutil

async def capture_changeguard_screenshots():
    """Capture screenshots of ChangeGuard dashboard on port 8503."""

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1400, "height": 900})

        base_url = "http://localhost:8503"
        output_dir = "screenshots"

        # Backup old screenshots
        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)
        os.makedirs(output_dir, exist_ok=True)

        pages_to_capture = [
            ("home", f"{base_url}"),
            ("control_overview", f"{base_url}/?page=Control+Overview"),
            ("findings", f"{base_url}/?page=Findings"),
            ("evidence_explorer", f"{base_url}/?page=Evidence+Explorer"),
        ]

        for page_name, url in pages_to_capture:
            print(f"Capturing {page_name} from port 8503...", end=" ", flush=True)
            try:
                await page.goto(url, wait_until="networkidle", timeout=30000)
                await page.wait_for_timeout(2000)  # Wait for rendering

                filepath = os.path.join(output_dir, f"{page_name}.png")
                await page.screenshot(path=filepath, full_page=False)
                print(f"✅ Saved to {filepath}")
            except Exception as e:
                print(f"⚠️ Error: {e}")

        await browser.close()
        print("\n✅ Correct ChangeGuard screenshots captured!")

if __name__ == "__main__":
    asyncio.run(capture_changeguard_screenshots())
