---
title:
  en: "The Material Filter Adds Up to 836 in a Category of 832. Both Numbers Are Right."
slug: material-filter-sums-to-836
category: Exhaust
vehicle: truck
status: published
published: 2026-12-06
last_updated: 2026-12-06
---

# The Material Filter Adds Up to 836 in a Category of 832. Both Numbers Are Right.

## EN

**On the 2007-2013 Silverado Exhaust Systems listing, five exhaust facet groups each add
up to 832. Exhaust Material adds up to 836.** Stainless Steel 652, Aluminized Steel 177,
Steel 7. Four products too many, against a subcategory that does not have them.

The obvious reading is that one of these numbers is a bug. It is not. Walk all three
material values in full and the 836 resolves exactly: four products are claimed by two
material values at once, and two more are served twice inside a single filtered listing.
Take both out and 830 distinct products remain — and separately, two exhaust products
carry no material at all. 830 plus those two is 832.

This article is about a filter group whose arithmetic looks broken and is not, which is
a more useful thing to recognise than one that is.

### What was read

The 2007-2013 Chevy Silverado Exhaust Systems category at americantrucks.com, on
**6 December 2026**: its filter rail, and **all 29 pages of all three material values** —
22 pages of Stainless Steel, 6 of Aluminized Steel, 1 of Steel. Every page was stored
only after it had settled: `readyState` complete, every product card holding a resolved
link, and the counter matching the page requested. A page that failed any of those was
re-read, not recorded.

The seven Steel products and the four pages the two duplicates sit on were then re-read
with card text untruncated, because the walk stores 170 characters per card and a
specification row can fall outside that.

### The Material group, option by option

| Material | Rail count | Cards walked | Distinct products |
|---|---|---|---|
| Stainless Steel | 652 | 652 | 650 |
| Aluminized Steel | 177 | 177 | 177 |
| Steel | 7 | 7 | 7 |
| **Sum** | **836** | **836** | **834** |

Every option returns exactly the number of cards the rail promised it. Nothing is
missing. The 836 is the true sum of the three counts, and the five other exhaust
facets — Exhaust System Type, Tip Finish, Tubing Diameter, Tip Outlet Style and Exit
Location — all say 832 because they describe a different thing: the
number of *products*, not the number of *product-to-option matches*.

### Where the six extra matches come from

The three options do not partition the 832 products. Two things break the partition.

**Four products are claimed by both Steel and Aluminized Steel.** All four are
Flowmaster American Thunder dual exhaust systems. Here they are as the Steel filter
returns them:

```
Flowmaster American Thunder Dual Exhaust System with Polished Tips;
  Middle Side Exit        (99-06 5.3L Silverado 1500)
  Side/Rear Exit          (99-06 5.3L Silverado 1500)
  Middle Side Exit        (99-06 4.8L Silverado 1500)
  Side/Rear Exit          (99-06 4.8L Silverado 1500)
```

Load the Aluminized Steel filter and those same four come back; load Stainless Steel and
none of them does. The other three Steel products are Dynomax Ultra Flo singles, and
they appear under Steel only. So the Steel filter's 7 is four products that are also
Aluminized plus three that are not.

**Two products are served twice inside the Stainless Steel listing.** Each appears at
the end of one page and again at the top of the next:

- a Corsa Performance Sport dual — position 30 of `Showing 301-330`, position 1 of
  `Showing 331-360`
- an AFE Gemini XV dual — position 30 of `Showing 361-390`, position 1 of
  `Showing 391-420`

That is page-boundary overspill, the same shape a shopper sees in any paginated grid,
and it accounts for two of the six.

**Six extra matches, six accounted for:** 4 double-tagged + 2 double-served. The union
across the three options is 830 distinct products.

### The two that are on no material at all

830 is still two short of 832. Those two are not missing from the walk — they are
products with no material value, and the way to see them is to walk a facet that does
reach everything.

Walking the Exhaust Loudness filter — all 30 pages of it — returns 827 distinct exhaust
products. Compare the two sets:

| Facet | Products it returns | Of the 832 it misses |
|---|---|---|
| Exhaust Loudness | 827 | 5 |
| Exhaust Material | 830 | 2 |
| **Either** | **832** | **0** |

The two facets miss disjoint products and their union is the whole subcategory. Set
against each other:

- **2 products have a loudness but no material.** An American Racing Headers 3-Inch
  Pure Thunder dual (chip **Aggressive**) and a JBA single with chrome tips (chip
  **Moderate**). Both show a loudness chip on the card; neither is returned by any of
  the three material filters.
- **5 products have a material but are returned by no loudness filter.** A PPE dual, a
  Corsa Sport single, a Corsa Sport dual, and two Aluminized Deep-Tone duals.

That second group is worth stating plainly, because it is the visible defect here.
**Those five cards each display a loudness chip — one Aggressive and four Moderate —
and no loudness filter will return them.** Every other card in the exhaust subcategory
that carries a chip is reachable by clicking that chip. These five are the exceptions.

### The material word is on 62 cards out of 830

Here is the part that makes this group different from every other facet in the rail.
Read the seven Steel cards in full, untruncated, and **not one of them contains the
word "Steel", "Stainless", "Aluminized" or even "Material"**. Here is a Steel product's
complete card text:

```
Save Sale (296) Customer Photos (22) Flowmaster American Thunder Dual Exhaust
System with Polished Tips; Middle Side Exit (99-06 5.3L Silverado 1500)
Starting at $513.95 $571.95 Sound Level: Moderate Free Delivery
Get it by Thu, Dec 10 Arrives by Christmas
```

No material. The card tells you the sound level, the price and the delivery date. It
does not tell you what the system is made of, and yet the Material facet files it twice.

That silence is not universal, and the size of the exception matters. Across all 830
distinct products in the walk, **62 name a material in their own product title** — the
ones that read "Stainless Works Turbo Chambered" or "CGS Motorsports Aluminized Single".
The other **768 name no material at all**, and every one of the seven Steel products is
in that group.

| | Products |
|---|---|
| Title names Stainless or Aluminized | 62 |
| Title names no material | 768 |
| **Total distinct products** | **830** |
| — of the 768, filed under Stainless Steel | 629 |
| — of the 768, filed under Aluminized Steel | 136 |
| — of the 768, filed under Steel | 7 |

So the facet's value is legible on 7% of the cards and invisible on the rest. Where a
card does name a material, the facet agrees with it: no product in the walk is filed
under a material its own title contradicts. The problem is not that the classification
is wrong. It is that for 768 products you have no way to check it, and for the seven
Steel products you have no way to see which of the two materials it claims, because the
card is silent and the product is returned by both filters.

Compare Loudness, which prints its value on every single card. You can catch a
loudness filter disagreeing with itself, and this series did. A facet whose value is
usually not on the card cannot be checked that way at all.

### How to use this

1. **Do not read a facet sum above the category total as an error.** It can mean the
   options overlap. Add the pairwise intersections before you conclude anything; on this
   group the entire overage of 6 is two overlaps, not six phantom products.
2. **Check whether the facet prints its value on the card.** Loudness prints it on all
   830. Material is named in only 62 product titles out of 830. A facet you usually
   cannot see on the card is one you have to take on trust.
3. **Treat a facet's count as matches, not products.** Stainless Steel 652 is 652
   matches over 650 distinct products. They are not the same number and the rail only
   shows you one of them.
4. **Expect page-boundary duplicates in any filtered listing.** Two products here
   appear at the bottom of one page and the top of the next. If you are comparing
   counts across filters, count distinct URLs, not cards.
5. **Do not assume two facets cover the category between them.** Loudness and Material
   do — exactly 832, with no gap. That is a fact about this pair on this category and
   nothing more; another pair would miss different products.

### The verdict

**The Exhaust Material facet is not broken; it is measured differently from the rest of
the rail, and its card gives you no way to check it.** Its 836 is the honest sum of
three overlapping sets — 4 products tagged Steel *and* Aluminized Steel, 2 served twice
at page boundaries — over a union of 830 distinct products. Those 830 plus 2 products
that carry no material at all are the 832 the other five exhaust facet groups report.

The measurements that matter: four Flowmaster American Thunder systems returned by both
Steel and Aluminized Steel; two products duplicated across a page boundary inside
Stainless Steel; 830 distinct products reachable by material against 832 in the
subcategory; five products that display a loudness chip and are returned by no loudness
filter; and 768 of 830 cards that name no material at all.

### What this article cannot tell you

**We did not fit, drive or listen to any product here.** Every figure was read from the
category pages on 6 December 2026. Whether a system is actually stainless or aluminized
is not something this article determines; it reports which filter claims it.

**This is one category, not the site.** The 2007-2013 Silverado Exhaust Systems
category, all 29 pages of its three material values. Other categories and other
vehicles were not read, and this says nothing about whether the pattern repeats.

**Which material a product really is, we cannot say.** The card text names no material,
so the facet's own claim is the only evidence in the capture. Where a product is
returned by two material filters, both are on the page's authority and neither is
checked against a specification.

**The two no-material products are counted, not diagnosed.** We can show 830 distinct
products are reachable by material and 832 exist. Whether a material value was never
assigned to those two or was assigned and failed to render, these reads cannot tell.

**The 830 is what one walk reached, and this listing does not hold still.** Every set
figure here — 830 distinct products, the six overage, the 62 titles that name a material
— comes from paging this listing once. That listing turns out to reshuffle products
across page boundaries between loads, so a union assembled by paging is a sample of the
832, not a census of them. Article 112 measured the movement directly and found six of
twelve repeat reads of the same URL serving a different set. The arithmetic here is
unaffected — the 836 really is the sum of the three option counts, and the overage really
is four double-tagged plus two double-served — but the specific membership of that 830
is a property of this walk on this day.

**We are describing what the page does, not why.** Whether the classifications are
entered by hand, inherited from a supplier feed, or generated is not something these
reads can show, and we make no claim about it.

## Sources

Every count, chip and material label above was read from americantrucks.com's own
2007-2013 Chevy Silverado Exhaust Systems category on **6 December 2026**, at
[silverado-exhaust-systems-2007.html](https://www.americantrucks.com/silverado-exhaust-systems-2007.html),
its three material-filter URLs (`?ta$189=Stainless%20Steel`,
`?ta$189=Aluminized%20Steel`, `?ta$189=Steel`, with `&page=N` for each following page),
and its three loudness-filter URLs (`?ta$400=Mild`, `?ta$400=Aggressive`,
`?ta$400=Moderate`) for the set comparison.

The rail's counts and every page of the three material walks are stored in
`content/data/silverado-exhaust-material-2026-12-06.json`; the untruncated re-read of the
seven Steel cards and the four Stainless pages is in
`content/data/silverado-exhaust-material-full-2026-12-06.json`; the loudness walk it is
compared against is `content/data/silverado-exhaust-loudness-2026-12-06.json`. Every
figure in this article is recomputed from those files by
`content/data/count-silverado-exhaust-material-2026-12-06.py`.

No figure in this article was supplied by a retailer. No product, count or material
label was invented; all are as displayed on the pages.

**Correction, 6 December 2026.** The opening paragraph of this article originally said
"seven exhaust facets each add up to 832." That figure was carried over from an earlier
reading rather than measured, and it is wrong. Article 111 walked the category's full
filter rail — all 101 facet nodes across ten headings — and found that **five** facet
groups partition the exhaust subcategory cleanly to 832: Exhaust System Type, Exhaust Tip
Finish, Exhaust Tubing Diameter, Exhaust Tip Outlet Style and Exhaust Exit Location. The
other facet groups do not, each for its own reason, and that rail read is stored in
`content/data/silverado-exhaust-rail-2026-12-06.json`. The correction changes nothing
else here: the Material group's 836, its 830 distinct products, the four double-tagged
and two double-served products, and the two products carrying no material at all are all
as measured, and article 111 re-confirms them.
