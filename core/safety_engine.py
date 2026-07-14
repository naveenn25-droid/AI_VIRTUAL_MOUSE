import time
import core.config as config

class SafetyEngine:
    def __init__(self):
        self.gesture_buffer = []
        self.confirmed_gesture = "UNKNOWN"
        self.last_action_time = 0

    def can_trigger_action(self):
        """Checks if the global cooldown has expired for discrete actions like Clicks."""
        if time.time() - self.last_action_time > config.ACTION_COOLDOWN:
            return True
        return False

    def register_action(self):
        """Called when a discrete action is fired to engage the cooldown."""
        self.last_action_time = time.time()

    def update(self, raw_gesture):
        """
        Takes the raw gesture for the current frame, adds it to the buffer,
        and returns the Confirmed gesture if it meets the confidence threshold.
        """
        # 1. Add to buffer
        self.gesture_buffer.append(raw_gesture)
        if len(self.gesture_buffer) > config.SAFETY_BUFFER_SIZE:
            self.gesture_buffer.pop(0)
            
        # 2. Check confidence
        if len(self.gesture_buffer) == config.SAFETY_BUFFER_SIZE:
            # Check the most common gesture in the buffer
            most_common_gesture = max(set(self.gesture_buffer), key=self.gesture_buffer.count)
            count = self.gesture_buffer.count(most_common_gesture)
            confidence = count / float(config.SAFETY_BUFFER_SIZE)
            
            if confidence >= config.CONFIDENCE_THRESHOLD:
                self.confirmed_gesture = most_common_gesture
            else:
                # Transitional state - no single gesture dominates the buffer
                self.confirmed_gesture = "TRANSITIONAL"
        else:
            self.confirmed_gesture = "BUFFERING"
            
        return self.confirmed_gesture
