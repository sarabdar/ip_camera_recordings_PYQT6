import os
import socket
from dataclasses import dataclass
from pathlib import Path
from typing import List
from urllib.parse import quote

from dotenv import load_dotenv

# Force RTSP over TCP and add a 5 second connection timeout (microseconds)
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp|stimeout;5000000"


@dataclass(frozen=True)
class CameraConfig:
    number: int
    channel_id: str
    rtsp_url: str


@dataclass(frozen=True)
class AppSettings:
    nvr_ip: str
    nvr_port: int
    recordings_dir: Path
    cameras: List[CameraConfig]


def load_settings() -> AppSettings:
    """
    Load NVR settings from .env in this project directory,
    falling back to the parent workspace .env if present.
    """
    project_root = Path(__file__).resolve().parent.parent
    local_env = project_root / ".env"
    parent_env = project_root.parent / ".env"

    if local_env.exists():
        load_dotenv(local_env)
    elif parent_env.exists():
        load_dotenv(parent_env)
    else:
        load_dotenv()

    nvr_ip = os.getenv("NVR_IP")
    admin = os.getenv("NVR_ADMIN")
    password = os.getenv("NVR_PASSWORD")
    port = os.getenv("NVR_PORT")

    if not all([nvr_ip, admin, password, port]):
        raise ValueError(
            "Missing NVR_IP / NVR_ADMIN / NVR_PASSWORD / NVR_PORT in .env file."
        )

    raw_channels = os.getenv("NVR_CHANNELS", "801,601,401")
    channel_ids = [ch.strip() for ch in raw_channels.split(",") if ch.strip()]

    recordings_dir_str = os.getenv("RECORDINGS_DIR", "recordings")
    recordings_dir = Path(recordings_dir_str)
    if not recordings_dir.is_absolute():
        recordings_dir = project_root / recordings_dir

    encoded_admin = quote(admin, safe="")
    encoded_pass = quote(password, safe="")

    cameras = [
        CameraConfig(
            number=idx + 1,
            channel_id=ch_id,
            rtsp_url=f"rtsp://{encoded_admin}:{encoded_pass}@{nvr_ip}:{port}/Streaming/Channels/{ch_id}",
        )
        for idx, ch_id in enumerate(channel_ids)
    ]

    return AppSettings(
        nvr_ip=nvr_ip,
        nvr_port=int(port),
        recordings_dir=recordings_dir,
        cameras=cameras,
    )


def check_port(ip: str, port: int, timeout: float = 3.0) -> bool:
    """Check if the target IP and port are reachable."""
    try:
        with socket.create_connection((ip, int(port)), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, socket.gaierror, OSError):
        return False

