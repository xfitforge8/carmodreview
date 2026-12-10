---
title:
  en: "Thirteen Fuel Injectors, Four Ways of Stating Flow, and Three That State None"
seo_title:
  en: "Fuel Injector Flow Rate Units: lb/hr vs cc/min, and Which Listings Omit It"
seo_desc:
  en: "Thirteen injectors from $29.75 to $402.99 each. Five publish both lb/hr and cc/min, four publish cc/min only, one publishes lb/hr only, three publish nothing. How to compare them."
slug: fuel-injector-flow-rate-units-guide
key_fact:
  en: "**Summit publishes fuel injector flow rate in two separate spec fields, and the shelf splits four ways.** Five of thirteen listings fill in both lb/hr and cc/min, four fill in cc/min only, one fills in lb/hr only, and three fill in neither — including two ACDelco listings and a $402.99 Standard Motor Products injector. Every listing that publishes both converts at 10.5 cc/min per lb/hr."
fun_fact:
  en: "**Injector Dynamics names its injectors after a flow rate it then publishes differently.** The ID1050x is advertised at 1,065.0cc/min and the ID1300x at 1,335.0cc/min, so both are named below the number in their own spec block. Neither listing publishes the lb/hr figure that would round them back to the model name."
category: Engine
vehicle: truck
vehicle_also: [suv, any]
status: published
published: 2026-11-20
last_updated: 2026-11-20
---

# Thirteen Fuel Injectors, Four Ways of Stating Flow, and Three That State None

## EN

**Thirteen fuel injectors, $29.75 to $402.99 per injector, and the single number
you need to compare them is published in four different ways across the shelf.**

Flow rate is the whole specification. Everything else — connector style, body
height, impedance — exists to tell you whether a given injector will physically
plug in. Flow rate tells you whether it will fuel the engine you have.

**Every figure below was read from the product spec block on 20 November 2026.
Prices move; spec fields change less.**

### Thirteen listings, every published field

| Part | Line | Price | Rating | Sold as | lb/hr | cc/min | Impedance | Plug style |
|---|---|---|---|---|---|---|---|---|
| ACDelco 12742701 | GM Genuine | $77.99 | 5.0 (4) | individually | — | — | — | — |
| ACDelco 12576341 | Replacement | $70.99 | 4.75 (14) | individually | — | 441.0 | — | USCAR |
| ACDelco 19420334 | GM Genuine | $83.99 | 5.0 (2) | individually | — | — | — | — |
| Standard FJ504 | Standard Motor | $402.99 | 4.25 (44) | individually | — | — | — | — |
| Holley 522-108X | Terminator X | $448.95 | 3.0 (7) | set of 8 | 100 | 1,050.0 | 12.2 Ω | USCAR |
| Trick Flow TFS-8914080 | Flow Matched | $629.99 | none yet | set of 8 | 80 | 840.0 | 10.0 Ω | USCAR |
| ACCEL 150824 | ACCEL | $583.95 | 4.75 (73) | set of 8 | 24 | 252.0 | 14.5 Ω | Jetronic/Minitimer |
| Ford M-9593-LU24A | High-Flow | $237.99 | 4.75 (19) | set of 8 | 24 | — | 11-18 Ω | USCAR |
| DeatschWerks 16U-00-0065-8 | DW | $519.99 | 4.75 (6) | set of 8 | — | 700.0 | 12.4 Ω | USCAR |
| DeatschWerks 16U-LS-1000-8 | DW | $799.99 | none yet | set of 8 | 95 | 1,000.0 | — | — |
| DeatschWerks 35U-01-0044-8 | DW | $449.99 | 4.5 (6) | set of 8 | 44 | 460.0 | 12.5 Ω | USCAR |
| ID 1050.34.14.15.8 | ID1050x | $1,182.99 | 5.0 (4) | set of 8 | — | 1,065.0 | — | USCAR |
| ID 1300.34.14.15.8 | ID1300x | $2,060.52 | none yet | set of 8 | — | 1,335.0 | — | USCAR |

Read the two flow columns top to bottom. Three of the first four rows — every
ACDelco and the most expensive single injector on the shelf — have nothing in
either one. That is not a rendering glitch. Those listings genuinely publish no
flow rate.

### The unit that is not a unit

Five listings publish both columns:

| Part | lb/hr | cc/min | Ratio |
|---|---|---|---|
| Holley 522-108X | 100 | 1,050.0 | 10.500 |
| Trick Flow TFS-8914080 | 80 | 840.0 | 10.500 |
| ACCEL 150824 | 24 | 252.0 | 10.500 |
| DeatschWerks 16U-LS-1000-8 | 95 | 1,000.0 | 10.526 |
| DeatschWerks 35U-01-0044-8 | 44 | 460.0 | 10.455 |

Three of them divide out to exactly 10.5. The two DeatschWerks listings land on
either side of it, at 10.526 and 10.455, because both underlying numbers are
rounded — 95 lb/hr and 1,000 cc/min are each a round number, and the true figure
is almost certainly near 997 cc/min. **Treat 10.5 cc/min per lb/hr as the
conversion this shelf is using** and you can put any two listings on the same
scale in your head.

The reason a single constant works is that both units measure the same thing.
Petrol is about 6.1 lb per gallon, and a gallon is 3,785 cc, so a pound is
roughly 620 cc. A flow of 1 lb/hr is 1/60 of that per minute: about 10.3 cc/min.
The 10.5 here reflects the slightly lower density these listings use. **lb/hr and
cc/min are the same measurement in different clothes, so a listing that publishes
neither is telling you nothing at all.**

### The model name is a third convention

Injector Dynamics publishes cc/min only, and the number does not match the name.

The ID1050x is advertised at **1,065.0cc/min**. The ID1300x is advertised at
**1,335.0cc/min**. Both are named below the figure in their own spec block, by
15 and 35 cc/min respectively. Run the 10.5 constant backwards and 1,065 cc/min
is about 101 lb/hr, while the name says 1050.

This is not a mistake in the listing so much as a third naming convention. The
model number is a family label measured under one set of test conditions; the
spec field is measured under another, typically at a different pressure. The
practical consequence is that **you cannot sort injectors by their part number
and expect the order to hold.**

### Three listings publish nothing

The two ACDelco GM Genuine injectors and the Standard Motor Products FJ504 fill
in no flow field at all. All three are OEM-replacement parts, and OEM replacement
parts are sold by application rather than by specification — the buyer is
replacing a failed injector on a stock engine, and the stock calibration already
knows what the flow rate is.

That is a defensible way to sell a replacement part. It becomes a problem the
moment you are not doing a like-for-like swap. **If you are changing an intake,
adding boost, or swapping a cam, an injector with no published flow rate cannot
be sized against anything.**

Standard's FJ504 is the sharpest example: **$402.99 for one injector** with no
flow rate, no impedance and no plug style published, in a shelf where an
eight-pack of USCAR injectors with all three fields starts at $237.99.

### What the set-of-eight pricing actually costs

Nine of the thirteen are sold as a set of eight, so the sticker price is not
comparable to the individual listings until you divide.

| Part | Set price | Per injector |
|---|---|---|
| Ford M-9593-LU24A | $237.99 | $29.75 |
| Holley 522-108X | $448.95 | $56.12 |
| DeatschWerks 35U-01-0044-8 | $449.99 | $56.25 |
| DeatschWerks 16U-00-0065-8 | $519.99 | $65.00 |
| ACCEL 150824 | $583.95 | $72.99 |
| Trick Flow TFS-8914080 | $629.99 | $78.75 |
| DeatschWerks 16U-LS-1000-8 | $799.99 | $100.00 |
| ID 1050.34.14.15.8 | $1,182.99 | $147.87 |
| ID 1300.34.14.15.8 | $2,060.52 | $257.56 |

Per injector the shelf runs **$29.75 to $402.99, a spread of 13.5×.**

**Two listings both publish 24 lb/hr and differ by 2.45×.** The Ford
M-9593-LU24A is $29.75 per injector; the ACCEL 150824 is $72.99. Both are sold
as a set of eight and both state the same flow. What separates them is
everything the flow rate does not cover: the ACCEL is an EV1 body at 2.85 in.
overall with a Jetronic/Minitimer connector, while the Ford is an EV6/Pico body
its own Notes field calls a long length style. They do not plug into the same
rail. The price difference is buying a connector, not a flow rate.

### Impedance is the field that decides whether the ECU can drive it

Six listings publish impedance, and the range is narrow enough that it matters:

- Trick Flow TFS-8914080 — **10.0 Ω**
- Ford M-9593-LU24A — **11-18 Ω** (a range, not a number)
- Holley 522-108X — **12.2 Ω**
- DeatschWerks 16U-00-0065-8 — **12.4 Ω**
- DeatschWerks 35U-01-0044-8 — **12.5 Ω**
- ACCEL 150824 — **14.5 Ω**

All six are high-impedance and all six are in the same band, which is what you
want from a shelf aimed at factory ECUs. Holley, Trick Flow and ACCEL all carry
a **Driver Type: 12V saturated circuit** field alongside the impedance, which is
the field that actually tells you the injector is meant for a saturated driver
rather than a peak-and-hold one.

Ford's listing is the odd one — **11-18 Ω is a spread of seven ohms**, wide
enough that you would not want to pick matching injectors from it. Every other
listing that publishes impedance publishes a single figure: three DeatschWerks
listings, Holley, Trick Flow and ACCEL. The OEM-style Ford part is the only one
on the shelf that gives a range.

### Height is published in two different ways

Four listings publish both an **Overall Height** and a **Seat to Seat Height**,
and the two are never equal:

| Part | Overall | Seat to seat | Difference |
|---|---|---|---|
| ID 1050.34.14.15.8 | 1.69 in. | 1.319 in. | 0.371 in. |
| ID 1300.34.14.15.8 | 1.65 in. | 1.311 in. | 0.339 in. |
| Holley 522-108X | 1.85 in. | 1.421 in. | 0.429 in. |
| ACCEL 150824 | 2.85 in. | 2.390 in. | 0.460 in. |

Overall height includes the connector and the O-ring bosses. Seat-to-seat is the
distance between the two sealing surfaces, which is the dimension that has to
match your rail and manifold spacing. **If a listing publishes only one of them,
it is the wrong one to cut a rail spacer from** — and three of the six publish
both so you can compare directly.

ACCEL's 2.85 in. overall is the tallest on the shelf, about an inch and a
sixteenth taller than the ID1300x. In an engine bay with a tight rail, that
difference is the whole fitment question.

### O-rings, harnesses and the quantity field

Every listing with an **O-Rings Included** field reads `Yes`, and **Wiring
Harness Included: No** appears on all thirteen. If your factory connectors do
not match the injector's plug style, that adapter is a separate purchase.
**Remanufactured: No** on all thirteen as well.

DeatschWerks' 16U-LS-1000-8 Notes field is the only one that mentions what is in
the box beyond the injectors — *"Injectors include spacers, pig tails and
o-rings."* It is the only listing that covers the harness problem without a
separate order, and the reason to read Notes even when every spec field is full.

### What to do with the number

**Find the flow rate first, convert everything to cc/min, then read the rest.**
The 10.5 ratio gets you there in one step. A listing with neither field is a
listing you cannot compare to anything.

Then check plug style, impedance and seat-to-seat height, in that order. Flow
rate tells you whether the injector is big enough; those three tell you whether
it will physically work. And check the quantity — a set of eight at $448.95 and
a single injector at $402.99 are not the same purchase, though the sticker
prices are laid out as though they were.

### Which set to buy

Thirteen listings, and only nine of them publish enough to compare at all.

- **An eight-injector set for a mild build, cheapest defensible:** the **Ford
  M-9593-LU24A at $237.99 — $29.75 per injector** — at **24 lb/hr**, with an
  **11-18 Ω** impedance published as a range and a USCAR plug. It is the lowest
  per-injector price of the nine sets by nearly half.
- **The best-documented set at a mid price:** the **ACCEL 150824 at $583.95 —
  $72.99 each** — publishes **both units (24 lb/hr and 252.0 cc/min),
  14.5 Ω impedance and a Jetronic/Minitimer plug**. It is also one of the most
  reviewed parts here at **4.75 from 73 reviews**. If you want the part whose
  listing answers the most questions, this is it.
- **High flow with both units stated:** the **DeatschWerks 35U-01-0044-8 at
  $449.99 — $56.25 each — at 44 lb/hr and 460.0 cc/min, 12.5 Ω, USCAR**. It is
  the cheapest listing here that publishes flow in both conventions.
- **Top of the range, if you need the flow:** the **ID 1300.34.14.15.8 at
  $2,060.52 — $257.56 per injector** — at **1,335 cc/min**, with no impedance
  field and no reviews. The **ID 1050x at $1,182.99 — $147.87 each** is the
  cheaper of the two and carries **5.0 from 4 reviews**.
- **What to skip:** the three listings that publish no flow figure at all — the
  **ACDelco 12742701 at $77.99**, the **ACDelco 19420334 at $83.99** and the
  **Standard FJ504 at $402.99**. A single injector at $402.99 with no lb/hr, no
  cc/min and no impedance is not comparable to anything on this page, and the
  sticker makes it look like it is.

### What we could not verify

**No flow rate was measured.** Every lb/hr and cc/min figure above is the
listing's published value, and the 10.5 conversion ratio is the sellers' own
arithmetic — not a bench test. Whether any of these injectors flows what its
listing claims is not something this page established.

**Impedance is missing on four listings**, including both ID sets and the
DeatschWerks 16U-LS-1000-8. That is the field that decides whether a given ECU
can drive the injector, so for those four the answer to "will this work on my
car" is not on the page.

**No dead time, latency or coil inductance** is published anywhere here, which
are the numbers a proper injector characterisation needs.

**No horsepower support figure.** No listing states what power level its flow
rate supports, and this page has not converted cc/min into horsepower — the
fuel pressure and duty cycle that conversion depends on are not given.

**Seat-to-seat height is not published on nine of the thirteen**, so the height
comparison in this article covers four parts, not the shelf.

Prices and spec fields were read on 20 November 2026 and were not re-read for
this section.

### Does any of this touch California emissions law?

Fuel injectors are emissions-related parts under California law, and this shelf
is where the distinction becomes concrete. None of the thirteen listings carries
a CARB Executive Order number in its spec block, and Summit's own copy describes
the Holley and Trick Flow parts as terminator and flow-matched performance
injectors rather than as emissions-compliant replacements.

**A change in injector flow rate changes the fuel the engine delivers, and on a
California-registered vehicle that is the kind of modification a smog referee
will ask about.** A like-for-like OEM replacement — the ACDelco and Standard
listings, which are sold by application — does not change the calibration. An
upgrade to a larger injector does, and unless a specific Executive Order covers
the combination you are building, the part is not legal for street use in
California.

"Restricted" does not appear on these listings, and if it did it would mean
shipping, not emissions. The Prop 65 warning that appears on many Summit pages
is a separate chemical-exposure notice and says nothing about smog legality
either way.

## Sources

Prices, ratings, review counts, part numbers and every specification field quoted in the tables above were read live from the **Summit Racing** catalog for fuel injector listings on **20 November 2026**.

- **Summit Racing**, `summitracing.com/search/part-type/fuel-injectors` — each figure is the listing's own field, recorded as it displayed on that date. Prices and stock move; specification fields change far less often.

**No injector was flowed or fitted. Every flow figure is the listing's own, in whichever unit that listing chose — which is the entire problem the article describes.**
