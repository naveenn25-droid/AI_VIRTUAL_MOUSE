import time
import core.config as config

class AirTapEngine:
    def __init__(self):
        self.state = "IDLE"
        self.pinch_start_time = 0
        self.last_click_time = 0
        
        # History for velocity calculation: list of (time, distance)
        self.history = []
        
        # UI State
        self.visual_status = "IDLE" 
        self.visual_status_time = 0

    def update(self, is_valid_mode, normalized_distance, hand_velocity):
        """
        Processes the dynamic Air Tap (Left Click).
        Must be in a valid mode to start.
        Returns visual_status ("IDLE", "PINCHED", "CLICKED").
        Note: Execution (pyautogui) is now handled by the Arbitrator/ModeManager.
        """
        current_time = time.time()
        
        # Maintain history (keep last 0.1 seconds)
        self.history.append((current_time, normalized_distance))
        self.history = [h for h in self.history if current_time - h[0] <= 0.1]
        
        # Calculate pinch velocity (distance / second)
        pinch_velocity = 0.0
        if len(self.history) >= 2:
            dt = self.history[-1][0] - self.history[0][0]
            dd = self.history[-1][1] - self.history[0][1]
            if dt > 0:
                pinch_velocity = dd / dt

        # 1. Update UI Status Timeout
        if self.visual_status == "CLICKED" and (current_time - self.visual_status_time > config.AIR_TAP_VISUAL_TIMEOUT):
            self.visual_status = "IDLE"

        # Cooldown check
        if self.state == "COOLDOWN":
            if current_time - self.last_click_time > config.AIR_TAP_COOLDOWN:
                self.state = "IDLE"
            return self.visual_status

        is_pinched = (normalized_distance < config.AIR_TAP_PINCH_THRESHOLD)
        is_released = (normalized_distance > config.AIR_TAP_RELEASE_THRESHOLD)

        if self.state == "IDLE":
            # State check: Must cross the pinch threshold
            if is_pinched and is_valid_mode:
                self.state = "PINCHED"
                self.pinch_start_time = current_time
                self.visual_status = "PINCHED"
        
        elif self.state == "PINCHED":
            duration = current_time - self.pinch_start_time
            
            # If held too long, abort the tap (it's likely a static drag)
            if duration > config.AIR_TAP_MAX_DURATION:
                self.state = "IDLE"
                self.visual_status = "IDLE"
                
            elif is_released:
                # Valid tap!
                self.last_click_time = current_time
                self.state = "COOLDOWN"
                self.visual_status = "CLICKED"
                self.visual_status_time = current_time

        return self.visual_status

    def execute(self):
        import pyautogui
        pyautogui.click()

    def reset(self):
        self.state = "IDLE"
        self.history.clear()
        if self.visual_status != "CLICKED":
            self.visual_status = "IDLE"
