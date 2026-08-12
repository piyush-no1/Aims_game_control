import config

class CalibrationManager:
    def __init__(self):
        """
        Initializes the calibration manager. Loads boundaries from the config file
        and sets up smoothing state.
        """
        self.min_x = config.CALIB_MIN_X
        self.max_x = config.CALIB_MAX_X
        self.min_y = config.CALIB_MIN_Y
        self.max_y = config.CALIB_MAX_Y
        
        # State variables for Exponential Moving Average (EMA) smoothing
        self.prev_x = None
        self.prev_y = None

    def reset_smoothing(self):
        """
        Resets the smoothing history. Call this when hand tracking is lost
        to prevent lagging transition effects when hand re-appears.
        """
        self.prev_x = None
        self.prev_y = None

    def calibrate_corner(self, point, corner_name):
        """
        Saves coordinates for a specific workspace boundary corner and persists them.
        
        Args:
            point: Tuple (x, y) representing the normalized index tip position.
            corner_name: 'top_left' or 'bottom_right'.
        """
        x, y = point
        if corner_name == 'top_left':
            self.min_x = x
            self.min_y = y
            print(f"[Calibration] Top-Left set to: ({x:.3f}, {y:.3f})")
        elif corner_name == 'bottom_right':
            self.max_x = x
            self.max_y = y
            print(f"[Calibration] Bottom-Right set to: ({x:.3f}, {y:.3f})")
            
        # Auto-correct bounds order if needed
        if self.min_x > self.max_x:
            self.min_x, self.max_x = self.max_x, self.min_x
        if self.min_y > self.max_y:
            self.min_y, self.max_y = self.max_y, self.min_y
            
        # Persist calibration settings
        config.save_calibration(self.min_x, self.max_x, self.min_y, self.max_y)

    def map_coordinates(self, x_cam, y_cam, screen_width, screen_height, smoothing_factor=None):
        """
        Maps normalized camera coordinates (x_cam, y_cam) to screen coordinates (pixels)
        using calibration bounds and EMA smoothing.
        
        Args:
            x_cam: Mirrored normalized X-coordinate from webcam.
            y_cam: Normalized Y-coordinate from webcam.
            screen_width: Width of screen in pixels.
            screen_height: Height of screen in pixels.
            smoothing_factor: Smoothing parameter (alpha). Defaults to config.SMOOTHING_FACTOR.
            
        Returns:
            (x_screen, y_screen): Mapped coordinates in screen pixels.
        """
        if smoothing_factor is None:
            smoothing_factor = config.SMOOTHING_FACTOR
            
        range_x = self.max_x - self.min_x
        range_y = self.max_y - self.min_y
        
        # Prevent division by zero
        if range_x <= 0.001:
            range_x = 0.001
        if range_y <= 0.001:
            range_y = 0.001
            
        # 1. Normalize against the calibrated zone, then clamp in bounds [0.0, 1.0]
        norm_x = (x_cam - self.min_x) / range_x
        norm_y = (y_cam - self.min_y) / range_y
        
        norm_x = max(0.0, min(1.0, norm_x))
        norm_y = max(0.0, min(1.0, norm_y))
        
        # 2. Scale to full-screen screen coordinates (pixels)
        target_x = norm_x * screen_width
        target_y = norm_y * screen_height
        
        # 3. Apply EMA smoothing
        if self.prev_x is None or self.prev_y is None:
            smooth_x = target_x
            smooth_y = target_y
        else:
            smooth_x = (smoothing_factor * target_x) + ((1.0 - smoothing_factor) * self.prev_x)
            smooth_y = (smoothing_factor * target_y) + ((1.0 - smoothing_factor) * self.prev_y)
            
        # Save historical coordinates
        self.prev_x = smooth_x
        self.prev_y = smooth_y
        
        return int(smooth_x), int(smooth_y)
