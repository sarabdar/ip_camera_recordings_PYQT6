import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from config.settings import check_port, load_settings
from ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)

    try:
        settings = load_settings()
    except ValueError as exc:
        QMessageBox.critical(None, "Configuration Error", str(exc))
        return 1

    if not check_port(settings.nvr_ip, settings.nvr_port):
        QMessageBox.warning(
            None,
            "Network Warning",
            f"Port {settings.nvr_port} on {settings.nvr_ip} is not reachable.\n"
            "Streams may fail to connect.",
        )

    cameras_per_window = 4
    camera_groups = [
        settings.cameras[i : i + cameras_per_window]
        for i in range(0, len(settings.cameras), cameras_per_window)
    ]

    windows = []
    total_windows = len(camera_groups)
    for idx, group in enumerate(camera_groups, start=1):
        title = f"NVR Camera Frame Recorder - {settings.nvr_ip}"
        if total_windows > 1:
            title = f"{title} (Window {idx}/{total_windows})"
        window = MainWindow(settings, cameras=group, window_title=title)
        window.show()
        windows.append(window)

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

