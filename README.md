# NVR Camera Frame Recorder (PyQt6 + OpenCV)

A multi-stream Hikvision NVR viewer built with **PyQt6** and **OpenCV**. Each camera stream has its own **Start Recording** and **Stop Recording** buttons that save live frames directly to disk without encoding a video file.

## Directory Structure

```text
nvr_camera_recording_using_pyqt6/
├── main.py                  # Application entry point
├── requirements.txt         # Dependencies (PyQt6, opencv-python, python-dotenv)
├── .env.example             # Sample environment configuration
├── config/
│   └── settings.py          # Loads .env, builds RTSP URLs, checks NVR port
├── core/
│   ├── frame_saver.py       # Background thread/queue for non-blocking frame writes
│   └── stream_worker.py     # QThread per camera for RTSP reading & recording
└── ui/
    ├── camera_widget.py     # Single camera panel with Start/Stop Recording buttons
    └── main_window.py       # Grid layout for all camera panels
```

## Output Structure

When you click **Start Recording** on Camera `N`, frames are saved as JPEGs into:

```text
recordings/
└── camera{N}/
    └── {uuid}/
        ├── frame_000001.jpg
        ├── frame_000002.jpg
        └── ...
```

Each recording session generates a new UUID directory so previous sessions are never overwritten.

## Setup & Run

1 . Install libxcb-cursor0 , which Qt 6.5+ requires to load the xcb platform plugin.
```bash
sudo apt update && sudo apt install -y libxcb-cursor0
```


1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` (or use the `.env` in the parent directory) and set your NVR credentials:
   ```bash
   cp .env.example .env
   ```
3. Run the application:
   ```bash
   python main.py
   ```

