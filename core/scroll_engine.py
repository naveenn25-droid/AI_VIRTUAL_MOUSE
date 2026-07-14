import math
import core.config as config

class ScrollEngine:
    def __init__(self):
        self.prev_y = None

    def reset(self):
        """Called when exiting scroll mode to prevent jumps."""
        self.prev_y = None

    def update(self, raw_y):
        """
        Calculates vertical scrolling with an adaptive acceleration curve
        similar to a precision touchpad.
        """
        if self.prev_y is None:
            self.prev_y = raw_y
            return 0
            
        raw_dy = raw_y - self.prev_y
        self.prev_y = raw_y
        
        # Dead Zone (prevent tiny hand tremors from scrolling)
        if abs(raw_dy) < config.SCROLL_DEAD_ZONE:
            return 0
            
        # Adaptive Acceleration Curve
        velocity = abs(raw_dy)
        velocity_factor = velocity * 100.0
        accel_multiplier = 1.0 + (velocity_factor ** config.SCROLL_ACCELERATION_EXPONENT)
        
        # Calculate scroll delta
        scroll_delta = raw_dy * config.SCROLL_BASE_SENSITIVITY * accel_multiplier
        
        # PyAutoGUI Scroll Mapping
        # MediaPipe Y: 0 is top, 1 is bottom. Moving hand DOWN = positive raw_dy
        # Windows Scroll: Negative value scrolls DOWN.
        # So moving hand DOWN -> positive raw_dy -> negative scroll.
        final_scroll = int(-scroll_delta)
        
        final_scroll = int(-scroll_delta)
        return final_scroll
