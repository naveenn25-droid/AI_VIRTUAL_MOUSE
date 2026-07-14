class GestureArbitrator:
    def __init__(self):
        pass

    def evaluate(self, air_tap_status, drag_status, rclick_status, zoom_data, scroll_data, swipe_data, is_clutch, is_fist, is_double_click):
        """
        Determines the highest priority gesture intent.
        Returns the winning gesture name (e.g. "DRAG", "AIR_TAP", "SWIPE_LEFT")
        """
        if is_clutch: return "OPEN_PALM"
        if is_fist: return "FIST"
        
        # If right click is evaluating or confirmed
        if rclick_status != "IDLE": return "RIGHT_CLICK"
        
        # If dragging is active
        if drag_status == "DRAGGING": return "DRAG"
        
        # Swipes have high priority if detected
        if swipe_data:
            return swipe_data["direction"]
            
        if zoom_data and zoom_data.get('active'): return "ZOOM"
        if scroll_data and scroll_data.get('active'): return "SCROLL"
        
        if is_double_click: return "DOUBLE_CLICK"
        
        if air_tap_status == "CLICKED": return "AIR_TAP"
        if air_tap_status == "PINCHED": return "PINCH_INDEX"
        
        return "CURSOR"


class ModeManager:
    def __init__(self):
        self.current_mode = "CURSOR"
        
    def update(self, intended_gesture):
        """
        Updates the active mode (state) based on the intended gesture.
        Returns the active mode.
        """
        # State Transitions
        if self.current_mode == "DRAG":
            # We only exit drag if the gesture is no longer DRAG
            if intended_gesture != "DRAG":
                self.current_mode = "CURSOR"
        
        if intended_gesture == "DRAG" and self.current_mode != "DRAG":
            self.current_mode = "DRAG"
            
        # These gestures change the continuous mode
        if intended_gesture in ["OPEN_PALM", "FIST", "ZOOM", "SCROLL", "RIGHT_CLICK"]:
            self.current_mode = intended_gesture
        # Discrete gestures (AIR_TAP, SWIPES, DOUBLE_CLICK) don't lock us out of CURSOR mode permanently
        elif intended_gesture not in ["DRAG"]:
            self.current_mode = "CURSOR"
            
        return self.current_mode
