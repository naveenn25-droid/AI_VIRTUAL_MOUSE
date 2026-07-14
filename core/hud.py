import cv2
import numpy as np
import time
import math
from core.event_bus import bus
from core.session_manager import session

class HUD:
    def __init__(self):
        self.ai_status = "Idle"
        self.active_app = "Desktop"
        self.active_plugin = "System"
        self.confidence = 0
        self.last_action_executed = ""
        self.action_executed_time = 0
        
        self.pending_action = None
        self.pending_time = 0
        
        self.voice_listening = False
        self.waveform_phase = 0.0
        
        bus.subscribe("VOICE_LISTENING", self.on_listening)
        bus.subscribe("VOICE_STOPPED", self.on_stopped)
        bus.subscribe("ACTION_QUEUED", self.on_action_queued)
        bus.subscribe("ACTION_EXECUTED", self.on_action_executed)
        bus.subscribe("GESTURE_CONFIRMED", self.on_gesture_confirmed)
        bus.subscribe("ACTION_MAPPED", self.on_plugin_resolved)
        
        self.transient_notifications = {}
        
    def add_transient_notification(self, key, text, duration):
        self.transient_notifications[key] = {
            "text": text,
            "start": time.time(),
            "duration": duration
        }
    def on_listening(self, data):
        self.ai_status = "Listening..."
        self.voice_listening = True
        
    def on_stopped(self, data):
        self.ai_status = "Thinking..."
        self.voice_listening = False
        
    def on_action_queued(self, data):
        self.pending_action = data.get("pending_intent")
        self.pending_time = time.time()
        self.ai_status = "Waiting for Confirmation"
        
    def on_gesture_confirmed(self, data):
        self.pending_action = None
        self.ai_status = "Executing"
        
    def on_plugin_resolved(self, data):
        action_obj = data.get("action_obj")
        if action_obj:
            self.active_plugin = action_obj.get("plugin", "System")
            
    def on_action_executed(self, data):
        self.last_action_executed = data.get("action", "")
        self.action_executed_time = time.time()
        self.ai_status = "Idle"

    def render(self, frame, fps, gesture_state="UNKNOWN", safety_lock=False, active_context="Desktop", cursor_engine=None):
        h, w, _ = frame.shape
        self.active_app = active_context
        
        overlay = frame.copy()
        
        if getattr(session, 'presentation_mode', False):
            pass
        else:
            # --- Standard Desktop HUD ---
            # Top Left (AI Status)
            cv2.rectangle(overlay, (10, 10), (300, 120), (20, 20, 20), -1)
            cv2.putText(overlay, f"AI Gesture OS | {self.ai_status}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(overlay, f"App: {self.active_app}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            cv2.putText(overlay, f"Plugin: {self.active_plugin}", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Top Right (System Stats)
            cv2.rectangle(overlay, (w - 200, 10), (w - 10, 120), (20, 20, 20), -1)
            cv2.putText(overlay, f"FPS: {int(fps)}", (w - 190, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(overlay, f"Tracking: {'ON' if gesture_state != 'UNKNOWN' else 'WAITING'}", (w - 190, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            cv2.putText(overlay, f"Mode: {session.current_mode}", (w - 190, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            
            # Bottom Center (AI Assistant Card)
            if self.pending_action:
                elapsed = time.time() - self.pending_time
                remaining = max(0.0, 5.0 - elapsed)
                
                if remaining == 0:
                    self.pending_action = None
                    self.ai_status = "Idle"
                else:
                    card_w, card_h = 400, 150
                    x1, y1 = (w - card_w) // 2, h - card_h - 20
                    x2, y2 = x1 + card_w, y1 + card_h
                    
                    cv2.rectangle(overlay, (x1, y1), (x2, y2), (40, 40, 40), -1)
                    
                    action = self.pending_action.get("action", "")
                    conf = self.pending_action.get("overall_confidence", 0.0) * 100
                    
                    color = (0, 255, 0) if conf >= 90 else (0, 255, 255) if conf >= 70 else (0, 0, 255)
                    
                    cv2.putText(overlay, f"Intent: {action}", (x1 + 20, y1 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(overlay, f"Confidence: {int(conf)}%", (x1 + 20, y1 + 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                    cv2.putText(overlay, f"Air Tap -> Confirm | Fist -> Cancel", (x1 + 20, y1 + 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                    cv2.putText(overlay, f"{remaining:.1f}s", (x2 - 60, y1 + 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 255), 2)

        # --- Execution Notification ---
        if time.time() - self.action_executed_time < 2.0:
            cv2.putText(overlay, f"Executed: {self.last_action_executed}", (w // 2 - 100, h // 2), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # --- Voice Waveform ---
        if self.voice_listening:
            self.waveform_phase += 0.5
            for i in range(10):
                wave_h = int(20 * abs(math.sin(self.waveform_phase + i)))
                cv2.rectangle(overlay, (50 + i*15, h - 50 - wave_h), (60 + i*15, h - 50), (255, 100, 100), -1)

        alpha = 0.6
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
        return frame
