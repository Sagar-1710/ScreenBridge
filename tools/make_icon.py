"""Generate resources/icon.ico: a plain monitor and phone on a blue square."""

import struct
from pathlib import Path

from PyQt5.QtCore import QRect, Qt
from PyQt5.QtGui import QColor, QImage, QPainter, QPen
from PyQt5.QtWidgets import QApplication

SIZES = [16, 24, 32, 48, 64, 128, 256]


def draw(size: int) -> QImage:
    image = QImage(size, size, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing, True)

    margin = max(1, round(size * 0.05))
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#2F5C8A"))
    painter.drawRoundedRect(margin, margin, size - 2 * margin, size - 2 * margin,
                            size * 0.12, size * 0.12)

    line = max(1, round(size * 0.045))
    pen = QPen(QColor("#FFFFFF"), line)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)

    # Monitor
    screen = QRect(round(size * 0.20), round(size * 0.22),
                   round(size * 0.42), round(size * 0.30))
    painter.drawRect(screen)
    painter.drawLine(round(size * 0.41), round(size * 0.52), round(size * 0.41), round(size * 0.62))
    painter.drawLine(round(size * 0.30), round(size * 0.62), round(size * 0.52), round(size * 0.62))

    # Phone
    phone = QRect(round(size * 0.65), round(size * 0.30),
                  round(size * 0.18), round(size * 0.36))
    painter.drawRoundedRect(phone, size * 0.035, size * 0.035)
    if size >= 32:
        painter.drawLine(round(size * 0.69), round(size * 0.60), round(size * 0.79), round(size * 0.60))

    painter.end()
    return image


def write_ico(path: Path) -> None:
    images = [(size, draw(size)) for size in SIZES]
    payloads = []
    for size, image in images:
        from PyQt5.QtCore import QBuffer, QIODevice

        buffer = QBuffer()
        buffer.open(QIODevice.WriteOnly)
        image.save(buffer, "PNG")
        payloads.append((size, bytes(buffer.data())))

    out = bytearray()
    out += struct.pack("<HHH", 0, 1, len(payloads))
    offset = 6 + 16 * len(payloads)
    for size, payload in payloads:
        width = 0 if size >= 256 else size
        out += struct.pack("<BBBBHHII", width, width, 0, 0, 1, 32,
                           len(payload), offset)
        offset += len(payload)
    for _, payload in payloads:
        out += payload
    path.write_bytes(bytes(out))


if __name__ == "__main__":
    app = QApplication([])
    target = Path(__file__).resolve().parent.parent / "resources" / "icon.ico"
    write_ico(target)
    print("Wrote", target, target.stat().st_size, "bytes")
