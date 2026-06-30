import os
import sys
import time
from playwright.sync_api import sync_playwright

def test_post():
    session_dir = os.path.join(os.getcwd(), "browser_session")
    print(f"Using persistent browser session: {session_dir}")
    
    # Path to Edge
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_path):
        edge_path = "msedge.exe"
        
    print(f"Edge Path: {edge_path}")
    
    test_image = os.path.abspath("background.jpg")
    if not os.path.exists(test_image):
        print(f"Error: test image {test_image} not found!")
        return False
        
    print(f"Uploading test image: {test_image}")
    
    with sync_playwright() as p:
        print("Launching Microsoft Edge in headed mode for verification...")
        state_file = os.path.join(session_dir, "state.json")
        context = p.chromium.launch_persistent_context(
            user_data_dir=session_dir,
            executable_path=edge_path,
            headless=False,
            viewport={"width": 1280, "height": 800},
            args=[
                "--disable-blink-features=AutomationControlled"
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
        
        try:
            page = context.new_page()
            print("Navigating to Instagram...")
            page.goto("https://www.instagram.com/", wait_until="networkidle", timeout=60000)
            
            # Check if logged in
            print("Checking login status...")
            time.sleep(5)
            
            # Take a screenshot to verify login state and UI layout
            page.screenshot(path="debug_home_loaded.png")
            print("Saved debug screenshot: debug_home_loaded.png")
            
            # Check login status robustly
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
                    
            if not is_logged_in:
                print("Error: Not logged in! Active Edge session lacks visible home/navigation feeds.")
                context.close()
                return False
                
            print("Successfully verified active logged-in session!")
            
            # 1. Click Create button
            print("Locating Create button...")
            create_btn = None
            
            # Try a range of modern, extremely robust selectors
            # 1. aria-label "New post" (Instagram's standard button label)
            # 2. aria-label "Create" (Alternative translation or translation variations)
            # 3. XPath searching for text 'Create' inside a navigation item
            # 4. Standard text-based role selector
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
                    # We want it to be visible and attached
                    for i in range(loc.count()):
                        el = loc.nth(i)
                        if el.is_visible():
                            # Verify it's not a random background element
                            box = el.bounding_box()
                            if box and box['width'] > 0 and box['height'] > 0:
                                create_btn = el
                                print(f"Found Create button using selector: {selector}")
                                break
                    if create_btn:
                        break
                except Exception as e:
                    print(f"Selector {selector} check threw: {e}")
                    continue
                    
            if not create_btn:
                try:
                    create_btn = page.get_by_role("link", name="Create", exact=True)
                    if not create_btn.is_visible():
                        create_btn = page.get_by_label("New post")
                except Exception:
                    pass
                    
            if not create_btn or not create_btn.is_visible():
                print("Could not find visible Create button!")
                page.screenshot(path="error_no_create_button.png")
                context.close()
                return False
                
            print("Clicking Create button...")
            create_btn.click()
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
                post_option.click()
                time.sleep(5)
                
            page.screenshot(path="debug_after_create_clicked.png")
            print("Saved debug screenshot: debug_after_create_clicked.png")
            
            # 2. Wait for file input or "Select from computer" button
            print("Waiting for upload modal...")
            try:
                # Wait for file input to be attached in DOM (since it is styled as hidden)
                page.wait_for_selector("input[type='file']", state="attached", timeout=15000)
                file_input = page.locator("input[type='file']")
            except Exception as e:
                print(f"File input not attached/found: {e}")
                page.screenshot(path="error_no_file_input.png")
                context.close()
                return False
                    
            print("Selecting image file for upload...")
            file_input.set_input_files(test_image)
            time.sleep(4)
            
            # 3. Handle Crop Screen - click Next
            print("Clicking 'Next' in Crop screen...")
            next_btn = None
            for sel in ["text=Next", "button:has-text('Next')", "//div[text()='Next']"]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        next_btn = loc.first
                        break
                except Exception:
                    continue
            
            if not next_btn:
                next_btn = page.get_by_role("button", name="Next")
                
            if next_btn.is_visible():
                next_btn.click()
            else:
                print("Warning: Crop screen Next button not found, trying fallback...")
                page.screenshot(path="warning_no_crop_next.png")
                
            time.sleep(3)
            
            # 4. Filter screen - click Next
            print("Clicking 'Next' in Filter screen...")
            next_btn2 = None
            for sel in ["text=Next", "button:has-text('Next')", "//div[text()='Next']"]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        next_btn2 = loc.first
                        break
                except Exception:
                    continue
                    
            if not next_btn2:
                next_btn2 = page.get_by_role("button", name="Next")
                
            if next_btn2.is_visible():
                next_btn2.click()
            else:
                print("Warning: Filter screen Next button not found...")
                page.screenshot(path="warning_no_filter_next.png")
                
            time.sleep(3)
            
            # 5. Write caption & Share
            print("Filling in caption...")
            caption_box = None
            for sel in [
                "div[aria-label='Write a caption...']",
                "[role='textbox'][aria-label*='caption']",
                "[role='textbox']"
            ]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        caption_box = loc.first
                        break
                except Exception:
                    continue
                    
            if not caption_box:
                caption_box = page.get_by_label("Write a caption...")
                
            if caption_box.is_visible():
                caption_box.fill("Testing Playwright automated posting workflow! #beauty #aesthetics")
            else:
                print("Error: Caption box not found!")
                page.screenshot(path="error_no_caption_box.png")
                context.close()
                return False
                
            time.sleep(2)
            
            # Click Share
            print("Clicking 'Share' button...")
            share_btn = None
            for sel in ["text=Share", "button:has-text('Share')", "//div[text()='Share']"]:
                try:
                    loc = page.locator(sel)
                    if loc.first.is_visible():
                        share_btn = loc.first
                        break
                except Exception:
                    continue
                    
            if not share_btn:
                share_btn = page.get_by_role("button", name="Share")
                
            if share_btn.is_visible():
                share_btn.click()
            else:
                print("Error: Share button not found!")
                page.screenshot(path="error_no_share_button.png")
                context.close()
                return False
                
            print("Post submitted! Waiting for confirmation...")
            
            # Wait for successful upload confirmation
            success = False
            for attempt in range(30):
                time.sleep(2)
                # Check for "Your post has been shared"
                if page.locator("text=Your post has been shared").is_visible() or page.locator("text=shared").is_visible():
                    print("Success! Post has been successfully shared.")
                    success = True
                    break
                    
            if not success:
                print("Could not confirm successful upload within 60 seconds.")
                page.screenshot(path="warning_upload_timeout.png")
                
            context.close()
            return success
            
        except Exception as e:
            print(f"Exception during post flow: {e}")
            try:
                page.screenshot(path="exception_error.png")
            except:
                pass
            context.close()
            return False

if __name__ == "__main__":
    result = test_post()
    if result:
        print("\nVerification Test SUCCESSFUL!")
        sys.exit(0)
    else:
        print("\nVerification Test FAILED!")
        sys.exit(1)
