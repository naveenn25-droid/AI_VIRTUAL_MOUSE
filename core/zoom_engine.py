import math
import core.config as config

class ZoomEngine:
    def __init__(self):
        self.initial_distance = None
        self.prev_distance = None

    def reset(self):
        """Called when exiting zoom mode."""
        self.initial_distance = None
        self.prev_distance = None

    def update(self, current_distance):
        """
        Calculates relative zoom using the delta from the previous frame.
        Applies adaptive acceleration.
        Returns the final_zoom value.
        """
        if self.initial_distance is None:
            self.initial_distance = current_distance
            self.prev_distance = current_distance
            return 0
            
        raw_delta = current_distance - self.prev_distance
        self.prev_distance = current_distance
        
        # Dead Zone (prevent tiny hand tremors from zooming)
        if abs(raw_delta) < config.ZOOM_DEAD_ZONE:
            return 0
            
        # Adaptive Acceleration Curve
        velocity = abs(raw_delta)
        velocity_factor = velocity * 100.0
        accel_multiplier = 1.0 + (velocity_factor ** config.ZOOM_ACCELERATION_EXPONENT)
        
        # Calculate zoom delta
        # Distance increasing = positive delta = Zoom In = positive scroll
        # Distance decreasing = negative delta = Zoom Out = negative scroll
        zoom_delta = raw_delta * config.ZOOM_BASE_SENSITIVITY * accel_multiplier
        final_zoom = int(zoom_delta)
        
        return final_zoom
