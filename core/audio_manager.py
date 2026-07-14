import threading
import winsound
from core.event_bus import bus
import core.config_profiles as config_profiles

class AudioManager:
    def __init__(self):
        bus.subscribe("SOUND_EFFECT", self.play_sound)
        
        # Define frequencies (Hz) and durations (ms) for our UI sounds
        self.sounds = {
            "start_presentation": [(440, 150), (554, 150), (659, 300)], # A major arpeggio
            "exit_presentation": [(659, 150), (554, 150), (440, 300)],  # A major descending
            "swipe": [(800, 100)], # Quick high blip
            "laser_on": [(1200, 50), (1400, 50), (1600, 100)], # Zap up
            "laser_off": [(1600, 50), (1400, 50), (1200, 100)], # Zap down
        }

    def play_sound(self, sound_name):
        if not config_profiles.ENABLE_UI_SOUNDS:
            return
            
        if sound_name in self.sounds:
            # Play asynchronously using a daemon thread to prevent blocking OpenCV
            threading.Thread(target=self._play_sequence, args=(self.sounds[sound_name],), daemon=True).start()

    def _play_sequence(self, sequence):
        for freq, duration in sequence:
            winsound.Beep(freq, duration)
