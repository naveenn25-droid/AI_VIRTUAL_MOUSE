import pyautogui
import numpy as np
from filterpy.kalman import KalmanFilter
import time
import math
import core.config as config

class CursorEngine:
    def __init__(self):
        # Disable pyautogui failsafe and pause for maximum performance
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0
        
        self.screen_w, self.screen_h = pyautogui.size()
        
        # Initialize 6D Kalman Filter: [x, y, vx, vy, ax, ay]
        self.kf = KalmanFilter(dim_x=6, dim_z=2)
        self.kf.x = np.array([self.screen_w / 2, self.screen_h / 2, 0, 0, 0, 0])
        
        # Measurement function (we only measure x, y)
        self.kf.H = np.array([
            [1, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0]
        ])
        
        self.kf.R = np.eye(2) * config.KALMAN_MEASUREMENT_NOISE
        
        self.precision_mode = False
        self.kf.Q *= config.KALMAN_PROCESS_NOISE
        self.kf.P *= 10.0
        
        self.last_time = time.time()
        
        # Internal positions
        self.ema_x = self.screen_w / 2.0
        self.ema_y = self.screen_h / 2.0
        
        # Relative Tracking State
        self.prev_raw_x = None
        self.prev_raw_y = None
        self.needs_reset = True
        
        # Momentum State
        self.momentum_vx = 0.0
        self.momentum_vy = 0.0
        self.stationary_frames = 0
        
        # Debug state
        self.last_velocity = 0
        self.active_alpha = config.SMOOTHING_NORMAL
        
        # Stats for Diagnostic HUD
        self.raw_mapped_x = self.ema_x
        self.raw_mapped_y = self.ema_y

    def reset_tracking(self):
        """Called when Clutch gesture ends, to prevent cursor jumping."""
        self.needs_reset = True
        self.momentum_vx = 0.0
        self.momentum_vy = 0.0
        self.last_velocity = 0.0

    def get_interaction_box(self, cam_w, cam_h):
        """Returns the High Confidence Zone for the debug HUD."""
        x1 = int(config.ACTIVE_LEFT_MARGIN * cam_w)
        y1 = int(config.ACTIVE_TOP_MARGIN * cam_h)
        x2 = int(config.ACTIVE_RIGHT_MARGIN * cam_w)
        y2 = int(config.ACTIVE_BOTTOM_MARGIN * cam_h)
        return (x1, y1, x2, y2)

    def update(self, raw_x, raw_y, tracking_confidence=1.0):
        """
        Hyper-Responsive Precision Touchpad Engine
        1. Frame-Time Compensation
        2. Dynamic Acceleration Curve
        3. Momentum & Motion Damping
        4. Deadband Filtering
        5. Kalman Motion Prediction
        6. Adaptive Confidence Smoothing
        """
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time
        
        if dt <= 0:
            dt = 1.0 / 30.0
            
        # Update Kalman State Transition Matrix with actual dt
        dt2 = 0.5 * (dt ** 2)
        self.kf.F = np.array([
            [1, 0, dt, 0, dt2, 0],
            [0, 1, 0, dt, 0, dt2],
            [0, 0, 1, 0, dt, 0],
            [0, 0, 0, 1, 0, dt],
            [0, 0, 0, 0, 1, 0],
            [0, 0, 0, 0, 0, 1]
        ])

        if self.needs_reset:
            self.prev_raw_x = raw_x
            self.prev_raw_y = raw_y
            self.needs_reset = False
            self.momentum_vx = 0.0
            self.momentum_vy = 0.0
            self.kf.x = np.array([self.ema_x, self.ema_y, 0, 0, 0, 0])
            return int(self.ema_x), int(self.ema_y)
            
        # 1. Raw Velocity Calculation
        raw_dx = raw_x - self.prev_raw_x
        raw_dy = raw_y - self.prev_raw_y
        self.prev_raw_x = raw_x
        self.prev_raw_y = raw_y
        
        raw_velocity = math.hypot(raw_dx, raw_dy)
        self.last_velocity = raw_velocity
        self.precision_mode = (raw_velocity < config.PRECISION_VELOCITY)
        
        # 1.1 Intelligent Motion Stop Detection
        if raw_velocity < config.STOP_VELOCITY_THRESHOLD:
            self.stationary_frames += 1
        else:
            self.stationary_frames = 0
            
        is_stationary = (self.stationary_frames >= config.STATIONARY_FRAME_COUNT)
        
        if is_stationary and config.RESET_MOMENTUM_ON_STOP:
            self.momentum_vx = 0.0
            self.momentum_vy = 0.0
        
        if raw_velocity == 0 or (config.ENABLE_AUTO_BRAKE and is_stationary):
            target_dx, target_dy = 0.0, 0.0
        else:
            # 2. Adaptive Acceleration Curve & Precision Zone
            gain = config.CURSOR_BASE_GAIN
            
            if config.ENABLE_DYNAMIC_GAIN:
                # Scale velocity into a usable range for the exponent
                v_factor = raw_velocity * 100.0
                accel_gain = v_factor ** config.ACCELERATION_EXPONENT
                gain = config.CURSOR_BASE_GAIN * accel_gain
                
                # Clamp gain
                gain = max(config.CURSOR_MIN_GAIN, min(gain, config.CURSOR_MAX_GAIN))
                
                # Dynamic Precision Zone
                if raw_velocity < config.PRECISION_VELOCITY:
                    # Smoothly transition into precision mode
                    ratio = raw_velocity / config.PRECISION_VELOCITY
                    gain *= (config.PRECISION_GAIN + (1.0 - config.PRECISION_GAIN) * ratio)
            
            # 3. Frame-Time Compensation
            if config.ENABLE_FRAME_TIME_COMPENSATION:
                dt_ratio = dt / (1.0 / 30.0) # Normalize to 30 FPS
                gain *= dt_ratio
                
            target_dx = raw_dx * gain
            target_dy = raw_dy * gain

        # 4. Momentum Engine & Motion Damping
        if config.ENABLE_MOMENTUM:
            if raw_velocity == 0:
                # Finger stopped: ease into the stop over time (Damping)
                responsiveness = config.MOTION_DAMPING
            else:
                # Finger moving: blend with inertia (Momentum)
                responsiveness = 1.0 - config.MOMENTUM_FACTOR
                
            self.momentum_vx = self.momentum_vx + (target_dx - self.momentum_vx) * responsiveness
            self.momentum_vy = self.momentum_vy + (target_dy - self.momentum_vy) * responsiveness
            
            effective_dx = self.momentum_vx
            effective_dy = self.momentum_vy
        else:
            effective_dx = target_dx
            effective_dy = target_dy
            
        # Convert to screen pixels
        screen_dx = effective_dx * self.screen_w
        screen_dy = effective_dy * self.screen_h
        
        # 5. Tiny Deadband (Ignore micro jitter, keep responsiveness)
        pixel_dist = math.hypot(screen_dx, screen_dy)
        if pixel_dist < config.MIN_CURSOR_DELTA:
            screen_dx = 0.0
            screen_dy = 0.0
        elif pixel_dist < (config.MIN_CURSOR_DELTA + 4.0):
            scale = (pixel_dist - config.MIN_CURSOR_DELTA) / 4.0 # Scale 0.0 to 1.0
            screen_dx *= scale
            screen_dy *= scale
            
        # Update Absolute Target
        target_x = self.ema_x + screen_dx
        target_y = self.ema_y + screen_dy
        
        target_x = np.clip(target_x, 0, self.screen_w)
        target_y = np.clip(target_y, 0, self.screen_h)
        
        self.raw_mapped_x = target_x
        self.raw_mapped_y = target_y
        
        # 6. Kalman Filter Update & Prediction
        self.kf.predict()
        self.kf.update([target_x, target_y])
        
        kf_x, kf_y = self.kf.x[0], self.kf.x[1]
        kf_vx, kf_vy = self.kf.x[2], self.kf.x[3]
        kf_ax, kf_ay = self.kf.x[4], self.kf.x[5]
        
        # Predict future position using Velocity and Acceleration
        is_stationary = (self.stationary_frames >= config.STATIONARY_FRAME_COUNT)
        if is_stationary and config.DISABLE_PREDICTION_WHEN_IDLE:
            dt_pred = 0.0
        else:
            dt_pred = dt * config.PREDICTION_FACTOR
            
        dt_pred_sq = 0.5 * (dt_pred ** 2)
        
        pred_x = kf_x + (kf_vx * dt_pred) + (kf_ax * dt_pred_sq)
        pred_y = kf_y + (kf_vy * dt_pred) + (kf_ay * dt_pred_sq)
        
        # Clamp prediction distance to prevent wild jumps on lag spikes
        pred_dist = math.hypot(pred_x - kf_x, pred_y - kf_y)
        if pred_dist > config.MAX_PREDICTION_DISTANCE:
            scale = config.MAX_PREDICTION_DISTANCE / pred_dist
            pred_x = kf_x + (pred_x - kf_x) * scale
            pred_y = kf_y + (pred_y - kf_y) * scale
            
        # 7. Adaptive Confidence Smoothing
        # Map velocity to a smoothing factor
        if raw_velocity > 0.05:
            base_alpha = config.SMOOTHING_FAST
        elif raw_velocity < 0.01:
            base_alpha = config.SMOOTHING_SLOW
        else:
            # Interpolate
            ratio = (raw_velocity - 0.01) / (0.05 - 0.01)
            base_alpha = config.SMOOTHING_SLOW + ratio * (config.SMOOTHING_FAST - config.SMOOTHING_SLOW)
            
        if config.CONFIDENCE_SMOOTHING:
            # Drop alpha (increase smoothing) if confidence is low
            if tracking_confidence < config.MIN_TRACKING_CONFIDENCE:
                confidence_penalty = tracking_confidence / config.MIN_TRACKING_CONFIDENCE
                base_alpha *= max(0.2, confidence_penalty) # Never drop below 20% of base alpha
                
        self.active_alpha = base_alpha
        
        # Final EMA Application
        self.ema_x = self.ema_x + (pred_x - self.ema_x) * self.active_alpha
        self.ema_y = self.ema_y + (pred_y - self.ema_y) * self.active_alpha
        
        self.ema_x = np.clip(self.ema_x, 0, self.screen_w)
        self.ema_y = np.clip(self.ema_y, 0, self.screen_h)
        
        smooth_x = int(self.ema_x)
        smooth_y = int(self.ema_y)
        
        pyautogui.moveTo(smooth_x, smooth_y)
        
        return smooth_x, smooth_y
