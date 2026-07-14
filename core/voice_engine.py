import threading
import speech_recognition as sr
from core.event_bus import bus
from core.logger import ai_logger

class VoiceEngine:
    def __init__(self):
        ai_logger.log("voice", "Initializing Voice Engine...")
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.is_listening = False
        self.thread = None
        
        try:
            ai_logger.log("voice", "Attempting to initialize Microphone (requires PyAudio)...")
            self.microphone = sr.Microphone()
            ai_logger.log("voice", "Microphone initialized successfully.")
        except ImportError as e:
            ai_logger.log("voice_error", f"CRITICAL: PyAudio is not installed. Voice Engine cannot start. Details: {e}")
        except OSError as e:
            ai_logger.log("voice_error", f"CRITICAL: No default input device available. Voice Engine cannot start. Details: {e}")
        except AttributeError as e:
            ai_logger.log("voice_error", f"CRITICAL: PyAudio may be missing or improperly installed. Details: {e}")
        except Exception as e:
            ai_logger.log("voice_error", f"CRITICAL: Unexpected error during Microphone init: {e}")

    def start(self):
        ai_logger.log("voice", "Start requested for Voice Engine...")
        if not self.microphone:
            ai_logger.log("voice_error", "Cannot start Voice Engine, microphone is not initialized (likely missing PyAudio).")
            return

        if not self.is_listening:
            ai_logger.log("voice", "Adjusting for ambient noise (1 second)...")
            self.is_listening = True
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
            ai_logger.log("voice", "Ambient noise calibration complete.")
            
            self.thread = threading.Thread(target=self._listen_loop, daemon=True)
            self.thread.start()
            ai_logger.log("voice", "Voice Engine listening thread started successfully.")
            bus.emit("VOICE_READY", {})

    def stop(self):
        self.is_listening = False
        if self.thread:
            self.thread.join(timeout=2)
            ai_logger.log("voice", "Voice Engine stopped.")

    def _listen_loop(self):
        while self.is_listening:
            try:
                with self.microphone as source:
                    # Listen with a short timeout so we can exit the loop if is_listening becomes False
                    audio = self.recognizer.listen(source, timeout=1.0, phrase_time_limit=5.0)
                
                # We have audio, transcribe it
                try:
                    text = self.recognizer.recognize_google(audio)
                    text = text.lower().strip()
                    if text:
                        # Dummy confidence for Google Web Speech API
                        confidence = 0.95 
                        ai_logger.log("voice", f"Recognized: '{text}'")
                        bus.emit("VOICE_RECEIVED", {"text": text, "confidence": confidence})
                except sr.UnknownValueError:
                    pass # Couldn't understand
                except sr.RequestError as e:
                    ai_logger.log("voice_error", f"API Error: {e}")
            except sr.WaitTimeoutError:
                continue # Just loop again
            except Exception as e:
                if self.is_listening:
                    ai_logger.log("voice_error", f"Unexpected error: {e}")
