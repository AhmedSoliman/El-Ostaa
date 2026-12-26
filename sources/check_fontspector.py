"""Run the entire pinned Google Fonts profile. Report the two Latin gaps explicitly."""

from collections import Counter
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from webfonts import FAMILIES, ttf_path

# Remove these allowances when the companion Latin design ships.
PENDING_LATIN = {
    ("googlefonts/glyph_coverage", "missing-codepoints"),
    ("googlefonts/render_own_name", "render-own-name"),
}


def check(font, report):
    result = subprocess.run(
        [
            "fontspector",
            "-p",
            "googlefonts",
            "--skip-network",
            "--succinct",
            "--json",
            str(report),
            str(font),
        ]
    )
    if result.returncode not in (0, 1):
        result.check_returncode()
    data = json.loads(report.read_text())
    failures = Counter()
    for sections in data["results"].values():
        for checks in sections.values():
            for item in checks:
                for finding in item["subresults"]:
                    if finding["severity"] in ("FAIL", "FATAL", "ERROR"):
                        failures[(item["check_id"], finding.get("code"))] += 1
    summary = data["summary"]
    print(font.name, summary, flush=True)
    if (
        not summary.get("PASS")
        or set(failures) - PENDING_LATIN
        or summary.get("ERROR")
        or summary.get("FATAL")
        or summary.get("FAIL", 0) != sum(failures.values())
        or (result.returncode and not failures)
    ):
        raise SystemExit(f"Unexpected Fontspector result for {font.name}: {failures}")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        for family in FAMILIES:
            check(ttf_path(family), Path(folder) / (family + ".json"))
