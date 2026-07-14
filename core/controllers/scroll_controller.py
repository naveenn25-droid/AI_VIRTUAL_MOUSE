import time
import core.config as config
from core.event_bus import bus
from core.gesture_lock import gesture_lock
from core.effect_types import EffectEvent, EffectType

class ScrollController:
    def __init__(self):
        self.state = "IDLE"
        self.is_paused = False
        self.is_scrolling = False
        self.anchor_y = None
        self.last_time = 0
        self.smoothed_velocity = 0.0
        
        bus.subscribe("PRESENTATION_MODE_ENTER", lambda _: self.pause())
        bus.subscribe("PRESENTATION_MODE_EXIT", lambda _: self.resume())
        
    def pause(self):
        self.is_paused = True
        if self.is_scrolling:
            self.is_scrolling = False
            gesture_lock.release("SCROLL")
            self.smoothed_velocity = 0.0
        
    def resume(self):
        self.is_paused = False

    def update(self, gesture, hand_landmarks, dt):
        if self.is_paused:
            return
        is_two_fingers = (gesture == "TWO_FINGERS")
        
        if is_two_fingers:
            # Need to get current Y position. Index finger tip is a good reference.
            current_y = hand_landmarks[8].y
            
            if not self.is_scrolling:
                # Start scrolling
                if gesture_lock.acquire("SCROLL"):
                    self.is_scrolling = True
                    self.anchor_y = current_y
                    self.last_time = time.time()
                    self.smoothed_velocity = 0.0
            else:
                # Continuing scroll
                current_time = time.time()
                frame_dt = max(current_time - self.last_time, 0.01)
                self.last_time = current_time
                
                # Calculate delta in screen space (approximate)
                # Y goes down from 0 to 1
                delta_y = current_y - self.anchor_y
                
                # To calculate velocity, we look at the change in Y per second
                raw_velocity = delta_y / frame_dt
                
                # Low pass filter the velocity to prevent jagged scrolling
                alpha = config.SCROLL_LOW_PASS_ALPHA
                self.smoothed_velocity = (self.smoothed_velocity * (1.0 - alpha)) + (raw_velocity * alpha)
                
                # Only trigger scroll if delta exceeds the deadzone
                # We can map delta_y * Screen Height (approx 1080) to get pixels
                pixel_delta = abs(delta_y * 1080)
                
                if pixel_delta > config.SCROLL_DEADZONE_PX:
                    # Velocity-based scroll amount
                    scroll_amount = int(self.smoothed_velocity * config.SCROLL_SENSITIVITY)
                    
                    # Clamp max speed
                    scroll_amount = max(-config.SCROLL_MAX_SPEED, min(scroll_amount, config.SCROLL_MAX_SPEED))
                    
                    if abs(scroll_amount) > 0:
                        # PyAutoGUI scroll: positive is up, negative is down.
                        # Since MediaPipe Y is 0 at top and 1 at bottom, moving hand DOWN means delta_y is positive.
                        # Let's emit the raw scroll amount, Execution Layer handles direction.
                        bus.emit("GESTURE_SCROLL", {"scroll_amount": -scroll_amount})
                        
                        # Emit Visual Effect
                        if hand_landmarks:
                            bus.emit("SHOW_EFFECT", EffectEvent(
                                type=EffectType.SCROLL,
                                position=(hand_landmarks[8].x, hand_landmarks[8].y),
                                data={"velocity": raw_velocity}
                            ))
                        
                        # Reset anchor so we don't infinitely accelerate
                        self.anchor_y = current_y
        else:
            if self.is_scrolling:
                self.is_scrolling = False
                gesture_lock.release("SCROLL")
                self.smoothed_velocity = 0.0
