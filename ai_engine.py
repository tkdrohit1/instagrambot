import os
import google.generativeai as genai
import json
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini Fallback List
api_keys = []
for var_name in ["GEMINI_API_KEY", "GEMINI_API_KEY1"]:
    key = os.getenv(var_name)
    if key and key.strip() != "" and "your_" not in key:
        api_keys.append((var_name, key))

def generate_content_with_fallback(prompt: str) -> str:
    """
    Attempts to generate content trying each available API key in order.
    If a key fails (e.g. rate limit/exhaustion), it prints a warning and tries the next one.
    """
    if not api_keys:
        print("No valid Gemini API keys configured. Returning dummy structured data.")
        return None

    last_error = None
    for key_name, key in api_keys:
        try:
            print(f"Attempting to generate content using {key_name}...")
            genai.configure(api_key=key)
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"WARNING: {key_name} failed. Error: {e}")
            last_error = e
            # Continue to loop and try next key

    # If we get here, all keys failed
    print("*" * 60)
    print("CRITICAL ERROR: ALL CONFIGURED GEMINI API KEYS HAVE BEEN EXHAUSTED!")
    print("Please check your billing plans or rate limits for both key sources.")
    print("*" * 60)
    return None

def process_content_for_carousel(job_data: dict, mode: str = "carousel") -> dict:
    """
    Takes a variety job (topic & format) and uses Gemini to format it into 
    either a photographic Carousel (for Routines/Steps) OR a gorgeous, photorealistic Unified Recipe Infographic.
    """
    topic = job_data.get("topic", "Skincare")
    format_type = job_data.get("format", "Routines")
    
    # If no keys are set, fallback immediately to dummy data
    if not api_keys:
        print("Using dummy fallback data since no API keys are configured.")
        return get_dummy_data(mode, topic, format_type)

    if mode == "infographic":
        prompt = f"""
        You are an expert Instagram content creator, high-end skincare advertiser, and beauty aesthetician.
        Create a gorgeous, single tall vertical PORTRAIT SKINCARE/HAIRCARE/NAIL/WELLNESS RECIPE INFOGRAPHIC matching the provided anti-ageing reference layout for:
        
        Category/Topic: {topic}
        Post Format: {format_type}

        Requirements:
        1. Produce a single highly structured JSON object representing a premium, extremely detailed DIY beauty recipe/remedy guide.
        2. Provide a bold, elegant Serif `title` (under 5 words, e.g., "ANTI-AGEING MASK", "GLOWING SKIN SCRUB", "ROSEMARY HAIR ELIXIR", "ROSE NAIL BATH").
        3. Provide a warm, gold-spaced `subtitle` (e.g. "NATURAL • EFFECTIVE • YOUTHFUL" or "PURE • GLOWING • BOTANICAL").
        4. Provide a target benefit capsule `badge` (e.g., "FOR WRINKLE-FREE, GLOWING SKIN" or "FOR SILKY, STRONG HAIR").
        5. Define exactly 4 `ingredients`. Each ingredient object MUST contain:
           - `quantity`: exact measurements (e.g., "2 tbsp", "1/2 cup", "1 tbsp").
           - `name`: ingredient name (e.g., "Chia Seeds", "Raw Milk", "Rice Powder", "Aloe Vera Gel").
           - `benefit`: short, valuable benefit description (e.g., "Rich in omega-3 & antioxidants").
           - `icon_type`: strictly one keyword from: "seeds", "milk", "powder", "aloe", "oil", "water", "default".
        6. Provide an array of exactly 5 horizontal `method_steps`. Each step object MUST contain:
           - `number`: integer (1, 2, 3, 4, 5).
           - `description`: elegant recipe instructions (under 12 words, e.g., "Soak chia seeds in raw milk overnight", "Blend them into a fine paste").
        7. Provide a final `method_footer` rinse banner text (e.g., "Then, wash your face with lukewarm water" or "Rinse thoroughly with cold water").
        8. Define exactly 4 circular `benefits`. Each benefit object MUST contain:
           - `title`: punchy benefit text (under 4 words, e.g., "Reduces fine lines", "Tightens & firms skin", "Natural glow booster", "Leaves skin soft").
           - `icon_type`: strictly one keyword from: "wrinkle", "tight", "natural", "youthful", "default".
        9. Customize all 4 photographic prompts (`main_model_prompt`, `decor_tray_prompt`, `before_prompt`, `after_prompt`) strictly based on the selected post topic category:
           - **If Skincare/Bodycare/Wellness/Habits**:
             * `main_model_prompt`: close-up of a beautiful young woman smiling with eyes closed, wearing a headband, with a [color/texture matching the mask, e.g. gray speckled chia seed or yellow turmeric] facial mask applied on her face, natural skin texture with fine visible pores, soft lighting, surrounding green leaves.
             * `decor_tray_prompt`: aesthetic wooden tray with a glass jar filled with the mask, wooden spoon, raw ingredients (honey, rose petals), clean spa flatlay.
             * `before_prompt`: macro photograph of clean bare female facial skin, natural pores, close-up.
             * `after_prompt`: macro photograph of glowing dewy female facial skin, natural pores, hydrated skin, commercial close-up.
           - **If Haircare/Hairstyle**:
             * `main_model_prompt`: close-up of a beautiful woman with gorgeous, shiny, voluminous silky hair (NO face mask!), showing off her healthy hair and roots, massaging a golden rosemary/castor oil blend into her scalp, smiling with eyes closed, soft lighting, fresh rosemary sprigs.
             * `decor_tray_prompt`: flatlay cosmetics advertising, wooden tray with a glass dropper bottle of hair oil, fresh rosemary sprigs, castor seeds, premium hair product display.
             * `before_prompt`: macro photograph of dry, frizzy, split-ended female hair strands, damaged hair close-up.
             * `after_prompt`: macro photograph of smooth, silky, high-shine healthy female hair strands, vibrant hair texture close-up.
           - **If Nails**:
             * `main_model_prompt`: beautiful, elegant hands showcasing a fresh, pristine manicure, fingers resting gently on a luxury rose petal cosmetic tray, smooth skin.
             * `decor_tray_prompt`: cosmetic flatlay showing a glass cuticle oil bottle, nail buffer, wooden bowl with rose petals, fresh water drops.
             * `before_prompt`: macro photograph of chipped, dry, unmanicured natural fingernails close-up.
             * `after_prompt`: macro photograph of glossy, perfectly filed, nudish-pink polished fingernails, luxury manicure close-up.
        10. Provide an engaging, long Instagram caption with optimized hashtags.
        
        Output JSON format ONLY:
        {{
            "title": "Aesthetic Title Here",
            "subtitle": "Subtitle Here",
            "badge": "Badge text here",
            "ingredients": [
                {{"quantity": "2 tbsp", "name": "Chia Seeds", "benefit": "Rich in omega-3 & antioxidants", "icon_type": "seeds"}},
                {{"quantity": "1/2 cup", "name": "Raw Milk", "benefit": "Deeply nourishes & softens skin", "icon_type": "milk"}},
                {{"quantity": "1 tbsp", "name": "Rice Powder", "benefit": "Brightens & improves skin texture", "icon_type": "powder"}},
                {{"quantity": "2 tbsp", "name": "Aloe Vera Gel", "benefit": "Soothes, hydrates & boosts collagen", "icon_type": "aloe"}}
            ],
            "method_steps": [
                {{"number": 1, "description": "Soak chia seeds in raw milk overnight."}},
                {{"number": 2, "description": "Next morning, blend them into a fine paste."}},
                {{"number": 3, "description": "Add rice powder and mix well."}},
                {{"number": 4, "description": "Apply evenly on the face from bottom to top."}},
                {{"number": 5, "description": "After 30 minutes, let the mask dry. Gently massage."}}
            ],
            "method_footer": "Then, wash your face with lukewarm water.",
            "benefits": [
                {{"title": "Reduces fine lines", "icon_type": "wrinkle"}},
                {{"title": "Tightens & firms skin", "icon_type": "tight"}},
                {{"title": "Natural anti-ageing", "icon_type": "natural"}},
                {{"title": "Leaves skin soft & smooth", "icon_type": "youthful"}}
            ],
            "main_model_prompt": "Pollinations AI main model photorealistic prompt here",
            "decor_tray_prompt": "Pollinations AI product tray photorealistic prompt here",
            "before_prompt": "Pollinations AI before close-up prompt here",
            "after_prompt": "Pollinations AI after close-up prompt here",
            "caption": "Instagram caption here with hashtags..."
        }}
        """
    else: # carousel
        prompt = f"""
        You are an expert Instagram content creator for a premium, luxury self-care and beauty page.
        Create a gorgeous, highly engaging 4-slide SWIPE-THROUGH CAROUSEL for the following topic and format:
        
        Category/Topic: {topic}
        Post Format: {format_type}

        Requirements:
        1. Produce a single highly structured JSON object representing a beautiful, premium hybrid Carousel.
        2. Provide exactly 3 slides of step-by-step instructions, comparison options, or checklist actions.
        3. Provide a scroll-stopping, beautiful `hook` title for Slide 1 (under 8 words, elegant, bold, e.g., "The Morning Glow Routine").
        4. Provide a handwritten-style `subtitle` for Slide 1 (under 15 words, e.g., "Three simple habits to start your day beautifully.").
        5. Provide exactly 2 short, inspiring self-care/beauty `quotes` (each under 12 words) to be featured on floating notes (e.g., ["Your daily routine is your self-respect.", "Nourish yourself first."]).
        6. Provide a highly detailed, dynamic `background_prompt` for pollinations.ai that captures the exact essence of the chosen topic. It must describe a luxury, photographic, cozy vanity lifestyle flatlay (e.g., for haircare: "minimalist vanity flatlay, luxury wooden hairbrush, amber oil bottle, fresh silk ribbon, soft cream rose, warm natural sunlight, premium photography"). Do not use static prompts!
        7. Structure the exactly 3 objects inside the `slides` array strictly based on the selected Post Format:
           - **If Format is 'This or That'**:
             * Slide 1 (Step 1): `title` = Option A name (e.g., "SILK PILLOWCASE"), `details` = benefits of option A (under 15 words), `icon` = "sparkles".
             * Slide 2 (Step 2): `title` = Option B name (e.g., "COTTON PILLOWCASE"), `details` = characteristics of option B (under 15 words), `icon` = "leaf".
             * Slide 3 (Step 3): `title` = "THE WINNER" or "THE VERDICT", `details` = verdict explanation (under 15 words), `icon` = "heart".
           - **If Format is 'Myth vs Fact'**:
             * Slide 1 (Step 1): `title` = "THE MYTH", `details` = common beauty misconception (under 15 words), `icon` = "clock".
             * Slide 2 (Step 2): `title` = "THE FACT", `details` = scientific truth or explanation (under 15 words), `icon` = "sparkles".
             * Slide 3 (Step 3): `title` = "THE TAKEAWAY" or "OUR ADVICE", `details` = actionable recommendation (under 15 words), `icon` = "leaf".
           - **If Format is 'Sunday Reset Checklist'**:
             * Slide 1 (Step 1): `title` = "RESET SPACE", `details` = declutter and clean routine (under 15 words), `icon` = "home" or "leaf".
             * Slide 2 (Step 2): `title` = "RESET SKIN", `details` = pampering skincare routine (under 15 words), `icon` = "sparkles".
             * Slide 3 (Step 3): `title` = "RESET MIND", `details` = mindfulness or planning routine (under 15 words), `icon` = "heart".
           - **If Format is 'Routines' or 'Steps to achieve this goal'**:
             * Standard step-by-step beauty/skincare instruction slides (e.g., Step 1: title = "DOUBLE CLEANSE", details = explanation, icon = choice).
        8. The `slides` objects MUST contain exactly:
           - `title`: Short, punchy header in all-caps (under 4 words).
           - `details`: Short, elegant description (under 15 words).
           - `icon`: An outline icon name strictly from this set: "sun", "heart", "clock", "leaf", "sparkles", "book", "cup", "flower".
        9. Provide a highly engaging caption for the Instagram post, including relevant, optimized hashtags.
        
        Output JSON format ONLY:
        {{
            "hook": "Scroll-stopping Hook Here",
            "subtitle": "Handwritten Subtitle Here",
            "quotes": [
                "Quote 1 here",
                "Quote 2 here"
            ],
            "background_prompt": "Detailed dynamic flatlay photographic image generation prompt here",
            "slides": [
                {{"title": "STEP ONE TITLE", "details": "Explanation here", "icon": "leaf"}},
                {{"title": "STEP TWO TITLE", "details": "Explanation here", "icon": "heart"}},
                {{"title": "STEP THREE TITLE", "details": "Explanation here", "icon": "sparkles"}}
            ],
            "caption": "Instagram caption here with hashtags..."
        }}
        """
    
    response_text = generate_content_with_fallback(prompt)
    if not response_text:
        print("Falling back to pre-written dummy data to prevent bot crash.")
        return get_dummy_data(mode, topic, format_type)

    try:
        text = response_text.replace('```json', '').replace('```', '').strip()
        return json.loads(text)
    except Exception as e:
        print(f"Error parsing Gemini JSON response: {e}")
        return get_dummy_data(mode, topic, format_type)

def get_dummy_data(mode: str, topic: str, format_type: str) -> dict:
    if mode == "infographic":
        # Dynamic, category-specific photorealistic fallback recipes!
        if topic == "Nails":
            return {
                "title": "ROSE NAIL BATH",
                "subtitle": "NATURAL • STRONG • SHINY",
                "badge": "FOR STRONGER, GLOWING NAILS",
                "ingredients": [
                    {"quantity": "2 tbsp", "name": "Olive Oil", "benefit": "Deeply hydrates & softens cuticles", "icon_type": "oil"},
                    {"quantity": "1 tbsp", "name": "Lemon Juice", "benefit": "Brightens & whitens yellow nails", "icon_type": "default"},
                    {"quantity": "5 drops", "name": "Lavender Oil", "benefit": "Soothes nail bed & promotes growth", "icon_type": "oil"},
                    {"quantity": "1/2 cup", "name": "Warm Water", "benefit": "Perfect soothing recipe base", "icon_type": "water"}
                ],
                "method_steps": [
                    {"number": 1, "description": "Warm the olive oil slightly in a small bowl."},
                    {"number": 2, "description": "Add fresh lemon juice and stir gently."},
                    {"number": 3, "description": "Drop lavender essential oil into the blend."},
                    {"number": 4, "description": "Soak your clean fingernails for 10-15 minutes."},
                    {"number": 5, "description": "Massage cuticles and pat dry with soft cloth."}
                ],
                "method_footer": "Repeat twice a week for naturally strong nails.",
                "benefits": [
                    {"title": "Prevents brittle nails", "icon_type": "youthful"},
                    {"title": "Whitens & brightens", "icon_type": "natural"},
                    {"title": "Softens dry cuticles", "icon_type": "tight"},
                    {"title": "Promotes growth", "icon_type": "wrinkle"}
                ],
                "main_model_prompt": "macro commercial beauty photography, close-up of beautiful female hands showcasing a fresh, pristine natural manicure, fingers resting gently on a luxury organic rose petal tray, glowing smooth skin, soft warm lighting, professional studio skincare ad, shot on Hasselblad, crisp 8k resolution",
                "decor_tray_prompt": "flatlay commercial cosmetics advertising photography, aesthetic wooden tray with a glass cuticle oil dropper bottle, a small white ceramic bowl with fresh pink rose petals and clear water, soft shadow play, premium organic nail care product display, vibrant colors",
                "before_prompt": "macro photograph of chipped, dry, unmanicured natural fingernails, damaged cuticles, close-up",
                "after_prompt": "macro photograph of glossy, perfectly filed, nudish-pink polished natural fingernails, luxury manicure close-up",
                "caption": "Say goodbye to brittle, weak nails! 💅✨ This all-natural DIY Rose Nail Bath is the ultimate organic remedy to strengthen your nail beds, whiten nail plates, and hydrate dry cuticles. Save this simple self-care ritual for your next spa day at home! ♡\n\n#nailcare #diynails #manicureguide #healthynails #selfcarepage #aestheticlifestyle"
            }
        elif topic == "Haircare" or topic == "Daily Habits" or topic == "Mindful Wellness":
            return {
                "title": "ROSEMARY HAIR ELIXIR",
                "subtitle": "PURE • SILKY • VOLUMINOUS",
                "badge": "FOR STRONGER, GLOWING HAIR",
                "ingredients": [
                    {"quantity": "2 tbsp", "name": "Rosemary Leaves", "benefit": "Stimulates hair follicles & growth", "icon_type": "default"},
                    {"quantity": "3 tbsp", "name": "Castor Oil", "benefit": "Deeply moisturizes & thickens strands", "icon_type": "oil"},
                    {"quantity": "2 tbsp", "name": "Coconut Oil", "benefit": "Protects hair from heat & damage", "icon_type": "oil"},
                    {"quantity": "1/2 cup", "name": "Warm Water", "benefit": "Base to steep fresh rosemary", "icon_type": "water"}
                ],
                "method_steps": [
                    {"number": 1, "description": "Steep rosemary leaves in warm water for 15 mins."},
                    {"number": 2, "description": "Strain and mix with castor oil in a jar."},
                    {"number": 3, "description": "Add coconut oil and stir until blended."},
                    {"number": 4, "description": "Gently massage the oil into your clean scalp."},
                    {"number": 5, "description": "Leave in for 30 minutes, then rinse fully."}
                ],
                "method_footer": "Apply twice a week before washing for silky strands.",
                "benefits": [
                    {"title": "Stimulates follicles", "icon_type": "wrinkle"},
                    {"title": "Deeply moisturizes", "icon_type": "tight"},
                    {"title": "Prevents hair breakage", "icon_type": "natural"},
                    {"title": "Leaves strands silky", "icon_type": "youthful"}
                ],
                "main_model_prompt": "close-up of a beautiful woman with gorgeous, shiny, voluminous silky hair (NO face mask!), showing off her healthy hair and roots, massaging a golden rosemary/castor oil blend into her scalp, smiling with eyes closed, soft lighting, fresh rosemary sprigs, professional haircare ad photography",
                "decor_tray_prompt": "flatlay cosmetics advertising, wooden tray with a glass dropper bottle of hair oil, fresh rosemary sprigs, castor seeds, premium hair product display, vibrant colors",
                "before_prompt": "macro photograph of dry, frizzy, split-ended female hair strands, damaged hair close-up",
                "after_prompt": "macro photograph of smooth, silky, high-shine healthy female hair strands, vibrant hair texture close-up",
                "caption": "Transform your locks with our DIY Rosemary Hair Elixir! 🌿✨ Stimulate growth, reduce split ends, and unlock that premium, silky hair shine at home. Save this post for your next self-care Sunday reset! ♡\n\n#haircare #hairgrowth #diyhairmask #healthyhair #selfcareroutine #organicbeauty"
            }
        else:
            # Standard Skincare recipe fallback
            return {
                "title": "ANTI-AGEING MASK",
                "subtitle": "NATURAL • EFFECTIVE • YOUTHFUL",
                "badge": "FOR WRINKLE-FREE, GLOWING SKIN",
                "ingredients": [
                    {"quantity": "2 tbsp", "name": "Chia Seeds", "benefit": "Rich in omega-3 & antioxidants", "icon_type": "seeds"},
                    {"quantity": "1/2 cup", "name": "Raw Milk", "benefit": "Deeply nourishes & softens skin", "icon_type": "milk"},
                    {"quantity": "1 tbsp", "name": "Rice Powder", "benefit": "Brightens & improves skin texture", "icon_type": "powder"},
                    {"quantity": "2 tbsp", "name": "Aloe Vera Gel", "benefit": "Soothes, hydrates & boosts collagen", "icon_type": "aloe"}
                ],
                "method_steps": [
                    {"number": 1, "description": "Soak chia seeds in raw milk overnight."},
                    {"number": 2, "description": "Next morning, blend them into a fine paste."},
                    {"number": 3, "description": "Add rice powder and mix well."},
                    {"number": 4, "description": "Apply evenly on the face from bottom to top."},
                    {"number": 5, "description": "After 30 minutes, let the mask dry. Gently massage."}
                ],
                "method_footer": "Then, wash your face with lukewarm water.",
                "benefits": [
                    {"title": "Reduces fine lines", "icon_type": "wrinkle"},
                    {"title": "Tightens & firms skin", "icon_type": "tight"},
                    {"title": "Natural anti-ageing", "icon_type": "natural"},
                    {"title": "Leaves skin soft & smooth", "icon_type": "youthful"}
                ],
                "main_model_prompt": "skincare commercial advertisement photograph, close-up of a beautiful young woman smiling with eyes closed, wearing a white cotton headband, with a gray speckled seed facial mask applied on her face, natural skin texture with fine visible pores, glowing hydrated skin, soft realistic hair details, surrounded by vibrant fresh green leaves, professional studio background, bright natural diffused lighting, crisp details, 8k resolution, shot on Hasselblad, luxury cosmetics campaign style",
                "decor_tray_prompt": "flatlay commercial cosmetics advertising photography, aesthetic wooden tray with a glass jar filled with gray speckled seed face mask, wooden spoon with raw chia seeds, fresh slices of succulent aloe vera, soft shadow play, clean organic spa background, premium organic skincare product display, vibrant colors",
                "before_prompt": "macro high-definition photograph of clean bare female facial skin, natural pores, soft focus, high-end skincare close-up",
                "after_prompt": "macro high-definition photograph of glowing dewy female facial skin, natural pores, hydrated skin, soft focus, commercial skincare close-up",
                "caption": "Unlock the secret to timeless, youthful skin with this all-natural, highly effective DIY Chia Seed Anti-Ageing Mask! ✨ Packed with rich omega-3s, nourishing raw milk, and soothing aloe vera, it's the ultimate reset your skin deserves today. Save this post for your next self-care ritual! ♡\n\n#antiageing #skincarerecipe #diyskincare #glowingskin #organicbeauty #selfcareritual"
            }
    else: # carousel
        return {
            "hook": f"Aesthetic {topic} Guide",
            "subtitle": f"Beautiful and simple {format_type.lower()} to transform your day. ♡",
            "quotes": [
                "Nourishing yourself is a form of self-respect.",
                "Small habits build beautiful results."
            ],
            "background_prompt": f"cozy vanity desk flatlay, open blank journal, cream roses in a vase, warm candle light, pink coffee mug, soft warm lighting, cinematic",
            "slides": [
                {
                    "title": "NURTURE YOUR SKIN",
                    "details": "Always hydrate deeply first thing in the morning.",
                    "icon": "sun"
                },
                {
                    "title": "PROTECT & RESTORE",
                    "details": "Keep a natural barrier against daily environmental factors.",
                    "icon": "heart"
                },
                {
                    "title": "SLEEP NECTAR",
                    "details": "Allow your body to recover fully with silk sheets.",
                    "icon": "leaf"
                }
            ],
            "caption": f"Transform your daily routine! Save this post for your next self-care Sunday!\n\n#{topic.lower()} #selfcarejournal #dailyhabits #aesthetichomes #mindfulglow"
        }


