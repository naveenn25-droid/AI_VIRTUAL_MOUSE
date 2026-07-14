import cv2
from collections import deque
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer

class TrailEffect(OverlayEffect):
    def __init__(self, position=None):
        super().__init__(position=position, duration=0, layer=RenderLayer.CURSOR_EFFECTS)
        self.trail = deque(maxlen=20)
        
    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        if self.state in [EffectState.CREATED, EffectState.ENTERING, EffectState.ACTIVE]:
            if cursor_x is not None and cursor_y is not None:
                self.trail.append((int(cursor_x), int(cursor_y)))
            
        if self.state == EffectState.EXITING:
            if len(self.trail) > 0:
                self.trail.popleft()
            else:
                self.destroy()

    def draw(self, frame):
        if len(self.trail) < 2:
            return
            
        overlay = frame.copy()
        pts = list(self.trail)
        for i in range(1, len(pts)):
            thickness = int(2 + (i / len(pts)) * 3)
            # We fade the tail end of the trail
            alpha = i / len(pts)
            
            # If exiting, we fade the whole trail out
            if self.state == EffectState.EXITING:
                alpha *= (len(self.trail) / 20.0)
                
            color = (255, 150, 50)
            
            # Simple alpha blending for line segments
            line_overlay = overlay.copy()
            cv2.line(line_overlay, pts[i-1], pts[i], color, thickness)
            cv2.addWeighted(line_overlay, alpha, overlay, 1 - alpha, 0, overlay)
            
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
