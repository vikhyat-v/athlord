"""Local SaaS UI for classical sports motion tracking."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from classical_tracker.pipeline import analyze_video

ROOT = Path(__file__).resolve().parents[2]  # services/classical-tracker
DATA = ROOT / "data"
UPLOADS = DATA / "uploads"
OUTPUTS = DATA / "outputs"
STATIC = Path(__file__).resolve().parent / "static"

for d in (UPLOADS, OUTPUTS, STATIC):
    d.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Athlord Classical Tracker",
    description="Player / ball / speed / body-motion via classical OpenCV only.",
    version="0.1.0",
)
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Athlord Classical Tracker</title>
  <style>
    :root {
      --bg: #0f1419;
      --panel: #1a222c;
      --ink: #e8eef4;
      --muted: #8b9aab;
      --accent: #3dd68c;
      --warn: #f0a05a;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
      background:
        radial-gradient(1200px 600px at 10% -10%, #1e3a2f 0%, transparent 55%),
        radial-gradient(900px 500px at 100% 0%, #243044 0%, transparent 50%),
        var(--bg);
      color: var(--ink);
      min-height: 100vh;
    }
    main {
      max-width: 720px;
      margin: 0 auto;
      padding: 48px 20px 80px;
    }
    h1 {
      font-family: "IBM Plex Serif", Georgia, serif;
      font-weight: 600;
      font-size: clamp(1.8rem, 4vw, 2.4rem);
      margin: 0 0 8px;
      letter-spacing: -0.02em;
    }
    .tag {
      display: inline-block;
      color: var(--accent);
      font-size: 0.8rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      margin-bottom: 12px;
    }
    p.lead { color: var(--muted); line-height: 1.55; margin: 0 0 28px; }
    .card {
      background: color-mix(in srgb, var(--panel) 92%, white 8%);
      border: 1px solid #2a3542;
      border-radius: 14px;
      padding: 22px;
    }
    label { display: block; font-size: 0.85rem; color: var(--muted); margin: 14px 0 6px; }
    input[type=file], input[type=number] {
      width: 100%;
      background: #12181f;
      border: 1px solid #314050;
      color: var(--ink);
      border-radius: 8px;
      padding: 10px 12px;
    }
    button {
      margin-top: 18px;
      width: 100%;
      border: 0;
      border-radius: 10px;
      padding: 12px 16px;
      background: linear-gradient(180deg, #49e09a, #2bb873);
      color: #062016;
      font-weight: 700;
      cursor: pointer;
    }
    button:disabled { opacity: 0.55; cursor: wait; }
    .hint { font-size: 0.8rem; color: var(--muted); margin-top: 10px; }
    #result { margin-top: 22px; display: none; }
    #result a { color: var(--accent); }
    video { width: 100%; border-radius: 10px; margin-top: 12px; background: #000; }
    .warn { color: var(--warn); font-size: 0.85rem; margin-top: 16px; }
  </style>
</head>
<body>
  <main>
    <div class="tag">No AI · No API · Local only</div>
    <h1>Classical Motion Tracker</h1>
    <p class="lead">
      Players named by jersey color. Video shows <b>ball trajectory</b>,
      <b>player path</b>, <b>body motion</b> (yellow flow arrows), and
      <b>degrees</b> (white = body orientation, jersey arrow = movement heading).
    </p>
    <div class="card">
      <form id="form">
        <label>Video file (mp4 / avi / mov)</label>
        <input type="file" name="video" accept="video/*" required />
        <label>Ball HSV low (H,S,V) — optional</label>
        <input type="text" name="hsv_low" value="5,80,80" style="width:100%;background:#12181f;border:1px solid #314050;color:#e8eef4;border-radius:8px;padding:10px 12px;" />
        <label>Ball HSV high (H,S,V) — optional</label>
        <input type="text" name="hsv_high" value="35,255,255" style="width:100%;background:#12181f;border:1px solid #314050;color:#e8eef4;border-radius:8px;padding:10px 12px;" />
        <button type="submit" id="btn">Analyze video</button>
        <p class="hint">Scale auto-set from pitch (center circle / field box). You don't set meters-per-pixel.</p>
      </form>
      <p class="warn">₹0 stack. Runs on your machine. Not a cloud product yet.</p>
    </div>
    <div id="result" class="card">
      <strong>Done.</strong>
      <div id="links"></div>
      <video id="preview" controls></video>
    </div>
  </main>
  <script>
    const form = document.getElementById('form');
    const btn = document.getElementById('btn');
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      btn.disabled = true;
      btn.textContent = 'Processing…';
      const fd = new FormData(form);
      try {
        const res = await fetch('/api/analyze', { method: 'POST', body: fd });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'failed');
        document.getElementById('result').style.display = 'block';
        document.getElementById('links').innerHTML =
          `<p><a href="${data.video_url}" download>Download annotated video</a> · ` +
          `<a href="${data.json_url}" download>Download JSON metrics</a></p>` +
          `<p class="hint">Frames: ${data.frames} · FPS: ${data.fps.toFixed(1)} · ` +
          `Auto scale: ${data.meters_per_pixel.toFixed(5)} m/px ` +
          `(${data.calibration.method}, ${data.calibration.confidence})<br/>` +
          `${data.calibration.detail}</p>`;
        document.getElementById('preview').src = data.video_url;
      } catch (err) {
        alert(err.message || err);
      } finally {
        btn.disabled = false;
        btn.textContent = 'Analyze video';
      }
    });
  </script>
</body>
</html>
"""


def _parse_hsv(raw: str) -> tuple[int, int, int]:
    parts = [int(p.strip()) for p in raw.split(",")]
    if len(parts) != 3:
        raise ValueError("HSV must be H,S,V")
    return parts[0], parts[1], parts[2]


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return INDEX_HTML


@app.post("/api/analyze")
async def analyze(
    video: UploadFile = File(...),
    hsv_low: str = Form("5,80,80"),
    hsv_high: str = Form("35,255,255"),
) -> dict:
    if not video.filename:
        raise HTTPException(400, "No file uploaded")

    job = uuid.uuid4().hex[:12]
    suffix = Path(video.filename).suffix.lower() or ".mp4"
    if suffix not in {".mp4", ".avi", ".mov", ".mkv", ".webm"}:
        raise HTTPException(400, "Unsupported video type")

    in_path = UPLOADS / f"{job}{suffix}"
    out_video = OUTPUTS / f"{job}_tracked.mp4"
    out_json = OUTPUTS / f"{job}_metrics.json"

    with in_path.open("wb") as f:
        shutil.copyfileobj(video.file, f)

    try:
        low = _parse_hsv(hsv_low)
        high = _parse_hsv(hsv_high)
        summary = analyze_video(
            in_path,
            out_video,
            out_json,
            meters_per_pixel=None,  # always auto
            ball_hsv_low=low,
            ball_hsv_high=high,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, str(exc)) from exc

    return {
        "job_id": job,
        "frames": summary["frames"],
        "fps": summary["fps"],
        "ai_used": False,
        "api_used": False,
        "meters_per_pixel": summary["meters_per_pixel"],
        "calibration": summary["calibration"],
        "video_url": f"/files/{out_video.name}",
        "json_url": f"/files/{out_json.name}",
    }


@app.get("/files/{name}")
def get_file(name: str) -> FileResponse:
    path = OUTPUTS / name
    if not path.exists() or not path.is_file():
        raise HTTPException(404, "Not found")
    media = "video/mp4" if name.endswith(".mp4") else "application/json"
    return FileResponse(path, media_type=media, filename=name)


@app.get("/health")
def health() -> dict:
    return {"ok": True, "engine": "opencv-classical", "ai": False}
