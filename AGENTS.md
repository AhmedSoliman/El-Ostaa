# Working on El Ostaa

Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup and [the design notes](documentation/DESIGN.md) for the lettering decisions. Keep user-facing instructions in [English](README.md) and [Egyptian Arabic](README.ar.md) in sync.

## Editing the font

- Edit outlines and OpenType rules in `sources/build.py`, spacing in `sources/spacing.py`, and the original sign paths in `sources/sign.json`. Keep the original wordmark optional through `ss01`.
- Preserve the shared advances and mark anchors of Regular and Shadow. Adjust spacing across breaks in joining. Keep connected strokes aligned, with smooth tangents and enough overlap to weld cleanly.
- Regenerate the editable UFO with `python sources/build.py` after drawing changes. The standalone `bash sources/build.sh` compiles both families from the UFO. Keep the two TTFs and four WOFF/WOFF2 files in Git. Rebuild them from source when the font changes. For documentation-only edits, leave the binaries alone.

## Checking changes

Use Python 3.13 with the dependencies in `requirements.txt` and HarfBuzz’s `hb-shape` on PATH. After changing the font, run these commands from the repository root with the virtual environment active.

```sh
python sources/build.py
python sources/check_family.py
python sources/check.py
python sources/check_spacing.py
python sources/check_color.py
python sources/check_webfonts.py
python sources/check_browser_weld.py
python sources/check_fontspector.py
```

For a visual change, try **يا حلاوه يا ولاد** for kerning, **نَجَّار** for stacked marks and **الشعب يريد الكلام الكبير** for joins in `index.html`. Check both color settings at several sizes. Selecting the original **الخطة ب** sample should show the wordmark. Editing it should restore regular shaping.

The [QA notes](documentation/QA.md) describe the pinned Fontspector profile and outstanding Latin coverage. The browser export check uses Node.js 22+ with no npm dependencies. Keep the generated `export/font.js` in sync with the monochrome TTF via `sources/webfonts.py`.

For changes to joins, `export/weld.js` or `sources/weld.py`, follow the [welded SVG example](CONTRIBUTING.md#export-welded-outlines). Inspect the paths for interior cut lines and confirm that counters, detached dots and marks survive.
