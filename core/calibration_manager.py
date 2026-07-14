import json
import os
import core.config as config

class CalibrationManager:
    def __init__(self, filename="calibration.json"):
        self.filename = os.path.join(os.path.dirname(os.path.dirname(__file__)), filename)
        
        # Default fallback boundaries
        self.min_x = config.ACTIVE_LEFT_MARGIN
        self.max_x = config.ACTIVE_RIGHT_MARGIN
        self.min_y = config.ACTIVE_TOP_MARGIN
        self.max_y = config.ACTIVE_BOTTOM_MARGIN
        
        self.load_calibration()
        
    def reset_calibration(self):
        """Resets the boundaries to prepare for a new calibration phase."""
        # Initialize inverted so they get immediately overwritten by the first point
        self.min_x = 1.0
        self.max_x = 0.0
        self.min_y = 1.0
        self.max_y = 0.0
        
    def add_calibration_point(self, x, y):
        """Expands the bounding box to include the given point."""
        self.min_x = min(self.min_x, x)
        self.max_x = max(self.max_x, x)
        self.min_y = min(self.min_y, y)
        self.max_y = max(self.max_y, y)
        
    def ensure_minimum_range(self):
        """Prevents the bounding box from being inverted or a tiny point."""
        # If inverted (meaning no hands were detected during calibration), reset to defaults
        if self.min_x >= self.max_x or self.min_y >= self.max_y:
            self.min_x = config.ACTIVE_LEFT_MARGIN
            self.max_x = config.ACTIVE_RIGHT_MARGIN
            self.min_y = config.ACTIVE_TOP_MARGIN
            self.max_y = config.ACTIVE_BOTTOM_MARGIN
            return
            
        if self.max_x - self.min_x < 0.2:
            self.min_x -= 0.1
            self.max_x += 0.1
        if self.max_y - self.min_y < 0.2:
            self.min_y -= 0.1
            self.max_y += 0.1
            
        self.min_x = max(0.0, self.min_x)
        self.max_x = min(1.0, self.max_x)
        self.min_y = max(0.0, self.min_y)
        self.max_y = min(1.0, self.max_y)
        
    def check_adaptive_expansion(self, x, y):
        """
        If the point is slightly outside the current calibrated range (e.g. 5%),
        expand the range silently so the system self-corrects.
        """
        tolerance = 0.05  # 5%
        
        box_w = self.max_x - self.min_x
        box_h = self.max_y - self.min_y
        
        if x < self.min_x and (self.min_x - x) < (box_w * tolerance):
            self.min_x = max(0.0, x)
        if x > self.max_x and (x - self.max_x) < (box_w * tolerance):
            self.max_x = min(1.0, x)
            
        if y < self.min_y and (self.min_y - y) < (box_h * tolerance):
            self.min_y = max(0.0, y)
        if y > self.max_y and (y - self.max_y) < (box_h * tolerance):
            self.max_y = min(1.0, y)
            
        # We don't save immediately on adaptive expansion to avoid excessive disk I/O,
        # but the boundaries are updated in memory.
        
    def save_calibration(self):
        """Saves current boundaries to disk."""
        self.ensure_minimum_range()
        data = {
            "min_x": self.min_x,
            "max_x": self.max_x,
            "min_y": self.min_y,
            "max_y": self.max_y
        }
        with open(self.filename, 'w') as f:
            json.dump(data, f)
            
    def load_calibration(self):
        """Loads boundaries from disk if they exist."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    self.min_x = data.get("min_x", self.min_x)
                    self.max_x = data.get("max_x", self.max_x)
                    self.min_y = data.get("min_y", self.min_y)
                    self.max_y = data.get("max_y", self.max_y)
            except Exception as e:
                print(f"Failed to load calibration: {e}")
