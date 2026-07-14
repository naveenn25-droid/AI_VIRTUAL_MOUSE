from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Tuple, Optional, Any, Dict

class EffectType(Enum):
    LEFT_CLICK = auto()
    RIGHT_CLICK = auto()
    DOUBLE_CLICK = auto()
    DRAG_START = auto()
    DRAG_END = auto()
    SCROLL = auto()
    PRESENTATION_ENTER = auto()
    PRESENTATION_EXIT = auto()
    PRESENTATION_PROGRESS = auto()
    # Voice Effects (Future-Proofing)
    VOICE_LISTENING = auto()
    VOICE_PROCESSING = auto()
    VOICE_SUCCESS = auto()
    VOICE_ERROR = auto()
    PLUGIN_LOADED = auto()
    CONFIRMATION = auto()
    WARNING = auto()
    SUCCESS = auto()
    ERROR = auto()

class RenderLayer(Enum):
    BACKGROUND = 10
    CURSOR = 20
    CURSOR_EFFECTS = 30
    NOTIFICATIONS = 40
    MODAL = 50

@dataclass
class EffectEvent:
    type: EffectType
    position: Optional[Tuple[int, int]] = None
    data: Dict[str, Any] = field(default_factory=dict)
    priority: int = 0
