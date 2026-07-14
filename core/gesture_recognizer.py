import math
import core.config as config

class GestureRecognizer:
    def __init__(self):
        pass

    def get_distance(self, p1, p2):
        """Calculates 3D Euclidean distance between two MediaPipe landmarks."""
        return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)

    def count_fingers(self, hand_landmarks):
        """Counts how many fingers are extended."""
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        
        fingers_up = 0
        for tip, pip in zip(tips, pips):
            # If the tip is higher (lower y value) than the PIP joint, it's extended
            if hand_landmarks[tip].y < hand_landmarks[pip].y:
                fingers_up += 1
                
        # Check thumb (using x coordinate for thumb extension, simpler for flat hand)
        # Note: Thumb logic can be complex depending on hand orientation. 
        # For simplicity, we just check the 4 main fingers for most gestures.
        return fingers_up

    def is_thumb_index_pinch(self, hand_landmarks):
        """Detects if Thumb tip and Index tip are pinching."""
        thumb_tip = hand_landmarks[4]
        index_tip = hand_landmarks[8]
        dist = self.get_distance(thumb_tip, index_tip)
        return dist < config.PINCH_THRESHOLD
        
    def is_thumb_middle_pinch(self, hand_landmarks):
        """Detects if Thumb tip and Middle tip are pinching (used for Double Click)."""
        thumb_tip = hand_landmarks[4]
        middle_tip = hand_landmarks[12]
        dist = self.get_distance(thumb_tip, middle_tip)
        return dist < config.PINCH_THRESHOLD
        
    def is_thumb_extended(self, hand_landmarks):
        """
        Determines if the thumb is extended out (L-Shape) vs tucked in.
        Compares distance from thumb tip to pinky base vs thumb base to pinky base.
        """
        d_tip = self.get_distance(hand_landmarks[4], hand_landmarks[17])
        d_base = self.get_distance(hand_landmarks[2], hand_landmarks[17])
        # Increased to 2.1 to prevent Air Tap (Index Point) from accidentally triggering Zoom
        return d_tip > d_base * 2.1
        
    def get_palm_width(self, hand_landmarks):
        """Calculates 3D Euclidean distance across the palm (Index MCP to Pinky MCP)."""
        return self.get_distance(hand_landmarks[5], hand_landmarks[17])
        
    def get_normalized_index_pinch_distance(self, hand_landmarks):
        """Returns the Euclidean distance between Thumb and Index tip, normalized by palm width."""
        thumb_tip = hand_landmarks[4]
        index_tip = hand_landmarks[8]
        dist = self.get_distance(thumb_tip, index_tip)
        palm_width = self.get_palm_width(hand_landmarks)
        if palm_width < 1e-6:
            return 1.0
        return dist / palm_width
        
    def is_thumb_ring_pinch(self, hand_landmarks):
        """Detects Thumb and Ring pinch, normalized by palm width."""
        thumb_tip = hand_landmarks[4]
        ring_tip = hand_landmarks[16]
        dist = self.get_distance(thumb_tip, ring_tip)
        palm_width = self.get_palm_width(hand_landmarks)
        
        # Avoid division by zero
        if palm_width < 1e-6:
            return False
            
        normalized_dist = dist / palm_width
        return normalized_dist < config.RIGHT_CLICK_THRESHOLD

    def is_thumbs_up(self, hand_landmarks):
        """Detects if the thumb is pointing straight up while the hand is in a fist."""
        thumb_tip = hand_landmarks[4]
        thumb_ip = hand_landmarks[3]
        thumb_mcp = hand_landmarks[2]
        index_mcp = hand_landmarks[5]
        
        # Tip must be above IP, and IP above MCP (y-axis is inverted in camera coords)
        if thumb_tip.y < thumb_ip.y and thumb_ip.y < thumb_mcp.y:
            # Ensure it is relatively vertical (loosened from 0.2 to 0.4 for ease of use)
            if abs(thumb_tip.x - thumb_mcp.x) < 0.4:
                palm_width = self.get_palm_width(hand_landmarks)
                if palm_width > 1e-6:
                    # Thumb tip just needs to be above the index knuckle (loosened from 0.7 to 0.2)
                    if (index_mcp.y - thumb_tip.y) > (palm_width * 0.2):
                        return True
        return False

    def is_thumbs_down(self, hand_landmarks):
        """Detects if the thumb is pointing straight down while the hand is in a fist."""
        thumb_tip = hand_landmarks[4]
        thumb_ip = hand_landmarks[3]
        thumb_mcp = hand_landmarks[2]
        index_mcp = hand_landmarks[5]
        
        # Tip must be below IP, and IP below MCP (y-axis is inverted)
        if thumb_tip.y > thumb_ip.y and thumb_ip.y > thumb_mcp.y:
            if abs(thumb_tip.x - thumb_mcp.x) < 0.2:
                # Bulletproof check: Thumb tip must be significantly LOWER than the Index knuckle
                palm_width = self.get_palm_width(hand_landmarks)
                if palm_width > 1e-6:
                    if (thumb_tip.y - index_mcp.y) > (palm_width * 0.7):
                        return True
        return False

    def detect_gestures(self, hand_landmarks):
        """
        Analyzes the hand landmarks and returns a LIST of all recognized gestures.
        The Arbitrator will pick the best one.
        """
        if not hand_landmarks:
            return ["UNKNOWN"]
            
        detected = []
        fingers_up = self.count_fingers(hand_landmarks)
        
        # 1. explicit Peace Sign
        is_peace_sign = (fingers_up == 2 and 
                         hand_landmarks[8].y < hand_landmarks[6].y and 
                         hand_landmarks[12].y < hand_landmarks[10].y)
        if is_peace_sign:
            detected.append("TWO_FINGERS")
            
        # 2. Pinches
        if self.is_thumb_index_pinch(hand_landmarks):
            detected.append("PINCH_INDEX")
        if self.is_thumb_middle_pinch(hand_landmarks):
            detected.append("PINCH_MIDDLE")
        if self.is_thumb_ring_pinch(hand_landmarks):
            detected.append("PINCH_RING")
            
        # 3. Explicit Thumb Gestures
        is_pinching = (self.is_thumb_index_pinch(hand_landmarks) or 
                       self.is_thumb_middle_pinch(hand_landmarks) or 
                       self.is_thumb_ring_pinch(hand_landmarks))
                       
        if self.is_thumbs_up(hand_landmarks) and fingers_up == 0 and not is_pinching:
            detected.append("THUMBS_UP")
        if self.is_thumbs_down(hand_landmarks) and fingers_up == 0:
            detected.append("THUMBS_DOWN")
            
        # 4. Finger Counting
        if fingers_up == 0:
            detected.append("FIST")
        elif fingers_up == 1:
            if hand_landmarks[8].y < hand_landmarks[6].y:
                if self.is_thumb_extended(hand_landmarks):
                    detected.append("L_SHAPE")
                else:
                    detected.append("INDEX_POINT")
        elif fingers_up == 3:
            detected.append("THREE_FINGERS")
        elif fingers_up >= 4:
            detected.append("OPEN_PALM")
            
        if not detected:
            detected.append("UNKNOWN")
            
        return detected
