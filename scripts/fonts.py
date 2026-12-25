# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.60.1"]
# ///
"""The faces of the app: cuts the round family out of its variable font, and measures all of them for the views.

    uv run --script scripts/fonts.py cut Nunito[wght].ttf   app/assets/fonts/Nunito-*.ttf, see docs/FONTS.md
    uv run --script scripts/fonts.py table                  app/type_table.blood
    uv run --script scripts/fonts.py check                  fails when the files or the table are not what they should be
"""
import hashlib
import pathlib
import re
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "app/assets/fonts"
TABLE = ROOT / "app/type_table.blood"

# The files of each family in the order of the slots in app/theme.blood: light, regular, medium, semibold, figures.
FAMILIES = [
    ("Geist", ["Geist-Light", "Geist-Regular", "Geist-Medium", "Geist-SemiBold", "GeistMono-Regular"]),
    # Nunito is drawn thinner than Geist. Its semibold and bold have the stems of Geist's medium and semibold.
    ("Round", ["Nunito-Light", "Nunito-Regular", "Nunito-SemiBold", "Nunito-Bold", "Nunito-Regular"]),
    ("Mono", ["GeistMono-Light", "GeistMono-Regular", "GeistMono-Medium", "GeistMono-SemiBold", "GeistMono-Regular"]),
]
CUTS = {"Light": 300, "Regular": 400, "SemiBold": 600, "Bold": 700}
VARIABLE = "bb55a5ca5c2042335b3991af27c4d0705d0ef41cac6164ac737fd8f2a1e85207"


def cut(source: pathlib.Path) -> None:
    if hashlib.sha256(source.read_bytes()).hexdigest() != VARIABLE:
        sys.exit(f"{source} is not the file docs/FONTS.md names")
    for name, weight in CUTS.items():
        font = TTFont(source, recalcTimestamp=False)
        instancer.instantiateVariableFont(font, {"wght": weight}, inplace=True, updateFontNames=True)
        font.save(FONTS / f"Nunito-{name}.ttf")


def advance(font: TTFont, code: int) -> int:
    glyph = font.getBestCmap()[code]
    return round(font["hmtx"][glyph][0] * 1000 / font["head"].unitsPerEm)


def left(font: TTFont, code: int) -> int:
    """The air before a letter, in thousandths of its size."""
    glyphs = font.getGlyphSet()
    pen = BoundsPen(glyphs)
    glyphs[font.getBestCmap()[code]].draw(pen)
    return 0 if pen.bounds is None else max(0, min(255, round(pen.bounds[0] * 1000 / font["head"].unitsPerEm)))


def covered(fonts: list[TTFont]) -> list[tuple[int, int]]:
    """What every face of a family can write past ASCII: Latin, Cyrillic and signs. The few letters of other scripts a face
    has are left out, or a word would be cut in the middle. The text engine makes the spaces by itself."""
    codes = set.intersection(*[set(f.getBestCmap()) for f in fonts])
    kept = [c for c in codes if 0xA0 <= c < 0x370 or 0x400 <= c < 0x530 or 0x1E00 <= c < 0x1F00 or 0x2010 <= c < 0x2E80]
    spans: list[tuple[int, int]] = []
    for c in sorted({*kept, 0xAD, *range(0x2000, 0x200B), 0x2028, 0x2029}):
        if spans and spans[-1][1] == c - 1:
            spans[-1] = (spans[-1][0], c)
        else:
            spans.append((c, c))
    return spans


def rows(items: list[str], n: int) -> str:
    return "".join("    " + ", ".join(items[i : i + n]) + "\n" for i in range(0, len(items), n))


def table() -> str:
    out = [
        "/// What the views have to know about the faces before anything is drawn. Made by `scripts/fonts.py table` from the files\n"
        "/// in app/assets/fonts; change it there. Lengths are thousandths of the size.\n"
        "namespace app\n"
    ]
    digits, others = [], []
    for name, files in FAMILIES:
        fonts = [TTFont(FONTS / f"{f}.ttf") for f in files]
        light, regular, medium, semibold, _ = fonts
        for f in fonts:
            cmap = f.getBestCmap()
            # `is_plain` skips these without a look.
            missing = [hex(c) for c in [*range(0x20, 0x7F), *range(0xC0, 0x100), *range(0x400, 0x440)] if c not in cmap]
            if missing:
                sys.exit(f"{name} lacks {missing}")
        up = name.upper()
        spans = covered(fonts)
        out.append(
            f"\n/// Letters of {name} past ASCII, as pairs of first and last.\n"
            f"priv const COVER_{up}: [(u32, u32); {len(spans)}] = [\n" + rows([f"({a:#x}, {b:#x})" for a, b in spans], 8).rstrip("\n") + ",\n]\n"
        )
        out.append(
            f"\n/// How far each printable ASCII letter of {name}'s medium goes on, from the space on.\n"
            f"priv const ADVANCE_{up}: [u16; 95] = [\n" + rows([str(advance(medium, c)) for c in range(32, 127)], 32).rstrip("\n") + ",\n]\n"
        )
        out.append(
            f"\n/// The air before each of them in {name}'s light, regular and semibold.\n"
            f"priv const AIR_{up}: [[u8; 95]; 3] = [\n"
            + "".join("    [" + ", ".join(str(left(f, c)) for c in range(32, 127)) + "],\n" for f in (light, regular, semibold))
            + "]\n"
        )
        digits.append(max(advance(regular, c) for c in range(48, 58)))
        two = sorted(advance(medium, c) for c in [*range(0xC0, 0x180), *range(0x400, 0x460)] if c in medium.getBestCmap())
        others.append(two[len(two) * 4 // 5])
    both = lambda xs: ", ".join(map(str, xs))
    out.append(f"\n/// The widest digit of each family's regular.\npriv const DIGITS: [u16; 3] = [{both(digits)}]\n")
    out.append(f"\n/// What a letter past ASCII takes in each family's medium; four of five take less.\npriv const OTHERS: [u16; 3] = [{both(others)}]\n")
    return "".join(out)


def check() -> None:
    said = dict(re.findall(r"^\| `([^`]+)` \|.*`([0-9a-f]{64})` \|$", (ROOT / "docs/FONTS.md").read_text(), re.M))
    here = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in FONTS.iterdir()}
    for name in sorted(said.keys() | here.keys()):
        if said.get(name) != here.get(name):
            sys.exit(f"{name}: docs/FONTS.md says {said.get(name)}, the file is {here.get(name)}")
    if TABLE.read_text() != table():
        sys.exit("app/type_table.blood is not what the fonts say: run scripts/fonts.py table")
    print(f"{len(here)} files and the table are right")


match sys.argv[1:]:
    case ["cut", source]:
        cut(pathlib.Path(source))
    case ["table"]:
        TABLE.write_text(table())
    case ["check"]:
        check()
    case _:
        sys.exit(__doc__)
