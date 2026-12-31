# Project progress

[Tiếng Việt](../vi/PROGRESS.md) · English

## 2026-12-31

**Day 01 · PENDING** — Camera 0 delivered 1280 × 720 at 10.0 FPS in a one-second probe without preview. Ten real samples pending.

- [Camera log](../../results/day01/camera.log) — The 15:14:35 session recorded 25 loop measurements at 1280 × 720 (24 at 10.0 FPS and one at 10.1 FPS). Qt reported `NULL guiReceiver` while checking window visibility at the end. Window closure needs retesting.

8/8 automated tests passed. `python -m scripts.capture --verify` reported missing `dataset/day01.csv`. Preview FPS and real image counts remain unconfirmed. Reconcile user results with the CSV and `logs/day01.log` when available. [Changed files, commands and evidence](REPORT.md).

SYNTHETIC · 10 paired QR Code and Data Matrix labels. Format and payload matched for 20/20 PNGs and 20/20 PDF labels rendered at 150 dpi. Printed and on-screen webcam reads remain untested.
