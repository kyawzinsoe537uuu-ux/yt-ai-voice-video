<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>YouTube to AI Voice Video Studio</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0;
      background: #0b0f17;
      color: #e6edf3;
      display: flex;
      justify-content: center;
      padding: 32px 16px;
    }
    .card {
      width: 100%;
      max-width: 720px;
      background: #141b29;
      border: 1px solid #263248;
      border-radius: 14px;
      padding: 24px;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    h1 { margin: 0 0 8px; font-size: 22px; color: #f8fafc; }
    p.sub { margin: 0 0 20px; color: #94a3b8; font-size: 14px; }
    label { display: block; margin: 14px 0 6px; font-size: 14px; font-weight: 600; color: #cbd5e1; }
    input, select {
      width: 100%;
      padding: 11px 12px;
      border-radius: 8px;
      border: 1px solid #334155;
      background: #0d131f;
      color: #f8fafc;
      font-size: 14px;
    }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    button {
      margin-top: 20px;
      width: 100%;
      padding: 13px;
      border: none;
      border-radius: 10px;
      background: linear-gradient(135deg, #2563eb, #7c3aed);
      color: #fff;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
    }
    button:disabled { opacity: 0.55; cursor: not-allowed; }
    .status {
      margin-top: 18px;
      padding: 14px;
      border-radius: 10px;
      background: #0d131f;
      border: 1px solid #263248;
      display: none;
      font-size: 14px;
      line-height: 1.5;
    }
    .err { border-color: #ef4444; color: #fca5a5; }
    .ok { border-color: #22c55e; color: #bbf7d0; }
    .dl-btn {
      display: inline-block;
      margin-top: 12px;
      padding: 10px 16px;
      background: #16a34a;
      color: #fff;
      text-decoration: none;
      border-radius: 8px;
      font-weight: 700;
    }
    .preview-box {
      margin-top: 10px;
      padding: 10px;
      background: #111827;
      border-radius: 8px;
      color: #cbd5e1;
      font-size: 13px;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>YouTube Link → 20 AI Voices Video Generator</h1>
    <p class="sub">YouTube Link ထည့်၊ ယောက်ျားလေး (၁၀) / မိန်းကလေး (၁၀) အသံ ၂၀ ထဲက ရွေးပြီး AI Voice Video ထုတ်ယူပါ။</p>

    <label for="ytUrl">YouTube Video Link</label>
    <input id="ytUrl" type="text" placeholder="https://www.youtube.com/watch?v=..." />

    <div class="row">
      <div>
        <label for="voiceSelect">AI Voice (20 Options)</label>
        <select id="voiceSelect">
          {% for v in voices %}
          <option value="{{ v.id }}">{{ v.label }}</option>
          {% endfor %}
        </select>
      </div>
      <div>
        <label for="langSelect">Voiceover Language</label>
        <select id="langSelect">
          <option value="my">မြန်မာဘာသာသို့ ပြန်ဆိုဖတ်ပြ (Burmese)</option>
          <option value="en">အင်္ဂလိပ်ဘာသာဖြင့် ဖတ်ပြ (English)</option>
          <option value="none">မူရင်း Subtitle စာသားအတိုင်း ဖတ်ပြ (Original)</option>
        </select>
      </div>
    </div>

    <label for="bgVol">Original Video Background Sound</label>
    <select id="bgVol">
      <option value="0.0">Mute Original Sound (0%)</option>
      <option value="0.05" selected>Very Low Background (5%)</option>
      <option value="0.15">Low Background (15%)</option>
    </select>

    <button id="runBtn" onclick="startGenerate()">Generate AI Voice Video</button>

    <div id="statusBox" class="status"></div>
  </div>

  <script>
    async function startGenerate() {
      const url = document.getElementById("ytUrl").value.trim();
      const voice_id = document.getElementById("voiceSelect").value;
      const target_lang = document.getElementById("langSelect").value;
      const bg_vol = document.getElementById("bgVol").value;
      const btn = document.getElementById("runBtn");
      const box = document.getElementById("statusBox");

      box.style.display = "block";
      box.className = "status";
      box.innerHTML = "⏳ Video ဆွဲယူခြင်း၊ စာသားပြောင်းခြင်းနှင့် AI Voice ပေါင်းစပ်ခြင်း လုပ်ဆောင်နေပါသည်... ခဏစောင့်ပါ။";
      btn.disabled = true;

      try {
        const res = await fetch("/process", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url, voice_id, target_lang, bg_vol })
        });
        const data = await res.json();

        if (!res.ok || !data.ok) {
          box.className = "status err";
          box.innerHTML = "❌ Error: " + (data.error || "Processing failed");
        } else {
          box.className = "status ok";
          box.innerHTML = `
            ✅ ပြီးစီးပါပြီ! <strong>Voice:</strong> ${data.voice_used}
            <div class="preview-box"><strong>Script Preview:</strong> ${data.script_preview}</div>
            <a class="dl-btn" href="${data.download_url}">⬇ Download MP4 Video</a>
          `;
        }
      } catch (err) {
        box.className = "status err";
        box.innerHTML = "❌ Network / Server Error: " + err.message;
      } finally {
        btn.disabled = false;
      }
    }
  </script>
</body>
</html>
