"""Check the actual compiled joining contours, their welds and the COLR paints."""

from itertools import product
from check import shape
from build import FONT_DIR
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import decomposeQuadraticSegment
import pathops as sk


def segments(path):
    for op, args in path.segments:
        if op == "moveTo":
            first = prev = args[0]
            continue
        if op == "closePath":
            args = (first,)
        curves = decomposeQuadraticSegment(args) if op == "qCurveTo" else [args]
        for curve in curves:
            if prev != curve[-1]:
                yield (prev, *curve)
            prev = curve[-1]


def check_smooth(weld, y, pair):
    # On each side of the joint a control point must lie on the same
    # horizontal tangent. PathOps can merge straight tatweels into one line.
    knot = (0, y)
    handles = []
    for arc in segments(weld):
        if len(arc) == 2 and arc[0][1] == arc[1][1] == y and arc[0][0] * arc[1][0] < 0:
            return
        if arc[0] == knot:
            handles.append(arc[1])
        if arc[-1] == knot:
            handles.append(arc[-2])
    assert len(handles) == 2 and all(p[1] == y for p in handles), (pair, y, handles)
    assert handles[0][0] * handles[1][0] < 0, (pair, y, handles)


def audit():
    plain = FONT_DIR / "elostaa" / "ElOstaa-Regular.ttf"
    paint = FONT_DIR / "elostaashadow" / "ElOstaaShadow-Regular.ttf"
    mono = TTFont(plain).getGlyphSet()
    color = TTFont(paint)
    layers = color["COLR"].ColorLayers
    glyphs = color.getGlyphSet()

    def outline(g):
        path = sk.Path()
        g.draw(path.getPen())
        return path

    exits, entries = {}, {}
    for name, paints in layers.items():
        for side, suffixes in enumerate([(".init", ".medi"), (".medi", ".fina")]):
            if name != "tatweel" and not name.endswith(suffixes):
                continue
            assert [p.colorID for p in paints] == [0, 1]
            shadow, face = (outline(glyphs[p.name]) for p in paints)
            base = outline(mono[name])
            assert list(base.segments) == list(face.segments), name
            x0 = mono[name].width if side else 0
            (entries if side else exits)[name] = base.transform(1, 0, 0, 1, -x0, 0)
            for x in range(x0 - 55, x0, 5):
                for y in range(35, 216, 5):
                    assert face.contains((x, y)), (name, "face", x, y)
            for x in range(x0 + 1, x0 + 50, 4):
                for y in range(-40, -4, 5):
                    assert shadow.contains((x, y)), (name, "shadow", x, y)
                if side:
                    assert not shadow.contains((x, 15)), (name, "overpaint", x)
    assert len(entries) == 97 and len(exits) == 77
    for (m, a), (n, b) in product(entries.items(), exits.items()):
        # 60 x 250 units, less two quadratic corners of 60 x 30 / 3.
        overlap = sk.op(a, b, sk.PathOp.INTERSECTION)
        assert abs(overlap.area - 13800) < 0.01, (m, n, overlap.area)
        weld = sk.op(a, b, sk.PathOp.UNION)
        assert (
            len(list(weld.contours))
            == len(list(a.contours)) + len(list(b.contours)) - 1
        ), (m, n)
        for y in (0, 250):
            check_smooth(weld, y, (m, n))
    phrase = "الشعب يريد الكلام الكبير"
    run = shape(paint, [phrase])
    assert run == shape(plain, [phrase])
    assert all(g["g"] in layers or g["g"] == "space" for g in run[0])
    print(
        "Verified color layers, overlap, welded contours and tangents for",
        len(entries) * len(exits),
        "pairs",
    )


if __name__ == "__main__":
    audit()
