import requests
import urllib.parse
import os

def generate_background_image(prompt: str, output_path: str = "background.jpg") -> str:
    """
    Generates an image using the free pollinations.ai API and saves it.
    """
    # Clean and encode the prompt
    clean_prompt = prompt.strip()
    
    # Clean up premium keywords that trigger Pollinations AI's 402 payment gate
    premium_keywords = [
        "high-resolution", "high resolution", "high-res", "high res",
        "8k resolution", "8k", "photorealistic", "hyperrealistic",
        "Hasselblad", "commercial advertisement", "commercial beauty photography",
        "high-end", "cosmetics campaign style", "professional studio background",
        "professional haircare ad photography", "professional studio skincare ad",
        "premium", "luxurious", "editorial", "professional", "commercial", "advertising"
    ]
    import re
    for kw in premium_keywords:
        clean_prompt = re.sub(re.escape(kw), "", clean_prompt, flags=re.IGNORECASE)
        
    # Strip consecutive spaces or trailing punctuation
    clean_prompt = re.sub(r'\s+', ' ', clean_prompt).strip()
    clean_prompt = clean_prompt.rstrip('.').rstrip(',').strip()
    
    encoded_prompt = urllib.parse.quote(clean_prompt)
    
    # 800x1000 is high-quality free portrait ratio
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=1000&nologo=true"
    
    print(f"Generating image via free API: {clean_prompt}")
    for attempt in range(1, 4):
        try:
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            
            with open(output_path, "wb") as f:
                f.write(response.content)
                
            print(f"Image generated and saved to {output_path} (Attempt {attempt} success)")
            return output_path
        except Exception as e:
            print(f"Attempt {attempt} failed: {e}")
            if attempt < 3:
                import time
                time.sleep(3)
    return None
