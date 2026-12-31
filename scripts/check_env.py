"""Report local prerequisites without opening the camera."""
import platform
import shutil
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    devices = sorted(Path("/dev").glob("video*"))
    print(f"Python {platform.python_version()} ({sys.executable})")
    print(f"Platform: {platform.platform()}")
    print(f"Free disk: {shutil.disk_usage(root).free / 2**30:.1f} GiB")
    print("Video devices:", ", ".join(map(str, devices)) or "none visible")
    if sys.version_info < (3, 12):
        print("Use Python 3.12 or newer.")
        return 1
    if sys.prefix == sys.base_prefix:
        print("Activate the virtual environment first.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
