# GestureX Architecture

## Overview

GestureX uses a three-stage pipeline architecture:

```
Camera Thread → Queue(maxsize=1) → Main Loop → Mouse Control
```

## Pipeline Stages

### Stage 1: Frame Capture (`core/camera_module.py`)
- Daemon thread captures frames from webcam at 640x480
- CLAHE preprocessing applied on every frame for lighting robustness
- Frames pushed to a `Queue(maxsize=1)` — stale frames are dropped
- `CAP_DSHOW` backend on Windows, buffer size set to 1

### Stage 2: Hand Tracking (`core/hand_tracker.py`)
- MediaPipe Hands processes BGR frames (converted to RGB)
- Two hands with handedness detection (`max_num_hands=2`)
- Model complexity 0 for speed
- Returns list of `HandResult(landmarks, handedness)` — one per detected hand

### Stage 3: Gesture Recognition & Mouse Control

#### Finger State Detection (`gestures/finger_state.py`)
- PIP joint angle method using 3D vector math
- Rotation-invariant — works at any hand orientation
- Thresholds: >140° extended (thumb: >130°)

#### Gesture Engine (`gestures/gesture_engine.py`)
- Two-hand orchestrator: right hand = cursor/scroll, left hand = clicks
- Clicks fire on pose-state transitions (rest → raised), not held poses
- Priority: Scroll > Right Click (left 2-finger) > Left Click (left index) > Move

#### Cursor Smoothing (`core/smoother.py`)
- One Euro Filter (adaptive low-pass)
- Parameters: `min_cutoff=1.0`, `beta=0.007`
- Fast movements pass through, slow movements get smoothed

#### Coordinate Mapping (`input/coordinate_mapper.py`)
- Central 55% of camera → full screen
- Mirror X axis, 5px dead zone

## Module Dependency Graph

```
gesturex/
├── core/          preprocessor, camera_module, hand_tracker, smoother
├── gestures/      finger_state, scroll_detector, wave_detector, gesture_engine
│                  (legacy: pinch_detector, pause_detector)
├── input/         mouse_controller, coordinate_mapper
└── (root)         config, tray_app, main

Level 0 (no deps):  core/preprocessor, core/smoother, config, gestures/finger_state
Level 1:            core/camera_module, input/coordinate_mapper, gestures/wave_detector, input/mouse_controller
Level 2:            core/hand_tracker, gestures/scroll_detector
Level 3:            gestures/gesture_engine
Level 4:            main.py, tray_app
```

## Key Technical Decisions

| Decision | Rationale |
|---|---|
| One Euro Filter | Adaptive — smooth when still, responsive when moving |
| PIP joint angles | Rotation-invariant, works in 3D |
| Two-hand scheme | Right hand cursor/scroll, left hand clicks — avoids single-hand ambiguity |
| Pose-state transitions | Clicks fire on rest→raised edge, not while held — prevents repeats |
| Cooldown timers | 400ms left click, 500ms right click — prevents accidental double-fires |
| CLAHE on LAB L-channel | Handles varying lighting conditions |
| `Queue(maxsize=1)` | Always process latest frame, no lag accumulation |
