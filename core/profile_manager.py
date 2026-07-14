import os
import glob
import importlib.util
from core.event_bus import bus

class ProfileManager:
    def __init__(self):
        self.profiles = []
        self.active_profile = None
        self.active_profile_name = "Default Profile"
        self._load_profiles()

    def _load_profiles(self):
        """Scans profiles/ and profiles/custom/ for valid profiles."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        search_paths = [
            os.path.join(base_dir, "profiles", "*.py"),
            os.path.join(base_dir, "profiles", "custom", "*.py")
        ]
        
        for search_path in search_paths:
            for file_path in glob.glob(search_path):
                if os.path.basename(file_path) == "__init__.py":
                    continue
                    
                module_name = os.path.basename(file_path)[:-3]
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    if hasattr(module, "PROFILE_NAME") and hasattr(module, "PRIORITY") and hasattr(module, "MAPPINGS"):
                        self.profiles.append(module)
                        
        # Sort profiles by priority descending
        self.profiles.sort(key=lambda p: p.PRIORITY, reverse=True)
        self.update_active_profile({'executable': '', 'title': ''}) # Fallback to default

    def update_active_profile(self, context):
        """
        Selects the highest priority profile matching the current context.
        """
        executable = context.get('executable', '').lower()
        title = context.get('title', '').lower()
        
        best_match = None
        
        for profile in self.profiles:
            match_rules = getattr(profile, "PROFILE_MATCH", {})
            
            # Default profile matches if no rules
            if not match_rules:
                if not best_match:
                    best_match = profile
                continue
                
            # Check executables
            exe_matches = False
            if "executables" in match_rules:
                if executable in [e.lower() for e in match_rules["executables"]]:
                    exe_matches = True
            else:
                exe_matches = True # if no exe rule, it matches (e.g. just a title rule)
                
            # Check title
            title_matches = False
            if "title_contains" in match_rules:
                for t in match_rules["title_contains"]:
                    if t.lower() in title:
                        title_matches = True
                        break
            else:
                title_matches = True
                
            if exe_matches and title_matches:
                best_match = profile
                break # Since sorted by priority, first match is highest
                
        if best_match and best_match != self.active_profile:
            self.active_profile = best_match
            self.active_profile_name = best_match.PROFILE_NAME
            bus.emit("PROFILE_CHANGED", self.active_profile_name)

    def get_action_for_gesture(self, gesture):
        """Returns the mapped logical action for a given gesture in the active profile."""
        if not self.active_profile:
            return None
            
        if hasattr(self.active_profile, "get_mappings"):
            mappings = self.active_profile.get_mappings()
        else:
            mappings = getattr(self.active_profile, "MAPPINGS", {})
            
        return mappings.get(gesture)
