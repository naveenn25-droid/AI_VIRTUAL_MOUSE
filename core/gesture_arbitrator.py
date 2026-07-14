class GestureArbitrator:
    # Priority rules as specified:
    # 1. Thumbs Up (Mode Toggle)
    # 2. Index Pinch (Drag/Click)
    # 3. Middle Pinch (Double Click)
    # 4. Ring Pinch (Right Click)
    # 5. Open Palm (Next Slide)
    # 6. Three Fingers (Previous Slide)
    # 7. Two Fingers (Scroll)
    PRIORITIES = {
        "PINCH_INDEX": 95,
        "PINCH_MIDDLE": 90,
        "PINCH_RING": 90,
        "OPEN_PALM": 80,
        "THREE_FINGERS": 80,
        "TWO_FINGERS": 70,
        "INDEX_POINT": 50,
        "THUMBS_UP": 15,
        "FIST": 10,
        "UNKNOWN": 0
    }
    
    @staticmethod
    def arbitrate(detected_gestures):
        """
        Receives a list of all gestures detected in the current frame.
        Returns the single gesture with the highest priority.
        """
        if not detected_gestures:
            return "UNKNOWN"
            
        # Ensure it's a list even if a single string was passed by mistake
        if isinstance(detected_gestures, str):
            detected_gestures = [detected_gestures]
            
        highest_priority = -1
        best_gesture = "UNKNOWN"
        
        for g in detected_gestures:
            priority = GestureArbitrator.PRIORITIES.get(g, 0)
            if priority > highest_priority:
                highest_priority = priority
                best_gesture = g
                
        return best_gesture
