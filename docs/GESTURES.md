# GestureX Gesture Guide

## Supported Gestures

### Cursor Movement
- **How**: Extend your index finger and move your hand
- **Details**: Only the index finger needs to be extended. The cursor follows your index fingertip.

### Left Click
- **How**: Pinch your thumb and index finger together
- **Details**: Hold the pinch for ~150ms to confirm. A 300ms cooldown prevents accidental double-fires.
- **Protection**: 4-gate system — frame confirmation, dwell time, cooldown, and hysteresis gap.

### Right Click
- **How**: With index finger extended, bend your middle finger down
- **Details**: The transition from extended to bent middle finger triggers the right click. 500ms cooldown.

### Scroll
- **How**: Extend index and middle fingers (peace sign), then move hand up/down
- **Details**: Ring and pinky must be bent. Scroll speed is proportional to movement speed.
- **Up**: Move fingers upward to scroll up
- **Down**: Move fingers downward to scroll down

### Pause / Resume
- **How**: Close your fist (all fingers bent) for ~5 frames
- **Details**: Toggles between paused and active states. When paused, no cursor movement or gestures are processed.
- **Alternative**: Press `Ctrl+Alt+G` or use the system tray menu.

## Gesture Priority

When multiple gestures could be detected simultaneously, GestureX uses this priority order:

1. **Pause** (highest)
2. **Scroll**
3. **Left Click**
4. **Right Click**
5. **Move** (lowest)

## Tips for Best Results

- Keep your hand within the central area of the camera view
- Ensure adequate lighting (CLAHE helps, but good light is better)
- Keep fingers clearly separated for accurate detection
- Move smoothly — sudden jerky movements may be filtered
- The active zone is the central 70% of the camera frame
