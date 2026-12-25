<!DOCTYPE html>
<html lang="my">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SHADOW VOICE STUDIO — Prompt & YouTube AI Voice/Video</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0;
      background: radial-gradient(circle at top, #182235, #090d14 65%);
      color: #e6edf3;
      min-height: 100vh;
      display: flex;
      justify-content: center;
      padding: 28px 14px;
    }
    .card {
      width: 100%;
      max-width: 840px;
      background: linear-gradient(180deg, #161f30 0%, #101724 100%);
      border: 1px solid #2b3a55;
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 18px 45px rgba(0, 0, 0, 0.55);
    }
    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }
    h1 {
      margin: 0;
      font-size: 22px;
      background: linear-gradient(90deg, #f8fafc, #cbd5e1, #94a3b8);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .sub { margin: 4px 0 0; color: #94a3b8; font-size: 13px; }
    .lang-switch {
      display: flex;
      gap: 6px;
      background: #0b101a;
      padding: 4px;
      border-radius: 10px;
      border: 1px solid #26334a;
    }
    .lang-btn {
      padding: 6px 12px;
      border: none;
      border-radius: 7px;
      background: transparent;
      color: #94a3b8;
      font-weight: 700;
      font-size: 12px;
      cursor: pointer;
    }
    .lang-btn.active {
      background: linear-gradient(135deg, #334155, #64748b);
      color: #ffffff;
    }
    .guide-box {
      background: #0d1421;
      border: 1px solid #223049;
      border-left: 4px solid #38bdf8;
      border-radius: 10px;
      padding: 12px 14px;
      font-size: 13px;
      color: #cbd5e1;
      margin-bottom: 18px;
      line-height: 1.55;
    }
    label {
      display: block;
      margin: 14px 0 6px;
      font-size: 13px;
      font-weight: 700;
      color: #e2e8f0;
    }
    input, select, textarea {
      width: 100%;
      padding: 11px 12px;
      border-radius: 9px;
      border: 1px solid #334155;
      background: #0b111c;
      color: #f8fafc;
      font-size: 14px;
    }
    textarea { min-height: 95px; resize: vertical; line-height: 1.5; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    @media (max-width: 640px) { .row { grid-template-columns: 1fr; } }

    .voice-preview-panel {
      margin-top: 12px;
      padding: 12px;
      border-radius: 10px;
      background: #0c121e;
      border: 1px solid #25334d;
    }
    .preview-row {
      display: flex;
      gap: 10px;
      align-items: center;
      flex-wrap: wrap;
    }
    .preview-btn {
      padding: 9px 14px;
      border-radius: 8px;
      border: 1px solid #475569;
      background: linear-gradient(145deg, #1e293b, #0f172a);
      color: #f8fafc;
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
    }
    audio { height: 34px; max-width: 100%; flex: 1; min-width: 200px; }
    .meta-line {
      margin-top: 8px;
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: #94a3b8;
      flex-wrap: wrap;
      gap: 8px;
    }
    .main-btn {
      margin-top: 20px;
      width: 100%;
      padding: 14px;
      border: 1px solid #64748b;
      border-radius: 11px;
      background: linear-gradient(135deg, #2563eb, #4f46e5);
      color: #ffffff;
      font-size: 15px;
      font-weight: 800;
      cursor: pointer;
      box-shadow: 0 8px 24px rgba(37, 99, 235, 0.35);
    }
    .main-btn:disabled { opacity: 0.55; cursor: not-allowed; }
    .status {
      margin-top: 18px;
      padding: 14px;
      border-radius: 11px;
      background: #0b111c;
      border: 1px solid #26334a;
      display: none;
      font-size: 14px;
      line-height: 1.55;
    }
    .err { border-color: #ef4444; color: #fca5a5; }
    .ok { border-color: #22c55e; color: #bbf7d0; }
    .dl-group { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }
    .dl-btn {
      display: inline-block;
      padding: 10px 15px;
      background: #16a34a;
      color: #fff;
      text-decoration: none;
      border-radius: 8px;
      font-weight: 700;
      font-size: 13px;
    }
    .dl-btn.audio-dl { background: #0284c7; }
    .preview-box {
      margin-top: 10px;
      padding: 10px;
      background: #111827;
      border-radius: 8px;
      color: #cbd5e1;
      font-size: 13px;
      white-space: pre-wrap;
    }
  </style>
</head>
<body>
  <div class="card">
    <div class="top-bar">
      <div>
        <h1 id="tTitle">Prompt & YouTube → AI Voice / Video Studio</h1>
        <p class="sub" id="tSub">Prompt ရေးထည့်ပြီး AI Voice/Video ထုတ်နိုင်သလို YouTube Link ကိုလည်း ဘာသာပြန်/အသံပေါင်းထည့်နိုင်ပါသည်။</p>
      </div>
      <div class="lang-switch">
        <button type="button" class="lang-btn active" id="btnMy" onclick="setUiLang('my')">မြန်မာ</button>
        <button type="button" class="lang-btn" id="btnEn" onclick="setUiLang('en')">English</button>
      </div>
    </div>

    <div class="guide-box" id="tGuide">
      <strong>အသုံးပြုနည်း:</strong><br/>
      • <strong>Prompt ပေးပြီး AI Video/Voice ထုတ်ရန်:</strong> အောက်က <strong>Prompt / စာသား</strong> ကွက်မှာ ရေးထည့်ပြီး Mode ကို <strong>“Prompt → AI Video + Voice”</strong> ရွေးပါ (YouTube Link မထည့်လည်း ရပါတယ်)။<br/>
      • <strong>Voice စမ်းရန်:</strong> Voice ရွေးပြီး <strong>“🔊 အသံစမ်းရန်”</strong> နှိပ်၍ သီဟ / နီလာ / အခြားအသံများကို နားထောင်ပါ။
    </div>

    <div class="row">
      <div>
        <label for="modeSelect" id="lMode">Generation Mode</label>
        <select id="modeSelect">
          <option value="auto" selected>Auto (Prompt ရှိရင် Prompt Video၊ Link ရှိရင် YouTube Video)</option>
          <option value="prompt_only">Prompt → AI Video + Voice (YouTube Link မလို)</option>
          <option value="yt_only">YouTube Link → AI Voice + Video</option>
        </select>
      </div>
      <div>
        <label for="ytUrl" id="lUrl">YouTube Video Link (Optional for Prompt Mode)</label>
        <input id="ytUrl" type="text" placeholder="https://www.youtube.com/watch?v=..." />
      </div>
    </div>

    <label for="promptText" id="lPrompt">AI Prompt / Script / Story Text (Prompt ပေးပြီး AI Video & Voice ထုတ်ရန်)</label>
    <textarea id="promptText" oninput="updateCounter()" placeholder="ဥပမာ — ညအချိန် လမ်းမီးမှိန်မှိန်အောက်မှာ ထူးဆန်းတဲ့အသံတစ်ခု ကြားလိုက်ရတဲ့ ဇာတ်လမ်း... (သို့) Recap စာသား"></textarea>
    <div class="meta-line">
      <span id="charCount">စာလုံးရေ: 0</span>
      <span id="estTime">ခန့်မှန်း အသံကြာချိန်: ~0s</span>
    </div>

    <div class="row">
      <div>
        <label for="styleSelect" id="lStyle">Prompt Tone / Style</label>
        <select id="styleSelect">
          <option value="normal" selected>Normal / Direct Read</option>
          <option value="recap">Movie / Story Recap Style</option>
          <option value="horror">Horror / Suspense Style</option>
          <option value="comedy">Comedy / Skit Style</option>
        </select>
      </div>
      <div>
        <label for="themeSelect" id="lTheme">Prompt Video Visual Theme</label>
        <select id="themeSelect">
          <option value="dark_silver" selected>Dark Metallic Silver</option>
          <option value="cyber_blue">Midnight Cyber Blue</option>
          <option value="crimson_story">Dark Crimson Story</option>
        </select>
      </div>
    </div>

    <div class="row">
      <div>
        <label for="voiceSelect" id="lVoice">AI Voice (20 Voices — Male 10 / Female 10)</label>
        <select id="voiceSelect" onchange="resetPreview()">
          {% for v in voices %}
          <option value="{{ v.id }}">{{ v.label }}</option>
          {% endfor %}
        </select>
      </div>
      <div>
        <label for="langSelect" id="lLang">Translate / Output Language</label>
        <select id="langSelect">
          <option value="my" selected>မြန်မာဘာသာသို့ ပြန်ဆိုဖတ်ပြ (Burmese)</option>
          <option value="en">အင်္ဂလိပ်ဘာသာဖြင့် ဖတ်ပြ (English)</option>
          <option value="none">မူရင်းစာသားအတိုင်း ဖတ်ပြ (Original)</option>
        </select>
      </div>
    </div>

    <div class="voice-preview-panel">
      <label for="sampleInput" id="lSample" style="margin-top:0;">Voice Preview (အသံစမ်းနားထောင်ရန်)</label>
      <input id="sampleInput" type="text" placeholder="အလွတ်ထားရင် ရွေးထားတဲ့အသံအလိုက် စမ်းစာသားဖြင့် ဖတ်ပြပါမည်..." />
      <div class="preview-row" style="margin-top:10px;">
        <button type="button" class="preview-btn" id="btnPreview" onclick="previewSelectedVoice()">🔊 အသံစမ်းရန်</button>
        <audio id="previewPlayer" controls></audio>
      </div>
      <div id="previewNote" class="meta-line"></div>
    </div>

    <label for="bgVol" id="lBg">YouTube Original Video Background Sound (YouTube Mode အတွက်)</label>
    <select id="bgVol">
      <option value="0.0">Mute Original Sound (0%)</option>
      <option value="0.05" selected>Very Low Background (5%)</option>
      <option value="0.15">Low Background (15%)</option>
    </select>

    <button type="button" class="main-btn" id="runBtn" onclick="startGenerate()">Generate AI Voice & Video</button>

    <div id="statusBox" class="status"></div>
  </div>

  <script>
    let uiLang = "my";

    const I18N = {
      my: {
        title: "Prompt & YouTube → AI Voice / Video Studio",
        sub: "Prompt ရေးထည့်ပြီး AI Voice/Video ထုတ်နိုင်သလို YouTube Link ကိုလည်း ဘာသာပြန်/အသံပေါင်းထည့်နိုင်ပါသည်။",
        guide: "<strong>အသုံးပြုနည်း:</strong><br/>• <strong>Prompt ပေးပြီး AI Video/Voice ထုတ်ရန်:</strong> အောက်က <strong>Prompt / စာသား</strong> ကွက်မှာ ရေးထည့်ပြီး Mode ကို <strong>“Prompt → AI Video + Voice”</strong> ရွေးပါ (YouTube Link မထည့်လည်း ရပါတယ်)။<br/>• <strong>Voice စမ်းရန်:</strong> Voice ရွေးပြီး <strong>“🔊 အသံစမ်းရန်”</strong> နှိပ်၍ သီဟ / နီလာ / အခြားအသံများကို နားထောင်ပါ။",
        lMode: "ထုတ်ယူမည့် Mode",
        lUrl: "YouTube Video Link (Prompt Mode ဆို မထည့်လည်းရ)",
        lPrompt: "AI Prompt / Script / Story Text (Prompt ပေးပြီး AI Video & Voice ထုတ်ရန်)",
        promptPh: "ဥပမာ — ညအချိန် လမ်းမီးမှိန်မှိန်အောက်မှာ ထူးဆန်းတဲ့အသံတစ်ခု ကြားလိုက်ရတဲ့ ဇာတ်လမ်း... (သို့) Recap စာသား",
        lStyle: "Prompt ဖတ်ပြပုံ Tone",
        lTheme: "Prompt Video နောက်ခံ Theme",
        lVoice: "AI Voice (ယောက်ျား ၁၀ / မိန်းကလေး ၁၀)",
        lLang: "ဘာသာပြန် / ဖတ်ပြမည့် ဘာသာစကား",
        lSample: "Voice Preview (အသံစမ်းနားထောင်ရန်)",
        samplePh: "အလွတ်ထားရင် ရွေးထားတဲ့အသံအလိုက် စမ်းစာသားဖြင့် ဖတ်ပြပါမည်...",
        btnPreview: "🔊 အသံစမ်းရန်",
        lBg: "YouTube မူရင်း Video နောက်ခံအသံ",
        runBtn: "Generate AI Voice & Video",
        loading: "⏳ AI Voice နဲ့ Video ဖန်တီးနေပါသည်... ခဏစောင့်ပါ။",
        previewLoading: "🔊 အသံစမ်းဖိုင် ထုတ်နေပါသည်..."
      },
      en: {
        title: "Prompt & YouTube → AI Voice / Video Studio",
        sub: "Generate AI voice & video from a prompt, or translate & voice-over a YouTube video link.",
        guide: "<strong>How to Use:</strong><br/>• <strong>Prompt to AI Video/Voice:</strong> Enter your prompt/script below and choose <strong>Prompt → AI Video + Voice</strong> (no YouTube link required).<br/>• <strong>Preview Voice:</strong> Select a voice and click <strong>“🔊 Preview Voice”</strong> to hear it first.",
        lMode: "Generation Mode",
        lUrl: "YouTube Video Link (Optional for Prompt Mode)",
        lPrompt: "AI Prompt / Script / Story Text",
        promptPh: "e.g. A suspenseful story starting under a dim streetlamp at midnight...",
        lStyle: "Prompt Tone / Style",
        lTheme: "Prompt Video Visual Theme",
        lVoice: "AI Voice (10 Male / 10 Female)",
        lLang: "Translate / Output Language",
        lSample: "Voice Preview (Test Before Generating)",
        samplePh: "Leave blank to use default sample text for the selected voice...",
        btnPreview: "🔊 Preview Voice",
        lBg: "YouTube Original Video Background Sound",
        runBtn: "Generate AI Voice & Video",
        loading: "⏳ Generating AI voice and video... Please wait.",
        previewLoading: "🔊 Generating voice sample..."
      }
    };

    function setUiLang(lang) {
      uiLang = lang;
      document.getElementById("btnMy").classList.toggle("active", lang === "my");
      document.getElementById("btnEn").classList.toggle("active", lang === "en");
      const t = I18N[lang];
      document.getElementById("tTitle").innerText = t.title;
      document.getElementById("tSub").innerText = t.sub;
      document.getElementById("tGuide").innerHTML = t.guide;
      document.getElementById("lMode").innerText = t.lMode;
      document.getElementById("lUrl").innerText = t.lUrl;
      document.getElementById("lPrompt").innerText = t.lPrompt;
      document.getElementById("promptText").placeholder = t.promptPh;
      document.getElementById("lStyle").innerText = t.lStyle;
      document.getElementById("lTheme").innerText = t.lTheme;
      document.getElementById("lVoice").innerText = t.lVoice;
      document.getElementById("lLang").innerText = t.lLang;
      document.getElementById("lSample").innerText = t.lSample;
      document.getElementById("sampleInput").placeholder = t.samplePh;
      document.getElementById("btnPreview").innerText = t.btnPreview;
      document.getElementById("lBg").innerText = t.lBg;
      document.getElementById("runBtn").innerText = t.runBtn;
      updateCounter();
    }

    function resetPreview() {
      document.getElementById("previewNote").innerText = "";
    }

    function updateCounter() {
      const txt = document.getElementById("promptText").value || "";
      const len = txt.length;
      const estSec = Math.max(0, Math.round(len / 13));
      const mins = Math.floor(estSec / 60);
      const secs = estSec % 60;
      const timeStr = mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;
      if (uiLang === "my") {
        document.getElementById("charCount").innerText = `စာလုံးရေ: ${len}`;
        document.getElementById("estTime").innerText = `ခန့်မှန်း အသံကြာချိန်: ~${timeStr}`;
      } else {
        document.getElementById("charCount").innerText = `Characters: ${len}`;
        document.getElementById("estTime").innerText = `Est. Voice Time: ~${timeStr}`;
      }
    }

    async function previewSelectedVoice() {
      const voice_id = document.getElementById("voiceSelect").value;
      const sample_text = document.getElementById("sampleInput").value.trim();
      const note = document.getElementById("previewNote");
      const player = document.getElementById("previewPlayer");
      const btn = document.getElementById("btnPreview");

      btn.disabled = true;
      note.innerText = I18N[uiLang].previewLoading;

      try {
        const res = await fetch("/preview-voice", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ voice_id, sample_text, ui_lang: uiLang })
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
          note.innerText = "❌ " + (data.error || "Preview failed");
        } else {
          player.src = data.audio_url + "?t=" + Date.now();
          player.play().catch(() => {});
          note.innerText = `${data.voice_label} — "${data.sample_text}"`;
        }
      } catch (err) {
        note.innerText = "❌ " + err.message;
      } finally {
        btn.disabled = false;
      }
    }

    async function startGenerate() {
      const mode = document.getElementById("modeSelect").value;
      const url = document.getElementById("ytUrl").value.trim();
      const prompt_text = document.getElementById("promptText").value.trim();
      const prompt_style = document.getElementById("styleSelect").value;
      const visual_theme = document.getElementById("themeSelect").value;
      const voice_id = document.getElementById("voiceSelect").value;
      const target_lang = document.getElementById("langSelect").value;
      const bg_vol = document.getElementById("bgVol").value;
      const btn = document.getElementById("runBtn");
      const box = document.getElementById("statusBox");

      box.style.display = "block";
      box.className = "status";
      box.innerHTML = I18N[uiLang].loading;
      btn.disabled = true;

      try {
        const res = await fetch("/process", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ mode, url, prompt_text, prompt_style, visual_theme, voice_id, target_lang, bg_vol })
        });
        const data = await res.json();

        if (!res.ok || !data.ok) {
          box.className = "status err";
          box.innerHTML = "❌ Error: " + (data.error || "Processing failed");
        } else {
          box.className = "status ok";
          box.innerHTML = `
            ✅ ပြီးစီးပါပြီ! <strong>Mode:</strong> ${data.mode_used} | <strong>Voice:</strong> ${data.voice_used} (${data.char_count} chars)
            <div class="preview-box"><strong>Script Preview:</strong>\n${data.script_preview}</div>
            <div class="dl-group">
              <a class="dl-btn" href="${data.download_url}">⬇ Download MP4 Video</a>
              <a class="dl-btn audio-dl" href="${data.audio_download_url}">🎵 Download AI Voice MP3</a>
            </div>
          `;
        }
      } catch (err) {
        box.className = "status err";
        box.innerHTML = "❌ Network / Server Error: " + err.message;
      } finally {
        btn.disabled = false;
      }
    }

    updateCounter();
  </script>
</body>
</html>
