import cv2
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer

class TextEffect(OverlayEffect):
    def __init__(self, position, text, color=(255, 255, 255), duration=0.8):
        super().__init__(position=position, duration=duration, layer=RenderLayer.CURSOR_EFFECTS)
        self.text = text
        self.color = color

    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        if self.elapsed >= self.duration:
            self.destroy()

    def draw(self, frame):
        if self.state == EffectState.DESTROYED or not self.position:
            return
            
        progress = self.elapsed / max(self.duration, 0.001)
        x, y = self.position
        
        # Float up and fade out
        y_offset = int(y - 20 - (progress * 30))
        alpha = max(0.0, 1.0 - progress)
        
        (tw, th), _ = cv2.getTextSize(self.text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        
        overlay = frame.copy()
        
        # Draw text background
        cv2.rectangle(overlay, (x - tw//2 - 10, y_offset - th - 5), (x + tw//2 + 10, y_offset + 5), (20, 20, 20), -1)
        cv2.putText(overlay, self.text, (x - tw//2, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.color, 2)
        
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
