import time
import pyautogui
import core.config as config

class DragEngine:
    def __init__(self):
        self.buffer = []
        self.state = "IDLE"  # "IDLE", "DRAGGING", "COOLDOWN"
        self.last_release_time = 0
        
        self.visual_status = "IDLE"

    def update(self, is_valid_mode, normalized_distance, velocity):
        """
        Processes the strict Drag state machine.
        Must be in a valid mode to start dragging.
        Returns the visual_status for the HUD and arbitration.
        Mode Manager or Arbitrator should call `start_drag` and `stop_drag` 
        to actually execute pyautogui commands, preventing conflicts.
        """
        current_time = time.time()
        
        if self.state == "COOLDOWN":
            if current_time - self.last_release_time > config.DRAG_COOLDOWN:
                self.state = "IDLE"
            return self.visual_status

        is_pinched = (normalized_distance < config.DRAG_PINCH_THRESHOLD)
        is_released = (normalized_distance > config.DRAG_RELEASE_THRESHOLD)

        if self.state == "IDLE":
            self.buffer.append(is_pinched)
            if len(self.buffer) > config.DRAG_MIN_FRAMES:
                self.buffer.pop(0)

            confidence = sum(self.buffer) / len(self.buffer) if len(self.buffer) > 0 else 0

            # Only allow starting a drag from a valid mode
            if is_valid_mode:
                if len(self.buffer) == config.DRAG_MIN_FRAMES and confidence >= config.DRAG_CONFIDENCE:
                    if velocity < config.DRAG_MAX_HAND_VELOCITY:
                        # We don't execute pyautogui here anymore, we just change state
                        # The Arbitrator / ModeManager will execute it.
                        self.state = "DRAGGING"
                        self.visual_status = "DRAGGING"
                        self.buffer.clear()
        
        elif self.state == "DRAGGING":
            # If the user releases the pinch
            if is_released:
                self.state = "COOLDOWN"
                self.visual_status = "IDLE"
                self.last_release_time = current_time

        return self.visual_status

    def execute_start(self):
        pyautogui.mouseDown()
        
    def execute_stop(self):
        pyautogui.mouseUp()

    def reset(self):
        if self.state == "DRAGGING":
            self.execute_stop()
        self.state = "IDLE"
        self.visual_status = "IDLE"
