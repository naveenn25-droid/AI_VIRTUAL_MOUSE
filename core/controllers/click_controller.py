import time
import core.config as config
from core.event_bus import bus
from core.gesture_lock import gesture_lock
from core.effect_types import EffectEvent, EffectType

class ClickController:
    def __init__(self):
        self.last_double_click = 0
        self.last_right_click = 0
        
        self.ring_pinched = False
        self.middle_pinched = False
        self.is_paused = False
        
        bus.subscribe("PRESENTATION_MODE_ENTER", lambda _: self.pause())
        bus.subscribe("PRESENTATION_MODE_EXIT", lambda _: self.resume())
        
    def pause(self):
        self.is_paused = True
        self.ring_pinched = False
        self.middle_pinched = False
        
    def resume(self):
        self.is_paused = False
        
    def update(self, gesture, hand_landmarks, dt):
        if self.is_paused:
            return
            
        current_time = time.time()
        
        # If globally locked by DRAG or SCROLL, ignore
        if gesture_lock.is_locked():
            return
            
        # Middle Pinch -> Double Click
        is_middle = (gesture == "PINCH_MIDDLE")
        if is_middle and not self.middle_pinched:
            self.middle_pinched = True
            if current_time - self.last_double_click > config.CLICK_DOUBLE_COOLDOWN:
                self.last_double_click = current_time
                bus.emit("GESTURE_DOUBLE_CLICK", {})
                bus.emit("SHOW_EFFECT", EffectEvent(EffectType.DOUBLE_CLICK, position=(hand_landmarks[8].x, hand_landmarks[8].y)))
        elif not is_middle:
            self.middle_pinched = False
            
        # Ring Pinch -> Right Click
        is_ring = (gesture == "PINCH_RING")
        if is_ring and not self.ring_pinched:
            self.ring_pinched = True
            if current_time - self.last_right_click > config.CLICK_RIGHT_COOLDOWN:
                self.last_right_click = current_time
                bus.emit("GESTURE_RIGHT_CLICK", {})
                bus.emit("SHOW_EFFECT", EffectEvent(EffectType.RIGHT_CLICK, position=(hand_landmarks[8].x, hand_landmarks[8].y)))
        elif not is_ring:
            self.ring_pinched = False
