# GestureX

Touchless mouse control via hand gestures using your webcam. GestureX turns your hand into a mouse — move the cursor, click, scroll, and more without touching anything.

## Features

- **Two-Hand Control** — Right hand moves the cursor, left hand triggers clicks
- **Cursor Control** — Extend your right index finger to move the cursor
- **Left Click** — Raise your left index finger (from rest)
- **Right Click** — Raise left index + middle fingers together (from rest)
- **Scroll** — Right hand two-finger (index + middle) vertical swipe
- **Pause/Resume** — Press `Ctrl+Alt+G` or use the system tray menu
- **System Tray** — Status icon, pause toggle, sensitivity control
- **Low Latency** — One Euro Filter smoothing, <100ms perceived latency
- **Lighting Robust** — CLAHE preprocessing adapts to varying conditions

## Quick Start

### Prerequisites
- Python 3.10+
- Webcam

### Installation

```bash
git clone https://github.com/yourusername/GestureX.git
cd GestureX
python -m venv venv
source venv/Scripts/activate  # Windows
pip install -r requirements.txt
```

### Run

```bash
python -m gesturex.main
```

### Build Standalone

```bash
pip install -r requirements-dev.txt
build.bat  # Windows
```

Output: `dist/GestureX/GestureX.exe`

## Gesture Table

| Hand | Gesture | Action |
|---|---|---|
| Right | Extend index finger | Move cursor |
| Right | Extend index + middle, swipe up/down | Scroll |
| Left | Raise index finger (from rest) | Left click |
| Left | Raise index + middle together (from rest) | Right click |
| — | `Ctrl+Alt+G` / system tray | Pause/Resume |

## Configuration

Settings are stored in `%APPDATA%/GestureX/config.json`. Key parameters:

| Parameter | Default | Description |
|---|---|---|
| `smoother_min_cutoff` | 1.0 | One Euro Filter cutoff (lower = smoother) |
| `smoother_beta` | 0.007 | Speed coefficient (higher = more responsive) |
| `active_zone_ratio` | 0.55 | Fraction of camera frame used for cursor mapping |
| `trigger_click_cooldown_ms` | 400 | Minimum ms between left clicks |
| `right_click_cooldown_ms` | 500 | Minimum ms between right clicks |
| `show_debug_window` | false | Show OpenCV debug overlay |

## Project Structure

```
GestureX/
├── gesturex/                          # Main package
│   ├── __init__.py                    # Package init + version
│   ├── __main__.py                    # python -m gesturex entry
│   ├── main.py                        # Application entry point
│   ├── config.py                      # Settings persistence (JSON)
│   ├── tray_app.py                    # System tray UI (pystray)
│   ├── core/                          # Core pipeline modules
│   │   ├── camera_module.py           # Threaded camera capture
│   │   ├── hand_tracker.py            # MediaPipe Hands wrapper
│   │   ├── preprocessor.py            # CLAHE lighting normalization
│   │   └── smoother.py                # One Euro Filter
│   ├── gestures/                      # Gesture detection modules
│   │   ├── finger_state.py            # PIP angle finger detection
│   │   ├── gesture_engine.py          # Two-hand gesture orchestrator
│   │   ├── scroll_detector.py         # Two-finger scroll detection
│   │   ├── wave_detector.py           # Lateral wave detection (utility)
│   │   ├── pinch_detector.py          # Legacy — kept for reference
│   │   └── pause_detector.py          # Legacy — pause via hotkey/tray only
│   └── input/                         # Input/output modules
│       ├── mouse_controller.py        # pynput mouse wrapper
│       └── coordinate_mapper.py       # Camera-to-screen mapping
├── tests/                             # Test suite (49 tests)
├── docs/                              # Documentation
│   ├── ARCHITECTURE.md                # Technical architecture
│   └── GESTURES.md                    # Gesture guide
├── assets/
│   └── icon.png                       # Tray icon
├── build.bat                          # PyInstaller build script
├── gesturex.spec                      # PyInstaller spec
├── requirements.txt                   # Runtime dependencies
└── requirements-dev.txt               # Dev dependencies
```

## Troubleshooting

| Issue | Solution |
|---|---|
| Camera not detected | Check webcam connection, try `camera_index: 1` in config |
| High CPU usage | Ensure `model_complexity: 0` in config |
| Cursor jitter | Lower `smoother_min_cutoff` or increase `dead_zone_px` |
| False clicks | Increase `trigger_click_cooldown_ms` or `right_click_cooldown_ms` in config |
| DPI scaling wrong | App sets DPI awareness automatically; restart if changed |
| Dark/bright room | CLAHE handles this; ensure some ambient light |

## License

MIT
