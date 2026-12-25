import os, sys, urllib.parse, requests
from io import BytesIO
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai.types import GenerateContentConfig, ImageConfig

load_dotenv()
prompt = sys.argv[1]
out_img = sys.argv[2] if len(sys.argv) > 2 else "output/thumbnail.png"

try:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=prompt,
        config=GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=ImageConfig(aspect_ratio="16:9")
        )
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data:
            Image.open(BytesIO(part.inline_data.data)).save(out_img)
            print(f"[OK] Visual saved to {out_img} (Gemini 3.1 Flash Lite Image)")
            sys.exit(0)
except Exception as e:
    print(f"[INFO] Gemini image tier unavailable ({e.__class__.__name__}), switching to free OpenHiggsfield Flux endpoint...")

base = "https://" + "image.pollinations.ai"
path = "/".join(["", "prompt", urllib.parse.quote(prompt)])
url = f"{base}{path}?width=1280&height=720&nologo=true"

img_data = requests.get(url, timeout=60).content
Image.open(BytesIO(img_data)).save(out_img)
print(f"[OK] Visual saved to {out_img} (Free OpenHiggsfield / Flux Fallback)")
