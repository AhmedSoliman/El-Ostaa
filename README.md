# El Ostaa · خط الأسطى

**An Egyptian Arabic display typeface for signs, posters and workshop jokes.**<br>
<span dir="rtl">خط عربي لليافطات والعناوين، بدأ بهزار بين البرمجة والنجارة.</span>

## [▶ Try El Ostaa in your browser](https://el-ostaa.asoli.dev/)

[Download fonts](#download-fonts) · [Design story](documentation/DESIGN.md) · [Contribute](CONTRIBUTING.md) · [بالمصري](README.ar.md)

<p align="center">
  <a href="https://el-ostaa.asoli.dev/"><img src="documentation/Plan-B-Workshop.png" width="640" alt="الخطة ب — The workshop sign with a dial between a hand plane and a computer. Programmer today, carpenter tomorrow."></a>
</p>

The first commission was a sign for a software engineer’s woodworking shop. If AI ever took the day job, there was always **[الخطة ب](documentation/Plan-B.png)**.

> Programmer today, carpenter tomorrow.<br>
> <span dir="rtl">مبرمج حاليا، نجار مستقبلا</span>

The gold ب on that sign gave the alphabet its broad bowl. [Read how six paths became a typeface](documentation/DESIGN.md).

## Download fonts

| Font | Desktop | Web | Best for |
| --- | --- | --- | --- |
| El Ostaa Regular | [TTF](fonts/ttf/elostaa/ElOstaa-Regular.ttf?raw=true) | [WOFF2](fonts/webfonts/ElOstaa-Regular.woff2?raw=true) · [WOFF](fonts/webfonts/ElOstaa-Regular.woff?raw=true) | Single-color lettering, vinyl and cut outlines |
| El Ostaa Shadow Regular | [TTF](fonts/ttf/elostaashadow/ElOstaaShadow-Regular.ttf?raw=true) | [WOFF2](fonts/webfonts/ElOstaaShadow-Regular.woff2?raw=true) · [WOFF](fonts/webfonts/ElOstaaShadow-Regular.woff?raw=true) | Layered lettering with Workshop, Neutral and Paper palettes |

[Web stylesheet](fonts/webfonts/el-ostaa.css) · [Download the project ZIP](https://github.com/AhmedSoliman/El-Ostaa/archive/refs/heads/main.zip)

**Try offline** · Extract the ZIP and open [`index.html`](index.html) in a browser. Keep the `fonts/` and `export/` folders beside it. The online demo uses GitHub Pages.

Open either TTF in your system’s font installer. Set text right to left, use zero tracking and allow space above and below for stacked marks. El Ostaa Shadow replaces El Ostaa Color from 1.005. Choose the new family in existing documents or CSS. It uses COLR v0 with three palettes. Workshop is the default, with cream lettering, a red shadow and gold marks for dark backgrounds. Choose Paper for a light surface or Neutral for teal lettering. If your app shows a single color, check the result in the tester.

Choose **الخطة ب · اليافطة الأصلية** from the samples above the editor to see the original sign. Editing the sample returns to regular lettering. In a design app, type **الخطة ب** without vowel marks and enable stylistic set 01 (`ss01`). If your app lacks stylistic sets, the complete wordmark is also at U+E000 and the word الخطة at U+E001. These private characters require El Ostaa.

## Type specimen

![El Ostaa lettering in cream, red and gold, followed by the Arabic alphabet, vowel marks, numerals and the Plan B wordmark](documentation/Specimen.png)

## Use on a website

Copy [fonts/webfonts](fonts/webfonts) as a folder and keep [OFL.txt](OFL.txt) with the distributed fonts. The [stylesheet](fonts/webfonts/el-ostaa.css) tries WOFF2 first and WOFF second. Its URLs are relative to the CSS file. These files contain the complete font, including tashkeel and the optional wordmark.

```html
<link rel="stylesheet" href="fonts/webfonts/el-ostaa.css">
<style>
  .sign {
    font: 400 4rem/1.8 "El Ostaa", sans-serif;
    letter-spacing: normal;
  }
  .paint {
    font-family: "El Ostaa Shadow", "El Ostaa", sans-serif;
    font-palette: --workshop;
    color: #ffedc5;
    background: #073749;
  }
</style>
<div class="sign paint" lang="ar" dir="rtl">يا حلاوه يا ولاد</div>
```

For a light surface, use `font-palette: --paper` and a light background. For teal lettering, use `font-palette: --neutral`. Remove `paint` for one ink color. The cream text color keeps the wording legible on the dark background if the browser draws only the base outlines.

## Coverage and limits

- Arabic contextual forms and lam–alef ligatures, plus selected additional letters including پ چ ژ ڤ گ.
- Tashkeel including short vowels, tanween, shadda, sukun and dagger alif. Use an app with Arabic shaping and OpenType mark positioning.
- Arabic-Indic, extended Arabic-Indic and Western digits, common punctuation and selected legacy presentation forms.
- Designed for large lettering. Latin letters and comprehensive Qur’anic notation are outside this release.

## Welding for CNC, laser and vinyl cutting

**Weld before cutting.** Connected letters overlap slightly so they look seamless on screen. If the machine follows every glyph separately, it can cut through the middle of the stroke.

### Export directly from the tester

1. Open [the tester](index.html) and enter one line of Arabic. For the original wordmark, choose **الخطة ب · اليافطة الأصلية** above the editor.
2. Set **Width** in millimetres. The **Live cut preview** below the lettering updates automatically as you type. It shows the welded paths, dimensions and number of closed contours. **Display size** only changes the lettering on screen.
3. Select **Download welded SVG**. The download uses the monochrome outlines even with Workshop colors on. It works offline without Python. Check the scale, loose dots and inner counters in your cutting software before setting tool compensation.

### In a design app

1. Set the text in **El Ostaa Regular**. Finish editing and spacing before converting to outlines.
2. Select the outlined letters and apply **Boolean Union** to merge overlaps. Grouping alone leaves the internal edges in place.
3. Inspect the toolpath in outline view. Check for cross cuts, open counters, detached dots and marks. Verify the size and any bridges or kerf compensation for your process.

![Welded outlines of الشعب يريد الكلام الكبير with no internal cuts at the joins](documentation/Outline.png)

For a ready-made example, open the [welded phrase](examples/Joins.svg) or [Plan B sign](examples/Plan-B.svg). Both are 300 mm wide, with no machine settings. To export from Python instead, follow the [setup instructions](CONTRIBUTING.md#build-and-test) and run this from the project root with a fresh filename.

```sh
python sources/weld.py "يا حلاوه يا ولاد" my-sign.svg --width-mm 300
```

The [exporter](CONTRIBUTING.md#export-welded-outlines) accepts one right-to-left Arabic line. Set digits and mixed-direction text separately. Add `--ss01` for the original unmarked **الخطة ب**.

## Build from source

Use Python 3.13 in a virtual environment. Run `python -m pip install -r requirements.txt`, then `bash sources/build.sh`. Both families build from the editable [UFO master](sources/ElOstaa-Regular.ufo). See the [drawing and build instructions](CONTRIBUTING.md#build-and-test) and [QA results](documentation/QA.md).

## License and credits

The two fonts, their source, build and test scripts, tester and accompanying project documentation including specimens are released together as Font Software under the [SIL Open Font License 1.1](OFL.txt). The bundled HarfBuzz and PathKit libraries retain their [own licenses](export/LICENSES.txt). No Reserved Font Names are declared. You can use the fonts on signs you sell. When redistributing the fonts, include the copyright notice and license. See [SIL’s FAQ](https://openfontlicense.org/ofl-faq/) for examples.

**Ahmed Farghal** is the project author. He wrote the brief and Egyptian wording, directed the design and reviewed the letterforms. OpenAI tools assisted with the initial concept image, drawing the outlines in code, building the fonts, testing and writing. [Design notes and references](documentation/DESIGN.md) describe the process. The build uses FontTools and skia-pathops. Tests use HarfBuzz.
