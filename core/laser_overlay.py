import sys
import multiprocessing
import time
import math

try:
    from PyQt6.QtWidgets import QApplication, QWidget
    from PyQt6.QtCore import Qt, QTimer, QPoint
    from PyQt6.QtGui import QPainter, QColor, QBrush
    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False

def run_overlay_pyqt6(coord_queue, visibility_queue):
    class LaserOverlayWindow(QWidget):
        def __init__(self):
            super().__init__()
            self.is_active = False
            
            # Make the window click-through, always on top, and borderless
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint | 
                Qt.WindowType.WindowStaysOnTopHint | 
                Qt.WindowType.Tool | 
                Qt.WindowType.WindowTransparentForInput
            )
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self.showFullScreen()
            
            self.target_x = 0
            self.target_y = 0
            self.current_radius = 0.0
            self.target_radius = 0.0
            
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.update_overlay)
            self.timer.start(16) # ~60fps
            self.pulse_time = 0.0
            
        def update_overlay(self):
            while not visibility_queue.empty():
                msg = visibility_queue.get_nowait()
                if isinstance(msg, tuple):
                    self.is_active, self.target_opacity = msg
                else:
                    self.is_active = msg
                    self.target_opacity = 1.0
                self.target_radius = 15.0 if self.is_active else 0.0
                
            while not coord_queue.empty():
                self.target_x, self.target_y = coord_queue.get_nowait()
                
            # Smooth interpolation for fade in/out
            self.current_radius += (self.target_radius - self.current_radius) * 0.2
            
            if self.current_radius > 0.5:
                self.pulse_time += 0.1
                self.update()
            elif not self.is_active:
                self.update()
                
        def paintEvent(self, event):
            if self.current_radius <= 0.5: return
            
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # Subtle pulsing effect
            pulse = math.sin(self.pulse_time) * 3.0
            r = self.current_radius + pulse
            
            # Draw glowing blue orb
            painter.setBrush(QBrush(QColor(0, 150, 255, int(180 * getattr(self, 'target_opacity', 1.0)))))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QPoint(int(self.target_x), int(self.target_y)), int(r), int(r))
            
            # White core
            painter.setBrush(QBrush(QColor(255, 255, 255, int(255 * getattr(self, 'target_opacity', 1.0)))))
            painter.drawEllipse(QPoint(int(self.target_x), int(self.target_y)), int(r*0.4), int(r*0.4))
            
    app = QApplication(sys.argv)
    window = LaserOverlayWindow()
    sys.exit(app.exec())

def run_overlay_tkinter(coord_queue, visibility_queue):
    import tkinter as tk
    root = tk.Tk()
    root.attributes("-alpha", 0.9)
    root.attributes("-transparentcolor", "black")
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.state("zoomed")
    root.config(bg="black")
    
    canvas = tk.Canvas(root, bg="black", highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    
    state = {'x': 0, 'y': 0, 'active': False, 'radius': 0.0, 'pulse': 0.0}
    
    def update():
        while not visibility_queue.empty():
            msg = visibility_queue.get_nowait()
            if isinstance(msg, tuple):
                state['active'], state['opacity'] = msg
            else:
                state['active'] = msg
                state['opacity'] = 1.0
        while not coord_queue.empty():
            state['x'], state['y'] = coord_queue.get_nowait()
            
        target_r = 15.0 if state['active'] else 0.0
        state['radius'] += (target_r - state['radius']) * 0.2
        
        canvas.delete("all")
        if state['radius'] > 0.5:
            state['pulse'] += 0.1
            r = state['radius'] + math.sin(state['pulse']) * 3.0
            x, y = state['x'], state['y']
            canvas.create_oval(x-r, y-r, x+r, y+r, fill="#0096FF", outline="")
            canvas.create_oval(x-r*0.4, y-r*0.4, x+r*0.4, y+r*0.4, fill="white", outline="")
            
        root.after(16, update)
        
    update()
    root.mainloop()

class LaserOverlayManager:
    def __init__(self):
        self.coord_queue = multiprocessing.Queue()
        self.visibility_queue = multiprocessing.Queue()
        
        target = run_overlay_pyqt6 if HAS_PYQT6 else run_overlay_tkinter
        self.process = multiprocessing.Process(
            target=target, 
            args=(self.coord_queue, self.visibility_queue), 
            daemon=True
        )
        self.process.start()
        
    def update(self, x, y, is_active, opacity=1.0):
        # Empty queues if they build up to prevent memory leak
        while self.coord_queue.qsize() > 2:
            try: self.coord_queue.get_nowait()
            except: pass
            
        self.coord_queue.put((x, y))
        self.visibility_queue.put((is_active, opacity))
