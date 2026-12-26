import queue
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

import cv2


class FrameSaver:
    """
    Asynchronous frame writer that saves frames to disk in a background thread
    so RTSP stream reading and GUI updates never block on disk I/O.
    """

    def __init__(
        self,
        base_dir: Path,
        camera_number: int,
        save_interval_seconds: float = 1.0,
    ) -> None:
        self.base_dir = base_dir
        self.camera_number = camera_number
        self._save_interval = save_interval_seconds
        self._queue: queue.Queue = queue.Queue(maxsize=120)
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._session_dir: Optional[Path] = None
        self._frame_index = 0
        self._last_saved_time = 0.0

    @property
    def is_recording(self) -> bool:
        return self._running

    @property
    def session_dir(self) -> Optional[Path]:
        return self._session_dir

    @property
    def saved_count(self) -> int:
        return self._frame_index

    def start(self) -> Path:
        """Start a new recording session in camera{number}/{uuid}/."""
        if self._running and self._session_dir is not None:
            return self._session_dir

        session_uuid = str(uuid.uuid4())
        self._session_dir = self.base_dir / f"camera{self.camera_number}" / session_uuid
        self._session_dir.mkdir(parents=True, exist_ok=True)
        self._frame_index = 0
        self._last_saved_time = 0.0
        self._running = True

        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()
        return self._session_dir

    def enqueue(self, frame) -> None:
        """Queue a frame to be saved if recording is active (throttled to 1 fps)."""
        if not self._running:
            return
        now = time.monotonic()
        if now - self._last_saved_time < self._save_interval:
            return
        try:
            self._queue.put_nowait(frame.copy())
            self._last_saved_time = now
        except queue.Full:
            # Drop frame if disk I/O falls behind to keep live stream responsive
            pass

    def stop(self) -> None:
        """Stop recording and flush remaining queued frames."""
        if not self._running:
            return
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=5.0)
            self._thread = None

    def _worker(self) -> None:
        while self._running or not self._queue.empty():
            try:
                frame = self._queue.get(timeout=0.2)
            except queue.Empty:
                continue

            if self._session_dir is not None:
                self._frame_index += 1
                filename = self._session_dir / f"frame_{self._frame_index:06d}.jpg"
                cv2.imwrite(str(filename), frame)
            self._queue.task_done()

