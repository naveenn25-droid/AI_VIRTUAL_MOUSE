import time
import core.config as config

class RightClickEngine:
    def __init__(self):
        self.buffer = []
        self.last_click_time = 0
        self.locked = False
        self.is_paused = False
        
        from core.event_bus import bus
        bus.subscribe("PRESENTATION_MODE_ENTER", lambda _: self.pause())
        bus.subscribe("PRESENTATION_MODE_EXIT", lambda _: self.resume())
        
        # UI State
        self.visual_status = "IDLE" # "IDLE", "DETECTING", "CONFIRMED"
        self.visual_status_time = 0
        
    def pause(self):
        self.is_paused = True
        
    def resume(self):
        self.is_paused = False

    def update(self, raw_gesture, current_mode, velocity):
        """
        Processes the right click gesture through a highly strict validation pipeline.
        Must be in Cursor Mode.
        Returns the visual_status ("IDLE", "DETECTING", "CONFIRMED") for the HUD.
        """
        if self.is_paused:
            return "IDLE"
            
        current_time = time.time()
        
        # 1. Update UI Status Timeout
        if self.visual_status == "CONFIRMED" and (current_time - self.visual_status_time > config.RIGHT_CLICK_VISUAL_TIMEOUT):
            self.visual_status = "IDLE"

        # Only allow detection if we are in moving mouse mode (Cursor Mode)
        # However, the gesture recognition will output PINCH_RING instead of INDEX_POINT.
        # We enforce that the system must not be in Zoom, Scroll, or Drag state.
        # This is handled externally, but we will accept the raw_gesture.
        is_pinch = (raw_gesture == "PINCH_RING")
        
        # 2. Update Buffer
        self.buffer.append(is_pinch)
        if len(self.buffer) > config.RIGHT_CLICK_MIN_FRAMES:
            self.buffer.pop(0)

        # 3. Calculate Confidence
        confidence = sum(self.buffer) / len(self.buffer) if len(self.buffer) > 0 else 0

        # 4. Handle Lock Release
        # If the user stops pinching (confidence drops), we unlock.
        if confidence < 0.2: 
            self.locked = False

        # 5. Evaluate State Machine
        if confidence > 0.5:
            if self.visual_status != "CONFIRMED":
                self.visual_status = "DETECTING"
                
            # If buffer is full and confidence meets the strict threshold
            if len(self.buffer) == config.RIGHT_CLICK_MIN_FRAMES and confidence >= config.RIGHT_CLICK_CONFIDENCE:
                if not self.locked and (current_time - self.last_click_time > config.RIGHT_CLICK_COOLDOWN):
                    if velocity < config.MAX_HAND_VELOCITY_FOR_CLICK:
                        # Ensure we are in a valid mode (Cursor Mode)
                        if current_mode == "Cursor":
                            self.locked = True
                            self.last_click_time = current_time
                            self.visual_status = "CONFIRMED"
                            self.visual_status_time = current_time
                            return "CLICKED" # Signal the click event
        else:
            if self.visual_status == "DETECTING":
                self.visual_status = "IDLE"
                
        return self.visual_status
