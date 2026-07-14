import pyautogui
import subprocess
import webbrowser
from core.event_bus import bus
from core.logger import ai_logger
from core.session_manager import session

class ExecutionLayer:
    def __init__(self):
        pyautogui.FAILSAFE = False
        self.is_dragging = False
        
        # Plugin mappings
        bus.subscribe("ACTION_MAPPED", self.on_action_mapped)
        
        # Native physical gestures mapped directly to OS
        bus.subscribe("GESTURE_LEFT_CLICK", lambda _: self._execute_mouse({"mouse_action": "CLICK"}))
        bus.subscribe("GESTURE_DOUBLE_CLICK", lambda _: self._execute_mouse({"mouse_action": "DOUBLE_CLICK"}))
        bus.subscribe("GESTURE_RIGHT_CLICK", lambda _: self._execute_mouse({"mouse_action": "RIGHT_CLICK"}))
        bus.subscribe("GESTURE_DRAG_START", lambda _: self._execute_mouse({"mouse_action": "DRAG_START"}))
        bus.subscribe("GESTURE_DRAG_END", lambda _: self._execute_mouse({"mouse_action": "DRAG_END"}))
        bus.subscribe("GESTURE_SCROLL", self.on_scroll)
        
        # Presentation mappings
        bus.subscribe("PRESENTATION_START", lambda _: self._execute_keyboard({"keys": ["f5"]}))
        bus.subscribe("PRESENTATION_NEXT_SLIDE", lambda _: self._execute_keyboard({"keys": ["right"]}))
        bus.subscribe("PRESENTATION_PREVIOUS_SLIDE", lambda _: self._execute_keyboard({"keys": ["left"]}))
        bus.subscribe("PRESENTATION_CLICK", lambda _: self._execute_mouse({"mouse_action": "CLICK"}))
        
    def on_scroll(self, data):
        amount = data.get("scroll_amount", 0)
        if amount != 0:
            pyautogui.scroll(amount)
            
    def on_action_mapped(self, data):
        action_obj = data.get("action_obj")
        if not action_obj:
            return
            
        if not self._is_safe_to_execute(action_obj):
            ai_logger.log("execution_error", "Safety check failed, execution aborted.")
            return
            
        self.dispatch(action_obj)

    def _is_safe_to_execute(self, action_obj):
        # Additional safety checks can be added here
        return True

    def dispatch(self, action_obj):
        action_type = action_obj.get("action")
        params = action_obj.get("parameters", {})
        plugin = action_obj.get("plugin", "system")
        
        ai_logger.log("execution", f"Dispatching {action_type} via {plugin}")
        
        try:
            if action_type == "KEYBOARD_SHORTCUT":
                self._execute_keyboard(params)
            elif action_type == "LAUNCH_PROCESS":
                self._execute_app(params)
            elif action_type == "BROWSER_SEARCH":
                self._execute_browser_search(params)
            elif action_type == "MOUSE_ACTION":
                self._execute_mouse(params)
            
            ai_logger.log("execution", f"SUCCESS: {action_type}")
            bus.emit("ACTION_EXECUTED", {"action": action_type, "data": params})
            
        except Exception as e:
            ai_logger.log("execution_error", f"Failed to execute {action_type}: {e}")

    def _execute_keyboard(self, params):
        keys = params.get("keys", [])
        if keys:
            pyautogui.hotkey(*keys)
            
    def _execute_app(self, params):
        process = params.get("process")
        if process:
            # os.system or subprocess
            ai_logger.log("execution", f"Launching process: {process}")
            
    def _execute_browser_search(self, params):
        query = params.get("query")
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")

    def _execute_mouse(self, params):
        action = params.get("mouse_action")
        if action == "CLICK":
            pyautogui.click()
        elif action == "DOUBLE_CLICK":
            pyautogui.doubleClick()
        elif action == "RIGHT_CLICK":
            pyautogui.rightClick()
        elif action == "DRAG_START":
            if not self.is_dragging:
                pyautogui.mouseDown()
                self.is_dragging = True
        elif action == "DRAG_END":
            if self.is_dragging:
                pyautogui.mouseUp()
                self.is_dragging = False
