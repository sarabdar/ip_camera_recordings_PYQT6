from pathlib import Path

import cv2
import numpy as np
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from config.settings import CameraConfig
from core.stream_worker import StreamWorker


class CameraWidget(QFrame):
    """UI panel for a single camera stream with Start/Stop Recording buttons."""

    def __init__(self, camera: CameraConfig, recordings_dir: Path, parent=None) -> None:
        super().__init__(parent)
        self.camera = camera
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(
            "CameraWidget { border: 1px solid #3c3c3c; border-radius: 6px; background: #1e1e1e; }"
        )

        self.title_label = QLabel(f"Camera {camera.number} (Channel {camera.channel_id})")
        self.title_label.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 13px;")

        self.status_label = QLabel("Initializing...")
        self.status_label.setStyleSheet("color: #aaaaaa; font-size: 11px;")

        self.video_label = QLabel("Waiting for stream...")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setMinimumSize(480, 270)
        self.video_label.setStyleSheet("background-color: #000000; color: #888888;")

        self.start_btn = QPushButton("Start Recording")
        self.start_btn.setStyleSheet(
            "QPushButton { background-color: #2e7d32; color: white; padding: 6px 12px; border-radius: 4px; }"
            "QPushButton:disabled { background-color: #555555; color: #999999; }"
        )

        self.stop_btn = QPushButton("Stop Recording")
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet(
            "QPushButton { background-color: #c62828; color: white; padding: 6px 12px; border-radius: 4px; }"
            "QPushButton:disabled { background-color: #555555; color: #999999; }"
        )

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.stop_btn)

        layout = QVBoxLayout(self)
        layout.addWidget(self.title_label)
        layout.addWidget(self.video_label, stretch=1)
        layout.addWidget(self.status_label)
        layout.addLayout(btn_layout)

        self.worker = StreamWorker(camera=camera, recordings_dir=recordings_dir)
        self.worker.frame_ready.connect(self._update_frame)
        self.worker.status_changed.connect(self._update_status)
        self.worker.recording_changed.connect(self._update_recording_state)

        self.start_btn.clicked.connect(self.worker.start_recording)
        self.stop_btn.clicked.connect(self.worker.stop_recording)

        self.worker.start()

    def _update_frame(self, frame: np.ndarray) -> None:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        q_img = QImage(
            rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888
        )
        pixmap = QPixmap.fromImage(q_img).scaled(
            self.video_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.video_label.setPixmap(pixmap)

    def _update_status(self, message: str) -> None:
        self.status_label.setText(message)

    def _update_recording_state(self, is_recording: bool, session_dir: str) -> None:
        self.start_btn.setEnabled(not is_recording)
        self.stop_btn.setEnabled(is_recording)
        if is_recording:
            self.status_label.setText(f"Recording frames to: {session_dir}")
            self.status_label.setStyleSheet("color: #ff5252; font-size: 11px; font-weight: bold;")
        else:
            self.status_label.setText(f"Stopped. Saved in: {session_dir}")
            self.status_label.setStyleSheet("color: #aaaaaa; font-size: 11px;")

    def shutdown(self) -> None:
        self.worker.stop_stream()
        self.worker.wait(3000)

