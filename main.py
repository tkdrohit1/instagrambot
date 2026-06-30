import os
import shutil
import sys
from datetime import datetime
from dotenv import load_dotenv
from apscheduler.schedulers.blocking import BlockingScheduler

import database
from scrapers import get_next_topic_job
from ai_engine import process_content_for_carousel
from image_generator import generate_carousel_images
from instagram_client import upload_carousel
from free_image_gen import generate_background_image

load_dotenv()

def update_calendar_status(csv_path, post_id, new_status):
    import csv
    import tempfile
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', newline='')
    fields = [
        "post_id", "category", "mode", "topic", "title", "subtitle", 
        "badge", "ingredients", "steps", "caption", "image_paths", 
        "status", "scheduled_date"
    ]
    try:
        with open(csv_path, 'r', encoding='utf-8') as rf, temp_file:
            reader = csv.DictReader(rf)
            writer = csv.DictWriter(temp_file, fieldnames=fields)
            writer.writeheader()
            for row in reader:
                if row.get("post_id") == post_id:
                    row["status"] = new_status
                writer.writerow(row)
        shutil.move(temp_file.name, csv_path)
        print(f"Content calendar updated: status of '{post_id}' set to '{new_status}'.")
    except Exception as e:
        print(f"Error updating content calendar CSV: {e}")

def job(override_mode=None, is_dry_run=False, is_force=False):
    print(f"[{datetime.now()}] Starting automation job...")
    
    # 1. Init DB
    database.init_db()
    
    # Safety Cooldown Check (only for real uploads)
    if not is_dry_run and not is_force:
        last_post_str = database.get_last_post_time()
        if last_post_str:
            try:
                last_post_utc = datetime.strptime(last_post_str, "%Y-%m-%d %H:%M:%S")
                now_utc = datetime.utcnow()
                hours_since = (now_utc - last_post_utc).total_seconds() / 3600.0
                if hours_since < 4.0:
                    print(f"[{datetime.now()}] Cooldown check: Last post was only {hours_since:.2f} hours ago. Minimum interval is 4 hours. Skipping job.")
                    return
            except Exception as e:
                print(f"[{datetime.now()}] Error parsing last post time for cooldown check: {e}")
                
    # 2. Check Content Calendar Queue (CSV)
    csv_file = "content_calendar.csv"
    
    def check_pending():
        if os.path.exists(csv_file):
            import csv
            try:
                with open(csv_file, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get("status") == "pending":
                            return row
            except Exception as e:
                print(f"Error reading content calendar: {e}")
        return None

    pending_post = check_pending()
    if not pending_post:
        print(f"[{datetime.now()}] Calendar Queue: No pending posts found. Triggering auto-batch generation...")
        try:
            from bulk_generator import generate_bulk_calendar
            generate_bulk_calendar()
            pending_post = check_pending()
        except Exception as e:
            print(f"[{datetime.now()}] Error running auto-batch generation: {e}")
            
    if pending_post:
        post_id = pending_post["post_id"]
        print(f"[{datetime.now()}] Calendar Queue: Found pending post '{post_id}' ({pending_post['category']} - {pending_post['title']})")
        
        # Verify images
        image_paths_str = pending_post.get("image_paths", "")
        image_paths = [p.strip() for p in image_paths_str.split(";") if p.strip()]
        
        missing_files = [p for p in image_paths if not os.path.exists(p)]
        if missing_files:
            print(f"[{datetime.now()}] Warning: Pregenerated image files not found for post '{post_id}': {missing_files}. Skipping this row.")
        else:
            caption = pending_post.get("caption", "")
            
            if is_dry_run:
                print(f"[DRY RUN] Would upload pre-generated post '{post_id}' with images: {image_paths}")
                safe_caption = caption.encode('ascii', errors='ignore').decode('ascii')
                print(f"[DRY RUN] Caption would be:\n{safe_caption}")
                return
                
            print(f"Uploading pre-generated post '{post_id}' to Instagram...")
            success = upload_carousel(image_paths, caption)
            
            if success:
                update_calendar_status(csv_file, post_id, "posted")
                database.mark_as_processed(
                    post_id,
                    pending_post["title"],
                    f"Bulk Calendar - {pending_post['category']}",
                    topic=pending_post.get("topic"),
                    format=pending_post.get("format")
                )
                print(f"[{datetime.now()}] Pregenerated job completed successfully.")
                return
            else:
                print(f"[{datetime.now()}] Job failed during pregenerated upload. Will retry on next run.")
                return
                
    # Determine mode based on time of day (Morning < 14:00 = carousel, Evening >= 14:00 = infographic)
    current_hour = datetime.now().hour
    mode = "carousel" if current_hour < 14 else "infographic"
    if override_mode:
        mode = override_mode
    print(f"Mode selected: {mode}")
    
    # 2. Select curated topic & format dynamically using Variety Selector
    print("Selecting curated topic and format from Variety Selector...")
    post = get_next_topic_job(mode=mode)
    if not post:
        print("Failed to select a topic. Exiting job.")
        return
        
    if database.is_processed(post["id"]):
        print(f"Post {post['id']} already processed. Exiting job.")
        return
        
    # 3. Process with AI (Gemini 2.5 Flash)
    print(f"Generating content for: {post['title']}")
    structured_data = process_content_for_carousel(post, mode=mode)
    if not structured_data:
        print("Failed to generate content via Gemini. Exiting job.")
        return
        
    # 4. Generate Images
    print("Generating images...")
    output_dir = os.path.join(os.getcwd(), "output")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    # Generate background dynamically based on topic essence (only for Carousel mode)
    bg_image_path = None
    if mode == "carousel":
        prompt = structured_data.get("background_prompt")
        if not prompt or prompt.strip() == "":
            prompt = "cozy vanity desk flatlay, open blank journal, cream roses in a vase, warm candle light, pink coffee mug, soft warm lighting, cinematic"
        print(f"Downloading dynamic backdrop matching topic essence: '{prompt}'")
        bg_image_path = generate_background_image(prompt, os.path.join(os.getcwd(), "background.jpg"))
        if not bg_image_path:
            print("Failed to generate background image via API. Selecting dynamic fallback...")
            topic_lower = prompt.lower()
            if "hair" in topic_lower or "scalp" in topic_lower or "locks" in topic_lower or "braid" in topic_lower:
                fallback_bg_url = "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?q=80&w=1080&auto=format&fit=crop"
            elif "nail" in topic_lower or "hand" in topic_lower or "manicure" in topic_lower:
                fallback_bg_url = "https://images.unsplash.com/photo-1604654894610-df63bc536371?q=80&w=1080&auto=format&fit=crop"
            elif "perfume" in topic_lower or "scent" in topic_lower or "fragrance" in topic_lower:
                fallback_bg_url = "https://images.unsplash.com/photo-1594035910387-fea47794261f?q=80&w=1080&auto=format&fit=crop"
            elif "makeup" in topic_lower or "cosmetics" in topic_lower:
                fallback_bg_url = "https://images.unsplash.com/photo-1596462502278-27bfdc403348?q=80&w=1080&auto=format&fit=crop"
            else:
                import random
                fallback_bg_url = random.choice([
                    "https://images.unsplash.com/photo-1608248597279-f99d160bfcbc?q=80&w=1080&auto=format&fit=crop", # marble spa cosmetics flatlay
                    "https://images.unsplash.com/photo-1556228578-0d85b1a4d571?q=80&w=1080&auto=format&fit=crop", # green leaves/skincare bottles flatlay
                    "https://images.unsplash.com/photo-1512290923902-8a9f81dc236c?q=80&w=1080&auto=format&fit=crop"  # rose petals/oil dropper flatlay
                ])
                
            import requests
            try:
                print(f"Downloading fallback background: {fallback_bg_url}")
                r = requests.get(fallback_bg_url, timeout=20)
                if r.status_code == 200:
                    bg_image_path = os.path.join(os.getcwd(), "background.jpg")
                    with open(bg_image_path, "wb") as f:
                        f.write(r.content)
                    print("Successfully downloaded dynamic background fallback.")
            except Exception as e:
                print(f"Warning: Failed to fetch Unsplash background fallback: {e}")
                
            # If still None, check if existing background.jpg exists in workspace
            if not bg_image_path and os.path.exists(os.path.join(os.getcwd(), "background.jpg")):
                bg_image_path = os.path.join(os.getcwd(), "background.jpg")
                print("Falling back to existing background.jpg in workspace.")
                
            if not bg_image_path:
                print("Failed to obtain any background image. Exiting.")
                return

    
    username = os.getenv("INSTAGRAM_USERNAME", "aura__and__glow")
    
    image_paths = generate_carousel_images(structured_data, output_dir, mode=mode, bg_image_path=bg_image_path, username=username)
    if not image_paths:
        print("Failed to generate images. Exiting job.")
        return
        
    # 5. Upload to Instagram
    caption = structured_data.get("caption") or structured_data.get("Instagram caption") or structured_data.get("instagram_caption") or "Transform your daily routine! Save this post for your next self-care Sunday! ♡ #selfcare #dailyhabits"
    
    if is_dry_run:
        print("[DRY RUN] Skipping upload to Instagram.")
        safe_caption = caption.encode('ascii', errors='ignore').decode('ascii')
        print(f"[DRY RUN] Caption would be:\n{safe_caption}")
        return
        
    print("Uploading to Instagram...")
    success = upload_carousel(image_paths, caption)
    
    if success:
        database.mark_as_processed(
            post["id"], 
            post["title"], 
            post["source"], 
            topic=post.get("topic"), 
            format=post.get("format")
        )
        print(f"[{datetime.now()}] Job completed successfully.")
    else:
        print(f"[{datetime.now()}] Job failed during upload.")
 
def run_dry_test(override_mode=None):
    """Run a single test execution without actual upload or scheduling"""
    print("Running Dry Test...")
    job(override_mode=override_mode, is_dry_run=True)
    print("Check the 'output' directory for generated images.")

if __name__ == "__main__":
    # CLI parameter flags
    override_mode = None
    if "--mode=infographic" in sys.argv:
        override_mode = "infographic"
    elif "--mode=carousel" in sys.argv:
        override_mode = "carousel"
        
    if len(sys.argv) > 1:
        if "--test" in sys.argv:
            run_dry_test(override_mode)
        elif "--run-now" in sys.argv:
            print("Running a live job immediately...")
            is_force = "--force" in sys.argv
            job(override_mode=override_mode, is_force=is_force)
    else:
        database.init_db()
        print("Starting Scheduler. Jobs will run twice a day at 9:00 AM and 6:00 PM.")
        scheduler = BlockingScheduler()
        # Schedule job twice a day
        scheduler.add_job(job, 'cron', hour=9, minute=0)
        scheduler.add_job(job, 'cron', hour=18, minute=0)
        
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            pass
