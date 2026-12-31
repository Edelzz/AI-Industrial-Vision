# AI Industrial Vision

[Tiếng Việt](../vi/README.md) · English

How often do preprocessing and AI localization improve QR Code and Data Matrix
ECC 200 recognition from a webcam, and how many milliseconds do they add per
inspection on a CPU?

**Status** — The Python environment and initial checks are ready. Day 01 is
pending. Camera capture, decoding and benchmarks have yet to run.

## Getting started on Ubuntu 24.04

Use Python 3.12 with venv support. From the repository root, create the
environment once per machine.

```bash
python3 -m venv .venv
```

In each new terminal, run both commands.

```bash
source .venv/bin/activate
python scripts/check_env.py
```

The script reports Python, OS, free disk space and visible video devices.
Exit code 0 confirms Python 3.12 or later in a virtual environment. It does
not open the webcam. If you see `none visible`, run `ls -l /dev/video*` on
the Ubuntu host with the camera.

Setup uses the standard library. Once tested packages appear in
[requirements.txt](../../requirements.txt), run `python -m pip install -r requirements.txt`
inside the environment.

## Experiment design

| Method | Planned pipeline |
| --- | --- |
| A | Decode the original image with ZXing-C++ |
| B | Preprocess with OpenCV, then decode with ZXing-C++ |
| C | Locate with YOLO, crop with a margin, then apply B |

Use the same test set and known payloads to measure correct reads, wrong
reads, missed reads and latency. AI only locates codes. A valid product
string can differ from the true payload, so measure decoding correctness
separately from business acceptance.

Planned integrations include SQLite history, a C# Avalonia interface and
a simulated PLC over Modbus TCP on localhost.

## Starting Day 01

Open the webcam, record actual resolution and FPS, and save 10 images at
different lighting levels and distances with a manifest. Keep originals
in `dataset/raw/` locally and use fictional product labels.

- [Progress and next steps](PROGRESS.md)
- [Codex collaboration guide](AGENTS.md)

## Bilingual reports

Use identical filenames in `docs/vi/` and `docs/en/`. Update both copies together.

- [Daily project report](REPORT.md)

Share raw data, images and logs. Store measurements under `results/<run_id>/`
and reference the same paths in both reports.
