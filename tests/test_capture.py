import csv
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cv2
import numpy as np

from scripts import capture
from src.vision.acquisition import CONDITIONS, save_frame, verify


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.frame = np.full((120, 320, 3), 42, dtype=np.uint8)

    def test_png_manifest_and_missing_image(self):
        stamp = datetime.now(timezone.utc)
        for condition in CONDITIONS:
            for _ in range(2):
                path = save_frame(self.root, self.frame, 1, "test", condition, stamp)
        self.assertEqual(verify(self.root), dict.fromkeys(CONDITIONS, 2))
        with (self.root / "day01.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[-1]["timestamp"], stamp.isoformat())
        self.assertEqual(rows[-1]["camera_index"], "1")
        path.unlink()
        with self.assertRaises(ValueError):
            verify(self.root)

    @patch("scripts.capture.cv2.VideoCapture")
    def test_unavailable(self, factory):
        factory.return_value.isOpened.return_value = False
        with self.assertRaisesRegex(OSError, "Cannot open"):
            capture.capture(99, 640, 480)
        factory.return_value.release.assert_called_once()

    @patch("scripts.capture.cv2.VideoCapture")
    def test_read_error(self, factory):
        factory.return_value.read.return_value = False, None
        with self.assertRaisesRegex(OSError, "read failed"):
            capture.capture(0, 640, 480)
        factory.return_value.release.assert_called_once()

    @patch("scripts.capture.cv2.getWindowProperty", return_value=1)
    @patch("scripts.capture.cv2.imshow")
    @patch("scripts.capture.cv2.waitKey")
    @patch("scripts.capture.cv2.VideoCapture")
    def test_keys_and_clean_pixels(self, factory, wait, show, visible):
        cap = factory.return_value
        cap.read.return_value = True, self.frame.copy()
        cap.get.return_value = 30
        for quit_key in (27, ord("q"), ord("Q")):
            wait.side_effect = [ord("4"), ord("S"), quit_key]
            with patch.object(capture, "DATA", self.root):
                capture.capture(1, 1280, 720)
        self.assertEqual(cap.release.call_count, 3)
        self.assertEqual(verify(self.root)[("normal", "near")], 3)
        for path in self.root.rglob("*.png"):
            np.testing.assert_array_equal(cv2.imread(str(path)), self.frame)

    def test_bad_header(self):
        (self.root / "day01.csv").write_text("bad header\n")
        with self.assertRaises(ValueError):
            save_frame(self.root, self.frame, 0, "test", CONDITIONS[0], datetime.now(timezone.utc))
        self.assertFalse(list(self.root.rglob("*.png")))

    @patch("scripts.capture.cv2.VideoCapture")
    @patch("scripts.capture.perf_counter", side_effect=[10, 10.5, 11])
    def test_probe_measures_instead_of_trusting_driver(self, timer, factory):
        cap = factory.return_value
        cap.read.return_value = True, self.frame
        cap.get.return_value = 30
        with self.assertLogs(level="INFO") as logs:
            capture.capture(0, 1280, 720, probe=True)
        self.assertIn("actual=320x120 loop_fps=2.0", logs.output[-1])
        cap.release.assert_called_once()

    def test_resolution_mismatch(self):
        path = save_frame(self.root, self.frame, 0, "test", CONDITIONS[0],
                          datetime.now(timezone.utc))
        cv2.imwrite(str(path), self.frame[:10])
        with self.assertRaisesRegex(ValueError, "dimensions"):
            verify(self.root)

    @patch("scripts.capture.cv2.imencode", return_value=(False, None))
    def test_encoding_failure(self, encode):
        with self.assertRaises(OSError):
            save_frame(self.root, self.frame, 0, "test", CONDITIONS[0],
                       datetime.now(timezone.utc))
        self.assertFalse((self.root / "day01.csv").exists())
