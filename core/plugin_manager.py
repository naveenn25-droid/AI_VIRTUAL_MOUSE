import os
import importlib.util
from core.event_bus import bus
from core.session_manager import session
from core.logger import ai_logger

class PluginManager:
    def __init__(self):
        self.plugins = []
        self._discover_plugins()
        bus.subscribe("GESTURE_CONFIRMED", self.on_gesture_confirmed)

    def _discover_plugins(self):
        base_dir = os.path.join(os.path.dirname(__file__), "..", "plugins")
        if not os.path.exists(base_dir):
            return
            
        for category in os.listdir(base_dir):
            cat_path = os.path.join(base_dir, category)
            if not os.path.isdir(cat_path) or category.startswith("__"):
                continue
                
            for plugin_name in os.listdir(cat_path):
                plugin_path = os.path.join(cat_path, plugin_name, "plugin.py")
                if os.path.isfile(plugin_path):
                    self._load_plugin(plugin_path, f"plugins.{category}.{plugin_name}.plugin")

    def _load_plugin(self, filepath, module_name):
        try:
            spec = importlib.util.spec_from_file_location(module_name, filepath)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, "PLUGIN_INFO") and hasattr(module, "supports") and hasattr(module, "resolve"):
                self.plugins.append(module)
                ai_logger.log("plugin", f"Loaded plugin: {module.PLUGIN_INFO['name']}")
        except Exception as e:
            ai_logger.log("plugin_error", f"Failed to load {module_name}: {e}")

    def on_gesture_confirmed(self, data):
        pending_intent = data.get("pending_intent")
        
        best_plugin = None
        highest_priority = -1
        
        for plugin in self.plugins:
            if plugin.supports(pending_intent):
                priority = plugin.PLUGIN_INFO.get("priority", 0)
                if priority > highest_priority:
                    highest_priority = priority
                    best_plugin = plugin
                    
        if best_plugin:
            action_obj = best_plugin.resolve(pending_intent)
            if action_obj:
                ai_logger.log("plugin", f"Resolved action via {best_plugin.PLUGIN_INFO['name']}")
                bus.emit("ACTION_MAPPED", {"action_obj": action_obj})
            else:
                ai_logger.log("plugin", f"Plugin {best_plugin.PLUGIN_INFO['name']} failed to resolve intent.")
        else:
            ai_logger.log("plugin", "No plugin supports this intent. Using default mapping.")
            action_obj = {
                "action": pending_intent.get("action"),
                "parameters": {"target": pending_intent.get("target")},
                "plugin": "default"
            }
            bus.emit("ACTION_MAPPED", {"action_obj": action_obj})
