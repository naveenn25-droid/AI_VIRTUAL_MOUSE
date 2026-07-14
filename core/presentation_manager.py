import time
from core.event_bus import bus

class PresentationManager:
    def __init__(self):
        self.state = "NORMAL"
        self.is_presenting = False
        
        self.thumbs_up_start = 0
        self.thumbs_down_start = 0
        
        self.still_time_start = 0
        self.has_triggered_action = False
        self.last_action_time = 0

    def update(self, confirmed_gesture, hand_velocity):
        """
        Global State Machine for Presentation Mode.
        Returns (current_state, logical_action_to_execute)
        """
        current_time = time.time()
        logical_action = None
        
        # Stability check (hand must be relatively still to hold a gesture)
        is_stable = hand_velocity < 0.15
        
        if self.state == "NORMAL":
            if confirmed_gesture == "THUMBS_UP" and is_stable:
                if self.thumbs_up_start == 0:
                    self.thumbs_up_start = current_time
                elif current_time - self.thumbs_up_start >= 0.7:
                    if not getattr(self, 'has_toggled_presentation', False):
                        self.state = "PRESENTING"
                        self.is_presenting = True
                        bus.emit("PRESENTATION_MODE_ENTER", {})
                        bus.emit("SOUND_EFFECT", "start_presentation")
                        self.has_toggled_presentation = True
            else:
                self.thumbs_up_start = 0
                if confirmed_gesture != "THUMBS_UP":
                    self.has_toggled_presentation = False
                
        elif self.state == "PRESENTING":
            if confirmed_gesture == "THUMBS_UP" and is_stable:
                if self.thumbs_up_start == 0:
                    self.thumbs_up_start = current_time
                elif current_time - self.thumbs_up_start >= 0.7:
                    if not getattr(self, 'has_toggled_presentation', False):
                        self.state = "NORMAL"
                        self.is_presenting = False
                        bus.emit("PRESENTATION_MODE_EXIT", {})
                        bus.emit("SOUND_EFFECT", "exit_presentation")
                        logical_action = "STOP_PRESENTATION"
                        self.has_toggled_presentation = True
            else:
                self.thumbs_up_start = 0
                if confirmed_gesture != "THUMBS_UP":
                    self.has_toggled_presentation = False
                
            # Slide Control Gestures
            if confirmed_gesture in ["OPEN_PALM", "THREE_FINGERS", "TWO_FINGERS"] and is_stable:
                if self.still_time_start == 0:
                    self.still_time_start = current_time
                    self.has_triggered_action = False
                    self.last_action_time = 0
                
                # Held for 0.5s
                if current_time - self.still_time_start >= 0.5:
                    if confirmed_gesture in ["OPEN_PALM", "THREE_FINGERS"]:
                        # Continuous repeat every 1.0s if held
                        if not self.has_triggered_action or (current_time - self.last_action_time >= 1.0):
                            if confirmed_gesture == "OPEN_PALM":
                                logical_action = "PREV_SLIDE"
                            elif confirmed_gesture == "THREE_FINGERS":
                                logical_action = "NEXT_SLIDE"
                                
                            self.has_triggered_action = True
                            self.last_action_time = current_time
                            
                    elif confirmed_gesture == "TWO_FINGERS":
                        # Toggle Slideshow (Single trigger only)
                        if not self.has_triggered_action:
                            if not getattr(self, 'slideshow_running', False):
                                logical_action = "START_PRESENTATION"
                                self.slideshow_running = True
                            else:
                                logical_action = "STOP_PRESENTATION"
                                self.slideshow_running = False
                                
                            self.has_triggered_action = True
                            
            elif confirmed_gesture not in ["TRANSITIONAL", "BUFFERING"]:
                self.still_time_start = 0
                
        return self.state, logical_action
