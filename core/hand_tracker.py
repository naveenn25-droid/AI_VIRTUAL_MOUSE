import cv2
import mediapipe as mp
import os
from mediapipe.tasks.python import vision

class HandTracker:
    def __init__(self, model_path=None):
        if model_path is None:
            # Default to the models directory one level up
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "hand_landmarker.task")
            
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"MediaPipe model not found at {model_path}. Please run setup_models.py.")
            
        base_options = mp.tasks.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
    def process_frame(self, frame, timestamp_ms):
        """
        Process a BGR frame from OpenCV, returns the detection result.
        Requires a strictly increasing timestamp_ms.
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detect hand landmarks (VIDEO mode uses tracking)
        result = self.detector.detect_for_video(mp_image, timestamp_ms)
        return result
        
    def draw_landmarks(self, frame, detection_result):
        """
        Draw elegant landmarks onto the frame.
        """
        if not detection_result.hand_landmarks:
            return frame
            
        h, w, _ = frame.shape
        
        for hand_landmarks in detection_result.hand_landmarks:
            # Draw connections with a glowing effect (multiple lines with decreasing thickness)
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
                
                # Glow effect
                cv2.line(frame, (x1, y1), (x2, y2), (255, 255, 255), 4) # Outer glow
                cv2.line(frame, (x1, y1), (x2, y2), (255, 100, 0), 2)   # Inner core

            # Draw nodes
            for landmark in hand_landmarks:
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                cv2.circle(frame, (x, y), 5, (255, 255, 255), -1)
                cv2.circle(frame, (x, y), 3, (255, 100, 0), -1)
                
        return frame
