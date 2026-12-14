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


def crop_for_fill(device_width: int, device_height: int, target_ratio: float) -> str:
    """A centered crop of the phone screen that has the target shape.

    The values are in the device's natural orientation, for scrcpy --crop,
    as "width:height:x:y". An empty string means no crop is needed.
    """
    if device_width <= 0 or device_height <= 0 or target_ratio <= 0:
        return ""
    portrait = device_height >= device_width
    long_side = device_height if portrait else device_width
    short_side = device_width if portrait else device_height
    if target_ratio <= long_side / short_side:
        # The phone is wider than the target: cut from the long side.
        crop_long = int(round(short_side * target_ratio))
        crop_short = short_side
    else:
        crop_long = long_side
        crop_short = int(round(long_side / target_ratio))
    crop_long = min(crop_long - crop_long % 2, long_side - long_side % 2)
    crop_short = min(crop_short - crop_short % 2, short_side - short_side % 2)
    width, height = (crop_short, crop_long) if portrait else (crop_long, crop_short)
    if width >= device_width and height >= device_height:
        return ""
    x = max(0, (device_width - width) // 2)
    y = max(0, (device_height - height) // 2)
    return f"{width}:{height}:{x}:{y}"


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
