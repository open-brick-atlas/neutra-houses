# Richard Neutra · Houses

## Studies 02 and 03

[Haus Kemper in Wuppertal-Ronsdorf](https://open-brick-atlas.github.io/neutra-houses/kemper/en.html) · [Lovell Health House in Los Angeles](https://open-brick-atlas.github.io/neutra-houses/lovell/en.html)

Each project page includes a garden illustration paired with a render of the bricks, ten drawings, three built-ins with interactive assembly steps and the full 3D model. Explore the terrain around [Haus Kemper](https://open-brick-atlas.github.io/neutra-houses/kemper/en.html?lang=en#gelaende) and [Lovell Health House](https://open-brick-atlas.github.io/neutra-houses/lovell/en.html?lang=en#gelaende) with or without the buildings. Download the A3 drawings for [Kemper](kemper/plans.pdf) and [Lovell](lovell/plans.pdf).

[Standalone comparison](studies/index.html) · [Archive references](studies/archive.md)

[Deutsch](README.md) · [English site](https://open-brick-atlas.github.io/neutra-houses/en.html) · [3D model](https://open-brick-atlas.github.io/neutra-houses/en.html#modell) · [Scale calculator](https://open-brick-atlas.github.io/neutra-houses/scale.html) · [Sources](https://open-brick-atlas.github.io/neutra-houses/en.html#quellen) · [CI](https://github.com/open-brick-atlas/neutra-houses/actions)

Archive comparisons (German) · [Haus Kemper](studies/kemper-review.md) · [Lovell Health House](studies/lovell-review.md) · [Design variants and construction photographs](studies/lovell-collections.md)

## Study 01 · Cytron House, Los Angeles, 1961

[![Garden view of the Cytron House with two offset wings and a glazed corner](perspektive.webp)](perspektive.svg)

*Our drawing looks southeast from the garden. Planting, furniture and fine details are interpretive.*

Richard J. Neutra designed the house for Leo and Matilda Cytron. The [site plan](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=47) places the kitchen and carport to the north, the bedrooms and bathrooms to the south. The glass walls of the central living room look out on two gardens. The [Neutra Institute](https://neutra.org/project/mr-and-mrs-leo-cytron-house/) provides a selection of Julius Shulman’s photographs.

## One cabinet for two rooms

[![Drawing of the dining side of the cabinet, with a serving hatch beneath the upper panels](schrank.svg)](cytron-a07-en.svg)

Compare the [dining room](https://open-brick-atlas.github.io/neutra-houses/en.html?view=cabinet) and [kitchen](https://open-brick-atlas.github.io/neutra-houses/en.html?view=kitchen) views. The same **38 parts** form both faces. Select **8 steps** to follow the build from the plinth to the top tile.

From the table, [photo 05](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-5.jpg) shows three wood panels above a dark counter and an opening on the right. From the kitchen, [photo 07](https://neutra.org/wp-content/uploads/2023/05/Mr.-and-Mrs.-Leo-Cytron-House-7.jpg) shows crockery beside a pale sliding door. [Sally Cytron Gati](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=35) describes the sliding doors as glass-like plastic. Our model fixes one panel in place and leaves the serving hatch open. Dimensions and colours follow the brick grid and available shapes.

[Cabinet study](https://open-brick-atlas.github.io/neutra-houses/en.html#schrank) · [Measurements and sources (German)](schrank.md) · [LDraw steps](cytron-schrank.ldr) · [Parts list](cytron-schrank.csv)

## Seven drawings in English

[Plan viewer](https://open-brick-atlas.github.io/neutra-houses/en.html#plaene) · [English A3 PDF](Cytron-House-Plans-A3.pdf) · [German A3 PDF](Cytron-House-Plaene-A3.pdf)

| Sheet | Drawing | Print scale |
|---|---|---|
| [A–01](cytron-a01-en.svg) | Floor plan with north to the right | 1 ∶ 100 |
| [A–02](cytron-a02-en.svg) | Roof, skylights, garden and approach | 1 ∶ 100 |
| [A–03](cytron-a03-en.svg) | West and east elevations | 1 ∶ 100 |
| [A–04](cytron-a04-en.svg) | Sections A and B | 1 ∶ 50 |
| [A–05](cytron-a05-en.svg) | [Bookcase and sofa](https://open-brick-atlas.github.io/neutra-houses/en.html?view=shelf) | 1 ∶ 25 |
| [A–06](cytron-a06-en.svg) | [Fireplace and cabinets](https://open-brick-atlas.github.io/neutra-houses/en.html?view=corner) | 1 ∶ 25 |
| [A–07](cytron-a07-en.svg) | Cabinet divider from both sides | 1 ∶ 25 |

The dimensions describe our reconstruction. The perspective studies have no fixed scale. Print in landscape at 100% and check the 100 mm line on each sheet.

## Model at 1 ∶ 50

The [building permit application](https://planning.lacity.gov/StaffRpt/CHC/2017/7-20-2017/CytronHouse_2249NorthBenedictCanyonDr_Final.pdf#page=54) gives overall dimensions of 67′ × 56′ 5″ and a height of 10′ 6″. At 1 ∶ 50 these round to 51 × 43 studs and 20 plate courses. One stud represents 40 cm and one course represents 16 cm.

The [complete inventory](cytron.csv) contains **1,691 parts**. The [house and garden](cytron-haus.csv) account for 1,440 and the [removable roof](cytron-dach.csv) for 251. Each built-in is already counted in the house inventory. Open the [LDraw model](cytron.ldr) for the full assembly or the [MPD file](cytron.mpd) for separate assemblies.

## Reproduce the study

Use Python 3.10 or later and Chrome or Chromium. ReportLab is needed to regenerate the PDFs. Run these commands from the repository root.

```sh
python3 -m pip install reportlab==4.4.10
python3 cytron.py
python3 fassaden.py
python3 plaene.py --pdf
python3 english_plans.py --pdf
python3 website.py
python3 -m unittest -v
python3 -m http.server 8000 --bind 127.0.0.1
```

The [floor plan](cytron-a01-en.svg) and viewer share eleven German and English labels from [rooms.json](rooms.json). Each entry has separate positions in studs for the viewer and the printed drawing to keep labels clear of section lines. After editing the catalogue, rebuild the model export, drawings and site in the order above.

Run `python3 website.py` after changing the model, drawings, scripts or styles. This refreshes the content versions in both languages. The viewer and JSON download use the same URL.

The viewer loads [selftest.js](selftest.js) only in test mode. Run it locally with [WebGL](http://127.0.0.1:8000/en.html?lang=en&test=1) or [Canvas](http://127.0.0.1:8000/en.html?lang=en&test=1&canvas=1). A successful run sets `data-test="passed"` on the HTML root element. Browser tests also check the static page with JavaScript disabled.

Open [the English site locally](http://127.0.0.1:8000/en.html). The tests compare the exports, check stud contacts and collisions, and exercise the viewer in WebGL and Canvas. The [model report](cytron.json) records the digital checks. Clutch strength, deflection, physical assembly and part availability in each colour still need verification.

Further notes in German cover [dimensions](cytron.md), [window heights](fassaden.md), [the bookcase](regal.md), [the fireplace](kamin.md) and source material for [Connell House](connell.md) and [VDL II](vdl-ii.md).
