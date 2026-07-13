# Classical Motion Tracker (Athlord MVP)

Local SaaS for **player position**, **ball position**, **speed**, and **body motion** —
built with classical OpenCV only. **No ML models. No cloud APIs. ₹0 to run.**

## What it does

| Signal | Method (classical CV) |
|--------|------------------------|
| Players | MOG2 background subtraction → contours → ID association |
| Ball | HSV color mask + Hough circles + Kalman smooth |
| Speed | Pixel displacement × FPS × meters-per-pixel |
| Body motion | Optical flow + contour ellipse (orientation / intensity) |

## Limits (honest)

- Fixed camera works best (moving camera needs recalibration).
- Ball needs a distinct color (default: orange/yellow — tunable).
- Without pose ML, “body” = motion energy + orientation, not full joint skeleton.
- Crowded scenes / heavy occlusion will drop IDs.

## Run (₹0)

```bash
cd services/classical-tracker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# optional: generate a synthetic demo clip
python scripts/generate_demo.py

uvicorn classical_tracker.main:app --app-dir src --host 127.0.0.1 --port 8080
```

Open http://127.0.0.1:8080 — upload a video or analyze `data/demo.mp4`.

## Calibration

Set **meters per pixel** in the UI (or API) so speed is in m/s.
Example: if 1 m on the pitch = 40 px → `meters_per_pixel = 0.025`.
