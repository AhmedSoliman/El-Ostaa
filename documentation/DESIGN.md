# The sign came first

![The original الخطة ب lettering with a golden beh and a red shadow](Plan-B.png)

A computer on the right, a hand plane on the left, and a dial between them. Turn the knob and a software engineer has a second career.

*Programmer today, carpenter tomorrow.*<br>
<strong dir="rtl">مبرمج حاليا، نجار مستقبلا</strong>

The joke was meant for the wall of a woodworking shop. If AI took over the programming, there would still be wood to plane. The part of the proposed sign that kept drawing attention was the headline, **الخطة ب**. Could the same letters say something else?

The name comes from **يا أسطى**. In the workshop, it’s a way to address the person who knows the trade. Say it out loud and you have a useful test for the typeface. Can the words on the wall sound like someone in the room?

## Where the lettering sits

Egyptian shop signs belong to a much wider world of public lettering. During Gamal Abdel Nasser’s presidency, commercial calligraphers took commissions for magazine covers and headlines as well as posters, advertising and shop signs. A single craft could serve both a reader holding a page and a passerby looking up at a building. [The National’s history and photo essay](https://www.thenationalnews.com/arts-culture/art/kingdom-of-khatt-egypt-s-love-affair-with-calligraphy-in-pictures-1.774601) places that work alongside later Cairo wall painters who experimented with metallic and glitter paints.

The variety matters. Look at the shopfront in Luxor and the café in Siwa in that essay. A painter has a particular wall, a particular name and a particular distance to work with. [*Khatt: Egypt’s Calligraphic Landscape*](https://saqibooks.com/books/saqi/khatt/), edited by Basma Hamdy with photography by Noha Zayed (Saqi, 2018), follows lettering across storefronts, homes, trucks and boats. Even the surface carrying the words changes from one job to the next.

A font has a different problem. The next person gets to choose the words. When the sign says **الخطة ب**, the ب can have the whole end of the board to itself. In **بنغلط** it has to share a stroke with ن, keep its dot clear and leave room for a vowel. That change of scale, from one complete composition to hundreds of possible neighbours, is where most of the work went.

### Two useful comparisons

During development we set the same words in two other typefaces.

- [Aref Ruqaa](https://raw.githubusercontent.com/google/fonts/main/ofl/arefruqaa/DESCRIPTION.en_us.html), led by Khaled Hosny, looks to classical Ruqʿah calligraphy. Try **نَجَّار** in Aref Ruqaa Bold and follow the change in height from ن to ج.
- [Rakkas](https://raw.githubusercontent.com/google/fonts/main/ofl/rakkas/DESCRIPTION.en_us.html) takes inspiration from Ruqʿah lettering on Egyptian film posters of the 1950s and 1960s. Contextual alternates help it vary the drawing within a word.

El Ostaa keeps the ن and ج more nearly side by side and gives the baseline a strong horizontal pull. In **الخطة**, the pair of diamond dots above ة echoes the single dot on خ. The comparison fonts helped us describe those choices. Neither supplies outlines to this project. El Ostaa is a contemporary workshop design. Its six starting paths come from the new sign, with no claim to reproduce a particular historical hand or shopfront.

## What to keep when drawing a new letter

**Give the bowl time to turn.** Follow the gold ب from its angled tip through the broad sweep along the bottom. The angle makes the entrance feel quick. The length of the curve makes the letter feel settled. Keep that difference in speed when adjusting a bowl.

**Make the dots part of the silhouette.** The slanted cuts on the tall strokes reappear in the diamonds above and below the line. Read the word from across the bench. Then move closer and check that a dot, a shadda and a vowel can still be told apart.

**Let the joke work in one ink.** The sign pairs warm cream (#FFEDC5) with a red shadow (#AB321B) on deep petrol (#073749). Gold (#FFB41B) singles out the ب in the wordmark and the vowel marks in ordinary color text. The plain cut has to carry the voice on its own for a stamp or a cutout. Both fonts use the same advances and positioning.

**Keep the original exception.** The six [headline paths](../sources/sign.json) survive as an optional wordmark. Stylistic set 01 restores that arrangement for the unmarked phrase. Ordinary text keeps the letters individually shapeable, including when someone adds tashkeel.

## Five proofs that changed the drawing

### 1.001 · Count the teeth

Reusing a complete ن bowl at the end of س left an extra rise where the strokes met. The correction lets the last tooth flow straight into the bowl. It also applies to ش, ص and ض in isolated and final forms.

![Earlier and corrected forms of seen, sheen, sad and dad](Revision.png)

### 1.002 · Follow the underside of ف

The lower edge of ف had a small second bump where the bowl approached the head. A continuous curve took out the bump in ف and ڤ. A useful way to spot the problem is to follow just the bottom edge with your eye.

![The lower curve of feh before and after smoothing](Feh.png)

### 1.003 · Read the space after و

The test phrase **يا حلاوه يا ولاد** revealed a gap after و. The tail of و reaches under empty space. Measuring only the outermost point made the gap above it look like a word break. ر and ز posed a similar problem. The spacing code samples contours in horizontal bands and adjusts pairs across breaks in joining. It leaves connecting strokes in place and protects the room needed for a kasra below.

![The phrase يا حلاوه يا ولاد and four shorter examples before and after optical spacing](Spacing.png)

### 1.004 · Watch the paint

In **الشعب يريد الكلام الكبير**, narrow dark lines appeared through the cream strokes at some sizes. The outlines met exactly. When each color layer was painted separately, two partly transparent edge pixels could let the background through. The first correction extended the paint through the join. The dark lines disappeared, but the rectangular patch left a small shelf on the curve.

**Before** · Enlarge the image and look between ش and ع in الشعب.

![Version 1.003 showing seams in connected strokes](Joins-1.003.png)

**First pass** · Look closely at the top of the join between ل and ك in الكبير.

![Version 1.004 with overlapping face and shadow layers](Joins-1.004.png)

### 1.005 · Follow the outline the cutter sees

A wireframe tells you something a solid fill can hide. Two overlapping letters can look seamless on screen and still give a laser a line to cut through the middle of a word.

![Welded outlines of الشعب يريد الكلام الكبير](Outline.png)

The two curves now arrive at each join with horizontal tangents. A rounded extension reaches 60 font units to the left, narrowing as it goes so that it stays inside the neighbouring stroke. This follows [Microsoft’s guidance on cursive TrueType outlines](https://learn.microsoft.com/en-us/typography/truetype/cursive-script). The red layer has a separate clearance at the join so it cannot draw a stripe through the cream.

In 1.005 [the tests](../sources/check_color.py) welded all 78 × 61 combinations of joining edges in the built fonts. At each joint they verify the overlap area, the change in contour count and the direction of both curves. The [SVG exporter](../CONTRIBUTING.md#export-welded-outlines) applies the union to actual shaped text.

![Version 1.005 with curved joins and the two paint layers](Joins.png)

### 1.100 · One drawing for two editions

The shared master now includes the regional forms and figures in **بٹب بںب بھب بہب بے ۴۵۶**. The small ط above ٹ, ڈ and ڑ uses the same angled cut as the full letter. Side-by-side proofs led us to keep the 1.005 curves in ط, ظ, ف and ق and the pointed tail of the damma. The new dotless forms keep their wider openings. The original six-path wordmark remains available through `ss01`.

El Ostaa Shadow takes its name from the offset paint. Workshop is the default palette and preserves the original colors. Neutral and Paper give the same contours different contrast on other surfaces. The [quality checks](QA.md) cover 97 entry forms and 77 exit forms, or 7,469 welded pairs.

## How it was made

Project author Ahmed Farghal supplied the brief, wording, visual direction and critiques behind these revisions. An AI-generated concept image helped establish the sign. With OpenAI assistance the headline was redrawn as vector paths, the alphabet constructed in Python and the OpenType features and tests written around it. The historical references above give context for reading the result. The [build](../sources/build.py) takes its geometry from the project’s own paths and drawing functions.

[Back to El Ostaa](../README.md) · [Build and contribute](../CONTRIBUTING.md)
