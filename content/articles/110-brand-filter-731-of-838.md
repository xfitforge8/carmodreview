---
title:
  en: "Thirty Brands, 731 Products, and 107 the Brand Filter Cannot Show You"
slug: brand-filter-731-of-838
category: Exhaust
vehicle: truck
status: published
published: 2026-12-06
last_updated: 2026-12-06
---

# Thirty Brands, 731 Products, and 107 the Brand Filter Cannot Show You

## EN

**The Brand filter on the 2007-2013 Silverado Exhaust Systems category lists thirty
brands. Their counts add up to 731. The category holds 838 products.** One hundred and
seven products are in the listing and under no brand in the filter.

That is not a rendering fault. The filter's brand list is complete, its counts are
accurate, and an unknown brand name does not quietly return those missing products. What
the 107 actually are is the more interesting answer, and this article measures it rather
than guessing: **106 of the 827 exhaust products in this category name no brand at
all**, and one more is the arithmetic between two listings that disagree about how many
products exist.

### What was read

The 2007-2013 Chevy Silverado Exhaust Systems category at americantrucks.com, on
**6 December 2026**: the rail's Brand group as the page renders it, the group's own
`Show 22 More` expander, and seven brand URLs opened one at a time — two brands the rail
lists, three brands it does not, an empty brand filter, and the unfiltered category as a
control. Every read waited for `readyState` complete and a resolved link on every card.

The card text of all 827 distinct exhaust products comes from the same category's three
loudness filters, walked to their last page, which is how each product's own product name
was read.

### The brand group is rendered twice

The Brand group contains **60 option nodes carrying 30 brand names**. The first thirty and
the second thirty are the same list, in the same order, with the same counts and the same
filter URLs. The second block is hidden.

| | |
|---|---|
| Option nodes in the group | 60 |
| Distinct brand names | 30 |
| Brands visible without expanding | 8 |
| Revealed by `Show 22 More` | 22 |
| Sum of all 60 node counts | 1462 |
| Sum of the 30 brands, once each | **731** |

The 1462 is worth stating plainly because it is the number a naive read produces: it is
exactly double 731, and it is not a count of anything. Any tool that walks the rail's
`li.facet` nodes and adds up their counts will get 1462 here and conclude the filter
overcounts the category by 624 products. It does not. It renders every brand twice.

### The thirty brands, and where they stop

Here they are in the order their counts rank them, with how much of the category's 731
each one holds:

| Brand | Products |
|---|---|
| AFE | 108 |
| Borla | 102 |
| MBRP | 89 |
| Flowmaster | 70 |
| Magnaflow | 56 |
| Corsa Performance | 46 |
| MPI Exhaust Technologies | 39 |
| CGS Motorsports | 38 |
| PPE | 24 |
| Stainless Works | 21 |
| C&L | 19 |
| Dynomax | 18 |
| Carven Exhaust | 17 |
| BRExhaust | 15 |
| JBA | 14 |
| AWE | 13 |
| Rough Country | 7 |
| GM | 5 |
| XForce | 5 |
| MRT | 4 |
| Vance & Hines | 4 |
| Pypes | 3 |
| American Racing Headers | 2 |
| Bold Performance | 2 |
| Holley | 2 |
| K&N | 2 |
| Texas Speed & Performance | 2 |
| dB Performance by Corsa | 2 |
| Bigboz Exhaust | 1 |
| Xforce | 1 |
| **Sum** | **731** |

The concentration is steep. **The top five brands carry 425 of the 731 products, 58% of
everything the filter can show.** The top ten carry 593, or 81%. At the other end, eight
brands hold one or two products each — Bigboz Exhaust and the lowercase `Xforce` have
exactly one apiece.

### XForce and Xforce are the same six products

Look at rows 19 and 30 in that table. The rail carries **XForce with 5** and **Xforce with
1** as separate brands, pointing at different filter URLs.

Open both:

```
Brand=XForce   →  Showing 1-6 of 6 Exhaust Systems
Brand=Xforce   →  Showing 1-6 of 6 Exhaust Systems
```

Both return the same six products. The split is not a split. One product's name is
capitalised `Xforce Workhorse Series Dual` on the card and the other five are `XForce` —
the other Workhorse in the set, the Single, is spelled with the capital — and the rail
has created a second brand to hold that one card. **5 + 1 = 6, and six is what either URL
gives you.**

That is a small, clean example of a rail treating a product's spelling as a taxonomy.

### The 107 that are in no brand

So 731 products have a brand. Seven more are the XForce double-count, which is to say
that double-counting is already inside the 731 and is not what the gap is made of. The
gap is the products the catalog never branded.

Take each of the 827 distinct exhaust products, read the product name off its own card,
and ask whether it names one of the thirty brands:

| | Products |
|---|---|
| Card names one of the 30 brands | 721 |
| Card names none of them | **106** |
| **Distinct exhaust products** | **827** |

**One hundred and six products have no brand in their name.** They are not obscure. Here
is what they are called:

```
2.50-Inch Aluminized Dual Exhaust System with HVS Welded Muffler; Middle Side Exit
3.50-Inch Stainless Single Exhaust System with HVS Welded Muffer; Side Exit
Aluminized Deep-Tone Dual Exhaust System with Stainless Angle Tips; Rear Exit
Stainless Deep-Tone Dual Exhaust System with Stainless Angle Tips; Rear Exit
Mach 40 Dual Exhaust System with Black Tips; Side Exit
Mach 44 Dual Exhaust System with Polished Tips; Side Exit
Dual Exhaust System with Polished Tips; Rear Exit
Single Exhaust System; Side Exit
```

Thirty-six distinct names across 106 products. They are store-brand and unbranded
systems — a diameter, a material, a muffler and an exit location, with no manufacturer in
the name. A brand filter cannot show you a product that has no brand, and the rail is
honest about it: those 106 simply are not in the list.

### What an unknown brand does

The natural next question is whether the store quietly serves those 106 when you filter
by a brand it does not list. It does not, and the way it fails is worth knowing.

Three brand URLs, one at a time:

| Filter URL | Result | Cards |
|---|---|---|
| `Brand=Borla` (listed) | `Showing 1-30 of 102 Exhaust Systems` | 30 |
| `Brand=Corsa%20Performance` (listed) | `Showing 1-30 of 46 Exhaust Systems` | 30 |
| `Brand=Xforce` (listed) | `Showing 1-6 of 6 Exhaust Systems` | 6 |
| `Brand=TOTALFLOW` (not listed) | *no counter at all* | **8** |
| `Brand=Magnaflo` (not listed, typo) | *no counter at all* | **8** |
| `Brand=` (empty) | `Showing 1-30 of 838 Exhaust Systems` | 30 |

**An unrecognised brand returns eight cards and no `Showing` line.** Eight is the count
of a fallback grid, not a result set — and the products in it are not exhaust systems.
They are whatever the page has to hand: a cold air intake, a throttle body spacer, a set
of LED tail lights, a tuner. The grid carries the same `image_grid results` class as a
real result grid, which is why a scraper that counts `li.product_container` nodes will
report eight products for a brand that does not exist.

A listed brand always carries a counter. An unmatched one never does. That absence is
the only signal on the page that the filter failed, and it is the signal worth checking
before you trust any brand count you have collected.

Note also the last row: `Brand=` with nothing after it is not a failed filter. It is the
unfiltered category, all 838, with a full counter. An empty parameter is the absence of a
filter; a wrong name is a filter that matched nothing.

### How to use this

1. **Never sum the rail's option nodes.** This group renders every brand twice. Summing
   all sixty gives 1462, which is double the truth and looks like a 624-product
   overcount. Deduplicate by brand name before adding.
2. **Check for a brand count with no counter.** If a brand URL comes back with cards but
   no `Showing x-y of z` line, the filter matched nothing and you are looking at a
   fallback grid. Do not record those products as that brand's.
3. **Expect unbranded products in any catalog this large.** 106 of 827 exhaust products
   here have no manufacturer in the name. A brand facet will always omit them, and that
   is a property of the catalog, not a defect in the filter.
4. **Treat a one-product brand as a spelling question first.** Two of this rail's thirty
   brands hold a single product, and one of them exists only because a card capitalised
   its brand differently.
5. **Do not read 838 − 731 as missing data.** The difference is 107, of which 106 are
   demonstrably unbranded products. The remaining one is the arithmetic between two
   listings that disagree — the category counter and the exhaust-product count — not a
   third kind of gap.

### The verdict

**The Brand facet is complete and its 731 is accurate, and it still cannot show you 107
of the 838 products in its own category.** The list holds thirty brands rendered twice,
summing to 731; 106 of the 827 exhaust products carry no brand in their product name and
appear under no brand at all; and the thirty-first row of that list is a second `Xforce`
created to hold one card whose spelling differs from the other five.

The measurements that matter: 60 option nodes for 30 brands; 1462 as the naive sum and
731 as the true one; 425 of 731 products in the top five brands and 8 brands holding one
or two; both `Brand=XForce` URLs returning the same six products; 106 unbranded products
across 36 distinct names; and an unrecognised brand returning eight non-exhaust cards
with no counter.

### What this article cannot tell you

**We did not fit, drive or listen to any product here.** Every figure was read from the
category pages on 6 December 2026. Whether any of these systems is worth buying is not
something this article addresses.

**This is one category, not the site.** The 2007-2013 Silverado Exhaust Systems category
and its Brand facet. Other categories, other vehicles and other facets were not read, and
this says nothing about whether the same doubling appears elsewhere.

**"No brand in the name" is not "no manufacturer".** We measured whether a product's own
card names one of the thirty listed brands. A product could be made by a listed
manufacturer and still be sold under a name that never mentions them; these reads cannot
separate the two, and the count is of names, not factories.

**The fallback grid's contents are not characterised.** We show that an unmatched brand
serves eight cards with no counter and that the cards are not exhaust systems. Which
products appear there, and whether the set is stable between visits, was not measured.

**We are describing what the page does, not why.** Whether the duplicate block exists for
layout, for indexing, or for some reason we cannot see is not something these reads can
show, and we make no claim about it.

## Sources

Every count, brand name, filter result and card name above was read from
americantrucks.com's own 2007-2013 Chevy Silverado Exhaust Systems category on
**6 December 2026**, at
[silverado-exhaust-systems-2007.html](https://www.americantrucks.com/silverado-exhaust-systems-2007.html),
its Brand facet and the `Brand=` filter URLs opened from it, and its three loudness-filter
URLs (`?ta$400=Mild`, `?ta$400=Aggressive`, `?ta$400=Moderate`) for the card names.

The rail's Brand group as rendered, the probe results for listed and unlisted brands, and
the card text of all 827 exhaust products are stored in
`content/data/silverado-exhaust-brand-facet-2026-12-06.json`. Every figure in this
article is recomputed from that file by
`content/data/count-silverado-exhaust-brand-2026-12-06.py`.

No figure in this article was supplied by a retailer. No brand, count, product name or
filter result was invented; all are as displayed on the pages.
