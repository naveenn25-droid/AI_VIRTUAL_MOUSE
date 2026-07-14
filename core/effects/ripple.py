import cv2
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer

class RippleEffect(OverlayEffect):
    def __init__(self, position, color=(255, 100, 0), text="", text_color=(255, 255, 255), ripple_count=3):
        super().__init__(position=position, duration=0.25, layer=RenderLayer.CURSOR_EFFECTS)
        self.color = color
        self.text = text
        self.text_color = text_color
        self.ripple_count = ripple_count
        
    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        if self.elapsed >= self.duration:
            self.destroy()

    def draw(self, frame):
        if self.state == EffectState.DESTROYED or not self.position:
            return
            
        progress = self.elapsed / max(self.duration, 0.001)
        x, y = self.position
        
        # Staggered ripples
        radii = [6, 18, 30] if self.ripple_count == 3 else [6, 18]
        
        overlay = frame.copy()
        for i, r in enumerate(radii):
            current_r = int(r + (progress * 15))
            alpha = max(0.0, 1.0 - progress - (i * 0.1))
            if alpha > 0:
                cv2.circle(overlay, (x, y), current_r, self.color, 2)
                
        # Blending
        cv2.addWeighted(overlay, 1.0, frame, 0.0, 0, frame)
        
        if self.text:
            alpha = max(0.0, 1.0 - progress)
            (tw, th), _ = cv2.getTextSize(self.text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            
            txt_overlay = frame.copy()
            cv2.putText(txt_overlay, self.text, (x - tw//2, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
            cv2.addWeighted(txt_overlay, alpha, frame, 1 - alpha, 0, frame)
