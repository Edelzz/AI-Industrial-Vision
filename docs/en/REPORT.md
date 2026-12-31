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

**Day 01 · PENDING** — Camera 0 delivered 1280 × 720 at 10.0 FPS in a one-second probe without preview. Ten real samples pending.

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
- Manual checks · PENDING — No user-confirmed preview FPS, save/quit keys, group counts, WD or FOV measurements are available.
- Limitations — `--verify` reported missing `dataset/day01.csv`. No `dataset/` directory was present in the repository. The target of 10 images across five groups remains unverified. Temporary test images are excluded.
- Explain how FOV changes at fixed resolution, why long exposures blur motion and why preview FPS can differ from driver FPS.
- Next task — Take two images per group, test S/Q/Esc, review focus, preview FPS, WD and FOV, then run `python -m scripts.capture --verify`.


SYNTHETIC · 10 paired QR Code and Data Matrix labels. Format and payload matched for 20/20 PNGs and 20/20 PDF labels rendered at 150 dpi. Printed and on-screen webcam reads remain untested. [CSV](../../results/day01/labels/manifest.csv) · `python -m scripts.generate_labels`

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
