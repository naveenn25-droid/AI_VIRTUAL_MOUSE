# Configuration settings for the Professional AI Gesture Control System

# ==========================================
# VIRTUAL INTERACTION PLANE (High Confidence Zone)
# ==========================================
# Tracking safely pauses if your hand leaves this center region of the camera
# to prevent blur and jitter near the camera edges.
ACTIVE_LEFT_MARGIN = 0.1
ACTIVE_RIGHT_MARGIN = 0.9
ACTIVE_TOP_MARGIN = 0.1
ACTIVE_BOTTOM_MARGIN = 0.9

# ==========================================
# HYPER-RESPONSIVE CURSOR ENGINE (Phase 2.2)
# ==========================================

CURSOR_PROFILE = "BALANCED" # Options: PRECISION, BALANCED, FAST, EXTREME

_CURSOR_PROFILES = {
    "PRECISION": {
        "CURSOR_BASE_GAIN": 0.8,
        "CURSOR_MAX_GAIN": 3.0,
        "ACCELERATION_EXPONENT": 1.4,
        "MOMENTUM_FACTOR": 0.50,
        "PREDICTION_FACTOR": 0.50
    },
    "BALANCED": {
        "CURSOR_BASE_GAIN": 0.85,    # Medium-fast base sensitivity
        "CURSOR_MAX_GAIN": 2.2,      # Cap for fast swipes
        "ACCELERATION_EXPONENT": 1.45, # Smooth acceleration
        "MOMENTUM_FACTOR": 0.10,
        "PREDICTION_FACTOR": 0.15
    },
    "FAST": { # Original Phase 2.2 hyper-responsive preset
        "CURSOR_BASE_GAIN": 1.2,
        "CURSOR_MAX_GAIN": 6.0,
        "ACCELERATION_EXPONENT": 1.8,
        "MOMENTUM_FACTOR": 0.85,
        "PREDICTION_FACTOR": 1.15
    },
    "EXTREME": {
        "CURSOR_BASE_GAIN": 1.5,
        "CURSOR_MAX_GAIN": 8.0,
        "ACCELERATION_EXPONENT": 2.2,
        "MOMENTUM_FACTOR": 0.95,
        "PREDICTION_FACTOR": 1.3
    }
}

_active = _CURSOR_PROFILES.get(CURSOR_PROFILE, _CURSOR_PROFILES["BALANCED"])

# Cursor Feel
CURSOR_BASE_GAIN = _active["CURSOR_BASE_GAIN"]
CURSOR_MAX_GAIN = _active["CURSOR_MAX_GAIN"]
CURSOR_MIN_GAIN = 0.20

# Physics
ACCELERATION_EXPONENT = _active["ACCELERATION_EXPONENT"]
MOMENTUM_FACTOR = _active["MOMENTUM_FACTOR"]
MOTION_DAMPING = 0.92

# Prediction
PREDICTION_FACTOR = _active["PREDICTION_FACTOR"]
MAX_PREDICTION_DISTANCE = 45

# Precision
PRECISION_VELOCITY = 0.025
PRECISION_GAIN = 0.20

# Intelligent Motion Stop
ENABLE_AUTO_BRAKE = True
STOP_VELOCITY_THRESHOLD = 0.004
STATIONARY_FRAME_COUNT = 3
MIN_CURSOR_DELTA = 3
DISABLE_PREDICTION_WHEN_IDLE = True
RESET_MOMENTUM_ON_STOP = True

# Smoothing (1.0 = instant/no smoothing, 0.0 = completely frozen)
SMOOTHING_FAST = 0.35  # Fast enough to not lag behind hand
SMOOTHING_NORMAL = 0.18 # Buttery smooth for normal movement
SMOOTHING_SLOW = 0.08   # Highly stabilized for fine clicking

# Noise Handling
CONFIDENCE_SMOOTHING = True
MIN_TRACKING_CONFIDENCE = 0.65

# Features
ENABLE_FRAME_TIME_COMPENSATION = True
ENABLE_MOMENTUM = False
ENABLE_DYNAMIC_GAIN = True
ENABLE_AUTO_CALIBRATION = True

# Relative Touchpad
TOUCHPAD_MODE = True

# Kalman Filter Base Parameters
KALMAN_MEASUREMENT_NOISE = 10.0
KALMAN_PROCESS_NOISE = 0.01

# ==========================================
# GESTURE RECOGNITION & SAFETY ENGINE
# ==========================================
PINCH_THRESHOLD = 0.045      # Loosened slightly: 0.035 was too strict for angled camera views
SAFETY_BUFFER_SIZE = 8       # Reduced from 10: Makes click detection faster (~260ms at 30 FPS)
CONFIDENCE_THRESHOLD = 0.75  # 6 out of 8 frames must match to confirm a gesture
ACTION_COOLDOWN = 0.5        # Seconds to wait after a discrete action before allowing another

# ==========================================
# SCROLL ENGINE (Adaptive Touchpad Scroll)
# ==========================================
SCROLL_BASE_SENSITIVITY = 1500.0  
SCROLL_DEAD_ZONE = 0.005 # Camera-space movement required to trigger scroll
SCROLL_ACCELERATION_EXPONENT = 1.8 # Exponential scroll acceleration

# ==========================================
# ZOOM ENGINE (L-Shape Adaptive Zoom)
# ==========================================
ZOOM_BASE_SENSITIVITY = 50.0
ZOOM_DEAD_ZONE = 0.01  # Distance change required to trigger a zoom step
ZOOM_ACCELERATION_EXPONENT = 1.5

# ==========================================
# RIGHT CLICK ENGINE (Thumb + Ring Pinch)
# ==========================================
RIGHT_CLICK_THRESHOLD = 0.35         # Normalized to Palm Width
RIGHT_CLICK_MIN_FRAMES = 12          # ~350ms hold time
RIGHT_CLICK_CONFIDENCE = 0.95        # 95% confidence required
RIGHT_CLICK_COOLDOWN = 0.75          # 750ms cooldown between clicks
RIGHT_CLICK_VISUAL_TIMEOUT = 0.5     # 500ms visual confirmation display
MAX_HAND_VELOCITY_FOR_CLICK = 0.05   # Maximum hand speed allowed to register a right click

# ==========================================
# AIR TAP ENGINE (Left Click)
# ==========================================
AIR_TAP_PINCH_THRESHOLD = 0.5
AIR_TAP_RELEASE_THRESHOLD = 0.65
AIR_TAP_MIN_CLOSING_VELOCITY = -0.2 # Distance decrease per second (very lenient)
AIR_TAP_MIN_OPENING_VELOCITY = 0.2  # Distance increase per second (very lenient)
AIR_TAP_MAX_DURATION = 0.8          # Allow up to 800ms for a tap (casual users might be slow)
AIR_TAP_CONFIDENCE = 0.95
AIR_TAP_COOLDOWN = 0.4
AIR_TAP_MAX_HAND_VELOCITY = 0.4     # Allow moderate hand movement while clicking
AIR_TAP_VISUAL_TIMEOUT = 0.5

# ==========================================
# DRAG ENGINE (Dedicated Drag)
# ==========================================
DRAG_PINCH_THRESHOLD = 0.5
DRAG_MIN_FRAMES = 10      # ~300ms hold
DRAG_CONFIDENCE = 0.95
DRAG_COOLDOWN = 0.5
DRAG_RELEASE_THRESHOLD = 0.7
DRAG_MAX_HAND_VELOCITY = 0.1

# ==========================================
# PHASE 7.6 GESTURE CONTROLLER SYSTEM
# ==========================================

# Gesture Confidence Gate
CONFIDENCE_GATE_FRAMES = 3  # Frames gesture must be stable to be accepted

# Click Controller
CLICK_LEFT_COOLDOWN = 0.3
CLICK_DOUBLE_COOLDOWN = 0.5
CLICK_RIGHT_COOLDOWN = 0.5

# Presentation Controller
PRESENTATION_HOLD_TIME = 0.8
PRESENTATION_MAX_WRIST_VELOCITY = 0.03
PRESENTATION_COOLDOWN_TIME = 0.8
PRESENTATION_GRACE_FRAMES = 3
PRESENTATION_NAV_COOLDOWN = 0.7

# Scroll Controller
SCROLL_DEADZONE_PX = 8
SCROLL_SENSITIVITY = 120.0 # Multiplier for velocity (increased for faster scrolling)
SCROLL_MAX_SPEED = 500     # Clamp max scroll lines
SCROLL_LOW_PASS_ALPHA = 0.15 # Stronger low-pass filter for buttery smoothness
