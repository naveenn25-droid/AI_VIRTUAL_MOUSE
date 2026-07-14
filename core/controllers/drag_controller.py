import time
import core.config as config
from core.event_bus import bus
from core.gesture_lock import gesture_lock
from core.effect_types import EffectEvent, EffectType

class DragController:
    def __init__(self):
        self.pinch_start_time = 0
        self.is_pinching = False
        self.has_drag_started = False
        self.last_left_click = 0
        self.drag_hold_threshold = 0.15  # 150ms hold to become a drag instead of a click
        self.is_paused = False
        self.last_transition = 0
        
        from core.event_bus import bus
        bus.subscribe("PRESENTATION_MODE_ENTER", lambda _: self.pause())
        bus.subscribe("PRESENTATION_MODE_EXIT", lambda _: self.resume())
        
    def pause(self):
        self.is_paused = True
        self.is_pinching = False
        if self.has_drag_started:
            if gesture_lock.release("DRAG"):
                bus.emit("GESTURE_DRAG_END", {})
            self.has_drag_started = False
        
    def resume(self):
        self.is_paused = False

    def update(self, gesture, hand_landmarks, dt):
        if self.is_paused:
            return
        current_time = time.time()
        
        is_index_pinch = (gesture == "PINCH_INDEX")
        
        if is_index_pinch:
            if not self.is_pinching:
                # Just started pinching
                self.is_pinching = True
                self.pinch_start_time = current_time
                self.has_drag_started = False
            else:
                # Holding pinch
                hold_duration = current_time - self.pinch_start_time
                
                if hold_duration > self.drag_hold_threshold and not self.has_drag_started:
                    # Upgrade to DRAG
                    if gesture_lock.acquire("DRAG"):
                        self.has_drag_started = True
                        bus.emit("GESTURE_DRAG_START", {})
                        bus.emit("SHOW_EFFECT", EffectEvent(EffectType.DRAG_START, position=(hand_landmarks[8].x, hand_landmarks[8].y)))
        else:
            if self.is_pinching:
                # Released pinch
                self.is_pinching = False
                hold_duration = current_time - self.pinch_start_time
                
                if self.has_drag_started:
                    # End the drag
                    if gesture_lock.release("DRAG"):
                        bus.emit("GESTURE_DRAG_END", {})
                        if hand_landmarks:
                            bus.emit("SHOW_EFFECT", EffectEvent(EffectType.DRAG_END, position=(hand_landmarks[8].x, hand_landmarks[8].y)))
                    self.has_drag_started = False
                else:
                    # It was a short pinch -> Air Tap (Left Click)
                    # We must not be locked by something else (like SCROLL)
                    if not gesture_lock.is_locked():
                        if current_time - self.last_left_click > config.CLICK_LEFT_COOLDOWN:
                            self.last_left_click = current_time
                            bus.emit("GESTURE_LEFT_CLICK", {})
                            if hand_landmarks:
                                bus.emit("SHOW_EFFECT", EffectEvent(EffectType.LEFT_CLICK, position=(hand_landmarks[8].x, hand_landmarks[8].y)))
