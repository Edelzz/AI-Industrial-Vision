"""Create deterministic development fixtures, separately from the Day 01 print kit."""
import csv
from hashlib import sha256
from pathlib import Path

import cv2
import numpy as np
import zxingcpp as zx

from scripts.generate_labels import FORMATS
from src.vision.decoder import decode

OUT = Path("results/day02")
FIELDS = ("image_id", "source", "condition", "barcode_type", "ground_truth_payload",
          "sku", "serial", "image_path", "expected_status", "sha256")


def render(fmt: zx.BarcodeFormat, payload: str) -> np.ndarray:
    code = zx.create_barcode(payload, fmt, force_square=True)
    tile = np.asarray(code.to_image(scale=16, add_quiet_zones=False))
    canvas = np.full((512, 512), 255, np.uint8)
    h, w = tile.shape
    x, y = (512-w)//2, (512-h)//2
    canvas[y:y+h, x:x+w] = tile
    return canvas


def generate() -> None:
    folder = OUT / "samples"
    folder.mkdir(parents=True, exist_ok=True)
    rows = []

    def add(ident: str, image: np.ndarray, fmt: str, payload: str,
            condition: str = "clean", expected: str = "PASS") -> None:
        path = folder / f"{ident}.png"
        if not cv2.imwrite(str(path), image):
            raise OSError(path)
        parts = payload.split(":")
        sku, serial = parts[1:] if len(parts) == 3 else ("", "")
        rows.append([ident, "synthetic", condition, fmt, payload, sku, serial,
                     path.as_posix(), expected, sha256(path.read_bytes()).hexdigest()])
        if condition == "clean":
            actual = decode(cv2.imread(str(path)))
            if [(s.format, s.payload) for s in actual] != [(fmt, payload)]:
                raise ValueError(f"Round trip failed: {ident}")

    for prefix, name, fmt, _ in FORMATS:
        for i in range(10):
            payload = f"PROD:A{i%3+1:02}:{i+1:04}"
            add(f"{prefix}-{i+1:02}", render(fmt, payload), name, payload)
    add("blank", np.full((512, 512), 255, np.uint8), "", "", "no_code", "NO_READ")
    add("malformed", render(zx.QRCode, "BAD-0001"), "QR Code", "BAD-0001", "format", "FAIL")
    bad = "PROD:X99:0002"
    add("unknown", render(zx.DataMatrix, bad), "Data Matrix", bad, "sku", "FAIL")
    qr = render(zx.QRCode, "PROD:A01:0001")
    dm = render(zx.DataMatrix, "PROD:A02:0002")
    add("rotated", np.rot90(qr), "QR Code", "PROD:A01:0001", "rotation_90")
    add("pair", np.hstack((qr, dm)), "", "", "multiple", "ERROR")
    with (OUT/"manifest.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print("Round trip: 20/20. Five additional cases saved.")


def webcam_manifest() -> None:
    # Known targets from the phone kit and the user's declared capture order.
    with open("results/day01/labels/manifest.csv") as stream:
        labels = {r["id"]: r for r in csv.DictReader(stream)}
    with open("results/day01/webcam.csv") as stream:
        ids = {r["image_id"] for r in csv.DictReader(stream)}
    with open("dataset/day01.csv") as stream:
        photos = sorted((r for r in csv.DictReader(stream) if r["image_id"] in ids),
                        key=lambda r: r["timestamp"])
    if len(photos) != 10 or len({r["image_id"] for r in photos}) != 10:
        raise ValueError("Expected the ten selected Day 01 photos")
    rows = []
    for i, photo in enumerate(photos):
        label = labels["QR-01" if i < 5 else "DM-01"]
        payload = label["payload"]
        path = Path("dataset") / photo["image_path"]
        rows.append([photo["image_id"], "webcam_replay", photo["lighting"]+"_"+photo["distance"],
                     label["format"], payload, *payload.split(":")[1:], path.as_posix(), "PASS",
                     sha256(path.read_bytes()).hexdigest()])
    with (OUT/"replay.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)


if __name__ == "__main__":
    generate()
    if Path("dataset/day01.csv").exists():
        webcam_manifest()
