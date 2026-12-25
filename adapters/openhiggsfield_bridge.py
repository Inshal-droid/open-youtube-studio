import os, sys
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

prompt = sys.argv[1]
out_img = sys.argv[2] if len(sys.argv) > 2 else "output/thumbnail.png"

result = client.models.generate_images(
    model="imagen-3.0-generate-002",
    prompt=prompt,
    config={"number_of_images": 1, "aspect_ratio": "16:9"}
)

for img in result.generated_images:
    img.image.save(out_img)
    print(f"[OK] Visual saved to {out_img} (OpenHiggsfield / Gemini Studio)")
