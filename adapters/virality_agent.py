import os, sys, json, requests
from urllib.parse import urlunparse
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"].strip())
yt_key = os.environ["YOUTUBE_API_KEY"].strip()
niche = sys.argv[1]

search_endpoint = urlunparse(("https", "www.googleapis.com", "/youtube/v3/search", "", "", ""))
s_params = {"part": "snippet", "q": f"{niche} documentary", "type": "video", "order": "viewCount", "maxResults": 8, "key": yt_key}
items = requests.get(search_endpoint, params=s_params, timeout=30).json().get("items", [])

video_ids = ",".join(i["id"]["videoId"] for i in items if "videoId" in i.get("id", {}))
videos_endpoint = urlunparse(("https", "www.googleapis.com", "/youtube/v3/videos", "", "", ""))
v_data = requests.get(videos_endpoint, params={"part": "snippet,statistics", "id": video_ids, "key": yt_key}, timeout=30).json().get("items", [])

videos = [{"title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"], "views": int(v["statistics"].get("viewCount", 0)), "url": urlunparse(("https", "www.youtube.com", "/watch", "", f"v={v['id']}", ""))} for v in v_data]

analysis = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=f"Analyze these top viral videos in '{niche}': {json.dumps(videos)}. Identify hook patterns, title structures, and give 3 original viral video concepts with titles, 15-second hooks, and thumbnail ideas."
)
open("output/viral_blueprint.md", "w", encoding="utf-8").write(analysis.text)
print(f"[OK] Analyzed {len(videos)} viral videos -> saved to output/viral_blueprint.md")
