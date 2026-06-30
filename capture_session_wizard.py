import os
import sys
import time
import subprocess
from playwright.sync_api import sync_playwright

def main():
    print("=" * 60)
    print("        INSTAGRAM SESSION CAPTURE WIZARD")
    print("=" * 60)
    print("This wizard will launch a genuine Google Chrome window on your screen")
    print("to let you log in manually and bypass all bot detection/reCAPTCHAs.")
    print("Once logged in, the bot will capture and save your session state.")
    print("-" * 60)
    
    # Paths
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        print(f"Error: Google Chrome not found at {chrome_path}")
        print("Please verify your Chrome installation path.")
        return
        
    debug_profile_dir = os.path.join(os.getcwd(), "chrome_debug_profile")
    state_file = os.path.join(os.getcwd(), "browser_session", "state.json")
    os.makedirs(os.path.dirname(state_file), exist_ok=True)
    
    print("Launching independent Google Chrome in debug mode...")
    print(f"Profile directory: {debug_profile_dir}")
    
    # Launch Chrome as an independent interactive process
    # We use a custom user data dir so it doesn't conflict with your active Chrome tabs!
    cmd = [
        chrome_path,
        "--remote-debugging-port=9222",
        f"--user-data-dir={debug_profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "https://www.instagram.com/"
    ]
    
    try:
        # Start Chrome as a detached subprocess
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Chrome window should have opened on your screen.")
        print("Waiting 5 seconds for connection port to open...")
        time.sleep(5)
    except Exception as e:
        print(f"Failed to launch Google Chrome: {e}")
        return

    print("\nConnecting Playwright to the debug Chrome instance...")
    with sync_playwright() as p:
        try:
            # Connect over CDP to 127.0.0.1:9222
            browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("Successfully connected to Google Chrome debug server!")
            
            print("\n" + "="*70)
            print("ACTION REQUIRED ON YOUR SCREEN:")
            print("1. In the opened Chrome window, log in to @aura__and__glow on Instagram.")
            print("2. Solve the reCAPTCHA normally (it will load perfectly!).")
            print("3. Verify you can see your Instagram home feed and are fully logged in.")
            print("4. Come back to this terminal and press ENTER to capture the session.")
            print("="*70 + "\n")
            
            input("Press ENTER here once you are fully logged in to save the session...")
            
            # Save storage state (cookies, localStorage, etc.)
            print("Capturing session cookies and storage state...")
            if len(browser.contexts) > 0:
                context = browser.contexts[0]
                context.storage_state(path=state_file)
                print(f"\nSUCCESS! Session state saved to: {state_file}")
            else:
                print("Error: No active browser context found. Could not save session state.")
                
            print("Closing Chrome debug session...")
            browser.close()
            
        except Exception as e:
            print(f"\nFailed to capture session: {e}")
            print("Please ensure the debug Chrome window is still open and you are on Instagram.")
            
    print("\nWizard completed. You can close the debug Chrome window now.")

if __name__ == "__main__":
    main()
