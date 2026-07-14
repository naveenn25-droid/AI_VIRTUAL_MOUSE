PROFILE_NAME = "YouTube Profile"
PRIORITY = 100

PROFILE_MATCH = {
    "executables": ["chrome.exe", "msedge.exe", "firefox.exe", "brave.exe"],
    "title_contains": ["YouTube"]
}

MAPPINGS = {
    "AIR_TAP": "LEFT_CLICK",
    "DRAG": "DRAG",
    "RIGHT_CLICK": "RIGHT_CLICK",
    "SCROLL": "SCROLL",
    "ZOOM": "ZOOM",
    
    # YouTube Specific
    "SWIPE_RIGHT": "SKIP_FORWARD",
    "SWIPE_LEFT": "SKIP_BACK",
    "SWIPE_UP": "VOLUME_UP",
    "SWIPE_DOWN": "VOLUME_DOWN",
    "THREE_FINGERS": "FULLSCREEN"
    
    # Note: OPEN_PALM is intercepted by GlobalOverride for CLUTCH.
    # If we wanted PLAY_PAUSE here instead of CLUTCH, we'd need to adjust GlobalOverride rules.
}
