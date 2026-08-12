import os
import urllib.request
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision import HandLandmarksConnections

class HandTracker:
    def __init__(self, min_detection_confidence=0.7, min_tracking_confidence=0.7):
        """
        Initializes the MediaPipe Tasks Hand Landmarker.
        If the model asset file is missing, it will automatically download it.
        """
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = os.path.join(base_dir, "hand_landmarker.task")
        
        # Download model if not present
        if not os.path.exists(self.model_path):
            print(f"[HandTracker] Model not found. Downloading from Google Storage to {self.model_path}...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            try:
                urllib.request.urlretrieve(url, self.model_path)
                print("[HandTracker] Model downloaded successfully.")
            except Exception as e:
                print(f"[HandTracker] Error downloading model: {e}")
                raise e
            
        # Set up MediaPipe HandLandmarker Options
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.mp_drawing = vision.drawing_utils
        self.mp_drawing_styles = vision.drawing_styles

    def process_frame(self, frame_bgr, timestamp_ms):
        """
        Processes a BGR image frame from OpenCV and returns the raw landmarks if detected.
        
        Args:
            frame_bgr: The image frame from the webcam (BGR format).
            timestamp_ms: Monotonically increasing timestamp in milliseconds.
            
        Returns:
            hand_landmarks: List of NormalizedLandmark objects or None.
            extracted_points: Dictionary containing key normalized coordinates or None.
        """
        # Convert BGR to RGB (MediaPipe expects RGB)
        img_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        # Convert to MediaPipe Image object
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Detect landmarks synchronously
        results = self.detector.detect_for_video(mp_image, timestamp_ms)
        
        if not results or not results.hand_landmarks:
            return None, None
            
        # Track the first hand detected
        landmarks = results.hand_landmarks[0]
        
        # Extract coordinates of interest (normalized: 0.0 - 1.0)
        # 0: Wrist
        # 4: Thumb Tip
        # 5: Index MCP (base knuckle)
        # 8: Index Tip
        # 9: Middle Finger MCP (stable landmark for hand size normalization)
        try:
            points = {
                "wrist": (landmarks[0].x, landmarks[0].y),
                "thumb_tip": (landmarks[4].x, landmarks[4].y),
                "index_tip": (landmarks[8].x, landmarks[8].y),
                "index_mcp": (landmarks[5].x, landmarks[5].y),
                "middle_mcp": (landmarks[9].x, landmarks[9].y)
            }
            return landmarks, points
        except IndexError:
            return None, None

    def draw_landmarks(self, frame_bgr, landmarks):
        """
        Draws the detected hand landmarks on the BGR frame.
        """
        if landmarks:
            self.mp_drawing.draw_landmarks(
                frame_bgr,
                landmarks,
                HandLandmarksConnections.HAND_CONNECTIONS,
                self.mp_drawing_styles.get_default_hand_landmarks_style(),
                self.mp_drawing_styles.get_default_hand_connections_style()
            )
        return frame_bgr
