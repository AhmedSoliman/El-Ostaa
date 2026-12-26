"""Package both El Ostaa TTFs for the web, without subsetting or changing layout."""
from pathlib import Path

from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
WEB_DIR = FONT_DIR / "web"
FAMILIES = ("ElOstaa-Regular", "ElOstaaColor-Regular")
FORMATS = ("woff2", "woff")


def export():
    WEB_DIR.mkdir(exist_ok=True)
    for stem in FAMILIES:
        source = FONT_DIR / f"{stem}.ttf"
        for flavor in FORMATS:
            target = WEB_DIR / f"{stem}.{flavor}"
            with TTFont(source, recalcTimestamp=False) as font:
                font.flavor = flavor
                font.save(target)
            print(target.name, target.stat().st_size, "bytes")


if __name__ == "__main__":
    export()
