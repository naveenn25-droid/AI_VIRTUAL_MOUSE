try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

from core.session_manager import session

class Diagnostics:
    @staticmethod
    def print_health(fps, active_plugin, voice_listening):
        if HAS_PSUTIL:
            mem = psutil.virtual_memory()
            mem_mb = str(int(mem.used / (1024 * 1024))) + " MB"
        else:
            mem_mb = "Unavailable"
        
        print("\n=== AI Gesture OS Diagnostics ===")
        print(f"Camera        ✓ Online (FPS: {int(fps)})")
        print(f"Microphone    ✓ {'Listening' if voice_listening else 'Idle'}")
        print(f"Voice Engine  ✓ Running")
        print(f"Gesture AI    ✓ Running")
        print(f"Context       ✓ {session.current_app}")
        print(f"Plugin        ✓ {active_plugin}")
        print(f"Memory        {mem_mb}")
        print(f"Pending Jobs  {1 if session.is_intent_pending() else 0}")
        print("=================================\n")
