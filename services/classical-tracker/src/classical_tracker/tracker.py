"""Classical CV trackers — no ML, no external APIs."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

import cv2
import numpy as np

# Display BGR for each jersey color name
JERSEY_BGR: dict[str, tuple[int, int, int]] = {
    "Red": (40, 40, 220),
    "Orange": (0, 140, 255),
    "Yellow": (0, 220, 255),
    "Green": (40, 180, 40),
    "Cyan": (220, 220, 40),
    "Blue": (220, 120, 40),
    "Purple": (180, 60, 160),
    "Pink": (180, 100, 255),
    "White": (230, 230, 230),
    "Black": (40, 40, 40),
    "Gray": (140, 140, 140),
    "Brown": (40, 80, 140),
}


def classify_jersey_hsv(h: float, s: float, v: float) -> str:
    """Map one HSV sample to a clothes/jersey color name."""
    if v < 45:
        return "Black"
    if s < 40:
        if v > 170:
            return "White"
        if v > 100:
            return "Gray"
        return "Black"
    # OpenCV H is 0..179
    if h < 8 or h >= 170:
        return "Red"
    if h < 18:
        return "Orange"
    if h < 35:
        return "Yellow"
    if h < 85:
        return "Green"
    if h < 100:
        return "Cyan"
    if h < 130:
        return "Blue"
    if h < 150:
        return "Purple"
    return "Pink"


def sample_jersey_color(
    frame_bgr: np.ndarray,
    bbox: tuple[int, int, int, int],
) -> tuple[str, tuple[int, int, int]]:
    """
    Sample upper-torso ROI (clothes) and return (color_name, draw_bgr).

    Uses the middle band of the bbox (skip head top / legs bottom) so jersey
    color dominates over skin, grass, and boots.
    """
    x, y, w, h = bbox
    H, W = frame_bgr.shape[:2]
    if w < 4 or h < 8:
        return "Gray", JERSEY_BGR["Gray"]

    # torso band: ~20%–60% of player height, inset 15% from sides
    y0 = y + int(h * 0.20)
    y1 = y + int(h * 0.60)
    x0 = x + int(w * 0.15)
    x1 = x + int(w * 0.85)
    y0, y1 = max(0, y0), min(H, y1)
    x0, x1 = max(0, x0), min(W, x1)
    if y1 <= y0 or x1 <= x0:
        return "Gray", JERSEY_BGR["Gray"]

    roi = frame_bgr[y0:y1, x0:x1]
    if roi.size == 0:
        return "Gray", JERSEY_BGR["Gray"]

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    # ignore near-green pitch bleed inside bbox
    h_ch, s_ch, v_ch = cv2.split(hsv)
    pitch_mask = (h_ch >= 35) & (h_ch <= 95) & (s_ch > 40) & (v_ch > 40)
    keep = ~pitch_mask
    if int(np.count_nonzero(keep)) < 20:
        keep = np.ones(h_ch.shape, dtype=bool)

    hs = h_ch[keep].astype(np.float32)
    ss = s_ch[keep].astype(np.float32)
    vs = v_ch[keep].astype(np.float32)
    if hs.size == 0:
        return "Gray", JERSEY_BGR["Gray"]

    # vote on a grid of samples for stability
    step = max(1, hs.size // 80)
    votes = [
        classify_jersey_hsv(float(hs[i]), float(ss[i]), float(vs[i]))
        for i in range(0, hs.size, step)
    ]
    name = Counter(votes).most_common(1)[0][0]
    return name, JERSEY_BGR.get(name, (40, 200, 40))


@dataclass
class Track:
    track_id: int
    centroid: tuple[float, float]
    bbox: tuple[int, int, int, int]  # x, y, w, h
    speed_mps: float = 0.0
    orientation_deg: float = 0.0
    motion_intensity: float = 0.0
    kind: str = "player"  # player | ball
    jersey_color: str = "Gray"
    name: str = "Player"
    draw_bgr: tuple[int, int, int] = (40, 200, 40)
    history: list[tuple[float, float]] = field(default_factory=list)


@dataclass
class FrameResult:
    frame_idx: int
    timestamp_s: float
    tracks: list[Track]
    annotated_bgr: np.ndarray


class Kalman2D:
    """Simple constant-velocity Kalman filter for 2D points."""

    def __init__(self) -> None:
        self.kf = cv2.KalmanFilter(4, 2)
        self.kf.measurementMatrix = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], np.float32)
        self.kf.transitionMatrix = np.array(
            [[1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]], np.float32
        )
        self.kf.processNoiseCov = np.eye(4, dtype=np.float32) * 0.03
        self.initialized = False

    def update(self, x: float, y: float) -> tuple[float, float]:
        meas = np.array([[np.float32(x)], [np.float32(y)]])
        if not self.initialized:
            self.kf.statePost = np.array([[x], [y], [0], [0]], np.float32)
            self.initialized = True
            return x, y
        self.kf.correct(meas)
        pred = self.kf.predict()
        return float(pred[0, 0]), float(pred[1, 0])


class BallTracker:
    """Track a colored ball with HSV + Hough + Kalman."""

    def __init__(
        self,
        hsv_low: tuple[int, int, int] = (5, 80, 80),
        hsv_high: tuple[int, int, int] = (35, 255, 255),
        min_radius: int = 4,
        max_radius: int = 40,
    ) -> None:
        self.hsv_low = np.array(hsv_low, dtype=np.uint8)
        self.hsv_high = np.array(hsv_high, dtype=np.uint8)
        self.min_radius = min_radius
        self.max_radius = max_radius
        self.kalman = Kalman2D()
        self.last: tuple[float, float] | None = None
        self.history: list[tuple[float, float]] = []

    def detect(self, frame_bgr: np.ndarray) -> tuple[float, float, int] | None:
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.hsv_low, self.hsv_high)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        blur = cv2.GaussianBlur(mask, (9, 9), 0)
        circles = cv2.HoughCircles(
            blur,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=20,
            param1=80,
            param2=18,
            minRadius=self.min_radius,
            maxRadius=self.max_radius,
        )
        if circles is None:
            # fallback: largest blob in color mask
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not cnts:
                return None
            c = max(cnts, key=cv2.contourArea)
            area = cv2.contourArea(c)
            if area < 20:
                return None
            (x, y), r = cv2.minEnclosingCircle(c)
            return float(x), float(y), int(r)

        circles = np.round(circles[0]).astype(int)
        # pick circle closest to last position if available
        if self.last is not None:
            circles = sorted(
                circles,
                key=lambda c: (c[0] - self.last[0]) ** 2 + (c[1] - self.last[1]) ** 2,
            )
        x, y, r = circles[0]
        return float(x), float(y), int(r)

    def update(self, frame_bgr: np.ndarray) -> Track | None:
        hit = self.detect(frame_bgr)
        if hit is None:
            return None
        x, y, r = hit
        sx, sy = self.kalman.update(x, y)
        self.last = (sx, sy)
        self.history.append((sx, sy))
        if len(self.history) > 400:
            self.history = self.history[-400:]
        return Track(
            track_id=0,
            centroid=(sx, sy),
            bbox=(int(sx - r), int(sy - r), int(2 * r), int(2 * r)),
            kind="ball",
            history=list(self.history),
        )


class PlayerTracker:
    """Multi-player blob tracker via background subtraction + jersey color naming."""

    def __init__(self, min_area: int = 400, max_missed: int = 20) -> None:
        self.bg = cv2.createBackgroundSubtractorMOG2(
            history=300, varThreshold=25, detectShadows=True
        )
        self.next_id = 1
        self.tracks: dict[int, dict] = {}
        self.min_area = min_area
        self.max_missed = max_missed
        # per jersey color → next suffix number (Red-1, Red-2, Blue-1, ...)
        self.color_counters: dict[str, int] = {}

    def _assign_name(self, jersey: str) -> str:
        n = self.color_counters.get(jersey, 0) + 1
        self.color_counters[jersey] = n
        return f"{jersey}-{n}"

    def _detections(self, frame_bgr: np.ndarray) -> list[tuple[int, int, int, int, float, float]]:
        fg = self.bg.apply(frame_bgr)
        # drop shadows (gray value 127 in MOG2)
        _, fg = cv2.threshold(fg, 200, 255, cv2.THRESH_BINARY)
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8), iterations=1)
        fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8), iterations=2)
        fg = cv2.dilate(fg, np.ones((5, 5), np.uint8), iterations=1)
        cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        dets: list[tuple[int, int, int, int, float, float]] = []
        for c in cnts:
            area = cv2.contourArea(c)
            if area < self.min_area:
                continue
            x, y, w, h = cv2.boundingRect(c)
            # players are taller than wide; filter flat noise / lines / ball blobs
            if w / max(h, 1) > 1.6 or h / max(w, 1) > 5:
                continue
            if h < int(w * 1.25):
                continue
            if area < self.min_area * 1.2 and abs(w - h) < 8:
                continue
            cx, cy = x + w / 2, y + h / 2
            dets.append((x, y, w, h, cx, cy))
        return dets

    def _stable_jersey(self, state: dict, sampled: str) -> str:
        votes: list[str] = state.get("jersey_votes", [])
        votes.append(sampled)
        if len(votes) > 15:
            votes = votes[-15:]
        state["jersey_votes"] = votes
        return Counter(votes).most_common(1)[0][0]

    def update(
        self,
        frame_bgr: np.ndarray,
        exclude_points: list[tuple[float, float]] | None = None,
    ) -> list[Track]:
        dets = self._detections(frame_bgr)
        if exclude_points:
            filtered: list[tuple[int, int, int, int, float, float]] = []
            for det in dets:
                x, y, w, h, cx, cy = det
                near = False
                for ex, ey in exclude_points:
                    if ((cx - ex) ** 2 + (cy - ey) ** 2) ** 0.5 < max(28.0, 0.6 * max(w, h)):
                        near = True
                        break
                if not near:
                    filtered.append(det)
            dets = filtered
        used_dets: set[int] = set()

        # associate by distance
        for tid, state in list(self.tracks.items()):
            px, py = state["centroid"]
            best_i, best_d = None, 80.0
            for i, (x, y, w, h, cx, cy) in enumerate(dets):
                if i in used_dets:
                    continue
                d = ((cx - px) ** 2 + (cy - py) ** 2) ** 0.5
                if d < best_d:
                    best_d, best_i = d, i
            if best_i is not None:
                x, y, w, h, cx, cy = dets[best_i]
                used_dets.add(best_i)
                hist = state["history"]
                hist.append((cx, cy))
                if len(hist) > 60:
                    hist = hist[-60:]
                sampled, _draw = sample_jersey_color(frame_bgr, (x, y, w, h))
                jersey = self._stable_jersey(state, sampled)
                # Name is locked at spawn (e.g. Red-1). Box color follows stable jersey.
                name = state.get("name", f"{jersey}-{tid}")
                draw = JERSEY_BGR.get(jersey, JERSEY_BGR["Gray"])
                self.tracks[tid] = {
                    "centroid": (cx, cy),
                    "bbox": (x, y, w, h),
                    "history": hist,
                    "missed": 0,
                    "jersey_color": jersey,
                    "name": name,
                    "draw_bgr": draw,
                    "jersey_votes": state.get("jersey_votes", [jersey]),
                }
            else:
                state["missed"] += 1

        # spawn new tracks
        for i, (x, y, w, h, cx, cy) in enumerate(dets):
            if i in used_dets:
                continue
            tid = self.next_id
            self.next_id += 1
            jersey, draw = sample_jersey_color(frame_bgr, (x, y, w, h))
            name = self._assign_name(jersey)
            self.tracks[tid] = {
                "centroid": (cx, cy),
                "bbox": (x, y, w, h),
                "history": [(cx, cy)],
                "missed": 0,
                "jersey_color": jersey,
                "name": name,
                "draw_bgr": draw,
                "jersey_votes": [jersey],
            }

        # prune
        dead = [tid for tid, s in self.tracks.items() if s["missed"] > self.max_missed]
        for tid in dead:
            del self.tracks[tid]

        out: list[Track] = []
        for tid, s in self.tracks.items():
            if s["missed"] > 0:
                continue
            cx, cy = s["centroid"]
            out.append(
                Track(
                    track_id=tid,
                    centroid=(cx, cy),
                    bbox=s["bbox"],
                    kind="player",
                    jersey_color=s.get("jersey_color", "Gray"),
                    name=s.get("name", f"Player-{tid}"),
                    draw_bgr=s.get("draw_bgr", (40, 200, 40)),
                    history=list(s["history"]),
                )
            )
        return out


def heading_deg_from_history(history: list[tuple[float, float]], window: int = 8) -> float:
    """Movement heading in degrees (0=right, 90=down) from recent trajectory."""
    if len(history) < 2:
        return 0.0
    pts = history[-window:]
    dx = pts[-1][0] - pts[0][0]
    dy = pts[-1][1] - pts[0][1]
    if abs(dx) < 0.5 and abs(dy) < 0.5:
        return 0.0
    ang = float(np.degrees(np.arctan2(dy, dx)))
    if ang < 0:
        ang += 360.0
    return ang


def estimate_orientation_and_motion(
    frame_gray: np.ndarray,
    prev_gray: np.ndarray | None,
    bbox: tuple[int, int, int, int],
) -> tuple[float, float, float, float, list[tuple[int, int, int, int]]]:
    """
    Return (body_orientation_deg, motion_intensity, flow_dx, flow_dy, flow_arrows).

    flow_arrows: list of (x0,y0,x1,y1) in full-frame coords for visualization.
    """
    x, y, w, h = bbox
    H, W = frame_gray.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    empty: list[tuple[int, int, int, int]] = []
    if x1 <= x0 or y1 <= y0:
        return 0.0, 0.0, 0.0, 0.0, empty

    roi = frame_gray[y0:y1, x0:x1]
    edges = cv2.Canny(roi, 50, 150)
    ys, xs = np.where(edges > 0)
    orientation = 0.0
    if len(xs) >= 20:
        pts = np.column_stack([xs, ys]).astype(np.float32)
        if len(pts) >= 5:
            try:
                (_, _), (_, _), angle = cv2.fitEllipse(pts)
                orientation = float(angle) % 180.0
            except cv2.error:
                orientation = 0.0

    intensity = 0.0
    flow_dx = 0.0
    flow_dy = 0.0
    arrows: list[tuple[int, int, int, int]] = []
    if prev_gray is not None:
        prev_roi = prev_gray[y0:y1, x0:x1]
        if prev_roi.shape == roi.shape and roi.size > 0:
            flow = cv2.calcOpticalFlowFarneback(
                prev_roi, roi, None, 0.5, 2, 15, 2, 5, 1.1, 0
            )
            mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            intensity = float(np.mean(mag))
            flow_dx = float(np.mean(flow[..., 0]))
            flow_dy = float(np.mean(flow[..., 1]))
            # sparse arrows on a grid for body-motion viz
            step = max(6, min(roi.shape[0], roi.shape[1]) // 6)
            for yy in range(step // 2, roi.shape[0], step):
                for xx in range(step // 2, roi.shape[1], step):
                    fx, fy = float(flow[yy, xx, 0]), float(flow[yy, xx, 1])
                    if (fx * fx + fy * fy) ** 0.5 < 0.8:
                        continue
                    scale = 2.5
                    arrows.append(
                        (
                            x0 + xx,
                            y0 + yy,
                            int(x0 + xx + fx * scale),
                            int(y0 + yy + fy * scale),
                        )
                    )

    return orientation, intensity, flow_dx, flow_dy, arrows


def compute_speed_mps(
    history: list[tuple[float, float]],
    fps: float,
    meters_per_pixel: float,
    window: int = 5,
) -> float:
    if len(history) < 2 or fps <= 0:
        return 0.0
    pts = history[-window:]
    dist_px = 0.0
    for i in range(1, len(pts)):
        dx = pts[i][0] - pts[i - 1][0]
        dy = pts[i][1] - pts[i - 1][1]
        dist_px += (dx * dx + dy * dy) ** 0.5
    frames = len(pts) - 1
    if frames <= 0:
        return 0.0
    dist_m = dist_px * meters_per_pixel
    time_s = frames / fps
    return dist_m / time_s


def draw_trajectory(
    img: np.ndarray,
    history: list[tuple[float, float]],
    color: tuple[int, int, int],
    thickness: int = 2,
    max_points: int = 120,
) -> None:
    """Draw fading trajectory polyline."""
    pts = history[-max_points:]
    if len(pts) < 2:
        return
    n = len(pts)
    for i in range(1, n):
        alpha = i / n
        c = tuple(int(v * (0.25 + 0.75 * alpha)) for v in color)
        p1 = (int(pts[i - 1][0]), int(pts[i - 1][1]))
        p2 = (int(pts[i][0]), int(pts[i][1]))
        cv2.line(img, p1, p2, c, thickness, cv2.LINE_AA)
    # endpoint marker
    ex, ey = int(pts[-1][0]), int(pts[-1][1])
    cv2.circle(img, (ex, ey), 4, color, -1, cv2.LINE_AA)


def draw_orientation_arrow(
    img: np.ndarray,
    cx: float,
    cy: float,
    degrees: float,
    color: tuple[int, int, int],
    length: int = 36,
    label: str | None = None,
) -> None:
    """Draw body/heading arrow at (cx,cy). degrees: OpenCV image coords."""
    rad = np.radians(degrees)
    x2 = int(cx + length * np.cos(rad))
    y2 = int(cy + length * np.sin(rad))
    cv2.arrowedLine(
        img,
        (int(cx), int(cy)),
        (x2, y2),
        color,
        2,
        tipLength=0.35,
        line_type=cv2.LINE_AA,
    )
    if label:
        cv2.putText(
            img,
            label,
            (x2 + 4, y2),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            color,
            1,
            cv2.LINE_AA,
        )


def draw_motion_bar(
    img: np.ndarray,
    x: int,
    y: int,
    intensity: float,
    color: tuple[int, int, int],
    max_w: int = 50,
) -> None:
    """Horizontal body-motion intensity bar under the player."""
    w = int(min(max_w, max(2, intensity * 8)))
    cv2.rectangle(img, (x, y), (x + max_w, y + 6), (40, 40, 40), -1)
    cv2.rectangle(img, (x, y), (x + w, y + 6), color, -1)
