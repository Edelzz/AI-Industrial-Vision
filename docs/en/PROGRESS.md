# Project progress

[Tiếng Việt](../vi/PROGRESS.md) · English

## 2026-12-31

**Day 01 · PASS** — Verified 10 webcam frames at 1280 × 720 with one QR Code and one Data Matrix per group.

- [Camera log](../../results/day01/camera.log) — The 15:14:35 session recorded 25 loop measurements at 1280 × 720 (24 at 10.0 FPS and one at 10.1 FPS). Qt reported `NULL guiReceiver` while checking window visibility at the end. Window closure needs retesting.

Removed four earlier frames and two repeat shots from the latest session and updated the manifest. `python -m scripts.capture --verify` PASS. [Webcam CSV](../../results/day01/webcam.csv) · 10/10 `PROD:A01:0001`. Screen brightness percentages, distances in cm and FOV remain unverified.

> **Day 02 · PASS** — Method A read 20/20 clean images, 10/10 selected webcam images and both live labels correctly.

14/14 tests passed. All five additional cases matched. [Report, commands and logs](REPORT.md). Baseline saved. Awaiting confirmation.
