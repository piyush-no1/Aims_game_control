import cv2
import threading
import time
import config

class ThreadedCameraStream:
    def __init__(self, src=0, width=640, height=480, use_dshow=True, force_mjpg=True):
        """
        Initializes the threaded camera stream.
        Tries to use DirectShow on Windows for faster initialization and higher frame rates.
        """
        self.src = src
        self.width = width
        self.height = height
        self.use_dshow = use_dshow
        self.force_mjpg = force_mjpg
        
        # Open camera
        if self.use_dshow:
            # cv2.CAP_DSHOW is optimized for Windows
            self.stream = cv2.VideoCapture(self.src, cv2.CAP_DSHOW)
        else:
            self.stream = cv2.VideoCapture(self.src)
            
        if not self.stream.isOpened() and self.use_dshow:
            print("[ThreadedCameraStream] DirectShow failed to open. Falling back to default backend...")
            self.stream = cv2.VideoCapture(self.src)
            
        if not self.stream.isOpened():
            print(f"[ThreadedCameraStream] Error: Could not open camera {self.src}")
            self.grabbed = False
            self.frame = None
            self.started = False
            return
            
        # Set frame dimensions
        self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        # Force MJPG codec if requested
        if self.force_mjpg:
            self.stream.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            
        # Set buffer size to 1 to reduce latency/lag
        self.stream.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Read the first frame
        self.grabbed, self.frame = self.stream.read()
        
        self.started = False
        self.read_lock = threading.Lock()

    def start(self):
        if not self.stream.isOpened():
            return self
        if self.started:
            return self
        self.started = True
        self.thread = threading.Thread(target=self.update, args=())
        self.thread.daemon = True
        self.thread.start()
        print("[ThreadedCameraStream] Camera capture thread started.")
        return self

    def update(self):
        while self.started:
            grabbed, frame = self.stream.read()
            if grabbed:
                with self.read_lock:
                    self.grabbed = grabbed
                    self.frame = frame
            else:
                # Avoid high CPU utilization in case of temporary read failures
                time.sleep(0.005)

    def read(self):
        with self.read_lock:
            grabbed = self.grabbed
            frame = self.frame.copy() if self.frame is not None else None
        return grabbed, frame

    def is_opened(self):
        return self.stream.isOpened()

    def stop(self):
        self.started = False
        if hasattr(self, 'thread') and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        self.stream.release()
        print("[ThreadedCameraStream] Camera stream stopped and released.")
