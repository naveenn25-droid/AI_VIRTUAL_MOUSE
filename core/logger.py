import time
from datetime import datetime

class AILogger:
    def __init__(self):
        self.logs = []
        
    def log(self, category, message, details=None):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"{timestamp} | {category.upper()}: {message}"
        if details:
            log_entry += f" | {details}"
        self.logs.append(log_entry)
        print(log_entry)
        
    def get_recent_logs(self, count=10):
        return self.logs[-count:]

# Global logger instance
ai_logger = AILogger()
