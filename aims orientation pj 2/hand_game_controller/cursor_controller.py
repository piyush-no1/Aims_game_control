import ctypes

# Windows Virtual Key / Mouse Event Constants
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004

class CursorController:
    def __init__(self):
        """
        Initializes the Windows cursor controller.
        Retrieves screen dimensions and sets initial mouse state.
        """
        self.user32 = ctypes.windll.user32
        
        # Get screen width and height in pixels
        self.screen_width = self.user32.GetSystemMetrics(0)
        self.screen_height = self.user32.GetSystemMetrics(1)
        
        self.mouse_pressed = False
        print(f"[CursorController] Screen Dimensions: {self.screen_width}x{self.screen_height}")

    def move_to(self, x, y):
        """
        Moves the mouse cursor to absolute screen coordinates (x, y) in pixels.
        Coordinates are clamped to the screen boundaries.
        """
        clamped_x = max(0, min(int(x), self.screen_width - 1))
        clamped_y = max(0, min(int(y), self.screen_height - 1))
        
        # Instant mouse pointer positioning via user32.dll
        self.user32.SetCursorPos(clamped_x, clamped_y)

    def press(self):
        """
        Triggers a mouse-down (left-click hold) event.
        """
        if not self.mouse_pressed:
            self.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            self.mouse_pressed = True

    def release(self):
        """
        Triggers a mouse-up (left-click release) event.
        """
        if self.mouse_pressed:
            self.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            self.mouse_pressed = False

    def cleanup(self):
        """
        Ensures that the mouse button is released, preventing virtual click-lock issues
        if tracking is suddenly lost.
        """
        if self.mouse_pressed:
            self.release()
