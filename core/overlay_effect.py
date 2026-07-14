from enum import Enum, auto
from core.effect_types import RenderLayer

class EffectState(Enum):
    CREATED = auto()
    ENTERING = auto()
    ACTIVE = auto()
    EXITING = auto()
    DESTROYED = auto()

class OverlayEffect:
    def __init__(self, position=None, duration=1.0, layer=RenderLayer.CURSOR_EFFECTS):
        self.position = position
        self.duration = duration
        self.layer = layer
        
        self.state = EffectState.CREATED
        self.elapsed = 0.0
        self.opacity = 0.0
        self.scale = 1.0

    def start(self):
        self.state = EffectState.ENTERING

    def exit(self):
        self.state = EffectState.EXITING
        
    def destroy(self):
        self.state = EffectState.DESTROYED

    def update(self, dt: float, cursor_x: int, cursor_y: int):
        if self.state == EffectState.DESTROYED:
            return
            
        if self.state == EffectState.CREATED:
            self.start()
            
        self.elapsed += dt

    def draw(self, frame):
        pass
