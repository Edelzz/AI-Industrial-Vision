"""Day 01 acquisition and local manifest handling."""
import csv
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np

CONDITIONS = (
    ("normal", "standard"), ("low", "standard"), ("bright", "standard"),
    ("normal", "near"), ("normal", "far"),
)
FIELDS = ("image_id", "timestamp", "width", "height", "camera_index",
          "lighting", "distance", "image_path", "session_id")


def save_frame(root: Path, frame: np.ndarray, camera: int, session: str,
               condition: tuple[str, str], timestamp: datetime) -> Path:
    height, width = frame.shape[:2]
    stamp = timestamp.astimezone(timezone.utc)
    image_id = stamp.strftime("%Y%m%dT%H%M%S_%fZ") + "_" + uuid4().hex[:8]
    relative = Path("raw") / session / f"{image_id}.png"
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(".png", frame)
    if not ok:
        raise OSError("PNG encoding failed")
    manifest = root / "day01.csv"
    with manifest.open("a+", newline="", encoding="utf-8") as stream:
        stream.seek(0)
        header = next(csv.reader(stream), None)
        if header is not None and header != list(FIELDS):
            raise ValueError("Unexpected day01.csv columns")
        with path.open("xb") as image:
            image.write(encoded.tobytes())
        writer = csv.writer(stream)
        if header is None:
            writer.writerow(FIELDS)
        writer.writerow((image_id, stamp.isoformat(), width, height, camera,
                         *condition, relative.as_posix(), session))
    return path


def verify(root: Path) -> dict[tuple[str, str], int]:
    counts = dict.fromkeys(CONDITIONS, 0)
    seen = set()
    with (root / "day01.csv").open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != list(FIELDS):
            raise ValueError("Unexpected manifest header")
        for row in rows:
            if None in row or not all(row.values()):
                raise ValueError(f"Incomplete row {rows.line_num}")
            key = row["lighting"], row["distance"]
            image_id = row["image_id"]
            path = root / row["image_path"]
            if (key not in counts or image_id in seen or int(row["camera_index"]) < 0
                    or datetime.fromisoformat(row["timestamp"]).tzinfo is None
                    or path != root / "raw" / row["session_id"] / f"{image_id}.png"
                    or not path.resolve().is_relative_to((root / "raw").resolve())
                    or not path.is_file()):
                raise ValueError(f"Invalid metadata or missing image at row {rows.line_num}")
            frame = cv2.imread(str(path))
            if frame is None or frame.shape[:2] != (int(row["height"]), int(row["width"])):
                raise ValueError(f"Unreadable image or wrong dimensions: {path}")
            seen.add(image_id)
            counts[key] += 1
    return counts
