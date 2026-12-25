import os, wave, urllib.parse, subprocess, requests
import gradio as gr
from google import genai
from google.genai import types

def run_studio(mode, user_input):
    if not user_input.strip():
        return "Please enter a topic or YouTube link.", None, None, None
    os.makedirs("output", exist_ok=True)
    api_key = os.environ["GEMINI_API_KEY"].strip()
    client = genai.Client(api_key=api_key)

    if mode == "New Documentary / Short":
        script = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=f"Write a punchy 45-second documentary narration script on '{user_input}'. Output ONLY the spoken narration text."
        ).text.strip()

        meta = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=f"Generate 3 viral YouTube titles and a 2-sentence SEO description for: {user_input}"
        ).text.strip()

        tts_client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
        resp = tts_client.models.generate_content(
            model="gemini-3.8-flash-tts",
            contents=script,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Charon")))
            )
        )
        with wave.open("output/voiceover.wav", "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(24000)
            wf.writeframes(resp.candidates[0].content.parts[0].inline_data.data)

        img_prompt = urllib.parse.quote(f"cinematic documentary thumbnail about {user_input}, dramatic lighting, 4k")
        img_url = "https://" + f"image.pollinations.ai/prompt/{img_prompt}?width=1280&height=720&nologo=true"
        open("output/thumbnail.png", "wb").write(requests.get(img_url, timeout=60).content)

        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", "output/thumbnail.png", "-i", "output/voiceover.wav",
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-shortest", "-pix_fmt", "yuv420p", "output/final.mp4"
        ], check=True)

        return f"{meta}\n\n---\n**Script:**\n{script}", "output/thumbnail.png", "output/voiceover.wav", "output/final.mp4"

    else:
        subprocess.run(["yt-dlp", "-f", "best[ext=mp4]/mp4", "-o", "output/source.mp4", user_input.strip()], check=True)
        subprocess.run(["ffmpeg", "-y", "-ss", "0", "-i", "output/source.mp4", "-t", "45", "-vf", "crop=ih*9/16:ih,scale=1080:1920", "-c:v", "libx264", "-c:a", "aac", "output/short_1.mp4"], check=True)
        return "Extracted vertical Short (9:16)!", None, None, "output/short_1.mp4"

demo = gr.Interface(
    fn=run_studio,
    inputs=[
        gr.Radio(["New Documentary / Short", "Cut Long Video into Short"], value="New Documentary / Short", label="Mode"),
        gr.Textbox(label="What video do you want to make? (Enter topic or YouTube URL)", placeholder="e.g. How insulin was discovered")
    ],
    outputs=[
        gr.Textbox(label="Viral Titles, Description & Script", lines=8),
        gr.Image(label="Generated Thumbnail"),
        gr.Audio(label="AI Studio Voiceover"),
        gr.Video(label="Final Video (Tap Download Icon to Save)")
    ],
    title="🎬 Open YouTube Studio",
    description="Ask one question — generates your titles, script, AI Studio voiceover, thumbnail, and MP4 video on any device."
)

port = int(os.environ.get("PORT", 10000))
demo.launch(server_name="0.0.0.0", server_port=port)
