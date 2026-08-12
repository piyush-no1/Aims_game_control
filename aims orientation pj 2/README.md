# Hand-Tracking Controller for Google Halloween 2020 Doodle

This project is a Windows-based computer vision controller that lets you play the official Google Halloween 2020 Doodle game in Google Chrome using hand gestures and a webcam. It replaces physical mouse movement and clicks with index-finger tracking and thumb-index pinch gestures.

## Prerequisites

- **OS**: Windows (tested and optimized for Windows mouse event APIs)
- **Python**: 3.8 to 3.14+ (the current system runs Python 3.14.3)
- **Webcam**: A functional USB or integrated webcam

## Setup Instructions

1. Clone or copy this repository to your workspace.
2. Open a terminal (such as VS Code terminal or PowerShell) in the workspace directory.
3. Install the dependencies:
   ```bash
   pip install -r hand_game_controller/requirements.txt
   ```

## How to Play

1. Open **Google Chrome** and navigate to the [Google Halloween 2020 Doodle](https://www.google.com/doodles/halloween-2020).
2. Start the hand controller by double-clicking `run.bat` or running in your terminal:
   ```bash
   python hand_game_controller/main.py
   ```
3. A debug window displaying your webcam feed will open.
4. Position yourself so your hand is fully visible to the webcam.
5. **Calibrate your workspace** (see Calibration section below) to align your hand's comfortable movement area to the Chrome game dimensions.
6. Interact with the game:
   - **Move Cursor**: Move your index finger in the air. The mouse cursor will follow.
   - **Start Drawing / Click**: Pinch your thumb and index finger together (bringing tips close).
   - **Draw Shape**: Keep the pinch held and move your hand to trace symbols (horizontal line, vertical line, carets, V-shapes).
   - **Release Draw**: Separate your thumb and index finger to release the mouse click.
   - **Hand Loss Protection**: If you drop your hand out of camera view, the click is automatically released to prevent click-lock.

## Calibration Guide

Calibration defines the "active workspace box" in the air. This maps small, comfortable hand movements to the entire screen.

1. Toggles Calibration Mode by pressing **`c`** while focusing on the OpenCV webcam window.
2. Point your index finger to the **Top-Left** corner of your physical workspace (in front of your webcam) and press **`1`**.
3. Point your index finger to the **Bottom-Right** corner of your physical workspace and press **`2`**.
4. Press **`c`** again to exit Calibration Mode and lock the settings.
5. The calibration limits are saved in `hand_game_controller/calibration.json` and will load automatically on subsequent launches.

## Debug Window Keyboard Controls

With the OpenCV webcam window active, use the following keys:
- **`c`**: Toggle Calibration Mode
- **`1`**: Set Top-Left boundary
- **`2`**: Set Bottom-Right boundary
- **`d`**: Toggle OpenCV window visibility (so it doesn't block Chrome while playing)
- **`q`**: Quit the controller application safely

## Troubleshooting

- **Webcam not opening / black feed**:
  Ensure no other apps (Zoom, Teams, Discord, browser tabs) are actively using the webcam. Change `WEBCAM_ID` in `hand_game_controller/config.py` if you have multiple cameras (e.g., set to `1` or `2`).
- **Mouse cursor not moving / clicks not registering**:
  Some Windows setups have security restrictions. Try launching your terminal or VS Code as an **Administrator** before running the script.
- **Mouse moves too slowly or lags**:
  Increase `SMOOTHING_FACTOR` in `config.py` (e.g., change `0.35` to `0.5` or `0.6`) to decrease latency at the cost of slight jitter, or decrease size of the calibrated workspace box to increase cursor sensitivity.
- **Pinch repeatedly clicks / fails to hold**:
  Adjust the `PINCH_ENTER_THRESHOLD` and `PINCH_EXIT_THRESHOLD` in `config.py`. Increasing `PINCH_ENTER_THRESHOLD` (e.g., to `0.18`) makes it easier to trigger a click.
