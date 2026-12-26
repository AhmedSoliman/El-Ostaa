"""Round-trip the shipped web fonts and compare their tables and shaped text."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont

from webfonts import FAMILIES, FONT_DIR, FORMATS, WEB_DIR


def shape(path, features):
    samples = Path(__file__).with_name("test.txt").read_text(encoding="utf-8")
    samples += "\nولاد\nيا حلاوه يا ولاد\nالشعب يريد الكلام الكبير\nالخطة ب\n"
    return subprocess.check_output(
        ["hb-shape", "-O", "json", "--features=" + features, str(path), "--text-file=-"],
        input=samples.encode("utf-8"),
    )


def check():
    with TemporaryDirectory() as tmp:
        for family in FAMILIES:
            source = FONT_DIR / f"{family}.ttf"
            reference = {f: shape(source, f) for f in ("kern=0", "kern=1", "ss01=1")}
            assert reference["kern=0"] != reference["kern=1"]
            assert reference["ss01=1"] != reference["kern=1"]
            for flavor in FORMATS:
                path = WEB_DIR / f"{family}.{flavor}"
                decoded = Path(tmp) / source.name
                with TTFont(source) as original, TTFont(path, recalcTimestamp=False) as web:
                    assert web.flavor == flavor
                    assert set(original.keys()) == set(web.keys())
                    for tag in original.reader.keys():
                        # WOFF2 changes head's compression flag and checksum.
                        if tag != "head":
                            assert original.reader[tag] == web.reader[tag], (path, tag)
                    assert original["head"].unitsPerEm == web["head"].unitsPerEm
                    web.flavor = None
                    web.save(decoded)
                for features, expected in reference.items():
                    assert shape(decoded, features) == expected, (path, features)
                print(path.name, "tables and shaping match")


if __name__ == "__main__":
    check()
