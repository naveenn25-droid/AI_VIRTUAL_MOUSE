import core.config as config

class GestureConfidenceGate:
    def __init__(self):
        self.history = []
        self.last_confident_gesture = "UNKNOWN"
        
    def update(self, raw_gesture):
        self.history.append(raw_gesture)
        if len(self.history) > config.CONFIDENCE_GATE_FRAMES:
            self.history.pop(0)
            
        if len(self.history) == config.CONFIDENCE_GATE_FRAMES:
            if all(g == raw_gesture for g in self.history):
                self.last_confident_gesture = raw_gesture
                return raw_gesture
                
        # Fallback to the last known stable gesture, or UNKNOWN if none
        # But if the current gesture is UNKNOWN (e.g. hand lost), we should immediately return UNKNOWN
        # so tracking stops jumping.
        if raw_gesture == "UNKNOWN":
            self.history.clear()
            self.last_confident_gesture = "UNKNOWN"
            return "UNKNOWN"
            
        return self.last_confident_gesture
