"""Mouse control wrapper using pynput."""

from pynput.mouse import Button, Controller


class MouseController:
    """Thin wrapper around pynput mouse controller."""

    def __init__(self):
        self._mouse = Controller()

    def move_to(self, x: int, y: int):
        """Move cursor to absolute screen position."""
        self._mouse.position = (x, y)

    def left_click(self):
        """Perform a left click."""
        self._mouse.click(Button.left, 1)

    def right_click(self):
        """Perform a right click."""
        self._mouse.click(Button.right, 1)

    def double_click(self):
        """Perform a double left click."""
        self._mouse.click(Button.left, 2)

    def scroll(self, amount: int):
        """Scroll vertically. Positive = up, negative = down."""
        self._mouse.scroll(0, amount)

    def press(self, button: str = "left"):
        """Press and hold a mouse button."""
        btn = Button.left if button == "left" else Button.right
        self._mouse.press(btn)

    def release(self, button: str = "left"):
        """Release a mouse button."""
        btn = Button.left if button == "left" else Button.right
        self._mouse.release(btn)
