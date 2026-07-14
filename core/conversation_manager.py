from core.session_manager import session
from core.event_bus import bus
from core.logger import ai_logger
import time

class ConversationManager:
    def __init__(self):
        self.history = []
        self.max_history = 5
        self.context_timeout = 30.0 # Context expires after 30 seconds

        bus.subscribe("VOICE_RECEIVED", self.on_voice_received)
        bus.subscribe("ACTION_EXECUTED", self.on_action_executed)

    def on_voice_received(self, data):
        text = data.get("text", "")
        resolved_text = self.resolve_references(text)
        
        self.history.append({
            "type": "input",
            "text": text,
            "resolved_text": resolved_text,
            "time": time.time()
        })
        if len(self.history) > self.max_history:
            self.history.pop(0)
            
        session.last_voice_command = resolved_text
        ai_logger.log("conversation", f"Resolved text: '{resolved_text}'")
        
        bus.emit("VOICE_RESOLVED", {"text": resolved_text, "confidence": data.get("confidence", 0.9)})

    def on_action_executed(self, data):
        self.history.append({
            "type": "action",
            "action": data.get("action"),
            "target": data.get("data"),
            "time": time.time()
        })
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def resolve_references(self, text):
        words = text.split()
        resolved_words = []
        
        for word in words:
            if word in ["this", "it", "that"]:
                if session.last_target:
                    resolved_words.append(session.last_target)
                else:
                    resolved_words.append("CURSOR_OBJECT")
            else:
                resolved_words.append(word)
                
        return " ".join(resolved_words)
