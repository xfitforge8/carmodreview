---
title:
  en: "The Same URL Returns Different Products Each Time You Load It"
slug: same-url-different-products
category: Exhaust
vehicle: truck
status: published
published: 2026-12-06
last_updated: 2026-12-06
---

# The Same URL Returns Different Products Each Time You Load It

## EN

**Load page 19 of AmericanTrucks' 2007-2013 Silverado Exhaust Systems listing four times
and you get four pages of thirty products. Every one of them holds thirty distinct
products and not a single repeat. And they are not the same thirty.**

On **6 December 2026** we loaded four pages of that listing — 18, 19, 22 and 23 — four
times each, sixteen reads in total, and compared each read to the first. **Six of the
twelve repeat reads served a different set of products than the first read of the same
URL.** The overlap ran as low as 25 of 30.

Nothing about the address changed between reads. No filter was clicked, no page was
edited, and every read was held until the grid had fully resolved: thirty cards, thirty
resolved links, zero unresolved, `readyState` complete. This is not a scraping artifact
and it is not a duplicate rendering.

### What was measured

Four pages, four consecutive reads each, on the subcategory-filtered URL:

```
silverado-exhaust-systems-2007.html/f/?Subcategory=Exhaust Systems&page=N
```

| Page | Read 2 | Read 3 | Read 4 |
|---|---|---|---|
| 18 | 30 of 30 | **27 of 30** | 30 of 30 |
| 19 | 30 of 30 | **27 of 30** | **27 of 30** |
| 22 | **25 of 30** | 30 of 30 | 30 of 30 |
| 23 | 30 of 30 | **25 of 30** | **25 of 30** |

Each cell is how many of the thirty products from read 1 also appeared in that read.

Two things are true at once, and they are both important:

- **Every single read is internally clean.** Thirty cards, thirty distinct product URLs,
  no product twice on one page, no unresolved links. Sixteen reads, sixteen clean pages.
- **The pages do not agree with each other.** Reload and between three and five products
  are replaced by three to five others.

### What actually moves

The changes are not noise. They are specific products swapping places across page
boundaries.

Page 18 and page 19 trade the same six products depending on which read you get. In the
27-of-30 state, both pages lose **BRExhaust Direct-Fit Single**, **JBA Single**, and
**MPI Performance Series Dual**, and both gain **HVS 2.50-Inch Stainless Dual**,
**AFE Gemini XV**, and **Borla S-Type Dual**. The identical three leave and the identical
three arrive, on
adjacent pages, in the same read.

Page 22 and page 23 do the same thing with five products. The 25-of-30 state loses five
**HVS aluminized and stainless** systems and gains **four MPI/PPE systems**. Again the
same set moves, again across the boundary between two adjacent pages.

So this is not random reshuffling. There is a pool of products sitting near a page
boundary, and each load decides which page boundary they fall on. The total is stable at
832. The membership of any given page is not.

### Why this matters more than it looks

The obvious use of a listing like this is to page through it and collect what you find.
That is what a shopper does with eighteen tabs, and it is what any comparison or scraped
dataset does. **This listing does not support that use.**

Walk all 28 pages once, collecting each page as you go, and you are not collecting 832
products. You are collecting 28 samples from a process that moves products between pages
between your requests. Our own first walk of this listing did exactly that, and it
returned **832 cards covering only 825 distinct products** — seven products served twice,
because they had moved from a page already read onto a page not yet read.

That 825 is not a property of the category. It is a property of walking it. Two people
walking the same 28 pages correctly on the same day would get two different numbers,
neither of which would be 832.

### What this does and does not invalidate

**It does not invalidate a count read from a single page.** The counter on every page
reads "of 832", and every page serves exactly the thirty cards its own counter announces.
Anything you can read off one page load — the counter, the filter rail's option counts,
the card text in front of you — is as reliable as it ever was.

**It does not invalidate the filter rail.** The rail's per-option counts were read from
one page load, and they are what the site states. Whether an option's *result set* is
stable when you page through it is a separate question, and the honest answer is that
this read did not test it.

**It does invalidate any conclusion drawn from a union across pages.** "These products
are in this category and not in that filter", "this filter returns 827 distinct products",
"the material options cover 830 of the 832" — every one of those is a set assembled by
paging, and on this listing a set assembled by paging is a sample, not a census.

### How to read this listing anyway

1. **Trust the counter, not the pages.** "Showing 1-30 of 832" is a claim the site makes
   about itself and it is consistent on every page load. The thirty products underneath
   are a rotating sample of the 832.
2. **Read a page, not a walk.** If you want to know what is in this category, one load
   gives you thirty honest products. Paging for a complete inventory gives you an
   inventory of your requests, not of the category.
3. **Re-read anything you intend to publish.** Any figure that required visiting more
   than one page should be read twice and compared before it is stated as fact. If the
   two reads disagree, the figure is a sample.
4. **Treat a set that is exactly right as the warning sign.** Our own walk produced 825
   distinct products over 832 cards — a plausible-looking, self-consistent, wrong number.
   It only surfaced because a second read of the same page disagreed with the first.

### What this article cannot tell you

**We did not fit, drive or listen to any product here.** This is a measurement of how the
listing behaves across page loads on one day, not a judgement about any exhaust system.

**We read four pages, not 28.** Pages 18, 19, 22 and 23 were chosen because they are
consecutive pairs straddling the boundaries our earlier walk was wrong about. We did not
measure every page, and we make no claim that pages 1 to 17 behave the same way.

**Sixteen reads is a small sample.** We can show that the instability is real and
reproducible within those sixteen reads. How frequently it occurs across a day, whether
it depends on session or load, and whether it is deliberate or a cache artifact are all
questions this read does not answer, and we do not guess at them.

**This is one listing.** The 2007-2013 Silverado Exhaust Systems category. Other
categories and other vehicles were not read.

**We did not measure what a shopper sees.** Everything here was read by automation
holding the page until its own grid resolved. Whether a person clicking through the same
pages would see the same movement is not something these reads can show.

## Sources

Every read above was taken from americantrucks.com's own 2007-2013 Chevy Silverado Exhaust
Systems listing on **6 December 2026**, at
[silverado-exhaust-systems-2007.html](https://www.americantrucks.com/silverado-exhaust-systems-2007.html),
filtered to the Exhaust Systems subcategory and paged with `&page=N`.

Sixteen reads across four pages are stored in
`content/data/silverado-exhaust-listing-stability-2026-12-06.json`. Every overlap figure
in the table is recomputed from that file by
`content/data/count-silverado-exhaust-listing-stability-2026-12-06.py`.

No figure in this article was supplied by a retailer. No count, product name or page was
invented; all are as displayed on the pages at read time.
