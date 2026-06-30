import os
import base64
from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright

def generate_carousel_images(structured_data: dict, output_dir: str = "output", mode: str = "carousel", bg_image_path: str = None, username: str = "theauraandglow"):
    """
    Generates a set of aesthetic images for the Instagram post based on structured data
    using an HTML/CSS template and Playwright for high-quality rendering.
    Supports Photographic Carousels, Watercolor Infographics, and legacy sketch slides.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    image_paths = []
    
    # Setup Jinja2 environment
    template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
    env = Environment(loader=FileSystemLoader(template_dir))
    
    slides = structured_data.get("slides", [])

    with sync_playwright() as p:
        # Launch browser headless
        browser = p.chromium.launch(headless=True)
        # Default viewport is vertical portrait (1080x1350)
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        
        if mode == "single":
            if bg_image_path and os.path.exists(bg_image_path):
                with open(bg_image_path, "rb") as f:
                    bg_image_base64 = base64.b64encode(f.read()).decode('utf-8')
            else:
                bg_image_base64 = ""
                
            template = env.get_template("sketch_slide.html")
            html_content = template.render(
                slide=slides[0] if slides else {"text": ""},
                bg_image_base64=bg_image_base64,
                username=username
            )
            page.set_content(html_content)
            page.evaluate("document.fonts.ready")
            
            file_path = os.path.join(output_dir, "slide_1.jpg")
            page.screenshot(path=file_path, type="jpeg", quality=95)
            image_paths.append(file_path)
            
        elif mode == "bridal_infographic":
            if bg_image_path and os.path.exists(bg_image_path):
                with open(bg_image_path, "rb") as f:
                    bg_image_base64 = base64.b64encode(f.read()).decode('utf-8')
            else:
                bg_image_base64 = ""
                
            inset_image_path = structured_data.get("inset_image_path")
            if inset_image_path and os.path.exists(inset_image_path):
                with open(inset_image_path, "rb") as f:
                    inset_image_base64 = base64.b64encode(f.read()).decode('utf-8')
            else:
                inset_image_base64 = ""
                
            template = env.get_template("bridal_diaries_infographic.html")
            page.set_viewport_size({"width": 1080, "height": 1500})
            
            print("Rendering Bridal Diaries Infographic...")
            html_content = template.render(
                title=structured_data.get("title", ""),
                subtitle=structured_data.get("subtitle", ""),
                badge=structured_data.get("badge", ""),
                layout_type=structured_data.get("layout_type", "checklist"),
                checklist_sections=structured_data.get("checklist_sections", []),
                ingredients=structured_data.get("ingredients", []),
                method_steps=structured_data.get("method_steps", []),
                bg_image_base64=bg_image_base64,
                inset_image_base64=inset_image_base64,
                username=username
            )
            page.set_content(html_content)
            page.evaluate("document.fonts.ready")
            
            file_path = os.path.join(output_dir, "recipe_post.jpg")
            page.screenshot(path=file_path, type="jpeg", quality=95)
            image_paths.append(file_path)
            
        elif mode == "infographic":
            print("Preparing unified photorealistic recipe infographic assets...")
            from free_image_gen import generate_background_image
            import requests
            
            def download_url_to_base64(url):
                try:
                    r = requests.get(url, timeout=20)
                    if r.status_code == 200:
                        return base64.b64encode(r.content).decode('utf-8')
                except Exception as e:
                    print(f"Failed to fetch Unsplash fallback: {e}")
                return ""
                
            # Setup Unsplash topic-based premium fallbacks
            topic_lower = structured_data.get("title", "Skincare").lower()
            is_hair = "hair" in topic_lower or "locks" in topic_lower or "scalp" in topic_lower or "hairstyle" in topic_lower
            is_nails = "nail" in topic_lower or "hands" in topic_lower or "manicure" in topic_lower
            
            if is_hair:
                fallback_main = "https://images.unsplash.com/photo-1562322140-8baeececf3df?q=80&w=600&auto=format&fit=crop"
                fallback_decor = "https://images.unsplash.com/photo-1527799820374-dcf8d9d4a3de?q=80&w=600&auto=format&fit=crop"
                fallback_before = "https://images.unsplash.com/photo-1595853035070-59a39fe84de3?q=80&w=300&auto=format&fit=crop"
                fallback_after = "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?q=80&w=300&auto=format&fit=crop"
            elif is_nails:
                fallback_main = "https://images.unsplash.com/photo-1604654894610-df63bc536371?q=80&w=600&auto=format&fit=crop"
                fallback_decor = "https://images.unsplash.com/photo-1607606322813-f61b0c030d97?q=80&w=600&auto=format&fit=crop"
                fallback_before = "https://images.unsplash.com/photo-1519014816548-bf5fe059798b?q=80&w=300&auto=format&fit=crop"
                fallback_after = "https://images.unsplash.com/photo-1604654894610-df63bc536371?q=80&w=300&auto=format&fit=crop"
            else:
                fallback_main = "https://images.unsplash.com/photo-1556228720-195a672e8a03?q=80&w=600&auto=format&fit=crop"
                fallback_decor = "https://images.unsplash.com/photo-1608248597279-f99d160bfcbc?q=80&w=600&auto=format&fit=crop"
                fallback_before = "https://images.unsplash.com/photo-1512290923902-8a9f81dc236c?q=80&w=300&auto=format&fit=crop"
                fallback_after = "https://images.unsplash.com/photo-1616683693504-3ea7e9ad6fec?q=80&w=300&auto=format&fit=crop"
            
            # 1. Download & base64 encode the main model photo
            model_prompt = structured_data.get("main_model_prompt")
            if not model_prompt or model_prompt.strip() == "":
                model_prompt = "skincare commercial advertisement photograph, close-up of a beautiful young woman smiling with eyes closed, white cotton headband, with a gray speckled seed facial mask applied on her face, natural skin texture, glowing hydrated skin, surrounded by vibrant fresh green leaves, professional studio background, bright natural diffused lighting, crisp details"
            
            print(f"Downloading main model photo...")
            main_path = generate_background_image(model_prompt, os.path.join(output_dir, "temp_model.jpg"))
            if main_path and os.path.exists(main_path):
                with open(main_path, "rb") as f:
                    main_illustration = base64.b64encode(f.read()).decode('utf-8')
            else:
                print("Falling back to premium Unsplash model photo CDN...")
                main_illustration = download_url_to_base64(fallback_main)
                
            # 2. Download & base64 encode the product tray decor photo
            decor_prompt = structured_data.get("decor_tray_prompt")
            if not decor_prompt or decor_prompt.strip() == "":
                decor_prompt = "flatlay commercial cosmetics advertising photography, aesthetic wooden tray with a glass jar filled with gray speckled seed face mask, wooden spoon with raw chia seeds, fresh slices of succulent aloe vera, soft shadow play, clean organic spa background"
                
            print(f"Downloading product tray decor photo...")
            decor_path = generate_background_image(decor_prompt, os.path.join(output_dir, "temp_decor.jpg"))
            if decor_path and os.path.exists(decor_path):
                with open(decor_path, "rb") as f:
                    decor_illustration = base64.b64encode(f.read()).decode('utf-8')
            else:
                print("Falling back to premium Unsplash tray decor photo CDN...")
                decor_illustration = download_url_to_base64(fallback_decor)
                
            # 3. Download & base64 encode the "Before" skin/hair/nail texture
            before_prompt = structured_data.get("before_prompt")
            if not before_prompt or before_prompt.strip() == "":
                before_prompt = "macro high-definition photograph of clean bare female facial skin, natural pores, soft focus, high-end skincare close-up"
            print(f"Downloading 'Before' visual matching topic...")
            before_path = generate_background_image(before_prompt, os.path.join(output_dir, "temp_before.jpg"))
            if before_path and os.path.exists(before_path):
                with open(before_path, "rb") as f:
                    before_image = base64.b64encode(f.read()).decode('utf-8')
            else:
                print("Falling back to premium Unsplash 'Before' skin close-up CDN...")
                before_image = download_url_to_base64(fallback_before)
                
            # 4. Download & base64 encode the "After" skin/hair/nail texture
            after_prompt = structured_data.get("after_prompt")
            if not after_prompt or after_prompt.strip() == "":
                after_prompt = "macro high-definition photograph of glowing dewy female facial skin, natural pores, hydrated skin, soft focus, commercial skincare close-up"
            print(f"Downloading 'After' visual matching topic...")
            after_path = generate_background_image(after_prompt, os.path.join(output_dir, "temp_after.jpg"))
            if after_path and os.path.exists(after_path):
                with open(after_path, "rb") as f:
                    after_image = base64.b64encode(f.read()).decode('utf-8')
            else:
                print("Falling back to premium Unsplash 'After' skin close-up CDN...")
                after_image = download_url_to_base64(fallback_after)

                
            template = env.get_template("recipe_infographic_slide.html")
            
            # Recipe Infographics use the classic portrait aspect ratio (1080x1500)
            page.set_viewport_size({"width": 1080, "height": 1500})
            
            print("Rendering single tall vertical Unified Recipe Infographic...")
            html_content = template.render(
                title=structured_data.get("title", "ANTI-AGEING MASK"),
                subtitle=structured_data.get("subtitle", "NATURAL • EFFECTIVE • YOUTHFUL"),
                badge=structured_data.get("badge", "FOR WRINKLE-FREE, GLOWING SKIN"),
                ingredients=structured_data.get("ingredients", []),
                method_steps=structured_data.get("method_steps", []),
                method_footer=structured_data.get("method_footer", "Then, wash your face with lukewarm water."),
                benefits=structured_data.get("benefits", []),
                main_illustration=main_illustration,
                decor_illustration=decor_illustration,
                before_image=before_image,
                after_image=after_image,
                username=username
            )
            page.set_content(html_content)
            page.evaluate("document.fonts.ready")
            
            file_path = os.path.join(output_dir, "recipe_post.jpg")
            page.screenshot(path=file_path, type="jpeg", quality=95)
            image_paths.append(file_path)
            
            # Clean up temporary downloaded JPGs to keep workspace pristine
            for temp_file in ["temp_model.jpg", "temp_decor.jpg", "temp_before.jpg", "temp_after.jpg"]:
                p = os.path.join(output_dir, temp_file)
                if os.path.exists(p):
                    try:
                        os.remove(p)
                    except:
                        pass

            
        else: # carousel
            if bg_image_path and os.path.exists(bg_image_path):
                with open(bg_image_path, "rb") as f:
                    bg_image_base64 = base64.b64encode(f.read()).decode('utf-8')
            else:
                bg_image_base64 = ""
                
            template = env.get_template("instagram_slide.html")
            
            # Hybrid carousel renders 5 slides: 1 Cover + 3 Step cards + 1 CTA card
            total_slides = 5
            
            # 1. Render Slide 1: Cover Slide
            print("Rendering Slide 1: Cover...")
            html_content = template.render(
                is_cover=True,
                is_cta=False,
                current_index=0,
                total_slides=total_slides,
                structured_data=structured_data,
                bg_image_base64=bg_image_base64,
                username=username
            )
            page.set_content(html_content)
            page.evaluate("document.fonts.ready")
            
            file_path = os.path.join(output_dir, "slide_1.jpg")
            page.screenshot(path=file_path, type="jpeg", quality=95)
            image_paths.append(file_path)
            
            # 2. Render Slides 2-4: Steps
            for idx, step_slide in enumerate(slides):
                slide_num = idx + 2
                print(f"Rendering Slide {slide_num}: Step {idx + 1}...")
                html_content = template.render(
                    is_cover=False,
                    is_cta=False,
                    step_index=idx,
                    current_index=idx + 1,
                    total_slides=total_slides,
                    active_step=step_slide,
                    structured_data=structured_data,
                    bg_image_base64=bg_image_base64,
                    username=username
                )
                page.set_content(html_content)
                page.evaluate("document.fonts.ready")
                
                file_path = os.path.join(output_dir, f"slide_{slide_num}.jpg")
                page.screenshot(path=file_path, type="jpeg", quality=95)
                image_paths.append(file_path)
                
            # 3. Render Slide 5: Call-To-Action (CTA) Slide
            print("Rendering Slide 5: CTA...")
            html_content = template.render(
                is_cover=False,
                is_cta=True,
                current_index=4,
                total_slides=total_slides,
                structured_data=structured_data,
                bg_image_base64=bg_image_base64,
                username=username
            )
            page.set_content(html_content)
            page.evaluate("document.fonts.ready")
            
            file_path = os.path.join(output_dir, "slide_5.jpg")
            page.screenshot(path=file_path, type="jpeg", quality=95)
            image_paths.append(file_path)
            
        browser.close()
        
    return image_paths
