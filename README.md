# El Ostaa · خط الأسطى

**An Egyptian Arabic display typeface for signs, posters and workshop jokes.**<br>
خط عربي لليافطات والعناوين، بدأ بهزار بين البرمجة والنجارة.

[بالمصري](README.ar.md) · [Font tester](#try-the-font) · [The story and the letterforms](docs/DESIGN.md) · [Build and contribute](CONTRIBUTING.md)

![El Ostaa lettering in cream, red and gold, followed by the Arabic alphabet, vowel marks, numerals and the Plan B wordmark](docs/Specimen.png)

The first commission was a sign for a software engineer’s woodworking shop. If AI ever took the day job, there was always **الخطة ب**.

> مبرمج حاليا، نجار مستقبلا<br>
> Programmer today, carpenter tomorrow.

The gold ب on that sign gave the alphabet its broad bowl. A question about the gap in **يا حلاوه يا ولاد** gave it better spacing. [Read how six paths became a typeface](docs/DESIGN.md).

## Try the font

**[Try El Ostaa online](https://ahmedsoliman.github.io/El-Ostaa/)** (requires GitHub Pages) · [Download the project ZIP](https://github.com/AhmedSoliman/El-Ostaa/archive/refs/heads/main.zip)

To try the font offline, extract the ZIP and open [`index.html`](index.html) in a browser. Keep the `fonts/` folder beside it. Choose a sample, try Workshop colors or insert a vowel mark. The tester requests the font’s built-in kerning.

| Font | Best for |
| --- | --- |
| [El Ostaa Regular](fonts/ElOstaa-Regular.ttf) | A single ink color, custom palettes, vinyl and cut outlines |
| [El Ostaa Color Regular](fonts/ElOstaaColor-Regular.ttf) | Cream lettering with a red shadow and gold vowel marks on a dark background |

Open either TTF in your system’s font installer. Set text right to left, use zero tracking and allow space above and below for stacked marks. The color font uses COLR/CPAL v0. If your app shows a single color, check the result in the tester.

Choose **الخطة ب · اليافطة الأصلية** to see the original sign. Editing the sample returns to regular lettering. In a design app, type **الخطة ب** without vowel marks and enable stylistic set 01 (`ss01`). If your app lacks stylistic sets, the complete wordmark is also at U+E000 and the word الخطة at U+E001. These private characters require El Ostaa.

## Kerning

Look at the gap after **و** in **ولاد**. The tail curls under the next letter. Kerning brings the next letter closer where the shapes allow it. Tracking changes spacing across the whole selection. Leave tracking at zero so connected strokes stay together.

![The same phrase with kerning off above and on below. Compare the space after each waw.](docs/Kerning.png)

- **Web** — The [browser default](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/font-kerning) is `auto`. The browser decides when to apply kerning. For display text use `font-kerning: normal` to request it explicitly. Turning kerning off affects spacing. Arabic joining and mark positioning are separate features.
- **VectorCraft** — Leave [Kerning at 0 (Auto)](https://github.com/The-Running-Dev/Vectorcraft/blob/main/docs/typography-lettering.md) and Tracking at 0. With both families in VectorCraft 0.27.0, the default widths for six Arabic phrases matched HarfBuzz with kerning enabled.

## Use on a website

Copy [fonts/web](fonts/web) as a folder and keep [OFL.txt](OFL.txt) with the distributed fonts. The [stylesheet](fonts/web/el-ostaa.css) tries WOFF2 first and WOFF second. Its URLs are relative to the CSS file. These files contain the complete font, including kerning, tashkeel and the optional wordmark.

```html
<link rel="stylesheet" href="fonts/web/el-ostaa.css">
<style>
  .sign {
    font: 400 4rem/1.8 "El Ostaa", sans-serif;
    font-kerning: normal;
    letter-spacing: normal;
  }
  .paint {
    font-family: "El Ostaa Color", "El Ostaa", sans-serif;
    color: #ffedc5;
    background: #073749;
  }
</style>
<div class="sign paint" lang="ar" dir="rtl">يا حلاوه يا ولاد</div>
```

Remove `paint` for one ink color. The cream text color keeps the wording legible on the dark background if the browser draws only the base outlines.

## Coverage and limits

- Arabic contextual forms and lam–alef ligatures, plus selected additional letters including پ چ ژ ڤ گ.
- Tashkeel including short vowels, tanween, shadda, sukun and dagger alif. Use an app with Arabic shaping and OpenType mark positioning.
- Arabic-Indic and Western digits, common punctuation and selected legacy presentation forms.
- Designed for large lettering. Latin letters and comprehensive Qur’anic notation are outside this release.

## Welding for CNC, laser and vinyl cutting

**Weld before cutting.** Connected letters overlap slightly so they look seamless on screen. If the machine follows every glyph separately, it can cut through the middle of the stroke.

1. Set the text in **El Ostaa Regular**. Finish editing and spacing before converting to outlines.
2. Select the outlined letters and apply **Boolean Union** to merge overlaps. Grouping alone leaves the internal edges in place.
3. Inspect the toolpath in outline view. Check for cross cuts, open counters, detached dots and marks. Verify the size and any bridges or kerf compensation for your process.

![Welded outlines of الشعب يريد الكلام الكبير with no internal cuts at the joins](docs/Outline.png)

For a ready-made example, open the [welded phrase](examples/Joins.svg) or [Plan B sign](examples/Plan-B.svg). Both are 300 mm wide, with no machine settings. To make your own, follow the [setup instructions](CONTRIBUTING.md#build-and-test) and run this from the project root with a fresh filename.

```sh
python sources/weld.py "يا حلاوه يا ولاد" my-sign.svg --width-mm 300
```

The [exporter](CONTRIBUTING.md#export-welded-outlines) accepts one right-to-left Arabic line. Set digits and mixed-direction text separately. Add `--ss01` for the original unmarked **الخطة ب**.

## License and credits

The two fonts, their source, build and test scripts, tester and accompanying project documentation including specimens are released together as Font Software under the [SIL Open Font License 1.1](OFL.txt). No Reserved Font Names are declared. You can use the fonts on signs you sell. When redistributing the fonts, include the copyright notice and license. See [SIL’s FAQ](https://openfontlicense.org/ofl-faq/) for examples.

**Ahmed Farghal** is the project author. He wrote the brief and Egyptian wording, directed the design and reviewed the letterforms. OpenAI tools assisted with the initial concept image, drawing the outlines in code, building the fonts, testing and writing. [Design notes and references](docs/DESIGN.md) describe the process. The build uses FontTools and skia-pathops. Tests use HarfBuzz.
