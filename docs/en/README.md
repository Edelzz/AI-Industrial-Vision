# AI Industrial Vision

[Tiếng Việt](../vi/README.md) · English

**AI Industrial Vision** explores how a laptop CPU and webcam could inspect
QR Code and Data Matrix ECC 200 product labels, validate product IDs, record
inspection history and send sorting decisions to a simulated PLC over Modbus TCP.

**When does AI localization justify the extra processing time?** A decoder
may read a clear, well-lit label directly. For a small or tilted code, the
experiment will measure whether locating and cropping it first improves
the number of correct reads.

> **Day 00** — Python 3.12.3 passed setup checks. No video device was visible
> in the session. Webcam capture is next. Decoding, AI, storage and PLC integration
> are planned. Accuracy and speed have yet to be measured.

## One product inspection

Consider `PROD:A01:0001`. The SKU is `A01` and the serial number is `0001`.
The station will check the format and SKU allowlist. Each PLC request will
carry an ID linking the result on screen to the stored inspection.

```mermaid
flowchart TD
    P[Simulated PLC] -->|Inspection request| I[Webcam or saved image]
    I --> M{Method under test}
    M -->|A| Z["Decode with ZXing-C++"]
    M -->|B| B[Preprocess with OpenCV]
    M -->|C| C[Locate and crop with YOLO]
    C --> B
    B --> Z
    Z --> V[Validate payload and assign status]
    V --> D[(Save to SQLite)]
    D --> U["C# Avalonia UI"]
    D -->|Result and ID| P
```

| Status | Example | Planned action |
| --- | --- | --- |
| `PASS` | Valid format and allowed SKU | Accept |
| `FAIL` | Decoded SKU outside the allowlist | Reject |
| `NO_READ` | No decoded payload | Hold for inspection |
| `ERROR` | Camera failure, storage failure or ambiguous codes | Raise alarm and hold |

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

## Evaluation

- **Data** — Compare normal lighting, low light, overexposure, glare, motion
  blur, skew and distant codes. Include images without codes. Split by capture
  session before augmentation to keep near-duplicates out of the test set.
- **Correctness** — Check both format and payload against known labels. Report
  correct reads, wrong reads, misses and false reads on negative images separately.
- **CPU performance** — Measure median and p95 latency, sequential FPS and
  memory usage. Compare PyTorch, ONNX Runtime and OpenVINO with the same model
  on an Intel Core i5-1240P where available.
- **Traceability** — Verify that each PLC request produces one consistent
  result across SQLite, the interface and the simulated sorter.

If the actual serial is `0001` but the decoder returns `0007`, the product
may still pass the format and SKU checks. The benchmark counts this as a wrong read.

## Deployment scope

The planned Python core will be complemented by a standalone C++ decoder,
C# Avalonia UI and local PLC simulation. The demo should run offline on
Ubuntu 24.04 once dependencies and models are available. Webcam measurements
apply only to the tested conditions. The project excludes live production
equipment and industrial print quality certification.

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
