---
title:
  en: "One Part Number, Two Brands, Seven Dollars Apart"
seo_title:
  en: "Engine Mount Listings Compared: 24 Parts and the Quantity Field"
seo_desc:
  en: "Twenty-four engine mounts from $11.99 to $249.99. Two brands sell part number 2142 at prices $7.00 apart, and the field that changes what a price means is the one nobody reads."
slug: engine-mount-listing-field-guide
key_fact:
  en: "**A bare engine mount bracket and a complete mount with a rubber bushing can carry the identical manufacturer's part number.** Anchor Industries and Classic Performance both list part number 2142 as a complete rubber mount, sold individually, fitting the same front driver and passenger side — at $11.99 and $18.99. That is $7.00 for the same number."
fun_fact:
  en: "**The same part number 2329 is a $14.99 rubber mount at Anchor and a $125.99 polyurethane block mount at UMI Performance — 8.4 times the price.** The number is not a promise that you are comparing like with like."
category: Engine
vehicle: truck
vehicle_also: [suv, sedan, sports-car]
status: published
published: 2026-11-23
last_updated: 2026-11-23
---

# One Part Number, Two Brands, Seven Dollars Apart

## EN

**Twenty-four engine mounts, $11.99 to $249.99, and the thing that decides what the price
means is a field almost nobody reads.** Every listing here publishes a `Quantity` field.
Twelve read `Sold individually.`, eight read `Sold as a pair.` and four read `Sold as a
kit.` The price sits above that line with no per-unit figure beside it, so two mounts
twenty dollars apart can be forty dollars apart per corner, and one of them can be missing
the bushing entirely.

**Every price and every spec value below was read from the product's own spec block and
its own price element on the live Summit Racing listing on 23 November 2026.** Prices
move and stock moves with them. The field structure described here changes far less often.

### The same number, two brands, $7.00 apart

Anchor Industries and Classic Performance both publish a part number **2142**. Read their
listings side by side and they describe the same object almost line for line:

| Field | Anchor Industries 2142 | Classic Performance 2142 |
|---|---|---|
| Price | **$11.99** | **$18.99** |
| Motor Mount Style | Complete mount | Complete mount |
| Attachment style | Bolt-in | Bolt-in |
| Bushing Material | Rubber | Rubber |
| Bushing Color | Black | Black |
| Bracket Included | Yes | Yes |
| Transmission Mount Included | No | No |
| Quantity | Sold individually. | Sold individually. |
| Notes | Fits the front driver and passenger side. | Fits the front driver and passenger side. |

They agree on every field that describes the part itself. Style, attachment, bushing
material, bushing colour, bracket inclusion, transmission-mount inclusion, the unit of sale
and the fitment note are word for word identical. What differs is the brand, the two part
numbers, the price — and the bracket's material and colour, which Classic Performance
publishes as `Steel` and `Black` and Anchor Industries does not publish at all.

So the dearer listing tells you more — an extra $7.00 buys two populated fields and a brand
name, and nothing in either listing establishes that the two objects come off the same
production line. It establishes only that a seller chose the number 2142 twice.

That is the reason to read past the part number. A number is unique within a brand's own
catalogue. It is not unique across a marketplace, and nothing on these pages enforces that
it should be.

### Where the same number is not the same part at all

The 2142 pair is the mild case. The number **2329** appears twice here and the two parts
share almost nothing:

| Field | Anchor Industries 2329 | UMI Performance 2329 |
|---|---|---|
| Price | **$14.99** | **$125.99** |
| Motor Mount Style | Complete mount | Block mount |
| Bushing Material | Rubber | Polyurethane |
| Bracket Included | Yes | Yes |
| Quantity | Sold individually. | **Sold as a pair.** |

That is **8.4 times the price** for a different style, a different bushing material and a
different unit of sale. Neither listing is wrong. They are different products that happen
to share a number, marketed to people solving different problems — a factory replacement
for a worn rubber mount against a performance part that holds the engine more rigidly.

If you shop by part number alone you can land on either one. Two of the three fields that
differ are the ones that decide whether the part is what you want.

### The `Quantity` field is what makes the prices comparable

Twelve of these twenty-four are `Sold individually.` Eight are `Sold as a pair.` Four are
`Sold as a kit.` The price column does not say which. Here is the pair set with the
division done, because the listing does not do it for you:

| Part | Price | Per mount |
|---|---|---|
| Classic Performance CPP5557SMF-SB | $68.99 | **$34.49** |
| Auto Metal Direct W-995 | $79.99 | **$39.99** |
| UMI Performance 2329 | $125.99 | **$62.99** |
| Summit Racing SUM-7731100 | $169.99 | **$85.00** |
| Classic Performance 6372MP-SM | $189.99 | **$95.00** |
| Hinson Motorsports 4050 | $208.99 | **$104.50** |
| Hinson Motorsports 4051 | $208.99 | **$104.50** |
| Summit Racing SUM-7731103 | $249.99 | **$125.00** |

The spread on this table is $34.49 to $125.00 per mount, which is not how it reads at a
glance. Sorted by the listed price the ranking is the same, because every row here happens
to be a pair — but put a pair against a single and the order inverts. The most expensive
single mount in the set is the $46.99 OER bracket. The cheapest pair is $68.99, and it is
two mounts for $34.49 each. **Sort by the price column across mixed quantities and you are
comparing different amounts of hardware.**

The four kit listings — the UMI 90071 at $98.99, the Classic Performance LS1-KU-P at
$159.99, the UMI 4008-B at $170.99 and the QA1 7740-374 at $185.99 — cannot be converted
this way at all. `Sold as a kit.` does not state how many mounts are in the kit or what
else is in the box, and none of the four publishes that count in any other field. **A
price per mount cannot be derived for a kit from what these listings publish.**

### Seven listings do not say what the bushing is made of

`Bushing Material` is the field most people buy on, and it is absent from seven of the
twenty-four:

| Style | Price | Listing |
|---|---|---|
| Motor mount plate | $169.99 | Summit Racing SUM-7731100 |
| Block mount | $249.99 | Summit Racing SUM-7731103 |
| Frame pad | $25.07 | Hooker Clamshell 71221004HKR |
| Block mount | $46.99 | OER 332648 |
| Frame pad | $189.99 | Classic Performance 6372MP-SM |
| Complete mount | $185.99 | QA1 7740-374 |
| Frame pad | $68.99 | Classic Performance CPP5557SMF-SB |

Two of those seven are among the four most expensive parts in the whole set. Paying more
does not buy a populated bushing field.

For the seventeen that do publish it, the values are `Rubber` on eight, `Polyurethane` on
seven, `Steel` on one and `Urethane/Stainless steel` on one. Note the last two: `Steel` is
not a bushing material in the sense the other values use the term, and
`Urethane/Stainless steel` is two materials in one field. The vocabulary is not controlled,
so a value matching does not mean the parts match.

### `Bracket Included: Yes` does not mean the bracket is included

Five listings read `Bracket Included: No`, and four of those five are `Insert` style —
exactly what you would expect, because an insert is the rubber or polyurethane element
that goes into a bracket you already own. The fifth is a `Frame pad` at $79.99.

The trap is the other direction. Seven listings read `Bracket Included: Yes` **and publish
no `Bushing Material`** — including every one of the style values `Motor mount plate`,
`Block mount` and `Frame pad` that appears without a bushing field. A frame pad with a
bracket and no stated bushing is ambiguous on the one question the buyer has: whether the
vibrating element is part of the box or is something you supply.

The Hooker Clamshell listing resolves it in prose rather than in a field. Its `Notes` read
`Does not include insert. Requires use of aftermarket insert.` That is the only listing in
the set where a missing bushing is explained, and it is explained in a free-text field
that no filter searches.

### What this changes about buying one

Four things, in order of how much money they move:

1. **Read `Quantity` before you compare any two prices.** Twelve here are each, eight are
   pairs, four are kits. Halve the pairs before ranking them, and treat the kits as
   unrankable.
2. **Read `Motor Mount Style` before you trust a shared part number.** `Complete mount`,
   `Block mount`, `Insert`, `Frame pad` and `Motor mount plate` describe five different
   objects. Two of them can carry the same number at an 8.4× price difference.
3. **Treat an absent `Bushing Material` as unknown, not as rubber.** Seven listings leave
   it out, and the two most expensive of those are $249.99 and $189.99. An absent field is
   not a cheap part.
4. **Check the `Notes` field for what the structured fields omit.** The one listing that
   explains its own missing insert says so in prose.

None of the twenty-four publishes a durometer, a load rating, a deflection figure or a
torque specification. If you need a hardness number to match a pair, the listing will not
give it to you and this article will not invent one.

### No torque figure is quoted anywhere in this article

Because a tightening torque belongs to the vehicle — the bolt, the thread, the frame
rail — and not to the mount. None of the twenty-four listings publishes one, and no
manufacturer figure was consulted for this piece. Use the vehicle's own service
information.

### Which mount to buy

Twenty-four mounts, five object types and one repeated part number — the decision
is make-or-break on two fields.

- **Replacing a failed factory mount with the same thing:** the **Anchor
  Industries 2142 at $11.99** over the **Classic Performance 2142 at $18.99**.
  Same number, same application, **$7.00** apart, both complete rubber mounts
  sold individually. That is the cheapest defensible purchase in the set.
- **Wanting a polyurethane upgrade:** the **UMI Performance 2329 at $125.99
  for a pair — $62.99 each** — against the **Anchor 2329 at $14.99 for one**,
  a rubber mount. Per mount that is **4.2 times**, not 8.4; the rest of the
  sticker gap is the UMI being sold as a pair. Both are block-versus-rubber
  differences the shared number hides, and the price is the only warning you
  get.
- **Fitting an insert into a bracket you already own:** an `Insert`-style part.
  Four of the five `Bracket Included: No` listings are inserts, which is the
  consistent answer in the set.
- **What to skip:** the two most expensive listings with no `Bushing Material`
  at all — the **Summit SUM-7731103 at $249.99** and the **Classic Performance
  6372MP-SM at $189.99**. Both read `Bracket Included: Yes` and neither says
  what the vibrating element is made of, which is the one question a mount buyer
  has. An absent field is not evidence of a cheap part, and at these prices it
  is the reason to keep reading.
- **Before you order two:** read `Quantity`. Twelve are sold each, eight as
  pairs, four as kits. Halve the pairs before ranking them — the per-mount
  table above runs **$34.49 to $125.00** for exactly that reason — and treat
  the four kits as unrankable, because no quantity note converts them.

### What we could not verify

No. An engine mount is a bracket and a bushing. It holds the engine in the chassis; it has
no part in exhaust routing, fuel metering or evaporative control. None of these twenty-four
listings carries a CARB or Executive Order field, and changing a worn mount for a new one
of any style does not change a vehicle's emissions status.

## Sources

Every price and spec field was read from the product's own page on the live Summit Racing
site on **23 November 2026**, from that listing's spec block and its own price element
rather than from search-result text. The population came from
["engine mount"](https://www.summitracing.com/search?keyword=engine+mount) (**25 product
links** on the first page), and the twenty-four below are the ones whose `Part Type` reads
`Motor Mounts and Inserts`. One listing appeared twice in the search results and is counted
once.

- [Anchor Industries 2142](https://www.summitracing.com/part/anchor-industries/2142/2029933)
  — $11.99, complete mount, rubber, sold individually.
- [Anchor Industries 2282](https://www.summitracing.com/part/anchor-industries/2282/2029984)
  — $11.99, complete mount, rubber, sold individually.
- [Anchor Industries 2329](https://www.summitracing.com/part/anchor-industries/2329/2030016)
  — $14.99, complete mount, rubber, sold individually.
- [Anchor Industries 2292](https://www.summitracing.com/part/anchor-industries/2292/2029993)
  — $15.99, complete mount, rubber, sold individually.
- [Anchor Industries 2285](https://www.summitracing.com/part/anchor-industries/2285/2029987)
  — $16.99, complete mount, rubber, sold individually.
- [Classic Performance 2142](https://www.summitracing.com/part/classic-performance/2142/1596133)
  — $18.99, complete mount, rubber, steel bracket, sold individually.
- [Hooker Clamshell 71221004HKR](https://www.summitracing.com/part/hooker-headers/71221004hkr/3661152)
  — $25.07, frame pad, no bushing field, sold individually, insert not included.
- [Anchor Industries 2257](https://www.summitracing.com/part/anchor-industries/2257/2029968)
  — $25.99, complete mount, rubber, sold individually.
- [Hooker Blackheart 71221014HKR](https://www.summitracing.com/part/hooker-headers/71221014hkr/4385644)
  — $29.44, insert, polyurethane, bracket not included, sold individually.
- [Hooker Blackheart 71221016HKR](https://www.summitracing.com/part/hooker-headers/71221016hkr/4385646)
  — $31.62, insert, polyurethane, bracket not included, sold individually.
- [Anchor Industries 2909](https://www.summitracing.com/part/anchor-industries/2909/2030527)
  — $31.99, complete mount, rubber, sold individually.
- [OER 332648](https://www.summitracing.com/part/oer/332648/1802426)
  — $46.99, block mount, no bushing field, sold individually.
- [Classic Performance CPP5557SMF-SB](https://www.summitracing.com/part/classic-performance/cpp5557smf-sb/3843765)
  — $68.99, frame pad, no bushing field, **sold as a pair**.
- [Auto Metal Direct W-995](https://www.summitracing.com/part/auto-metal-direct/w-995/2333547)
  — $79.99, frame pad, steel bushing, bracket not included, **sold as a pair**.
- [UMI Performance 90071](https://www.summitracing.com/part/umi-performance/90071/7082103)
  — $98.99, complete mount, polyurethane, **sold as a kit**.
- [UMI Performance 2329](https://www.summitracing.com/part/umi-performance/2329/6917927)
  — $125.99, block mount, polyurethane, **sold as a pair**.
- [Classic Performance LS1-KU-P](https://www.summitracing.com/part/classic-performance/ls1-ku-p/2678113)
  — $159.99, block mount, polyurethane, **sold as a kit**.
- [Summit Racing SUM-7731100](https://www.summitracing.com/part/summit-racing/sum-7731100/2838392)
  — $169.99, motor mount plate, no bushing field, **sold as a pair**.
- [UMI Performance 4008-B](https://www.summitracing.com/part/umi-performance/90072/7695748)
  — $170.99, complete mount, polyurethane, **sold as a kit**.
- [QA1 7740-374](https://www.summitracing.com/part/qa1/7740-374/7204961)
  — $185.99, complete mount, no bushing field, **sold as a kit**.
- [Classic Performance 6372MP-SM](https://www.summitracing.com/part/classic-performance/6372mp-sm/3036848)
  — $189.99, frame pad, no bushing field, **sold as a pair**.
- [Hinson Motorsports 4050](https://www.summitracing.com/part/hinson-motorsports-inc/4050/3595768)
  — $208.99, insert, polyurethane, bracket not included, **sold as a pair**.
- [Hinson Motorsports 4051](https://www.summitracing.com/part/hinson-motorsports-inc/4051/3595769)
  — $208.99, insert, urethane/stainless steel, bracket not included, **sold as a pair**.
- [Summit Racing SUM-7731103](https://www.summitracing.com/part/summit-racing/sum-7731103/3057105)
  — $249.99, block mount, no bushing field, **sold as a pair**.

Notes on method:

- **"No bushing field" means the field is absent from the listing,** not that the part has
  no bushing and not that the value was inferred from the style. The column is reported as
  observed across these twenty-four parts.
- **Per-mount figures are the listed price divided by two,** applied only to rows whose
  `Quantity` reads `Sold as a pair.` No division is applied to a kit, because no kit states
  its contents.
- **The 8.4× ratio is $125.99 divided by $14.99** — two sticker prices, both taken the
  same day from the same site on listings sharing a manufacturer's part number. It is
  not a per-mount ratio: the UMI is sold as a pair, the Anchor individually, so the
  like-for-like figure is 4.2×.
- **No claim that twenty-four parts represent the category.** One search page was read;
  this is a sample, and the spreads quoted are the spreads of this sample.
- **No durometer, load rating, deflection or torque figure is published for any part
  here,** and none is quoted in this article.
