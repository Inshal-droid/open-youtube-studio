import os, sys, json, subprocess
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
niche = sys.argv[1]

cmd = ["yt-dlp", f"ytsearch5:{niche} documentary", "--dump-json", "--skip-download"]
raw = subprocess.check_output(cmd, text=True).strip().splitlines()
videos = [{"title": json.loads(line)["title"], "views": json.loads(line).get("view_count"), "url": json.loads(line)["webpage_url"]} for line in raw]

analysis = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=f"Analyze these top videos in '{niche}': {json.dumps(videos)}. Identify hook patterns, pacing, and give 3 original viral video concepts with titles and thumbnail ideas."
)
open("output/viral_blueprint.md", "w", encoding="utf-8").write(analysis.text)
print("[OK] Saved niche virality report to output/viral_blueprint.md")
