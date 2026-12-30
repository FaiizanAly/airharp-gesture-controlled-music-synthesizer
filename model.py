"""Install and verify Google's versioned Hand Landmarker task."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

PATH = Path(__file__).resolve().parent / "models" / "hand_landmarker.task"
URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
SHA = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"


def verify(data: bytes) -> bytes:
    """Reject partial downloads and unexpected model revisions."""
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected task SHA-256. Check the model source and retry.")
    return data


def load() -> bytes:
    """Read only verified local bytes during performance."""
    if not PATH.is_file():
        raise FileNotFoundError("Run python model.py first")
    return verify(PATH.read_bytes())


def install() -> None:
    """Replace the task atomically only after verification."""
    if not PATH.exists() or hashlib.sha256(PATH.read_bytes()).hexdigest() != SHA:
        PATH.parent.mkdir(exist_ok=True)
        with urlopen(URL, timeout=45) as response:
            data = verify(response.read(9_000_000))
        temp = PATH.with_suffix(".part")
        temp.write_bytes(data)
        temp.replace(PATH)
    print("Verified", hashlib.sha256(load()).hexdigest(), PATH)


if __name__ == "__main__":
    install()
