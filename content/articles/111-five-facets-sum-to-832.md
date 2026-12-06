---
title:
  en: "Five Facet Groups Sum to 832. Four Don't, and Each One for a Different Reason."
slug: five-facets-sum-to-832
category: Exhaust
vehicle: truck
status: published
published: 2026-12-06
last_updated: 2026-12-06
---

# Five Facet Groups Sum to 832. Four Don't, and Each One for a Different Reason.

## EN

**The 2007-2013 Silverado Exhaust Systems category holds 838 products. Its filter rail
has ten facet groups with counts. Five of them add up to 832. The other four add up to
nothing usable — and each of the four fails in its own way.**

This article measured the whole rail, every group and every option, on **6 December
2026**. It also walked the pages behind the four that do not reconcile, because a count
that does not add up is only interesting if you know what it is counting instead.

A note on how this started: an earlier article in this series stated as background that
"seven exhaust facets each add up to 832." That was inherited, not measured, and it is
wrong. Five do. The other four are below, and the difference between the five and the
four turns out to be the most useful thing on the page. That article has since been
corrected to say five.

### What was read

The category's filter rail in full — all 101 `li.facet` nodes across ten headings,
read as the page renders them rather than as a scrape of the visible ones. Then, for the
four groups whose totals do not settle at 832, the filtered listings behind them walked
page by page: the three Exhaust Loudness values, the eight Price bands, and the two
Category options.

Every page was stored only after it settled: `readyState` complete, every product card
holding a resolved link, the announced counter matching the page requested, and — for
the facet walks — the counter on the first page matching what the rail had promised for
that option. That last gate matters and it earned its place: an early version of this
capture built the filter URLs wrongly, every walk silently returned the unfiltered 838,
and the gate caught all six before one was recorded.

### The ten groups

Here is the rail, group by group, with what its option counts add up to:

| Facet group | Options | Sum of counts | Against 832 |
|---|---|---|---|
| Exhaust System Type | 3 | 832 | 0 |
| Exhaust Tip Finish | 6 | 832 | 0 |
| Exhaust Tubing Diameter | 6 | 832 | 0 |
| Exhaust Tip Outlet Style | 4 | 832 | 0 |
| Exhaust Exit Location | 6 | 832 | 0 |
| Exhaust Material | 3 | 836 | +4 |
| Category | 2 | 838 | +6 |
| Exhaust Loudness | 3 | 838 | +6 |
| Brand | 60 | 1462 | +630 |
| Price | 8 | 841 | +9 |

**Five groups sum to exactly 832 and nothing needs explaining about any of them.** They
are the ones that partition the exhaust subcategory cleanly: every exhaust product has
one system type, one tip finish, one tubing diameter, one outlet style and one exit
location, and each group's options cover all of them.

That is not true of the other four, and the four do not share a cause.

### Category adds to 838 because it is not one subcategory

The first option in that group is Exhaust Systems, 832. The second is **Power Packs, 6**.
The group is the whole category, not the exhaust subcategory, and 832 + 6 = 838.

The six Power Packs are real products in the listing and they are not exhaust systems.
Here they are, as the Power Packs filter returns them:

```
Corsa Performance DryTech 3D Closed Box Cold Air Intake and 3-Inch Sport Dual Exhaust
Holley Off-Road Performance Package (22-26 5.3L Silverado 1500 w/ Factory Dual Exhaust)
Corsa Performance DryTech 3D Closed Box Cold Air Intake and 3-Inch Sport Dual Exhaust
Holley Off-Road Performance Package (14-18 4.3L, 5.3L Silverado 1500 Double Cab, ...)
AFE Power Pack Stage 3 (14-18 V8 Silverado 1500)
AFE Power Pack Stage 3 (20-26 3.0L Duramax Silverado 1500)
```

Two of the six pair an intake with an exhaust; four are intake-plus-tuner bundles with
no exhaust component in the name at all. **Not one of the six is returned by any of the
three Exhaust Loudness filters** — the overlap is zero — which is the cleanest evidence
that they sit outside the exhaust subcategory: they are in the listing, they are not in
the exhaust facet.

So the 838 is correct and it is answering a different question from the 832. Anyone
comparing a facet total against 838 and expecting a match is comparing two different
populations.

### Loudness adds to 838 for entirely the wrong reason

The loudness group is the one that looks like it should work and does not. Three
options — Moderate 553, Aggressive 186, Mild 99 — and they add to 838, which matches the
listing total exactly.

That match is the trap. Walk all three to their last page and count cards rather than
trusting the rail:

| Loudness option | Rail count | Cards served | Distinct products |
|---|---|---|---|
| Moderate | 553 | 553 | 549 |
| Aggressive | 186 | 186 | 185 |
| Mild | 99 | 99 | 99 |
| **Sum** | **838** | **838** | **827** |

Every option serves exactly the number of cards the rail promised. Nothing is missing.
But **838 cards are only 827 distinct products**: eleven cards are the same product
served twice, at page boundaries, inside the filtered listings.

That accounts for both numbers, and it means the loudness group's 838 is **not the same
838 as the listing's.** The listing's 838 is 832 exhaust products plus 6 Power Packs. The
loudness group's 838 is 827 distinct exhaust products plus 11 duplicate cards, and it
contains none of the six Power Packs — the overlap between that walk and the Power Packs
filter is zero.

Two different populations, same total. **A number that lands on the right value for the
wrong reason is the number most likely to be trusted without being checked**, and the
loudness group is the case where that would matter: five exhaust products are simply not
in it.

### Price adds to 841, and every band serves what it promised

The Price group is the one where the rail is entirely honest and the total is still
wrong. Eight bands, and their counts add to 841 — nine more than the 832 exhaust
products in the category.

Walk every non-empty band to its last page and each one serves exactly the number of
cards the rail promised it. Nothing is short:

| Price band | Rail count | Cards served |
|---|---|---|
| $100.00 & Under | 0 | *a fallback grid, size 8* |
| $100.00 - $200.00 | 1 | 1 |
| $200.00 - $300.00 | 10 | 10 |
| $300.00 - $500.00 | 110 | 110 |
| $500.00 - $750.00 | 230 | 230 |
| $750.00 - $1,000.00 | 148 | 148 |
| $1,000.00 - $1,500.00 | 164 | 164 |
| $1,500.00 & Up | 178 | 178 |
| **Sum** | **841** | **841** |

So the 841 is not a rendering fault. 841 cards are 836 distinct products, and the five
surplus slots have two separate causes:

- **Three products are in two bands at once.** The bands `$750.00 - $1,000.00` and
  `$1,000.00 - $1,500.00` share three AFE Mach Force XP cat-back systems. A price of
  exactly $1,000.00 satisfies both.
- **Two products are served twice inside a single band**, at a page boundary: an AFE
  Vulcan inside `$1,000.00 - $1,500.00`, an AFE Gemini XV inside `$1,500.00 & Up`.

Three plus two is five, and 841 − 5 = 836 distinct products. The bands overlap at their
boundaries exactly where the notation says they do.

That leaves 836 against the listing's 838. **Two products in the category land in no
price band at all** — the band set is not a partition either.

And the zero band is the sharpest thing in this group. `$100.00 & Under` is advertised
at 0, and clicking it returns **eight cards and no `Showing` line.** Those eight cards are
the same eight an unrecognised brand returns — identical, card for card: two cold air
intakes, a throttle body spacer, a set of LED tail lights, an intake scoop, a tuner,
front steering knuckles and one more intake.

That is a fallback grid, and it is the same fallback grid regardless of which filter
failed to match. **The rail's 0 is correct and the page's 8 is not.** A count taken from
the rail is right here; a count taken by walking that page's cards would report eight
$100-and-under exhaust systems, none of which exist in this category.

### How to use this

1. **Do not check a facet total against the listing counter.** The ten groups on this
   rail sum to 832, 836, 838, 841 and 1462. The number a facet sums to tells you what
   population its options partition — not whether the rail is correct.
2. **Treat a sum that matches as the suspicious case.** The loudness group's 838 matches
   the listing exactly, and it arrives there from the wrong products in both directions:
   eleven duplicate cards inflate it, and five exhaust products are missing from it
   entirely. 827 distinct plus eleven duplicates is 838. The agreement is coincidence.
3. **Read the zero options.** `$100.00 & Under` is rendered with a count of 0, so the
   rail is telling you the band is empty before you click it. A facet can offer a filter
   that its own count says is pointless.
4. **Gate every facet walk on its own promised count.** The check that saved this
   capture was comparing each filtered page's counter with the rail's count for that
   option. Without it, a malformed URL returns the full category and looks like a
   perfectly good walk.
5. **Expect neighbouring subcategories inside a facet group.** `Category` is the group
   that admits it, with Power Packs sitting visibly at 6. The other groups do not
   announce when they have done the same thing.

### The verdict

**Five of the ten facet groups on this rail partition the exhaust subcategory exactly,
and the four that do not each fail for a different reason: one is a different
population, one is a coincidence, one is over by three, and one renders its brands
twice.** Only the first of those is obvious from the page.

The measurements that matter: 101 facet nodes across 10 headings; five groups summing to
832; Category at 838 with six Power Packs that no loudness filter returns; Loudness at
838 cards over 827 distinct products with eleven page-boundary duplicates; Price at 841
from seven non-empty bands, the eighth rendered at zero; and Brand at 1462 from 60 nodes
for 30 brands.

### What this article cannot tell you

**We did not fit, drive or listen to any product here.** Every figure was read from the
category pages on 6 December 2026. Whether any of these systems is worth buying is not
something this article addresses.

**This is one category, not the site.** The 2007-2013 Silverado Exhaust Systems category
and its rail. Other categories and vehicles were not read, and this says nothing about
whether the same pattern repeats.

**The four deviant groups are reconciled, not audited.** We show what each sum is
counting instead of 832. Whether the retailer intends any of those behaviours — a
neighbouring subcategory in the group, a zero-count band, a doubled block — is not
something these reads can show.

**The three shared Price products are counted, not priced.** The intersection of the
`$750.00 - $1,000.00` and `$1,000.00 - $1,500.00` band results names three AFE Mach Force
XP cat-backs and shows them in both. That they are priced at exactly $1,000.00 is
inference from the band notation, not a price we read off any card.

**The walked sets are samples, not censuses.** Every distinct-product figure here — 827
in the loudness walk, 836 in the Price bands, the 830 the material walk reaches — was
assembled by paging this listing once. That listing reshuffles products across page
boundaries between loads, which article 112 measured directly: six of twelve repeat reads
of the same URL served a different set, overlaps down to 25 of 30. The walk counts and
every reconciliation built on them are unaffected, because each walk was gated on its own
promised counter and the arithmetic holds over the cards that were actually served. What
does not hold is the implication that a second walk would return the same products.

**We are describing what the page does, not why.** Whether the groups are generated from
one taxonomy or several is not something these reads can show, and we make no claim
about it.

## Sources

Every count, option name and card above was read from americantrucks.com's own
2007-2013 Chevy Silverado Exhaust Systems category on **6 December 2026**, at
[silverado-exhaust-systems-2007.html](https://www.americantrucks.com/silverado-exhaust-systems-2007.html),
its filter rail, and the filtered URLs opened from it.

The rail in full, with every group and option as rendered, and the Price-band walks are
stored in `content/data/silverado-exhaust-rail-2026-12-06.json`. The loudness walk it is
reconciled against, and the six Power Packs, are in
`content/data/silverado-exhaust-loudness-2026-12-06.json`. Every figure in this article
is recomputed from those files by
`content/data/count-silverado-exhaust-rail-2026-12-06.py`.

No figure in this article was supplied by a retailer. No count, option name or product
was invented; all are as displayed on the pages.

## Correction to article 109

Article 109 opened by saying "seven exhaust facets each add up to 832." That figure was
carried over from an earlier reading rather than measured, and the measurement above
shows it is wrong: five exhaust facet groups sum to 832. Article 109's lede and its
verdict now say five, and cite this read. The substance of 109 — the Material group's 836
reconciling to four double-tagged and two double-served products over a union of 830 — is
unaffected and is re-confirmed here by the rail read.
