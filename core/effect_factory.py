from core.effect_types import EffectType
from core.effects.ripple import RippleEffect
from core.effects.trail import TrailEffect
from core.effects.arrows import ScrollArrowsEffect
from core.effects.text import TextEffect
from core.effects.banner import BannerEffect
from core.effects.progress import ProgressEffect

class EffectFactory:
    @staticmethod
    def create(event):
        t = event.type
        pos = event.position
        data = event.data
        
        if t == EffectType.LEFT_CLICK:
            return RippleEffect(pos, color=(255, 100, 0), text="LEFT CLICK", text_color=(255, 255, 255))
            
        elif t == EffectType.DOUBLE_CLICK:
            return RippleEffect(pos, color=(255, 100, 0), text="DOUBLE CLICK", text_color=(255, 255, 255), ripple_count=3)
            
        elif t == EffectType.RIGHT_CLICK:
            return RippleEffect(pos, color=(0, 150, 255), text="RIGHT CLICK", text_color=(255, 255, 255)) # Orange in BGR
            
        elif t == EffectType.DRAG_START:
            return TextEffect(pos, text="DRAGGING", color=(255, 150, 0), duration=0.6)
            
        elif t == EffectType.DRAG_END:
            return TextEffect(pos, text="DROP", color=(0, 255, 0), duration=0.5)
            
        elif t == EffectType.SCROLL:
            return ScrollArrowsEffect(pos, scroll_velocity=data.get("velocity", 0))
            
        elif t == EffectType.PRESENTATION_ENTER:
            return BannerEffect("🎤 PRESENTATION MODE", color=(0, 255, 0))
            
        elif t == EffectType.PRESENTATION_EXIT:
            return BannerEffect("Desktop Mode", color=(255, 150, 0))
            
        return None
