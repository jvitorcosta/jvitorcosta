# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""One-off: turn my pixel-art cycling portrait into the grid the header draws.

Run with: uv run scripts/make_pixel_portrait.py <portrait image>
Writes assets/portrait.json: a palette and one string per row, a digit per cell ("." is empty). The source
image is not kept in the repo; the daily Action only reads this file.
"""

import json
import sys
from pathlib import Path

from PIL import Image

SIZE = 72
# The whole head, from the top of the helmet down to the scarf, square. Fractions of the image.
CROP = (0.288, 0.201, 0.868, 0.636)
# Hand-picked from the source, so the small patches of skin keep their colour: outline, jersey,
# two helmet greys and a shade, three skin tones.
PALETTE = ["#08060c", "#262628", "#ecfcfc", "#c4ced0", "#8c9698", "#e48e64", "#b26042", "#783e2e"]
OUT = Path(__file__).resolve().parent.parent / "assets" / "portrait.json"


def rgb(colour: str) -> tuple[int, int, int]:
    return tuple(bytes.fromhex(colour[1:]))


def distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> int:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def main(src: str) -> None:
    img = Image.open(src).convert("RGB")
    w, h = img.size
    backdrop = img.getpixel((3, 3))
    head = img.crop((round(w * CROP[0]), round(h * CROP[1]), round(w * CROP[2]), round(h * CROP[3])))
    small = head.resize((SIZE, SIZE), Image.NEAREST)
    colours = [rgb(c) for c in PALETTE]
    # A pixel on the outline's edge is half backdrop: without this it would come out as a brown speck.
    fringe = tuple((a + b) // 2 for a, b in zip(backdrop, colours[0]))

    def cell(p: tuple[int, int, int]) -> str:
        if sum(abs(a - b) for a, b in zip(p, backdrop)) < 110:
            return "."
        nearest = min(range(len(colours)), key=lambda i: distance(p, colours[i]))
        return "0" if distance(p, fringe) < distance(p, colours[nearest]) else str(nearest)

    rows = ["".join(cell(small.getpixel((x, y))) for x in range(SIZE)) for y in range(SIZE)]
    OUT.write_text(json.dumps({"palette": PALETTE, "rows": rows}, indent=0) + "\n", encoding="utf-8", newline="\n")
    print(f"{SIZE}x{SIZE}")


if __name__ == "__main__":
    main(sys.argv[1])
