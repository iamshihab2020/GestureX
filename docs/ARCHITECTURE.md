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
- Single hand, model complexity 0 for speed
- Returns 21 3D landmarks or None

### Stage 3: Gesture Recognition & Mouse Control

#### Finger State Detection (`gestures/finger_state.py`)
- PIP joint angle method using 3D vector math
- Rotation-invariant — works at any hand orientation
- Thresholds: >160° extended (thumb: >150°)

#### Gesture Engine (`gestures/gesture_engine.py`)
- Orchestrates all detectors with priority resolution
- Priority: Pause > Scroll > Left Click > Right Click > Move

#### Cursor Smoothing (`core/smoother.py`)
- One Euro Filter (adaptive low-pass)
- Parameters: `min_cutoff=1.0`, `beta=0.007`
- Fast movements pass through, slow movements get smoothed

#### Coordinate Mapping (`input/coordinate_mapper.py`)
- Central 70% of camera → full screen
- Mirror X axis, 5px dead zone

## Module Dependency Graph

```
gesturex/
├── core/          preprocessor, camera_module, hand_tracker, smoother
├── gestures/      finger_state, pinch_detector, scroll_detector, pause_detector, gesture_engine
├── input/         mouse_controller, coordinate_mapper
└── (root)         config, tray_app, main

Level 0 (no deps):  core/preprocessor, core/smoother, config, gestures/finger_state
Level 1:            core/camera_module, input/coordinate_mapper, gestures/pause_detector, input/mouse_controller
Level 2:            core/hand_tracker, gestures/pinch_detector, gestures/scroll_detector
Level 3:            gestures/gesture_engine
Level 4:            main.py, tray_app
```

## Key Technical Decisions

| Decision | Rationale |
|---|---|
| One Euro Filter | Adaptive — smooth when still, responsive when moving |
| PIP joint angles | Rotation-invariant, works in 3D |
| Normalized pinch distance | Scale-invariant across hand sizes and distances |
| Hysteresis thresholds | Prevents oscillation at boundary |
| 4-gate click protection | Eliminates false positives |
| CLAHE on LAB L-channel | Handles varying lighting conditions |
| `Queue(maxsize=1)` | Always process latest frame, no lag accumulation |
