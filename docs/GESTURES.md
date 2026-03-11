# GestureX Gesture Guide

## Two-Hand Setup

GestureX uses a **two-hand** control scheme:
- **Right hand** — controls the cursor and scrolling
- **Left hand** — triggers left and right clicks

Both hands should be visible to the webcam for full control. The right hand alone is enough for cursor movement and scrolling.

## Supported Gestures

### Cursor Movement (Right Hand)
- **How**: Extend your right index finger and move your hand
- **Details**: The cursor follows your right index fingertip within the active zone (central 55% of the camera frame). Other right-hand fingers can be in any position, but only index needs to be extended.

### Left Click (Left Hand)
- **How**: Raise your left index finger from a resting position
- **Details**: The click fires on the **transition** from rest (index bent) to index extended. This pose-state approach prevents repeated firing — the finger must return to rest before another click can trigger. A 400ms cooldown provides additional protection against accidental double-clicks.

### Right Click (Left Hand)
- **How**: Raise both left index and middle fingers together from a resting position
- **Details**: Both fingers must rise together from rest. If only the index is raised first, it registers as a left click instead. A 500ms cooldown prevents accidental repeats.

### Scroll (Right Hand)
- **How**: Extend index and middle fingers (peace/V sign), then move hand up or down
- **Details**: Ring and pinky must be bent. Scroll speed is proportional to movement speed.
- **Up**: Move fingers upward to scroll up
- **Down**: Move fingers downward to scroll down

### Pause / Resume
- **How**: Press `Ctrl+Alt+G` or use the system tray menu
- **Details**: Toggles between paused and active states. When paused, no cursor movement or gestures are processed.

## Gesture Priority

When multiple gestures could be detected simultaneously, GestureX uses this priority order:

1. **Scroll** (highest) — right hand two-finger swipe
2. **Right Click** — left hand index + middle raised
3. **Left Click** — left hand index raised
4. **Move** (lowest) — right hand index extended

Clicks are processed before cursor movement each frame. Scroll takes priority over move on the right hand.

## Tips for Best Results

- Keep both hands within the camera view for full control
- The active zone is the central 55% of the camera frame — stay centered
- Let your left hand rest (fingers down) between clicks for clean transitions
- Raise left fingers deliberately — the system detects the rest-to-raised transition
- Ensure adequate lighting (CLAHE helps, but good light is better)
- Move smoothly — sudden jerky movements may be filtered out
