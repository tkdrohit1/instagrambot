import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

try:
    print("Attempting to generate image using Imagen 3...")
    # Try the standard imagen model
    result = genai.generate_images(
        prompt="A beautiful Korean woman style sketch, elegant, minimalist",
        number_of_images=1,
        model="models/imagen-3.0-generate-001",
        aspect_ratio="3:4"
    )
    for img in result.images:
        print("Generated with imagen-3.0-generate-001")
        img.image.save("test_imagen.png")
except Exception as e:
    print(f"Imagen error: {e}")

try:
    print("Attempting to generate image using banana bot...")
    model = genai.GenerativeModel('nano-banana-pro-preview')
    # wait, banana bot might be a text model, let's see what it does
    response = model.generate_content("Hello, who are you?")
    print("Banana bot says:", response.text)
except Exception as e:
    print(f"Banana error: {e}")
