"""Auto meters-per-pixel from pitch markings (classical OpenCV, no AI)."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

# FIFA / IFAB reference sizes (meters)
CENTER_CIRCLE_DIAMETER_M = 18.3
PITCH_LENGTH_M = 105.0  # typical
PITCH_WIDTH_M = 68.0  # typical


@dataclass
class CalibrationResult:
    meters_per_pixel: float
    method: str
    detail: str
    confidence: str  # high | medium | low


def _green_mask(frame_bgr: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    # broad grass range
    mask = cv2.inRange(hsv, (35, 25, 25), (95, 255, 255))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return mask


def _pitch_bbox(mask: np.ndarray) -> tuple[int, int, int, int] | None:
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None
    c = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(c) < mask.size * 0.08:
        return None
    return cv2.boundingRect(c)


def _center_circle_diameter_px(frame_bgr: np.ndarray, pitch: tuple[int, int, int, int]) -> float | None:
    """Detect white center circle diameter in pixels via Hough."""
    x, y, w, h = pitch
    roi = frame_bgr[y : y + h, x : x + w]
    if roi.size == 0:
        return None
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    _, white = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
    white = cv2.GaussianBlur(white, (7, 7), 0)
    min_r = max(12, int(min(w, h) * 0.08))
    max_r = max(min_r + 5, int(min(w, h) * 0.22))
    circles = cv2.HoughCircles(
        white,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=min(w, h) // 2,
        param1=120,
        param2=40,
        minRadius=min_r,
        maxRadius=max_r,
    )
    if circles is None:
        edges = cv2.Canny(gray, 60, 140)
        circles = cv2.HoughCircles(
            edges,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=min(w, h) // 2,
            param1=120,
            param2=45,
            minRadius=min_r,
            maxRadius=max_r,
        )
    if circles is None:
        return None
    circles = np.round(circles[0]).astype(int)
    cx, cy = w / 2, h / 2
    best = None
    best_score = 1e18
    for c in circles:
        dx = (c[0] - cx) / max(w, 1)
        dy = (c[1] - cy) / max(h, 1)
        # must be near pitch center
        if abs(dx) > 0.18 or abs(dy) > 0.18:
            continue
        # sample white pixels on circumference
        rr = int(c[2])
        hits = 0
        samples = 24
        for k in range(samples):
            ang = 2 * np.pi * k / samples
            px = int(c[0] + rr * np.cos(ang))
            py = int(c[1] + rr * np.sin(ang))
            if 0 <= px < white.shape[1] and 0 <= py < white.shape[0]:
                if white[py, px] > 0:
                    hits += 1
        if hits < samples * 0.25:
            continue
        score = dx * dx + dy * dy
        if score < best_score:
            best_score = score
            best = c
    if best is None:
        return None
    return float(2 * int(best[2]))


def estimate_meters_per_pixel(frame_bgr: np.ndarray) -> CalibrationResult:
    """
    Auto-calibrate from one frame.

    Priority:
    1. Center circle → 18.3m diameter (high confidence)
    2. Pitch bbox aspect → map longer side to 105m / shorter to 68m (medium)
    3. Fallback: assume frame width ≈ 40m field view (low)
    """
    h, w = frame_bgr.shape[:2]
    mask = _green_mask(frame_bgr)
    pitch = _pitch_bbox(mask)

    if pitch is not None:
        diam = _center_circle_diameter_px(frame_bgr, pitch)
        if diam is not None and diam > 10:
            mpp = CENTER_CIRCLE_DIAMETER_M / diam
            return CalibrationResult(
                meters_per_pixel=float(mpp),
                method="center_circle",
                detail=f"Center circle ≈ {diam:.1f}px → {CENTER_CIRCLE_DIAMETER_M}m",
                confidence="high",
            )

        px, py, pw, ph = pitch
        # map pitch rectangle to standard field
        if pw >= ph:
            # landscape: width ≈ length (105m), height ≈ width (68m)
            mpp_w = PITCH_LENGTH_M / max(pw, 1)
            mpp_h = PITCH_WIDTH_M / max(ph, 1)
        else:
            mpp_w = PITCH_WIDTH_M / max(pw, 1)
            mpp_h = PITCH_LENGTH_M / max(ph, 1)
        mpp = (mpp_w + mpp_h) / 2.0
        return CalibrationResult(
            meters_per_pixel=float(mpp),
            method="pitch_bbox",
            detail=(
                f"Pitch box {pw}x{ph}px mapped to ~{PITCH_LENGTH_M}x{PITCH_WIDTH_M}m field"
            ),
            confidence="medium",
        )

    # no green pitch found — assume typical broadcast framing (~half pitch width visible)
    assumed_width_m = 40.0
    mpp = assumed_width_m / max(w, 1)
    return CalibrationResult(
        meters_per_pixel=float(mpp),
        method="frame_fallback",
        detail=f"No pitch lines found; assumed frame width ≈ {assumed_width_m}m",
        confidence="low",
    )


def calibrate_from_video(path: str, sample_frames: int = 8) -> CalibrationResult:
    """Sample early frames and pick the most consistent mpp estimate."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return CalibrationResult(0.025, "default", "Could not open video", "low")

    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    estimates: list[CalibrationResult] = []
    # sample across first half of clip
    indices = [0]
    if total > 1:
        step = max(1, min(total, total // 2) // max(sample_frames, 1))
        indices = list(range(0, min(total, sample_frames * step), step))[:sample_frames]

    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            continue
        estimates.append(estimate_meters_per_pixel(frame))
    cap.release()

    if not estimates:
        return CalibrationResult(0.025, "default", "No frames readable", "low")

    # prefer high confidence; else median of values
    high = [e for e in estimates if e.confidence == "high"]
    if high:
        vals = sorted(e.meters_per_pixel for e in high)
        mid = vals[len(vals) // 2]
        best = min(high, key=lambda e: abs(e.meters_per_pixel - mid))
        return best

    med = [e for e in estimates if e.confidence == "medium"] or estimates
    vals = sorted(e.meters_per_pixel for e in med)
    mid = vals[len(vals) // 2]
    best = min(med, key=lambda e: abs(e.meters_per_pixel - mid))
    return best
