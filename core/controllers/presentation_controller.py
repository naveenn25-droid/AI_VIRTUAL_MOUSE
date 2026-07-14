import time
import math
import core.config as config
from core.event_bus import bus
from core.session_manager import session
from core.gesture_lock import gesture_lock
from core.effect_types import EffectEvent, EffectType

class PresentationController:
    def __init__(self):
        from core.swipe_engine import SwipeEngine
        self.swipe_engine = SwipeEngine()
        
        # States: NORMAL, DETECTING_ENTER, ACTIVE, DETECTING_EXIT, COOLDOWN
        self.state = "NORMAL"
        session.presentation_state = "NORMAL"
        
        # Continuous Progress Tracking
        self.elapsed_hold_time = 0.0
        self.invalid_frames = 0
        
        self.last_transition_time = 0
        self.last_x = None
        self.last_y = None
        self.require_release = False
        
        # Navigation states
        self.last_next_slide = 0
        self.last_prev_slide = 0
        self.last_click = 0
        self.open_palm_start = 0

    def start_detection(self, target_state):
        self.state = target_state
        session.presentation_state = target_state
        self.elapsed_hold_time = 0.0
        self.invalid_frames = 0
        session.presentation_progress = 0.0
        bus.emit(f"PRESENTATION_{'ENTERING' if target_state == 'DETECTING_ENTER' else 'EXITING'}", {})
        
    def cancel_detection(self, reset_state):
        self.state = reset_state
        session.presentation_state = reset_state
        self.elapsed_hold_time = 0.0
        self.invalid_frames = 0
        session.presentation_progress = 0.0
        bus.emit("PRESENTATION_CANCELLED", {})

    def update(self, gesture, hand_landmarks, dt):
        current_time = time.time()
        
        # 1. Wrist Velocity Tracking
        if not hand_landmarks:
            raw_velocity = 0.0
            self.last_x = None
            self.last_y = None
        else:
            wrist = hand_landmarks[0]
            if self.last_x is not None:
                raw_velocity = math.hypot(wrist.x - self.last_x, wrist.y - self.last_y) / max(dt, 0.01)
            else:
                raw_velocity = 0.0
            self.last_x = wrist.x
            self.last_y = wrist.y
        
        is_stable = raw_velocity < config.PRESENTATION_MAX_WRIST_VELOCITY and not gesture_lock.is_locked()
        
        # 2. State Machine Overrides
        if gesture == "UNKNOWN":
            self.require_release = False
            
        if self.state == "COOLDOWN":
            if current_time - self.last_transition_time >= config.PRESENTATION_COOLDOWN_TIME:
                self.state = "NORMAL" if not session.presentation_mode else "ACTIVE"
                session.presentation_state = self.state
            return
            
        # 3. Hard Reset on Any Conflicting Gesture
        is_target_gesture = False
        if self.state == "NORMAL" or self.state == "DETECTING_ENTER":
            is_target_gesture = (gesture == "THUMBS_UP")
        elif self.state == "ACTIVE" or self.state == "DETECTING_EXIT":
            is_target_gesture = (gesture == "FIST")
            
        # Validation Logic
        if is_target_gesture and is_stable and not self.require_release:
            self.invalid_frames = 0
            
            if self.state == "NORMAL":
                self.start_detection("DETECTING_ENTER")
            elif self.state == "ACTIVE":
                self.start_detection("DETECTING_EXIT")
            else:
                self.elapsed_hold_time += dt
                session.presentation_progress = min(1.0, self.elapsed_hold_time / config.PRESENTATION_HOLD_TIME)
                bus.emit("SHOW_EFFECT", EffectEvent(EffectType.PRESENTATION_PROGRESS))
                
                # Check for completion
                if self.elapsed_hold_time >= config.PRESENTATION_HOLD_TIME:
                    self.last_transition_time = current_time
                    self.state = "COOLDOWN"
                    session.presentation_state = "COOLDOWN"
                    self.require_release = True
                    self.elapsed_hold_time = 0.0
                    session.presentation_progress = 0.0
                    
                    if not session.presentation_mode:
                        session.presentation_mode = True
                        bus.emit("PRESENTATION_MODE_ENTER", {})
                        bus.emit("SHOW_EFFECT", EffectEvent(EffectType.PRESENTATION_ENTER))
                    else:
                        session.presentation_mode = False
                        bus.emit("PRESENTATION_MODE_EXIT", {})
                        bus.emit("SHOW_EFFECT", EffectEvent(EffectType.PRESENTATION_EXIT))
        else:
            if self.state in ["DETECTING_ENTER", "DETECTING_EXIT"]:
                self.invalid_frames += 1
                if self.invalid_frames >= config.PRESENTATION_GRACE_FRAMES:
                    # Hard reset if grace expires
                    reset_state = "NORMAL" if self.state == "DETECTING_ENTER" else "ACTIVE"
                    self.cancel_detection(reset_state)

        # 4. Navigation Gestures (Only valid if Active)
        if session.presentation_mode and self.state in ["ACTIVE", "DETECTING_EXIT"]:
            # Start Presentation (Peace Sign)
            if gesture == "TWO_FINGERS":
                if current_time - self.last_transition_time > 1.0:
                    bus.emit("PRESENTATION_START", {})
                    self.last_transition_time = current_time
                    
            # Click Links (Air Tap)
            elif gesture == "PINCH_INDEX":
                if current_time - self.last_click > 0.5:
                    bus.emit("PRESENTATION_CLICK", {})
                    self.last_click = current_time
                    
            # Next Slide (Three Fingers)
            if gesture == "THREE_FINGERS":
                if current_time - self.last_next_slide > 1.0:
                    bus.emit("PRESENTATION_NEXT_SLIDE", {})
                    self.last_next_slide = current_time
                        
            # Previous Slide (Open Palm Hold 0.7s)
            if gesture == "OPEN_PALM":
                if self.open_palm_start == 0:
                    self.open_palm_start = current_time
                elif current_time - self.open_palm_start >= 0.7:
                    if current_time - self.last_prev_slide > 1.0:
                        bus.emit("PRESENTATION_PREVIOUS_SLIDE", {})
                        self.last_prev_slide = current_time
            else:
                self.open_palm_start = 0
