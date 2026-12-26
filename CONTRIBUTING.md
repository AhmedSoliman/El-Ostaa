# Contributing to El Ostaa

Arabic and English reports are welcome. The best starting point is a short phrase we can paste into the tester.

## Report a problem

Include the exact text with vowel marks, a screenshot, the font version, app, operating system and size. Mention whether Workshop colors was on and which sample you chose. For a broken join, include the whole word so we can see which forms the app chose.

## Build and test

Use Python 3.13 with Node.js 22 or newer and put HarfBuzz’s `hb-shape` on your PATH. On macOS, [Homebrew’s HarfBuzz package](https://formulae.brew.sh/formula/harfbuzz) provides the utilities via `brew install harfbuzz`. Check with `hb-shape --version`. The optional image proof uses `hb-view`. Run these commands from the project root in a POSIX shell.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
bash sources/build.sh
python sources/check_family.py
python sources/check.py
python sources/check_spacing.py
python sources/check_color.py
python sources/check_webfonts.py
python sources/check_browser_weld.py
```

The shell script compiles the checked-in [UFO](sources/ElOstaa-Regular.ufo) with ufo2ft. The UFO contains quadratic outlines, anchors, the original gold artwork and feature code. The [compiler](sources/compile_fonts.py) derives Shadow from the same outlines and clips the shadow at each joining edge. The browser export comparison uses Node.js 22 or newer. See [the profile results](documentation/QA.md) for the separate Fontspector check.

For drawing or spacing changes, edit the Python generator and run `python sources/build.py`. **This replaces the UFO.** Preserve any editor changes in the drawing code before regenerating. CI compares the regenerated master to the committed files and compares both builds byte for byte.

The build writes both TTFs to family subdirectories of `fonts/ttf/` and the complete WOFF2 and WOFF versions to `fonts/webfonts/`. To regenerate only the web files from the current TTFs, run `python sources/webfonts.py`. The web test decodes each file, checks the font tables and compares HarfBuzz shaping with kerning on, kerning off and the wordmark enabled. Keep [the stylesheet](fonts/webfonts/el-ostaa.css) beside the four web fonts. The checks use assertions, so leave Python optimization off. No installed copy of El Ostaa or other typeface is required.

- [build.py](sources/build.py) contains the drawings, joining forms, mark anchors, ligatures and UFO generation. The drawing grid has a downward y-axis. One drawing unit becomes five font units on a 1,700-unit em. Joining strokes span y = −50 to 0.
- [sign.json](sources/sign.json) contains the six original SVG paths in drawing order. The last two are the gold ب and its dot.
- [spacing.py](sources/spacing.py) derives pair adjustments from the outlines. Keep changes away from joined advances.
- [check.py](sources/check.py) tests shapes, marks and the earlier tooth and bowl fixes. [check_spacing.py](sources/check_spacing.py) compares both fonts and checks pair positions. [check_color.py](sources/check_color.py) inspects the compiled color layers on both sides of a join.

## Review a change

Open `index.html` and try **يا حلاوه يا ولاد**, **نَجَّار** and **الشعب يريد الكلام الكبير** at several sizes. Check both fonts. Choose **الخطة ب · اليافطة الأصلية** to see the wordmark, then edit it to check regular shaping. The spacing test compares kerning on and off. For a larger proof run the following command.

```sh
hb-view --font-size=90 --font-palette=0 --margin=24 --background=073749 --text-file=sources/test.txt fonts/ttf/elostaashadow/ElOstaaShadow-Regular.ttf -o proof.png
```

Include the smallest example that showed the problem and a before-and-after proof in your pull request. Add a regression check when practical. Please contribute only work you can share under the [project license](OFL.txt), and describe the origin of any new artwork.

## Export welded outlines

The font leaves adjacent glyphs separate so they can be typeset. Cutting those objects individually would put a toolpath across each connection. The [exporter](sources/weld.py) shapes one right-to-left Arabic line with HarfBuzz and applies Boolean Union to the positioned monochrome glyphs. It preserves curves, counters and detached components as closed subpaths of a compound SVG path. Set digits, mixed-direction text and multiple lines separately.

With the build environment above, run either command. Supply a fresh output filename and set the width of the ink in millimetres.

```sh
python sources/weld.py "الشعب يريد الكلام الكبير" my-proof.svg --width-mm 300
python sources/weld.py "الخطة ب" my-sign.svg --width-mm 240 --ss01
```

![Wireframe of the welded phrase showing the open counters and no cross cuts at joins](documentation/Outline.png)

The [proof](examples/Joins.svg), [original wordmark](examples/Plan-B.svg) and [punchline](examples/Punchline.svg) examples are each 300 mm wide for inspection. They contain geometry only. Check the import scale, counters, loose dots, minimum feature size and toolpath preview. Choose kerf compensation, bridges or mounting for the intended material and process. No cutter settings are included.

## Browser SVG export

Open `index.html` with the `fonts/` and `export/` directories beside it. The live cut preview updates when you edit the text or select the original wordmark. Changing the width rescales the SVG without welding the paths again. **Download welded SVG** downloads the same paths shown in the preview. A local worker shapes the monochrome TTF with HarfBuzz and combines the quadratic outlines with PathKit. It keeps the original wordmark when selected. No text leaves the page.

The web build embeds the TTF in `export/font.js` so local files need no fetch request. Keep this file in sync by running `python sources/webfonts.py` after changing a TTF. The tester loads the exporter on startup. Sites using only the typeface still need just the web fonts, CSS and font license.

Run `python sources/check_browser_weld.py` with Node.js 22+ on PATH. It compares the browser engine with Python for dimensions, closed contours and both SVG fill rules. Test offline too. Check that outlines appear on load, rapid edits replace the preview and invalid input clears the old download.

The bundled [third-party libraries](export/LICENSES.txt) are already included. Only to regenerate `export/libraries.js` and its license notices, run these commands from the root.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" --ignore-scripts --no-audit --no-fund harfbuzzjs@1.6.4 pathkit-wasm@1.0.0
python sources/bundle_weld.py "$deps/node_modules"
```

## Automated builds and releases

[El Ostaa fonts](https://github.com/AhmedSoliman/El-Ostaa/actions/workflows/fonts.yml) builds both desktop fonts and all four web fonts on every pull request, push to `main` and manual run. It checks Arabic shaping, spacing, color joins, welding and web font round trips. It also compares the browser exporter to the Python exporter. The build job has read-only repository access. Download **el-ostaa-packages** from the workflow run to inspect the result.

After a local build and the checks above, run `python sources/package_release.py`. The `dist/` folder contains three ZIPs and `SHA256SUMS`. Each ZIP includes the license.

| ZIP suffix | Contents |
| --- | --- |
| `desktop` | The two installable TTFs |
| `web` | The demo, offline exporter, stylesheet and WOFF2 and WOFF files |
| `release` | Both sets of fonts, the demo, source, documentation and examples |

### Prepare a draft release

1. Check that `VERSION` in `sources/build.py` and the version labels in `index.html` agree. Rebuild and review the six font files, then include any updates in the release commit.
2. After the reviewed commit is on GitHub, push a tag that matches the font version. For example, version `1.100` uses `v1.100`. To check the match locally, run `python sources/package_release.py --tag v1.100`.
3. A matching tag push runs the build and enables a separate job with permission to create a draft. That job verifies the checksums and attaches the tested packages. Review the draft, write the release notes and publish it when ready.

A pull request, a push to `main` or a manual run never creates a release. A mismatched tag fails packaging.
