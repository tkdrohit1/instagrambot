import os
import sys
import time
from playwright.sync_api import sync_playwright

def main():
    session_dir = os.path.join(os.getcwd(), "browser_session")
    print(f"Creating/Loading persistent browser session in: {session_dir}")
    
    # Ensure directory exists
    os.makedirs(session_dir, exist_ok=True)
        
    # Path to Microsoft Edge on Windows
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_path):
        edge_path = "msedge.exe" # system fallback
            
    print("Launching Microsoft Edge in headed mode for manual login...")
    
    with sync_playwright() as p:
        try:
            # Launch persistent context directly via Playwright
            # This avoids any conflicts with already-running Edge processes!
            context = p.chromium.launch_persistent_context(
                user_data_dir=session_dir,
                executable_path=edge_path,
                headless=False,
                viewport={"width": 1280, "height": 800},
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-first-run",
                    "--no-default-browser-check"
                ]
            )
            
            page = context.new_page()
            print("Navigating to Instagram...")
            page.goto("https://www.instagram.com/", wait_until="networkidle", timeout=60000)
            
            print("\n" + "="*60)
            print("ACTION REQUIRED:")
            print("1. Log in manually to your Instagram account (@aura__and__glow) in the browser window.")
            print("2. Complete any email, phone, or 2FA verification checks or Captchas if requested.")
            print("3. Verify you are fully logged in and can see your Instagram home feed.")
            print("4. Press ENTER here in this terminal when you are fully logged in.")
            print("="*60 + "\n")
            
            input("Press Enter here when you are finished logging in...")
            
            # Verify if logged in
            time.sleep(2)
            is_login_page = page.locator("input[name='username']").is_visible()
            if is_login_page:
                print("Warning: It looks like you are still on the login page.")
            else:
                print("Session successfully authenticated and saved!")
                
            print("Closing browser context...")
            context.close()
            
        except Exception as e:
            print(f"An error occurred: {e}")
            
    print("\nWizard completed. The persistent session has been updated.")

if __name__ == "__main__":
    main()

