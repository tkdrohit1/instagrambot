import requests
import urllib.parse

prompt = "A minimalist, elegant sketch of a beautiful Korean woman, soft blush pink and cream background, luxury fashion style, high quality"
encoded_prompt = urllib.parse.quote(prompt)

url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1350&nologo=true"

print(f"Fetching from {url}")
response = requests.get(url)

if response.status_code == 200:
    with open("test_free_image.jpg", "wb") as f:
        f.write(response.content)
    print("Success! Image saved to test_free_image.jpg")
else:
    print(f"Failed: {response.status_code}")
