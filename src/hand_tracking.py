from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import mediapipe as mp
import numpy as np


mp_hands = mp.solutions.hands


@dataclass
class HandLandmarks:
    landmarks: np.ndarray  # shape: (21, 3), normalized [0,1] coordinates
    handedness: str        # "Left" or "Right"


@dataclass
class HandTrackingResult:
    landmarks: List[HandLandmarks]


class HandTracker:
    def __init__(
        self,
        max_num_hands: int = 1,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
        model_complexity: int = 1,
    ) -> None:
        self._hands = mp_hands.Hands(
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            model_complexity=model_complexity,
        )

    def process(self, frame_rgb, frame_shape: Tuple[int, int, int]) -> HandTrackingResult:
        height, width, _ = frame_shape
        result = self._hands.process(frame_rgb)
        hands_list: List[HandLandmarks] = []

        if result.multi_hand_landmarks and result.multi_handedness:
            for hand_lms, handedness_proto in zip(
                result.multi_hand_landmarks, result.multi_handedness
            ):
                coords = np.array(
                    [(lm.x, lm.y, lm.z) for lm in hand_lms.landmark],
                    dtype=np.float32,
                )
                handedness_label = handedness_proto.classification[0].label
                hands_list.append(HandLandmarks(landmarks=coords, handedness=handedness_label))

        return HandTrackingResult(landmarks=hands_list)

    def close(self) -> None:
        self._hands.close()

