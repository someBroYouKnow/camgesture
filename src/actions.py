from __future__ import annotations

import time
from typing import Dict, Optional, Tuple

import numpy as np
import pyautogui

from hand_tracking import HandLandmarks


pyautogui.FAILSAFE = False


class ActionMapper:
    def __init__(self, cooldown_seconds: float = 0.5) -> None:
        self._cooldown_seconds = cooldown_seconds
        self._last_trigger_times: Dict[str, float] = {}
        self.last_action: Optional[str] = None

    def _can_trigger(self, gesture_name: str) -> bool:
        now = time.time()
        last = self._last_trigger_times.get(gesture_name, 0.0)
        if now - last < self._cooldown_seconds:
            return False
        self._last_trigger_times[gesture_name] = now
        return True

    def handle_gesture(
        self,
        gesture_name: str,
        hands: Tuple[HandLandmarks, ...],
        frame_shape: Tuple[int, int, int],
    ) -> None:
        if not self._can_trigger(gesture_name):
            return

        height, width, _ = frame_shape
        hand = hands[0]

        if gesture_name == "open_palm":
            self._move_cursor_with_hand(hand, width, height)
            self.last_action = "move_cursor"
        elif gesture_name == "pinch":
            pyautogui.click()
            self.last_action = "left_click"
        elif gesture_name == "fist":
            pyautogui.click(button="right")
            self.last_action = "right_click"
        elif gesture_name == "two_finger_point":
            pyautogui.hotkey("alt", "tab")
            self.last_action = "alt_tab"
        elif gesture_name == "thumbs_up":
            pyautogui.hotkey("win", "up")
            self.last_action = "maximize_window"
        elif gesture_name == "thumbs_down":
            pyautogui.hotkey("win", "down")
            self.last_action = "minimize_window"

    def _move_cursor_with_hand(
        self,
        hand: HandLandmarks,
        frame_width: int,
        frame_height: int,
    ) -> None:
        screen_width, screen_height = pyautogui.size()

        # Use index fingertip for cursor position
        index_tip = hand.landmarks[8]
        x_norm, y_norm = float(index_tip[0]), float(index_tip[1])

        # Convert from normalized camera coordinates to screen
        x_screen = int((1.0 - x_norm) * screen_width)
        y_screen = int(y_norm * screen_height)

        pyautogui.moveTo(x_screen, y_screen, duration=0.02)

