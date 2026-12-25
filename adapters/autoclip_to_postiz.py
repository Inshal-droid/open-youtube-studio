import os, sys, json, subprocess
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
url = sys.argv[1]

os.makedirs("output/shorts", exist_ok=True)
subprocess.run(["yt-dlp", "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4", "-o", "output/source.mp4", url], check=True)
subprocess.run(["whisper", "output/source.mp4", "--model", "base", "--output_format", "json", "--output_dir", "output"], check=True)

transcript = json.load(open("output/source.json", encoding="utf-8"))["segments"]
compact = [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in transcript]

prompt = f"""Pick the 3 highest-retention viral moments (30-55 seconds each) from this transcript.
Return ONLY valid JSON list: [{{"title": "...", "start": 12.0, "end": 55.0}}].
Transcript: {json.dumps(compact[:250])}"""

resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
clips = json.loads(resp.text.strip().removeprefix("```json").removesuffix("```"))

for i, c in enumerate(clips[:3], 1):
    out_file = f"output/shorts/short_{i}.mp4"
    duration = c["end"] - c["start"]
    subprocess.run([
        "ffmpeg", "-y", "-ss", str(c["start"]), "-i", "output/source.mp4",
        "-t", str(duration), "-vf", "crop=ih*9/16:ih,scale=1080:1920",
        "-c:v", "libx264", "-c:a", "aac", out_file
    ], check=True)
    print(f"[OK] Rendered {out_file}: {c['title']}")
