import cv2
import mediapipe as mp
import pyautogui
import time
from mediapipe.tasks.python import vision
import os

# Resolve the hand landmark model relative to this script so execution is cwd-independent.
# Get the model path
model_path = os.path.join(os.path.dirname(__file__), "models/hand_landmarker.task")

if not os.path.exists(model_path):
    print(f"Error: Model file not found at {model_path}")
    print("Please run: python3 setup_models.py")
    exit(1)

# Configure a single-hand detector tuned for stable real-time tracking.
# Create HandLandmarker with the model
base_options = mp.tasks.BaseOptions(model_asset_path=model_path)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.7
)
hand_landmarker = vision.HandLandmarker.create_from_options(options)

# Open the default webcam (index 0).
mp_drawing = vision.drawing_utils

cap = cv2.VideoCapture(0)

last_action = ""
last_time = 0
# Prevent repeated key presses when a gesture is held across multiple frames.
cooldown = 1.5

# Screen and mouse setup
screen_w, screen_h = pyautogui.size()
pyautogui.FAILSAFE = False  # Prevent crash if mouse hits corner
pyautogui.PAUSE = 0         # CRITICAL: Removes the default 0.1s delay that causes extreme lag
smooth_factor = 1.0         # Set to 1.0 for instant 1:1 tracking (no smoothing lag)
prev_mouse_x, prev_mouse_y = screen_w // 2, screen_h // 2
prev_scroll_y = None        # Tracks y-coordinate for two-finger swiping
fist_start_time = None      # Requires holding fist to prevent accidental clicks

def fingers_up(hand_landmarks):
    """Detect which fingers are up based on landmarks"""
    tips = [8, 12, 16, 20]   # Fingertip indices
    pips = [6, 10, 14, 18]   # PIP joint indices

    fingers = []

    for tip, pip in zip(tips, pips):
        # If tip is above pip, finger is up
        if hand_landmarks[tip].y < hand_landmarks[pip].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

while True:

    success, frame = cap.read()

    if not success:
        break

    # Mirror the frame so hand movement feels natural to the person on camera.
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape

    # Convert BGR to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Create MediaPipe image
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    
    # Detect hand landmarks
    detection_result = hand_landmarker.detect(mp_image)

    # Show the last action if we are in cooldown, else Waiting
    if time.time() - last_time < cooldown:
        gesture = last_action
    else:
        gesture = "Waiting..."

    if detection_result.hand_landmarks:

        for hand_landmarks in detection_result.hand_landmarks:
            
            # Draw hand landmarks
            for landmark in hand_landmarks:
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                cv2.circle(frame, (x, y), 6, (0, 255, 0), -1) # Made landmarks bigger and filled
            
            # Draw connections between landmarks
            connections = [
                (0, 1), (1, 2), (2, 3), (3, 4),          # Thumb
                (5, 6), (6, 7), (7, 8),                  # Index
                (9, 10), (10, 11), (11, 12),             # Middle
                (13, 14), (14, 15), (15, 16),            # Ring
                (17, 18), (18, 19), (19, 20),            # Pinky
                (0, 5), (5, 9), (9, 13), (13, 17), (0, 17)  # Palm
            ]
            
            for connection in connections:
                start_idx, end_idx = connection
                start = hand_landmarks[start_idx]
                end = hand_landmarks[end_idx]
                x1, y1 = int(start.x * w), int(start.y * h)
                x2, y2 = int(end.x * w), int(end.y * h)
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 1)

            # Reduce detailed landmarks into a simple "how many fingers are up" signal.
            fingers = fingers_up(hand_landmarks)
            total = fingers.count(1)

            current_time = time.time()

            if total != 2:
                prev_scroll_y = None
                
            if total != 0:
                fist_start_time = None

            # Mouse Movement (1 finger up) - No cooldown needed
            if total == 1:
                index_tip = hand_landmarks[8]
                target_x = index_tip.x * screen_w
                target_y = index_tip.y * screen_h

                # Smooth the movement
                curr_x = prev_mouse_x + (target_x - prev_mouse_x) * smooth_factor
                curr_y = prev_mouse_y + (target_y - prev_mouse_y) * smooth_factor
                
                pyautogui.moveTo(curr_x, curr_y)
                prev_mouse_x, prev_mouse_y = curr_x, curr_y
                
                gesture = "Moving Mouse"
                last_action = "Moving Mouse"
                # Keep text on screen without completely blocking a subsequent click
                last_time = current_time - cooldown + 0.1 

            # Two Finger Swipe (Scroll for Shorts)
            elif total == 2:
                index_tip = hand_landmarks[8]
                current_y = index_tip.y * screen_h
                
                if prev_scroll_y is None:
                    prev_scroll_y = current_y
                
                delta_y = current_y - prev_scroll_y
                
                if current_time - last_time > cooldown:
                    if delta_y > 40:  # Hand moved down (Threshold lowered for easier swiping)
                        pyautogui.press("down")
                        last_action = "Next Short"
                        gesture = "Next Short"
                        last_time = current_time
                        prev_scroll_y = current_y
                    elif delta_y < -40: # Hand moved up
                        pyautogui.press("up")
                        last_action = "Prev Short"
                        gesture = "Prev Short"
                        last_time = current_time
                        prev_scroll_y = current_y
                else:
                    # Update anchor during cooldown so it doesn't snap afterwards
                    prev_scroll_y = current_y

            # Discrete Actions (require cooldown)
            elif current_time - last_time > cooldown:

                # FIST (0 fingers up) -> LEFT CLICK (Requires 0.3s hold)
                if total == 0:
                    if fist_start_time is None:
                        fist_start_time = current_time
                    elif current_time - fist_start_time > 0.3:
                        pyautogui.click()
                        last_action = "Left Click!"
                        gesture = "Left Click!"
                        last_time = current_time
                        fist_start_time = None

    cv2.putText(
        frame,
        gesture,
        (30, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("Google Slides Gesture Control", frame)

    # Press q in the preview window to stop the app.
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()