from core.event_bus import bus
from core.overlay_effect import EffectState
from core.effect_factory import EffectFactory
from core.effects.glow import GlowEffect
from core.effects.trail import TrailEffect
from core.effects.progress import ProgressEffect

class GestureOverlayManager:
    def __init__(self, max_effects=32):
        self.max_effects = max_effects
        self.effects = []
        
        # Always-active background effects
        self.glow = GlowEffect()
        self.progress = ProgressEffect()
        
        # Trail is a persistent effect that gets enabled/disabled
        self.trail = TrailEffect()
        self.trail.state = EffectState.DESTROYED # Start destroyed
        
        bus.subscribe("SHOW_EFFECT", self.on_show_effect)

    def on_show_effect(self, event_data):
        from core.effect_types import EffectType
        
        # Normalize position to 640x480 camera frame
        if event_data.position:
            event_data.position = (int(event_data.position[0] * 640), int(event_data.position[1] * 480))
        
        # Handle persistent effects that just need state changes
        if event_data.type == EffectType.DRAG_START:
            self.trail.state = EffectState.ENTERING
            
        elif event_data.type == EffectType.DRAG_END:
            self.trail.exit()
            
        elif event_data.type == EffectType.PRESENTATION_PROGRESS:
            if self.progress.state == EffectState.DESTROYED:
                self.progress = ProgressEffect()
                self.progress.start()

        # Create transient effect
        effect = EffectFactory.create(event_data)
        if effect:
            self.add_effect(effect)

    def add_effect(self, effect):
        if len(self.effects) >= self.max_effects:
            # Remove the oldest effect that isn't already exiting/destroyed
            for i, e in enumerate(self.effects):
                if e.state in [EffectState.EXITING, EffectState.DESTROYED]:
                    self.effects.pop(i)
                    break
            else:
                self.effects.pop(0)
                
        self.effects.append(effect)

    def update(self, dt, cursor_x, cursor_y):
        # Normalize current cursor to 640x480
        cx = int(cursor_x * 640) if cursor_x is not None else None
        cy = int(cursor_y * 480) if cursor_y is not None else None
        
        self.glow.update(dt, cx, cy)
        self.progress.update(dt, cx, cy)
        self.trail.update(dt, cx, cy)
        
        active_effects = []
        for effect in self.effects:
            effect.update(dt, cx, cy)
            if effect.state != EffectState.DESTROYED:
                active_effects.append(effect)
                
        self.effects = active_effects

    def draw(self, frame):
        # We draw by layer
        # 1. Glow (RenderLayer.CURSOR)
        self.glow.draw(frame)
        
        # 2. Trail (RenderLayer.CURSOR_EFFECTS)
        self.trail.draw(frame)
        
        # 3. Dynamic effects sorted by layer
        sorted_effects = sorted(self.effects, key=lambda e: e.layer.value)
        for effect in sorted_effects:
            effect.draw(frame)
            
        # 4. Progress bar (RenderLayer.NOTIFICATIONS)
        self.progress.draw(frame)
