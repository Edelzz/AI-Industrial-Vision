import unittest
from unittest.mock import patch

import cv2
import numpy as np

from scripts.benchmark_a import evaluate, summarize
from scripts.capture import closed
from scripts.day02_samples import OUT
from scripts.decode import overlay
from src.vision.decoder import inspect
from src.vision.validation import validate


class MethodATests(unittest.TestCase):
    def test_validation(self):
        for sku in ["A01", "A02", "A03"]:
            self.assertEqual(validate(f"PROD:{sku}:0001")[0], "PASS")
        for payload in ["", "PROD:A01:123", "prod:A01:0001", "PROD:A01:0001\n",
                        "PROD:A01:０００１", "PROD::0001"]:
            self.assertEqual(validate(payload), ("FAIL", "invalid_format"))
        self.assertEqual(validate("PROD:X99:0001"), ("FAIL", "unknown_sku"))

    def test_fixtures(self):
        rows = evaluate(OUT/"manifest.csv")
        self.assertEqual(len(rows), 25)
        self.assertTrue(all(r["status_match"] for r in rows))
        self.assertEqual(sum(r["correct_decoding"] is True for r in rows), 23)
        self.assertTrue(all(r["total_latency_ms"] >= r["decode_ms"] > 0 for r in rows))
        pair = next(r for r in rows if r["image_id"] == "pair")
        self.assertEqual(pair["symbol_count"], 2)
        self.assertIsNone(pair["decoded_payload"])

    def test_failure(self):
        self.assertEqual(inspect(None, "webcam", "1").status, "ERROR")
        with patch("src.vision.decoder.decode", side_effect=RuntimeError("failed")):
            r = inspect(np.zeros((10, 10, 3), np.uint8), "webcam", "1")
            self.assertEqual(r.status, "ERROR")
            self.assertIn("decoder_error", r.reason)

    def test_preview(self):
        frame = cv2.imread(str(OUT/"samples/QR-01.png"))
        original = frame.copy()
        r = inspect(frame, "synthetic", "QR-01")
        self.assertIsNotNone(r.bbox)
        self.assertFalse(np.array_equal(frame, overlay(frame, r)))
        np.testing.assert_array_equal(original, frame)

    def test_closed_window(self):
        with patch("cv2.getWindowProperty", side_effect=cv2.error("NULL guiReceiver")):
            self.assertTrue(closed("test"))

    def test_metrics(self):
        base = dict(ground_truth_payload="A", correct_decoding=False, decoded_payload=None,
                    decode_ms=1, total_latency_ms=2, status_match=True)
        self.assertIsNone(summarize([base])["decoding_accuracy"])
        data = [base, dict(base, decoded_payload="B"),
                dict(base, decoded_payload="A", correct_decoding=True),
                dict(base, ground_truth_payload="", correct_decoding=None)]
        stats = summarize(data)
        self.assertEqual(stats["read_success_rate"], 1/3)
        self.assertEqual(stats["decoding_accuracy"], 1/2)
        self.assertEqual(stats["wrong_decode_rate"], 1/3)
