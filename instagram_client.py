import os
import sys
import time
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("INSTAGRAM_USERNAME")
PASSWORD = os.getenv("INSTAGRAM_PASSWORD")

def upload_carousel(image_paths: list, caption: str) -> bool:
    """
    Logs into Instagram using persistent Playwright Edge session and uploads the images.
    Supports both single image and multiple-image carousels.
    """
    if not image_paths:
        print("Error: No images provided for upload.")
        return False

    session_dir = os.path.join(os.getcwd(), "browser_session")
    print(f"Using persistent browser session: {session_dir}")
    
    # Ensure session directory exists
    if not os.path.exists(session_dir):
        print(f"Error: Browser session directory {session_dir} does not exist.")
        print("Please run 'python login_browser.py' first to authenticate.")
        return False
        
    # Absolute path resolve all images
    resolved_paths = [os.path.abspath(p) for p in image_paths]
    for p in resolved_paths:
        if not os.path.exists(p):
            print(f"Error: Image path does not exist: {p}")
            return False

    print(f"Preparing to upload {len(resolved_paths)} image(s)...")

    # Locate Edge path on Windows
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_path):
        edge_path = "msedge.exe" # system fallback

    success = False

    import socket
    
    def is_port_open(port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            return s.connect_ex(('127.0.0.1', port)) == 0

    with sync_playwright() as p:
        try:
            if is_port_open(9222):
                print("SUCCESS: Detected active debugging browser on port 9222! Connecting over CDP...")
                browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                if browser.contexts:
                    context = browser.contexts[0]
                else:
                    context = browser.new_context()
                page = context.new_page()
                page.set_viewport_size({"width": 1280, "height": 800})
                is_cdp = True
            else:
                print("Launching Edge in headless mode for background upload...")
                state_file = os.path.join(session_dir, "state.json")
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
                if os.path.exists(state_file):
                    print(f"Injecting session cookies from {state_file}...")
                    try:
                        import json
                        with open(state_file, "r") as f:
                            state_data = json.load(f)
                            if "cookies" in state_data:
                                context.add_cookies(state_data["cookies"])
                    except Exception as ce:
                        print(f"Warning: Failed to load cookies into context: {ce}")
                        
                page = context.new_page()
                is_cdp = False
            
            print("Navigating to Instagram...")
            page.goto("https://www.instagram.com/", wait_until="networkidle", timeout=60000)
            
            time.sleep(5) # Let dynamic elements load
            
            # Check login status robustly
            time.sleep(3)
            
            # Handle landing page, login modal, standard login, and post-login popups robustly
            for attempt in range(3):
                time.sleep(3)
                
                # 1. Continue/Continue as... landing button check
                try:
                    continue_btn = page.locator("button:has-text('Continue'), [role='button']:has-text('Continue'), button:has-text('Continue as')")
                    if continue_btn.count() > 0 and continue_btn.first.is_visible():
                        print("Found 'Continue' landing screen. Clicking 'Continue' to restore session...")
                        continue_btn.first.click(force=True)
                        time.sleep(6)
                except Exception as ce:
                    print(f"Warning during Continue screen check: {ce}")

                # 2. Password prompt modal (often appears right after clicking Continue)
                try:
                    pw_input = page.locator("input[type='password'], input[name='password']")
                    user_input = page.locator("input[name='username']")
                    # If password box is visible, but standard username box is NOT visible or is empty
                    is_pw_only_modal = pw_input.count() > 0 and pw_input.first.is_visible() and (user_input.count() == 0 or not user_input.first.is_visible())
                    if is_pw_only_modal:
                        print("Detected password prompt modal. Typing password...")
                        if PASSWORD:
                            pw_input.first.fill(PASSWORD)
                            time.sleep(1.5)
                            login_submit = page.locator("button:has-text('Log in'), button:text-is('Log in'), button[type='submit']")
                            if login_submit.count() > 0 and login_submit.first.is_visible():
                                print("Clicking Log in button on modal...")
                                login_submit.first.click(force=True)
                            else:
                                print("Pressing Enter to submit password...")
                                pw_input.first.press("Enter")
                            time.sleep(8)
                        else:
                            print("Error: INSTAGRAM_PASSWORD is not set in env, cannot autofill password modal.")
                except Exception as pe:
                    print(f"Warning during password modal check: {pe}")

                # 3. Standard Instagram username/password form
                try:
                    user_input = page.locator("input[name='username']")
                    pw_input = page.locator("input[name='password']")
                    if user_input.count() > 0 and user_input.first.is_visible() and pw_input.count() > 0 and pw_input.first.is_visible():
                        print("Standard Instagram login page is visible. Attempting auto-login...")
                        if USERNAME and PASSWORD:
                            user_input.first.fill(USERNAME)
                            time.sleep(1)
                            pw_input.first.fill(PASSWORD)
                            time.sleep(1.5)
                            login_btn = page.locator("button[type='submit']")
                            if login_btn.count() > 0 and login_btn.first.is_visible():
                                print("Clicking login submit button...")
                                login_btn.first.click(force=True)
                            else:
                                print("Pressing Enter to login...")
                                pw_input.first.press("Enter")
                            time.sleep(10)
                        else:
                            print("Error: INSTAGRAM_USERNAME or INSTAGRAM_PASSWORD not set, cannot perform auto-login.")
                except Exception as le:
                    print(f"Warning during standard login check: {le}")

                # 4. Save Info post-login prompt
                try:
                    save_info_btn = page.locator("button:has-text('Save info'), button:has-text('Save Info')")
                    if save_info_btn.count() > 0 and save_info_btn.first.is_visible():
                        print("Found 'Save Info' screen. Clicking 'Save info'...")
                        save_info_btn.first.click(force=True)
                        time.sleep(5)
                except Exception as se:
                    print(f"Warning during Save Info check: {se}")

                # 5. Turn on Notifications post-login prompt / generic popups
                try:
                    not_now_btn = page.locator("button:has-text('Not Now'), button:has-text('Not now')")
                    if not_now_btn.count() > 0 and not_now_btn.first.is_visible():
                        print("Found 'Notifications' or popup. Clicking 'Not Now'...")
                        not_now_btn.first.click(force=True)
                        time.sleep(3)
                except Exception as ne:
                    print(f"Warning during Not Now check: {ne}")
            
            is_logged_in = False
            print("Verifying logged-in session (waiting for feed selectors to appear)...")
            for sec in range(25):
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
                if is_logged_in:
                    break
                time.sleep(1)
                
            if not is_logged_in:
                print("Error: Not logged in! Active Edge session lacks visible home/navigation feeds.")
                page.screenshot(path="debug_not_logged_in.png")
                context.close()
                return False
                
            print("Successfully verified active logged-in session!")
            
            # 1. Click Create button
            print("Locating Create button...")
            create_btn = None
            selectors = [
                "[aria-label='New post']",
                "[aria-label='Create']",
                "a:has-text('Create')",
                "span:has-text('Create')",
                "//span[contains(text(), 'Create')]",
                "//a[contains(., 'Create')]",
                "svg[aria-label='New post']",
                "svg[aria-label='Create']"
            ]
            
            for selector in selectors:
                try:
                    loc = page.locator(selector)
                    for i in range(loc.count()):
                        el = loc.nth(i)
                        if el.is_visible():
                            box = el.bounding_box()
                            if box and box['width'] > 0 and box['height'] > 0:
                                create_btn = el
                                print(f"Found Create button using selector: {selector}")
                                break
                    if create_btn:
                        break
                except Exception:
                    continue
                    
            if not create_btn:
                try:
                    create_btn = page.get_by_role("link", name="Create", exact=True)
                    if not create_btn.is_visible():
                        create_btn = page.get_by_label("New post")
                except Exception:
                    pass
                    
            if not create_btn or not create_btn.is_visible():
                print("Error: Could not find visible Create button!")
                page.screenshot(path="error_no_create_button.png")
                context.close()
                return False
                
            print("Clicking Create button...")
            create_btn.click(force=True)
            time.sleep(3)
            
            # Handle Instagram's new sub-menu dropdown (Post, Live, Ad)
            post_option = None
            post_selectors = [
                "span:text-is('Post')",
                "div:text-is('Post')",
                "a:text-is('Post')",
                "//span[text()='Post']",
                "//div[text()='Post']"
            ]
            for p_sel in post_selectors:
                try:
                    loc = page.locator(p_sel)
                    for i in range(loc.count()):
                        el = loc.nth(i)
                        if el.is_visible():
                            # Filter out large feed posts/comments using bounding box dimensions
                            box = el.bounding_box()
                            if box and box['width'] < 200 and box['height'] < 80:
                                post_option = el
                                print(f"Found exact 'Post' dropdown option using selector: {p_sel} (size: {box['width']}x{box['height']})")
                                break
                    if post_option:
                        break
                except Exception:
                    continue
                    
            if post_option:
                print("Clicking 'Post' dropdown option...")
                post_option.click(force=True)
                time.sleep(5) # Give plenty of time for the upload modal to load
            
            # 2. Upload file(s)
            print("Locating file input...")
            try:
                # Wait for file input to be attached in DOM (since it is styled as hidden)
                page.wait_for_selector("input[type='file']", state="attached", timeout=15000)
                file_input = page.locator("input[type='file']")
            except Exception as e:
                print(f"Error: File input not attached/found: {e}")
                page.screenshot(path="error_no_file_input.png")
                context.close()
                return False
            
            print("Selecting image files for upload...")
            if len(resolved_paths) == 1:
                file_input.set_input_files(resolved_paths[0])
            else:
                file_input.set_input_files(resolved_paths)
            time.sleep(5)
            
            # 3. Handle Crop Screen - click Next
            print("Clicking 'Next' in Crop screen...")
            next_btn = None
            for sel in [
                "div[role='dialog'] [role='button']:text-is('Next')",
                "div[role='dialog'] button:has-text('Next')",
                "div[role='dialog'] div:has-text('Next')",
                "div[role='dialog'] span:has-text('Next')",
                "button:has-text('Next')",
                "text=Next"
            ]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        next_btn = loc.first
                        break
                except Exception:
                    continue
            
            if not next_btn:
                next_btn = page.get_by_role("button", name="Next")
                
            if next_btn and next_btn.is_visible():
                next_btn.click(force=True)
                print("Clicked Next on Crop screen. Waiting for screen transition to Edit/Filters...")
                try:
                    # Robust check: wait for 'Crop' header to disappear or 'Edit' to appear
                    page.wait_for_selector("div[role='dialog'] :text-is('Crop')", state="hidden", timeout=10000)
                except Exception as e:
                    print(f"Warning: Crop header state transition timed out (continuing): {e}")
            else:
                print("Error: Crop screen Next button not found.")
                page.screenshot(path="error_no_crop_next.png")
                context.close()
                return False
                
            time.sleep(2)
            
            # 4. Filter screen - click Next
            print("Clicking 'Next' in Filter screen...")
            next_btn2 = None
            for sel in [
                "div[role='dialog'] [role='button']:text-is('Next')",
                "div[role='dialog'] button:has-text('Next')",
                "div[role='dialog'] div:has-text('Next')",
                "div[role='dialog'] span:has-text('Next')",
                "button:has-text('Next')",
                "text=Next"
            ]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        next_btn2 = loc.first
                        break
                except Exception:
                    continue
                    
            if not next_btn2:
                next_btn2 = page.get_by_role("button", name="Next")
                
            if next_btn2 and next_btn2.is_visible():
                next_btn2.click(force=True)
                print("Clicked Next on Filter screen. Waiting for caption screen to load...")
                try:
                    # Robust check: wait for the caption box to be visible
                    page.wait_for_selector("div[aria-label='Write a caption...']", state="visible", timeout=12000)
                except Exception as e:
                    print(f"Warning: Caption box state transition timed out (continuing): {e}")
            else:
                print("Error: Filter screen Next button not found.")
                page.screenshot(path="error_no_filter_next.png")
                context.close()
                return False
                
            time.sleep(2)

            
            # 5. Write caption
            print("Filling in caption...")
            caption_box = None
            caption_selectors = [
                "div[aria-label='Write a caption...']",
                "[role='textbox'][aria-label*='caption']",
                "textarea[placeholder*='caption']",
                "[role='textbox']"
            ]
            
            # Dynamically wait for the caption box to appear (supports slower network/rendering transitions)
            for sel in caption_selectors:
                try:
                    page.wait_for_selector(sel, state="visible", timeout=6000)
                    caption_box = page.locator(sel).first
                    break
                except Exception:
                    continue
                    
            if not caption_box:
                try:
                    caption_box = page.get_by_label("Write a caption...")
                except Exception:
                    pass
                
            if caption_box and caption_box.is_visible():
                caption_box.click(force=True)
                caption_box.fill(caption)
            else:
                print("Error: Caption box not found!")
                page.screenshot(path="error_no_caption_box.png")
                context.close()
                return False

                
            time.sleep(2)
            
            # 6. Click Share
            print("Clicking 'Share' button...")
            share_btn = None
            for sel in [
                "div[role='dialog'] [role='button']:text-is('Share')",
                "div[role='dialog'] button:has-text('Share')",
                "div[role='dialog'] div:has-text('Share')",
                "div[role='dialog'] span:has-text('Share')",
                "button:has-text('Share')",
                "text=Share"
            ]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        share_btn = loc.first
                        break
                except Exception:
                    continue
                    
            if not share_btn:
                share_btn = page.get_by_role("button", name="Share")
                
            if share_btn and share_btn.is_visible():
                share_btn.click(force=True)
            else:
                print("Error: Share button not found!")
                page.screenshot(path="error_no_share_button.png")
                context.close()
                return False
                
            print("Post submitted! Waiting for confirmation...")
            
            # Wait for successful upload confirmation
            for attempt in range(30):
                time.sleep(2)
                if page.locator("text=Your post has been shared").is_visible() or page.locator("text=shared").is_visible():
                    print("Success! Post has been successfully shared on Instagram.")
                    success = True
                    break
                    
            if not success:
                print("Could not confirm successful upload within 60 seconds. Taking warning screenshot...")
                page.screenshot(path="warning_upload_timeout.png")
                
            page.close()
            if not is_cdp:
                context.close()
            return success
            
        except Exception as e:
            print(f"Exception during post flow: {e}")
            try:
                page.screenshot(path="exception_error.png")
            except:
                pass
            try:
                page.close()
            except:
                pass
            if 'is_cdp' in locals() and not is_cdp:
                try:
                    context.close()
                except:
                    pass
            return False

