PLUGIN_INFO = {
    "name": "Chrome Browser",
    "priority": 100,
    "executables": ["chrome.exe"],
    "title_keywords": ["Google Chrome"]
}

SUPPORTED_INTENTS = ["OPEN_APPLICATION", "WEB_SEARCH", "CLOSE_TAB"]

def supports(intent):
    from core.session_manager import session
    
    action = intent.get("action")
    if action == "OPEN_APPLICATION" and intent.get("target") == "chrome":
        return True
        
    if session.current_app == "Browser":
        return action in SUPPORTED_INTENTS
        
    return False

def resolve(intent):
    action = intent.get("action")
    
    if action == "OPEN_APPLICATION":
        return {
            "action": "LAUNCH_PROCESS",
            "parameters": {"process": "chrome.exe"},
            "plugin": "chrome"
        }
    elif action == "WEB_SEARCH":
        return {
            "action": "BROWSER_SEARCH",
            "parameters": {"query": intent.get("target")},
            "plugin": "chrome"
        }
    elif action == "CLOSE_TAB":
        return {
            "action": "KEYBOARD_SHORTCUT",
            "parameters": {"keys": ["ctrl", "w"]},
            "plugin": "chrome"
        }
        
    return None
