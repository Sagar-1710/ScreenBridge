"""Resolution helpers: presets, aspect ratio maths, native screen size."""

ASPECT_RATIOS = ["Original", "16:9", "16:10", "21:9", "4:3", "Fit to window", "Fill", "Stretch"]

RESOLUTION_PRESETS = [
    (1280, 720),
    (1280, 800),
    (1920, 1080),
    (1920, 1200),
    (2560, 1440),
    (2560, 1600),
    (3840, 2160),
]

MIN_SIZE = 320
MAX_SIZE = 7680

RATIO_VALUES = {
    "16:9": (16, 9),
    "16:10": (16, 10),
    "21:9": (21, 9),
    "4:3": (4, 3),
}


def round_to_even(value: float) -> int:
    rounded = int(round(value))
    rounded -= rounded % 2
    return max(MIN_SIZE, min(MAX_SIZE, rounded))


def fit_ratio(width: int, height: int, ratio_name: str) -> tuple[int, int]:
    """Fit width x height inside the given aspect ratio. Other ratios pass through."""
    if ratio_name not in RATIO_VALUES or width <= 0 or height <= 0:
        return width, height
    rw, rh = RATIO_VALUES[ratio_name]
    target = rw / rh
    if width / height > target:
        return round_to_even(height * target), round_to_even(height)
    return round_to_even(width), round_to_even(width / target)


def native_size() -> tuple[int, int]:
    """Physical size of the primary screen, in device pixels."""
    try:
        from PyQt5.QtWidgets import QApplication

        screen = QApplication.primaryScreen()
        if screen is None:
            return 1920, 1080
        size = screen.size()
        ratio = screen.devicePixelRatio() or 1.0
        return int(size.width() * ratio), int(size.height() * ratio)
    except Exception:  # pragma: no cover - only when no GUI is available
        return 1920, 1080


def validate_size(width: int, height: int) -> str:
    """Return an error text, or an empty string when the size is valid."""
    if not (MIN_SIZE <= width <= MAX_SIZE):
        return f"Width must be between {MIN_SIZE} and {MAX_SIZE} pixels."
    if not (MIN_SIZE <= height <= MAX_SIZE):
        return f"Height must be between {MIN_SIZE} and {MAX_SIZE} pixels."
    if width % 2 or height % 2:
        return "Width and height must be even numbers."
    return ""
