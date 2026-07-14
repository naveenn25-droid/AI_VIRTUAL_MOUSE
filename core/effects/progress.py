import cv2
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer
from core.session_manager import session

class ProgressEffect(OverlayEffect):
    def __init__(self):
        super().__init__(duration=0, layer=RenderLayer.NOTIFICATIONS)

    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        
        # This effect dies when progress is 0
        if getattr(session, 'presentation_progress', 0.0) <= 0:
            self.destroy()

    def draw(self, frame):
        if self.state == EffectState.DESTROYED:
            return
            
        progress = getattr(session, 'presentation_progress', 0.0)
        if progress <= 0:
            return
            
        h, w, _ = frame.shape
        overlay = frame.copy()
        
        state_str = getattr(session, 'presentation_state', 'NORMAL')
        if state_str not in ["DETECTING_ENTER", "DETECTING_EXIT"]:
            return
            
        bar_w, bar_h = 400, 24
        px = (w - bar_w) // 2
        py = h // 2 + 100
        
        # Background
        cv2.rectangle(overlay, (px, py), (px + bar_w, py + bar_h), (40, 40, 40), -1)
        cv2.rectangle(overlay, (px, py), (px + bar_w, py + bar_h), (150, 150, 150), 1)
        
        # Fill
        fill_w = int(bar_w * progress)
        if fill_w > 0:
            color = (0, 255, 0) if state_str == "DETECTING_ENTER" else (0, 100, 255)
            cv2.rectangle(overlay, (px, py), (px + fill_w, py + bar_h), color, -1)
            
        # Text
        pct = int(progress * 100)
        text = f"Entering Presentation Mode: {pct}%" if state_str == "DETECTING_ENTER" else f"Exiting Presentation Mode: {pct}%"
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.putText(overlay, text, (px + (bar_w - tw) // 2, py - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Since this is a solid overlay, we don't need addWeighted, just write direct or use alpha=1.0
        cv2.addWeighted(overlay, 1.0, frame, 0.0, 0, frame)
