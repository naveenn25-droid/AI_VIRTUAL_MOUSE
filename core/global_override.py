class GlobalOverride:
    def __init__(self):
        # These gestures will bypass the application profile completely.
        # Format: Gesture Name -> Target Mode or Action
        self.critical_gestures = {
            "OPEN_PALM": "CLUTCH",
            "FIST": "FIST"
            # Note: We can add calibration gesture here later
        }

    def intercept(self, raw_gesture, swipe_data, zoom_data, scroll_data):
        """
        Returns a global mode string if a critical gesture is active.
        Otherwise returns None.
        """
        if raw_gesture in self.critical_gestures:
            return self.critical_gestures[raw_gesture]
            
        return None
