camgesture – Hand Gesture Control for Windows
============================================

`camgesture` is a locally running Windows desktop tool that lets you control your PC using **hand gestures in front of your webcam**. It uses real‑time computer vision to detect your hand pose and maps specific gestures to common mouse and keyboard actions (like clicking, minimizing/maximizing windows, or opening apps from the taskbar).

The focus of the first version is a **simple, hackable MVP**, not perfect UX or minimal RAM usage.

## Features (MVP)

- **Real‑time hand tracking** using a webcam.
- **Gesture recognition** for a small set of simple, reliable gestures.
- **Desktop control bindings**:
  - Mouse movement and click
  - Window minimize / maximize
  - Open application from Windows taskbar
- **Local‑only processing** – all vision models run on your machine, no cloud required.

## High‑Level Architecture

At a high level, `camgesture` works like this:

1. Capture frames from the webcam.
2. Run a hand‑tracking model to extract precise hand landmarks.
3. Interpret those landmarks as high‑level gestures (e.g. open palm, fist, pinch).
4. Map gestures to mouse/keyboard actions on Windows.
5. Display a simple window showing the webcam feed, landmarks, and the currently detected gesture/action.

```mermaid
flowchart LR
  cam[Webcam] --> frameGrabber[FrameGrabber]
  frameGrabber --> handTracker[HandTracking]
  handTracker --> landmarks[HandLandmarks]
  landmarks --> gestureLogic[GestureRecognizer]
  gestureLogic --> actionMapper[GestureToActionMapper]
  actionMapper --> winControl[WindowsControl]
  frameGrabber --> uiOverlay[UIOverlay]
  landmarks --> uiOverlay
  gestureLogic --> uiOverlay
  uiOverlay --> userView[DesktopWindow]
```

## Tech Stack

- **Language**: Python 3.10+ (focus on fast iteration and rich CV ecosystem)
- **Computer Vision**:
  - [MediaPipe Hands](https://mediapipe.org/) – on‑device real‑time hand landmark detection
  - [OpenCV](https://opencv.org/) – webcam capture and visualization
- **Desktop Automation (Windows)**:
  - `pyautogui` or `pynput` – sending mouse and keyboard events
- **OS**: Windows 10+ (MVP is Windows‑only)

## Planned Repository Structure

This is the intended structure for the core implementation:

- `src/main.py` – entrypoint and main loop (camera → gestures → actions → UI)
- `src/hand_tracking.py` – wrapper around MediaPipe Hands
- `src/gesture_recognition.py` – rule‑based gesture detection using landmarks
- `src/actions.py` – mapping gestures to Windows mouse/keyboard actions
- `src/ui_overlay.py` – drawing landmarks and status information on frames
- `requirements.txt` – Python dependencies

## Example MVP Gestures and Actions

Exact gestures and mappings may change, but the initial target set looks like:

- **Open palm** – move mouse cursor (hand position → screen position)
- **Pinch (thumb + index)** – left mouse click
- **Fist** – right click or drag toggle
- **Two‑finger point (index + middle)** – switch window (e.g. Alt+Tab)
- **Thumbs up** – maximize current window
- **Thumbs down** – minimize current window

There will be debouncing and cooldowns so small jitters do not spam actions.

## Getting Started (Planned)

> Note: Commands below describe the *intended* setup; the code will evolve as the project is implemented.

1. **Clone the project**

   ```bash
   git clone https://github.com/your-username/camgesture.git
   cd camgesture
   ```

2. **Create and activate a virtual environment (Windows, PowerShell)**

   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**

   ```bash
   python -m src.main
   ```

Once running, a window should open showing:

- Your webcam feed
- Detected hand landmarks
- The current gesture and last triggered action

## Safety and UX Notes

- **Quick disable**: The app will include a way to quickly enable/disable gesture control (e.g., keyboard shortcut or on‑screen toggle) so you can avoid accidental triggers.
- **Lighting and distance**: Recognition quality depends on reasonable lighting and a visible hand; results may vary by camera and environment.
- **No cloud**: All processing is local; nothing is sent over the network.

## Roadmap Ideas

- Configurable gesture → action mappings (via a config file or UI)
- Better calibration for cursor control and screen mapping
- Multi‑monitor support
- More robust gesture recognition (e.g. ML classifier instead of simple rules)
- Cross‑platform support (Linux/macOS) once Windows MVP is stable

## License

TBD.

