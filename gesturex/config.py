"""Configuration management with JSON persistence."""

import json
import os
from dataclasses import dataclass, asdict, fields


@dataclass
class Settings:
    """All tunable parameters with PRD defaults."""

    # Camera
    camera_index: int = 0
    camera_width: int = 640
    camera_height: int = 480

    # Preprocessor
    clahe_clip_limit: float = 2.0
    clahe_tile_grid_size: tuple = (8, 8)

    # MediaPipe
    max_num_hands: int = 2
    model_complexity: int = 0
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.6

    # Smoother (One Euro Filter)
    smoother_min_cutoff: float = 1.0
    smoother_beta: float = 0.007
    smoother_d_cutoff: float = 1.0

    # Coordinate Mapper
    active_zone_ratio: float = 0.55
    dead_zone_px: int = 5

    # Pinch Detector (legacy, kept for config compat)
    pinch_engage_threshold: float = 0.09
    pinch_release_threshold: float = 0.14
    pinch_confirm_frames: int = 2
    pinch_dwell_ms: int = 50
    pinch_cooldown_ms: int = 300

    # Wave Detector (click via lateral hand wave)
    wave_displacement_threshold: float = 0.08
    wave_time_window_ms: int = 200
    wave_cooldown_ms: int = 600

    # Scroll Detector
    scroll_window_size: int = 5
    scroll_velocity_threshold: float = 0.005

    # Pause Detector
    pause_frame_threshold: int = 5

    # Trigger Click (finger gun — index curl)
    trigger_click_cooldown_ms: int = 400

    # Right Click (middle finger curl)
    right_click_cooldown_ms: int = 500

    # UI
    show_debug_window: bool = False
    hotkey: str = "<ctrl>+<alt>+g"

    @staticmethod
    def _config_path() -> str:
        appdata = os.environ.get("APPDATA", os.path.expanduser("~"))
        config_dir = os.path.join(appdata, "GestureX")
        os.makedirs(config_dir, exist_ok=True)
        return os.path.join(config_dir, "config.json")

    def save(self):
        """Save settings to JSON."""
        data = asdict(self)
        # Convert tuple to list for JSON serialization
        data["clahe_tile_grid_size"] = list(data["clahe_tile_grid_size"])
        with open(self._config_path(), "w") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load(cls) -> "Settings":
        """Load settings from JSON, falling back to defaults on error."""
        path = cls._config_path()
        if not os.path.exists(path):
            return cls()
        try:
            with open(path, "r") as f:
                data = json.load(f)
            # Convert list back to tuple
            if "clahe_tile_grid_size" in data:
                data["clahe_tile_grid_size"] = tuple(data["clahe_tile_grid_size"])
            # Filter out unknown keys
            valid_fields = {f.name for f in fields(cls)}
            data = {k: v for k, v in data.items() if k in valid_fields}
            return cls(**data)
        except (json.JSONDecodeError, TypeError, ValueError):
            return cls()
