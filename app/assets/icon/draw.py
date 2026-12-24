# /// script
# requires-python = ">=3.11"
# dependencies = ["resvg-py==0.6.0"]
# ///
"""Draws the Chillifries icon and writes every file beside this one.

    uv run --script app/assets/icon/draw.py

The idea: a box of fries that is also the player's bars. Three fries are played (paper), two are still to come (mute).
Everything sits on whole pixels at every size, so small sizes have their own spacing instead of being scaled down.
"""
import shutil
from pathlib import Path

import resvg_py

HERE = Path(__file__).parent
GROUND, PAPER, MUTE = "#0A0A0A", "#FFFFFF", "#6E6E6E"

# On a 14 x 14 grid. Fry 2 wide, gap 1. The end fries stand behind the raised corners of the box.
FIVE = dict(tops=(1, 4, 0, 3, 2), rims=(7, 9, 9, 9, 7), tall=14, late=2)
# The Mac's 16 px tile has room for three.
THREE = dict(tops=(0, 2, 1), rims=(6, 7, 6), tall=10, late=1, lift=1)


def mark(x, y, fry, gap, late_ink, tops, rims, tall, late, lift=None):
    """The mark with its top left corner at x, y. Returns its width, and the shapes."""
    n = len(tops)
    width = n * fry + (n - 1) * gap
    row = lambda v: y + round(v * width / tall)
    out = []
    for i, (top, rim) in enumerate(zip(tops, rims)):
        ink = late_ink if i >= n - late else f'fill="{PAPER}"'
        out.append(f'<rect x="{x + i * (fry + gap)}" y="{row(top)}" width="{fry}" height="{row(rim) - (lift or gap) - row(top)}" {ink}/>')
    left, right, high, low = x + fry, x + width - fry, row(rims[0]), row(rims[1])
    out.append(f'<path d="M{x} {high}H{left}V{low}H{right}V{high}H{x + width}V{y + width}H{x}Z" fill="{PAPER}"/>')
    return "".join(out)


def tile(size, shape, fry, gap, kind=FIVE, late_ink=f'fill="{MUTE}"'):
    n = len(kind["tops"])
    at = (size - n * fry - (n - 1) * gap) / 2
    assert at == int(at), f"{size} px: the mark is not centred on whole pixels"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'{shape}{mark(int(at), int(at), fry, gap, late_ink, **kind)}</svg>\n')


def square(size, fry, gap):
    return tile(size, f'<rect width="{size}" height="{size}" fill="{GROUND}"/>', fry, gap)


def mac(size, margin, fry, gap, kind=FIVE):
    """The Mac draws no mask on an .icns, so the tile carries the system's own shape and margin."""
    a, b = margin, size - margin
    r = (b - a) * 0.225
    p = lambda sx, sy, u, v: f"{(a if sx < 0 else b) - sx * u * r:.3f} {(a if sy < 0 else b) - sy * v * r:.3f}"
    e, f, g, h, k, m, q = 1.52866, 1.08849, 0.86841, 0.63149, 0.07491, 0.37282, 0.16906
    half = lambda sx, sy, s: [p(sx, sy, *(t if s else t[::-1])) for t in
                              ((e, 0), (f, 0), (g, 0), (h, k), (m, q), (q, m), (k, h), (0, g), (0, f), (0, e))]
    d = ""
    for sx, sy, s in ((1, -1, True), (1, 1, False), (-1, 1, True), (-1, -1, False)):
        c = half(sx, sy, s)
        d += f"{'L' if d else 'M'}{c[0]}" + "".join(f"C{c[i]} {c[i + 1]} {c[i + 2]}" for i in (1, 4, 7))
    return tile(size, f'<path d="{d}Z" fill="{GROUND}"/>', fry, gap, kind)


def png(svg, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=svg)))


def text(svg, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg)


LINUX = {16: (2, 1), 22: (2, 2), 24: (2, 2), 32: (4, 2), 48: (6, 2), 64: (6, 3), 128: (12, 6), 256: (24, 12), 512: (48, 24)}
MAC = {16: (1, 2, 2, THREE), 32: (3, 2, 2), 64: (6, 6, 2), 128: (12, 10, 5), 256: (25, 20, 10), 512: (50, 40, 20), 1024: (100, 80, 40)}

if __name__ == "__main__":
    for old in ("hicolor", "Chillifries.iconset"):
        shutil.rmtree(HERE / old, ignore_errors=True)
    for size, (fry, gap) in LINUX.items():
        png(square(size, fry, gap), HERE / f"hicolor/{size}x{size}/apps/chillifries.png")
    text(square(128, *LINUX[128]), HERE / "hicolor/scalable/apps/chillifries.svg")
    # One ink on nothing: the desktop recolours it.
    text(tile(16, "", 2, 1, late_ink=f'fill="{PAPER}" fill-opacity=".45"').replace(PAPER, "#2E3436"),
         HERE / "hicolor/symbolic/apps/chillifries-symbolic.svg")
    text(mac(1024, *MAC[1024]), HERE / "chillifries-macos.svg")
    for size, spec in MAC.items():
        if size <= 512 and size != 64:
            png(mac(size, *spec), HERE / f"Chillifries.iconset/icon_{size}x{size}.png")
        if size not in (16, 128):
            png(mac(size, *spec), HERE / f"Chillifries.iconset/icon_{size // 2}x{size // 2}@2x.png")
