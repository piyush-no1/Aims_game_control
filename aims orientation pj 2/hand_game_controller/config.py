import json
import os

# Configuration file paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CALIBRATION_FILE = os.path.join(BASE_DIR, "calibration.json")

# Default configurations
WEBCAM_ID = 0
WEBCAM_WIDTH = 640
WEBCAM_HEIGHT = 480
MIRROR = True
USE_DIRECTSHOW = True
FORCE_MJPEG = True

# Tracking configuration
# Options: "index_tip" (original tip tracking), "index_mcp" (stable base knuckle tracking)
TRACK_LANDMARK = "index_mcp"

# MediaPipe configuration
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.7

# Pinch detection thresholds (normalized by hand length index-to-wrist approximation)
# A pinch is detected if the normalized distance is below ENTER.
# The pinch is released if the normalized distance is above EXIT.
PINCH_ENTER_THRESHOLD = 0.18
PINCH_EXIT_THRESHOLD = 0.24
PINCH_IMMEDIATE_RELEASE_THRESHOLD = 0.30
PINCH_ENTER_DEBOUNCE_FRAMES = 2
PINCH_EXIT_DEBOUNCE_FRAMES = 2
PINCH_DISTANCE_SMOOTHING = 0.5

# Smoothing parameter for Exponential Moving Average (EMA)
# x_smooth = alpha * x_new + (1 - alpha) * x_prev
# Lower alpha = smoother but slightly more lag. Higher alpha = responsive but jittery.
SMOOTHING_FACTOR = 0.35

# Fallback/Default tracking area calibration boundaries (normalized coordinates: 0.0 - 1.0)
CALIB_MIN_X = 0.15
CALIB_MAX_X = 0.85
CALIB_MIN_Y = 0.20
CALIB_MAX_Y = 0.80

# Load calibration boundaries if they exist
def load_calibration():
    global CALIB_MIN_X, CALIB_MAX_X, CALIB_MIN_Y, CALIB_MAX_Y
    if os.path.exists(CALIBRATION_FILE):
        try:
            with open(CALIBRATION_FILE, "r") as f:
                data = json.load(f)
                CALIB_MIN_X = data.get("min_x", CALIB_MIN_X)
                CALIB_MAX_X = data.get("max_x", CALIB_MAX_X)
                CALIB_MIN_Y = data.get("min_y", CALIB_MIN_Y)
                CALIB_MAX_Y = data.get("max_y", CALIB_MAX_Y)
                print(f"[Config] Calibration loaded: X({CALIB_MIN_X:.2f} - {CALIB_MAX_X:.2f}), Y({CALIB_MIN_Y:.2f} - {CALIB_MAX_Y:.2f})")
        except Exception as e:
            print(f"[Config] Error loading calibration.json: {e}")

def save_calibration(min_x, max_x, min_y, max_y):
    global CALIB_MIN_X, CALIB_MAX_X, CALIB_MIN_Y, CALIB_MAX_Y
    CALIB_MIN_X = min_x
    CALIB_MAX_X = max_x
    CALIB_MIN_Y = min_y
    CALIB_MAX_Y = max_y
    data = {
        "min_x": min_x,
        "max_x": max_x,
        "min_y": min_y,
        "max_y": max_y
    }
    try:
        with open(CALIBRATION_FILE, "w") as f:
            json.dump(data, f, indent=4)
        print(f"[Config] Calibration saved successfully to {CALIBRATION_FILE}")
    except Exception as e:
        print(f"[Config] Error saving calibration: {e}")

# Initial load on import
load_calibration()
