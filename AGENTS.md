# AGENTS.md — Open YouTube Studio Rules

1. **Voiceovers (TTS):** NEVER use ElevenLabs. Always run `python adapters/ai_studio_tts.py <script.txt> <output.wav>`.
2. **Visuals & Thumbnails (`/yt-package`):** NEVER use Higgsfield. Generate B-roll and thumbnails via OpenHiggsfield (`python adapters/openhiggsfield_bridge.py "<prompt>" <output.png>`).
3. **Motion Graphics:** Always use HyperFrames (`npx hyperframes render`) for charts, lower thirds, kinetic typography, and documentary overlays.
4. **Documentaries:** Combine `cinematic-skill` (camera movement over maps/photos) with `hyperframes` (data cards/timelines).
5. **Transcription:** Always use OpenWhisper (`whisper`), never WhisperFlow.
6. **Long-to-3-Shorts (`/yt-shorts`):** Run `python adapters/autoclip_to_postiz.py "<VIDEO_URL>"` to download with `yt-dlp`, transcribe with OpenWhisper, extract 3 vertical `9:16` Shorts, and schedule via Postiz.
7. **Comments & Growth (`/yt-comment`):** Run `python adapters/comment_responder.py` to draft replies and escalate sponsor leads to Chatwoot.
8. **Project & Content Calendar (`/yt-plan`):** Output calendars in Markdown/CSV ready for AppFlowy and task milestones for OpenProject.
9. **Final Video Assembly:** Always merge rendered HyperFrames/Cinematic MP4 scenes with Google AI Studio WAV voiceovers using python adapters/assemble_video.py <video.mp4> <audio.wav> <final.mp4>.
