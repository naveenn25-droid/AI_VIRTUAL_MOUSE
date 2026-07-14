import time
import math

class SwipeEngine:
    def __init__(self):
        self.history = []
        self.max_history = 10 # Frames to keep

    def update(self, raw_gesture, anchor_x, anchor_y):
        """
        Detects dynamic swipes.
        Returns None if no swipe, else dict with details.
        """
        current_time = time.time()
        
        self.history.append((current_time, anchor_x, anchor_y))
        if len(self.history) > self.max_history:
            self.history.pop(0)
            
        if len(self.history) < 5:
            return None
            
        # Only evaluate swipes when hand is open or pointing
        if raw_gesture not in ["OPEN_PALM", "INDEX_POINT"]:
            return None

        # Check start and end
        t1, x1, y1 = self.history[0]
        t2, x2, y2 = self.history[-1]
        
        dt = t2 - t1
        dx = x2 - x1
        dy = y2 - y1
        
        if dt <= 0:
            return None
            
        # Velocity in camera normalized coordinates per second
        vx = dx / dt
        vy = dy / dt
        velocity = math.sqrt(vx**2 + vy**2)
        
        # We need a fast movement to trigger a swipe
        SWIPE_VELOCITY_THRESHOLD = 2.0
        
        if velocity > SWIPE_VELOCITY_THRESHOLD:
            # Determine direction
            angle = math.degrees(math.atan2(-dy, dx)) # -dy because y is inverted in screen coords
            
            # Very basic direction matching
            if -45 <= angle <= 45:
                direction = "SWIPE_RIGHT"
            elif 135 <= angle <= 180 or -180 <= angle <= -135:
                direction = "SWIPE_LEFT"
            elif 45 < angle < 135:
                direction = "SWIPE_UP"
            else:
                direction = "SWIPE_DOWN"
                
            # Compute confidence based on straightness of the line
            # (Just a mockup confidence for now)
            confidence = min(1.0, velocity / 5.0)
            
            # Clear history so we don't trigger multiple times
            self.history.clear()
            
            return {
                "direction": direction,
                "confidence": confidence,
                "velocity": velocity,
                "duration": dt * 1000 # ms
            }
            
        return None
