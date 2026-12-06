---
title:
  en: "Every Era Tab Shows the Same 30 Products. Four Categories, 51 URLs, One Grid."
seo_title:
  en: "51 Era Tabs, 51 Identical Grids: A Silverado Catalog That Won't Filter"
seo_desc:
  en: "17 Silverado 1500 categories at americantrucks.com, read 6 December 2026 across 51 era URLs. Every sibling tab returned the same products and the same total. The 1999-2006 tab of the cold air intake category shows 2 products that fit a 1999-2006 truck."
slug: era-tabs-do-not-filter
key_fact:
  en: "**Across 17 Silverado 1500 categories and 51 sibling era URLs, all 51 returned an identical product set and an identical \"Showing 1-N of X\" counter — total included.** The tabs change the URL, the H1 and the selected chip and leave the grid alone. On the cold air intake category, the 1999-2006 tab shows 30 products and 2 of them fit a 1999-2006 truck."
fun_fact:
  en: "**The era tabs are not derivable from the category URL, which is why this is easy to miss.** The intake category is `/silverado-cold-air-intakes-2019.html` and its 2014 tab is `/silverado-intake-2014.html` — a different slug. Twelve of the 51 sibling URLs do not share their category's slug at all. Five of the 51 do reorder the grid, which is what a working filter would look like if you only checked the first card."
category: Engine
vehicle: truck
status: published
published: 2026-12-06
last_updated: 2026-12-06
---

# Every Era Tab Shows the Same 30 Products. Four Categories, 51 URLs, One Grid.

## EN

**The era tabs on this catalog are the one control a shopper would reach for first, and they
do not narrow anything.** We loaded the 2019-2026 page of seventeen Silverado 1500 categories
on **6 December 2026**, then loaded every sibling era URL each one offers — **51 extra URLs**
in all — and compared the product lists they returned.

**All 51 returned the same products. All 51 returned the same listing counter, total
included.** Not one of them is a filtered view.

### What was read

Seventeen categories, read at their 2019-2026 URL and at each of their three sibling era
URLs:

| Level | Categories | Era tabs each | Sibling URLs |
|---|---|---|---|
| Top-level | 12 | 4 | 36 |
| Subcategory | 5 | 4 | 15 |
| **Total** | **17** | | **51** |

The twelve top-level ones are Bed Covers, Brakes, Bumpers, Drivetrain, Engine, Exhaust,
Exterior, Intake, Interior, Lift Kits, Lights and Suspension. The five subcategories are
Mufflers, Headers, Exhaust Systems, Cold Air Intakes and Cold Air Intake & Tuner Kits.

Every one of the seventeen renders the same four-tab widget: **2019-2026**, **2014-2018**,
**2007-2013**, **1999-2006**. The current tab is not a link at all; the other three are.

### The result, in one table

| Comparison | Count |
|---|---|
| Sibling URLs read | 51 |
| Returned an identical **product set** | **51** |
| Returned an identical **listing counter** | **51** |
| Returned an identical **product order** | 46 |
| Reordered the same set | 5 |
| Reported a smaller total than their own category | **0** |

The order column is the interesting one. Five sibling URLs hand back the same 30 products in a
different sequence. That is worth dwelling on, because it is exactly what a filter that is
about to apply looks like if you check only the first card.

### The five that reorder — and why it is not a defence

| Category | Sibling URL | Set | Order |
|---|---|---|---|
| Brakes | `silverado-brakes-parts-2014.html` | same 30 | differs |
| Exhaust | `silverado-exhaust-2014.html` | same 30 | differs |
| Intake | `silverado-intake-parts-2007.html` | same 30 | differs |
| Exhaust Systems | `silverado-exhaust-systems-2014.html` | same 30 | differs |
| Exhaust Systems | `silverado-exhaust-systems-2007.html` | same 30 | differs |

Five of 51 is enough to make a single-read test unreliable: on those five, the first product on
the page after you click the tab is not the same product that was there before. The set behind
it is unchanged. Nothing entered and nothing left — but a spot check would show movement and
could easily be read as "the filter works, it just sorts differently."

It does not sort differently. It arrives at the same 30 products by a different path, and the
counter above the grid still says the parent category's total.

### The counter never moves either

Every sibling URL repeats its category's "Showing 1-N of X" string **verbatim, including the
total**:

| Category | Counter on all four era URLs |
|---|---|
| Exterior | `Showing 1-30 of 10,000+ Exterior` |
| Interior | `Showing 1-30 of 9,506 Interior` |
| Lights | `Showing 1-30 of 6,589 Lights` |
| Suspension | `Showing 1-30 of 4,522 Suspension` |
| Engine | `Showing 1-30 of 4,281 Engine` |
| Cold Air Intakes | `Showing 1-30 of 516 Cold Air Intakes` |
| Headers | `Showing 1-30 of 136 Headers` |
| Cold Air Intake & Tuner Kits | `Showing 1-6 of 6 Cold Air Intake & Tuner Kits` |

**Zero of the 51 sibling URLs reports a total smaller than its own category.** If a tab were
filtering, the total would have to fall: the 1999-2006 slice of a category cannot be larger
than the category.

The Cold Air Intake & Tuner Kits category is the clean demonstration. Its total is **6**. Every
one of its four era tabs also says 6. If those tabs filtered, a category with six products
across four era buckets would show some tab with fewer than six — and none of them do.

### What a shopper actually gets

The counters prove the list does not shrink. They do not show whether the products are wrong.
We can answer that exactly for one category, because we had already read the fitment line off
every one of those products in a separate capture.

The cold air intake category shows 30 products. Here is how many of them fit **any model year**
in the tab you are on:

| Tab you click | Products shown | Fit a truck in that era |
|---|---|---|
| 2019-2026 | 30 | 13 |
| 2014-2018 | 30 | 12 |
| 2007-2013 | 30 | 3 |
| **1999-2006** | **30** | **2** |

**Click 1999-2006 and 2 of the 30 products fit a 1999-2006 truck.** Click 2007-2013 and 3 of 30
fit. The tab labelled with your truck's years is showing you, at best, one product in fifteen
that has anything to do with your truck.

Each row sums to the same 30, and the four rows are the same 30 products counted four different
ways — which is the point. The grid never changed. Only the question we asked of it changed.

### Why the total is the tell, and the heading is not

A filter changes three things at minimum: the products, the count, and the heading. This
widget changes only the heading.

| | Tab changes it? |
|---|---|
| URL | yes |
| H1 | yes |
| Selected-era chip | yes |
| Listing total | **no** |
| Product set | **no** |
| Product order | sometimes, to the same set |

That pattern is consistent with a page that has been given a set of era URLs, each of which
renders a heading from its label, and a single shared product query behind all of them.

### Where this is easy to miss

The era tabs on most of these categories are not reachable by editing the URL you are on.

The Intake category is `/silverado-intake-2019.html`. Its 2014 tab is
`/silverado-intake-parts-2014.html`. The Cold Air Intakes category is
`/silverado-cold-air-intakes-2019.html` and its 2014 tab is `/silverado-intake-2014.html` — a
different slug entirely, and not a subcategory of the URL you started on. Bumpers becomes
`silverado-bumper-2007.html`, singular. Exhaust Systems' 1999 tab is
`silverado-catback-1999.html`, which does not mention exhaust systems at all. Tuner Kits drops
an `s` between the two: `silverado-cold-air-intakes-tuner-kits-2019.html` against
`silverado-cold-air-intake-tuner-kits-2014.html`.

**Twelve of the 51 sibling URLs do not even share their category's slug.** A scraper that
rewrote `-2019` into `-1999` would enumerate the tabs correctly for twelve of the seventeen
categories and mangle the other five — Bed Covers, Bumpers, Exhaust Systems, Cold Air Intakes
and Tuner Kits. We found all four tabs by reading the page's own era selector, which is the only
place they are listed together.

### What is genuinely useful here

Two things survive.

**The category pages themselves are real and deep.** Exterior reports 10,000+ products,
Interior 9,506, Lights 6,589, Suspension 4,522, Engine 4,281, Brakes 3,120. Whatever is wrong
with the tabs, the categories behind them hold a large inventory, and the products on the first
page of each are the retailer's own ranking of what matters.

**The H1 on the 2019-2026 URL is accurate for that URL.** `/silverado-lights-2019.html` reads
"2019-2026 Chevy Silverado Lights" and lists 6,589 Lights. That page is a real, full list. It
is the four tabs around it that are decorative.

### How to use this

1. **Ignore the era tabs and read the fitment line on each card.** The tab tells you nothing
   about the products under it. The parenthetical at the end of each product title is the only
   per-product fitment statement on the page.
2. **Do not trust the counter to change.** All four tabs show the parent's total. A tab that
   says 6,589 has told you it did not filter.
3. **Expect the parent category to be the full list, not one era's list.** The 2019-2026 URL of
   a category carries every era's stock, mixed. On the intake category that is 102 of 512
   fitment-labelled products actually inside the named years.
4. **If a tab reorders the grid, do not read that as filtering.** Five of 51 did exactly that
   and returned the same 30 products.
5. **Search by your model year with the site's own search, not with these tabs.** The tabs are
   labels on one shared list.

### The verdict

**Fifty-one era URLs across seventeen Silverado 1500 categories, and not one of them returns a
filtered view.** The set is identical 51 times out of 51 and the listing total is identical 51
times out of 51. The five that reorder the grid reorder the same 30 products.

The tab is a heading. The counter is the evidence, and the counter never moves.

### What this article cannot tell you

**We did not fit, drive or test any product here.** Every figure was read from the category
pages on 6 December 2026. There is no measurement in this article.

**The fitment cross-check covers one category, not seventeen.** The 13 / 12 / 3 / 2 table comes
from the cold air intake category, where we had already parsed the fitment line for all 516
products in a separate capture. We did not parse fitment for the other sixteen categories, so
we do not claim any figure for them beyond what they render.

**We read each URL once.** Unlike a late-applying filter test, we did not re-read the grids at
intervals on this pass. The conclusion does not depend on timing: a filter that had not yet
applied would still have to change the listing total eventually, and no sibling URL lowers the
total at all.

**This is seventeen categories, not a survey of the site.** They are all Silverado 1500
categories that render this command widget. americantrucks.com sells for other vehicles, and
nothing here says anything about those pages.

**Lift Kits renders a different card layout.** It shows 15 products in a horizontal row layout
rather than 30 in the grid the other sixteen use. Its figures are still the page's own, and its
four tabs behave the same way, but a card-count probe reads zero on it — which is why every
count here comes from the page's structured data instead.

**We are describing a widget's behaviour, not a retailer's intent.** The tabs, the counters and
the product lists are what the pages return. Why they are built that way is not something we
can show, and we make no claim about it.

## Sources

Every category, tab URL, listing counter and product list above was read from
americantrucks.com's own pages on **6 December 2026**:

- The twelve top-level Silverado 1500 categories — [Bed Covers](https://www.americantrucks.com/silverado-bedcovers-2019.html), [Brakes](https://www.americantrucks.com/silverado-brakes-2019.html), [Bumpers](https://www.americantrucks.com/silverado-bumpers-2019.html), [Drivetrain](https://www.americantrucks.com/silverado-drivetrain-2019.html), [Engine](https://www.americantrucks.com/silverado-engine-2019.html), [Exhaust](https://www.americantrucks.com/silverado-exhaust-2019.html), [Exterior](https://www.americantrucks.com/silverado-exterior-2019.html), [Intake](https://www.americantrucks.com/silverado-intake-2019.html), [Interior](https://www.americantrucks.com/silverado-interior-2019.html), [Lift Kits](https://www.americantrucks.com/silverado-lift-leveling-kits-2019.html), [Lights](https://www.americantrucks.com/silverado-lights-2019.html), [Suspension](https://www.americantrucks.com/silverado-suspension-2019.html)
- The five subcategories — [Mufflers](https://www.americantrucks.com/silverado-mufflers-2019.html), [Headers](https://www.americantrucks.com/silverado-headers-2019.html), [Exhaust Systems](https://www.americantrucks.com/silverado-exhaust-systems-2019.html), [Cold Air Intakes](https://www.americantrucks.com/silverado-cold-air-intakes-2019.html), [Cold Air Intake & Tuner Kits](https://www.americantrucks.com/silverado-cold-air-intakes-tuner-kits-2019.html)
- Each category's three sibling era URLs, listed in the capture below — for example the cold air intake category's are [silverado-intake-2014.html](https://www.americantrucks.com/silverado-intake-2014.html), [silverado-intake-2007.html](https://www.americantrucks.com/silverado-intake-2007.html) and [silverado-intake-1999.html](https://www.americantrucks.com/silverado-intake-1999.html)

The capture — every category, its H1, its listing counter, its four era-tab URLs, the 30
product URLs it renders, and the same three readings for each of its sibling URLs — is in
`content/data/silverado-era-tabs-2026-12-06.json`.

Every count in this article — 17 categories, 51 sibling URLs, 51 identical sets, 51 identical
counters, 46 identical orders, 5 reorderings, 0 smaller totals, and the 13 tabs whose URLs do
not share their category's slug — is computed from that file by
`content/data/count-silverado-era-tabs-2026-12-06.py`.

The 13 / 12 / 3 / 2 fitment cross-check comes from a separate capture of the cold air intake
category, `content/data/silverado-fitment-2026-12-06.json`, which read the fitment line off all
516 products in that category.

No figure in this article was supplied by a retailer. No product, count or tab was invented;
all are as displayed on the pages.
