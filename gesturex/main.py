"""Main application entry point."""

import argparse
import ctypes  # type: ignore

import cv2  # type: ignore
from pynput import keyboard  # type: ignore

from gesturex.core.camera_module import CameraModule
from gesturex.core.hand_tracker import HandTracker
from gesturex.core.smoother import Smoother
from gesturex.gestures.gesture_engine import GestureEngine, GestureType
from gesturex.input.mouse_controller import MouseController
from gesturex.input.coordinate_mapper import CoordinateMapper
from gesturex.tray_app import TrayApp
from gesturex.config import Settings

# MediaPipe hand connections (pairs of landmark indices)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),        # Index
    (0, 9), (9, 10), (10, 11), (11, 12),   # Middle
    (0, 13), (13, 14), (14, 15), (15, 16), # Ring
    (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
    (5, 9), (9, 13), (13, 17),             # Palm
]

FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]


def set_dpi_awareness():
    """Set Windows DPI awareness for accurate screen coordinates."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # type: ignore
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()  # type: ignore
        except Exception:
            pass


def run(settings: Settings | None = None, debug: bool = False):
    """Run the GestureX main loop."""
    set_dpi_awareness()

    if settings is None:
        settings = Settings.load()

    if debug:
        settings.show_debug_window = True

    # Initialize modules
    camera = CameraModule(
        camera_index=settings.camera_index,
        width=settings.camera_width,
        height=settings.camera_height,
        clahe_clip_limit=settings.clahe_clip_limit,
        clahe_tile_grid_size=settings.clahe_tile_grid_size,
    )
    tracker = HandTracker(
        max_num_hands=settings.max_num_hands,
        model_complexity=settings.model_complexity,
        min_detection_confidence=settings.min_detection_confidence,
        min_tracking_confidence=settings.min_tracking_confidence,
    )
    smoother = Smoother(
        min_cutoff=settings.smoother_min_cutoff,
        beta=settings.smoother_beta,
        d_cutoff=settings.smoother_d_cutoff,
    )
    mapper = CoordinateMapper(
        active_zone_ratio=settings.active_zone_ratio,
        dead_zone_px=settings.dead_zone_px,
    )
    mouse = MouseController()
    engine = GestureEngine(settings=settings)

    # Shared state for hotkey/tray pause
    running = [True]

    def on_hotkey_pause():
        engine.paused = not engine.paused
        smoother.reset()
        mapper.reset()
        tray.set_paused(engine.paused)
        print("PAUSED" if engine.paused else "RESUMED", "(hotkey)")

    def on_tray_pause(paused: bool):
        engine.paused = paused
        smoother.reset()
        mapper.reset()
        print("PAUSED" if paused else "RESUMED", "(tray)")

    def on_quit():
        running[0] = False

    # System tray
    tray = TrayApp(
        on_pause_toggle=on_tray_pause,
        on_quit=on_quit,
    )
    tray.start()

    # Global hotkey
    hotkey_listener = keyboard.GlobalHotKeys({
        settings.hotkey: on_hotkey_pause,
    })
    hotkey_listener.start()

    camera.start()
    frame_count = 0
    print("GestureX started. Press Ctrl+C or use tray to stop.")
    print(f"Hotkey: {settings.hotkey}")
    if settings.show_debug_window:
        cv2.namedWindow("GestureX Debug", cv2.WINDOW_NORMAL)  # type: ignore
        cv2.setWindowProperty("GestureX Debug", cv2.WND_PROP_FULLSCREEN,  # type: ignore
                              cv2.WINDOW_FULLSCREEN)  # type: ignore
        print("Debug window: ON — FULLSCREEN (press 'q' to quit, 'f' to toggle fullscreen)")

    is_fullscreen = True

    try:
        while running[0]:
            frame = camera.get_frame(timeout=0.5)
            if frame is None:
                continue

            # Make frame writeable for tracker processing
            frame = frame.copy()
            hands = tracker.process_multi(frame)
            event = engine.process_hands(hands)

            # Find right hand landmarks for debug display
            right_lm = None
            finger_states = None
            all_landmarks = []  # for drawing all hands
            for hand in hands:
                all_landmarks.append((hand.landmarks, hand.handedness))
                if hand.handedness == "Right":
                    right_lm = hand.landmarks
            if right_lm and settings.show_debug_window:
                from gesturex.gestures.finger_state import get_finger_states
                finger_states = get_finger_states(right_lm)

            # Debug info
            left_detected = engine.left_hand_detected
            left_thumb = engine.left_thumb_up
            left_gesture = engine.left_gesture

            if engine.paused:
                if settings.show_debug_window:
                    if _draw_debug(frame, all_landmarks, finger_states, "PAUSED",
                                   camera.fps, True, settings,
                                   left_detected, left_thumb, left_gesture) == ord('q'):
                        break
                continue

            if event.gesture == GestureType.MOVE and event.coords is not None:
                nx, ny = event.coords
                sx, sy = mapper.map(nx, ny)
                sx, sy = smoother.smooth(float(sx), float(sy))
                mouse.move_to(int(sx), int(sy))

            elif event.gesture == GestureType.LEFT_CLICK:
                mouse.left_click()
                print("LEFT CLICK")

            elif event.gesture == GestureType.RIGHT_CLICK:
                mouse.right_click()
                print("RIGHT CLICK")

            elif event.gesture == GestureType.SCROLL:
                mouse.scroll(event.scroll_amount)

            # Debug overlay
            if settings.show_debug_window:
                gesture_name = event.gesture.name
                key = _draw_debug(frame, all_landmarks, finger_states, gesture_name,
                                  camera.fps, False, settings,
                                  left_detected, left_thumb, left_gesture)
                if key == ord('q'):
                    break
                elif key == ord('f'):
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        cv2.setWindowProperty("GestureX Debug",  # type: ignore
                                              cv2.WND_PROP_FULLSCREEN,
                                              cv2.WINDOW_FULLSCREEN)
                    else:
                        cv2.setWindowProperty("GestureX Debug",  # type: ignore
                                              cv2.WND_PROP_FULLSCREEN,
                                              cv2.WINDOW_NORMAL)

            frame_count += 1
            if frame_count % 60 == 0:
                print(f"FPS: {camera.fps:.1f}")

    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        camera.stop()
        tracker.close()
        tray.stop()
        hotkey_listener.stop()
        if settings.show_debug_window:
            cv2.destroyAllWindows()  # type: ignore


def _draw_debug(frame, all_landmarks, finger_states, gesture_text: str,  # type: ignore
                fps: float, paused: bool, settings: Settings,
                left_detected: bool = False,
                left_thumb: bool = False,
                left_gesture: str = "") -> int:
    """Draw debug overlay. Returns key pressed (0 if none).

    all_landmarks: list of (landmarks, handedness_label) tuples.
    """
    debug_frame = frame.copy()
    debug_frame.flags.writeable = True
    h, w = debug_frame.shape[:2]

    scale = max(h / 480.0, 1.0)

    # Mirror the frame
    debug_frame = cv2.flip(debug_frame, 1)  # type: ignore

    # Draw active zone rectangle
    margin = (1.0 - settings.active_zone_ratio) / 2.0
    az_x1, az_y1 = int(margin * w), int(margin * h)
    az_x2, az_y2 = int((1.0 - margin) * w), int((1.0 - margin) * h)
    cv2.rectangle(debug_frame, (az_x1, az_y1), (az_x2, az_y2),  # type: ignore
                  (255, 255, 0), max(1, int(scale)))

    # Draw all hands
    for hand_lms, handedness in all_landmarks:
        # Right hand = green skeleton, Left hand = cyan skeleton
        line_color = (0, 255, 0) if handedness == "Right" else (255, 255, 0)
        tip_color = (0, 255, 0) if handedness == "Right" else (0, 255, 255)

        for i, j in HAND_CONNECTIONS:
            x1_pt = int((1.0 - hand_lms[i].x) * w)
            y1_pt = int(hand_lms[i].y * h)
            x2_pt = int((1.0 - hand_lms[j].x) * w)
            y2_pt = int(hand_lms[j].y * h)
            cv2.line(debug_frame, (x1_pt, y1_pt), (x2_pt, y2_pt),  # type: ignore
                     line_color, max(1, int(scale)))

        for idx, lm in enumerate(hand_lms):
            cx, cy = int((1.0 - lm.x) * w), int(lm.y * h)
            if idx in (4, 8, 12, 16, 20):
                color = tip_color
                radius = int(6 * scale)
            elif idx == 0:
                color = (0, 0, 255)
                radius = int(6 * scale)
            else:
                color = (255, 128, 0)
                radius = int(4 * scale)
            cv2.circle(debug_frame, (cx, cy), radius, color, -1)  # type: ignore

        # Label the hand
        wrist = hand_lms[0]
        lx, ly = int((1.0 - wrist.x) * w), int(wrist.y * h) + int(20 * scale)
        cv2.putText(debug_frame, handedness,  # type: ignore
                    (lx, ly), cv2.FONT_HERSHEY_SIMPLEX, 0.5 * scale,
                    line_color, max(1, int(1.5 * scale)))

    # --- Info panel ---
    font = cv2.FONT_HERSHEY_SIMPLEX  # type: ignore
    big = 0.7 * scale
    med = 0.55 * scale
    thick_big = max(2, int(2 * scale))
    thick_med = max(1, int(1.5 * scale))
    pad_big = int(35 * scale)
    pad_med = int(25 * scale)
    panel_x = int(12 * scale)
    panel_y = int(30 * scale)

    # FPS
    fps_color = (0, 255, 0) if fps >= 30 else (0, 165, 255) if fps >= 20 else (0, 0, 255)
    cv2.putText(debug_frame, f"FPS: {fps:.0f}", (panel_x, panel_y),  # type: ignore
                font, big, fps_color, thick_big)
    panel_y += pad_big

    # Gesture
    gesture_color = (0, 255, 255)
    if gesture_text == "LEFT_CLICK":
        gesture_color = (0, 255, 0)
    elif gesture_text == "RIGHT_CLICK":
        gesture_color = (255, 0, 255)
    elif gesture_text == "SCROLL":
        gesture_color = (255, 255, 0)
    elif gesture_text == "PAUSED":
        gesture_color = (0, 0, 255)
    cv2.putText(debug_frame, f"Gesture: {gesture_text}", (panel_x, panel_y),  # type: ignore
                font, big, gesture_color, thick_big)
    panel_y += pad_big

    # Paused state
    if paused:
        cv2.putText(debug_frame, "** PAUSED **", (panel_x, panel_y),  # type: ignore
                    font, big, (0, 0, 255), thick_big)
        panel_y += pad_big

    # Right hand finger states
    if finger_states:
        cv2.putText(debug_frame, "Right Hand:", (panel_x, panel_y),  # type: ignore
                    font, med, (0, 255, 0), thick_med)
        panel_y += pad_med
        for i, (name, extended) in enumerate(zip(FINGER_NAMES, finger_states)):
            state_str = "OPEN" if extended else "BENT"
            color = (0, 255, 0) if extended else (128, 128, 128)
            cv2.putText(debug_frame, f"  {name}: {state_str}", (panel_x, panel_y),  # type: ignore
                        font, med, color, thick_med)
            panel_y += pad_med

    # Left hand status
    panel_y += int(5 * scale)
    if left_detected:
        if left_gesture:
            gesture_color = (0, 255, 0) if left_gesture == "LEFT CLICK" else (255, 0, 255)
            cv2.putText(debug_frame, f"Left Hand: {left_gesture}",  # type: ignore
                        (panel_x, panel_y), font, med, gesture_color, thick_med)
        else:
            cv2.putText(debug_frame, "Left Hand: waiting...",  # type: ignore
                        (panel_x, panel_y), font, med, (128, 128, 128), thick_med)
    else:
        cv2.putText(debug_frame, "Left Hand: NOT FOUND",  # type: ignore
                    (panel_x, panel_y), font, med, (0, 0, 255), thick_med)
    panel_y += pad_med

    # Hands detected count
    has_right = any(h == "Right" for _, h in all_landmarks)
    has_left = any(h == "Left" for _, h in all_landmarks)
    hand_text = f"Hands: R={'YES' if has_right else 'NO'} L={'YES' if has_left else 'NO'}"
    cv2.putText(debug_frame, hand_text, (panel_x, panel_y),  # type: ignore
                font, med, (200, 200, 200), thick_med)

    # Controls hint at bottom
    cv2.putText(debug_frame, "Q=Quit F=Fullscreen | R=cursor L-thumb/index=Lclick L-2finger=Rclick",  # type: ignore
                (panel_x, h - int(15 * scale)), font, med * 0.7,
                (150, 150, 150), thick_med)

    # Show
    cv2.imshow("GestureX Debug", debug_frame)  # type: ignore
    key = cv2.waitKey(1) & 0xFF  # type: ignore
    return key


def main():
    """Entry point."""
    parser = argparse.ArgumentParser(description="GestureX — Touchless mouse control")
    parser.add_argument("--debug", action="store_true", help="Show debug camera window")
    args = parser.parse_args()
    run(debug=args.debug)


if __name__ == "__main__":
    main()
