from typing import List, Optional

from PyQt6.QtGui import QCloseEvent
from PyQt6.QtWidgets import QGridLayout, QMainWindow, QWidget

from config.settings import AppSettings, CameraConfig
from ui.camera_widget import CameraWidget


class MainWindow(QMainWindow):
    """Main application window displaying NVR camera streams in a grid."""

    def __init__(
        self,
        settings: AppSettings,
        cameras: Optional[List[CameraConfig]] = None,
        window_title: Optional[str] = None,
    ) -> None:
        super().__init__()
        self.setWindowTitle(window_title or f"NVR Camera Frame Recorder - {settings.nvr_ip}")
        self.resize(1200, 800)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        grid = QGridLayout(central_widget)
        grid.setSpacing(10)

        self.camera_widgets: List[CameraWidget] = []
        cols = 2
        for idx, cam in enumerate(cameras if cameras is not None else settings.cameras):
            widget = CameraWidget(
                camera=cam,
                recordings_dir=settings.recordings_dir,
                parent=central_widget,
            )
            row, col = divmod(idx, cols)
            grid.addWidget(widget, row, col)
            self.camera_widgets.append(widget)

    def closeEvent(self, event: QCloseEvent) -> None:
        for widget in self.camera_widgets:
            widget.shutdown()
        event.accept()

