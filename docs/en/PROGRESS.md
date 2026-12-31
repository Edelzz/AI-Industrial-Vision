# Project progress

[Tiếng Việt](../vi/PROGRESS.md) · English

## 2026-12-31 — Repository setup

**PASS** for Python setup. **PENDING** for Day 01.

- Added AGENTS.md, PROJECT_PLAN.md, README.md, .gitignore, requirements.txt,
  scripts/check_env.py and this checkpoint.
- `.venv/bin/python scripts/check_env.py` returned 0 with Python 3.12.3,
  165.2 GiB free and no visible video devices.
- `/usr/bin/python3 scripts/check_env.py` returned 1 outside the environment as expected.
- `.venv/bin/python -m pip check` found no conflicts. OpenCV is pending.
- `git check-ignore` confirmed exclusions for the virtual environment, raw images,
  .env and ONNX models.

Next, check camera access on the host, test OpenCV and implement the capture CLI
for Day 01 in the local project plan.

Bilingual documentation and the [Day 00 report](REPORT.md) are ready.
