from core.event_bus import bus
from core.logger import ai_logger

class IntentValidator:
    def __init__(self):
        bus.subscribe("MULTIMODAL_FUSED", self.on_fused)

    def on_fused(self, data):
        fused_intent = data.get("fused_intent")
        context = data.get("context")
        
        valid = True
        reason = None
        
        action = fused_intent.get("action")
        
        if action in ["PLAY_MEDIA", "PAUSE_MEDIA"]:
            if context.get("website") not in ["YouTube", "Spotify"] and context.get("app_name") not in ["Spotify", "Browser"]:
                valid = False
                reason = "No media application active."
                
        if action in ["DELETE_TARGET", "RENAME_TARGET"]:
            if not fused_intent.get("target"):
                valid = False
                reason = "No target specified for deletion/rename."

        if valid:
            ai_logger.log("validator", f"Valid intent: {action}")
            bus.emit("INTENT_VALIDATED", {"fused_intent": fused_intent, "context": context})
        else:
            ai_logger.log("validator", f"Invalid intent rejected: {reason}")
            bus.emit("INTENT_REJECTED", {"reason": reason})
