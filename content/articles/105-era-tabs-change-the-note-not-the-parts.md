---
title:
  en: "The Era Tab Changes the Fitment Note. It Does Not Change the Parts."
slug: era-tabs-change-the-note-not-the-parts
category: Engine
vehicle: truck
status: published
published: 2026-12-06
last_updated: 2026-12-06
---

# The Era Tab Changes the Fitment Note. It Does Not Change the Parts.

## EN

**Click an era tab on these category pages and two things change: the address and the
heading. A third thing changes too — the "Fitment Includes" note — and that is the one a
shopper actually reads.** What does not change is the count above the grid and the
products underneath it.

So the page answers a different question than the one being asked. You ask "what fits my
2008?" and it tells you, in specific and correct-looking detail, what a 2007-2013
Silverado has in common — while showing you the same thirty parts it shows the 2019-2026
shopper.

### What was read

Every one of the seventeen Silverado 1500 categories that render the era widget, read at
all four of its era URLs — **68 page loads** on **6 December 2026**. For each one: the
heading, the "Showing 1-N of X" counter, the full text of the "Fitment Includes" expander,
and the product URLs the listing renders.

### The note does follow the tab

On the cold air intake category the four tabs do not say the same thing. Each names its
own years, its own trims and its own engines.

| Tab | Years the Fitment Includes note enumerates |
|---|---|
| 2019-2026 | 2019, 2020, 2021, 2022, 2023, 2024, & 2026 |
| 2014-2018 | 2014, 2015, 2016, 2017, 2018 |
| 2007-2013 | 2007, 2008, 2009, 2010, 2011, 2012, 2013 |
| 1999-2006 | 1999, 2000, 2001, 2002, 2003, 2004, 2005, 2006 |

The trim list changes with it, and so do the engines: `4.3L Vortec V6, 4.8L Vortec V8,
5.3L Vortec V8, 6.0L Vortec V8` on the 1999-2006 tab, `4.3L EcoTec3 V6, 5.3L EcoTec3 V8,
6.2L EcoTec3 V8` on the 2014-2018 one. That is era-appropriate, specific detail, and it is
correct — a 1999-2006 Silverado really did come with a 4.8L Vortec.

It is also the reason the widget is easy to believe.

### ...but the grid does not move

| Comparison | Count |
|---|---|
| Era URLs read | 51 |
| Returned an identical **product set** | **51** |
| Returned an identical **listing counter** | **51** |
| H1 names its own era | 68 of 68 |

Fifty-one of fifty-one. The set behind the heading does not change, and neither does the
"Showing 1-30 of X" total above it — every era URL repeats its category's counter
verbatim, including the number after "of".

The heading follows the tab every time: it named its own era on all 68 readings. The
Fitment Includes note follows it on all 51 of the older-era tabs — every one of those
enumerates its own years completely. The only note that does not is the default 2019-2026
one, and it fails on a single year, below.

### The 2025 gap on the default note

The 2019-2026 note enumerates 2019 through 2024, then 2026. **2025 is not in it.**

The rest of the page disagrees. The page title lists 2025. The site's own year widget
offers 2025 as selectable. And the products below the note cover it: of the 512 intake
products that carry a fitment parenthetical, **98 cover model year 2025 and 96 cover 2026**.
More of them cover the year the note omits than the year it lists.

The note is not generated from any of that. It is hand-authored markup — on the 2019-2026
line, 2019, 2020 and 2021 are links to year pages while 2022, 2023, 2024 and 2026 are plain
text in the same sentence. Somebody wrote this list out, and the list drifted.

That is the whole problem in one line: the part of the page that looks computed is the part
a person typed, and the part that would be computed — the grid — is not.

### Why the note is not a fitment statement

A fitment statement has to be about a product. The note is about a URL.

It says which years, trims and engines belong to the era in the tab label. It does not say
that anything in the grid fits them. On the 1999-2006 tab of the cold air intake category,
2 of the 30 products shown fit a 1999-2006 truck — the rest are 2019-2026 parts with a
1999-2006 heading over them and a 1999-2006 note beside them.

The only per-product fitment statement on the page is the parenthetical at the end of each
product's own name, and that one is not affected by the tab at all.

### How to use this

1. **Read the Fitment Includes note as a description of an era, not of the stock in front of
   you.** It changes with the tab; the stock does not.
2. **Do not treat the absence of 2025 from the 2019-2026 note as absence of 2025 parts.**
   The page title and the year widget both include 2025, and 98 of 512 products cover it.
3. **Cross-check the note against the tab you are on.** Where the note enumerates a
   different era than the heading above it, the note is stale.
4. **Ignore the counter when you are filtering.** It repeats the parent category's total on
   every tab.
5. **Trust the parenthetical on each product over everything above it.** It is the only
   claim on the page that is both per-product and tab-independent.

### The verdict

**The era tabs change the heading, the address and the fitment note. They do not change
the parts.** Fifty-one era URLs across seventeen Silverado 1500 categories, and not one of
them returns a filtered grid; the listing counter never falls, and the product set is
identical 51 times out of 51.

The note is the convincing part, and it is the part that is wrong about what you are
looking at. It describes an era. It sits above a grid that ignores the era entirely, with a
total that would have to fall if it did not.

### What this article cannot tell you

**We did not fit, drive or test any product here.** Every figure was read from the category
pages on 6 December 2026. There is no measurement in this article.

**The 98-of-512 check covers one category, not seventeen.** It comes from a separate
capture of the cold air intake category that parsed the fitment parenthetical for all 516
products. We did not parse a parenthetical for the other sixteen categories.

**We read each URL once.** The conclusion does not depend on timing: a filter that had not
yet applied would still have to lower the listing total, and no era URL lowers it.

**This is seventeen categories, not a survey of the site.** They are all Silverado 1500
categories that render this widget. americantrucks.com sells for other vehicles, and
nothing here says anything about those pages.

**We are describing what the pages say, not why.** Whether the note, the counter and the
grid were built to agree is not something these reads can show, and we make no claim about
it.

## Sources

Every category, era URL, listing counter and Fitment Includes note above was read from
americantrucks.com's own pages on **6 December 2026**:

- The seventeen categories are the twelve top-level Silverado 1500 categories — Bed Covers,
  Brakes, Bumpers, Drivetrain, Engine, Exhaust, Exterior, Intake, Interior, Lift Kits,
  Lights and Suspension — and the five subcategories Mufflers, Headers, Exhaust Systems,
  Cold Air Intakes and Cold Air Intake & Tuner Kits, each at its 2019-2026 URL.
- Each category's three sibling era URLs, as listed by the page's own era selector — for
  example the cold air intake category's are
  [silverado-intake-2014.html](https://www.americantrucks.com/silverado-intake-2014.html),
  [silverado-intake-2007.html](https://www.americantrucks.com/silverado-intake-2007.html)
  and [silverado-intake-1999.html](https://www.americantrucks.com/silverado-intake-1999.html).

The capture — every category, every era URL, its heading, its counter, its full Fitment
Includes note and the product URLs it renders — is in
`content/data/silverado-era-fitment-2026-12-06.json`.

Every count in this article is computed from that file by
`content/data/count-silverado-era-fitment-2026-12-06.py`.

The 98 / 96 figures for model years 2025 and 2026 come from a separate capture of the cold
air intake category, `content/data/silverado-fitment-2026-12-06.json`, which read the
fitment parenthetical off all 516 products in that category.

No figure in this article was supplied by a retailer. No product, count or year was
invented; all are as displayed on the pages.
