# 🖱️ AI Virtual Mouse & Multimodal Gesture OS

A futuristic, contactless Human-Computer Interaction (HCI) system that transforms your webcam and voice into a virtual mouse and control interface. Powered by OpenCV, MediaPipe, and PyAutoGUI, this project enables real-time hand-tracking, precise desktop controls, slide automation, and context-aware voice commands.

---

## 🚀 Key Features

*   **Adaptive Cursor Control**: Real-time cursor tracking with custom velocity-based acceleration profiles (`PRECISION`, `BALANCED`, `FAST`, `EXTREME`) and noise-filtering.
*   **Physical Mouse Emulation**: Contactless clicking, dragging, and scrolling directly using hand gesture physics.
*   **Integrated Presentation Mode**: Control Google Slides slideshows, navigate slides, and use an animated virtual laser pointer with automatic idle fading.
*   **Multimodal Voice Assistant**: Execute spoken commands like application launching, media management, and web searches. Use Air Tap gestures to confirm/cancel actions.
*   **Interactive HUD**: Graphical Heads-Up Display showing system metrics (FPS, active application tracking, tracking states), active gestures, and voice waveform.

---

## 🖐️ Gesture Reference Guide

The system operates in two main modes: **Desktop Mode** and **Presentation Mode**.

### 💻 Desktop Mode (System Controls)

| Gesture | Action | Description |
| :--- | :--- | :--- |
| **`INDEX_POINT`** (1 Finger Up) | **Move Cursor** | Move cursor smoothly. Features auto-braking and stabilization when holding still. |
| **`PINCH_INDEX`** (Thumb + Index, <150ms) | **Left Click (Air Tap)** | Emulates a standard left mouse click. |
| **`PINCH_INDEX`** (Thumb + Index, >150ms) | **Drag & Drop** | Grabs window/item on hold, drags, and drops on release. |
| **`PINCH_MIDDLE`** (Thumb + Middle) | **Double Click** | Quick double click at the cursor position. |
| **`PINCH_RING`** (Thumb + Ring) | **Right Click** | Triggers right click context menus. |
| **`TWO_FINGERS`** (2 Fingers Up / Peace Sign) | **Vertical Scroll** | Locks cursor position and scrolls pages up/down based on hand movement velocity. |
| **`THUMBS_UP`** (Hold 0.8s) | **Enter Presentation Mode** | Toggles system state from Desktop to Presentation Mode. |

### 📊 Presentation Mode (Google Slides Controls)

| Gesture | Action | Description |
| :--- | :--- | :--- |
| **`INDEX_POINT`** (1 Finger Up) | **Virtual Laser Pointer** | Displays an animated virtual laser pointer on the slide, fading out after 2s of inactivity. |
| **`PINCH_INDEX`** (Thumb + Index) | **Click Links** | Clicks on links/interactive media inside slides. |
| **`THREE_FINGERS`** (3 Fingers Up) | **Next Slide** | Navigates to the next slide. |
| **`OPEN_PALM`** (Hold 0.7s) | **Previous Slide** | Navigates back to the previous slide. |
| **`TWO_FINGERS`** (2 Fingers Up) | **Start Slideshow** | Simulates `F5` key press to launch slide presentation mode. |
| **`FIST`** (Hold 0.8s) | **Exit Presentation Mode** | Toggles system state back to Desktop Mode. |

### 🎙️ Voice Intent Confirmation Overlay

When a critical voice command is registered, a floating confirmation window appears. Use the following gestures:
*   **`PINCH_INDEX` (Air Tap)**: **Confirm Action**
*   **`FIST`**: **Cancel Action**

---

## 🗣️ Multimodal Voice Commands

The system features real-time context-aware voice command recognition (available if a microphone and `PyAudio` are present).

*   **App Control**: `"Open [App Name]"` or `"Launch [App Name]"` (e.g. Chrome, Notepad).
*   **Google Search**: `"Search [Query]"` (launches query in default browser).
*   **Media Control**: `"Play"`, `"Pause"`, `"Next"`, `"Go back"` (adapts automatically for YouTube and Spotify active tabs).
*   **System Actions**: `"Copy"`, `"Paste"`.
*   **Destructive Actions**: `"Delete [Target]"` or `"Rename [Target]"` (triggers the on-screen gesture confirmation card).

---

## 🛠️ Installation & Setup

### Prerequisites
*   **Python**: Version `3.8` to `3.14` (Tested and verified on Windows with Python `3.14`).
*   **Webcam**: Built-in laptop webcam or external USB camera.

### Step 1: Clone or Navigate to the Project Folder
```powershell
cd .\gesture-control-main\
```

### Step 2: Set up a Python Virtual Environment
```powershell
# Create environment
python -m venv .venv

# Activate environment (PowerShell)
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```
> ⚠️ **Note**: `PyAudio` requires local C++ Build Tools compilation on Windows. If it fails to install, the other requirements will install successfully. The Voice Assistant will disable itself gracefully while keeping all Gesture controls fully operational.

### Step 4: Run the Model Verification Script
This downloads the official Google MediaPipe hand landmark tracking model:
```powershell
python setup_models.py
```

---

## ▶️ Running the App

The project contains two versions:

### 1. Basic Gesture App (Simple controls)
Ideal for lightweight presentation slides or basic click testing:
```powershell
python main.py
```

### 2. Advanced AI Multimodal OS (Full Features)
Launches the full cursor engine, advanced gestures, HUD display, and voice integrations:
```powershell
python main_advanced.py
```
*   **Exit**: Press **`q`** inside the camera preview window.
*   **Diagnostics**: Press **`d`** in the window to dump system health logs to your terminal.

---

## ⚙️ Configuration & Fine-Tuning
You can customize the gesture triggers, sensitivity, and behaviors in [`core/config.py`](file:///C:/gusture%20control%20ai/gesture-control-main/core/config.py):
*   `CURSOR_PROFILE`: Choose between `PRECISION`, `BALANCED`, `FAST`, or `EXTREME`.
*   `PINCH_THRESHOLD`: Adjusts pinch distance sensitivities.
*   `ACTIVE_LEFT_MARGIN` to `ACTIVE_BOTTOM_MARGIN`: Configures the virtual interaction box, ignoring hand movements near camera borders.
*   `SCROLL_SENSITIVITY` and `SCROLL_DEADZONE_PX`: Adjusts scrolling speed and stability.