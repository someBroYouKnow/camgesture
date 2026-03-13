from __future__ import annotations

from typing import Optional

import cv2
import mediapipe as mp

from hand_tracking import HandTrackingResult


mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles


def draw_overlay(
    frame,
    results: HandTrackingResult,
    gesture_name: Optional[str],
    gesture_control_enabled: bool,
    last_action: Optional[str],
):
    annotated = frame.copy()

    if results.landmarks:
        for hand in results.landmarks:
            # MediaPipe expects a protobuf structure for drawing; here
            # we approximate by constructing it from the normalized coords
            # via a simple workaround: use original drawing utils but
            # they require the original result object. For now, we simply
            # draw keypoints as circles and lines between a subset.
            for x_norm, y_norm, _ in hand.landmarks:
                h, w, _ = annotated.shape
                x_px = int(x_norm * w)
                y_px = int(y_norm * h)
                cv2.circle(annotated, (x_px, y_px), 3, (0, 255, 0), -1)

    status_text = "ENABLED" if gesture_control_enabled else "DISABLED"
    color = (0, 255, 0) if gesture_control_enabled else (0, 0, 255)
    cv2.putText(
        annotated,
        f"Gesture control: {status_text}",
        (10, 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        color,
        2,
        cv2.LINE_AA,
    )

    if gesture_name:
        cv2.putText(
            annotated,
            f"Gesture: {gesture_name}",
            (10, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

    if last_action:
        cv2.putText(
            annotated,
            f"Last action: {last_action}",
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2,
            cv2.LINE_AA,
        )

    cv2.putText(
        annotated,
        "Press 'e' to toggle, 'q' to quit",
        (10, annotated.shape[0] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (200, 200, 200),
        1,
        cv2.LINE_AA,
    )

    return annotated

