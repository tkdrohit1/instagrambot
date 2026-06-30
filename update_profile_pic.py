import os
from dotenv import load_dotenv
from instagrapi import Client
from PIL import Image

# 1. Convert PNG to JPG for Instagram
png_path = r"C:\Users\Rohit\.gemini\antigravity\brain\38c712fe-1ecd-450a-a2c5-55bcbeecaaf3\aura_glow_gold_text_1778962775961.png"
jpg_path = r"C:\Users\Rohit\Desktop\instagrampost\profile_pic.jpg"

try:
    img = Image.open(png_path)
    img = img.convert("RGB")
    img.save(jpg_path, "JPEG")
    print(f"Successfully converted image to {jpg_path}")
except Exception as e:
    print(f"Error converting image: {e}")
    exit(1)

# 2. Upload to Instagram
load_dotenv()
username = os.getenv("INSTAGRAM_USERNAME")
password = os.getenv("INSTAGRAM_PASSWORD")

print(f"Logging into Instagram as {username}...")
cl = Client()
try:
    cl.login(username, password)
    print("Logged in successfully. Updating profile picture...")
    cl.account_change_picture(jpg_path)
    print("Profile picture updated successfully!")
except Exception as e:
    print(f"Error updating profile picture: {e}")
