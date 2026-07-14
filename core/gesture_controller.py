from core.controllers.click_controller import ClickController
from core.controllers.drag_controller import DragController
from core.controllers.scroll_controller import ScrollController
from core.controllers.presentation_controller import PresentationController
from core.session_manager import session

class GestureController:
    def __init__(self):
        self.click_ctrl = ClickController()
        self.drag_ctrl = DragController()
        self.scroll_ctrl = ScrollController()
        self.presentation_ctrl = PresentationController()
        
    def update(self, arbitrated_gesture, hand_landmarks, dt):
        """
        The central hub that routes the final arbitrated gesture to all sub-controllers.
        """
        # 1. The Presentation Controller always receives the raw arbitrated gesture
        # because it needs to listen for the THUMBS_UP toggle, even in Desktop Mode.
        self.presentation_ctrl.update(arbitrated_gesture, hand_landmarks, dt)
        
        # 2. Desktop Mode Evaluation
        # Since controllers listen to PRESENTATION_MODE_ENTER/EXIT and pause themselves,
        # we can safely pass the arbitrated gesture down to all of them.
        self.drag_ctrl.update(arbitrated_gesture, hand_landmarks, dt)
        self.scroll_ctrl.update(arbitrated_gesture, hand_landmarks, dt)
        self.click_ctrl.update(arbitrated_gesture, hand_landmarks, dt)
