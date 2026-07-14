import time
try:
    import win32gui
    import win32process
    import psutil
except ImportError:
    win32gui, win32process, psutil = None, None, None

import core.config_profiles as cp
from core.session_manager import session
from core.logger import ai_logger

class ContextManager:
    def __init__(self):
        self.last_poll_time = 0
        self.active_hwnd = None
        
        self.current_app_name = "Desktop"
        self.current_window_title = ""
        self.current_executable = ""
        self.browser_website = ""

    def get_active_context(self):
        if not cp.ENABLE_CONTEXT_AWARENESS or not win32gui:
            return self._current_context()

        current_time = time.time()
        if current_time - self.last_poll_time < cp.CONTEXT_POLL_INTERVAL:
            return self._current_context()
            
        self.last_poll_time = current_time
        hwnd = win32gui.GetForegroundWindow()
        
        if hwnd != self.active_hwnd and hwnd != 0:
            self.active_hwnd = hwnd
            try:
                title = win32gui.GetWindowText(hwnd)
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                process = psutil.Process(pid)
                exe_name = process.name().lower()
                
                self.current_window_title = title
                self.current_executable = exe_name
                self.browser_website = ""
                
                if exe_name == "explorer.exe":
                    self.current_app_name = "File Explorer"
                elif exe_name in ["chrome.exe", "msedge.exe", "firefox.exe", "brave.exe"]:
                    self.current_app_name = "Browser"
                    # Heuristically parse website from title
                    if "YouTube" in title:
                        self.browser_website = "YouTube"
                    elif "Spotify" in title:
                        self.browser_website = "Spotify"
                    elif "Google Search" in title:
                        self.browser_website = "Google"
                elif exe_name == "powerpnt.exe":
                    self.current_app_name = "PowerPoint"
                elif exe_name == "code.exe":
                    self.current_app_name = "VS Code"
                else:
                    self.current_app_name = exe_name
                
                # Update Session Manager
                session.current_app = self.current_app_name
                ai_logger.log("context", f"App: {self.current_app_name} | Title: {title}")
                    
            except Exception as e:
                pass
                
        return self._current_context()
        
    def _current_context(self):
        return {
            'app_name': self.current_app_name,
            'title': self.current_window_title,
            'executable': self.current_executable,
            'website': self.browser_website
        }
