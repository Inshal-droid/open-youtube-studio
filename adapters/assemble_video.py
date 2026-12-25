import sys, subprocess

video_in = sys.argv[1]
audio_in = sys.argv[2]
video_out = sys.argv[3] if len(sys.argv) > 3 else "output/final_video.mp4"

subprocess.run([
    "ffmpeg", "-y",
    "-i", video_in,
    "-i", audio_in,
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    video_out
], check=True)

print(f"[OK] Final merged video saved to {video_out}")
