# Font quality review · 1.100

El Ostaa and El Ostaa Shadow share 302 mapped codepoints. This is an Arabic display project. A Latin companion remains future work. No submission to Google Fonts has been made.

## Coverage

Against [googlefonts/glyphsets at 0ac0e515](https://github.com/googlefonts/glyphsets/tree/0ac0e515473e39247683ed473fd74728671e2364/Lib/glyphsets/results/nam), both families cover 49 of 319 Latin Core codepoints and 153 of 224 Arabic Core codepoints. All 71 remaining Arabic Core gaps also occur in Latin Core. The tests require all 104 Arabic Core codepoints outside that intersection. Additional forms still need review by readers of the relevant languages before claiming full language support.

## Reproduce the audit

Run the [build and tests](../CONTRIBUTING.md#build-and-test) first. Install [Fontspector 1.9.3](https://github.com/fonttools/fontspector/releases/tag/fontspector-v1.9.3) on PATH. For the full profile, including network checks, use one family per invocation.

```sh
fontspector -p googlefonts --full-lists fonts/ttf/elostaa/*.ttf
fontspector -p googlefonts --full-lists fonts/ttf/elostaashadow/*.ttf
```

[Continuous integration](../sources/check_fontspector.py) uses the same profile offline and prints the raw failures. Both editions currently fail the Latin coverage and family-name rendering checks. The guard fails on additional errors or failures. Delete the two allowances when Latin support is complete.

| Offline results | Pass | Fail | Warn | Info | Skip |
| --- | ---: | ---: | ---: | ---: | ---: |
| El Ostaa | 106 | 2 | 8 | 12 | 84 |
| El Ostaa Shadow | 108 | 2 | 8 | 12 | 82 |

## Warnings to revisit

- **Shadow contrast.** Workshop is the default by design. Its cream face can disappear on white, so the brightness check warns about the first palette. Use Workshop on dark backgrounds, Paper on light ones or Neutral for mixed surfaces.
- **Outlines.** Review extrema, small segments, contour counts and alignment in context. The 1.005 curves in ط, ظ, ف and ق, the damma and the original sign retain intentional acute corners after visual review. Compare the welded silhouettes with 1.005 before changing them. Recheck the shadow layers separately.
- **Units per em.** The 1,700-unit grid preserves the five-to-one scale of the drawings and exact joining dimensions. Regridding would require a new overlap and spacing audit.
- **Vendor.** OSTA is a project identifier. No vendor registration is claimed. Verify and register a vendor ID before distribution through a service that requires one.
- **Languages and subsetting.** The auxiliary language repertoire goes beyond Arabic Core. The Latin fallback, presentation forms and private sign glyphs also need a subsetting review if the fonts are ever served as script-specific subsets.

## Visual checks

Set **ط ظ ف** at large sizes, inspect bowls and counters, and try **بٮب بٯب بڡب بہب بھب**. Check the lam–alef carets, the original **الخطة ب** alternate, and marks in **نَجَّار**. Compare Neutral on light and dark surfaces, Workshop on dark petrol, and Paper on cream. For cutting, inspect the welded SVG separately. Width changes must preserve the path data.
