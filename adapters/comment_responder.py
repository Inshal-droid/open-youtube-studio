import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def draft_reply(comment_text):
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Write a friendly, engaging 1-sentence YouTube creator reply to this comment. If it asks about business/sponsorships, tag [SPONSOR]: '{comment_text}'"
    )
    return res.text.strip()

if __name__ == "__main__":
    print("[OK] Comment responder & Chatwoot bridge ready.")
