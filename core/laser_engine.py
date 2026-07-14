import pyautogui
import numpy as np
from filterpy.kalman import KalmanFilter
import time
import math
import core.config_profiles as config_profiles

class LaserEngine:
    def __init__(self):
        self.last_move_time = time.time()
        self.last_x = None
        self.last_y = None
        
        self.opacity = 1.0
        
    def reset(self):
        self.last_x = None
        self.last_y = None
        self.opacity = 0.0

    def update(self, cursor_x, cursor_y):
        """
        Takes the OS cursor coordinates (which are already smoothed by CursorEngine).
        Handles the 2-second Idle Fade logic.
        Returns (x, y, opacity) for the LaserOverlayManager.
        """
        current_time = time.time()
        
        # Check for movement
        if self.last_x is not None and self.last_y is not None:
            dist = math.hypot(cursor_x - self.last_x, cursor_y - self.last_y)
            if dist > 3.0: # 3 pixels threshold for movement
                self.last_move_time = current_time
        else:
            self.last_move_time = current_time
            
        self.last_x = cursor_x
        self.last_y = cursor_y
        
        idle_time = current_time - self.last_move_time
        
        if idle_time > 2.0:
            # Fade out
            self.opacity = max(0.0, self.opacity - 0.05)
        else:
            # Fade in
            self.opacity = min(1.0, self.opacity + 0.1)
            
        return cursor_x, cursor_y, self.opacity
