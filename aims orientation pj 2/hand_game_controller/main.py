import cv2
import time
import os
import sys

# Ensure hand_game_controller is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import config
from hand_tracker import HandTracker
from pinch_detector import PinchDetector
from cursor_controller import CursorController
from calibration import CalibrationManager
from camera_stream import ThreadedCameraStream

def main():
    print("==================================================")
    print("       HAND-TRACKING CURSOR CONTROLLER            ")
    print("==================================================")
    print("Initializing components...")

    # Initialize modules
    tracker = HandTracker(
        min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE
    )
    detector = PinchDetector(
        enter_threshold=config.PINCH_ENTER_THRESHOLD,
        exit_threshold=config.PINCH_EXIT_THRESHOLD
    )
    cursor = CursorController()
    calibrator = CalibrationManager()

    # Open webcam via ThreadedCameraStream
    cap = ThreadedCameraStream(
        src=config.WEBCAM_ID,
        width=config.WEBCAM_WIDTH,
        height=config.WEBCAM_HEIGHT,
        use_dshow=config.USE_DIRECTSHOW,
        force_mjpg=config.FORCE_MJPEG
    )
    if not cap.is_opened():
        print(f"[Error] Could not open webcam with ID {config.WEBCAM_ID}")
        print("Please check your camera connections or update WEBCAM_ID in config.py")
        sys.exit(1)
        
    cap.start()

    # Print usage instructions to console
    print("\nSystem ready! Controls:")
    print("  [In OpenCV Debug Window]")
    print("    'c' - Toggle Calibration Mode")
    print("    '1' - Register Top-Left corner of physical tracking box")
    print("    '2' - Register Bottom-Right corner of physical tracking box")
    print("    'd' - Toggle Debug Window Feed")
    print("    'q' - Quit Controller")
    print("\n  [In Terminal]")
    print("    Ctrl + C - Terminate application")
    print("==================================================\n")

    # State variables
    show_debug = True
    calibration_mode = False
    drawing_trajectory = []
    
    # FPS counter variables
    prev_frame_time = time.time()
    fps = 0.0
    start_time = time.time()

    # Ensure windows are handled properly
    window_name = "Hand Game Controller Debug"

    try:
        while cap.is_opened():
            ret, frame = cap.read()
            if not ret or frame is None:
                time.sleep(0.002)
                continue

            # Calculate FPS
            curr_frame_time = time.time()
            fps = 1.0 / max((curr_frame_time - prev_frame_time), 0.001)
            prev_frame_time = curr_frame_time

            # 1. Image Mirroring ( सेल्फी कैमरा mode )
            if config.MIRROR:
                frame = cv2.flip(frame, 1)

            h_frame, w_frame, _ = frame.shape

            # 2. Hand landmarks processing
            timestamp_ms = int((time.time() - start_time) * 1000)
            multi_hand_landmarks, points = tracker.process_frame(frame, timestamp_ms)

            hand_detected = points is not None
            pinch_active = False
            norm_dist = 0.0
            cursor_x, cursor_y = 0, 0

            if hand_detected:
                # Get the tracking coordinate in normalized space (0.0 to 1.0) based on configuration
                track_x, track_y = points[config.TRACK_LANDMARK]

                # Check pinch status
                pinch_active, norm_dist = detector.update(points)

                # Map index finger position to screen coordinates (pixels)
                cursor_x, cursor_y = calibrator.map_coordinates(
                    track_x, track_y, 
                    cursor.screen_width, cursor.screen_height
                )

                # Move cursor
                cursor.move_to(cursor_x, cursor_y)

                # Click mouse according to pinch status
                if pinch_active:
                    cursor.press()
                    # Add current tracked landmark (in camera frame pixel coordinates) to drawing trajectory
                    cam_px_x = int(track_x * w_frame)
                    cam_px_y = int(track_y * h_frame)
                    drawing_trajectory.append((cam_px_x, cam_px_y))
                else:
                    cursor.release()
                    drawing_trajectory.clear()  # Clear drawing trace if not pinching
            else:
                # Safely release click and reset smoothing state if hand leaves the camera frame
                cursor.cleanup()
                calibrator.reset_smoothing()
                drawing_trajectory.clear()

            # 3. Handle Key Events and Calibration Modes
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("[Info] Quit key pressed.")
                break
            elif key == ord('d'):
                show_debug = not show_debug
                print(f"[Info] Debug window display toggled to: {show_debug}")
                if not show_debug:
                    cv2.destroyAllWindows()
            elif key == ord('c'):
                calibration_mode = not calibration_mode
                print(f"[Info] Calibration Mode toggled to: {calibration_mode}")
            elif calibration_mode and hand_detected:
                if key == ord('1'):
                    # Save current tracked landmark location as top-left corner
                    track_pt = points[config.TRACK_LANDMARK]
                    calibrator.calibrate_corner(track_pt, 'top_left')
                elif key == ord('2'):
                    # Save current tracked landmark location as bottom-right corner
                    track_pt = points[config.TRACK_LANDMARK]
                    calibrator.calibrate_corner(track_pt, 'bottom_right')

            # 4. Rendering HUD on Frame
            if show_debug:
                # Draw MediaPipe hand landmarks if available
                if hand_detected and multi_hand_landmarks:
                    frame = tracker.draw_landmarks(frame, multi_hand_landmarks)

                # Draw calibrated workspace boundaries
                calib_x1 = int(calibrator.min_x * w_frame)
                calib_y1 = int(calibrator.min_y * h_frame)
                calib_x2 = int(calibrator.max_x * w_frame)
                calib_y2 = int(calibrator.max_y * h_frame)
                # Cyan rectangle for workspace boundaries
                cv2.rectangle(frame, (calib_x1, calib_y1), (calib_x2, calib_y2), (255, 255, 0), 2)
                cv2.putText(frame, "Active Tracking Workspace Bounds", (calib_x1 + 5, calib_y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)

                # Draw drawing trajectory
                if len(drawing_trajectory) > 1:
                    for i in range(1, len(drawing_trajectory)):
                        cv2.line(frame, drawing_trajectory[i-1], drawing_trajectory[i], (0, 255, 255), 4)

                # Highlight index finger and pinch state
                if hand_detected:
                    index_px = (int(points["index_tip"][0] * w_frame), int(points["index_tip"][1] * h_frame))
                    thumb_px = (int(points["thumb_tip"][0] * w_frame), int(points["thumb_tip"][1] * h_frame))
                    track_px = (int(points[config.TRACK_LANDMARK][0] * w_frame), int(points[config.TRACK_LANDMARK][1] * h_frame))
                    
                    # Connection line between thumb and index
                    color_line = (0, 255, 0) if pinch_active else (0, 0, 255)
                    cv2.line(frame, index_px, thumb_px, color_line, 2)
                    
                    # Pulse target circles on fingertips
                    radius = 12 if pinch_active else 8
                    cv2.circle(frame, index_px, radius, (0, 255, 0) if pinch_active else (255, 0, 0), -1)
                    cv2.circle(frame, thumb_px, 6, (0, 255, 0) if pinch_active else (255, 0, 0), -1)
                    
                    # Draw a distinct target indicator (yellow dot) on the tracked point
                    cv2.circle(frame, track_px, 4, (0, 255, 255), -1)

                # Status Overlay HUD
                hud_bg = frame.copy()
                # Semi-transparent overlay block at top left
                cv2.rectangle(hud_bg, (10, 10), (320, 180), (0, 0, 0), -1)
                cv2.addWeighted(hud_bg, 0.6, frame, 0.4, 0, frame)

                # Render Text Statuses
                cv2.putText(frame, f"FPS: {fps:.1f}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                hand_status = ("DETECTED", (0, 255, 0)) if hand_detected else ("NOT DETECTED", (0, 0, 255))
                cv2.putText(frame, f"Hand: {hand_status[0]}", (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, hand_status[1], 1)
                
                pinch_status = ("ACTIVE (DRAG)", (0, 255, 0)) if pinch_active else ("INACTIVE", (0, 0, 255))
                cv2.putText(frame, f"Pinch: {pinch_status[0]}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, pinch_status[1], 1)
                
                cv2.putText(frame, f"Pinch Dist: {norm_dist:.3f}", (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                cv2.putText(frame, f"Cursor: ({cursor_x}, {cursor_y})", (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                calib_status = ("CALIBRATING", (0, 255, 255)) if calibration_mode else ("RUNNING", (0, 255, 0))
                cv2.putText(frame, f"Mode: {calib_status[0]}", (20, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.5, calib_status[1], 1)

                # Draw onscreen helper if calibrating
                if calibration_mode:
                    cv2.putText(frame, "CALIBRATION MODE ENABLED", (w_frame // 2 - 150, h_frame - 60),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    cv2.putText(frame, "1: Save Top-Left  |  2: Save Bottom-Right", (w_frame // 2 - 180, h_frame - 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

                cv2.imshow(window_name, frame)

        cap.stop()
        cv2.destroyAllWindows()
        cursor.cleanup()
        print("Application closed gracefully.")

    except KeyboardInterrupt:
        print("\n[Info] Application interrupted via terminal. Cleaning up...")
        cap.stop()
        cv2.destroyAllWindows()
        cursor.cleanup()
        print("Application closed gracefully.")

if __name__ == "__main__":
    main()
