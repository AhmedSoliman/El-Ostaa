"""El Ostaa | خط الأسطى. Original outlines. Run with Python 3.13, fonttools and skia-pathops."""

import json
import math
import unicodedata as ud
from pathlib import Path
from ufoLib2 import Font
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.reverseContourPen import ReverseContourPen
import pathops as sk

SOURCE_DIR = Path(__file__).resolve().parent
FONT_DIR = SOURCE_DIR.parent / "fonts" / "ttf"
VERSION = "1.100"
COPYRIGHT = (SOURCE_DIR.parent / "OFL.txt").read_text(encoding="utf-8").splitlines()[0]
# Master drawing grid, y down. All joining strokes meet between -50 and 0.
S = 5


def P(s):
    if isinstance(s, sk.Path):
        return s
    a = sk.Path()
    parse_path(s, a.getPen())
    a.fillType = sk.FillType.EVEN_ODD
    return sk.simplify(a)


def union(*items):
    a = sk.Path()
    for i in items:
        if i:
            a.addPath(P(i))
    return sk.simplify(a) if a.points else a


def move(p, x=0, y=0, s=1, h=None):
    return P(p).transform(s, 0, 0, s if h == None else h, x, y)


def poly(*seq):
    return "M" + " ".join(map(str, seq)) + "Z"


def bar(x, w):
    return poly(x, -50, x + w, -50, x + w, 0, x, 0)


def diamond(x, y, r=24):
    return poly(x - r, y, x - 1, y - r * 0.93, x + r, y, x + 1, y + r * 0.93)


def dots(n, x, y):
    if n == 1:
        return diamond(x, y)
    a = union(diamond(x - 17, y, 20), diamond(x + 17, y - 1, 20))
    return a if n == 2 else union(a, diamond(x, y + (-30 if y < 0 else 30), 18))


G = {}
cmap = {}
anchors = {}
marks = {}
liga = {}
forms = {"init": [], "medi": [], "fina": []}


def store(n, p, w, cp=None):
    G[n] = (P(p) if p else sk.Path(), w)
    if cp != None:
        cmap[ord(cp) if type(cp) == str else cp] = n


def place(n, p, l=False, r=False, w=None, cp=None, top=None, bot=None, pad=11):
    p = P(p)
    x, y, X, Y = p.bounds
    dx = 0 if l else pad - x
    width = (w if r else X + pad) + dx
    store(n, move(p, dx), width, cp)

    def anchor(a, default):
        if a == None:
            a = ((x + X) / 2, default)
        if isinstance(a, (float, int)):
            a = (a, default)
        return (a[0] + dx, a[1])

    anchors[n] = anchor(top, y - 15), anchor(bot, Y + 25)


def arab(c, name, draw, join=True):
    for f, l, r in [
        ("isol", False, False),
        ("fina", False, True),
        ("init", True, False),
        ("medi", True, True),
    ]:
        if l and not join:
            continue
        n = name if f == "isol" else name + "." + f
        a = draw(l, r)
        p, w, *rest = a
        place(n, p, l, r, w, c if n == name else None, *rest)
        if n != name:
            forms[f].append((name, n))


store(".notdef", "M14 0V-185H143V0Z M30 -16H127V-169H30Z", 157)
store("space", None, 73, 32)
cmap[160] = "space"
for cp in [0x200C, 0x200D, 0x200E, 0x200F, 0x61C, 0x200B, 0xFEFF, 0x2028, 0x2029]:
    store("ctrl%04X" % cp, None, 0, cp)
sign = json.loads((SOURCE_DIR / "sign.json").read_text())
ham = "M-19 -19 C-31 -29 -12 -50 3 -50 Q17 -51 21 -40 Q8 -42 -5 -32 Q-12 -26 1 -25 L30 -32 L21 -15 Q-5 -11 -33 1 Q-30 -11 -19 -19Z"
madda = "M-47 0 Q-39 -31 -12 -24 Q19 -14 45 -29 Q37 -3 12 -4 L-13 -9 Q-31 -12 -47 0Z"


def alef(l, r, c):
    a = (
        "M88 -50 Q47 -46 47 -82 L39 -209 L2 -171 L13 -55 Q16 0 88 0Z"
        if r
        else "M25 9 Q24 -64 9 -161 L47 -202 Q58 -112 58 -64 Q60 -18 25 9Z"
    )
    k = 34
    extra = {
        "أ": move(ham, k, -213),
        "إ": move(ham, k, 72),
        "آ": move(madda, k, -217),
        "ٱ": move(
            "M-36 0 Q-8 -42 13 -42 C42 -42 40 -3 4 -3Z M-8 -14 Q22 -12 17 -29 Q7 -33 -8 -14Z",
            k,
            -214,
        ),
    }.get(c)
    return union(a, extra), 88, k, k


for c, n in zip(
    "اأإآٱ", "alef alefHamzaAbove alefHamzaBelow alefMadda alefWasla".split()
):
    arab(c, n, lambda l, r: alef(l, r, c), False)
place("hamza", move(ham, 0, 0, 2.1), cp="ء")


def tooth(r):
    return (
        (
            "M0 -50 Q29 -49 31 -80 L63 -108 Q58 -47 102 -50 V0 Q64 3 48 -25 Q33 2 0 0Z",
            102,
        )
        if r
        else ("M0 -50 Q44 -46 38 -64 L28 -87 L56 -121 Q118 0 0 0Z", 80)
    )


def bowl(r):
    if not r:
        return move(sign[4], -355, -320, 0.996, 1), 0
    return (
        "M281 -50V0 Q239 3 225 -31 C181 5 11 28 5 -38 Q0 -78 42 -125 C21 -42 76 -35 189 -65 L198 -94 L231 -121 Q229 -47 281 -50Z",
        281,
    )


def nun(r):
    return (
        (
            "M192 -50 V0 Q158 2 143 -18 C106 104 -43 81 20 -57 Q32 -81 38 -76 C4 55 139 5 116 -42 L108 -65 L133 -101 Q145 -49 192 -50Z",
            192,
        )
        if r
        else (
            "M38 -83 C-5 58 144 0 116 -43 L103 -68 L131 -106 C235 63 -48 147 14 -39 Q22 -64 38 -83Z",
            0,
        )
    )


def ya(r):
    if r:
        return (
            "M229 -50 V0 Q177 6 137 -15 C108 -21 201 1 161 48 C109 111 -47 103 19 -48 Q32 -74 38 -68 C-3 65 100 50 136 21 Q71 8 103 -39 Q126 -76 172 -58 Q195 -49 229 -50Z",
            229,
        )
    return (
        "M40 -73 C-2 67 117 40 154 12 C14 3 157 -190 217 -119 L202 -73 Q166 -111 118 -45 C145 -40 206 -43 176 20 C132 111 -42 115 16 -34 Q23 -55 40 -73Z",
        0,
    )


def beh(l, r, c):
    p, w = tooth(r) if l else nun(r) if c == "ن" else ya(r) if c in "يىئی" else bowl(r)
    x = 46 if l else 69 if c == "ن" else 89 if c in "يىئی" else 141
    z = -143 if l else -130 if c == "ن" else -127 if c in "يىئی" else -161
    d = None
    if c in "تنث":
        d = dots({"ت": 2, "ث": 3, "ن": 1}[c], x, z)
    if c == "ئ":
        d = move(ham, x, z + 14)
    if c in "بيپ" or (l and c in "ىی"):
        d = dots(
            3 if c == "پ" else 1 if c == "ب" else 2,
            x,
            41 if l or c not in "يی" else 119,
        )
    if c == "ب" and not l:
        d = diamond(x, 39, 30)
    return union(p, d), w, x if l or c != "ئ" else 128, x


for c, n in zip(
    "بتثنيىئپی", "beh teh theh noon yeh alefMaksura yehHamza peh farsiYeh".split()
):
    arab(c, n, lambda l, r: beh(l, r, c))


def lam(l, r):
    if l:
        return (
            (
                "M0 -50 Q45 -48 37 -82 L23 -172 L60 -208 L77 -84 Q81 -48 115 -50V0 Q75 2 58 -24 Q47 1 0 0Z",
                115,
                47,
            )
            if r
            else ("M0 -50 Q42 -48 36 -74 L22 -170 L59 -208 L75 -84 Q85 3 0 0Z", 75, 46)
        )
    a = "M45 -86 C-6 71 145 12 132 -43 L115 -172 L153 -210 L166 -76 "
    return (
        a
        + ("Q172 -47 213 -50 V0 Q182 2 163 -19 " if r else "")
        + "C144 90 -51 115 23 -52 Q31 -71 45 -86Z",
        213,
        (133, -227),
        86,
    )


arab("ل", "lam", lam)


def jeem(l, r, c):
    if l:
        a = "M0 -50 Q31 -47 101 -68 C72 -92 43 -90 24 -77 C26 -110 65 -158 110 -119 Q146 -88 174 -93 L145 -51 "
        a += "Q167 -49 191 -50 V0 Q135 3 125 -39 " if r else ""
        a += "C84 -27 47 3 0 0Z"
        w = 191
        x = 80
        y = 31
    else:
        a = "M30 -84 C47 -136 86 -149 125 -118 Q161 -90 196 -94 L171 -52 "
        a += "Q202 -48 228 -50V0 Q162 4 153 -48 " if r else ""
        a += "C31 -41 -4 66 191 33 C129 117 -28 107 18 -8 Q35 -48 114 -71 Q77 -97 30 -84Z"
        w = 228
        x = 106
        y = -7
    return (
        union(
            a,
            dots(1 if c != "چ" else 3, x, -176 if c == "خ" else y)
            if c != "ح"
            else None,
        ),
        w,
        (x, -215 if c == "خ" else -151),
        x,
    )


for c, n in zip("جحخچ", ["jeem", "hah", "khah", "tcheh"]):
    arab(c, n, lambda l, r: jeem(l, r, c))


def dal(l, r, c):
    d = "M8 -57 Q52 -26 108 -58 Q97 -83 49 -116 L76 -155 Q121 -119 134 -74 "
    d += "Q142 -48 185 -50V0 Q139 3 122 -34 " if r else ""
    return union(d + "Q96 20 3 -7Z", diamond(73, -195) if c == "ذ" else None), 185, 75


for c, n in zip("دذ", ["dal", "thal"]):
    arab(c, n, lambda l, r: dal(l, r, c), False)


def reh(l, r, c):
    p = "M0 42 Q73 39 99 -13 Q100 -25 68 -67 L96 -104 "
    p += "Q113 -47 156 -50V0 Q130 2 115 -17 " if r else "Q125 -64 115 -17 "
    return (
        union(
            p + "C104 64 39 106 0 42Z",
            dots(1 if c == "ز" else 3, 86, -144) if c != "ر" else None,
        ),
        156,
        85,
        66,
    )


for c, n in zip("رزژ", ["reh", "zain", "jeh"]):
    arab(c, n, lambda l, r: reh(l, r, c), False)
# In isolated and final forms the stem of the bowl IS the last tooth.
# Both families share its descending curve, not the extra stem of final noon.
bowl_entry = "M-68 -80 C-119 55 41 13 18 -53 L12 -75 "
bowl_exit = "C30 87 -146 109 -86 -49 Q-76 -74 -68 -80Z"


def seen(l, r, c):
    p = "M0 -50 Q23 -48 27 -84 L55 -103 " if l else bowl_entry + "L55 -103 "
    p += "Q44 -43 85 -57 L92 -88 L119 -106 Q105 -49 147 -57 L157 -106 L186 -130 "
    p += "Q168 -47 224 -50V0 Q185 0 173 -22 " if r else "Q182 -52 173 -22 "
    p += "Q150 17 103 -15 Q77 12 41 -17 "
    p += "Q29 1 0 0Z" if l else bowl_exit
    a = union(p, dots(3, 105, -149) if c == "ش" else None)
    return (a, 224, 109) if l else (a, 224, 105, -25)


for c, n in zip("سش", ["seen", "sheen"]):
    arab(c, n, lambda l, r: seen(l, r, c))


def sad(l, r, c):
    t = c in "طظ"
    bowl = not l and not t
    if bowl:
        p = bowl_entry + "L55 -107 L52 -54 "
    elif t:
        p = "M0 -50 Q35 -47 43 -50 Q53 -84 33 -169 L68 -205 Q86 -111 67 -77 "
    else:
        p = "M0 -50 Q31 -49 41 -84 L64 -98 L59 -63 "
    p += "C177 -206 231 -75 180 -34 "
    p += "Q122 10 41 -17 " + bowl_exit if bowl else "Q122 10 43 -9 Q28 1 0 0Z"
    p += " M68 -47 Q114 -45 161 -72 Q143 -106 68 -47Z"
    if r:
        p = union(p, "M167 -60 Q195 -47 226 -50V0 Q171 1 147 -30Z")
    a = union(p, diamond(149, -165) if c in "ضظ" else None)
    if bowl:
        return a, 226, 132, -25
    if not l:
        a = union(a, "M1 -50 L1 0 Q-40 1 -44 -59 Q-25 -48 1 -50Z")
    return a, 226, 123, 110


for c, n in zip("صضطظ", ["sad", "dad", "tah", "zah"]):
    arab(c, n, lambda l, r: sad(l, r, c))


def ain(l, r, c):
    if r:
        p = (
            "M0 -50 Q30 -48 49 -58 Q19 -82 14 -112 C122 -180 184 -121 107 -57 Q128 -49 166 -50V0 Q107 4 74 -28 Q44 1 0 0Z M54 -102 L81 -76 L106 -100 Q84 -113 54 -102Z"
            if l
            else "M166 -50V0 Q109 1 78 -27 C-6 28 78 54 159 36 C82 134 -84 65 51 -57 Q20 -84 14 -112 C122 -180 184 -121 107 -57 Q128 -49 166 -50Z M54 -102 L81 -76 L106 -100 Q84 -113 54 -102Z"
        )
    else:
        p = (
            "M0 -50 L38 -53 C-12 -100 83 -198 130 -120 Q90 -133 55 -95 Q71 -64 156 -85 L135 -38 Q63 -18 30 0H0Z"
            if l
            else "M64 -53 C0 -78 94 -191 149 -119 Q116 -133 77 -95 Q97 -68 170 -83 L150 -39 C8 -13 32 65 195 30 C125 123 -91 80 64 -53Z"
        )
    return union(p, diamond(80, -181) if c == "غ" else None), 166, 80


for c, n in zip("عغ", ["ain", "ghain"]):
    arab(c, n, lambda l, r: ain(l, r, c))


def fa(l, r, c):
    if r:
        p = "M0 -50 Q17 -48 42 -56 C-2 -81 37 -153 77 -152 C127 -151 155 -108 110 -57 Q133 -49 156 -50V0 Q114 5 77 -26 Q39 2 0 0Z M54 -98 Q63 -84 80 -76 Q96 -83 100 -102 Q68 -119 54 -98Z"
    else:
        # Keep the old cut-in on the dotted letters and the wider opening
        # on the new dotless forms.
        head = "91 -63 C-10 -68" if c in "ٯڡ" else "95 -63 C-16 -31"
        p = f"M0 -50 Q56 -45 {head} 54 -178 99 -149 Q135 -125 119 -60 Q105 7 0 0Z M65 -100 Q85 -89 101 -97 Q91 -129 65 -100Z"
    d = dots(1 if c == "ف" else 2 if c == "ق" else 3, 76, -191)
    if c in "ٯڡ":
        d = None
    if l:
        return union(p, d), 156, 76
    if c in "قٯ":
        a = "M35 -75 C-3 48 155 14 149 -52 C42 -14 108 -174 150 -138 Q181 -109 175 -55 "
        a += "Q200 -49 220 -50 V0 Q188 1 171 -17 " if r else ""
        a += "C133 92 -37 106 12 -38 Q24 -68 35 -75Z M120 -91 Q137 -83 153 -89 Q140 -120 120 -91Z"
        return union(a, move(d, 61, 5) if d else None), 220, 136, 91
    # Draw the entire bowl in one contour. Both curves approach the low
    # point with the same tangent, avoiding a seam under the head.
    if r:
        a = (
            "M44 -122 C17 -37 149 -38 232 -56 "
            "C188 -81 227 -153 267 -152 C317 -151 345 -108 300 -57 "
            "Q323 -49 346 -50V0 Q304 5 267 -26 "
            "C225 3 170 7.827 110.9375 8.359375 "
        )
        counter = "M244 -98 Q253 -84 270 -76 Q286 -83 290 -102 Q258 -119 244 -98Z"
    else:
        head_y = -78 if c == "ڡ" else -51
        a = (
            "M44 -122 C17 -37 184 -29 285 -63 "
            f"C184 {head_y} 244 -178 289 -149 Q325 -125 309 -60 "
            "C293 5 213 7.439 110.9375 8.359375 "
        )
        counter = "M255 -100 Q275 -89 291 -97 Q281 -129 255 -100Z"
    a += "C32.9375 9.0625 -26.5 -18.5 44 -122Z"
    return union(a + counter, move(d, 190) if d else None), 346, 266, 119


for c, n in zip("فقڤ", ["feh", "qaf", "veh"]):
    arab(c, n, lambda l, r: fa(l, r, c))


def kaf(l, r, c):
    if l or c != "ك":
        a = "M0 -50 Q46 -45 105 -62 Q90 -102 32 -123 L42 -168 L165 -228 L149 -183 L73 -149 Q120 -118 133 -70 "
        a += "Q147 -47 192 -50V0 Q145 3 126 -37 " if r else ""
        a += "Q95 6 0 0Z"
        p = union(
            a, poly(47, -186, 56, -211, 170, -265, 164, -243) if c == "گ" else None
        )
        if not l:
            return (
                union("M106 -50V0 C0 8 -22 -46 33 -121 Q14 -44 106 -50Z", move(p, 105)),
                297,
                203,
            )
        return p, 192, 98
    a = "M38 -120 Q13 -24 209 -68 L189 -167 L227 -209 L240 -79 "
    a += "Q247 -45 288 -50V0 Q241 2 222 -37 " if r else ""
    a += "C184 12 -80 50 38 -120Z"
    return (
        union(
            a,
            "M71 -89 L78 -108 L115 -120 Q75 -134 142 -178 L137 -155 L109 -137 Q147 -126 114 -106Z",
        ),
        288,
        (114, -198),
        135,
    )


for c, n in zip("كکگ", ["kaf", "keheh", "gaf"]):
    arab(c, n, lambda l, r: kaf(l, r, c))


def meem(l, r):
    a = (
        "M0 -50 Q20 -48 40 -95 C89 -185 155 -64 125 -13 Q107 19 39 -28 Q18 1 0 0Z M59 -69 Q74 -61 103 -55 Q86 -106 59 -69Z"
        if l
        else "M19 103 Q-8 47 7 -20 Q11 -45 40 -95 C89 -185 155 -64 125 -13 Q107 19 39 -28 Q24 -12 47 71Z M59 -69 Q74 -61 103 -55 Q86 -106 59 -69Z"
    )
    if r:
        a = union(a, "M112 -81 Q128 -49 171 -50 V0 Q140 1 108 -23Z")
    return a, 171, 76, 69


arab("م", "meem", meem)


def heh(l, r, c):
    if not l:
        a = (
            "M116 -144 L144 -169 L149 -75 Q150 -49 194 -50V0 Q120 5 117 -45 Q80 7 23 -17 C-19 -37 32 -98 116 -139Z M116 -104 Q88 -92 58 -64 Q78 -55 118 -71Z"
            if r
            else "M63 -157 L115 -121 Q175 -70 121 -18 C55 38 -40 -25 52 -120Z M69 -106 Q22 -38 107 -63 Q95 -88 69 -106Z"
        )
        return union(a, dots(2, 89, -194) if c == "ة" else None), 194, 91, 84
    if r:
        return (
            "M0 -50 Q24 -46 58 -113 C97 -187 171 -120 112 -48 Q139 -49 174 -50V0 L114 -1 Q105 57 64 59 Q35 54 42 -13 Q24 0 0 0Z M63 -51 Q126 -84 95 -105 Q80 -99 63 -51Z M62 -5 Q59 40 90 -5Z",
            174,
            90,
        )
    return (
        "M0 -50 L44 -51 Q23 -86 75 -124 L57 -136 L78 -169 C225 -72 169 31 83 -21 Q53 1 0 0Z M57 -92 Q49 -72 79 -64 Q106 -94 81 -101 Q66 -102 57 -92Z M109 -106 Q117 -83 103 -56 Q169 -34 109 -106Z",
        156,
        83,
    )


for c, n in zip("هة", ["heh", "tehMarbuta"]):
    arab(c, n, lambda l, r: heh(l, r, c), c == "ه")


def waw(l, r, c):
    p = "M-3 42 Q80 30 108 -25 C-7 11 50 -148 107 -125 Q143 -102 136 -51 "
    p += "Q149 -48 174 -50 V0 Q150 1 132 -6 " if r else ""
    p += "C113 66 40 100 -3 42Z M70 -72 Q85 -62 111 -70 Q91 -107 70 -72Z"
    return union(p, move(ham, 90, -143) if c == "ؤ" else None), 174, 91, 69


for c, n in zip("وؤ", ["waw", "wawHamza"]):
    arab(c, n, lambda l, r: waw(l, r, c), False)
place("tatweel", bar(0, 85), True, True, 85, cp="ـ")
for suffix, al in zip(
    ["", "Above", "Below", "Madda"],
    ["alef", "alefHamzaAbove", "alefHamzaBelow", "alefMadda"],
):
    for r in [False, True]:
        n = "lamAlef" + suffix + (".fina" if r else "")
        a = "M12 -159 L39 -195 Q88 -158 110 -100 Q124 -139 108 -184 L144 -221 Q169 -131 121 -65 "
        a += "Q150 -48 195 -50 V0 Q130 1 102 -36 " if r else ""
        a += "C69 9 3 15 0 -17 Q40 -23 86 -67 Q57 -130 12 -159Z"
        p = union(
            a,
            {
                "Above": move(ham, 35, -208),
                "Below": move(ham, 45, 65),
                "Madda": move(madda, 39, -219),
            }.get(suffix),
        )
        place(n, p, False, r, 195)
        dx = 11 - p.bounds[0]
        liga[("lam.medi" if r else "lam.init", al + ".fina")] = n
        anchors[n] = [
            ((134 + dx, -239), (129 + dx, 18)),
            ((35 + dx, p.bounds[1] - 17), (37 + dx, p.bounds[3] + 16)),
        ]


# Regional Arabic forms. Preserve the join type of the Unicode character,
# including the dual-joining dotless noon and right-joining yeh barree.
small_tah = "M-34 0 L-30 -12 H-22 L-27 -47 L-16 -57 L-12 -24 Q16 -50 30 -28 Q44 1 -34 0Z M-9 -13 Q21 -13 18 -23 Q13 -30 -9 -13Z"


def retroflex(base, x, y):
    path, width, *_ = base
    return union(path, move(small_tah, x, y)), width, x


def tteh(l, r):
    return retroflex(tooth(r), 47, -138) if l else retroflex(bowl(r), 133, -156)


def keheh_three(l, r):
    path, width, x = kaf(l, r, "ک")
    return union(path, dots(3, x - 11, -225)), width, x


def doachashmee(l, r):
    if l:
        return heh(l, r, "ه")
    # Two open counters even at the end of a word.
    loop = "M76 -162 C221 -85 163 35 84 -19 C-10 29 -20 -58 60 -112 L48 -131Z M48 -77 Q21 -47 69 -56 Q86 -92 48 -77Z M100 -96 Q108 -78 101 -55 Q152 -45 100 -96Z"
    return (
        union(loop, "M134 -71 Q160 -50 201 -50 V0 Q128 0 122 -34Z" if r else None),
        201,
        86,
    )


def goal(l, r):
    if not l:
        return heh(l, r, "ه")
    stroke = "M0 -50 Q58 -42 85 -98 L117 -129 Q104 -4 0 0Z"
    return (
        union(stroke, "M79 -79 Q113 -46 166 -50V0 Q98 1 76 -42Z" if r else None),
        166,
        86,
    )


def barree(l, r):
    tip = "Q229 -50 268 -50V0 Q223 0 208 -35 " if r else "L218 -47 "
    return (
        (
            "M0 38 C7 -17 101 -162 192 -92 "
            + tip
            + "Q149 -100 65 11 L225 5 L201 49 Q-9 73 0 38Z"
        ),
        268,
        138,
    )


arab("ٮ", "dotlessBeh", lambda l, r: tooth(r) if l else bowl(r))
arab("ٯ", "dotlessQaf", lambda l, r: fa(l, r, "ٯ"))
arab("ٹ", "tteh", tteh)
arab("ڈ", "ddal", lambda l, r: retroflex(dal(l, r, "د"), 79, -174), False)
arab("ڑ", "rreh", lambda l, r: retroflex(reh(l, r, "ر"), 87, -124), False)
arab("ڡ", "dotlessFeh", lambda l, r: fa(l, r, "ڡ"))
arab("ں", "noonGhunna", lambda l, r: tooth(r) if l else nun(r))
arab("ھ", "hehDoachashmee", doachashmee)
arab("ہ", "hehGoal", goal)
arab("ے", "yehBarree", barree, False)
arab("ݣ", "kehehThreeDots", keheh_three)


# Tashkeel with independent top and bottom attachment zones
def mark(cp, name, p, below=False):
    p = P(p)
    x, y, X, Y = p.bounds
    q = move(p, -(x + X) * 0.5, -(y if below else Y))
    store(name, q, 0, cp)
    marks[name] = ("low" if below else "high", Y - y)


fath = poly(-28, -12, 30, -32, 23, -13, -34, 6)
damm = "M-30 0 Q-9 -7 -3 -18 C-50 -10 -4 -83 12 -47 Q24 -9 -30 0Z M-9 -34 Q-4 -30 4 -32 Q2 -45 -9 -34Z"
shadda = "M-27 -23 Q-24 -9 -10 -17 L-6 -35 L4 -40 Q1 -13 16 -22 L19 -45 L30 -50 Q38 -6 17 -5 Q6 -4 0 -10 Q-32 16 -36 -14Z"
sukun = "M-22 -21 C-15 -59 34 -49 20 -12 Q14 0 -5 0 Q-26 0 -22 -21Z M-11 -19 Q12 -11 10 -24 Q3 -37 -11 -19Z"
mark("ً", "fathatan", union(fath, move(fath, 0, -24)))
mark("ٌ", "dammatan", union(damm, move(damm, -31, 0, 0.95)))
mark("ٍ", "kasratan", union(fath, move(fath, 0, -24)), True)
mark("َ", "fatha", fath)
mark("ُ", "damma", damm)
mark("ِ", "kasra", fath, True)
mark("ّ", "shadda", shadda)
mark("ْ", "sukun", sukun)
mark("ٓ", "maddah", move(madda, 0, 0, 0.85))
mark("ٔ", "hamzaAbove", move(ham, 0, 0, 0.9))
mark("ٕ", "hamzaBelow", move(ham, 0, 0, 0.9), True)
mark("ٰ", "superscriptAlef", poly(-8, -41, 7, -57, 12, -14, 0, 0))
mark(0x656, "subscriptAlef", poly(-8, -41, 7, -57, 12, -14, 0, 0), True)
mark(0x657, "invertedDamma", move(damm, 0, 0, -1))
mark(
    0x658,
    "noonAbove",
    "M-29 -16 Q-32 -36 -19 -34 C-26 1 19 -14 15 -36 L25 -46 Q32 -8 4 0 Q-25 4 -29 -16Z",
)
mark(0x659, "zwarakay", move(fath, 0, 0, 0.83))
mark(0x65A, "smallV", poly(-25, -29, -12, -39, 0, -17, 18, -39, 29, -35, 0, 0))
mark(0x65B, "invertedV", poly(-25, -10, 0, -40, 27, -4, 18, 0, 0, -21, -15, 0))
mark(0x65C, "dotBelow", diamond(0, 0, 12), True)
mark(0x65D, "dammaReversed", move(damm, 0, 0, -1, 1))
mark(0x65E, "twoDotsBelow", move(dots(2, 0, 0), 0, 0, 0.65), True)
mark(0x65F, "wavyHamza", move(ham, 0, 0, 0.8), True)
mark(0x0615, "smallHighTah", small_tah)
mark(0x06DB, "threeDotsAbove", move(dots(3, 0, -30), 0, 0, 0.72))
circle = union(
    *[
        diamond(
            54 * math.cos(i * math.pi / 6), -59 + 54 * math.sin(i * math.pi / 6), 10
        )
        for i in range(12)
    ]
)
place("dottedCircle", circle, cp=0x25CC)
# Wordmark alternate. Default Arabic is letter by letter so vowel marks stay editable.
place("planLogo", move(union(*sign), -340, -340), cp=0xE000, pad=17)
place("planWord", move(union(*sign[:4]), -653, -340), cp=0xE001, pad=10)


# Figures and punctuation
# Painterly figures. The two sets share weight, angled cuts and open counters.
def symbol(c, p, n=None, pad=12):
    name = n or "uni%04X" % ord(c)
    place(name, P(p), cp=c, pad=pad)


def ring(x, y, r, h, t):
    def oval(r, h):
        a = r * 0.55228
        b = h * 0.55228
        return f"M{x - r} {y} C{x - r} {y - h * 0.55} {x - a} {y - h} {x} {y - h} C{x + a} {y - h} {x + r} {y - b} {x + r} {y} C{x + r} {y + b} {x + a} {y + h} {x} {y + h} C{x - a} {y + h} {x - r} {y + b} {x - r} {y}Z"

    return oval(r, h) + oval(r - t, h - t)


one = "M7 -172 L43 -209 Q58 -116 57 -52 Q54 -18 23 6 Q21 -87 7 -172Z"
two = "M30 4 Q20 -119 3 -166 L36 -205 Q46 -148 80 -156 Q110 -163 111 -203 Q137 -186 114 -138 Q94 -100 59 -109 Q83 -26 30 4Z"
three = "M26 3 Q23 -91 1 -167 L29 -201 Q58 -123 67 -165 L71 -185 L93 -205 Q93 -137 124 -165 L131 -192 L155 -210 C181 -159 132 -79 89 -123 Q74 -106 51 -109 Q71 -35 26 3Z"
four = "M102 -210 L128 -178 L60 -131 L125 -112 L107 -76 L52 -58 Q64 -36 142 -55 L125 -8 Q-19 20 25 -68 L55 -89 Q-38 -103 102 -210Z"
five = "M71 -166 C125 -147 169 -17 64 0 C-44 10 3 -134 71 -166Z M66 -112 Q-3 -18 101 -56 Q108 -89 66 -112Z"
six = "M18 -199 L108 -198 Q116 -119 152 -26 L118 6 Q83 -78 73 -151 L0 -150Z"
seven = "M0 -164 L32 -203 L95 -66 Q122 -175 182 -211 Q153 -85 103 -4 L73 3Z"
eight = (
    "M0 -33 L75 -196 L104 -207 Q140 -100 181 -35 L147 2 Q114 -54 83 -143 Q47 -37 18 4Z"
)
nine = "M110 6 L85 -93 Q1 -71 6 -127 C10 -193 96 -251 111 -168 L143 -34Z M76 -136 Q71 -180 49 -160 Q27 -133 76 -136Z"
for i, a in enumerate(
    [diamond(0, -79, 31), one, two, three, four, five, six, seven, eight, nine]
):
    symbol(chr(0x660 + i), a, pad=15)
# Extended Arabic-Indic 4, 5 and 6 have their own silhouettes.
persian_four = "M4 -165 L31 -203 Q45 -138 79 -142 Q63 -202 135 -210 L126 -174 Q94 -174 105 -146 L157 -155 L139 -114 Q93 -93 56 -112 Q74 -30 33 4 Q32 -106 4 -165Z"
persian_five = "M73 -191 C110 -173 207 -4 128 0 Q91 2 74 -28 Q41 9 12 -6 C-31 -28 25 -151 73 -191Z M72 -131 Q-13 -3 73 -82 Q157 -16 72 -131Z"
persian_six = "M118 -158 Q36 -196 39 -126 Q57 -97 139 -146 Q109 -51 18 8 L6 -31 L72 -91 C-39 -46 -2 -230 92 -201Z"
for i, figure in enumerate(
    [
        diamond(0, -79, 31),
        one,
        two,
        three,
        persian_four,
        persian_five,
        persian_six,
        seven,
        eight,
        nine,
    ]
):
    symbol(chr(0x6F0 + i), figure, pad=15)

western = [
    ring(83, -100, 76, 106, 40),
    "M3 -158 L69 -201 L92 -200 L85 -49 L121 -48 L107 -4 L0 -4 L14 -44 L46 -46 L50 -140 L4 -113Z",
    "M7 -148 C47 -240 177 -219 143 -132 Q132 -104 53 -49 L153 -54 L133 -4 H7 L14 -50 C53 -84 123 -130 99 -149 Q74 -173 7 -120Z",
    "M7 -156 L25 -198 L153 -198 L138 -156 L93 -124 C236 -85 92 66 0 -20 L10 -69 Q93 -23 108 -69 Q105 -92 40 -92 L48 -125 L89 -156Z",
    "M101 -201 L146 -201 L133 -86 L161 -87 L152 -48 L130 -48 L126 -3 L83 -3 L87 -48 L0 -48 L8 -91Z M50 -86 L91 -86 L98 -148Z",
    "M22 -199 L155 -199 L138 -154 H54 L51 -128 C206 -148 157 57 0 -15 L10 -65 C110 -17 161 -117 7 -79Z",
    "M138 -202 L120 -159 Q62 -150 54 -113 C157 -161 187 -3 77 1 C-34 5 -9 -187 138 -202Z M47 -71 C46 -20 127 -34 102 -74 Q82 -95 47 -71Z",
    "M9 -198 H160 L148 -159 Q91 -91 66 -4 L16 -4 Q49 -94 97 -154 L0 -151Z",
    "M41 -101 C-58 -188 156 -255 149 -154 Q144 -125 112 -107 C222 -26 47 40 8 -25 Q-13 -66 41 -101Z M76 -124 Q119 -148 91 -164 C67 -175 23 -150 76 -124Z M75 -80 Q26 -58 56 -39 C93 -22 139 -52 75 -80Z",
    "M14 -1 L33 -43 Q94 -53 98 -88 C-11 -38 -34 -196 70 -204 C189 -216 160 -11 14 -1Z M106 -132 C95 -188 24 -164 49 -128 Q64 -109 106 -132Z",
]
for i, p in enumerate(western):
    symbol(str(i), p)
comma = "M0 -29 L25 -54 Q78 -12 1 35 Q17 13 17 -9Z"
arc = move(comma, 40, -33, -1)
question = "M41 -70 C13 -112 96 -125 89 -150 Q72 -186 2 -132 L8 -179 C115 -264 188 -151 101 -104 L77 -82 L74 -61Z"
quest = union(question, diamond(56, -22, 22))
bracket = "M43 40 Q-40 -65 53 -230 L77 -219 Q12 -64 68 17Z"
slash = poly(9, 28, 87, -210, 118, -210, 40, 28)
percent = union(slash, ring(28, -147, 32, 42, 21), ring(110, -44, 32, 42, 21))
period = diamond(0, -20, 22)
dash = poly(1, -97, 111, -97, 96, -63, -11, -63)
for c, p in {
    ".": period,
    "۔": poly(0, -15, 81, -23, 73, 3, -7, 8),
    "،": arc,
    ",": comma,
    ":": union(period, move(period, 0, -86)),
    "؛": union(arc, diamond(15, -125, 21)),
    ";": union(comma, diamond(23, -119, 21)),
    "؟": move(quest, 130, 0, -1, 1),
    "?": quest,
    "!": union(poly(4, -173, 48, -213, 36, -83, 14, -62), period),
    "-": dash,
    "–": move(dash, 0, 0, 1.45, 1),
    "—": move(dash, 0, 0, 2.1, 1),
    "_": poly(0, 4, 132, 4, 132, 27, 0, 27),
    "(": bracket,
    ")": move(bracket, 77, 0, -1, 1),
    "[": "M0 -212 H80 L70 -179 H35V5 H80 L70 36 H0Z",
    "]": "M80 -212 H10 L0 -179 H45V5 H10 L0 36 H80Z",
    "«": "M0 -85 L43 -142 L61 -125 L37 -88 L59 -55 L45 -31Z M56 -85 L99 -142 L117 -125 L93 -88 L115 -55 L101 -31Z",
    "»": "M0 -125 L17 -142 L60 -85 L15 -31 L1 -55 L23 -88Z M56 -125 L73 -142 L116 -85 L71 -31 L57 -55 L79 -88Z",
    "…": union(period, move(period, 64), move(period, 128)),
    "·": diamond(0, -83, 16),
    "•": diamond(0, -83, 28),
    "/": slash,
    "\\": move(slash, 122, 0, -1, 1),
    "+": union(dash, poly(35, -145, 70, -146, 63, -17, 30, -17)),
    "=": union(move(dash, 0, -32), move(dash, 0, 32)),
    "×": union(
        poly(0, -120, 23, -145, 124, -40, 100, -18),
        poly(1, -41, 104, -145, 128, -118, 23, -17),
    ),
    "₹": union(
        "M7 -200 H149 L135 -172 H94 Q117 -149 100 -116 Q92 -94 49 -83 L134 -7 L80 -2 L5 -79 L9 -110 Q90 -109 57 -172 H-5Z",
        poly(1, -151, 145, -151, 132, -128, -9, -128),
    ),
    "%": percent,
    "؉": union(
        slash, diamond(28, -147, 23), diamond(110, -44, 23), diamond(162, -44, 23)
    ),
    "؍": move(slash, 0, 0, 0.9, 0.8),
    "٭": poly(
        68,
        -186,
        86,
        -130,
        145,
        -130,
        98,
        -95,
        116,
        -40,
        68,
        -74,
        20,
        -40,
        38,
        -95,
        -9,
        -130,
        50,
        -130,
    ),
    "﴾": union(bracket, diamond(28, -90, 36), diamond(74, -90, 17)),
    "﴿": move(
        union(bracket, diamond(28, -90, 36), diamond(74, -90, 17)), 100, 0, -1, 1
    ),
    "٪": union(slash, diamond(28, -147, 23), diamond(110, -44, 23)),
    "٫": comma,
    "٬": arc,
    '"': union(move(comma, 0, -165), move(comma, 49, -165)),
    "'": move(comma, 0, -165),
    "’": move(comma, 0, -165),
    "‘": move(arc, 0, -135),
    "<": poly(0, -76, 1, -107, 117, -174, 117, -131, 44, -92, 117, -49, 117, -8),
    ">": poly(117, -76, 116, -107, 0, -174, 0, -131, 73, -92, 0, -49, 0, -8),
    "°": ring(32, -168, 37, 37, 18),
    "#": union(
        *[poly(20 + x, -4, 50 + x, -181, 79 + x, -181, 49 + x, -4) for x in (0, 54)],
        *[poly(0, y, 144, y, 139, y + 26, -4, y + 26) for y in (-134, -74)],
    ),
    "*": poly(
        54,
        -189,
        81,
        -189,
        77,
        -143,
        117,
        -163,
        126,
        -135,
        85,
        -125,
        114,
        -92,
        87,
        -76,
        65,
        -112,
        44,
        -76,
        18,
        -92,
        47,
        -125,
        7,
        -135,
        16,
        -163,
        56,
        -143,
    ),
}.items():
    if c in "×<>":
        x, _, right, _ = P(p).bounds
        symbol(c, p, pad=(146 - (right - x)) / 2)
    else:
        symbol(c, p)
for c, a in [("“", '"'), ("”", '"'), ("−", "-"), ("‑", "-"), ("‐", "-"), (" ", " ")]:
    cmap[ord(c)] = cmap[ord(a)]

# Map legacy input from tools that pre-shape Arabic.
for cp in range(0xFE80, 0xFEFD):
    parts = ud.decomposition(chr(cp)).split()
    if not parts:
        continue
    tag = parts[0][1:5]
    glyph = cmap.get(int(parts[1], 16), "")
    if len(parts) == 3 and int(parts[1], 16) == 0x644:
        glyph = liga[
            "lam.medi" if tag == "fina" else "lam.init",
            cmap[int(parts[2], 16)] + ".fina",
        ]
    elif tag != "isol":
        glyph += "." + tag
    if glyph in G:
        cmap[cp] = glyph


def join_curve(path, width, left, right, extend=False):
    """Give both edges a horizontal tangent and tuck the overlap inside the next glyph."""
    if not (left or right):
        return path

    def edge(pt):
        x, y = pt
        return y in (-50, 0) and (
            (left and abs(x) < 0.001) or (right and abs(x - width) < 0.001)
        )

    result = sk.Path()
    pen = result.getPen()
    for op, points in path.segments:
        if op == "moveTo":
            first = prev = points[0]
            pen.moveTo(first)
            continue
        end = first if op == "closePath" else points[-1]
        a, b = edge(prev), edge(end)
        if (
            extend
            and left
            and a
            and b
            and abs(prev[0]) < 0.001
            and abs(end[0]) < 0.001
            and prev != end
        ):
            # One rounded extension per pair. Its shoulders narrow faster
            # than the adjacent bowl, so the visible edge stays untouched.
            sign = 1 if end[1] > prev[1] else -1
            pen.qCurveTo((-6, prev[1]), (-12, prev[1] + 6 * sign))
            pen.lineTo((-12, end[1] - 6 * sign))
            pen.qCurveTo((-6, end[1]), end)
        elif a != b and op in ("qCurveTo", "curveTo", "lineTo"):
            args = list(points)
            if len(args) == 1:
                p, q = (prev, end) if a else (end, prev)
                args.insert(0, ((p[0] + q[0]) / 2, p[1]))
                op = "qCurveTo"
            i, p = (0, prev) if a else (-2, end)
            args[i] = (args[i][0], p[1])
            getattr(pen, op)(*args)
        elif op != "closePath":
            getattr(pen, op)(*points)
        if op == "closePath":
            pen.closePath()
        prev = end
    return result


def join_sides(name):
    return (
        name.endswith((".init", ".medi")) or name == "tatweel",
        name.endswith((".medi", ".fina")) or name == "tatweel",
    )


# Smooth both cuts without changing any widths, dots, counters or mark anchors.
original_paths = dict(G)
for name, (path, width) in original_paths.items():
    G[name] = (join_curve(path, width, *join_sides(name)), width)


# OpenType features and font assembly
def write_master():
    master = Font()

    def anchor(xy):
        return "<anchor %d %d>" % (round(S * xy[0]), round(-S * xy[1]))

    features = ["languagesystem DFLT dflt;", "languagesystem arab dflt;"]
    for key, rows in forms.items():
        features.append(
            "feature "
            + key
            + " {\n"
            + "\n".join("sub " + a + " by " + b + ";" for a, b in rows)
            + "\n} "
            + key
            + ";"
        )
    features.append(
        "feature rlig { lookupflag IgnoreMarks;\n"
        + "\n".join("sub %s %s by %s;" % (a, b, n) for (a, b), n in liga.items())
        + "\n} rlig;"
    )
    features.append(
        'feature ss01 { featureNames { name "Original workshop sign"; }; sub alef lam.init khah.medi tah.medi tehMarbuta.fina space beh by planLogo; sub alef lam.init khah.medi tah.medi tehMarbuta.fina by planWord;} ss01;'
    )
    for n, (cl, height) in marks.items():
        features.append("markClass %s <anchor 0 0> @%s;" % (n, cl))
    from spacing import kern_data, kern_features

    rtl, ltr, extra = kern_data(original_paths, cmap, forms, liga, anchors)
    features.append(kern_features(rtl, ltr, extra, S))
    features.append("feature mark {")

    def both(pair):
        return anchor(pair[0]) + " mark @high " + anchor(pair[1]) + " mark @low"

    for n, coords in anchors.items():
        if n in liga.values():
            features.append(
                "pos ligature "
                + n
                + " "
                + " ligComponent ".join(both(x) for x in coords)
                + ";"
            )
        else:
            features.append("pos base " + n + " " + both(coords) + ";")
    features.append("} mark;")
    features.append("feature mkmk {")
    for n, (cl, height) in marks.items():
        features.append(
            "pos mark %s %s mark @%s;"
            % (n, anchor((0, (height + 8) * (1 if cl == "low" else -1))), cl)
        )
    features.append("} mkmk;")
    # GDEF positions are measured from the left, also for RTL ligatures.
    features.append("table GDEF {")
    for name in liga.values():
        features.append(f"LigatureCaretByPos {name} {round(G[name][1] * S / 2)};")
    features += [
        "LigatureCaretByPos planWord 635 1435 2225 2815;",
        "LigatureCaretByPos planLogo 1505 1560 2150 2950 3740 4330;",
        "} GDEF;",
    ]
    fea = "\n".join(features)

    master.features.text = fea + "\n"
    info = master.info
    info.familyName = "El Ostaa"
    info.styleName = "Regular"
    info.unitsPerEm = 1700
    info.versionMajor, info.versionMinor = map(int, VERSION.split("."))
    info.openTypeHeadCreated = "2026/12/26 00:00:00"
    info.copyright = COPYRIGHT
    info.openTypeNameDesigner = "Ahmed Farghal"
    info.openTypeNameDesignerURL = "https://asoli.dev"
    info.openTypeNameManufacturer = "The El Ostaa Project Authors"
    info.openTypeNameManufacturerURL = "https://github.com/AhmedSoliman/El-Ostaa"
    info.openTypeNameDescription = (
        "Egyptian Arabic display lettering inspired by painted workshop signs."
    )
    info.openTypeNameLicense = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    info.ascender, info.descender = 1700, -850
    info.openTypeHheaAscender, info.openTypeHheaDescender = (
        info.ascender,
        info.descender,
    )
    info.openTypeOS2TypoAscender, info.openTypeOS2TypoDescender = (
        info.ascender,
        info.descender,
    )
    info.openTypeHheaLineGap = info.openTypeOS2TypoLineGap = 0
    info.openTypeOS2WinAscent, info.openTypeOS2WinDescent = 2200, 1100
    info.openTypeOS2VendorID = "OSTA"
    info.openTypeOS2WeightClass = 400
    info.openTypeOS2Type = []
    info.openTypeOS2Selection = [7, 8]
    info.openTypeOS2CodePageRanges = [6]
    info.openTypeGaspRangeRecords = [
        dict(rangeMaxPPEM=65535, rangeGaspBehavior=[0, 1, 2, 3])
    ]

    def draw(glyph, path):
        pen = RoundingPen(glyph.getPen())
        if glyph.name in ("uni005C", "uniFD3F", "dammaReversed", "uni061F", "uni0029"):
            pen = ReverseContourPen(pen)
        path.draw(TransformPen(Cu2QuPen(pen, 0.55), (S, 0, 0, -S, 0, 0)))

    for name, (path, width) in original_paths.items():
        glyph = master.newGlyph(name)
        glyph.width = round(width * S)
        glyph.unicodes = sorted(cp for cp, n in cmap.items() if n == name)
        draw(glyph, join_curve(path, width, *join_sides(name), extend=True))
        if name in anchors:
            pairs = anchors[name] if name in liga.values() else [anchors[name]]
            for index, pair in enumerate(pairs, 1):
                for label, (x, y) in zip(("high", "low"), pair):
                    suffix = f"_{index}" if len(pairs) > 1 else ""
                    glyph.appendAnchor(
                        dict(name=label + suffix, x=round(x * S), y=round(-y * S))
                    )
        if name in marks:
            label, height = marks[name]
            glyph.appendAnchor(dict(name="_" + label, x=0, y=0))
            glyph.appendAnchor(
                dict(
                    name=label,
                    x=0,
                    y=round((height + 8) * S) * (1 if label == "high" else -1),
                )
            )
    master.glyphOrder = list(original_paths)
    gold = master.layers.newLayer("gold").newGlyph("planLogo")
    gold.width = master["planLogo"].width
    draw(gold, move(union(*sign[4:]), 17 - P(union(*sign)).bounds[0], -340))
    master.save(SOURCE_DIR / "ElOstaa-Regular.ufo", overwrite=True)


if __name__ == "__main__":
    write_master()
    from compile_fonts import build

    build()
