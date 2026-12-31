"""Generate paired product labels. Run from the repository root."""
import csv
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import zxingcpp as zx

OUT = Path("results/day01/labels")
FORMATS = [
    ("QR", "QR Code", zx.QRCode, "#00776d"),
    ("DM", "Data Matrix", zx.DataMatrix, "#334bb3"),
]
INK = "#122439"


def label(page: Image.Image, x: int, y: int, text: str, size: int,
          color: str = INK, bold: bool = False) -> None:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    ImageDraw.Draw(page).text((x, y), text, fill=color, font=font, anchor="lm")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    with (OUT / "manifest.csv").open("w", newline="", encoding="utf8") as stream, \
            ZipFile(OUT / "phone.zip", "w") as archive:
        rows = csv.writer(stream)
        rows.writerow(["id", "format", "payload", "source", "file", "page", "row", "column"])
        for number, (prefix, name, fmt, accent) in enumerate(FORMATS, 1):
            page = Image.new("RGB", (2480, 3508), "white")
            pages.append(page)
            draw = ImageDraw.Draw(page)
            label(page, 110, 108, "AI INDUSTRIAL VISION   /   01", 36, accent, True)
            label(page, 110, 212, name, 90, bold=True)
            label(page, 1930, 212, f"A01    /    {number:02}   of   02", 42)
            for i in range(10):
                serial = f"{i+1:04}"
                ident = f"{prefix}-{i+1:02}"
                payload = f"PROD:A01:{serial}"
                code = zx.create_barcode(payload, fmt, force_square=True)
                grid = Image.fromarray(np.asarray(code.to_image(add_quiet_zones=False)))
                if grid.width != grid.height:
                    raise ValueError("Expected a square symbol")

                def symbol(max_size: int) -> Image.Image:
                    side = max_size // grid.width * grid.width
                    return grid.resize((side, side), Image.Resampling.NEAREST)

                phone = Image.new("RGB", (1080, 1400), "white")
                label(phone, 70, 100, name, 58, accent, True)
                label(phone, 795, 100, ident, 52, bold=True)
                tile = symbol(756)
                phone.paste(tile, ((1080-tile.width)//2, (1400-tile.height)//2))
                label(phone, 70, 1250, payload, 58, bold=True)
                label(phone, 70, 1330, "AI INDUSTRIAL VISION    /    TEST LABEL", 30, accent)
                path = OUT / f"{ident}.png"
                phone.save(path)
                result, = zx.read_barcodes(np.asarray(Image.open(path).convert("L")))
                if (result.format, result.text) != (fmt, payload):
                    raise ValueError(path)
                archive.write(path, path.name)

                row, col = divmod(i, 2)
                x, y = 110 + col * 1130, 330 + row * 610
                draw.rectangle((x, y, x+1130, y+610), outline="#b8c5cf", width=2)
                tile = symbol(378)
                page.paste(tile, (x+(560-tile.width)//2, y+(610-tile.height)//2))
                label(page, x+570, y+152, name, 44, accent, True)
                label(page, x+570, y+274, ident, 98, bold=True)
                label(page, x+570, y+396, payload, 48)
                label(page, x+570, y+494, "AI INDUSTRIAL VISION", 30, accent, True)
                rows.writerow([ident, name, payload, "SYNTHETIC", path.name, number, row+1, col+1])
            label(page, 110, 3440, "A4    /    100%    /    Cut along the grey lines", 32)
    pages[0].save(OUT / "labels.pdf", save_all=True, append_images=pages[1:],
                  resolution=300, quality=96, subsampling=0)
    print("20 PNG labels verified")


if __name__ == "__main__":
    main()
