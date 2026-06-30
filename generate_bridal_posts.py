import os
import json
import csv
import shutil
from free_image_gen import generate_background_image
from image_generator import generate_carousel_images

def generate_bridal_posts():
    print("=" * 80)
    print("       GENERATING BRIDAL COUNTDOWN DIARIES SERIES")
    print("=" * 80)
    
    os.makedirs("pregenerated_posts", exist_ok=True)
    csv_file = "content_calendar.csv"
    
    posts = [
        {
            "post_id": "bridal_diaries_emergency_kit",
            "category": "Bridal Countdown Diaries",
            "mode": "bridal_infographic",
            "topic": "Bridal Prep",
            "title": "The Bridal Emergency Kit",
            "subtitle": "Last-minute styling, wardrobe, and health essentials",
            "badge": "THE ESSENTIAL BRIDAL CHECKLIST",
            "layout_type": "checklist",
            "checklist_sections": [
                {
                    "title": "Styling & Wardrobe",
                    "items": [
                        "Double-Sided Fabric Tape (for wardrobe fixes)",
                        "Safety Pins (assorted sizes for heavy garments)",
                        "Hair Pins & Saree Tuckers (saree drape settings)",
                        "Blotting Paper & Tissues (quick sweat/shine control)"
                    ]
                },
                {
                    "title": "First-Aid & Wellness",
                    "items": [
                        "Band-aids & Blister Patches (for heavy shoe bites)",
                        "Antacids & Pain Relievers (headache/acidity fix)",
                        "Norethisterone (doctor-approved period delay pill)",
                        "Chocolates & Energy Pills (for quick glucose boost)"
                    ]
                }
            ],
            "ingredients": [],
            "method_steps": [],
            "caption": "✨ The Bridal Countdown Diaries: Part 1 - The Ultimate Bridal Emergency Kit ✨\n\nEvery bride deserves a wedding day that feels like a fairytale, but let's be real—wardrobe mishaps, blisters, and sudden headaches are very real party crashers! That's why having a bridesmaid-approved Bridal Emergency Kit is an absolute non-negotiable.\n\nFrom double-sided fabric tape to save a loose seam, to safety pins that rescue your heavy dupatta, and blister patches that keep you dancing in those gorgeous heels—these tiny items are your literal lifesavers! Don't forget wellness essentials like antacids, pain relievers, and a quick chocolate bar for that instant energy boost when things get hectic.\n\nShare this checklist with your bridesmaids and save this post to stay prepared for your dream day! ♡\n\n#BridalCountdown #BridalEmergencyKit #WeddingPrep #DesiBride #IndianWedding #BridesmaidDuty #BridalTips #SelfCareBride #WeddingPlanning #BridalTrousseau #GlowAndGrace #AuraAndGlow",
            "bg_prompt": "flatlay vanity setup, gold earrings, silk fabric, soft lighting, warm beige colors, clean shadows, premium flatlay",
            "inset_prompt": "close-up flatlay of a luxury bridal cosmetics emergency pouch, safety pins, open gold lipstick, tiny transparent medicine bottles, high-end wedding details, clean soft shadows"
        },
        {
            "post_id": "bridal_diaries_glow_facial",
            "category": "Bridal Countdown Diaries",
            "mode": "bridal_infographic",
            "topic": "DIY Skincare",
            "title": "DIY Bridal Glow Facial",
            "subtitle": "Traditional recipe for deep cleansing & instant radiance",
            "badge": "AYURVEDIC RITUAL AT HOME",
            "layout_type": "recipe",
            "checklist_sections": [],
            "ingredients": [
                {"quantity": "1 tbsp", "name": "Licorice Powder (Mulethi)"},
                {"quantity": "1 tbsp", "name": "Sandalwood Powder (Chandan)"},
                {"quantity": "1 tsp", "name": "Rose Powder"},
                {"quantity": "1 tsp", "name": "Rice Flour (Chawal ka Aata)"},
                {"quantity": "2 tbsp", "name": "Fresh Curd or Raw Milk"}
            ],
            "method_steps": [
                "Cleanse: Wash face with a mild cleanser using the 60-second massage rule.",
                "Mix: Combine all dry herbal powders in a clean brass or ceramic bowl.",
                "Blend: Add fresh curd or raw milk and stir into a smooth, thick paste.",
                "Apply: Spread evenly over face and neck, avoiding the sensitive eye area.",
                "Rinse: Allow to dry for 20 minutes, then rinse gently using lukewarm water."
            ],
            "caption": "✨ The Bridal Countdown Diaries: Part 2 - DIY Bridal Glow Facial ✨\n\nLooking for that perfect, lit-from-within bridal radiance without harsh chemicals? Dadi Maa's traditional ubtan is here to save the day! This custom home facial combines the skin-lightening magic of Licorice (Mulethi) and Sandalwood, balanced by cooling rose powder and exfoliating rice flour.\n\nRaw milk or curd provides lactic acid that gently dissolves dead cells, leaving your skin soft, plump, and deeply hydrated. It's the ultimate natural bridal glow recipe that purifies your skin from within.\n\nTry this twice a week in the run-up to your big day and watch your skin transform! Save this recipe for your self-care routine! 💛\n\n#BridalGlow #HomeFacial #DIYSkincare #TraditionalRemedy #AyurvedicSkincare #BridalCountdown #NaturalBeauty #DesiRemedies #GlowingSkin #SandalwoodMask #BridalSkincare #AuraAndGlow",
            "bg_prompt": "terracotta bowl with white powders, raw sandalwood log, rose petals, dry jasmine, soft morning light, warm cream background",
            "inset_prompt": "close-up of a beautiful young Indian bride smiling softly, glowing skin, wedding jewelry, soft warm studio lighting, white roses, beauty portrait"
        },
        {
            "post_id": "bridal_diaries_sixty_sec_ctm",
            "category": "Bridal Countdown Diaries",
            "mode": "bridal_infographic",
            "topic": "Daily Skincare",
            "title": "The 60-Second CTM Routine",
            "subtitle": "Daily skincare habits for smooth, hydrated skin",
            "badge": "DAILY SKINCARE ESSENTIALS",
            "layout_type": "recipe",
            "checklist_sections": [],
            "ingredients": [
                {"quantity": "1 min", "name": "Gentle Cleanser Massage"},
                {"quantity": "3-4 drops", "name": "Pure Rose Water (Toner)"},
                {"quantity": "1 dollop", "name": "Organic Aloe Gel / Moisturizer"},
                {"quantity": "2/wk", "name": "Kasturi Manjal & Besan pack"}
            ],
            "method_steps": [
                "Cleansing: Massage cleanser into damp skin for exactly 60 seconds to clean sebum.",
                "Rinsing: Wash off with cold water to refresh and tighten pores.",
                "Toning: Spray pure Rose Water on face and neck to balance pH and hydrate.",
                "Moisturizing: Press Aloe Gel or moisturizer into damp skin to lock in moisture.",
                "Weekly Boost: Apply a wild turmeric, rosewater, and besan pack twice a week."
            ],
            "caption": "✨ The Bridal Countdown Diaries: Part 3 - The 60-Second CTM Routine ✨\n\nConsistency is the true secret behind glowing bridal skin! Instead of rushing your face wash, follow the 60-second rule. Massaging your mild cleanser gently for a full minute allows it to break down sebum, dirt, and impurities from deep within your pores.\n\nFollow up immediately with a spritz of pure Rose Water to soothe and tone your skin. While your face is still slightly damp, lock in that moisture with organic Aloe Gel or your favorite lightweight moisturizer. This simple Cleanse-Tone-Moisturize (CTM) ritual keeps your skin barrier strong, hydrated, and radiant.\n\nMake this a daily habit for skin that your future self will thank you for! Save this guide and start tonight! 🌹\n\n#60SecondRule #CTMRoutine #DailySkincare #GlowingSkin #SkincareHabits #BridalSkincare #RoseWaterToner #HealthySkinBarrier #DesiBeauty #SelfCareRoutine #AuraAndGlow",
            "bg_prompt": "flatlay skincare bottles, clear rose water spray bottle, fresh green aloe vera leaf, white clean towel, warm neutral lighting, soft shadows",
            "inset_prompt": "aesthetic close-up of a woman's hands spritzing rose water mist on her face, eyes closed, clear skin, water droplets, dewy glow, soft lighting"
        }
    ]
    
    for post in posts:
        post_id = post["post_id"]
        print(f"\nProcessing bridal post {post_id}...")
        
        # Create output directory
        post_dir = os.path.join("pregenerated_posts", post_id)
        if os.path.exists(post_dir):
            shutil.rmtree(post_dir)
        os.makedirs(post_dir, exist_ok=True)
        
        # 1. Generate background image
        bg_image_path = os.path.join(post_dir, "background.jpg")
        print(f"Generating background for {post_id}...")
        generate_background_image(post["bg_prompt"], bg_image_path)
        
        # 2. Generate inset illustration image
        inset_image_path = os.path.join(post_dir, "illustration_post.jpg")
        print(f"Generating inset image for {post_id}...")
        generate_background_image(post["inset_prompt"], inset_image_path)
        post["inset_image_path"] = inset_image_path
        
        # 3. Render infographic
        print(f"Rendering infographic for {post_id}...")
        try:
            image_paths = generate_carousel_images(
                post,
                output_dir=post_dir,
                mode="bridal_infographic",
                bg_image_path=bg_image_path,
                username="aura__and__glow"
            )
        except Exception as e:
            print(f"Error rendering: {e}")
            image_paths = []
            
        if not image_paths:
            print(f"Failed rendering {post_id}.")
            continue
            
        # 4. Add to content calendar CSV
        image_paths_str = ";".join([os.path.join("pregenerated_posts", post_id, os.path.basename(p)) for p in image_paths])
        
        row = {
            "post_id": post_id,
            "category": post["category"],
            "mode": post["mode"],
            "topic": post["topic"],
            "title": post["title"],
            "subtitle": post["subtitle"],
            "badge": post["badge"],
            "ingredients": json.dumps(post["ingredients"]),
            "steps": json.dumps(post["method_steps"]),
            "caption": post["caption"],
            "image_paths": image_paths_str,
            "status": "pending",
            "scheduled_date": ""
        }
        
        # Read current CSV rows to make sure we don't duplicate
        existing_ids = []
        if os.path.exists(csv_file):
            try:
                with open(csv_file, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    existing_ids = [r.get("post_id") for r in reader if r.get("post_id")]
            except Exception as e:
                print(f"Error checking existing rows: {e}")
                
        if post_id in existing_ids:
            print(f"Post '{post_id}' already exists in calendar. Updating its row to pending...")
            update_calendar_row(csv_file, post_id, image_paths_str, post["caption"])
        else:
            append_to_csv(csv_file, row)
            print(f"Post '{post_id}' successfully added to {csv_file} as pending!")
            
    print("\nAll 3 Bridal Countdown Diaries posts generated and added to the content calendar!")

def append_to_csv(file_path: str, row: dict):
    headers = [
        "post_id", "category", "mode", "topic", "title", "subtitle", 
        "badge", "ingredients", "steps", "caption", "image_paths", 
        "status", "scheduled_date"
    ]
    file_exists = os.path.exists(file_path)
    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

def update_calendar_row(csv_path, post_id, image_paths_str, caption):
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
                    row["status"] = "pending"
                    row["image_paths"] = image_paths_str
                    row["caption"] = caption
                writer.writerow(row)
        shutil.move(temp_file.name, csv_path)
    except Exception as e:
        print(f"Error updating row: {e}")

if __name__ == "__main__":
    generate_bridal_posts()
