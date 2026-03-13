import cv2

from hand_tracking import HandTracker
from gesture_recognition import GestureRecognizer
from actions import ActionMapper
from ui_overlay import draw_overlay


def main() -> None:
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Unable to open default webcam (index 0)")

    hand_tracker = HandTracker()
    gesture_recognizer = GestureRecognizer()
    action_mapper = ActionMapper()

    gesture_control_enabled = True

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hand_tracker.process(frame_rgb, frame.shape)

            gesture_name = None
            if results.landmarks:
                gesture_name = gesture_recognizer.recognize(results.landmarks)
                if gesture_control_enabled and gesture_name is not None:
                    action_mapper.handle_gesture(gesture_name, results.landmarks, frame.shape)

            annotated_frame = draw_overlay(
                frame,
                results,
                gesture_name=gesture_name,
                gesture_control_enabled=gesture_control_enabled,
                last_action=action_mapper.last_action,
            )

            cv2.imshow("camgesture", annotated_frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("e"):
                gesture_control_enabled = not gesture_control_enabled

    finally:
        cap.release()
        cv2.destroyAllWindows()
        hand_tracker.close()


if __name__ == "__main__":
    main()

