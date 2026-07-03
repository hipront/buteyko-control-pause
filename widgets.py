import sys
import tkinter as tk
from pathlib import Path


def resource_path(name: str) -> str:
    # PyInstaller --onefile unpacks bundled data files into sys._MEIPASS at runtime.
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return str(base / name)


def apply_icon(win: tk.Misc) -> None:
    try:
        win.iconbitmap(resource_path("icon.ico"))
    except tk.TclError:
        pass


def _clamp(value, low, high):
    return max(low, min(value, high))


def compute_upper_position(screen_w, screen_h, width, height, top_ratio=0.06):
    """Horizontally centered, near the top rather than dead-center — leaves room
    below for taller child windows (e.g. the diary) on short screens."""
    x = (screen_w - width) // 2
    y = int(screen_h * top_ratio)
    return x, y


def compute_near_position(app_x, app_y, app_w, screen_w, screen_h, width, height, gap=12):
    x = app_x + app_w + gap
    if x + width > screen_w:
        x = app_x - width - gap
    x = _clamp(x, 0, max(0, screen_w - width))
    y = _clamp(app_y, 0, max(0, screen_h - height - 40))
    return x, y


def position_upper(win, width, height):
    x, y = compute_upper_position(win.winfo_screenwidth(), win.winfo_screenheight(), width, height)
    win.geometry(f"{width}x{height}+{x}+{y}")


def position_near(win, app, width, height, gap=12):
    x, y = compute_near_position(
        app.winfo_x(), app.winfo_y(), app.winfo_width(),
        win.winfo_screenwidth(), win.winfo_screenheight(),
        width, height, gap
    )
    win.geometry(f"{width}x{height}+{x}+{y}")


def create_rounded_rect(canvas, x1, y1, x2, y2, radius=20, **kwargs):
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)
