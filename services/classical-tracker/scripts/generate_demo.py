#!/usr/bin/env python3
"""Generate a synthetic sports-like clip for local testing (no camera needed)."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "data" / "demo.mp4"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    w, h, fps, n = 640, 360, 25, 125
    writer = cv2.VideoWriter(str(OUT), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

    for i in range(n):
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        # pitch
        frame[:] = (42, 110, 42)
        cv2.rectangle(frame, (40, 30), (w - 40, h - 30), (220, 220, 220), 2)
        cv2.line(frame, (w // 2, 30), (w // 2, h - 30), (220, 220, 220), 1)

        # two players with clear jersey colors (Blue + Red)
        p1 = (80 + i * 3, 180 + int(20 * np.sin(i / 8)))
        p2 = (500 - i * 2, 120 + int(15 * np.cos(i / 10)))
        # Blue jersey player (head + torso + shorts)
        cv2.rectangle(frame, (p1[0] - 10, p1[1] - 30), (p1[0] + 10, p1[1] - 18), (20, 20, 20), -1)
        cv2.rectangle(frame, (p1[0] - 12, p1[1] - 18), (p1[0] + 12, p1[1] + 8), (200, 80, 30), -1)  # blue shirt
        cv2.rectangle(frame, (p1[0] - 12, p1[1] + 8), (p1[0] + 12, p1[1] + 28), (30, 30, 30), -1)
        # Red jersey player
        cv2.rectangle(frame, (p2[0] - 10, p2[1] - 30), (p2[0] + 10, p2[1] - 18), (20, 20, 20), -1)
        cv2.rectangle(frame, (p2[0] - 12, p2[1] - 18), (p2[0] + 12, p2[1] + 8), (40, 40, 220), -1)  # red shirt
        cv2.rectangle(frame, (p2[0] - 12, p2[1] + 8), (p2[0] + 12, p2[1] + 28), (30, 30, 30), -1)

        # orange ball
        bx = int(120 + i * 3.2)
        by = int(200 + 40 * np.sin(i / 6))
        cv2.circle(frame, (bx, by), 10, (0, 140, 255), -1)

        writer.write(frame)

    writer.release()
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
