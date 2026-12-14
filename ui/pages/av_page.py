"""Audio and Video page: picture quality and sound."""

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QLabel

from ui.widgets import (
    Card,
    ComboBox,
    Page,
    SegmentedControl,
    SliderRow,
    SpinBox,
    ToggleRow,
)

BITRATES = [("4M", "4M"), ("8M", "8M"), ("16M", "16M"), ("32M", "32M")]
FRAME_RATES = [("30", 30), ("60", 60), ("90", 90)]
CODECS = [("H.264", "H.264"), ("H.265", "H.265")]


class AudioVideoPage(Page):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Audio and Video",
            "Set the picture quality and the phone sound.",
            parent,
        )

        # -- Video ----------------------------------------------------
        video_card = Card("Video", "A higher bit rate and frame rate need more USB or Wi-Fi speed.")
        self.bitrate = SliderRow(
            "Bit rate",
            BITRATES,
            "How much data the video may use. 8M suits most phones.",
        )
        video_card.add(self.bitrate)

        fps_label = QLabel("Maximum frame rate")
        fps_label.setStyleSheet("font-size: 13px;")
        self.fps = SegmentedControl(FRAME_RATES)
        self.fps.setMinimumWidth(180)
        video_card.add(fps_label)
        video_card.add_row(self.fps, None)

        codec_label = QLabel("Codec")
        codec_label.setStyleSheet("font-size: 13px;")
        self.codec = ComboBox()
        self.codec.set_items(CODECS)
        self.codec.setMinimumWidth(140)
        self.codec.setToolTip("H.265 gives smaller video, but needs a newer phone.")
        video_card.add(codec_label)
        video_card.add_row(self.codec, None, stretch_last=False)
        self.add(video_card)

        # -- Audio ----------------------------------------------------
        audio_card = Card("Audio", "Needs Android 11 or later.")
        self.audio = ToggleRow(
            "Play the phone sound on the PC",
            "The phone keeps its own speaker off while the session runs.",
            True,
        )
        audio_card.add(self.audio)

        buffer_label = QLabel("Audio buffer")
        buffer_label.setObjectName("FieldLabel")
        self.buffer = SpinBox()
        self.buffer.setRange(10, 500)
        self.buffer.setSingleStep(10)
        self.buffer.setValue(50)
        self.buffer.setSuffix(" ms")
        self.buffer.setMinimumWidth(104)
        self.buffer.setToolTip(
            "A smaller value lowers the delay but can cause sound glitches."
        )
        audio_card.add_row(buffer_label, self.buffer, None, stretch_last=False)
        self.add(audio_card)
        self.add_stretch()

        self.bitrate.valueChanged.connect(self.changed)
        self.fps.changed.connect(self.changed)
        self.codec.currentIndexChanged.connect(self.changed)
        self.audio.toggled.connect(self._on_audio)
        self.buffer.valueChanged.connect(self.changed)
        self._on_audio(self.audio.isChecked())

    def _on_audio(self, enabled: bool) -> None:
        self.buffer.setEnabled(enabled)
        self.changed.emit()

    # ------------------------------------------------------------------
    def values(self) -> dict:
        return {
            "bitrate": self.bitrate.value(),
            "max_fps": self.fps.currentData(),
            "video_codec": self.codec.currentData(),
            "audio_enabled": self.audio.isChecked(),
            "audio_buffer": self.buffer.value(),
        }

    def set_values(self, values: dict) -> None:
        self.bitrate.setValue(str(values.get("bitrate", "8M")))
        fps = int(values.get("max_fps") or 60)
        index = self.fps.count() - 1
        for i in range(self.fps.count()):
            if self.fps.buttonAt(i).property("segmentData") == fps:
                index = i
                break
        self.fps.setCurrentIndex(index)
        self.codec.select_data(values.get("video_codec", "H.264"))
        self.audio.setChecked(bool(values.get("audio_enabled", True)))
        self.buffer.setValue(int(values.get("audio_buffer") or 50))
        self.buffer.setEnabled(self.audio.isChecked())
