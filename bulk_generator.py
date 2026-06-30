import os
import json
import csv
import shutil
import time
import random
from ai_engine import generate_content_with_fallback
from image_generator import generate_carousel_images
from free_image_gen import generate_background_image

def generate_dynamic_configs(start_day=1):
    configs = []
    topics = ["Skincare", "Haircare", "Wellness"]
    categories = ["Dadi Maa Ke Nuskhe", "Desi Nuskhe"]
    formats_carousel = ["Sunday Reset Checklist", "Myth vs Fact", "Routines", "This or That"]
    formats_infographic = ["DIY Beauty Recipe"]
    
    # Pre-curated traditional ideas matching topics
    skincare_ideas = [
        "Cucumber & potato juice soothing eye patches for dark circles and puffiness",
        "Gram flour (Besan), curd (Dahi), and a pinch of turmeric body scrub for skin polishing",
        "Rosewater and glycerin nightly facial mist for soft, hydrated, dewy skin",
        "Aloe vera gel and coffee grounds gentle facial scrub for exfoliation and blood circulation",
        "Honey and raw milk gentle morning face wash for deep hydration and soothing"
    ]
    
    haircare_ideas = [
        "Onion juice and coconut oil scalp massage routine to boost hair thickness and stop hair fall",
        "Coconut oil infused with curry leaves and fenugreek seeds for strong hair roots and shine",
        "Hibiscus flower and leaf hair mask for deep conditioning and preventing premature greying",
        "Amla powder and coconut oil overnight hair mask for deep nourishment",
        "Yogurt (Dahi) and honey cooling scalp mask for dandruff control and hair softness"
    ]
    
    wellness_ideas = [
        "Ginger, Tulsi, and honey warm morning tea for digestion and clear, glowing skin",
        "Warm water infused with fennel seeds (Saunf) drank first thing in the morning for gut health",
        "Warm turmeric milk (Haldi Doodh) with a pinch of black pepper and ghee before bed for immunity",
        "Coconut oil pulling (Gandusha) routine for oral health and detoxification",
        "Soaked almonds and raisins morning habit for energy and natural skin radiance"
    ]
    
    for i in range(7):
        day_num = start_day + i
        topic = random.choice(topics)
        category = random.choice(categories)
        mode = "carousel" if random.random() < 0.5 else "infographic"
        
        if mode == "carousel":
            format_type = random.choice(formats_carousel)
        else:
            format_type = random.choice(formats_infographic)
            
        if topic == "Skincare":
            desc = random.choice(skincare_ideas)
        elif topic == "Haircare":
            desc = random.choice(haircare_ideas)
        else:
            desc = random.choice(wellness_ideas)
            
        post_id = f"nuskhe_day{day_num}_{topic.lower()}_{format_type.lower().replace(' ', '_')}"
        
        configs.append({
            "post_id": post_id,
            "category": category,
            "topic": topic,
            "mode": mode,
            "format": format_type,
            "prompt_desc": f"{desc}. Heart-touching grandmother remedy narrative."
        })
    return configs

def generate_bulk_calendar():
    print("=" * 80)
    print("       BULK CONTENT GENERATION CALENDAR PIPELINE")
    print("=" * 80)
    
    os.makedirs("pregenerated_posts", exist_ok=True)
    csv_file = "content_calendar.csv"
    
    # 1. Read existing rows
    existing_rows = []
    if os.path.exists(csv_file):
        try:
            with open(csv_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                existing_rows = list(reader)
        except Exception as e:
            print(f"Warning: could not read {csv_file}: {e}")
            
    # Check if there are any pending posts in the calendar
    pending_posts = [row for row in existing_rows if row.get("status") == "pending"]
    if pending_posts:
        print(f"Content Calendar: Found {len(pending_posts)} pending posts in calendar. Skipping generation.")
        return False
        
    # No pending posts left, let's generate the next batch!
    start_day = len(existing_rows) + 1
    print(f"No pending posts left in calendar. Generating next batch of 7 days starting at Day {start_day}...")
    
    calendar_configs = generate_dynamic_configs(start_day)

    for config in calendar_configs:
        post_id = config["post_id"]
        print(f"\nGenerating post {post_id} ({config['category']} - {config['topic']})...")
        
        # 1. Fetch AI generated data
        structured_data = get_ai_data(config)
        if not structured_data:
            print(f"Failed to generate structured data for post '{post_id}'. Skipping.")
            continue
            
        # 2. Render visuals
        print(f"Rendering visual assets for post '{post_id}'...")
        temp_dir = os.path.join(os.getcwd(), f"temp_{post_id}")
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        os.makedirs(temp_dir, exist_ok=True)
        
        # Generate background image dynamically if in carousel mode
        bg_image_path = None
        if config["mode"] == "carousel":
            bg_prompt = structured_data.get("background_prompt")
            if not bg_prompt or bg_prompt.strip() == "":
                bg_prompt = "aesthetic vanity table flatlay, brass oil lamp, rose petals, vintage brass container, soft lighting, cozy warm environment"
            
            temp_bg_path = os.path.join(temp_dir, "background.jpg")
            bg_image_path = generate_background_image(bg_prompt, temp_bg_path)
            
            # If API fails, check for fallback
            if not bg_image_path:
                print("Fallback background download...")
                fallback_url = "https://images.unsplash.com/photo-1608248597279-f99d160bfcbc?q=80&w=1080&auto=format&fit=crop"
                import requests
                try:
                    r = requests.get(fallback_url, timeout=20)
                    if r.status_code == 200:
                        bg_image_path = temp_bg_path
                        with open(bg_image_path, "wb") as f:
                            f.write(r.content)
                except Exception as e:
                    print(f"Failed to fetch Unsplash background: {e}")
                    
        # Call image generator to render
        try:
            image_paths = generate_carousel_images(
                structured_data, 
                output_dir=temp_dir, 
                mode=config["mode"], 
                bg_image_path=bg_image_path, 
                username="aura__and__glow"
            )
        except Exception as e:
            print(f"Error rendering images: {e}")
            image_paths = []
            
        if not image_paths:
            print(f"Failed to render visual assets for post '{post_id}'. Cleaning up.")
            shutil.rmtree(temp_dir, ignore_errors=True)
            continue
            
        # Move rendered assets to permanent location
        perm_post_dir = os.path.join("pregenerated_posts", post_id)
        if os.path.exists(perm_post_dir):
            shutil.rmtree(perm_post_dir)
        shutil.move(temp_dir, perm_post_dir)
        
        # Calculate new local paths
        local_images = []
        for img_path in image_paths:
            base_name = os.path.basename(img_path)
            local_images.append(os.path.join("pregenerated_posts", post_id, base_name))
            
        image_paths_str = ";".join(local_images)
        
        # 3. Add to content calendar CSV
        row = {
            "post_id": post_id,
            "category": config["category"],
            "mode": config["mode"],
            "topic": config["topic"],
            "title": structured_data.get("title", structured_data.get("hook", "")),
            "subtitle": structured_data.get("subtitle", ""),
            "badge": structured_data.get("badge", ""),
            "ingredients": json.dumps(structured_data.get("ingredients", [])),
            "steps": json.dumps(structured_data.get("method_steps", structured_data.get("slides", []))),
            "caption": structured_data.get("caption", "A traditional beauty and wellness secret for you. ♡ #diyskincare #selfcare"),
            "image_paths": image_paths_str,
            "status": "pending",
            "scheduled_date": ""
        }
        
        append_to_csv(csv_file, row)
        print(f"Post '{post_id}' successfully pre-generated and added to {csv_file}!")
        time.sleep(2) # rate limit safety pause
    return True

def get_ai_data(config: dict) -> dict:
    category = config["category"]
    topic = config["topic"]
    format_type = config["format"]
    mode = config["mode"]
    desc = config["prompt_desc"]
    
    if mode == "infographic":
        prompt = f"""
        You are an expert Instagram content creator and high-end beauty aesthetician specializing in traditional Desi Indian home remedies.
        Create a gorgeous, single tall vertical PORTRAIT DIY recipe guide for:
        
        Series/Category: {category}
        Topic: {topic}
        Post Description: {desc}

        Requirements:
        1. Produce a single highly structured JSON object representing a premium, traditional self-care recipe.
        2. Provide a bold, elegant Serif `title` (under 5 words, e.g., "HALDI-CHANDAN MASK", "AMLA SHAMPOO", "GOLDEN TURMERIC MILK").
        3. Provide a warm, gold-spaced `subtitle` (e.g. "TRADITIONAL • GLOWING • desI RITUAL" or "PURE • ANCIENT • AYURVEDIC").
        4. Provide a target benefit capsule `badge` (e.g., "FOR BRIDAL GOLDEN GLOW" or "FOR SILKY BLACK INDIAN HAIR").
        5. Define exactly 4 `ingredients`. Each ingredient object MUST contain:
           - `quantity`: exact measurements (e.g., "2 tbsp", "1 tsp", "1 cup").
           - `name`: ingredient name (e.g., "Chandan Powder", "Wild Turmeric", "Raw Honey", "Rose Water").
           - `benefit`: short benefit description (e.g., "Combats bacteria & brightens skin").
           - `icon_type`: strictly one keyword from: "seeds", "milk", "powder", "aloe", "oil", "water", "default".
        6. Provide an array of exactly 5 horizontal `method_steps`. Each step object MUST contain:
           - `number`: integer (1, 2, 3, 4, 5).
           - `description`: elegant recipe instructions (under 12 words, e.g., "Mix sandal powder with turmeric in a bowl", "Add raw milk to form a smooth paste").
        7. Provide a final `method_footer` rinse banner text (e.g., "Apply on face and rinse with cool water after 20 mins").
        8. Define exactly 4 circular `benefits`. Each benefit object MUST contain:
           - `title`: punchy benefit text (under 4 words, e.g., "Reduces active acne", "Brings instant glow", "Soothes skin tan", "Nourishes deeply").
           - `icon_type`: strictly one keyword from: "wrinkle", "tight", "natural", "youthful", "default".
        9. Customize all 4 photographic prompts (`main_model_prompt`, `decor_tray_prompt`, `before_prompt`, `after_prompt`) strictly based on the recipe ingredients:
           - `main_model_prompt`: close-up of a beautiful young woman smiling with eyes closed, with a golden sandalwood/turmeric facial paste applied on her face, glowing skin texture, soft diffused warm studio lighting, surrounded by marigold petals.
           - `decor_tray_prompt`: aesthetic traditional brass tray with a small brass bowl filled with turmeric paste, sandalwood log, fresh jasmine blossoms, clean spa flatlay.
           - `before_prompt`: macro photograph of unmanicured dull facial skin, dry texture, close-up.
           - `after_prompt`: macro photograph of smooth, highly glowing golden-hued facial skin, hydrated, close-up.
        10. Provide an engaging, long, heart-touching Instagram caption explaining the history or grandmother's voice behind the remedy, with optimized hashtags.
        
        Output JSON format ONLY:
        {{
            "title": "Aesthetic Title",
            "subtitle": "Subtitle Here",
            "badge": "Badge text",
            "ingredients": [
                {{"quantity": "2 tbsp", "name": "Ingredient A", "benefit": "Benefit here", "icon_type": "default"}},
                {{"quantity": "1 tsp", "name": "Ingredient B", "benefit": "Benefit here", "icon_type": "default"}},
                {{"quantity": "1 tbsp", "name": "Ingredient C", "benefit": "Benefit here", "icon_type": "default"}},
                {{"quantity": "2 tbsp", "name": "Ingredient D", "benefit": "Benefit here", "icon_type": "default"}}
            ],
            "method_steps": [
                {{"number": 1, "description": "Step 1 description"}},
                {{"number": 2, "description": "Step 2 description"}},
                {{"number": 3, "description": "Step 3 description"}},
                {{"number": 4, "description": "Step 4 description"}},
                {{"number": 5, "description": "Step 5 description"}}
            ],
            "method_footer": "Rinse instructions...",
            "benefits": [
                {{"title": "Benefit 1", "icon_type": "default"}},
                {{"title": "Benefit 2", "icon_type": "default"}},
                {{"title": "Benefit 3", "icon_type": "default"}},
                {{"title": "Benefit 4", "icon_type": "default"}}
            ],
            "main_model_prompt": "Photorealistic prompt here",
            "decor_tray_prompt": "Photorealistic prompt here",
            "before_prompt": "Before prompt here",
            "after_prompt": "After prompt here",
            "caption": "Heart-touching Instagram caption with hashtags..."
        }}
        """
    else: # carousel
        prompt = f"""
        You are an expert Instagram content creator for a premium self-care and beauty page, specializing in traditional Desi Indian home remedies.
        Create a gorgeous, highly engaging 4-slide SWIPE-THROUGH CAROUSEL for:
        
        Series/Category: {category}
        Topic: {topic}
        Post Format: {format_type}
        Description: {desc}

        Requirements:
        1. Produce a single highly structured JSON object representing a beautiful, traditional home remedy carousel.
        2. Provide exactly 3 slides of instructions, comparisons, or resets.
        3. Provide a scroll-stopping, beautiful `hook` title for Slide 1 (under 8 words, e.g., "Grandmother's Hair Oil Ritual" or "Desi Face Wash Battle").
        4. Provide a handwritten-style `subtitle` for Slide 1 (under 15 words, e.g., "Traditional remedies that touch your heart and glow your skin.").
        5. Provide exactly 2 short, heart-touching traditional self-care quotes (each under 12 words) to be featured on floating notes (e.g. ["Desi remedies are a warm hug.", "Nourish yourself like dadi did."]).
        6. Provide a highly detailed `background_prompt` that describes a cozy, traditional Indian home vanity table flatlay (e.g. "minimalist vanity flatlay, brass container, fresh jasmine flowers, small oil bottle, warm morning sunlight, premium photography").
        7. Structure the exactly 3 objects inside the `slides` array:
           - Slide 1: `title` = Short header (under 4 words), `details` = bullet points or instructions separated by `•` (e.g., "Warm mustard oil • Massage scalp for 10 min"), `icon` = outline icon name strictly from: "sun", "heart", "clock", "leaf", "sparkles", "book", "cup", "flower".
           - Slide 2: `title` = Short header (under 4 words), `details` = instruction with `•`, `icon` = choice from set.
           - Slide 3: `title` = Short header (under 4 words), `details` = instruction/verdict with `•`, `icon` = choice from set.
        8. Provide an engaging, long, heart-touching Instagram caption with optimized hashtags.
        
        Output JSON format ONLY:
        {{
            "hook": "Scroll-stopping Hook Title",
            "subtitle": "Subtitle Here",
            "quotes": [
                "Quote 1",
                "Quote 2"
            ],
            "background_prompt": "Detailed flatlay image generation prompt",
            "slides": [
                {{"title": "SLIDE ONE TITLE", "details": "Instruction 1 • Instruction 2", "icon": "leaf"}},
                {{"title": "SLIDE TWO TITLE", "details": "Instruction 1 • Instruction 2", "icon": "heart"}},
                {{"title": "SLIDE THREE TITLE", "details": "Instruction 1 • Instruction 2", "icon": "sparkles"}}
            ],
            "caption": "Heart-touching Instagram caption with hashtags..."
        }}
        """
        
    response_text = generate_content_with_fallback(prompt)
    if not response_text:
        return None
        
    try:
        text = response_text.replace('```json', '').replace('```', '').strip()
        return json.loads(text)
    except Exception as e:
        print(f"Error parsing Gemini response: {e}")
        return None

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

if __name__ == "__main__":
    generate_bulk_calendar()
