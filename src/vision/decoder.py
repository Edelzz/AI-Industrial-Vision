"""Method A: original BGR pixels directly into ZXing-C++."""
from dataclasses import dataclass
from datetime import datetime, timezone
from time import perf_counter_ns
from uuid import uuid4

import numpy as np
import zxingcpp as zx

from .validation import validate

FORMATS = zx.BarcodeFormats([zx.QRCode, zx.DataMatrix])


@dataclass(frozen=True)
class Symbol:
    format: str
    payload: str
    polygon: tuple[tuple[int, int], ...]


@dataclass
class Result:
    inspection_id: str
    trigger_id: str
    timestamp: str
    source: str
    frame_id: str
    status: str = "ERROR"
    reason: str = ""
    method: str = "A"
    runtime: str = "zxing-cpp"
    symbology: str = "unknown"
    payload: str | None = None
    bbox: tuple[int, int, int, int] | None = None
    detector_confidence: float | None = None
    inference_ms: float | None = None
    decode_ms: float = 0
    total_latency_ms: float = 0
    symbols: tuple[Symbol, ...] = ()


def decode(frame: np.ndarray) -> tuple[Symbol, ...]:
    found = []
    for code in zx.read_barcodes(frame, formats=FORMATS, text_mode=zx.TextMode.Plain):
        pos = code.position
        corners = pos.top_left, pos.top_right, pos.bottom_right, pos.bottom_left
        found.append(Symbol(str(code.format), code.text, tuple((p.x, p.y) for p in corners)))
    return tuple(found)


def inspect(frame: np.ndarray | None, source: str, frame_id: str,
            input_error: str = "") -> Result:
    start = perf_counter_ns()
    result = Result(uuid4().hex, uuid4().hex, datetime.now(timezone.utc).isoformat(),
                    source, frame_id)
    if input_error or frame is None or not frame.size:
        result.reason = input_error or "empty_frame"
    else:
        before = perf_counter_ns()
        try:
            result.symbols = decode(frame)
        except Exception as exc:
            # The Python binding can raise several exception types.
            result.reason = f"decoder_error: {exc}"
        finally:
            result.decode_ms = (perf_counter_ns() - before) / 1e6
        if not result.reason:
            if len(result.symbols) > 1:
                result.reason = "ambiguous_multiple_codes"
            elif not result.symbols:
                result.status, result.reason = "NO_READ", "no_code"
            else:
                symbol, = result.symbols
                result.symbology, result.payload = symbol.format, symbol.payload
                x, y = zip(*symbol.polygon)
                result.bbox = min(x), min(y), max(x), max(y)
                result.status, result.reason = validate(symbol.payload)
    result.total_latency_ms = (perf_counter_ns() - start) / 1e6
    return result
