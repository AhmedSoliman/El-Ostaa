"""Package the built fonts for desktop, web and full-project distribution."""

import argparse
import hashlib
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from fontTools.ttLib import TTFont
from webfonts import FAMILIES, FORMATS, ttf_path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DESKTOP = [ttf_path(family).relative_to(ROOT).as_posix() for family in FAMILIES]
WEB = [f"fonts/webfonts/{family}.{fmt}" for family in FAMILIES for fmt in FORMATS]


def version_from_fonts():
    versions = set()
    for name in DESKTOP + WEB:
        with TTFont(ROOT / name) as font:
            version = font["name"].getDebugName(5)
            if not version or not re.fullmatch(r"Version [0-9]+\.[0-9]{3}", version):
                raise ValueError(f"Unexpected version in {name}: {version!r}")
            versions.add(version.removeprefix("Version "))
    if len(versions) != 1:
        raise ValueError(f"Desktop and web font versions differ: {sorted(versions)}")
    return versions.pop()


def package(tag=None):
    version = version_from_fonts()
    if tag is not None and tag != f"v{version}":
        raise ValueError(
            f"Tag {tag!r} does not match the built font version v{version}"
        )
    if f"EL OSTAA / {version}" not in (ROOT / "index.html").read_text(encoding="utf-8"):
        raise ValueError("Update the version in index.html before packaging")

    # Keep the demo's relative paths intact. Exclude caches and local output.
    web = [
        "index.html",
        "fonts/webfonts/el-ostaa.css",
        *WEB,
        "export/panel.js",
        "export/weld.js",
        "export/font.js",
        "export/libraries.js",
        "export/LICENSES.txt",
    ]
    project = [
        "AUTHORS.txt",
        "CONTRIBUTORS.txt",
        "sources/build.sh",
        "documentation/QA.md",
        "README.md",
        "README.ar.md",
        "CONTRIBUTING.md",
        "requirements.txt",
        "sources/sign.json",
        "sources/test.txt",
        "sources/HarfBuzz-COPYING.txt",
        "documentation/DESIGN.md",
    ]
    for pattern in (
        "sources/*.py",
        "sources/*.ufo/**/*.glif",
        "sources/*.ufo/**/*.plist",
        "sources/*.ufo/*.fea",
        "documentation/*.png",
        "examples/*.svg",
    ):
        project.extend(
            path.relative_to(ROOT).as_posix()
            for path in sorted(ROOT.glob(pattern))
            if path.is_file() and not path.name.startswith(".")
        )

    base = f"El-Ostaa-{version}"
    DIST.mkdir(exist_ok=True)
    hashes = []
    for kind, files in {
        "desktop": DESKTOP,
        "web": web,
        "release": [*DESKTOP, *web, *project],
    }.items():
        archive = DIST / f"{base}-{kind}.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as output:
            for name in ["OFL.txt", *files]:
                output.writestr(f"{base}/{name}", (ROOT / name).read_bytes())
        with ZipFile(archive) as output:
            bad = output.testzip()
            if bad:
                raise ValueError(f"Corrupt ZIP member: {bad}")
        hashes.append(
            f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n"
        )
        print(archive.name)
    (DIST / "SHA256SUMS").write_text("".join(hashes), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Require a release tag matching the font version")
    package(parser.parse_args().tag)
