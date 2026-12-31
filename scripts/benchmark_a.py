"""One timed inspection per development image, excluding disk I/O and drawing."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

import cv2

from scripts.day02_samples import OUT
from src.vision.decoder import inspect


def summarize(rows: list[dict]) -> dict:
    positives = [r for r in rows if r["ground_truth_payload"]]
    decoded = [r for r in positives if r["decoded_payload"] is not None]
    correct = sum(r["correct_decoding"] for r in positives)
    n = len(positives)
    return dict(images=len(rows), positives=n, decoded=len(decoded), correct=correct,
                read_success_rate=correct/n if n else None,
                decoding_accuracy=correct/len(decoded) if decoded else None,
                wrong_decode_rate=(len(decoded)-correct)/n if n else None,
                average_decode_ms=mean(r["decode_ms"] for r in rows),
                average_latency_ms=mean(r["total_latency_ms"] for r in rows),
                expected_status_matches=sum(r["status_match"] for r in rows))


def evaluate(manifest: Path) -> list[dict]:
    with manifest.open() as stream:
        inputs = list(csv.DictReader(stream))
    results = []
    for item in inputs:
        path = Path(item["image_path"])
        if sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Image changed: {path}")
        frame = cv2.imread(str(path))
        if frame is None:
            raise ValueError(f"Unreadable fixture: {path}")
        if not results:
            for _ in range(3):
                inspect(frame, item["source"], "warmup")
        r = inspect(frame, item["source"], item["image_id"])
        correct = (item["barcode_type"], item["ground_truth_payload"]) == (r.symbology, r.payload)
        results.append(dict(image_id=r.frame_id, source=r.source, condition=item["condition"],
                            method=r.method, barcode_type=item["barcode_type"],
                            ground_truth_payload=item["ground_truth_payload"],
                            decoded_type=r.symbology, decoded_payload=r.payload,
                            correct_decoding=correct if item["ground_truth_payload"] else None,
                            inspection_status=r.status, expected_status=item["expected_status"],
                            status_match=r.status == item["expected_status"],
                            decode_ms=r.decode_ms, total_latency_ms=r.total_latency_ms,
                            error_reason=r.reason, symbol_count=len(r.symbols),
                            detections=json.dumps([(s.format, s.payload) for s in r.symbols]),
                            width=frame.shape[1], height=frame.shape[0],
                            inspection_id=r.inspection_id, trigger_id=r.trigger_id, timestamp=r.timestamp))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--out", type=Path, required=True, help="new run directory")
    args = parser.parse_args()
    cv2.setNumThreads(4)
    rows = evaluate(OUT/"manifest.csv")
    groups = {"clean": rows[:20], "additional": rows[20:]}
    if args.replay:
        groups["webcam_replay"] = evaluate(OUT/"replay.csv")
    stats = {name: summarize(group) for name, group in groups.items()}
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out/"method_a.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for group in groups.values():
            writer.writerows(group)
    report = json.dumps(stats, indent=2)
    (args.out/"summary.json").write_text(report+"\n")
    print(report)


if __name__ == "__main__":
    main()
