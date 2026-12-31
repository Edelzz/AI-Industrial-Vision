# Project report

[Tiếng Việt](../vi/REPORT.md) · English

## Day 00 — Environment setup

**2026-12-31 · PASS** for Python setup. Commands ran from the repository root on Linux.

| Command | Observed result |
| --- | --- |
| `.venv/bin/python scripts/check_env.py` | Exit 0, Python 3.12.3, 165.2 GiB free |
| `/usr/bin/python3 scripts/check_env.py` | Exit 1 as expected outside the virtual environment |
| `.venv/bin/python -m pip check` | No conflicts found |

Results were transcribed from the terminal. No raw log was saved. The session
showed no video devices. Day 01 requires opening the webcam and testing OpenCV.

## Day 01 — Industrial Machine Vision & Image Acquisition · 2026-12-31

**Day 01 · PASS** — Verified 10 webcam frames at 1280 × 720 with one QR Code and one Data Matrix per group.

- Objective — Capture controlled samples with metadata.
- Files changed — `configs/camera.toml`, `scripts/capture.py`, `src/vision/acquisition.py`, `tests/test_capture.py`, `requirements.txt`, `.gitignore`, README, REPORT, PROGRESS.
- Ubuntu 24.04.5 LTS, i5-1240P, 12 cores / 16 threads, 15 GiB RAM, 165.0 GiB free, Git 2.43.0, Python 3.12.3, pip 24.0, OpenCV 4.14.0.94, NumPy 2.6.0.

### Checks run

```bash
source .venv/bin/activate
python scripts/check_env.py
python -m pip check
python -m unittest discover -s tests -v
python -m scripts.capture --camera 99 --probe
python -m scripts.capture --probe
python -m scripts.capture --verify
```

### Results and local evidence

- [Camera log](../../results/day01/camera.log) — The 15:14:35 session recorded 25 loop measurements at 1280 × 720 (24 at 10.0 FPS and one at 10.1 FPS). Qt reported `NULL guiReceiver` while checking window visibility at the end. Window closure needs retesting.

- REAL · `logs/day01.log` — Automated probe `a02d8bd6d20744b39e0ceb5b70144420`, camera 0. Requested and received 1280 × 720. Driver reported 10.00 FPS and the read loop measured 10.0 FPS. The probe ran without preview or image saving.
- Negative test · Camera 99 failed to open as expected in a separate run.
- SYNTHETIC · `logs/day01-tests.log` — 8/8 tests passed after fixing log paths. Temporary PNG and CSV round trips passed. A black test window opened despite a missing Qt Wayland plugin warning.
- `logs/day01-environment.log` — Video devices were hidden in the sandbox. The host showed video0 and video1. No dependency conflicts.
- Removed four earlier frames and two repeat shots from the latest session and updated the manifest. `python -m scripts.capture --verify` PASS. [Webcam CSV](../../results/day01/webcam.csv) · 10/10 `PROD:A01:0001`. Screen brightness percentages, distances in cm and FOV remain unverified.
- CSV records mean grayscale and Laplacian variance inside each symbol. This selected sample cannot establish a general read rate.
- Explain how FOV changes at fixed resolution, why long exposures blur motion and why preview FPS can differ from driver FPS.
- Follow up on the Qt window closure error.


SYNTHETIC · 10 paired QR Code and Data Matrix labels. Format and payload matched for 20/20 PNGs and 20/20 PDF labels rendered at 150 dpi. Printed labels remain untested. [CSV](../../results/day01/labels/manifest.csv) · `python -m scripts.generate_labels`

## Day 02 — QR Code & Data Matrix Recognition · 2026-12-31

> **Day 02 · PASS** — Method A read 20/20 clean images, 10/10 selected webcam images and both live labels correctly.

Objective — Measure direct decoding independently of SKU validation.

Files changed — `scripts/capture.py`, `scripts/day02_samples.py`,
`scripts/decode.py`, `scripts/benchmark_a.py`, `src/vision/decoder.py`,
`src/vision/validation.py`, `tests/test_method_a.py`, requirements, README, REPORT, PROGRESS.

### Commands run

```bash
source .venv/bin/activate
python -m scripts.capture --verify
python -m pip check
python -m scripts.day02_samples
python -m scripts.decode --webcam --check-pair --seconds 90
python -m scripts.decode --webcam --camera 99 --seconds 1
python -m scripts.decode --image results/day02/samples/QR-01.png --output results/day02/preview.png
python -m scripts.benchmark_a --replay --out results/day02/baseline
python -m unittest discover -s tests -v
```

### Measurements

| Group | n | Read success | Accuracy | Wrong decode | Mean decode (ms) | Mean total (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SYNTHETIC · clean | 20 | 100% | 100% | 0% | 2.218 | 2.280 |
| REAL · replay | 10 | 100% | 100% | 0% | 5.156 | 5.207 |

[CSV](../../results/day02/baseline/method_a.csv) · [JSON](../../results/day02/baseline/summary.json) · [Synthetic](../../results/day02/manifest.csv) · [Replay](../../results/day02/replay.csv) · [Live](../../results/day02/live.jsonl) · [Tests](../../results/day02/tests.log) · [Preview](../../results/day02/preview.png)

Ubuntu 24.04.5 · i5-1240P · Python 3.12.3 · zxing-cpp 3.2.3 · OpenCV 4.14.0
(4 threads) · NumPy 2.6.0 · Pillow 13.0.0 · Git base 9192fdb + Day 02 · seed N/A.

Three warmups per manifest, one measurement per original image. Total latency
runs from frame receipt through decision, excluding disk I/O, camera wait, drawing
and logging. Correct reads match format and payload. Read success and wrong
decode rates divide correct and wrong reads respectively by all single-target
images. Accuracy divides correct reads by single-target images returning a
payload. Zero denominators yield NA.

- SYNTHETIC · 10 clean QR and 10 clean DM. All five extra cases matched. Blank
  NO_READ, malformed and unknown SKU FAIL despite correct decoding, 90° rotation
  PASS and two codes ERROR. Tests 14/14 passed. Camera 99 returned ERROR.
- REAL · Ten selected 1280 × 720 replays use the QR-01 and DM-01 phone labels
  and the declared QR-first order. These are development samples only.
- REAL · Camera 0 requested 1280 × 720. DM frame 81 took 8.006 ms to decode and
  8.236 ms total. QR frame 134 took 14.810 and 14.935 ms. Both returned
  `PROD:A01:0001`. Only first matches were logged, so no live rate is reported.
- Manual checks and limits — No required Day 02 checks remain. The Qt Wayland
  warning did not prevent display. The earlier window-close issue has a simulated
  regression test. The X button remains untested. DPM and grading are out of scope.
- Explain why a correct read can fail validation, compare finder patterns and
  describe ECC limits. Next, retain this baseline and await confirmation.

<details>
<summary>Daily results template</summary>

```markdown
## Day NN — Experiment title

Date • Status (PENDING / PASS / FAIL / BLOCKED) • run_id • commit

### Objective and acceptance criteria

### Method and reproduction steps

Record changed files, commands, hardware, versions, configuration, seed and manifest.
Classify evidence as REAL / SYNTHETIC / SIMULATED / THEORY.

### Measurements

| Group | Sample count | Metric | Value | Unit | Evidence |
| --- | --- | --- | --- | --- | --- |

### Failure analysis, limitations and outstanding checks

### Conclusions, concepts to explain and next steps
```

</details>
