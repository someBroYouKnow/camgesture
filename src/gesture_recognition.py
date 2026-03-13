from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, List, Optional

import numpy as np

from hand_tracking import HandLandmarks


FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [3, 6, 10, 14, 18]


@dataclass
class GestureState:
    history: Deque[str]
    stable_gesture: Optional[str]


class GestureRecognizer:
    def __init__(self, history_size: int = 5, min_stable_count: int = 3) -> None:
        self._history: Deque[str] = deque(maxlen=history_size)
        self._min_stable_count = min_stable_count

    def recognize(self, hands: List[HandLandmarks]) -> Optional[str]:
        if not hands:
            self._history.clear()
            return None

        hand = hands[0]
        gesture = self._classify_single_hand(hand.landmarks)
        if gesture is None:
            self._history.clear()
            return None

        self._history.append(gesture)
        if len(self._history) < self._min_stable_count:
            return None

        last_gestures = list(self._history)[-self._min_stable_count :]
        if all(g == gesture for g in last_gestures):
            return gesture
        return None

    def _classify_single_hand(self, lm: np.ndarray) -> Optional[str]:
        # Basic finger extended logic based on y-coordinates (image origin at top-left)
        finger_extended = {}
        for tip, pip, name in zip(
            FINGER_TIPS[1:], FINGER_PIPS[1:], ["index", "middle", "ring", "pinky"]
        ):
            finger_extended[name] = lm[tip, 1] < lm[pip, 1]

        # Thumb: compare x depending on left/right is more precise, but
        # here we approximate using distance to wrist vs index MCP.
        thumb_tip = lm[4]
        wrist = lm[0]
        index_mcp = lm[5]

        thumb_to_wrist = np.linalg.norm(thumb_tip[:2] - wrist[:2])
        thumb_to_index_mcp = np.linalg.norm(thumb_tip[:2] - index_mcp[:2])
        thumb_extended = thumb_to_index_mcp > thumb_to_wrist

        all_extended = (
            thumb_extended
            and finger_extended["index"]
            and finger_extended["middle"]
            and finger_extended["ring"]
            and finger_extended["pinky"]
        )
        none_extended = (
            not thumb_extended
            and not finger_extended["index"]
            and not finger_extended["middle"]
            and not finger_extended["ring"]
            and not finger_extended["pinky"]
        )

        # Distances for composite gestures
        index_tip = lm[8]
        middle_tip = lm[12]

        thumb_index_dist = np.linalg.norm(thumb_tip[:2] - index_tip[:2])
        index_middle_dist = np.linalg.norm(index_tip[:2] - middle_tip[:2])

        # Heuristic thresholds in normalized coordinates
        pinch_threshold = 0.06
        close_threshold = 0.10

        # Classify gestures
        if all_extended:
            return "open_palm"

        if none_extended and thumb_index_dist < close_threshold:
            return "fist"

        if thumb_index_dist < pinch_threshold and finger_extended["index"]:
            return "pinch"

        if finger_extended["index"] and finger_extended["middle"] and not finger_extended["ring"]:
            return "two_finger_point"

        # Thumbs up/down – approximate by vertical position of thumb vs wrist
        if thumb_extended and not finger_extended["index"] and not finger_extended["middle"]:
            if thumb_tip[1] < wrist[1]:
                return "thumbs_up"
            if thumb_tip[1] > wrist[1]:
                return "thumbs_down"

        return None

