import math
import config

class PinchDetector:
    def __init__(self, enter_threshold=None, exit_threshold=None):
        """
        Initializes the pinch detector with thresholds, debouncers, and smoothing.
        """
        self.enter_threshold = enter_threshold if enter_threshold is not None else config.PINCH_ENTER_THRESHOLD
        self.exit_threshold = exit_threshold if exit_threshold is not None else config.PINCH_EXIT_THRESHOLD
        self.immediate_release_threshold = config.PINCH_IMMEDIATE_RELEASE_THRESHOLD
        self.enter_debounce = config.PINCH_ENTER_DEBOUNCE_FRAMES
        self.exit_debounce = config.PINCH_EXIT_DEBOUNCE_FRAMES
        self.smoothing = config.PINCH_DISTANCE_SMOOTHING
        
        self.is_pinching = False
        self.enter_counter = 0
        self.exit_counter = 0
        self.smooth_dist = None

    def update(self, points):
        """
        Checks if the hand is in a pinched state based on landmarks, utilizing
        EMA distance smoothing and temporal debouncing for consistency.
        
        Args:
            points: Dictionary containing hand landmark coordinates (wrist, thumb_tip, index_tip, middle_mcp).
            
        Returns:
            is_pinching (bool): True if pinching, False otherwise.
            smooth_distance (float): Calculated smoothed normalized distance.
        """
        if not points:
            # Safely release pinch if hand coordinates are not provided
            self.is_pinching = False
            self.enter_counter = 0
            self.exit_counter = 0
            self.smooth_dist = None
            return False, 0.0
            
        thumb = points["thumb_tip"]
        index = points["index_tip"]
        wrist = points["wrist"]
        middle = points["middle_mcp"]
        
        # Euclidean distance between thumb tip and index tip
        pinch_dist = math.sqrt((thumb[0] - index[0])**2 + (thumb[1] - index[1])**2)
        
        # Reference scale distance between wrist and middle MCP
        scale_dist = math.sqrt((wrist[0] - middle[0])**2 + (wrist[1] - middle[1])**2)
        
        if scale_dist < 0.001:
            scale_dist = 0.001  # Prevent division by zero
            
        # Normalize distance to be invariant to hand depth/distance from camera
        norm_dist = pinch_dist / scale_dist
        
        # Apply Exponential Moving Average (EMA) smoothing to filter out high-frequency noise
        if self.smooth_dist is None:
            self.smooth_dist = norm_dist
        else:
            self.smooth_dist = (self.smoothing * norm_dist) + ((1.0 - self.smoothing) * self.smooth_dist)
            
        # Hysteresis state machine with temporal debouncing
        if self.is_pinching:
            # 1. Immediate release if fingers are clearly separated (raw distance exceeds immediate threshold)
            if norm_dist > self.immediate_release_threshold:
                self.is_pinching = False
                self.exit_counter = 0
                self.smooth_dist = norm_dist  # Reset smoothed distance to raw distance to prevent EMA lag
            # 2. Debounced release for normal exit threshold (handles rotation and tracking jitter)
            elif self.smooth_dist > self.exit_threshold:
                self.exit_counter += 1
                if self.exit_counter >= self.exit_debounce:
                    self.is_pinching = False
                    self.exit_counter = 0
            else:
                self.exit_counter = 0  # Reset counter if distance drops back down
        else:
            # If not pinching, enter pinch state instantly if raw distance drops below enter threshold
            if norm_dist < self.enter_threshold:
                self.is_pinching = True
                self.enter_counter = 0
                self.smooth_dist = norm_dist  # Reset smoothed distance to raw distance
            else:
                self.enter_counter = 0
                
        return self.is_pinching, self.smooth_dist
