from core.event_bus import bus
from core.logger import ai_logger

class ConfidenceManager:
    def __init__(self):
        bus.subscribe("INTENT_VALIDATED", self.on_validated)

    def on_validated(self, data):
        fused_intent = data.get("fused_intent")
        
        voice_conf = fused_intent.get("voice_confidence", 0.95) 
        gesture_conf = 0.98
        context_conf = 1.0 
        conv_conf = 0.9 
        
        overall = (voice_conf * 0.4) + (gesture_conf * 0.3) + (context_conf * 0.2) + (conv_conf * 0.1)
        
        fused_intent["overall_confidence"] = overall
        ai_logger.log("confidence", f"Computed {overall:.2f} confidence")
        
        bus.emit("CONFIDENCE_UPDATED", {"fused_intent": fused_intent})
