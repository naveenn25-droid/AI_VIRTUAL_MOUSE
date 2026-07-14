from core.event_bus import bus
from core.session_manager import session
from core.logger import ai_logger

class PendingActionQueue:
    def __init__(self):
        bus.subscribe("CONFIDENCE_UPDATED", self.on_confidence_updated)
        
    def on_confidence_updated(self, data):
        fused_intent = data.get("fused_intent")
        confidence = fused_intent.get("overall_confidence")
        
        if confidence >= 0.95:
            session.set_pending_intent(fused_intent)
            ai_logger.log("queue", f"Queued {fused_intent['action']} waiting for confirmation.")
            bus.emit("ACTION_QUEUED", {"pending_intent": fused_intent})
        elif confidence >= 0.80:
            ai_logger.log("queue", "Requires HUD confirmation prompt (Did you mean?)")
            bus.emit("ACTION_CLARIFICATION_NEEDED", {"pending_intent": fused_intent})
        else:
            ai_logger.log("queue", "Confidence too low, rejected.")
            bus.emit("INTENT_REJECTED", {"reason": "Low confidence"})
