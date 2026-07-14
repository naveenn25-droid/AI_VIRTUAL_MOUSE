from core.event_bus import bus
from core.logger import ai_logger
from core.session_manager import session

class MultimodalFusion:
    def __init__(self):
        bus.subscribe("INTENT_RESOLVED", self.on_intent_resolved)
        
    def on_intent_resolved(self, data):
        intent = data.get("intent")
        
        context = {
            "app_name": getattr(session, "current_app", "Desktop"),
            "website": getattr(session, "browser_website", ""),
            "target": session.last_target
        }
        
        fused = {
            "action": intent.get("action"),
            "target": intent.get("target") or context.get("target"),
            "voice_confidence": intent.get("confidence")
        }
        
        if fused["action"] == "PLAY_MEDIA" and context["app_name"] == "Spotify":
            fused["action"] = "PLAY_MUSIC"
        elif fused["action"] == "PLAY_MEDIA" and context["website"] == "YouTube":
            fused["action"] = "PLAY_VIDEO"
            
        ai_logger.log("fusion", f"Fused Action: {fused['action']} | Target: {fused['target']}")
        bus.emit("MULTIMODAL_FUSED", {"fused_intent": fused, "context": context})
