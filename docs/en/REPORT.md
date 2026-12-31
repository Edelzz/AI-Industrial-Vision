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
