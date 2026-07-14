# Configuration for Context Awareness and Profile Management

AUTO_PROFILE_SWITCH = True
PROFILE_SWITCH_DELAY = 0.1  # Seconds to wait before switching profiles (helps prevent jitter)
ENABLE_CONTEXT_AWARENESS = True
DEFAULT_PROFILE = "Default Profile"
SHOW_PROFILE_NOTIFICATION = True

# Context Manager Settings
CONTEXT_POLL_INTERVAL = 0.5  # Seconds between checking active window (prevent high CPU usage)

# Default gesture mapping priority overrides (Phase 6)
DEFAULT_PRIORITY = 0
BROWSER_PRIORITY = 40
YOUTUBE_PRIORITY = 60
VSCODE_PRIORITY = 80
POWERPOINT_PRIORITY = 100

# ==========================================
# PHASE 6.1: PRESENTATION MODE
# ==========================================
GOOGLE_SLIDES_PRIORITY = 120
PRESENTATION_SWIPE_THRESHOLD = 0.95
PRESENTATION_COOLDOWN = 0.6  # 600ms cooldown to prevent double slides
LASER_POINTER_SPEED_MULTIPLIER = 0.15 # Ultra-smooth, slow laser
ENABLE_LASER_MODE = True
ENABLE_PRESENTATION_PROFILE = True
ENABLE_UI_SOUNDS = True
