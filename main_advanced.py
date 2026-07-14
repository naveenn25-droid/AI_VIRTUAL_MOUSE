import cv2
import time
from core.hand_tracker import HandTracker
from core.cursor_engine import CursorEngine
from core.hud import HUD
from core.gesture_recognizer import GestureRecognizer
from core.safety_engine import SafetyEngine
from core.gesture_confidence_gate import GestureConfidenceGate
from core.gesture_arbitrator import GestureArbitrator
from core.gesture_controller import GestureController
from core.gesture_lock import gesture_lock
from core.laser_engine import LaserEngine
from core.laser_overlay import LaserOverlayManager

# Phase 7 AI Modules
from core.voice_engine import VoiceEngine
from core.conversation_manager import ConversationManager
from core.intent_resolver import IntentResolver
from core.multimodal_fusion import MultimodalFusion
from core.intent_validator import IntentValidator
from core.confidence_manager import ConfidenceManager
from core.pending_action_queue import PendingActionQueue
from core.plugin_manager import PluginManager
from core.execution_layer import ExecutionLayer
from core.context_manager import ContextManager
from core.diagnostics import Diagnostics
from core.logger import ai_logger
from core.event_bus import bus
from core.session_manager import session
from core.overlay_manager import GestureOverlayManager

def main():
    ai_logger.log("system", "Initializing AI Gesture OS (Phase 7 - AI Multimodal Framework)...")
    
    tracker = HandTracker()
    recognizer = GestureRecognizer()
    cursor = CursorEngine()
    safety = SafetyEngine()
    context_manager = ContextManager()
    laser = LaserEngine()
    laser_overlay = LaserOverlayManager()
    overlay_manager = GestureOverlayManager()
    
    # V1.1 Gesture Pipeline
    confidence_gate = GestureConfidenceGate()
    gesture_controller = GestureController()
    
    # 2. AI & Event Pipeline Instantiation
    voice_engine = VoiceEngine()
    conversation_manager = ConversationManager()
    intent_resolver = IntentResolver()
    multimodal_fusion = MultimodalFusion()
    intent_validator = IntentValidator()
    confidence_manager = ConfidenceManager()
    pending_action_queue = PendingActionQueue()
    plugin_manager = PluginManager()
    execution_layer = ExecutionLayer()
    
    # 3. UI
    hud = HUD()
    
    voice_engine.start()

    # Optimize OpenCV Camera Capture
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
        
    if not cap.isOpened():
        ai_logger.log("system_error", "Camera cannot be accessed.")
        return
        
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    ai_logger.log("system", "Ready! System is running.")
    cv2.namedWindow("AI Gesture OS", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("AI Gesture OS", cv2.WND_PROP_TOPMOST, 1)
    
    prev_time = 0
    
    try:
        while True:
            success, frame = cap.read()
            if not success:
                break
            frame = cv2.flip(frame, 1)
            
            current_time = time.time()
            dt = current_time - prev_time if prev_time else 0.033
            fps = 1 / dt
            prev_time = current_time
            
            # Context
            context_manager.get_active_context()
            
            # Hands
            result = tracker.process_frame(frame, int(time.time_ns() / 1_000_000))
            frame = tracker.draw_landmarks(frame, result)
            
            cursor_norm_x, cursor_norm_y = None, None
            
            if result.hand_landmarks:
                hand_landmarks = result.hand_landmarks[0]
                finger_x, finger_y = hand_landmarks[8].x, hand_landmarks[8].y
                cursor_norm_x, cursor_norm_y = finger_x, finger_y
                
                # Phase 7.6 / V1.1 Pipeline
                raw_gestures = recognizer.detect_gestures(hand_landmarks)
                best_raw_gesture = GestureArbitrator.arbitrate(raw_gestures)
                stable_gesture = confidence_gate.update(best_raw_gesture)
                
                # (Legacy) Safety Engine for Voice Intents
                safety.update(stable_gesture)
                
                session.last_target = f"Cursor_at_{int(finger_x*100)}_{int(finger_y*100)}"
                session.last_gesture = stable_gesture
                
                # Cursor only updates in Desktop Mode
                if session.current_mode == "DESKTOP" and not getattr(session, 'presentation_mode', False):
                    laser_overlay.update(0, 0, False)
                    laser.reset()
                    
                    # Freeze the cursor perfectly in place while scrolling
                    if gesture_lock.get_lock() == "SCROLL":
                        cursor.reset_tracking()
                    else:
                        cursor.update(hand_landmarks[5].x, hand_landmarks[5].y, 1.0)
                elif getattr(session, 'presentation_mode', False):
                    # Presentation Mode: Handle Laser Pointer
                    if stable_gesture == "INDEX_POINT":
                        # 1. Update OS Cursor (handles adaptive smoothing and moves the real mouse)
                        cursor_x, cursor_y = cursor.update(finger_x, finger_y, 1.0)
                        
                        # 2. Update Laser Engine (handles 2-second idle fade)
                        lx, ly, opacity = laser.update(cursor_x, cursor_y)
                        
                        # 3. Update Visual Overlay
                        laser_overlay.update(lx, ly, True, opacity)
                    else:
                        laser_overlay.update(0, 0, False)
                        laser.reset()
                
                # 1. Voice Intent Confirmation overrides physical interactions
                if session.is_intent_pending():
                    pending = session.pending_intent
                    if stable_gesture in ["PINCH_INDEX", "TRANSITIONAL"]:
                        ai_logger.log("gesture", "Confirmed pending intent via Air Tap.")
                        bus.emit("GESTURE_CONFIRMED", {"pending_intent": pending})
                        session.clear_pending_intent()
                    elif stable_gesture == "FIST":
                        ai_logger.log("gesture", "Cancelled pending intent via Fist.")
                        session.clear_pending_intent()
                else:
                    # 2. Native Physical Gestures route through the Controller Pipeline
                    gesture_controller.update(stable_gesture, hand_landmarks, dt)
                    
            else:
                confidence_gate.update("UNKNOWN")
                safety.update("UNKNOWN")
                session.last_gesture = "UNKNOWN"
                cursor.reset_tracking()
                
                if not session.is_intent_pending():
                    gesture_controller.update("UNKNOWN", [], dt)
                
            # 4. Gesture Effects (OverlayManager)
            overlay_manager.update(dt, cursor_norm_x, cursor_norm_y)
            overlay_manager.draw(frame)
            
            frame = hud.render(frame, fps, gesture_state=session.last_gesture, safety_lock=not safety.can_trigger_action(), active_context=session.current_app, cursor_engine=cursor)
            
            cv2.imshow("AI Gesture OS", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('d'):
                Diagnostics.print_health(fps, hud.active_plugin, hud.voice_listening)
                
    finally:
        voice_engine.stop()
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
