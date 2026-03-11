"""System tray application using pystray."""

import os
import sys
import threading
from PIL import Image, ImageDraw, ImageEnhance
import pystray


def _get_icon_path() -> str:
    """Get the path to the icon file, handling both dev and PyInstaller."""
    if getattr(sys, '_MEIPASS', None):
        return os.path.join(sys._MEIPASS, 'assets', 'icon.png')  # type: ignore
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'icon.png')


def _load_icon(paused: bool = False) -> Image.Image:
    """Load the app icon. Desaturate when paused."""
    try:
        img = Image.open(_get_icon_path()).convert("RGBA")
        img = img.resize((64, 64), Image.LANCZOS)
        if paused:
            # Desaturate + red tint to indicate paused
            gray = img.convert("L").convert("RGBA")
            return gray
        return img
    except Exception:
        # Fallback: generate a simple circle
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        fill = (200, 0, 0, 255) if paused else (0, 200, 0, 255)
        draw.ellipse([4, 4, 60, 60], fill=fill)
        return img


class TrayApp:
    """System tray icon with menu for GestureX."""

    def __init__(self, on_pause_toggle=None, on_sensitivity=None, on_quit=None):
        self._on_pause_toggle = on_pause_toggle
        self._on_sensitivity = on_sensitivity
        self._on_quit = on_quit
        self._paused = False
        self._icon: pystray.Icon | None = None
        self._thread: threading.Thread | None = None

    def _build_menu(self):
        return pystray.Menu(
            pystray.MenuItem(
                lambda text: "Status: Paused" if self._paused else "Status: Running",
                None,
                enabled=False,
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda text: "Resume" if self._paused else "Pause",
                self._toggle_pause,
            ),
            pystray.MenuItem(
                "Sensitivity",
                pystray.Menu(
                    pystray.MenuItem("Low", lambda: self._set_sensitivity("low")),
                    pystray.MenuItem("Medium", lambda: self._set_sensitivity("medium")),
                    pystray.MenuItem("High", lambda: self._set_sensitivity("high")),
                ),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._quit),
        )

    def _toggle_pause(self, icon=None, item=None):
        self._paused = not self._paused
        self._update_icon()
        if self._on_pause_toggle:
            self._on_pause_toggle(self._paused)

    def _set_sensitivity(self, level: str):
        if self._on_sensitivity:
            self._on_sensitivity(level)

    def _quit(self, icon=None, item=None):
        if self._icon:
            self._icon.stop()
        if self._on_quit:
            self._on_quit()

    def _update_icon(self):
        if self._icon:
            self._icon.icon = _load_icon(self._paused)

    def set_paused(self, paused: bool):
        """Update pause state from external source."""
        self._paused = paused
        self._update_icon()

    def start(self):
        """Start the tray icon in a daemon thread."""
        self._icon = pystray.Icon(
            "GestureX",
            _load_icon(False),
            "GestureX",
            self._build_menu(),
        )
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the tray icon."""
        if self._icon:
            self._icon.stop()
