import os
import sys
import time
from playwright.sync_api import sync_playwright

def main():
    print("Launching Edge to check profile feed...")
    session_dir = os.path.join(os.getcwd(), "browser_session")
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_path):
        edge_path = "msedge.exe"

    with sync_playwright() as p:
        try:
            context = p.chromium.launch_persistent_context(
                user_data_dir=session_dir,
                executable_path=edge_path,
                headless=True,
                viewport={"width": 1280, "height": 1200},
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-first-run",
                    "--no-default-browser-check"
                ]
            )
            page = context.new_page()
            
            # Navigating directly to profile page
            print("Navigating to profile page...")
            page.goto("https://www.instagram.com/aura__and__glow/", wait_until="networkidle", timeout=60000)
            time.sleep(5)
            
            # Take a screenshot of the profile feed
            screenshot_path = "profile_feed_check.png"
            page.screenshot(path=screenshot_path)
            print(f"Screenshot saved to {screenshot_path}")
            
            context.close()
        except Exception as e:
            print(f"Error checking feed: {e}")

if __name__ == '__main__':
    main()
