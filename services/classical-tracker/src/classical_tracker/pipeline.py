"""Video analysis pipeline — classical OpenCV only."""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from classical_tracker.calibrate import CalibrationResult, calibrate_from_video
from classical_tracker.tracker import (
    BallTracker,
    PlayerTracker,
    compute_speed_mps,
    draw_motion_bar,
    draw_orientation_arrow,
    draw_trajectory,
    estimate_orientation_and_motion,
    heading_deg_from_history,
)


def analyze_video(
    input_path: str | Path,
    output_video: str | Path,
    output_json: str | Path,
    meters_per_pixel: float | None = None,
    ball_hsv_low: tuple[int, int, int] = (5, 80, 80),
    ball_hsv_high: tuple[int, int, int] = (35, 255, 255),
    max_frames: int | None = None,
) -> dict:
    input_path = Path(input_path)
    output_video = Path(output_video)
    output_json = Path(output_json)
    output_video.parent.mkdir(parents=True, exist_ok=True)
    output_json.parent.mkdir(parents=True, exist_ok=True)

    # Auto-calibrate unless user overrides
    if meters_per_pixel is None or meters_per_pixel <= 0:
        calib = calibrate_from_video(str(input_path))
        meters_per_pixel = calib.meters_per_pixel
    else:
        calib = CalibrationResult(
            meters_per_pixel=float(meters_per_pixel),
            method="manual",
            detail="User override",
            confidence="manual",
        )

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_video), fourcc, fps, (width, height))

    players = PlayerTracker(min_area=max(300, (width * height) // 8000))
    ball = BallTracker(hsv_low=ball_hsv_low, hsv_high=ball_hsv_high)
    prev_gray: np.ndarray | None = None

    timeline: list[dict] = []
    player_trajectories: dict[str, list[dict]] = {}
    ball_trajectory: list[dict] = []
    frame_idx = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if max_frames is not None and frame_idx >= max_frames:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        ball_track = ball.update(frame)
        exclude = [ball_track.centroid] if ball_track is not None else None
        player_tracks = players.update(frame, exclude_points=exclude)

        annotated = frame.copy()
        t_s = round(frame_idx / fps, 4)
        frame_payload: dict = {
            "frame": frame_idx,
            "t": t_s,
            "players": [],
            "ball": None,
        }

        # --- players: trajectory + body motion + degrees ---
        for t in player_tracks:
            body_deg, motion, flow_dx, flow_dy, arrows = estimate_orientation_and_motion(
                gray, prev_gray, t.bbox
            )
            heading = heading_deg_from_history(t.history)
            speed = compute_speed_mps(t.history, fps, meters_per_pixel)
            t.orientation_deg = body_deg
            t.motion_intensity = motion
            t.speed_mps = speed

            x, y, w, h = t.bbox
            cx, cy = t.centroid
            color = t.draw_bgr

            # full player trajectory path
            draw_trajectory(annotated, t.history, color, thickness=2, max_points=100)

            cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)

            # body optical-flow arrows (body motion)
            for ax0, ay0, ax1, ay1 in arrows:
                cv2.arrowedLine(
                    annotated,
                    (ax0, ay0),
                    (ax1, ay1),
                    (0, 255, 255),
                    1,
                    tipLength=0.3,
                    line_type=cv2.LINE_AA,
                )

            # body orientation degree (ellipse) — white arrow
            draw_orientation_arrow(
                annotated,
                cx,
                cy,
                body_deg,
                (255, 255, 255),
                length=max(28, h // 2),
                label=f"{body_deg:.0f}°",
            )
            # movement heading degree — jersey-colored arrow from feet
            draw_orientation_arrow(
                annotated,
                cx,
                y + h - 4,
                heading,
                color,
                length=max(24, h // 3),
                label=f"H{heading:.0f}°",
            )

            # motion intensity bar
            draw_motion_bar(annotated, x, y + h + 4, motion, color)

            label = f"{t.name} {speed:.1f}m/s | body {body_deg:.0f}° | move {heading:.0f}° | m={motion:.1f}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
            ty = max(th + 8, y - 8)
            cv2.rectangle(annotated, (x, ty - th - 6), (x + tw + 8, ty + 2), color, -1)
            text_color = (
                (10, 10, 10) if t.jersey_color in {"Yellow", "White", "Cyan"} else (255, 255, 255)
            )
            cv2.putText(
                annotated,
                label,
                (x + 4, ty - 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.42,
                text_color,
                1,
                cv2.LINE_AA,
            )

            pt = {
                "t": t_s,
                "x": round(cx, 2),
                "y": round(cy, 2),
            }
            player_trajectories.setdefault(t.name, []).append(pt)

            frame_payload["players"].append(
                {
                    "id": t.track_id,
                    "name": t.name,
                    "jersey_color": t.jersey_color,
                    "x": round(cx, 2),
                    "y": round(cy, 2),
                    "bbox": [int(v) for v in t.bbox],
                    "speed_mps": round(speed, 3),
                    "body_orientation_deg": round(body_deg, 2),
                    "heading_deg": round(heading, 2),
                    "motion_intensity": round(motion, 3),
                    "flow_dx": round(flow_dx, 3),
                    "flow_dy": round(flow_dy, 3),
                    "trajectory": [
                        {"x": round(px, 2), "y": round(py, 2)} for px, py in t.history[-60:]
                    ],
                }
            )

        # --- ball trajectory ---
        if ball_track is not None:
            bx, by = ball_track.centroid
            speed_b = compute_speed_mps(ball_track.history, fps, meters_per_pixel)
            ball_heading = heading_deg_from_history(ball_track.history)

            ball_color = (0, 140, 255)
            draw_trajectory(annotated, ball_track.history, ball_color, thickness=3, max_points=200)
            draw_orientation_arrow(
                annotated, bx, by, ball_heading, ball_color, length=30, label=f"{ball_heading:.0f}°"
            )

            r = max(ball_track.bbox[2], ball_track.bbox[3]) // 2
            cv2.circle(annotated, (int(bx), int(by)), max(r, 6), ball_color, 2)
            cv2.putText(
                annotated,
                f"BALL {speed_b:.1f}m/s  {ball_heading:.0f}°",
                (int(bx) + 10, int(by) - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                ball_color,
                1,
                cv2.LINE_AA,
            )

            ball_pt = {"t": t_s, "x": round(bx, 2), "y": round(by, 2)}
            ball_trajectory.append(ball_pt)

            frame_payload["ball"] = {
                "x": round(bx, 2),
                "y": round(by, 2),
                "speed_mps": round(speed_b, 3),
                "heading_deg": round(ball_heading, 2),
                "trajectory": [
                    {"x": round(px, 2), "y": round(py, 2)} for px, py in ball_track.history[-120:]
                ],
            }

        # legend + auto calibration readout
        cv2.rectangle(annotated, (8, 8), (420, 90), (20, 20, 20), -1)
        cv2.putText(
            annotated,
            "Ball traj | Player traj | Yellow=body motion",
            (14, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (220, 220, 220),
            1,
            cv2.LINE_AA,
        )
        cv2.putText(
            annotated,
            "White arrow=body deg | Color arrow=move deg",
            (14, 48),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (220, 220, 220),
            1,
            cv2.LINE_AA,
        )
        cv2.putText(
            annotated,
            f"Auto scale: {meters_per_pixel:.5f} m/px ({calib.method}/{calib.confidence})",
            (14, 68),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (61, 214, 140),
            1,
            cv2.LINE_AA,
        )
        cv2.putText(
            annotated,
            calib.detail[:60],
            (14, 86),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.36,
            (180, 180, 180),
            1,
            cv2.LINE_AA,
        )

        writer.write(annotated)
        timeline.append(frame_payload)
        prev_gray = gray
        frame_idx += 1

    cap.release()
    writer.release()

    summary = {
        "source": str(input_path),
        "fps": fps,
        "frames": frame_idx,
        "meters_per_pixel": meters_per_pixel,
        "calibration": {
            "method": calib.method,
            "detail": calib.detail,
            "confidence": calib.confidence,
            "meters_per_pixel": meters_per_pixel,
        },
        "method": "classical_opencv_mog2_hsv_hough_opticalflow_trajectory",
        "ai_used": False,
        "api_used": False,
        "ball_trajectory": ball_trajectory,
        "player_trajectories": player_trajectories,
        "timeline": timeline,
    }
    output_json.write_text(json.dumps(summary, indent=2))
    return summary
