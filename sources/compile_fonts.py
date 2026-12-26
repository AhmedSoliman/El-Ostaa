"""Build both editions from the checked-in UFO, without running the drawing generator."""

from pathlib import Path
from copy import deepcopy

import pathops as sk
from fontTools.ttLib import newTable
from fontTools.otlLib.builder import buildStatTable
from fontTools.colorLib.builder import buildCPAL
from ufo2ft import compileTTF
from ufo2ft.constants import COLOR_LAYERS_KEY, COLOR_PALETTES_KEY
from ufoLib2 import Font
from webfonts import export, ttf_path

MASTER = Path(__file__).with_name("ElOstaa-Regular.ufo")
# Shadow, face, and highlighted marks. The original Workshop colors are the default.
PALETTES = [
    ("AB321B", "FFEDC5", "FFB41B"),
    ("9E351E", "357C82", "AE6800"),
    ("CF7545", "073749", "982C13"),
]


def add_shadow(ufo):
    ufo.info.familyName += " Shadow"
    layers = {}
    for name in ufo.glyphOrder:
        glyph = ufo[name]
        if name == ".notdef" or not glyph.contours:
            continue
        face = ufo.newGlyph(name + ".front")
        face.width = glyph.width
        glyph.draw(face.getPen())
        if any(a.name.startswith("_") for a in glyph.anchors):
            layers[name] = [(face.name, 2)]
            continue
        shade = ufo.newGlyph(name + ".shade")
        shade.width = glyph.width
        path = sk.Path()
        glyph.draw(path.getPen())
        path = path.transform(1, 0, 0, 1, 50, -75)
        if name.endswith((".medi", ".fina")) or name == "tatweel":
            # Clip the shadow at the entry so it never repaints the preceding face.
            w = glyph.width
            clip = sk.Path()
            clip.moveTo(w - 30, 0)
            clip.lineTo(w + 70, 0)
            clip.lineTo(w + 70, 250)
            clip.lineTo(w - 30, 250)
            clip.close()
            path = sk.op(path, clip, sk.PathOp.DIFFERENCE, clockwise=True)
        path.draw(shade.getPen())
        layers[name] = [(shade.name, 0), (face.name, 1)]
        if name == "planLogo":
            gold = ufo.newGlyph(name + ".gold")
            gold.width = glyph.width
            ufo.layers["gold"][name].draw(gold.getPen())
            layers[name].append((gold.name, 2))
    ufo.lib[COLOR_LAYERS_KEY] = layers
    ufo.lib[COLOR_PALETTES_KEY] = [
        [tuple(c / 255 for c in bytes.fromhex(rgb + "FF")) for rgb in colors]
        for colors in PALETTES
    ]


def build():
    master = Font.open(MASTER, lazy=False)
    for shadow in (False, True):
        ufo = deepcopy(master) if shadow else master
        if shadow:
            add_shadow(ufo)
        font = compileTTF(
            ufo,
            useProductionNames=False,
            reverseDirection=False,
            convertCubics=False,
            featureWriters=[],
        )
        names = font["name"]
        family = ufo.info.familyName
        names.setName(family + " Regular", 4, 3, 1, 1033)
        names.setName("خط الأسطى" + (" ظل" if shadow else ""), 1, 3, 1, 0xC01)
        buildStatTable(
            font,
            [
                dict(
                    tag="wght",
                    name="Weight",
                    values=[dict(value=400, name="Regular", flags=2)],
                ),
                dict(
                    tag="ital",
                    name="Italic",
                    values=[dict(value=0, name="Roman", flags=2, linkedValue=1)],
                ),
            ],
        )
        font["meta"] = newTable("meta")
        font["meta"].data = {"dlng": "Arab", "slng": "Arab"}
        if shadow:
            font["CPAL"] = buildCPAL(
                ufo.lib[COLOR_PALETTES_KEY],
                paletteTypes=[2, 0, 1],
                paletteLabels=["Workshop", "Neutral", "Paper"],
                nameTable=names,
            )
        font.recalcTimestamp = False
        font["head"].modified = font["head"].created
        target = ttf_path(family.replace(" ", "") + "-Regular")
        target.parent.mkdir(parents=True, exist_ok=True)
        font.save(target)
        print(target.name, len(font.getBestCmap()), "codepoints")
    export()


if __name__ == "__main__":
    build()
