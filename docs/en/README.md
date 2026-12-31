# AI Industrial Vision

[Tiếng Việt](../vi/README.md) · English

**AI Industrial Vision** explores how a laptop CPU and webcam could inspect
QR Code and Data Matrix ECC 200 product labels, validate product IDs, record
inspection history and send sorting decisions to a simulated PLC over Modbus TCP.

**When does AI localization justify the extra processing time?** A decoder
may read a clear, well-lit label directly. For a small or tilted code, the
experiment will measure whether locating and cropping it first improves
the number of correct reads.

> **Day 02 · PASS** — Method A read 20/20 clean images, 10/10 selected webcam images and both live labels correctly.

## Day 02 · Method A — Direct decoding with ZXing-C++

| QR Code | Data Matrix ECC 200 |
| --- | --- |
| ![QR](../../results/day02/samples/QR-01.png) | ![DM](../../results/day02/samples/DM-01.png) |
| Three corner targets | Two solid edges form an L |

Both labels encode `PROD:A01:0001`. Locate the three large QR squares and
the solid L on Data Matrix. These **Finder Patterns** establish orientation.
The alternating **Timing Pattern** sets grid spacing between the QR targets
or on the two remaining Data Matrix edges.

- **1D barcodes** encode data through bar and space widths along one axis.
  **2D barcodes** use a grid. **Module Size** is the width of a cell in mm
  on the label or pixels in the frame. More distance means fewer pixels per cell.
- Keep a clear **Quiet Zone** of at least four modules per side for standard
  QR and one for Data Matrix. Leave the white border intact when printing.
- **QR Code structure** includes finder and timing patterns, format information,
  data and correction symbols. Some versions add alignment patterns.
  **Data Matrix ECC 200** uses an L border, alternating edges and one or
  more data regions.
- **Encoding** maps a string to cells. **Detection** locates and orients a code.
  **Recognition** identifies and reads it. **Decoding** recovers the payload.
  Reed–Solomon **Error Correction** can repair limited symbol damage. It cannot
  guarantee recovery with lost grid geometry or excessive corruption.
- A QR label can link a carton to a work order. Data Matrix can identify a
  small serialized part. **Direct Part Marking (DPM)** uses techniques such
  as laser engraving or dot peening on the part itself. Screen tests exclude DPM.

### Run each command from the repository root

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.day02_samples
python -m scripts.decode --image results/day02/samples/QR-01.png --output example.png
python -m scripts.decode --webcam --check-pair --seconds 90
python -m scripts.decode --webcam
python -m unittest discover -s tests -v
python -m scripts.benchmark_a --out results/day02/run_02
```

Create a missing environment with `python3 -m venv .venv`. Choose new output
names on reruns. Add `--replay` to the benchmark when the original Day 01
files are available. Present the two labels above separately on a phone or
paper. Keep the white border visible, avoid glare and wait for PASS before
switching. The pair check exits after both known targets. In ordinary webcam
mode press S to record a result in `logs/day02-live.jsonl`, Q or Esc to exit.
Use fictional data only.

### Code guide

1. `scripts/day02_samples.py` creates PNGs and verifies saved pixels by round
   trip. SKUs cycle through A01–A03. Rotation only creates a test fixture.
2. `src/vision/decoder.py` passes BGR pixels directly to ZXing, collects all
   QR/Data Matrix polygons and records time. No detection gives yellow NO_READ.
   Ambiguity and faults give red ERROR with a reason. Open failures print JSON.
3. `src/vision/validation.py` requires `PROD:<SKU>:<4 digits>` and A01–A03.
   Valid products show green PASS. Bad syntax or SKU gives red FAIL.
4. `scripts/decode.py` reuses Day 01 capture and draws on a copy.
   `scripts/benchmark_a.py` compares both type and content with the manifest.
   Reuse these inputs and rules in later comparisons.

[ZXing-C++ Python](https://github.com/zxing-cpp/zxing-cpp/tree/master/wrappers/python) · [DENSO WAVE QR](https://www.qrcode.com/en/howto/code.html) · [GS1 2D](https://ref.gs1.org/guidelines/2d-in-retail/)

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

## Day 01 · Image acquisition on Ubuntu 24.04

Open a terminal in the Ubuntu desktop session at the repository root. Create
the environment once with `python3 -m venv .venv` if needed. Activate it in
each new terminal. Install packages only on setup or when versions change.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/check_env.py
python -m scripts.capture --probe
python -m scripts.capture --camera 0 --width 1280 --height 720
```

The probe reads frames for about a second, logs measurements and closes the
camera without saving images. The last command opens the live preview. Omit
options to use `configs/camera.toml`. If opening fails, close competing apps,
check privacy controls and run `ls -l /dev/video*`. Try `--camera 1 --probe`
if available. Multiple device nodes can belong to one webcam.

### Test labels

[PDF A4](../../results/day01/labels/labels.pdf) · [PNG / ZIP](../../results/day01/labels/phone.zip) · [CSV](../../results/day01/labels/manifest.csv)

Print at 100% and cut along the grey lines or unzip on your phone. Show one label at a time. Keep the same label for all five groups.

### Collecting ten images

Fix the laptop in place. Use one fictional label parallel to the camera.
Choose a sharp reference position and mark the distance with a ruler if
available. Keep distance fixed for groups 1–3 and lighting fixed for groups
1, 4 and 5. Illuminate the label and avoid aiming lights into the lens.

| Key | Lighting | Distance | Minimum images |
| --- | --- | --- | --- |
| 1 | Normal | Standard | 2 |
| 2 | Low | Standard | 2 |
| 3 | Bright | Standard | 2 |
| 4 | Normal | Near | 2 |
| 5 | Normal | Far | 2 |

1. Adjust the scene and select its group in the preview. Keys only tag frames.
   Wait for exposure and focus to settle.
2. Tap **S** once per image. Shift the label sideways slightly between shots.
   Check the displayed group and current session count.
3. Press **Q** or **Esc** to exit and run the checks.

```bash
python -m scripts.capture --verify
python -m unittest discover -s tests -v
```

Original PNGs go to `dataset/raw/<session_id>/`. Each `dataset/day01.csv`
row records ID, UTC receipt time, actual width and height, camera index,
lighting, distance, image path relative to `dataset/` and session ID.
`logs/day01.log` records settings, FPS, saves and errors. Run one writer at
a time. Verification reopens images across **all sessions** and checks sizes,
IDs, paths and group counts. Review focus and actual conditions manually.
Shots within a session may be near duplicates.

### From sensor to saved image

- **Image Acquisition** converts light into digital frames. In `scripts/capture.py`,
  `VideoCapture` opens the device and `read()` returns a status and pixel array.
  The `finally` block releases the device even on a read failure.
- **Camera Resolution** measures width × height in pixels. `cap.set()` requests
  dimensions. `frame.shape[:2]` reports actual height then width. Drawing on
  `frame.copy()` keeps overlays out of the original image.
- **Frames Per Second (FPS)** measures frame intervals per second using
  `perf_counter()`. Display and PNG writes can reduce loop FPS. The device
  reports its own value as `driver_fps`.
- **Field of View (FOV)** describes the visible area at the object plane.
  Place a ruler across the label plane. Divide horizontal pixels by visible
  width in mm to estimate pixels/mm at that plane.
- **Working Distance (WD)** runs from the front of the lens to the object.
  Moving farther away usually increases visible width and shrinks the code
  in pixels at fixed resolution. Record measured WD and FOV for mentor review.
- **Exposure Time** is the light collection interval. During a long exposure,
  a moving point can cross several pixels and appear blurred.
- **Rolling Shutter** exposes rows at staggered times and can skew moving
  labels. **Global Shutter** exposes rows together but long exposures can
  still blur motion. This webcam's shutter type is unverified.

`src/vision/acquisition.py` encodes and saves the PNG before appending its
CSV row. UTC records software receipt time, which may differ from sensor exposure.

## Bilingual reports

Use identical filenames in `docs/vi/` and `docs/en/`. Update both copies together.

- [Daily project report](REPORT.md)

Share raw data, images and logs. Store measurements under `results/<run_id>/`
and reference the same paths in both reports.
