import os
import re
import json
import time
import uuid
import asyncio
import shutil
import subprocess
import urllib.request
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
    {"id": "m1", "gender": "Male", "label": "Male 01 - Thiha (သီဟ - ငြိမ်)", "sample_my": "မင်္ဂလာပါ၊ ကျွန်တော်က သီဟပါ။ ဒီအသံက ငြိမ်ငြိမ်သက်သက် ဖတ်ပြဖို့ အသင့်တော်ဆုံးပါ။", "sample_en": "Hello, I am Thiha. This is a calm male voice sample for your video.", "voice": "my-MM-ThihaNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "m2", "gender": "Male", "label": "Male 02 - Thiha (သီဟ - အသံနက်)", "sample_my": "မင်္ဂလာပါ၊ သီဟ အသံနက်ပုံစံကို စမ်းသပ်နားထောင်နေတာပါ။", "sample_en": "Hello, testing the deep male voice option.", "voice": "my-MM-ThihaNeural", "rate": "-8%", "pitch": "-15Hz"},
    {"id": "m3", "gender": "Male", "label": "Male 03 - Thiha (သီဟ - မြန်/ဇာတ်လမ်း)", "sample_my": "မင်္ဂလာပါ၊ သီဟ အသံသွက်သွက် ပုံစံကို နားထောင်ကြည့်ပါ။", "sample_en": "Hello, testing the fast storytelling male voice.", "voice": "my-MM-ThihaNeural", "rate": "+12%", "pitch": "+5Hz"},
    {"id": "m4", "gender": "Male", "label": "Male 04 - Christopher (Clear EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Christopher အင်္ဂလိပ် ယောက်ျားလေးအသံ နမူနာပါ။", "sample_en": "Hi there, I am Christopher. Here is a clear voice sample.", "voice": "en-US-ChristopherNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "m5", "gender": "Male", "label": "Male 05 - Guy (Narrator EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Guy အင်္ဂလိပ် Narrator အသံ နမူနာပါ။", "sample_en": "Hello, I am Guy. This voice works well for video narrations.", "voice": "en-US-GuyNeural", "rate": "-4%", "pitch": "-6Hz"},
    {"id": "m6", "gender": "Male", "label": "Male 06 - Eric (Warm EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Eric အင်္ဂလိပ် ယောက်ျားလေးအသံ နမူနာပါ။", "sample_en": "Hello, I am Eric. Here is a warm male voice preview.", "voice": "en-US-EricNeural", "rate": "+0%", "pitch": "+2Hz"},
    {"id": "m7", "gender": "Male", "label": "Male 07 - Ryan UK (Smooth)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Ryan UK ယောက်ျားလေးအသံ နမူနာပါ။", "sample_en": "Hello, I am Ryan from the UK. Smooth voice sample ready.", "voice": "en-GB-RyanNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "m8", "gender": "Male", "label": "Male 08 - Thomas UK (Deep)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Thomas UK အသံနက် နမူနာပါ။", "sample_en": "Hello, I am Thomas. Deep UK narrator voice sample.", "voice": "en-GB-ThomasNeural", "rate": "-6%", "pitch": "-10Hz"},
    {"id": "m9", "gender": "Male", "label": "Male 09 - Liam CA (Energetic)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Liam CA တက်ကြွတဲ့အသံ နမူနာပါ။", "sample_en": "Hey there, I am Liam. Energetic voice sample for shorts.", "voice": "en-CA-LiamNeural", "rate": "+8%", "pitch": "+6Hz"},
    {"id": "m10", "gender": "Male", "label": "Male 10 - William AU (Natural)", "sample_my": "မင်္ဂလာပါ၊ ဒါက William AU သဘာဝကျတဲ့အသံ နမူနာပါ။", "sample_en": "G'day, I am William. Natural Australian male voice sample.", "voice": "en-AU-WilliamNeural", "rate": "+0%", "pitch": "-3Hz"},

    # Female Voices (11 - 20)
    {"id": "f1", "gender": "Female", "label": "Female 01 - Nilar (နီလာ - ညင်သာ)", "sample_my": "မင်္ဂလာပါ၊ ကျွန်မက နီလာပါ။ ဒီအသံက ညင်ညင်သာသာ ဖတ်ပြဖို့ အသင့်တော်ဆုံးပါ။", "sample_en": "Hello, I am Nilar. This is a soft female voice sample.", "voice": "my-MM-NilarNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "f2", "gender": "Female", "label": "Female 02 - Nilar (နီလာ - ကြည်လင်)", "sample_my": "မင်္ဂလာပါ၊ နီလာ အသံကြည်ကြည်လင်လင်လေးကို နားထောင်ကြည့်ပါ။", "sample_en": "Hello, testing a brighter female voice sample.", "voice": "my-MM-NilarNeural", "rate": "+5%", "pitch": "+12Hz"},
    {"id": "f3", "gender": "Female", "label": "Female 03 - Nilar (နီလာ - နှေး/ဇာတ်လမ်း)", "sample_my": "မင်္ဂလာပါ၊ နီလာ အသံအေးအေးလေးကို နားထောင်ကြည့်ပါ။", "sample_en": "Hello, testing a slower storytelling female voice.", "voice": "my-MM-NilarNeural", "rate": "-10%", "pitch": "-4Hz"},
    {"id": "f4", "gender": "Female", "label": "Female 04 - Jenny (Friendly EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Jenny အင်္ဂလိပ် မိန်းကလေးအသံ နမူနာပါ။", "sample_en": "Hi, I am Jenny. Here is a friendly female voice sample.", "voice": "en-US-JennyNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "f5", "gender": "Female", "label": "Female 05 - Aria (Expressive EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Aria အင်္ဂလိပ် မိန်းကလေးအသံ နမူနာပါ။", "sample_en": "Hello, I am Aria. Expressive voice sample ready.", "voice": "en-US-AriaNeural", "rate": "+4%", "pitch": "+5Hz"},
    {"id": "f6", "gender": "Female", "label": "Female 06 - Michelle (Calm EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Michelle အင်္ဂလိပ် အသံငြိမ် နမူနာပါ။", "sample_en": "Hello, I am Michelle. Calm female voice sample.", "voice": "en-US-MichelleNeural", "rate": "-3%", "pitch": "+0Hz"},
    {"id": "f7", "gender": "Female", "label": "Female 07 - Ana (Young EN)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Ana အင်္ဂလိပ် အသံငယ် နမူနာပါ။", "sample_en": "Hi there, I am Ana. Young voice sample for videos.", "voice": "en-US-AnaNeural", "rate": "+6%", "pitch": "+10Hz"},
    {"id": "f8", "gender": "Female", "label": "Female 08 - Sonia UK (Clear)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Sonia UK မိန်းကလေးအသံ နမူနာပါ။", "sample_en": "Hello, I am Sonia from the UK. Clear voice sample.", "voice": "en-GB-SoniaNeural", "rate": "+0%", "pitch": "+0Hz"},
    {"id": "f9", "gender": "Female", "label": "Female 09 - Maisie UK (Bright)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Maisie UK အသံကြည် နမူနာပါ။", "sample_en": "Hello, I am Maisie. Bright UK female voice sample.", "voice": "en-GB-MaisieNeural", "rate": "+7%", "pitch": "+8Hz"},
    {"id": "f10", "gender": "Female", "label": "Female 10 - Natasha AU (Smooth)", "sample_my": "မင်္ဂလာပါ၊ ဒါက Natasha AU မိန်းကလေးအသံ နမူနာပါ။", "sample_en": "Hello, I am Natasha. Smooth Australian voice sample.", "voice": "en-AU-NatashaNeural", "rate": "+0%", "pitch": "+2Hz"},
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
    if not url:
        return None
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
        if hasattr(YouTubeTranscriptApi, "list"):
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
            try:
                transcript = transcript_list.find_generated_transcript(["en", "my", "en-US", "en-GB"])
            except Exception:
                transcript = next(iter(transcript_list))
            items = transcript.fetch()
            text = " ".join(
                (item.text if hasattr(item, "text") else item.get("text", "")).strip()
                for item in items
                if (item.text if hasattr(item, "text") else item.get("text"))
            )
            cleaned = re.sub(r"\s+", " ", text).strip()
            if cleaned:
                return cleaned
        else:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            try:
                transcript = transcript_list.find_generated_transcript(["en", "my", "en-US", "en-GB"])
            except Exception:
                transcript = next(iter(transcript_list))
            items = transcript.fetch()
            text = " ".join(item.get("text", "").strip() for item in items if item.get("text"))
            cleaned = re.sub(r"\s+", " ", text).strip()
            if cleaned:
                return cleaned
    except Exception:
        pass

    try:
        url = f"https://www.youtube.com/watch?v={video_id}"
        ydl_opts = {
            "skip_download": True,
            "writesubtitles": True,
            "writeautomaticsub": True,
            "subtitleslangs": ["en.*", "my.*", "en", "my"],
            "quiet": True,
            "no_warnings": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            subs = info.get("subtitles") or {}
            auto_subs = info.get("automatic_captions") or {}
            all_subs = {**auto_subs, **subs}

            for lang_key in ["my", "en", "en-US", "en-GB"]:
                if lang_key in all_subs and all_subs[lang_key]:
                    fmt = next((f for f in all_subs[lang_key] if f.get("ext") == "json3"), all_subs[lang_key][0])
                    if fmt.get("url"):
                        req = urllib.request.Request(fmt["url"], headers={"User-Agent": "Mozilla/5.0"})
                        raw_sub = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
                        if fmt.get("ext") == "json3":
                            data = json.loads(raw_sub)
                            words = []
                            for ev in data.get("events", []):
                                for seg in ev.get("segs", []):
                                    w = (seg.get("utf8") or "").strip()
                                    if w and w != "\n":
                                        words.append(w)
                            joined = re.sub(r"\s+", " ", " ".join(words)).strip()
                            if joined:
                                return joined
                        else:
                            lines = [
                                re.sub(r"<[^>]+>", "", ln).strip()
                                for ln in raw_sub.splitlines()
                                if ln.strip() and "-->" not in ln and not ln.strip().isdigit() and not ln.startswith("WEBVTT")
                            ]
                            joined = re.sub(r"\s+", " ", " ".join(lines)).strip()
                            if joined:
                                return joined
    except Exception:
        pass

    raise RuntimeError(
        "ဒီ Video မှာ Subtitle/Transcript မတွေ့ပါ (သို့မဟုတ် YouTube ဘက်က ပိတ်ထားပါသည်)။ "
        "Prompt / Script ကွက်ထဲမှာ ကိုယ်ပိုင်စာသား ထည့်ပြီး စမ်းကြည့်နိုင်ပါတယ်။"
    )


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


def build_prompt_script(prompt: str, style: str, target_lang: str) -> str:
    clean = re.sub(r"\s+", " ", (prompt or "").strip())
    if not clean:
        return ""
    if style == "recap":
        base = f"ဒီဇာတ်လမ်းအကျဉ်းကတော့ — {clean} ဖြစ်ပါတယ်။ ဆက်လက်ပြီး အသေးစိတ်ကို နားဆင်ကြည့်ရအောင်။"
    elif style == "horror":
        base = f"သတိထားပြီး နားထောင်ပါ — {clean}... အမှောင်ထဲမှာ ဘာဆက်ဖြစ်လာမလဲ။"
    elif style == "comedy":
        base = f"ဟာသအစီအစဉ်လေးတစ်ခုပါ — {clean} ဆိုပြီး ဖြစ်သွားပါတော့တယ်။"
    else:
        base = clean

    if target_lang and target_lang != "none":
        return translate_unlimited(base, target_lang)
    return base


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


def create_prompt_visual_video(tts_mp3: str, out_mp4: str, visual_theme: str = "dark_silver"):
    if visual_theme == "cyber_blue":
        bg_color = "0x091629"
    elif visual_theme == "crimson_story":
        bg_color = "0x1d0b14"
    else:
        bg_color = "0x0f141e"

    cmd = [
        FFMPEG_BIN,
        "-y",
        "-f", "lavfi",
        "-i", f"color=c={bg_color}:s=854x480:r=24",
        "-i", tts_mp3,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-tune", "stillimage",
        "-crf", "26",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        out_mp4,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Prompt AI Video ဖန်တီးမှု မအောင်မြင်ပါ: {proc.stderr[-300:]}")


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


@app.route("/preview-voice", methods=["POST"])
def preview_voice():
    cleanup_old_files()
    data = request.get_json(silent=True) or request.form
    voice_id = (data.get("voice_id") or "m1").strip()
    custom_sample = (data.get("sample_text") or "").strip()
    ui_lang = (data.get("ui_lang") or "my").strip()
    voice_cfg = VOICE_MAP.get(voice_id, VOICES_20[0])

    sample_text = custom_sample or (
        voice_cfg["sample_my"] if ui_lang == "my" else voice_cfg["sample_en"]
    )
    preview_name = f"preview_{voice_cfg['id']}_{uuid.uuid4().hex[:6]}.mp3"
    preview_path = os.path.join(WORK_DIR, preview_name)

    try:
        asyncio.run(generate_tts_unlimited_async(sample_text[:450], voice_cfg, preview_path))
        return jsonify({
            "ok": True,
            "voice_label": voice_cfg["label"],
            "sample_text": sample_text[:450],
            "audio_url": f"/download/{preview_name}",
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/process", methods=["POST"])
def process():
    cleanup_old_files()
    data = request.get_json(silent=True) or request.form
    mode = (data.get("mode") or "auto").strip()
    yt_url = (data.get("url") or "").strip()
    prompt_text = (data.get("prompt_text") or "").strip()
    prompt_style = (data.get("prompt_style") or "normal").strip()
    visual_theme = (data.get("visual_theme") or "dark_silver").strip()
    voice_id = (data.get("voice_id") or "m1").strip()
    target_lang = (data.get("target_lang") or "my").strip()
    bg_vol = float(data.get("bg_vol") or 0.05)

    voice_cfg = VOICE_MAP.get(voice_id, VOICES_20[0])
    job_id = uuid.uuid4().hex[:10]
    raw_video = os.path.join(WORK_DIR, f"{job_id}_raw.mp4")
    mp3_filename = f"{job_id}_ai_voice.mp3"
    tts_audio = os.path.join(WORK_DIR, mp3_filename)
    out_filename = f"{job_id}_ai_voiced.mp4"
    final_video = os.path.join(WORK_DIR, out_filename)

    try:
        use_prompt = (mode == "prompt_only") or (mode == "auto" and not yt_url and bool(prompt_text))

        if use_prompt:
            if not prompt_text:
                return jsonify({"ok": False, "error": "Prompt / စာသား ထည့်ပေးပါ (သို့) YouTube Link ထည့်ပါ။"}), 400
            final_script = build_prompt_script(prompt_text, prompt_style, target_lang)
            asyncio.run(generate_tts_unlimited_async(final_script, voice_cfg, tts_audio))
            create_prompt_visual_video(tts_audio, final_video, visual_theme=visual_theme)
        else:
            if not yt_url:
                return jsonify({"ok": False, "error": "YouTube Link ထည့်ပေးပါ။"}), 400
            video_id = extract_video_id(yt_url)
            if not video_id:
                return jsonify({"ok": False, "error": "မှန်ကန်သော YouTube Link မဟုတ်ပါ။"}), 400

            if prompt_text:
                final_script = build_prompt_script(prompt_text, prompt_style, target_lang)
            else:
                raw_text = get_transcript_text(video_id)
                if not raw_text:
                    return jsonify({"ok": False, "error": "ဒီ Video မှာ Subtitle မတွေ့ပါ။ Prompt ကွက်မှာ စာသားထည့်ပြီး စမ်းကြည့်ပါ။"}), 400
                final_script = translate_unlimited(raw_text, target_lang) or raw_text

            download_video(yt_url, raw_video)
            asyncio.run(generate_tts_unlimited_async(final_script, voice_cfg, tts_audio))
            merge_video_and_audio(raw_video, tts_audio, final_video, keep_bg_volume=bg_vol)
            if os.path.exists(raw_video):
                os.remove(raw_video)

        return jsonify({
            "ok": True,
            "voice_used": voice_cfg["label"],
            "mode_used": "Prompt AI Video + Voice" if use_prompt else "YouTube + AI Voice Video",
            "script_preview": final_script[:500] + ("..." if len(final_script) > 500 else ""),
            "full_script": final_script,
            "char_count": len(final_script),
            "download_url": f"/download/{out_filename}",
            "audio_download_url": f"/download/{mp3_filename}",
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
