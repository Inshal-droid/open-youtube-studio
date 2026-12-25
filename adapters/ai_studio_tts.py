import os, sys, wave
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options={"api_version": "v1beta"})

text = open(sys.argv[1], "r", encoding="utf-8").read()
out_wav = sys.argv[2] if len(sys.argv) > 2 else "output/voiceover.wav"

resp = client.models.generate_content(
    model="gemini-3.8-flash-tts",
    contents=text,
    config=types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Charon")
            )
        )
    )
)

with wave.open(out_wav, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(24000)
    wf.writeframes(resp.candidates[0].content.parts[0].inline_data.data)

print(f"[OK] Voiceover saved to {out_wav}")
