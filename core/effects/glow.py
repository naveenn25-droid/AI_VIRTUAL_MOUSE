import cv2
import math
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer
from core.session_manager import session
from core.gesture_lock import gesture_lock

class GlowEffect(OverlayEffect):
    def __init__(self):
        # Continuous effect on the cursor layer
        super().__init__(duration=0, layer=RenderLayer.CURSOR)
        self.phase = 0.0

    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        self.phase += dt * 10.0
        self.position = (cursor_x, cursor_y)

    def draw(self, frame):
        if self.state == EffectState.DESTROYED or not self.position:
            return
            
        x, y = self.position
        if x is None or y is None:
            return
            
        # Determine Color
        if session.presentation_mode:
            color = (0, 255, 0) # Green for Presentation
        elif getattr(session, 'voice_listening', False):
            color = (255, 100, 255) # Purple for Voice
        elif gesture_lock.is_locked(): # E.g., Dragging
            color = (255, 150, 0) # Blue for Dragging (BGR: OpenCV) -> wait, (255, 150, 0) is Blue? OpenCV is BGR. So (255, 150, 0) is Blue.
        else:
            color = (255, 255, 255) # White normal
            
        overlay = frame.copy()
        
        pulse = math.sin(self.phase) * 3.0
        r = int(12 + pulse)
        
        cv2.circle(overlay, (int(x), int(y)), r, color, -1)
        
        # White core
        cv2.circle(overlay, (int(x), int(y)), int(r * 0.4), (255, 255, 255), -1)
        
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
