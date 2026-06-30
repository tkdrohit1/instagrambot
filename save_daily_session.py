import os
import time
from playwright.sync_api import sync_playwright

def main():
    state_file = os.path.join(os.getcwd(), "browser_session", "state.json")
    os.makedirs(os.path.dirname(state_file), exist_ok=True)
    
    print("Connecting to your active daily Chrome instance...")
    
    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("Successfully connected to your daily Chrome!")
            
            print("\n" + "="*60)
            print("ACTION REQUIRED:")
            print("1. In your Google Chrome window, go to https://www.instagram.com/")
            print("2. Solve the reCAPTCHA normally and log in to @aura__and__glow.")
            print("3. Verify you are logged in and looking at your home feed.")
            print("4. Press ENTER here in this terminal when you are ready to capture the session.")
            print("="*60 + "\n")
            
            input("Press Enter here to capture and save the session...")
            
            # Save storage state (cookies, localStorage, etc.)
            print("Capturing session cookies and storage state...")
            context = browser.contexts[0]
            context.storage_state(path=state_file)
            
            print(f"Session saved successfully to: {state_file}")
            browser.close()
        except Exception as e:
            print(f"Failed to connect to Chrome: {e}")
            print("Please ensure you closed Chrome completely before and that it opened successfully via the script.")

if __name__ == "__main__":
    main()
