"""Shape one Arabic line and export its welded monochrome silhouette in millimetres."""

import argparse
import json
import math
from pathlib import Path
import subprocess
import unicodedata
import pathops as sk
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT = (
    Path(__file__).resolve().parent.parent
    / "fonts"
    / "ttf"
    / "elostaa"
    / "ElOstaa-Regular.ttf"
)


def weld(text, alternate=False):
    if not text.strip() or len(text.splitlines()) != 1 or "\n" in text or "\r" in text:
        raise ValueError("Expected one nonempty line.")
    if any(unicodedata.bidirectional(c) in ("L", "EN", "AN") for c in text):
        raise ValueError(
            "Only one right-to-left Arabic line is supported. Set digits and Latin text separately."
        )
    cmd = [
        "hb-shape",
        "--direction=rtl",
        "--script=arab",
        "--features=ss01=" + str(int(alternate)),
        "--output-format=json",
        str(FONT),
        "--text-file=-",
    ]
    row = json.loads(subprocess.check_output(cmd, input=text + "\n", text=True))
    if any(g["g"] == ".notdef" for g in row):
        raise ValueError("Input contains unsupported characters.")
    out = sk.Path()
    with TTFont(FONT) as font:
        glyphs = font.getGlyphSet()
        x = 0
        for g in row:
            path = sk.Path()
            glyphs[g["g"]].draw(path.getPen())
            if path.points:
                path = path.transform(1, 0, 0, 1, x + g["dx"], g["dy"])
                out = sk.op(out, path, sk.PathOp.UNION)
            x += g["ax"]
    if not out.points:
        raise ValueError("No visible outlines.")
    return out


def export(text, width, alternate=False):
    if not math.isfinite(width) or width <= 0:
        raise ValueError("Width must be a positive number of millimetres.")
    out = weld(text, alternate)
    left, bottom, right, top = out.bounds
    w, h = right - left, top - bottom
    pen = SVGPathPen(None, ntos=lambda x: format(x, ".10g"))
    out.draw(TransformPen(pen, (1, 0, 0, -1, -left, top)))
    data = pen.getCommands()
    assert data.count("M") == data.count("Z") == len(list(out.contours))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}mm" height="{width * h / w:.8f}mm" viewBox="0 0 {w} {h}">\n'
        f'  <path fill="#000000" fill-rule="evenodd" d="{data}"/>\n</svg>\n'
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("output", type=Path)
    parser.add_argument("--width-mm", required=True, type=float)
    parser.add_argument(
        "--ss01", action="store_true", help="Use the original Plan B lettering."
    )
    args = parser.parse_args()
    if args.output.suffix.lower() != ".svg":
        parser.error("Choose an SVG output filename.")
    try:
        artwork = export(args.text, args.width_mm, args.ss01)
        with args.output.open("x", encoding="utf-8") as dest:
            dest.write(artwork)
    except (ValueError, FileExistsError) as err:
        parser.error(str(err))
