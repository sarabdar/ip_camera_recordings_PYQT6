from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal

from config.settings import CameraConfig
from core.frame_saver import FrameSaver


class StreamWorker(QThread):
    """
    QThread that reads frames from an RTSP stream, emits them to the UI,
    and forwards them to FrameSaver when recording is active.
    """

    frame_ready = pyqtSignal(np.ndarray)
    status_changed = pyqtSignal(str)
    recording_changed = pyqtSignal(bool, str)

    def __init__(self, camera: CameraConfig, recordings_dir: Path) -> None:
        super().__init__()
        self.camera = camera
        self._saver = FrameSaver(base_dir=recordings_dir, camera_number=camera.number)
        self._running = True

    def start_recording(self) -> None:
        session_dir = self._saver.start()
        self.recording_changed.emit(True, str(session_dir))

    def stop_recording(self) -> None:
        session_dir = str(self._saver.session_dir or "")
        self._saver.stop()
        self.recording_changed.emit(False, session_dir)

    def stop_stream(self) -> None:
        self._running = False
        self._saver.stop()

    def run(self) -> None:
        self.status_changed.emit(f"Connecting to Camera {self.camera.number}...")
        cap: Optional[cv2.VideoCapture] = cv2.VideoCapture(
            self.camera.rtsp_url, cv2.CAP_FFMPEG
        )

        if not cap.isOpened():
            self.status_changed.emit(
                f"Failed to open Camera {self.camera.number} (Channel {self.camera.channel_id})"
            )
            return

        cap.set(cv2.CAP_PROP_BUFFERSIZE, 3)
        self.status_changed.emit(f"Connected (Channel {self.camera.channel_id})")

        while self._running:
            ret, frame = cap.read()
            if not ret:
                self.status_changed.emit(
                    f"Stream interrupted on Camera {self.camera.number}"
                )
                self.msleep(500)
                continue

            if self._saver.is_recording:
                self._saver.enqueue(frame)

            self.frame_ready.emit(frame)

        cap.release()
        self._saver.stop()

