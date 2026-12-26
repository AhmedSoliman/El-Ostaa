"""Build GPOS pair values in master drawing units. No changes at cursive joins."""

from functools import lru_cache
from math import sqrt, ceil
from fontTools.pens.basePen import BasePen


class Profile(BasePen):
    """Outer ink envelope, sampled in 3-unit horizontal bands."""

    def __init__(self):
        super().__init__(None)
        self.left = {}
        self.right = {}

    def _moveTo(self, p):
        self.first = p

    def _lineTo(self, p):
        self.record((self._getCurrentPoint(), p))

    def _qCurveToOne(self, b, c):
        self.record((self._getCurrentPoint(), b, c))

    def _curveToOne(self, b, c, d):
        self.record((self._getCurrentPoint(), b, c, d))

    def _closePath(self):
        self._lineTo(self.first)

    def record(self, pts):
        steps = 2 + int(sum(abs(a[1] - b[1]) for a, b in zip(pts, pts[1:])) * 0.85)
        for i in range(steps + 1):
            t = i / steps
            s = 1 - t
            weights = {
                2: (s, t),
                3: (s * s, 2 * t * s, t * t),
                4: (s**3, 3 * t * s * s, 3 * t * t * s, t**3),
            }[len(pts)]
            x = sum(w * p[0] for w, p in zip(weights, pts))
            y = round(sum(w * p[1] for w, p in zip(weights, pts)) / 3)
            self.left[y] = min(self.left.get(y, x), x)
            self.right[y] = max(self.right.get(y, x), x)


def kern_data(G, cmap, forms, liga, anchors):
    left = {}
    right = {}
    for name, (path, width) in G.items():
        pen = Profile()
        path.draw(pen)
        left[name] = pen.left
        right[name] = {k: width - x for k, x in pen.right.items()}

    def glyphs(s):
        return {cmap[ord(ch)] for ch in s}

    def base(n):
        return n.split(".")[0]

    letters = {
        n
        for cp, n in cmap.items()
        if 0x621 <= cp <= 0x763
        and n in anchors
        and n != "tatweel"
        and not n.startswith("uni")
    }
    start = (
        letters
        | {b for _, b in forms["init"]}
        | {n for n in liga.values() if "." not in n}
    )
    finish = letters | {b for _, b in forms["fina"]} | set(liga.values())
    stop = {n for n in finish if base(n) not in {a for a, b in forms["init"]}}
    tails = glyphs("رزژوؤڑ")
    digits = [glyphs(s) for s in ("٠١٢٣٤٥٦٧٨٩", "0123456789", "۰۱۲۳۴۵۶۷۸۹")]
    punct = {n for n in G if n.startswith("uni")} - set.union(*digits)

    def percentile(nums, r):
        return sorted(nums)[int(r * (len(nums) - 1))] if nums else 48

    @lru_cache(None)
    def guards(n):
        # Minimum separation for the face and the 10 x 15 raised shadow.
        result = {}
        for y, x in right[n].items():
            for rad, shift, offset in [(21, 0, 0), (12, 5, 10)]:
                for d in range(-(rad // 3), rad // 3 + 1):
                    z = y + shift + d
                    req = offset + sqrt(max(0, rad * rad - 9 * d * d)) - x
                    result[z] = max(result.get(z, -999), req)
        return result

    def adjust(a, b, target, cap):
        # a is on the right, b on the left, regardless of reading direction.
        side = left[a]
        other = right[b]
        g = guards(b)
        bound = max((g[y] - x for y, x in side.items() if y in g), default=-cap)
        gaps = [x + other[y] for y, x in side.items() if -50 <= y <= 2 and y in other]
        optical = 0.65 * percentile(gaps, 0.2) + 0.35 * percentile(gaps, 0.5)
        v = max(bound, -cap, min(6, target - optical))
        return 0 if abs(v) < 2 else round(v)

    rtl = {}
    ltr = {}
    for a in sorted(stop):
        for b in sorted(start):
            is_tail = base(a) in tails
            k = adjust(a, b, 38 if is_tail else 34, 46 if is_tail else 18)
            if k:
                rtl[a, b] = k
    for p in sorted(punct):
        for a in sorted(finish):
            k = adjust(a, p, 36, 15)
            if k:
                rtl[a, p] = k
        for b in sorted(start):
            k = adjust(p, b, 36, 12)
            if k:
                rtl[p, b] = k
    # Both systems of decimal digits run left to right.
    for ds in digits:
        for a in sorted(ds):
            for b in sorted(ds):
                k = adjust(b, a, 37, 16)
                if k:
                    ltr[a, b] = k
            for b in sorted(glyphs(".,٫٬٪%:°/+-")):
                for i, j in [(a, b), (b, a)]:
                    k = adjust(j, i, 35, 10)
                    if k:
                        ltr[i, j] = k
    # End-of-word overhangs can otherwise make a normal space look doubled.
    for a in sorted(finish):
        gap = percentile([x for y, x in left[a].items() if -38 <= y <= 0], 0.25)
        k = round(max(-24, min(0, 15 - gap)))
        if k <= -4:
            rtl[a, "space"] = k

    # Reserve the mark zone for each base, including the two components
    # of lam-alef. High marks can stack, so use the full shadda + vowel height.
    @lru_cache(None)
    def zones(n, upper):
        if n not in anchors or n in punct:
            return []
        components = anchors[n] if n in liga.values() else [anchors[n]]
        return [
            (x, y - 121 if upper else y, y if upper else y + 65)
            for x, y in (c[0 if upper else 1] for c in components)
        ]

    def limit(a, b, upper):
        width = G[b][1]
        req = -100
        for x, lo, hi in zones(a, upper):
            side = min(
                (v for y, v in right[b].items() if lo - 20 <= 3 * y <= hi + 5),
                default=200,
            )
            req = max(req, 49 - x - side)
            for u, v, w in zones(b, upper):
                if hi + 6 >= v and lo - 6 <= w:
                    req = max(req, 74 - x - width + u)
        for x, lo, hi in zones(b, upper):
            side = min(
                (v for y, v in left[a].items() if lo - 6 <= 3 * y <= hi + 6),
                default=200,
            )
            req = max(req, 40 + x - width - side)
        return min(0, ceil(req))

    extra = {}
    for pair, k in list(rtl.items()):
        a, b = pair
        if k >= 0 or b == "space":
            continue
        regular = max(k, limit(a, b, True))
        safe = max(regular, limit(a, b, False))
        if safe:
            rtl[pair] = safe
        else:
            del rtl[pair]
        if regular < safe:
            extra[pair] = regular - safe
    return rtl, ltr, extra


def kern_features(rtl, ltr, extra, S):
    def rules(pairs, rtl):
        # RTL adjustments need matching placement and advance so connected
        # neighbours move as a unit. LTR figures only need an advance.
        return [
            "pos %s %s %s;" % (a, b, ("<%d 0 %d 0>" % (k * S, k * S) if rtl else k * S))
            for (a, b), k in pairs.items()
        ]

    first = " ".join(sorted({a for a, b in extra}))
    second = " ".join(sorted({b for a, b in extra}))
    return "\n".join(
        [
            "@TailFirst = [" + first + "];",
            "@TailSecond = [" + second + "];",
            "@RaisedTails = [waw waw.fina wawHamza wawHamza.fina reh reh.fina zain zain.fina jeh jeh.fina rreh rreh.fina];",
            "lookup OpenUnder {",
            "lookupflag IgnoreMarks;",
        ]
        + rules(extra, True)
        + [
            "} OpenUnder;",
            "feature kern {",
            "lookup ArabicSpacing {",
            "lookupflag IgnoreMarks;",
        ]
        + rules(rtl, True)
        + [
            "} ArabicSpacing;",
            "lookup TailSpacing {",
            "lookupflag UseMarkFilteringSet @low;",
            "ignore pos @RaisedTails' @low @TailSecond @low;",
            "pos @RaisedTails' lookup OpenUnder @low @TailSecond;",
            "ignore pos @TailFirst' @TailSecond @low;",
            "pos @TailFirst' lookup OpenUnder @TailSecond;",
            "} TailSpacing;",
            "lookup FigureSpacing {",
        ]
        + rules(ltr, False)
        + ["} FigureSpacing;", "} kern;"]
    )
