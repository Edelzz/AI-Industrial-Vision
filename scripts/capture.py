"""Run from the project root with python -m scripts.capture."""
import argparse
from contextlib import contextmanager
from collections.abc import Iterator
from datetime import datetime, timezone
import logging
from pathlib import Path
from time import perf_counter
import tomllib
from uuid import uuid4

import cv2

from src.vision.acquisition import CONDITIONS, save_frame, verify

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset"
WINDOW = "Day 01"


@contextmanager
def open_camera(camera: int, width: int, height: int) -> Iterator[cv2.VideoCapture]:
    cap = cv2.VideoCapture(camera, cv2.CAP_V4L2)
    try:
        if not cap.isOpened():
            raise OSError(f"Cannot open /dev/video{camera}. Check device, permissions and other apps.")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        yield cap
    finally:
        cap.release()
        cv2.destroyAllWindows()


def closed(window: str) -> bool:
    try:
        return cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1
    except cv2.error as exc:
        if "NULL guiReceiver" in str(exc):
            return True
        raise


def capture(camera: int, width: int, height: int, probe: bool = False) -> None:
    session = uuid4().hex
    logging.info("session=%s camera=%d requested=%dx%d", session, camera, width, height)
    with open_camera(camera, width, height) as cap:
        start = None
        frames = 0
        fps = "..."
        group = 0
        saved = [0] * len(CONDITIONS)
        while True:
            ok, frame = cap.read()
            if not ok or frame is None or frame.size == 0:
                raise OSError("Camera frame read failed")
            now = perf_counter()
            timestamp = datetime.now(timezone.utc)
            h, w = frame.shape[:2]
            if start is None:
                start = now
                logging.info("actual=%dx%d driver_fps=%.2f", w, h, cap.get(cv2.CAP_PROP_FPS))
            else:
                frames += 1
                elapsed = now - start
                if elapsed >= 1:
                    fps = f"{frames / elapsed:.1f}"
                    logging.info("actual=%dx%d loop_fps=%s", w, h, fps)
                    if probe:
                        return
                    frames, start = 0, now
            if probe:
                continue

            # Draw only on the preview. The dataset keeps original pixels.
            preview = frame.copy()
            lighting, distance = CONDITIONS[group]
            lines = (f"{w}x{h}  FPS {fps}",
                     f"{group+1}: {lighting} / {distance}  saved {saved[group]}",
                     "1-5 group | S save | Q/Esc quit")
            for i, text in enumerate(lines):
                for color, thickness in [((0, 0, 0), 3), ((255, 255, 255), 1)]:
                    cv2.putText(preview, text, (6, 22 + i * 24),
                                cv2.FONT_HERSHEY_SIMPLEX, min(0.6, w / 650), color, thickness)
            cv2.imshow(WINDOW, preview)
            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q"), ord("Q")) or closed(WINDOW):
                break
            if ord("1") <= key <= ord("5"):
                group = key - ord("1")
            elif key in (ord("s"), ord("S")):
                path = save_frame(DATA, frame, camera, session, CONDITIONS[group], timestamp)
                saved[group] += 1
                logging.info("saved=%s lighting=%s distance=%s", path.relative_to(DATA), lighting, distance)



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    with (ROOT / "configs/camera.toml").open("rb") as stream:
        for field, default in tomllib.load(stream).items():
            parser.add_argument("--" + field, type=int, default=default)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--probe", action="store_true", help="measure without preview or saving")
    mode.add_argument("--verify", action="store_true", help="check local images and manifest")
    args = parser.parse_args()
    if args.camera < 0 or min(args.width, args.height) < 1:
        parser.error("Use a nonnegative camera index and positive dimensions")
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(ROOT / "logs/day01.log")])
    try:
        if args.verify:
            counts = verify(DATA)
            for key, count in counts.items():
                logging.info("%s/%s: %d", *key, count)
            if min(counts.values()) < 2:
                raise ValueError("Need at least two images per group")
            return 0
        capture(args.camera, args.width, args.height, args.probe)
        return 0
    except (OSError, ValueError, cv2.error) as exc:
        logging.error("%s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
