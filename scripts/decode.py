"""File or live inspection. Press S to record a live trigger, Q/Esc to quit."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import tomllib
from time import monotonic

import cv2
import numpy as np

from scripts.capture import ROOT, closed, open_camera
from src.vision.decoder import Result, inspect

WINDOW = "Method A"
RED = (0, 0, 255)
COLORS = {"PASS": (0, 255, 0), "FAIL": RED, "NO_READ": (0, 255, 255), "ERROR": RED}


def overlay(frame: np.ndarray, r: Result) -> np.ndarray:
    color = COLORS[r.status]
    canvas = frame.copy()
    for s in r.symbols:
        cv2.polylines(canvas, [np.array(s.polygon, np.int32)], True, color, 3)
    lines = [f"{r.status}  {r.reason}", f"decode {r.decode_ms:.2f} ms | total {r.total_latency_ms:.2f} ms"]
    lines.extend(f"{s.format}  {s.payload}" for s in r.symbols)
    for i, line in enumerate(lines):
        for ink, thickness in [((0, 0, 0), 4), (color, 2)]:
            cv2.putText(canvas, line[:78], (8, 26+i*28), cv2.FONT_HERSHEY_SIMPLEX,
                        0.62, ink, thickness, cv2.LINE_AA)
    return canvas


def emit(result: Result, save: bool = False) -> None:
    line = json.dumps(asdict(result), ensure_ascii=False)
    print(line, flush=True)
    if save:
        path = ROOT / "logs/day02-live.jsonl"
        path.parent.mkdir(exist_ok=True)
        with path.open("a", encoding="utf8") as stream:
            stream.write(line + "\n")


def live(args: argparse.Namespace) -> int:
    count = 0
    seen = set()
    with open_camera(args.camera, args.width, args.height) as cap:
        deadline = monotonic() + args.seconds
        while not args.seconds or monotonic() < deadline:
            ok, frame = cap.read()
            if not ok or frame is None or not frame.size:
                raise OSError("camera_read_failed")
            count += 1
            result = inspect(frame, "webcam", str(count))
            cv2.imshow(WINDOW, overlay(frame, result))
            key = cv2.waitKey(1) & 255
            if key in (27, 81, 113) or closed(WINDOW):
                break
            # Guided check only records the two known labels, once per format.
            if args.check_pair:
                if (result.status == "PASS" and result.payload == "PROD:A01:0001"
                        and result.symbology not in seen):
                    emit(result, True)
                    seen.add(result.symbology)
                    if len(seen) == 2:
                        return 0
            elif key in (83, 115):
                emit(result, True)
    if args.check_pair:
        print("PENDING: both QR-01 and DM-01 are required")
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--image", type=Path)
    modes.add_argument("--webcam", action="store_true")
    parser.add_argument("--output", type=Path, help="new annotated PNG for file mode")
    parser.add_argument("--check-pair", action="store_true")
    parser.add_argument("--seconds", type=int, default=0)
    for name, default in tomllib.loads((ROOT/"configs/camera.toml").read_text()).items():
        parser.add_argument("--"+name, type=int, default=default)
    args = parser.parse_args()
    if args.seconds < 0 or args.camera < 0 or min(args.width, args.height) < 1:
        parser.error("Invalid time, device or dimensions")
    if args.image and args.check_pair or args.webcam and args.output:
        parser.error("Use --check-pair with --webcam and --output with --image")
    cv2.setNumThreads(4)
    try:
        if args.webcam:
            return live(args)
        frame = cv2.imread(str(args.image))
        result = inspect(frame, "replay", args.image.stem)
        if args.output and frame is not None:
            with args.output.open("xb") as stream:
                stream.write(cv2.imencode(".png", overlay(frame, result))[1].tobytes())
        emit(result)
        return int(result.status == "ERROR")
    except (OSError, cv2.error) as exc:
        emit(inspect(None, "webcam" if args.webcam else "replay", "input", str(exc)))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
