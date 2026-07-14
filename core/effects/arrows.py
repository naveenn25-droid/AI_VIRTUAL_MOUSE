import cv2
import math
from core.overlay_effect import OverlayEffect, EffectState
from core.effect_types import RenderLayer

class ScrollArrowsEffect(OverlayEffect):
    def __init__(self, position, scroll_velocity=0):
        # We make it last briefly. Continuous scrolling will stack/refresh these.
        super().__init__(position=position, duration=0.5, layer=RenderLayer.CURSOR_EFFECTS)
        self.scroll_velocity = scroll_velocity
        self.phase = 0.0

    def update(self, dt, cursor_x, cursor_y):
        super().update(dt, cursor_x, cursor_y)
        self.phase += dt * 10.0 # animation speed
        if self.elapsed >= self.duration:
            self.destroy()

    def draw(self, frame):
        if self.state == EffectState.DESTROYED or not self.position:
            return
            
        x, y = self.position
        
        # Calculate fade out
        alpha = max(0.0, 1.0 - (self.elapsed / self.duration))
        
        # Determine direction and spacing based on velocity
        direction = 1 if self.scroll_velocity > 0 else -1
        speed_mag = min(abs(self.scroll_velocity) / 50.0, 1.0)
        
        spacing = 15 + int(speed_mag * 15)
        
        overlay = frame.copy()
        
        for i in range(3):
            # Oscillate opacity for each arrow to create a cascading effect
            arrow_alpha = alpha * max(0.2, math.sin(self.phase - i * direction))
            
            color = (255, int(255 * (1-speed_mag)), int(255 * (1-speed_mag)))
            
            y_offset = y + (i - 1) * spacing * direction
            
            # Draw chevron
            p1 = (x - 10, y_offset + 10 * direction)
            p2 = (x, y_offset)
            p3 = (x + 10, y_offset + 10 * direction)
            
            thickness = 2
            cv2.line(overlay, p1, p2, color, thickness)
            cv2.line(overlay, p2, p3, color, thickness)
            
            # Simple manual blending per arrow since they have different alpha
            # A more robust way is to draw onto a black layer and blend once, but this works for simple lines
            cv2.addWeighted(overlay, arrow_alpha, frame, 1 - arrow_alpha, 0, frame)
