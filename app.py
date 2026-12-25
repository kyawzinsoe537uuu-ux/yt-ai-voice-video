import os
import re
import time
import uuid
import asyncio
import shutil
import subprocess
from urllib.parse import urlparse, parse_qs
from flask import Flask, render_template, request, send_from_directory, jsonify
import yt_dlp
import edge_tts
from youtube_transcript_api import YouTubeTranscriptApi
from deep_translator import GoogleTranslator

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join(BASE_DIR, "work_files")
os.makedirs(WORK_DIR, exist_ok=True)

FFMPEG_BIN = shutil.which("ffmpeg") or "ffmpeg"

# ယောက်ျားလေး ၁၀ မျိုး + မိန်းကလေး ၁၀ မျိုး = စုစုပေါင်း အသံ ၂၀ မျိုး
VOICES_20 = [
    # Male Voices (1 - 10)
    {"id": "m1", "gender": "Male", "label": "Male 01 - Myanmar Thiha (Calm)", "voice": "my-MM-ThihaNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "m2", "gender": "Male", "label": "Male 02 - Myanmar Thiha (Deep)", "voice": "my-MM-ThihaNeural", "rate": "-8%", "pitch": "-15Hz"},
    {"id": "m3", "gender": "Male", "label": "Male 03 - Myanmar Thiha (Fast Story)", "voice": "my-MM-ThihaNeural", "rate": "+12%", "pitch": "+5Hz"},
    {"id": "m4", "gender": "Male", "label": "Male 04 - English Christopher (Clear)", "voice": "en-US-ChristopherNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "m5", "gender": "Male", "label": "Male 05 - English Guy (Narrator)", "voice": "en-US-GuyNeural", "rate": "-4%", "pitch": "-6Hz"},
    {"id": "m6", "gender": "Male", "label": "Male 06 - English Eric (Warm)", "voice": "en-US-EricNeural", "rate": "+0%", "pitch": "+2Hz"},
    {"id": "m7", "gender": "Male", "label": "Male 07 - English Ryan UK (Smooth)", "voice": "en-GB-RyanNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "m8", "gender": "Male", "label": "Male 08 - English Thomas UK (Deep)", "voice": "en-GB-ThomasNeural", "rate": "-6%", "pitch": "-10Hz"},
    {"id": "m9", "gender": "Male", "label": "Male 09 - English Liam CA (Energetic)", "voice": "en-CA-LiamNeural", "rate": "+8%", "pitch": "+6Hz"},
    {"id": "m10", "gender": "Male", "label": "Male 10 - English William AU (Natural)", "voice": "en-AU-WilliamNeural", "rate": "+0%", "pitch": "-3Hz"},

    # Female Voices (11 - 20)
    {"id": "f1", "gender": "Female", "label": "Female 01 - Myanmar Nilar (Soft)", "voice": "my-MM-NilarNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "f2", "gender": "Female", "label": "Female 02 - Myanmar Nilar (Sweet High)", "voice": "my-MM-NilarNeural", "rate": "+5%", "pitch": "+12Hz"},
    {"id": "f3", "gender": "Female", "label": "Female 03 - Myanmar Nilar (Slow Story)", "voice": "my-MM-NilarNeural", "rate": "-10%", "pitch": "-4Hz"},
    {"id": "f4", "gender": "Female", "label": "Female 04 - English Jenny (Friendly)", "voice": "en-US-JennyNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "f5", "gender": "Female", "label": "Female 05 - English Aria (Expressive)", "voice": "en-US-AriaNeural", "rate": "+4%", "pitch": "+5Hz"},
    {"id": "f6", "gender": "Female", "label": "Female 06 - English Michelle (Calm)", "voice": "en-US-MichelleNeural", "rate": "-3%", "pitch": "+0Hz"},
    {"id": "f7", "gender": "Female", "label": "Female 07 - English Ana (Young)", "voice": "en-US-AnaNeural", "rate": "+6%", "pitch": "+10Hz"},
    {"id": "f8", "gender": "Female", "label": "Female 08 - English Sonia UK (Clear)", "voice": "en-GB-SoniaNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "f9", "gender": "Female", "label": "Female 09 - English Maisie UK (Bright)", "voice": "en-GB-MaisieNeural", "rate": "+7%", "pitch": "+8Hz"},
    {"id": "f10", "gender": "Female", "label": "Female 10 - English Natasha AU (Smooth)", "voice": "en-AU-NatashaNeural", "rate": "+0%", "pitch": "+2Hz"},
]

VOICE_MAP = {v["id"]: v for v in VOICES_20}


def cleanup_old_files(max_age_sec: int = 900):
    now = time.time()
    for name in os.listdir(WORK_DIR):
        path = os.path.join(WORK_DIR, name)
        try:
            if os.path.isfile(path) and (now - os.path.getmtime(path)) > max_age_sec:
                os.remove(path)
        except Exception:
            pass


def extract_video_id(url: str):
    parsed = urlparse(url.strip())
    if parsed.hostname in ("youtu.be", "www.youtu.be"):
        return parsed.path.lstrip("/").split("/")[0]
    if parsed.hostname and "youtube.com" in parsed.hostname:
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        if "/shorts/" in parsed.path or "/embed/" in parsed.path:
            parts = [p for p in parsed.path.split("/") if p]
            return parts[-1] if parts else None
    match = re.search(r"(?:v=|/)([0-9A-Za-z_-]{11})", url)
    return match.group(1) if match else None


def get_transcript_text(video_id: str) -> str:
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        try:
            transcript = transcript_list.find_generated_transcript(["en", "my", "en-US", "en-GB"])
        except Exception:
            transcript = next(iter(transcript_list))
        items = transcript.fetch()
        text = " ".join(item.get("text", "").strip() for item in items if item.get("text"))
        return re.sub(r"\s+", " ", text).strip()
    except Exception as e:
        raise RuntimeError(f"Subtitle/Transcript ဆွဲယူ၍ မရပါ: {e}")


def split_text_chunks(text: str, max_len: int = 2800):
    sentences = re.split(r"(?<=[.!?။])\s+", text)
    chunks = []
    current = ""
    for sentence in sentences:
        if not sentence.strip():
            continue
        if len(current) + len(sentence) + 1 <= max_len:
            current = f"{current} {sentence}".strip()
        else:
            if current:
                chunks.append(current)
            while len(sentence) > max_len:
                chunks.append(sentence[:max_len])
                sentence = sentence[max_len:]
            current = sentence.strip()
    if current:
        chunks.append(current)
    return chunks


def translate_unlimited(text: str, target_lang: str) -> str:
    if not text or target_lang == "none":
        return text
    translator = GoogleTranslator(source="auto", target=target_lang)
    chunks = split_text_chunks(text, max_len=2800)
    translated_parts = []
    for chunk in chunks:
        translated = translator.translate(chunk)
        if translated:
            translated_parts.append(translated)
    return " ".join(translated_parts).strip()


def download_video(url: str, out_path: str):
    ydl_opts = {
        "format": "best[height<=480][ext=mp4]/best[ext=mp4]/best",
        "outtmpl": out_path,
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


async def generate_tts_unlimited_async(text: str, voice_cfg: dict, out_mp3: str):
    chunks = split_text_chunks(text, max_len=3000)
    temp_files = []
    try:
        for i, chunk in enumerate(chunks):
            part_path = f"{out_mp3}.part{i}.mp3"
            communicate = edge_tts.Communicate(
                text=chunk,
                voice=voice_cfg["voice"],
                rate=voice_cfg["rate"],
                pitch=voice_cfg["pitch"],
            )
            await communicate.save(part_path)
            temp_files.append(part_path)

        if len(temp_files) == 1:
            os.replace(temp_files[0], out_mp3)
        else:
            list_file = f"{out_mp3}.list.txt"
            with open(list_file, "w", encoding="utf-8") as f:
                for p in temp_files:
                    f.write(f"file '{p}'\n")
            cmd = [
                FFMPEG_BIN, "-y",
                "-f", "concat", "-safe", "0",
                "-i", list_file,
                "-c", "copy",
                out_mp3,
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if os.path.exists(list_file):
                os.remove(list_file)
            if proc.returncode != 0:
                raise RuntimeError(f"TTS အသံဖိုင်များ ဆက်၍မရပါ: {proc.stderr[-300:]}")
    finally:
        for p in temp_files:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass


def merge_video_and_audio(video_path: str, tts_mp3: str, final_mp4: str, keep_bg_volume: float = 0.05):
    cmd = [
        FFMPEG_BIN,
        "-y",
        "-i", video_path,
        "-i", tts_mp3,
        "-filter_complex",
        f"[0:a]volume={keep_bg_volume}[bg];[1:a]volume=1.35[ai];[bg][ai]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        final_mp4,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        fallback_cmd = [
            FFMPEG_BIN,
            "-y",
            "-i", video_path,
            "-i", tts_mp3,
            "-filter_complex",
            f"[0:a]volume={keep_bg_volume}[bg];[1:a]volume=1.35[ai];[bg][ai]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "26",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            final_mp4,
        ]
        proc2 = subprocess.run(fallback_cmd, capture_output=True, text=True)
        if proc2.returncode != 0:
            raise RuntimeError(f"FFmpeg ပေါင်းစပ်မှု မအောင်မြင်ပါ: {proc2.stderr[-300:]}")


@app.route("/")
def index():
    cleanup_old_files()
    return render_template("index.html", voices=VOICES_20)


@app.route("/process", methods=["POST"])
def process():
    cleanup_old_files()
    data = request.get_json(silent=True) or request.form
    yt_url = (data.get("url") or "").strip()
    voice_id = (data.get("voice_id") or "m1").strip()
    target_lang = (data.get("target_lang") or "my").strip()
    bg_vol = float(data.get("bg_vol") or 0.05)

    if not yt_url:
        return jsonify({"ok": False, "error": "YouTube Link ထည့်ပေးပါ။"}), 400

    video_id = extract_video_id(yt_url)
    if not video_id:
        return jsonify({"ok": False, "error": "မှန်ကန်သော YouTube Link မဟုတ်ပါ။"}), 400

    voice_cfg = VOICE_MAP.get(voice_id, VOICES_20[0])
    job_id = uuid.uuid4().hex[:10]
    raw_video = os.path.join(WORK_DIR, f"{job_id}_raw.mp4")
    tts_audio = os.path.join(WORK_DIR, f"{job_id}_tts.mp3")
    out_filename = f"{job_id}_ai_voiced.mp4"
    final_video = os.path.join(WORK_DIR, out_filename)

    try:
        raw_text = get_transcript_text(video_id)
        if not raw_text:
            return jsonify({"ok": False, "error": "ဒီ Video မှာ ဖတ်ပြစရာ Subtitle/စာသား မတွေ့ပါ။"}), 400

        final_script = translate_unlimited(raw_text, target_lang) or raw_text

        download_video(yt_url, raw_video)
        asyncio.run(generate_tts_unlimited_async(final_script, voice_cfg, tts_audio))
        merge_video_and_audio(raw_video, tts_audio, final_video, keep_bg_volume=bg_vol)

        if os.path.exists(raw_video):
            os.remove(raw_video)
        if os.path.exists(tts_audio):
            os.remove(tts_audio)

        return jsonify({
            "ok": True,
            "voice_used": voice_cfg["label"],
            "script_preview": final_script[:400] + ("..." if len(final_script) > 400 else ""),
            "download_url": f"/download/{out_filename}",
        })
    except Exception as e:
        for p in (raw_video, tts_audio, final_video):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/download/<filename>")
def download_file(filename):
    safe_name = os.path.basename(filename)
    return send_from_directory(WORK_DIR, safe_name, as_attachment=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
