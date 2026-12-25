import os, subprocess, streamlit as st
from google import genai

st.set_page_config(page_title="AI YouTube Studio", page_icon="🎬", layout="centered")
st.title("🎬 AI YouTube Studio")

mode = st.radio("What do you want to make?", ["New Documentary / Short", "Cut Long Video into 3 Shorts"], horizontal=True)
user_input = st.text_input("Enter your topic (or paste a YouTube URL):")

if st.button("🚀 Create Everything", type="primary", use_container_width=True) and user_input:
    os.makedirs("output", exist_ok=True)
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"].strip())

    if mode == "New Documentary / Short":
        with st.status("Working on your video...", expanded=True) as status:
            st.write("1/4 Writing viral title, description & narration script...")
            res = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=f"Write a punchy 45-second documentary narration script on '{user_input}'. Output ONLY the spoken narration text."
            )
            script_text = res.text.strip()
            open("output/script.txt", "w", encoding="utf-8").write(script_text)

            meta = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=f"Generate 3 viral YouTube titles, a 2-sentence SEO description, and an image prompt for: {user_input}"
            ).text

            st.write("2/4 Generating AI Studio voiceover...")
            subprocess.run(["python", "adapters/ai_studio_tts.py", "output/script.txt", "output/voiceover.wav"], check=True)

            st.write("3/4 Generating OpenHiggsfield thumbnail...")
            subprocess.run(["python", "adapters/openhiggsfield_bridge.py", f"cinematic documentary thumbnail about {user_input}, dramatic lighting, 4k", "output/thumbnail.png"], check=True)

            st.write("4/4 Rendering video...")
            subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", "output/thumbnail.png", "-i", "output/voiceover.wav", "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-shortest", "-pix_fmt", "yuv420p", "output/final_video.mp4"], check=True)
            status.update(label="Done!", state="complete")

        st.subheader("Titles & Description")
        st.markdown(meta)
        st.image("output/thumbnail.png", caption="Thumbnail")
        st.audio("output/voiceover.wav")
        st.video("output/final_video.mp4")
        with open("output/final_video.mp4", "rb") as f:
            st.download_button("⬇️ Download Final Video (MP4)", f, file_name="youtube_video.mp4", use_container_width=True)

    else:
        with st.status("Downloading & cutting 3 viral Shorts...", expanded=True) as status:
            subprocess.run(["python", "adapters/autoclip_to_postiz.py", user_input], check=True)
            status.update(label="3 Shorts Ready!", state="complete")
        for i in range(1, 4):
            path = f"output/shorts/short_{i}.mp4"
            if os.path.exists(path):
                st.video(path)
                with open(path, "rb") as f:
                    st.download_button(f"⬇️ Download Short #{i}", f, file_name=f"short_{i}.mp4")
