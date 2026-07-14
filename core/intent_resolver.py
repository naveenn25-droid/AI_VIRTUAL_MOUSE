from core.event_bus import bus
from core.logger import ai_logger

class IntentResolver:
    def __init__(self):
        bus.subscribe("VOICE_RESOLVED", self.on_voice_resolved)

    def on_voice_resolved(self, data):
        text = data.get("text", "").lower()
        confidence = data.get("confidence", 0.0)

        intent = {
            "action": "UNKNOWN",
            "target": None,
            "confidence": confidence
        }

        if "open " in text or "launch " in text:
            intent["action"] = "OPEN_APPLICATION"
            intent["target"] = text.replace("open ", "").replace("launch ", "").strip()
        elif "delete " in text:
            intent["action"] = "DELETE_TARGET"
            intent["target"] = text.replace("delete ", "").strip()
        elif "rename " in text:
            intent["action"] = "RENAME_TARGET"
            intent["target"] = text.replace("rename ", "").strip()
        elif "play" in text:
            intent["action"] = "PLAY_MEDIA"
        elif "pause" in text:
            intent["action"] = "PAUSE_MEDIA"
        elif "next" in text:
            intent["action"] = "NEXT_ITEM"
        elif "previous" in text or "go back" in text:
            intent["action"] = "PREVIOUS_ITEM"
        elif "copy" in text:
            intent["action"] = "COPY_ITEM"
        elif "paste" in text:
            intent["action"] = "PASTE_ITEM"
        elif "search " in text:
            intent["action"] = "WEB_SEARCH"
            intent["target"] = text.replace("search ", "").strip()
            
        ai_logger.log("intent", f"Resolved {intent['action']} targeting {intent['target']}")
        bus.emit("INTENT_RESOLVED", {"intent": intent})
