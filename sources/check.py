"""Run after build.py. Requires HarfBuzz command line utilities."""

import itertools
import subprocess
import json
import collections
from build import FONT_DIR, G, S, marks, move, sk

abc = "ٮٯٹڈڑڡںھہےݣءآأؤإئابتةثجحخدذرزسشصضطظعغفقكلمنهوىي"
dia = ["َ", "ُ", "ِ", "ْ", "ً", "ٌ", "ٍ", "َّ", "ُّ", "ِّ", "ًّ", "ٌّ", "ٍّ", "ّ", "ٰ"]


def shape(font, lines):
    out = subprocess.check_output(
        ["hb-shape", font, "-O", "json", "--text-file=-"],
        input="\n".join(lines) + "\n",
        text=True,
    )
    rows = [json.loads(r) for r in out.splitlines()]
    assert len(rows) == len(lines)
    return rows


def hit(a, b):
    x, y, X, Y = a.bounds
    u, v, U, V = b.bounds
    if x >= U or X <= u or y >= V or Y <= v:
        return False
    return sk.op(a, b, sk.PathOp.INTERSECTION).area > 0.8


def check():
    for n, (p, w) in G.items():
        for f, a in [(".medi", 0), (".init", 0), (".fina", w), (".medi", w)]:
            if n.endswith(f):
                assert all(
                    p.contains((a + (0.25 if not a else -0.25), z))
                    for z in range(-49, 0)
                ), n
    # A horizontal slice just under the tips catches an extra tooth at the bowl.
    for name, count in [("seen", 3), ("sheen", 3), ("sad", 2), ("dad", 2)]:
        for suffix in ("", ".fina"):
            path, width = G[name + suffix]
            runs = sum(
                path.contains((x, -91)) and not path.contains((x - 1, -91))
                for x in range(round(width))
            )
            assert runs == count, (name + suffix, runs)
    # The lower sweep must descend continuously from the low point toward the head.
    # Scan the actual glyph contour to catch even a small second bulge.
    for name, count in [("feh", 3), ("veh", 4)]:
        for suffix in ("", ".fina"):
            path, width = G[name + suffix]
            assert len(list(path.contours)) == count
            for y in (2, 4, 6, 8):
                runs = sum(
                    path.contains((x, y)) and not path.contains((x - 1, y))
                    for x in range(round(width))
                )
                assert runs == 1, (name + suffix, y, runs)
    print("Joins, teeth and feh bowl checks OK")
    cases = [
        p + c + d + s
        for c, d, (p, s) in itertools.product(
            abc, dia, [("", ""), ("ب", ""), ("", "ب"), ("ب", "ب")]
        )
    ]
    cases += ["ل" + d + c + d for c in "أإآا" for d in dia]
    cases += [
        "نَجَّار",
        "الخُطَّةُ ب",
        "مُبَرْمِج حَالِيًّا، نَجَّار مُسْتَقْبَلًا",
        "خَطّ الْأُسْطَى",
        "مَرْحَبًا بِالْجَمِيعِ",
    ]
    cases += [
        c + d + a + d for c, a, d in itertools.product(abc, abc, ["َ", "ِ", "ُّ", "ًّ", "ٍّ"])
    ]
    prev = None
    for font in (
        FONT_DIR / "elostaa" / "ElOstaa-Regular.ttf",
        FONT_DIR / "elostaashadow" / "ElOstaaShadow-Regular.ttf",
    ):
        rows = shape(font, cases)
        print(font, len(rows))
        for line in rows:
            for g in line:
                assert g["g"] != ".notdef"
                if g["g"] in marks:
                    assert g["ax"] == 0 and g["dy"] != 0, g
        if "Shadow" in font.name:
            assert rows == prev
        prev = rows
    collisions = collections.Counter()
    examples = {}
    for text, line in zip(cases, rows):
        x = 0
        paths = []
        for g in line:
            n = g["g"]
            p, w = G[n]
            if n != "space":
                a = move(p, x + g["dx"] / S, -g["dy"] / S)
                for ng, b in paths:
                    if (n in marks or ng in marks) and hit(a, b):
                        k = (ng, n)
                        collisions[k] += 1
                        examples[k] = text
                paths.append((n, a))
            x += g["ax"] / S
    print(
        "Mark intersections",
        sum(collisions.values()),
        [(k, n, examples[k]) for k, n in collisions.most_common(10)],
    )
    assert not collisions


if __name__ == "__main__":
    check()
