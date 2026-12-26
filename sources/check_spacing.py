"""Check actual HarfBuzz positions, including both types of digits and Arabic contextual forms."""

import collections
import itertools
import json
import subprocess
from check import abc, shape, hit
from build import (
    FONT_DIR,
    G,
    S,
    marks,
    move,
    cmap,
    forms,
    liga,
    anchors,
    original_paths,
)
from spacing import kern_data
from functools import lru_cache


def audit():
    rtl, ltr, extra = kern_data(original_paths, cmap, forms, liga, anchors)
    alphabet = list(abc + "ٱپچژکگڤیـ") + ["لا", "لإ", "لأ", "لآ"]
    punct = sorted(
        {
            chr(cp)
            for cp, n in cmap.items()
            if n.startswith("uni") and not chr(cp).isdigit()
        }
    )
    words = [
        "يا حلاوه يا ولاد",
        "يا حلاوة يا ولاد",
        "هنا بنغلط بنفسنا",
        "ورشة الأسطى",
        "فرح",
        "زينة",
        "المسمار",
        "كُرْسِيّ",
        "وِلَاد",
        "رَاقِي",
        "وَه",
        "حُرُوف",
        "رِيشَة",
        "الخطة ب",
    ]
    cases = words + [
        pre + a + b + post
        for a, b in itertools.product(alphabet, repeat=2)
        for pre, post in [("", ""), ("ب", ""), ("", "ب"), ("ب", "ب")]
    ]
    cases.extend(
        p + q
        for a, punc in itertools.product(alphabet, punct)
        for p, q in [(a, punc), (punc, a), ("ب" + a, punc), (punc, a + "ب")]
    )
    cases.extend(
        a + mark + b[0] + other + b[1:]
        for a, b in itertools.product("وارزژؤدذأآإءةٱڑڈے", alphabet)
        for mark, other in [("", "ِ"), ("ِ", "َ"), ("ِّ", "ِّ"), ("ُ", "ٌّ"), ("ْ", "َ"), ("ًّ", "ٍّ")]
    )
    cases.extend(
        x + y
        for digits in ("٠١٢٣٤٥٦٧٨٩", "0123456789", "۰۱۲۳۴۵۶۷۸۹")
        for x, y in itertools.product(digits, repeat=2)
    )
    print(
        len(cases),
        "strings per font;",
        len(set(rtl) | set(extra)),
        "RTL adjustments;",
        len(ltr),
        "LTR adjustments",
    )
    a = shape(FONT_DIR / "elostaa" / "ElOstaa-Regular.ttf", cases)
    b = shape(FONT_DIR / "elostaashadow" / "ElOstaaShadow-Regular.ttf", cases)
    assert a == b

    @lru_cache(None)
    def collision(n, m, dx, dy, shadow):
        if shadow and n not in marks:
            dx -= 10 * S
            dy -= 15 * S
        return hit(G[n][0], move(G[m][0], dx / S, dy / S))

    conflicts = collections.Counter()
    examples = {}
    for sample, run in zip(cases, a):
        x = 0
        prev = []
        last = None
        for item in run:
            n = item["g"]
            assert n != ".notdef", sample
            px = x + item["dx"]
            py = -item["dy"]
            if n not in marks:
                if last:
                    m, mx = last
                    if (m.endswith((".medi", ".fina")) or m == "tatweel") and (
                        n.endswith((".medi", ".init")) or n == "tatweel"
                    ):
                        assert px - mx == round(G[m][1] * S), (sample, n, m)
                last = (n, px)
            for m, mx, my in prev:
                if n == "space" or m == "space":
                    continue
                if n not in marks and m not in marks:
                    if m.endswith((".medi", ".fina")) or m == "tatweel":
                        continue
                for shadow in (False, True):
                    if collision(m, n, px - mx, py - my, shadow):
                        key = m, n, shadow
                        conflicts[key] += 1
                        examples[key] = sample
                        break
            prev.append((n, px, py))
            x += item["ax"]
    print(
        "Intersections",
        sum(conflicts.values()),
        [(k, v, examples[k]) for k, v in conflicts.most_common(30)],
    )
    assert not conflicts
    for word in ("وه", "ولا", "ره", "رلا", "زه", "حرو", "موه"):
        assert sum(
            i["ax"]
            for i in shape(FONT_DIR / "elostaa" / "ElOstaa-Regular.ttf", [word])[0]
        ) < sum(
            i["ax"]
            for i in json.loads(
                subprocess.check_output(
                    [
                        "hb-shape",
                        FONT_DIR / "elostaa" / "ElOstaa-Regular.ttf",
                        "-O",
                        "json",
                        "--features=-kern",
                        word,
                    ]
                )
            )
        )


if __name__ == "__main__":
    audit()
