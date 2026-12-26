"""Guard coverage, names, embedding permission and the two families' shared design."""

from pathlib import Path
from fontTools.ttLib import TTFont
from check import shape
from webfonts import FAMILIES, ttf_path

# Arabic Core minus Latin Core, pinned to googlefonts/glyphsets 0ac0e515.
ARABIC = {
    int(value, 16)
    for value in """
0609 060C 060D 0615 061B 061F 0621 0622 0623 0624 0625 0626
0627 0628 0629 062A 062B 062C 062D 062E 062F 0630 0631 0632
0633 0634 0635 0636 0637 0638 0639 063A 0640 0641 0642 0643
0644 0645 0646 0647 0648 0649 064A 064B 064C 064D 064E 064F
0650 0651 0652 0653 0654 0655 0656 0658 0660 0661 0662 0663
0664 0665 0666 0667 0668 0669 066A 066B 066C 066D 066E 066F
0670 0671 0679 067E 0686 0688 0691 0698 06A1 06A9 06AF 06BA
06BE 06C1 06CC 06D2 06D4 06DB 06F0 06F1 06F2 06F3 06F4 06F5
06F6 06F7 06F8 06F9 0763 25CC FD3E FD3F
""".split()
}


def check():
    copyright_line = (
        (Path(__file__).resolve().parents[1] / "OFL.txt")
        .read_text(encoding="utf-8")
        .splitlines()[0]
    )
    reference = None
    for stem in FAMILIES:
        path = ttf_path(stem)
        with TTFont(path) as font:
            name = font["name"].getDebugName
            assert name(0) == copyright_line
            assert name(1) in ("El Ostaa", "El Ostaa Shadow")
            assert name(4) == name(1) + " Regular"
            assert name(6) == stem
            assert font["OS/2"].fsType == 0
            assert font["OS/2"].fsSelection & (1 << 7)
            assert "ltag" not in font and "gasp" in font
            assert font["GDEF"].table.LigCaretList.LigGlyphCount == 10
            cmap = font.getBestCmap()
            assert not ARABIC - cmap.keys(), sorted(ARABIC - cmap.keys())
            if reference is None:
                assert "COLR" not in font
                reference = cmap
            else:
                assert reference == cmap
                assert font["COLR"].version == 0
                cpal = font["CPAL"]
                assert cpal.paletteTypes == [2, 0, 1]
                assert [name(label) for label in cpal.paletteLabels] == [
                    "Workshop",
                    "Neutral",
                    "Paper",
                ]
                assert [
                    (c.red, c.green, c.blue, c.alpha) for c in cpal.palettes[0]
                ] == [(171, 50, 27, 255), (255, 237, 197, 255), (255, 180, 27, 255)]
            for c in "ٮٯٹڈڑڡںھہےݣ":
                name = cmap[ord(c)]
                dual = c not in "ڈڑے"
                expected = [
                    "",
                    ".fina",
                    ".init" if dual else "",
                    ".medi" if dual else ".fina",
                ]
                cases = [c, "ب" + c, c + "ب", "ب" + c + "ب"]
                for text, suffix, run in zip(cases, expected, shape(path, cases)):
                    assert name + suffix in [g["g"] for g in run], (text, run)
            print(
                path.name, len(cmap), "codepoints and regional joining forms verified"
            )


if __name__ == "__main__":
    check()
