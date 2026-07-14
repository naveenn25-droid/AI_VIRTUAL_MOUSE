import cv2
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer

class BannerEffect(OverlayEffect):
    def __init__(self, text, color=(0, 255, 0)):
        super().__init__(duration=1.1, layer=RenderLayer.NOTIFICATIONS)
        self.text = text
        self.color = color
        self.entry_duration = 0.25
        self.exit_duration = 0.25
        self.hold_duration = 0.6
        
    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        
        if self.elapsed < self.entry_duration:
            self.state = EffectState.ENTERING
            self.opacity = self.elapsed / self.entry_duration
        elif self.elapsed < (self.entry_duration + self.hold_duration):
            self.state = EffectState.ACTIVE
            self.opacity = 1.0
        elif self.elapsed < (self.entry_duration + self.hold_duration + self.exit_duration):
            self.state = EffectState.EXITING
            fade_elapsed = self.elapsed - (self.entry_duration + self.hold_duration)
            self.opacity = max(0.0, 1.0 - (fade_elapsed / self.exit_duration))
        else:
            self.destroy()

    def draw(self, frame):
        if self.state == EffectState.DESTROYED or self.opacity <= 0:
            return
            
        h, w, _ = frame.shape
        overlay = frame.copy()
        
        # Slide in from top
        y_offset = int(-50 + (self.opacity * 70))
        
        card_w, card_h = 400, 100
        x1, y1 = (w - card_w) // 2, y_offset
        cv2.rectangle(overlay, (x1, y1), (x1 + card_w, y1 + card_h), (30, 30, 30), -1)
        
        cv2.putText(overlay, "━━━━━━━━━━━━━━━━━━━━━━", (x1 + 30, y1 + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
        
        (tw, th), _ = cv2.getTextSize(self.text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.putText(overlay, self.text, (x1 + (card_w - tw)//2, y1 + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.color, 2)
        
        cv2.putText(overlay, "━━━━━━━━━━━━━━━━━━━━━━", (x1 + 30, y1 + 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
        
        cv2.addWeighted(overlay, self.opacity, frame, 1 - self.opacity, 0, frame)
