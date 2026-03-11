# GestureX

Touchless mouse control via hand gestures using your webcam. GestureX turns your hand into a mouse — move the cursor, click, scroll, and more without touching anything.

## Features

- **Cursor Control** — Move cursor by pointing with your index finger
- **Left Click** — Pinch thumb and index finger together
- **Right Click** — Bend middle finger while index is extended
- **Scroll** — Two-finger (index + middle) vertical swipe
- **Pause/Resume** — Close fist or press `Ctrl+Alt+G`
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

| Gesture | Action | How |
|---|---|---|
| Point index finger | Move cursor | Extend index finger, move hand |
| Pinch (thumb + index) | Left click | Touch thumb tip to index tip, hold ~150ms |
| Bend middle finger | Right click | Keep index extended, bend middle finger |
| Two-finger swipe | Scroll | Index + middle extended, swipe up/down |
| Closed fist | Pause/Resume | Close all fingers for ~5 frames |
| `Ctrl+Alt+G` | Pause/Resume | Global hotkey from any application |

## Configuration

Settings are stored in `%APPDATA%/GestureX/config.json`. Key parameters:

| Parameter | Default | Description |
|---|---|---|
| `smoother_min_cutoff` | 1.0 | One Euro Filter cutoff (lower = smoother) |
| `smoother_beta` | 0.007 | Speed coefficient (higher = more responsive) |
| `pinch_engage_threshold` | 0.045 | Pinch detection sensitivity |
| `active_zone_ratio` | 0.7 | Fraction of camera frame used |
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
│   │   ├── gesture_engine.py          # Gesture orchestrator
│   │   ├── pinch_detector.py          # Left click (pinch) detection
│   │   ├── scroll_detector.py         # Two-finger scroll detection
│   │   └── pause_detector.py          # Closed fist pause toggle
│   └── input/                         # Input/output modules
│       ├── mouse_controller.py        # pynput mouse wrapper
│       └── coordinate_mapper.py       # Camera-to-screen mapping
├── tests/                             # Test suite (42 tests)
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
| False clicks | Increase `pinch_confirm_frames` or `pinch_dwell_ms` |
| DPI scaling wrong | App sets DPI awareness automatically; restart if changed |
| Dark/bright room | CLAHE handles this; ensure some ambient light |

## License

MIT
