import os
import json
import sys
import time
from playwright.sync_api import sync_playwright

def convert_and_import():
    cookies_input = "cookies.json"
    session_dir = os.path.join(os.getcwd(), "browser_session")
    state_file = os.path.join(session_dir, "state.json")
    
    os.makedirs(session_dir, exist_ok=True)
    
    if not os.path.exists(cookies_input):
        print("=" * 80)
        print("ERROR: cookies.json NOT FOUND!")
        print("=" * 80)
        print("Please follow these simple steps to export your Instagram session cookies:")
        print("1. Open Google Chrome, Microsoft Edge, or Firefox.")
        print("2. Install a free extension called 'Cookie-Editor' or 'EditThisCookie'.")
        print("3. Navigate to https://www.instagram.com/ and make sure you are logged in.")
        print("4. Click the Cookie-Editor extension icon, then click the 'Export' button (choose JSON).")
        print("5. Create a new file named 'cookies.json' in this folder and paste the copied text there.")
        print("6. Run this script again.")
        print("=" * 80)
        return False
        
    print(f"Reading cookies from {cookies_input}...")
    try:
        with open(cookies_input, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
    except Exception as e:
        print(f"Error parsing cookies.json: {e}")
        print("Please make sure the file contains valid JSON text from the extension.")
        return False

    # Standard extensions export a list of cookies
    if not isinstance(raw_data, list):
        # Check if it's already in Playwright format
        if isinstance(raw_data, dict) and "cookies" in raw_data:
            cookie_list = raw_data["cookies"]
        else:
            print("Error: Unknown cookies format. Expected a JSON array of cookies.")
            return False
    else:
        cookie_list = raw_data

    normalized_cookies = []
    required_domains = [".instagram.com", "instagram.com", "www.instagram.com"]
    
    # We filter and map the keys to match Playwright's format
    for cookie in cookie_list:
        domain = cookie.get("domain", "")
        # Only import instagram cookies to prevent cluttering the session
        if not any(d in domain for d in required_domains):
            continue
            
        name = cookie.get("name", "")
        value = cookie.get("value", "")
        
        # Map sameSite
        raw_same_site = cookie.get("sameSite", "Lax")
        if isinstance(raw_same_site, str):
            raw_same_site = raw_same_site.lower()
            if raw_same_site in ["no_restriction", "none"]:
                same_site = "None"
            elif raw_same_site == "lax":
                same_site = "Lax"
            elif raw_same_site == "strict":
                same_site = "Strict"
            else:
                same_site = "Lax"
        else:
            same_site = "Lax"

        # Map expires / expirationDate
        expires = cookie.get("expires")
        if expires is None:
            expires = cookie.get("expirationDate")
            
        if expires is not None:
            try:
                expires = float(expires)
            except ValueError:
                expires = None

        normalized_cookie = {
            "name": name,
            "value": value,
            "domain": domain,
            "path": cookie.get("path", "/"),
            "httpOnly": bool(cookie.get("httpOnly", False)),
            "secure": bool(cookie.get("secure", True)),
            "sameSite": same_site
        }
        
        if expires is not None:
            normalized_cookie["expires"] = expires
            
        normalized_cookies.append(normalized_cookie)

    if not normalized_cookies:
        print("Error: No Instagram-related cookies were found in cookies.json.")
        print("Make sure you exported the cookies while active on the instagram.com website!")
        return False
        
    print(f"Successfully processed {len(normalized_cookies)} Instagram cookies.")
    
    # Structure in Playwright's storage state format
    playwright_state = {
        "cookies": normalized_cookies,
        "origins": []
    }
    
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(playwright_state, f, indent=2)
        
    print(f"Saved normalized cookies state to: {state_file}")
    
    # ----------------------------------------------------
    # Verification phase: Headless check
    # ----------------------------------------------------
    print("\nVerifying session with headless browser...")
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_path):
        edge_path = "msedge.exe"
        
    with sync_playwright() as p:
        try:
            print("Launching browser context...")
            context = p.chromium.launch_persistent_context(
                user_data_dir=session_dir,
                executable_path=edge_path,
                headless=True,
                viewport={"width": 1280, "height": 800},
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-first-run",
                    "--no-default-browser-check"
                ]
            )
            
            # Inject cookies manually (highly compatible across all Playwright versions!)
            print("Injecting cookies into context...")
            context.add_cookies(normalized_cookies)
            
            page = context.new_page()
            print("Navigating to Instagram...")
            page.goto("https://www.instagram.com/", wait_until="networkidle", timeout=60000)
            time.sleep(5) # Allow loaded elements
            
            # Check login indicators
            is_logged_in = False
            for sel in [
                "[aria-label='Home']",
                "[aria-label='Search']",
                "[aria-label='Create']",
                "[aria-label='New post']",
                "a[href='/direct/inbox/']",
                "svg[aria-label='Home']",
                "svg[aria-label='New post']"
            ]:
                try:
                    loc = page.locator(sel)
                    if loc.count() > 0 and loc.first.is_visible():
                        is_logged_in = True
                        break
                except Exception:
                    continue
            
            # Take screenshot to prove
            screenshot_path = "debug_login_check.png"
            page.screenshot(path=screenshot_path)
            print(f"Saved login verification screenshot: {screenshot_path}")
            
            context.close()
            
            if is_logged_in:
                print("\n" + "=" * 80)
                print("SUCCESS: Your Instagram session is VALID and fully active!")
                print("The bot can now post in background mode without passwords or CAPTCHAs!")
                print("=" * 80)
                return True
            else:
                print("\n" + "=" * 80)
                print("WARNING: Cookies imported, but could not verify an active session.")
                print("It looks like Instagram redirected to the login page.")
                print("Please check 'debug_login_check.png' to see what the browser saw.")
                print("Ensure you are fully logged in and that you exported cookies *right after* browsing Instagram.")
                print("=" * 80)
                return False
                
        except Exception as e:
            print(f"\nVerification failed with exception: {e}")
            return False

if __name__ == "__main__":
    success = convert_and_import()
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
