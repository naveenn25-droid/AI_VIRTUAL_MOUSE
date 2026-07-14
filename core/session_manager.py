import time

class SessionManager:
    def __init__(self):
        # AI Mode & Plugin State
        self.current_mode = "DESKTOP"
        self.active_plugin = "desktop"
        self.current_app = "Desktop"
        
        # Pending Intents
        self.pending_intent = None # Holds dict of validated intent waiting for confirmation
        self.intent_timeout = 5.0 # Seconds before a pending intent expires
        self.intent_timestamp = 0
        
        # Historical context for Conversation Manager
        self.last_voice_command = None
        self.last_intent = None
        self.last_gesture = "IDLE"
        self.last_target = None
        
        # Presentation state
        self.presentation_state = "NORMAL"
        self.presentation_mode = False
        self.presentation_progress = 0.0
        
        # Idle tracking
        self.last_activity_time = time.time()
        self.ai_busy = False

    def update_activity(self):
        self.last_activity_time = time.time()
        
    def get_idle_time(self):
        return time.time() - self.last_activity_time
        
    def set_pending_intent(self, intent_obj):
        self.pending_intent = intent_obj
        self.intent_timestamp = time.time()
        self.update_activity()
        
    def clear_pending_intent(self):
        if self.pending_intent:
            self.last_intent = self.pending_intent
        self.pending_intent = None
        
    def is_intent_pending(self):
        if self.pending_intent:
            if time.time() - self.intent_timestamp > self.intent_timeout:
                self.clear_pending_intent()
                return False
            return True
        return False

# Global Session Manager instance
session = SessionManager()
