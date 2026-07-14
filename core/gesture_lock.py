class GestureLock:
    def __init__(self):
        self._active_lock = None
        
    def acquire(self, lock_type):
        if self._active_lock is None or self._active_lock == lock_type:
            self._active_lock = lock_type
            return True
        return False
        
    def release(self, lock_type):
        if self._active_lock == lock_type:
            self._active_lock = None
            return True
        return False
        
    def is_locked(self):
        return self._active_lock is not None
        
    def get_lock(self):
        return self._active_lock

gesture_lock = GestureLock()
