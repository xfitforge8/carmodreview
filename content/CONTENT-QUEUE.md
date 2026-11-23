# Content queue — verified demand, 16 Nov 2026

Source: YouTube autocomplete (`suggestqueries.google.com/complete/search?client=youtube&ds=yt`)
pulled from a YouTube page context, plus live view counts read off `ytd-video-renderer`
`innerText` on 16 Nov 2026. Every figure below was read, not estimated.

## Why these topics and not others

The autocomplete data says the exhaust cluster is the biggest verified demand on
this site's subject matter, and that it splits into **sound** intent and **repair**
intent. Those are different articles and should not be merged.

**Sound intent** — people deciding what to do to a working truck:
`silverado 5.3 exhaust`, `muffler delete silverado 5.3`, `straight pipe`,
`borla atak`, `flowmaster 40 / super 10`, `black widow neighbor hater`,
`muffler delete vs straight pipe`, `muffler delete vs resonator delete`.

**Repair intent** — people fixing a noise they did not ask for:
`silverado exhaust flapper valve`, `exhaust rattle`, `exhaust leak sound`,
`exhaust manifold leak`, `exhaust manifold bolt broke`, `exhaust flange stud removal`.

Repair intent is worth flagging: it has less competition than "best exhaust" and
the queries are specific enough to rank for. The flapper valve cluster in
particular has three videos over 100K views about a **free** mod.

## Queue

Truck-exhaust topics (1–5) came first because that is where the deepest autocomplete
cluster was. Scope is not limited to trucks: rows 6–10 are sports cars, family sedans
and enthusiast compacts, chosen on the same evidence and each backed by prices that
were actually read.

| # | Article | Demand evidence | Status |
|---|---|---|---|
| 1 | Muffler delete vs straight pipe | `muffler delete vs straight pipe silverado` — 76K, 30K, and a 325K comparison video; 201K and 208K on adjacent terms | **written** — `25-muffler-delete-vs-straight-pipe.md` |
| 2 | Exhaust flapper valve | `exhaust flapper valve silverado` is the #1 autocomplete for that seed; videos at **214K, 172K, 115K, 58K, 20K** views — all about a $10-or-free mod | **written** — `26-exhaust-flapper-valve-rattle.md` |
| 3 | AFM/DFM disabler | 14-deep autocomplete cluster: `afm disabler silverado`, `5.3`, `6.2`, `reviews`, `sierra`, `tahoe`, `suburban`, `escalade`. Feeds the existing `24-gm-lifter-failure-which-trucks.md` | **written** — `28-afm-dfm-disabler-carb-legal.md` |
| 4 | Do tonneau covers improve MPG | One video at **624K views** (The Fast Lane Truck). Autocomplete variants: `do truck bed covers improve gas mileage`, `truck bed cover gas mileage`, `tonneau cover mpg test` | **written** — `30-tonneau-cover-mpg-test.md` |
| 5 | Cold air intake sound, before/after | `cold air intake sound` is the top autocomplete result for the whole seed; videos at **246K, 109K, 83K, 46K** | **written** — `31-cold-air-intake-sound.md` |
| 6 | Golf GTI cat-back buying guide | **"How To Modify Your Golf GTI \| THE ULTIMATE GUIDE" at 740K views** — the single highest non-truck signal found. Autocomplete: `golf gti exhaust`, `golf gti build`, `golf gti mk7`, `gti tuned mk7`, `gti burble tune`, `mk8 gti tune comparison` | **written** — `27-golf-gti-cat-back-exhaust.md`, plus `29-golf-gti-mk7-vs-mk8-tested.md` |
| 7 | Honda Accord 2.0T exhaust and tune path | `accord 2.0t exhaust`, `accord 2.0t tuned`, `accord 2.0t 0-60`. Two videos: **582K** (vs Audi A4 / Camry TRD) and **155K** (K-Tuner Stage 2) | **written** — `32-accord-2t-exhaust-tune-path.md` |
| 8 | Civic Si bolt-ons and tune | `civic si exhaust`, `civic si build`. **167K** view bolt-ons + tune review; the 17–21 Si sedan cat-back carries **209 reviews**, the most-reviewed fitment-specific exhaust found in this sweep | **written** — `33-civic-si-bolt-ons-tune-order.md` |
| 9 | WRX / STI downpipe before cat-back | Appears across the JDM seeds. The **MAP WRX catted downpipe at $749.99 has 279 reviews** — more than any cat-back in the sweep, which says the demand is power-first on this platform | **written** — `34-wrx-downpipe-before-cat-back.md` |
| 10 | Turbo Miata build order | **266K views** on a turbo Miata build; **115K** on ND2 Miata vs supercharged BRZ. The "verified-price surface is thinner" premise in this row was **wrong and is now corrected**: MAPerformance carries a deep Miata catalog, but it splits cleanly in half — every standalone ECU is NA/NB (1990–2005) and both forced-induction kits are ND (2016+), so no single model year can buy both halves from that shelf | **written** — `39-boosted-miata-build-order.md` |
| 11 | Exhaust manifold leak / broken manifold bolt | Not on the original list — repair intent, which the sweep had not searched. `exhaust manifold leak` videos at **737K, 553K, 413K, 352K, 271K, 186K, 171K**; `broken exhaust manifold bolt` at **2.5M, 2.5M, 773K, 355K, 342K, 167K, 128K**. The 355K is a product review of a single OEM Tools extractor, so the buying intent in this cluster is on the tool, not the manifold | **written** — `35-exhaust-manifold-leak-repair.md` |
| 12 | Transmission shudder: misfire, fluid or converter | The cluster the note below flagged as lower priority, promoted because the price surface turned out to be deep on Summit. `transmission shudder fix` videos at **428K, 419K, 261K, 251K, 233K, 172K, 95K**; `transmission shudder light throttle` adds **288K** (GM low-rpm shudder), **107K** (Ford Escape/Fusion 35mph); `torque converter shudder vs misfire` adds **703K** and **534K**. The diagnosis angle is the one the videos keep missing: they sell an additive before establishing whether the vibration is engine or transmission | **written** — `36-transmission-shudder-fluid-misfire.md` |
| 13 | 3.0 Duramax service: oil, fuel filter, and the diesel sound | `duramax 3.0 oil change / fuel filter change / diesel sound` — a service cluster, not a parts cluster. `diesel sound` splits it: the same traffic that wants a maintenance answer also wants a resonator or exhaust answer on the same engine | **written** — `37-duramax-3l-service-oil-fuel-filter-sound.md` |
| 14 | Bed rack with tonneau cover | 12-deep autocomplete cluster that had been parked as "accessory-fitment": `bed rack with tonneau cover`, `bed rack compatible with tonneau cover`, `rci bed rack tonneau cover adapters`, `bed rack for diamondback tonneau cover`, plus tundra/f150/tacoma/gladiator/maverick/yakima/voodoo/thule combos. Promoted because the fitment answer turned out to be one physical dimension, not a per-truck lookup | **written** — `38-bed-rack-with-tonneau-cover.md` |

### What the bed rack piece cost to source

**The deciding fact was in a `Notes` field, not in a fitment chart.** Elevate's own
listing says the rack *"Works in conjunction with tonneau covers that mount inside
bed rails without overlapping stake hole pockets"* — which is the whole article in
one sentence, because it names the surface rather than a cover brand. Rough
Country's 10204 supplies the negative case in the same field: *"Will not fit 6 ft.
7 in. bed. Will not fit tri-fold bed cover, or Rough Country's hard shell rooftop
tent."* Two exclusions of different kinds in one sentence, and only the second one
is about this topic.

**Same-brand siblings can have opposite mounting styles at a $99.96 spread.** Rough
Country 10204 is $399.99, stake holes, no drilling. 10406 is $499.95, bed rail,
**Drilling Required: Yes**. The cheaper one is the one that rules out the most
common cover type. That inversion is the piece's `fun_fact` and it came straight off
the two spec blocks.

**A populated `Notes` field is the tell for a listing worth reading.** Thule 34000
looks like a $94.95 rack in category search; its `Notes` reads *"Mounting kit for
Toyota Tacomas (without toolbox)"*, its `Part Type` is *"Bed and Ladder Rack
Accessories"* and its accessory type is *"Hardware kit."* Three correct fields, none
of which says rack.

**Unresolved: the Elevate TS Rail.** Elevate's description names it as the adapter
for covers *without* integrated T-slots, sold separately. A Summit search for it on
17 Nov 2026 returned the rack itself and nothing else. The article says the rail
exists and that it was not found in that search, and does not quote a price for it.

### Two extraction traps this cluster re-taught

**Summit part URLs still redirect to unrelated products.** `/part/backrack/30109/6613020`
resolved to a Troy Lee Designs sweatshirt (TLD-731835004). Real hrefs have to come
off the search DOM, not be assembled from a part number.

**The untrusted-content envelope contains square brackets.** A scraper that finds
its JSON payload with `text.index('[')` slices the `[UNTRUSTED_PAGE_CONTENT …]`
prefix instead of the payload and parses nothing. Strip both markers and cut at the
`Tip: this session` trailer first. This one silently returned zero rows for six
Pexels queries before it was spotted.


### What the Duramax piece cost to source, and what it could not get

**Summit's part URL can redirect to a different product.** Five of them did in one
sitting: `wix-filters/57060/1478899` resolved to a WIX 51045, `wix-filters/57060xp/5156181`
to a Rhodes Race Cars shock mount, `acdelco/13539108/7584903` to an AMS Performance
intake, `summit-racing/sum-127001/9479286` to a promo banner, `acdelco/19391402/5410236`
to a United Pacific part. Never copy an item id from a listing that was not re-searched
by keyword first.

**Fitment is checked page by page.** `?page=N` on `/applications` returns 27 rows a page
and up to ~22 pages on a big listing. The rows name Make, Model, Beginning/Ending Year,
Engine Size and Engine Family; the engine-family string (`3.0L/183`) plus a `DURAMAX`
match is the whole verification. That is what separated three real 3.0L filters from
WIX 33481 (school buses), WIX WL10255 (M22 x 1.5, Buick Enclave) and K&N HP-1017
(M22 x 1.5, Alfa Giulia).

**Vehicle-filtered listings break card extractors.** Adding
`/engine/3-0l-183-diesel` to a `/search/department/...` URL does filter correctly, but
the result cards come back empty; parse the `Part Number: ` text blocks instead.

**The dexos D list is the authority, not the bottle.** `gmdexos.com/brands/dexosd/index.html`
carries a supplier and an eleven-digit licence number per entry. Absence is provable by
substring count on the page (`SCHAEF=0 MOTUL=0 LIQUI=0 REDLINE=0`), which is what makes
the "suitable for" argument in the article defensible rather than an accusation.

### What the transmission-shudder piece cost to source, and what it could not get

Summit Racing was the working source again, and the `/search?keyword=` form was the
only one that returned usable cards. Two things are worth carrying forward:

**Fitment is a separate page and it is the one that matters.** Every fluid, filter
and gasket listing carries an `/applications` suffix that returns a "Results Found"
count and the transmission codes. That is how the LubeLocker trap was caught: the
81-review pan gasket returns eight applications naming the Turbo-Hydramatic 250 and
350, while the 6L80 version of the same gasket at the same price returns exactly
one Chevrolet application and has one review. A reader searching "6L80 pan gasket"
lands on the popular one first.

**The two products the top videos name are not on Summit at all.** Lubegard did not
return a single result, and the branded "instant shudder fix" returned one unrelated
Belltech carrier bearing across four searches. The piece names the products it can
verify, says plainly that the video-famous one is not on the retailer checked, and
publishes no price for it. Do not quote it from memory in a later revision.

One more thing worth knowing for the next repair-intent piece: Summit's fitment
counts are per listing, so a single part can legitimately show 2,176 applications
for one fluid and 450 for one gasket. Read the count as "how many vehicles this
listing claims," never as "how many vehicles this part fits."

### Verified non-truck prices (read 16 Nov 2026)

Non-domestic makes are not on AmericanTrucks or AmericanMuscle, so these come from
**maperformance.com**, which is reachable and lists fitment, price and review count on
the card. That store covers VW, Honda, Subaru and Ford, which is enough for rows 6–9.

**Golf GTI cat-back** — search "gti catback", **1,002 indexed results across 21 pages**
(16 Nov 2026). The earlier draft of this file listed 7 systems from the front page of a
different search; that was an incomplete sample and the floors below supersede it.

| Generation | Floor | Ceiling |
|---|---|---|
| MK5 (05–09) | **$386.40** Invidia Q300 | $1,129.99 Borla |
| MK6 (09–14) | **$743.75** Cobb | $1,303.95 APR |
| MK7 (15–17) | **$738.00** Ultimate Racing | $1,528.95 APR w/ front muffler |
| MK7.5 (18–21) | **$833.00** Cobb | $1,394.00 Cobb titanium |
| MK8 (22–) | **$945.00** XForce | $1,684.00 aFe Gemini XV |

Most-reviewed GTI cat-back: **Borla S-Type 140597, $1,014.99, 10 reviews** (MK7).

**Civic Si cat-back** — search "civic si exhaust", 71 results:

| System | Fitment | Price | Reviews |
|---|---|---|---|
| MAPerformance cat-back | 22+ Civic Si | from **$949.99** | 48 |
| MAP cat-back, sedan only | 17–21 Civic Si | from **$999.99** | **209** |
| MAP front pipe | 16–21 Civic X 1.5T | **$349.99** | 46 |
| PRL 3" front pipe | 16–21 Civic 1.5T | **$429.00** | 19 |
| MAP catted downpipe | 16–21 Civic 1.5T | **$599.99** | **85** |
| MAP downpipe | 22+ Civic / Si 1.5T | **$599.99** | 17 |
| Invidia catted 70mm downpipe | 16–21 EX/Touring/Si | **$861.27** | 2 |
| KTuner Flash V2 Touch | multiple Honda/Acura | **$749.00** | 248 |
| Invidia Gemini, Ti burnt tips | 17–21 Civic Si sedan | **$1,163.76** (was $1,799.28) | 56 |
| ARK Performance DT-S | 17–21 Civic Si sedan | **$1,437.84** (was $2,054.05) | 16 |

**Accord 2.0T** — search "accord 2.0t exhaust", 59 results:

| Part | Fitment | Price | Reviews |
|---|---|---|---|
| PRL front pipe hardware kit | multiple Honda/Acura 2.0T | **$31.00** | 1 |
| PRL front pipe upgrade | 18–22 Accord 2.0T | **$429.00** | — |
| PRL charge pipe upgrade | 18–22 Accord 2.0T | **$429.00** | — |
| PRL flex fuel kit | 18–22 Accord 2.0T | **$579.99** | — |
| Thermal R&D cat-back (sale) | 18–22 Accord Sport | **$1,019.99** (list $1,199.99) | 1 |
| MagnaFlow 19393 cat-back | 18–22 Accord 2.0T | **$1,231.00** | — |
| DC Sports exhaust system | 18–22 Accord 2.0T/1.5T | **$1,330.00** (was $1,399.99) | — |
| Borla S-Type cat-back | 18–22 Accord | **$1,338.99** (was $1,499.99) | 1 |
| Remark RK-C4076H-06 cat-back | 18–22 Accord 2.0T | **$1,495.00** | — |
| KTuner Flash V1.2 | multiple Honda/Acura | **$549.00** | — |
| KTuner Flash V2 Touch | multiple Honda/Acura | **$749.00** | 248 |

**WRX / STI** — search "wrx exhaust", 88 results:

| System | Fitment | Price | Reviews |
|---|---|---|---|
| MAPerformance axle-back | 22+ WRX | from **$495.00** | 16 |
| MAPerformance cat-back | 15–21 WRX/STI | from **$999.99** | 69 |
| MAPerformance cat-back | 22+ VB WRX | from **$1,149.00** | 18 |
| Tomei Expreme Ti cat-back | 08–21 WRX sedan, 11–21 STI sedan | **$1,161.00** (was $1,290.00) | — |
| Invidia R400 Gemini quad tip | 15–21 WRX/STI | from **$1,547.01** (35% off) | — |

The WRX also surfaced the highest review count found anywhere in this sweep on a
power part: the **MAP WRX catted downpipe Rev 4 at $749.99 with 279 reviews**. That
matters for article 9's shape — downpipe is the first real power step on a turbo car
and the review volume says people buy it, which is a different article from
"cat-back sound".

**The finding that reshaped article 9 (17 Nov 2026).** COBB's own product page for the
2015–2021 WRX NexGen Stage 2 package states the packages exist because of *"the removal
of Downpipes"*, and a site search for "wrx downpipe" returns **40 results with zero
named downpipe or J-pipe** — COBB still sells downpipes (67 results for the bare term,
first hit a Mitsubishi Evo X part) but not one for the WRX. Meanwhile the Accessport
carries **EO D-660-16 and D-660-43** on the 15–21 part and **seven EOs** on the 22–26
part, and every MAP/Invidia downpipe listing checked carried no CARB text at all. So
the article's thesis is that the tune is the legal first purchase and the downpipe is
the one to think hardest about — not the old "downpipe then cat-back, done" framing.

The number worth noticing across all four, and it is the opposite of what the
"trucks are expensive" instinct predicts. Reading the dollar figures visible on the
first page of each listing and taking the median of those between $200 and $4,000:

| Listing | Median | Sample |
|---|---|---|
| Silverado 1500 exhaust (AmericanTrucks) | **$674.99** | 78 prices |
| GTI exhaust (MAPerformance) | **$1,075.00** | 65 prices |

**The GTI parts are the more expensive ones, by roughly $400 at the median.** The
truck catalog has a lower floor and a lower middle; the German car's aftermarket is
priced higher across the board. Two caveats, and they matter: this is the median of
one page of each listing, not of the whole catalog (2,143 truck items and 80 GTI
results respectively), and MAPerformance is a specialist enthusiast store while
AmericanTrucks is volume retail. Treat the direction as real and the exact figures as
first-page samples.

### Scope note

Rows 6–9 exist because the owner widened scope past trucks ("dont stop digging, it
could be ohter sports car, family sedan" / "and anything"). The constraint that does
not move is the pricing rule: a piece is only writable once fitment, price and review
count have been read on a live listing. Rows 6–9 meet that bar; row 10 does not yet.

Row 11 was not on the original list and is the first repair-intent piece on the site.
It met the bar on Summit Racing, which turned out to be the working source for this
whole cluster: AmericanTrucks' `/search?q=` and `/catalogsearch/result/?q=` both
ignore the query string and return wheels, and Summit's `/search/part-type/<slug>`
endpoint returns "0 results for empty search" for any slug that is not an exact
internal name. The URL form that works is `/search?keyword=<terms>` — that one
returns product cards with part number, price and review count in the card text.


## Verification notes — traps found

**The AKM/disabler CARB split is real and the retailer hides it.** Read 16 Nov 2026
off AmericanTrucks and rangetechnology.com:

| Part | Price | Retailer says | Manufacturer says |
|---|---|---|---|
| Range RA003B | $280.95, 466 rev, 4.8 | nothing about CARB | **NOT LEGAL in California**, Emission Code 7, testing pending |
| Range RA007 | $264.95, 131 rev, 4.7 | EO D-115-32, 2021–2024 | **EO D-115-35**, 50-state, Emission Code 1, 2023–2026 trucks |
| Diablosport Sprint S1000 | $242.95, 15 rev, 4.7 | no CARB/emissions/EPA/smog text at all | not checked |
| Range Pulsar LT (15–18) | $554.95, 18 rev, 4.3 | no emissions text | Edge page makes no CARB claim either |

The EO number on the manufacturer's page and the EO on the retailer's page do not
match for the same part number (D-115-32 vs D-115-35). Always cite the
manufacturer, and tell the reader to check the EO on the box.

**Tonneau MPG — RESOLVED 16 Nov 2026. The 2007 SEMA study was found and read.**
The earlier note said not to repeat the 5.73% / 12% figures until a primary source
was reached. Both are now traceable, and one of them turns out to be much weaker
than the way it is quoted.

The primary document is `agricover.com/downloads/pdf/2007_windtunnel.pdf`,
*"How Tonneau Covers Affect The Coefficient of Drag"*, Megan McKernan, 2007. Text
extracted with the zlib `stream`/`(...)` method already noted below. What it
actually says:

- Tests run **30–31 January 2007** at the **A2 Wind Tunnel**, AeroDyne Wind
  Tunnel LLC, Mooresville, North Carolina. Dr. Richard Mark French of Purdue
  University was the academic participant.
- **Four trucks, thirteen tonneaus**: 2006 F-150 5'5" bed (1 cover), 2005 F-150
  6'5" bed (6 covers), 2006 Dodge Ram 1500 6'5" (3 covers), 2007 GMC Sierra 6'5"
  (3 covers). A dealer-provided 2007 Silverado was **dropped — as a 4-door 4WD it
  exceeded the ~5,800 lb balance limit.** Note that: the truck this site writes
  about most was excluded on weight.
- Cd was **normalised to 1** per truck. Absolute Cd values were deliberately not
  published, because the tunnel wall spacing would have inflated them. Only
  relative percentage change is meaningful here.
- Individual results at 85 mph: F-150 5'5" **5.7%**; Ram folding vinyl 5.0%,
  fiberglass **6.5%**, two-piece hard 5.0%; F-150 6'5" range **4.2% to 7.8%**
  (fiberglass 7.8% best, folding vinyl and retractable 4.2% worst); Sierra roll-up
  vinyl 5.0%, **7.4%**, **7.5%**.
- The headline **5.73% is the mean of those thirteen covers**, stated as *"on
  average, it is safe to say that a tonneau cover will reduce the coefficient of
  drag by 5.73%"*.

**The fuel-economy number is not measured, and the paper says so twice.** Direct
quotes: *"we cannot extract any information on fuel economy from the coefficient
of drag. Determining the effect on fuel efficiency would require knowing the
rolling resistance and drivetrain efficiency."* The 1.8% figure that circulates
is the author's own sketch, not a result: *"Aerodynamicists often say that a 10%
improvement in aerodynamic performance is good for a 2-3% improvement in gas
mileage, based on an EPA road speed of 48 mph. Therefore, an improvement in Cd of
5.73% could account for a 1.8% improvement in gas mileage."* That is a rule of
thumb applied to a rule of thumb. Any article repeating "1.8%" as a finding is
misreading the source. The paper's own conclusion is hedged: covers *"did reduce
drag, which would likely help to improve fuel economy."*

Two further findings from the same paper that are more useful than the headline:

- **Tailgate down is worse, not better.** F-150 5'5" went 1 → **1.001**; F-150
  6'5" improved only **0.8%**; **Sierra got 1.8% worse** (1 → 1.019). The paper
  notes this directly contradicts what owners do hoping for mileage.
- **Fiberglass tops the table but may not win** — the paper warns these *"can weigh
  much more than the soft covers and the result of adding the weight to the truck
  could decrease or even negate any improvement in Cd."* Drag is not the only term.

**The 12% figure is NOT from this study and remains unverified.** Every source
that quotes it — Peragon, covercent, tonneaucovers.me — attributes it to a 1997
Western New England College water-tunnel study. Peragon calls it *"an award-winning
paper written by the engineering students who performed it."* No primary document
was reachable: no title, no author, no archive copy, and archive.org's Western New
England College DTIC hit (`DTIC_ADA241270.pdf`) is about streamwise vorticity on
bluff bodies, not tonneaus. **Do not repeat 12% as a measurement.** The honest line
is that one secondary claim of that size exists and could not be traced.

Also worth citing, and verified only as a secondary description: the 2006
MythBusters test is the *only* one of the three that measured fuel rather than
drag, and it found fuel use *"about the same"* with a cover as without. It is
described consistently by Peragon and by the episode listing, but the episode
itself was not watched, so cite it as reported rather than as measured.

Live figures for the payback maths, all read 16 Nov 2026: AAA national average
regular **$3.8118/gal**; 2023 Silverado 4WD 5.3L **17 MPG combined / 19 highway**
(fueleconomy.gov); the Silverado bed-cover listing carries **622 covers**
(`Showing 1-30 of 622 Bed Covers & Tonneau Covers`).

**The first NHTSA TSB I downloaded was the wrong one.** `MC-10200136-9999.pdf`
is bulletin **21-NA-134**, a Camaro 3.6L squeak from a misaligned flange — not the
flapper. The flapper bulletin is **PIT5404E**, "Squeak Chirp Whistle Rattle Type
Noise From Rear Of Vehicle (Passive Exhaust Valve) Or Buffeting Vibration Drone
Exhaust Tone Change Body Pressure Booming (Afm Exhaust)", dated 11/20/2020,
covering 2014–2017 Silverado 1500, 2015–2017 Suburban and Tahoe. Read it at
`tsbsearch.com/Chevrolet/PIT5404E`. Title and summary verified on 16 Nov 2026.

TSB PDFs have no `pdftotext` on this machine. Extraction that works: inflate the
`stream...endstream` blocks with `zlib`, then pull `(...)` text-show operators.

### What the Miata piece cost to source, and the two premises it broke

**The queue's own premise was wrong.** Row 10 said the verified-price surface for a
Miata was "thinner." It is not thin — it is *split*. Every standalone ECU in the
MAPerformance catalog fits a 1990-2005 NA/NB (MegaSquirt Gen2 in 1994-1995 and
1999-2000, MS3Pro in five bands across 1990-2005, Haltech Elite 750/1500 harness
kits in 1990-1997 and 1998-2005). Both forced-induction kits fit a 2016+ ND
(HKS GT2 $5,310.00, Edelbrock E-Force $6,595.95). There is no model year where
both halves of the build can be bought from the same catalog. That split became
the article's thesis instead of a footnote.

**There is no Miata turbo kit in the catalog at all.** Ten queries turned up zero.
The trap: `Tomioka IHX475 JB Turbo Kit` is slugged
`/products/tomioka-ihx475-jb-turbo-kit-multiple-fitments-tr-tw1002` and reads
`Multiple Fitments (TR-TW1002)` in its title, which looks like it covers everything.
The body copy says it is a bolt-on for a **VW Golf R/S3**, and a scan for "Miata"
on that page returned nothing. "Multiple Fitments" is not a fitment claim for your
car; the Miata mentions have to be read out of the description.

### Three false positives that would have become false CARB claims

A naive `/(CARB|Executive Order|EO)/` scan of these product pages hits three
separate parts that have no EO at all:

- Tomioka turbo kit -> "**Carb**on Fiber Turbo Blanket"
- Haltech Elite 750 harness kit -> "**carb**ureted drag racing vehicles"
- DeatschWerks DW340 pump -> "**Carb**on Commutators and Brushes"

Every one of them would have read as "this part is CARB-legal" to a careless
pass. The article states that **no** EO was found on any part in the guide, which
is the only defensible version of the claim. Substring-match the whole word, and
print the surrounding text before concluding anything.

### The price moved between two reads of the same page

The HKS GT2 Pro Kit read **$5,900.00** in one pass and **$5,310.00** in a later
one, same URL, same day. Any figure carried over from an earlier session has to be
re-read before it goes in the file. All prices in article 39 were read on
18 Nov 2026 and every one is stamped with that date.

### Worst naming trap found so far: $1,260 for one word

`haltech-elite-750-...-adaptor-harness-1998-2005-...-ht-140621` is **$395.00** and
is the harness alone. `haltech-elite-750-...-adaptor-harness-kit-1998-2005-...-ht-150621`
is **$1,655.00** and includes the ECU. Both titles render as "Haltech Elite 750
Mazda Miata NB Plug'n'Play Adaptor Harness." Only the word **kit** separates them.
Same shape on the Elite 1500 ($2,059.00 kit vs harness-only).

## Standing rules for every article

- Drafts only. `status: draft`. Nothing publishes without the owner.
- Every number sourced and dated, read live via BrowserOS Neo. Never invented.
- Never use WebFetch — BrowserOS Neo MCP at `http://127.0.0.1:9211/mcp`.
- Draft-hold recipe before any build: move `19-*` `24-*` `25-*` (and any newer
  drafts) to `/tmp`, `python3 build.py`, move back. Then confirm the slug appears
  **zero** times in `docs/sitemap.xml`.
- Close browser tabs when done.
- ~~Disclosure line at the end of every article.~~ **Removed 18 Nov 2026** — the
  site is on AdSense, not affiliate programs, so the commission note was deleted
  site-wide (63 lines in 41 articles), along with the build-time disclosure
  block, the footer link, and `legal/affiliate-disclosure.md`. The privacy
  policy now describes Google AdSense advertising cookies instead of affiliate
  tracking cookies.

---

## Article 41 — wheel spacers (written 18 Nov 2026)

File: `41-wheel-spacers-thickness-guide.md`. EN 1,537 / KR 469 / ES 615 words,
10 `###` sections, 6 buyrows, 9 spacers verified live 18 Nov 2026.

### The finding that drove the rewrite

The first draft was built on notes saying "cheap quarter-inch spacer = lift-kit
clearance shim, expensive two-inch = stance part." Re-reading every product page
live demolished that. What is actually true:

- **Thickness does not predict price at all.** Three 0.250-inch spacers cost
  $13.99, $39.99 and $70.01 — a 5x spread at identical thickness.
- **The 2-inch bolt-on ($89.99) is $70 cheaper than the 1.25-inch ($159.99)**,
  with the same "studs included" feature set. The price ladder inverts.
- **Center bore is the spec that decides fit.** Spidertrax WHS007K is 106.17 mm
  and Trail-Gear 140019-2-KIT is 72.00 mm — same $159.99, same 1.250 inch, same
  pair quantity, 34 mm apart in the hole. No title, price or thickness field
  reveals it.
- Rough Country's 1065 copy does say *"designed to allow the use of factory
  wheels with Rough Country lift kits"* — but the 1101 at $89.99 says *"beefier
  stance"*, so the cheap/clearance framing only holds for the $39.99 part, not
  as a general rule.
- Summit SUM-75832B is **sold as Each**, every other spacer is a pair.

### Corrections caught before publish

- WHS010K is 1.5 in **5 x 5 Jeep**, not Toyota — an early note had it wrong.
- Trail-Gear 140019-2-KIT is 5 x 4.5 Jeep/Ford, not 6 x 5.5 Toyota.
- The `HUB-WORD` flag fired on pages where "hub-centric" appeared only inside a
  Rough Country bullet about *some models, application dependent* — not a claim
  about the part being viewed. Written into the article as the caution it is.

### Still to do

Bolt-pattern and center-bore columns are blank for four spacers where Summit
does not publish a bore. Filling those needs a vehicle-specific lookup, not a
guess.

---

## Article 42 — brake fluid (written 18 Nov 2026)

File: `42-brake-fluid-flush-guide.md`. EN 1,579 / KR 415 / ES 525 words,
10 `###` sections, 4 buyrows, 7 fluids verified live 18 Nov 2026.

### Queue correction

Items 2, 3, 4 and 5 in the topic queue were already written AND published
(`26-exhaust-flapper-valve-rattle`, `28-afm-dfm-disabler-carb-legal`,
`30-tonneau-cover-mpg-test`, `31-cold-air-intake-sound`) — all four in the live
sitemap. The queue was stale, so this article was chosen fresh from gap analysis
plus YouTube autocomplete instead: Brakes was the thinnest category at 2 articles.

Demand checked live: `brake fluid flush interval` returned 400K, 328K views on
the top explainers and a 13M-view how-to. `brake rotor resurfacing vs
replacement` was the runner-up (497K, 5.7M) and is still open.

### Why the spine is the wet boiling point

Summit publishes boiling points on only two of the seven fluids, so the article
quotes those two and explicitly declines to state figures for the other five
rather than lifting them from a forum table. The two that do publish happen to be
the cleanest possible comparison: **Summit SUM-943020 at $14.99/16.90 oz vs Motul
600 at $23.99/500 ml** — 16.90 US fl oz is 499.8 ml, so the bottles are the same
size, and the $9 buys 22°F dry and 16°F wet.

Legal floor verified from the primary source, not a blog: eCFR 49 CFR 571.116
gives DOT 4 as **230°C (446°F) ERBP and 155°C (311°F) wet**. The article quotes
the regulation directly.

### Numbers checked by arithmetic, not eyeballed

Per-ounce column (price / volume in US fl oz) recomputed in Python for all seven
rows before publishing; 3.38x spread between Wagner at $0.42 and Motul at $1.42.
One draft sentence claimed the Summit's 16°F dry-to-wet gap was "a third" of its
72°F margin over the legal floor — it is 22%, so it was corrected to "under a
quarter" before the build.

### Still open from this shelf

Liqui Moly ($8.99/500 ml, 42 reviews) is the value pick by price per ounce but
publishes no boiling figures. Worth a manufacturer spec-sheet lookup.

---

## Article 43 — rotor resurfacing (written 18 Nov 2026)

File: `43-brake-rotor-resurface-vs-replace.md`. EN 1,443 / KR 312 / ES 441 words,
10 `###` sections, 4 buyrows, 5 rotors verified live 18 Nov 2026.

### The spine is a subtraction

Every rotor carries a nominal and a discard thickness, and the gap is all the
metal you may ever remove. PowerStop AR85130SCR (2009 F-150) is 1.180 nominal /
1.120 discard = **0.060 in.** of usable life. Resurfacing spends part of it
permanently, which is why a previously machined rotor rarely takes a second cut.

### The counterintuitive finding, stated carefully

The drilled/slotted PowerStop AR8584XPR has **0.095 in.** between nominal and
discard — more than the 0.060 in. solid-surface rotor. Summit's drilled pair has
0.079 in. Both drilled rotors here beat both solid ones on usable range.

The article is explicit that **this is not a controlled drilling-vs-not test**:
the discs are different diameters for different applications, and usable
thickness range says nothing about crack resistance under thermal cycling. What
it does refute is assuming the margin from a product title.

### Two rotors, identical specs, $69.29 apart

PowerStop AR85130SCR ($89.99) and Frozen Rotors 2527FZR ($159.28) carry the same
12.99 in. diameter, same 1.180 nominal, same 1.120 discard. The premium buys a
60-hour cryogenic treatment, not more wearable material. That distinction is in
the article because it is what the specs actually show.

### Declined to invent

- EBC RK7042 publishes a nominal 1.011 in. but **no discard thickness**. Table
  shows a dash and the article says why, rather than filling the gap.
- No machining costs are quoted, because no listing prices the service. The
  cost comparison is qualitative and the article says so.
- Added a "What I could not verify" section covering machining cost, the
  cryogenic claim, and drilled-rotor cracking resistance.

## Article 44 — wheel alignment after a lift kit (draft)

**Queue staleness, second time.** Items 2-5 of the supplied queue were already
published: 26-exhaust-flapper-valve-rattle, 28-afm-dfm-disabler-carb-legal,
30-tonneau-cover-mpg-test, 31-cold-air-intake-sound. Picked a gap instead:
Wheels & Tires had three articles and Suspension four, against fourteen in
Engine.

**Demand verified live, 18 Nov 2026.** YouTube `ytd-video-renderer` innerText on
a search for "wheel alignment after lift kit": 1.7M views ("FREE ALIGNMENTS
FOREVER"), 876K ("Understanding the Wheel Alignment Process"), 105K ("How To
Properly Align Your Lifted Subaru"), 48K, 27K, 25K, 16K. Google autocomplete
returned empty for all three test queries, so view counts are the evidence here
rather than suggestion data.

### The spine: every kit is priced per wheel

Eight parts verified live. Five alignment kits and their published per-kit
quantity:

| Kit | Price | Covers | Front axle |
|---|---|---|---|
| Moog K80277 | $12.99 | one front wheel | $25.98 |
| Moog K6669 | $65.99 | one front wheel | $131.98 |
| SPC 82387 | $75.99 | one front wheel | $151.98 |
| SPC 86376 | $66.99 | one front wheel | $133.98 |
| SPC 86377 | $99.99 | not stated | — |

All figures read from the listing spec blocks on 18 Nov 2026, after "See More
Specifications" expansion, between the `Part Number:` and `Brand:` markers.

### The trap that is actually worth money

**"Sold as a pair" does not mean both front wheels.** SPC 82387's spec row reads
*Includes Alignment Components For: One front wheel* and *Quantity: Sold as a
pair.* The pair is two cam bolts for one strut. A $75.99 kit is $151.98 at the
counter, and the information is in a spec row, not the title or the price.

### The $14.99 part that is not an alignment kit

Search results surface SPC 6766099 at $14.99. Its Part Type is *Wheel Alignment
Kit Replacement Components* and its notes say *Replacement hardware for
SPS-67660* — a hardware bag. SPC 67660 itself is $195.99 and described as
*Control Arm, Adjustable, Alignment, Rear, Scion, Subaru, Each* — a Subaru rear
arm. Nothing in that chain is a truck front alignment kit. This is in the article
because the search results do not separate them.

### Correction ranges are what you buy

Moog K6669 ±1.00° camber and caster; SPC 86376 ±1.50° both; SPC 82387 ±2.00°
camber only, caster not rated. SPC 86377 at $99.99 — the most expensive part —
publishes no degree figures at all, only an application list (2019+ Silverado/
Sierra). The article states that rather than inferring a number.

### Declined to invent

- SPC 86377's correction range. Application list only, no degrees.
- Moog K80277's correction range. Listing says "adjustable caster/camber plates"
  with no figures.
- Fitment for any specific truck. The applications tables lazy-load and were not
  read; the article tells the reader to check by VIN.
- Labour cost. No listing prices the alignment service.

### Photos

Five Pexels photos, each page title verified before download: 3806288, 6720507,
38324578, 8986137, 37175105. Sidecars carry alt + caption naming the source.

### Operational note

`python3 build.py` takes ~29s in the foreground. The same command backgrounded
through the harness wrapper produced empty output and a hung process twice
(6:48 elapsed, 0% CPU, no sockets), and the hold/restore chain then left the
article in /tmp. Run builds in the foreground with a long timeout.

## Article 45 — wheel offset vs backspacing (draft)

**Queue stale for the third time.** Items 2-5 of the supplied queue are 26, 28,
30 and 31, all published. Picked a verified gap instead.

**Demand verified live 18 Nov 2026** from YouTube `ytd-video-renderer` on
"wheel offset explained": **921K** ("How To Choose Wheel Offset For Your Chevy
Silverado"), **735K** ("Truck Wheel Offset Explained | Ford F150"), **513K**
("What is Wheel Offset?"), **502K** ("How to measure your Wheel Offset / ET"),
**429K** ("What's the Best Stance for Your Truck?"), **411K**, 251K, 148K, 110K.

### The spine: the two specs are one spec, so listings self-check

Backspacing = (width + 1) ÷ 2 + offset ÷ 25.4

Verified against five wheels read live, worst case 0.04 in.:

| Wheel | Width | Offset | Calculated | Listed |
|---|---|---|---|---|
| Vision SW60 | 6.50 | +40 | 5.32 | **5.33** |
| Method MR305 | 8.50 | +25 | 5.73 | **5.70** |
| Black Rhino Tembo | 9.00 | +12 | 5.47 | **5.47** |
| Moto Metal MO970 | 9.00 | +18 | 5.71 | **5.71** |
| Fuel Vapor D560 | 9.00 | +20 | 5.79 | **5.75** |

I tested the naive form first (`width/2 + offset/25.4`) and it was off by a
consistent -0.5 in. on all five. That consistency is what identified the missing
inch as bead flange rather than a data error -- which is exactly the diagnostic
the article teaches.

### The counterintuitive pair

Vision SW60: 6.5 in. wide, **+40 mm** offset, backspace **5.33 in.**
Black Rhino Tembo: 9.0 in. wide, **+12 mm** offset, backspace **5.47 in.**

More than three times the positive offset and still the shallower backspace,
because 2.5 in. of extra width moves the centre line 1.25 in. before offset
counts at all. Big offset numbers do not mean the wheel sits further in.

### Other figures verified

Bolt patterns 6x135, 6x139.70, 8x165.10, 8x180. Center bore **57.10 mm**
(Vision) to **125.10 mm** (Moto Metal) -- 68 mm spread, in no title. Load rating
**1,520 lbs.** to **3,700 lbs.** per wheel. Black Rhino wheel weight **33.2
lbs.**, Vision **12.9 lbs.** (16x6.5 steel vs 18x9 aluminum, so size and
material, not quality).

### Deliberate choices

- **No prices in the article.** Read but not quoted: the piece is about
  specification, prices move, and quoting them would date the article on a page
  whose value is durable arithmetic. Stated in "What I could not verify".
- **Flange constant presented as empirical, not exact.** It matched five wheels
  to 0.04 in.; flange thickness varies by construction, and the article says a
  small gap is normal and a large one is a red flag.
- **No fitment claims.** Application tables lazy-load and were not read;
  readers are told to confirm by year/make/model/trim.
- **Load rating basis flagged as unverified** -- whether each brand accounts for
  dynamic load or a safety factor is not comparable without manufacturer docs.

### Overlap check

`04-wheels-buying-guide.md` covers offset, width and fitment across 1,944 words
and mentions **backspacing zero times**. This article is the backspacing
arithmetic 04 does not contain, so it complements rather than duplicates.

### Operational

Draft-hold now has to include 44 as well as 45: 44 is still `status: draft` but
live in `docs/`, so a build with only 45 held produced 66 URLs. Held both,
confirmed 65.

---

## Article 46 — `46-tonneau-cover-spec-row-guide.md`

`slug: tonneau-cover-spec-row-guide` | category: Tonneau & Bed | vehicle: truck
| `status: draft` | EN 1,330 words, KR 452, ES 561 | 9 `###`, 5 photos, 5 buyrows

### Why this one

Tonneau & Bed was the thinnest category at 3 articles. Demand checked on
YouTube: "hard vs soft tonneau cover" returns 714K, 571K, 345K, 187K, 125K views
on the top five results. The category earns its fourth piece.

### Overlap check

`11-tonneau-covers-explained.md` is 2,399 EN words and owns the tier/price-band
story (soft roll-up $190-275 up through hinged $1,500-2,700). It contains
**zero** occurrences of "Full Truck Bed Access" or "Toolbox Compatible". This
article is about the spec row, not the tier, so it complements rather than
duplicates. `30-tonneau-cover-mpg-test.md` owns the fuel-economy question and
this article quotes no MPG figure at all.

### The angle changed during verification

The first draft framed "Full Bed Access: No" on the $1,999.95 Rough Country as a
straight inversion — most expensive, only No, beaten by a $189.99 cover. Reading
the feature list corrected that: its **first listed feature is a removable
canister**, so "No" describes the cover as delivered, not a limit on the bed.
That turned a negative framing into the real story — the two retractables here
are two legitimate answers to the same problem (canister stays and bed stays
usable vs. canister comes out). The article now leads with that.

### Verified live 18-19 Nov 2026, all five spec blocks re-read

| Cover | Price | Full bed access | Toolbox | Location | Warranty |
|---|---|---|---|---|---|
| Summit SUM-484800 | $189.99 | Yes | No | Top of bed rails | 1-year |
| TruXedo 297701 | $349.99 | Yes | No | Top of bed rails | 5-year |
| BAK 448339 | $1,199.99 | Yes | **Yes** | **Inside bed rails** | 5-year |
| Retrax 60378 | $1,599.99 | Yes | No | Inside bed rails | **Limited lifetime** |
| Rough Country 51509550 | $1,999.95 | **No** | No | Top of bed rails | 5-year |

All five: 5 1/2 ft. bed, Drilling Required: No, Hinged: No.

### Listing contradictions found on the Rough Country (all verbatim)

1. Title says **5'7"** bed; spec row says **5 1/2 ft.**
2. Title says **"Powered"**; description says **"manually operated"**
3. Spec row says **5-year** cover and frame; feature list says **"3-Year
   Limited Warranty"**
4. Spec row says **Full Bed Access: No**; feature list says **"Removable
   canister for total bed access"**

Four disagreements on one $1,999.95 page. The article reports all four and tells
the reader to confirm by manufacturer part number — it does not pick a winner.

### Deliberate choices

- **No MPG numbers, manufacturer or otherwise.** Several listings imply
  aerodynamic benefit; none publishes a measured figure, so none is quoted.
- **No negative disclaimers.** The Rough Country section is framed as "confirm
  before ordering", not "avoid this part".
- **Canister cost stated as design reasoning, not measurement.** No listing
  publishes the bed volume a canister consumes; Retrax is the only one that
  publishes a container size (11 in. squared spiral track).
- **No fitment claims beyond bed length.** Application tables lazy-load and were
  not read.

### Photos

Five verified Pexels photos (each `/photo/<id>/` page title read individually,
not scraped from search results): 33038583, 31905602, 4895403, 9331872,
12748714. **Pexels has no tonneau cover photography** — six search terms
returned only bare truck beds. Captions say so honestly ("the bed fully open and
uncovered", "from outside, five covers at five prices look the same"), matching
the convention already used by `tonneau-cover-mpg-test`.

### Operational

Draft-hold must now hold **44, 45 and 46**. Confirmed: build with all three held
gives 65 URLs, 43 articles, and none of the three appear in `docs/sitemap.xml`
or `docs/`.

---

## Article 47 — `47-big-brake-kits-wheel-diameter.md`

`slug: big-brake-kits-wheel-diameter` | category: Brakes | vehicle: truck (+suv)
| `status: draft` | EN 1,452 words, KR 323, ES 477 | 10 `###`, 4 buyrows, 5 photos

### Why this one, and why the queue was skipped again

The supplied topic queue has now been stale five runs running — items 2 through 5
(exhaust flapper, AFM/DFM disabler, tonneau MPG, CAI sound) already exist as
published articles 26, 28, 30 and 31. Re-walking it would duplicate them.

Picked from the live gap instead. Published counts by category were: Engine 14
(30% of the site), Exhaust 7, Electrical/Tuning/Suspension 4 each, Tonneau 3,
**Brakes 2**, **Wheels & Tires 2**. Brakes was joint-thinnest.

Demand checked on YouTube 19 Nov: "big brake kit worth it" returns 2.7M, 1.1M,
231K, 156K, 151K; "brake caliper upgrade truck" returns 447K, 239K, 231K, 156K.

### Overlap check

**No brake article mentions "big brake" at all.** Grepped counts across
`08-brake-pads-rotors-guide` (2,187 EN words), `40-stuck-brake-rotor-removal`
(1,618), `42-brake-fluid-flush-guide` (1,654) and
`43-brake-rotor-resurface-vs-replace` (1,526): zero occurrences in every one.
Article 43 owns rotor discard thickness; this owns kit selection. Complementary.

### Verified live 19 Nov 2026

| Kit | Price | Rotor | Pistons | Min wheel | Bolt | Rear incl. | Reman |
|---|---|---|---|---|---|---|---|
| PowerStop KC2073-36 | $1,269.84 | 12.80 in. | 2 | **none published** | 8 x 6.50 in. | Yes | **Yes** |
| Wilwood AERO6 140-9789-D | $2,692.54 | 14.25 in. | 6 | 18 in. | 6 x 5.50 in. | No | No |
| Wilwood TX6R 140-13877 | $3,200.56 | 16.00 in. | 6 | 20 in. | 8 x 6.50 in. | No | No |
| Wilwood TX6R 140-13873 | $3,268.50 | 15.00 in. | 6 | 20 in. | 8 x 6.50 in. | No | No |

Fifth part, referenced but not in the table: PowerStop **BBK-JK-002R** (Jeep),
$1,010.99, front rotor 13.50 in., rear 14.25 in., **one piston** per front
caliper.

All four table kits: master cylinder, brake booster and front spindles **not**
included. AERO6 notes: will not fit aluminum spindles, cast iron only.

### Inversions this article is built on

1. **The rear rotor is bigger than the front** on BBK-JK-002R — 14.25 in. against
   13.50 in., on a kit sold as a front-and-rear upgrade.
2. **"Big brake" with one piston** per caliper at $1,010.99, the same count as a
   base economy car, and `Remanufactured: Yes` at a four-figure price.
3. **The cheaper PowerStop includes both axles** ($1,269.84) while every Wilwood
   is front-only at 2-2.5x the price — so per-axle the gap is far wider than the
   stickers suggest.
4. **Bolt pattern splits the market before price does**: the $2,692.54 AERO6 is
   the only 6-lug kit, the other three are 8 x 6.50 in.

### Deliberate choices

- **No stopping-distance claim of any kind.** No listing publishes a 60-0 figure
  before or after, so none is made. The article says so twice.
- **"None published" is stated, not interpreted.** The PowerStop Chevy/GMC kit has
  a blank minimum-wheel field; the article says that is a question for the
  seller, not a claim of universal fit.
- **Remanufactured framed as a difference, not a defect.** It is legitimate and
  warrantied; at four figures it belongs in the decision.
- **No fitment claims.** Spec blocks read, application tables not.

### Photos

Five verified Pexels photos, each `/photo/<id>/` title read individually:
833320, 34277926, 6870299, 36774072, 27534016. Unlike the tonneau article —
where Pexels had no cover photography at all — real brake caliper and rotor
photos are plentiful, so every caption describes an actual brake component.

### Operational

Four articles are now held from builds: **44, 45, 46, 47**. Articles 41-43 are
also `status: draft` but are already committed in `docs/`, so holding them would
delete live pages; they are left alone. Confirmed build: 65 URLs, 43 articles,
none of 44-47 in `docs/sitemap.xml` or `docs/`, no photo directory leaked.

---

## Article 48 — `48-led-headlights-street-legal-dot.md`

`slug: led-headlights-street-legal-dot` | category: Electrical | vehicle: truck
(+suv) | `status: draft` | EN 1,356 / KR 343 / ES 522 | 10 `###`, 5 photos

### Why this one

Electrical was tied thinnest at 4 published articles, and had no lighting
article at all: across 47 articles "headlight" appears seven times, all passing
mentions in suspension and intake pieces.

Demand verified on YouTube 19 Nov: "led headlight bulb upgrade truck" returns
4.3M, 3.2M, 1.3M, 922K, 589K, 369K views. This is the strongest cluster seen in
any of the last three runs.

### Verified live 19 Nov 2026

| Product | Price | Type | Colour temp | Street legal | DOT | Qty |
|---|---|---|---|---|---|---|
| PIAA LEH172E | $148.99 | bulb kit H8/H9/H11/H16 | 6600K | **Yes** | not stated | pair |
| Oracle 5769-123 | $324.79 | 7 in. sealed LED | not published | not stated | not stated | **individually** |
| J.W. Speaker 8700 Evo 2 | $464.75 | 7 in. sealed LED | not published | **DOT-approved** | **Yes** | pair |

PIAA also lists: 18.0 W low beam, controller-free, JIS S2 waterproof.
Oracle: Halo/DRL Yes (white), SwitchBack amber turn signals.
Both sealed units: CAPA Certified No, NSF Certified No.

### The finding

A $148.99 kit states **Street Legal: Yes** and publishes **no lumen field, no
candlepower field, no DOT field and no SAE field** — all four searched for on the
page and all four absent. The $464.75 pair states DOT-approved in its notes and
publishes three certification fields, answering No on two of them.

The per-unit inversion: Oracle is $324.79 for **one**, J.W. Speaker $464.75 for
**two** — $324.79 vs $232.38 per lamp, so the DOT-approved pair is **$92.41
cheaper per unit**. That vanishes if you compare stickers without reading the
quantity field.

### Deliberate choices

- **No lumen comparison at all.** None of the three publishes a figure, so any
  brightness ranking would be invented. The article says this explicitly and
  tells the reader the ranking they want cannot be honestly built.
- **6600K framed as colour, not brightness** — the single most common misreading
  of a headlight spec.
- **No assertion about FMVSS 108 self-certification.** An earlier draft claimed
  DOT approval is manufacturer self-certification under FMVSS 108; I could not
  verify that live, so the final text describes what the two certification fields
  mean and no more. Likewise a specific FMVSS/Vehicle Code citation was removed
  and replaced with a plain statement that lighting is a different rulebook from
  CARB.
- **PIAA's street-legal claim is not contradicted.** The article says it is a
  manufacturer claim worth taking seriously, and that the page simply gives you
  no standard to check it against.

### Photos

Five verified Pexels photos, each `/photo/<id>/` title read individually:
33695403, 17286224, 31140747, 28339262, 38510054. All are genuine headlight
photography. Captions tie each to a spec field rather than describing the stock
image generically.

### Operational

Only article 48 was held for this build: 44-47 are now published, 41-43 were
already live. Build gave 69 URLs unchanged, no page, no photo directory, and
`docs/` byte-identical.

---

## Article 49 — `49-load-range-ply-rating-guide.md`

`slug: load-range-ply-rating-guide` | category: Wheels & Tires | vehicle: truck
(+suv) | `status: draft` | EN 1,245 / KR 265 / ES 509 | 22 `###`, 5 photos

### Why this one

Wheels & Tires was the joint-thinnest published category at 4, and "load range"
appeared in exactly **one** of 47 articles — a passing mention in the 4x4 tire
buying guide. Genuine gap, not a re-run.

Demand verified on YouTube 19 Nov, query "load range e rated tires explained":
100K, 44K, 29K, 17K, 3.8K, 928 views. Viewers are asking a definitional question,
which is exactly what a spec-block comparison answers.

### Verified live 19 Nov 2026 — all five are 285/70-17, same day

| Tire | Price | Load range | Load index | Max load | Tread plies | Sidewall plies | Weight |
|---|---|---|---|---|---|---|---|
| Toyo Open Country A/T III | $320.99 | P-metric (no letter) | 117 | **2,833 lbs.** | not published | not published | 46.0 lbs. |
| BFGoodrich All-Terrain T/A KO3 | $320.99 | C | 116/113 | 2,755 lbs. | **6** | **6** | 57.0 lbs. |
| Falken Wildpeak A/T4W | $316.99 | E | 126/123 | **3,750 lbs.** | **10** | **3** | 65.4 lbs. |
| Mickey Thompson Baja Boss A/T | $307.99 | SL | 116 | 2,756 lbs. | not published | not published | 48.8 lbs. |
| Nitto Ridge Grappler | $300.99 | XL | 116 | 2,756 lbs. | not published | not published | 48.7 lbs. |

Also read: all five DOT-Approved Yes; 3PMSF Yes on Toyo/KO3/Falken/MT, **No**
on Nitto; UTQG 600 (Toyo), 500 (Nitto), absent on the three LT-style tires;
speed ratings T (Toyo), S (KO3, Falken), Q (Nitto), T (MT).

### The finding

**Load Range E published 10 tread plies and 3 sidewall plies.** Load Range C
published 6 and 6. Anyone converting the letter to a ply count gets both wrong,
in opposite directions. Ply rating stopped describing physical plies when
cotton gave way to other cord materials; the letters survived as load bands. The
article's core point is that tread ply and sidewall ply are separate construction
details and *neither* is the ply rating.

Second finding: the **P-metric** Toyo carries 2,833 lbs. against the **LT Load
Range C** KO3's 2,755 — 78 lbs. more, at the identical $320.99, and 11 lbs.
lighter per corner (44 lbs. across four).

Third: four tires, four different letters (SL, XL, C, none), and max load lands
within 78 lbs. of itself across all four. At this size the letter is not a price
or capacity tier. Only the Falken separates, and on the number.

### Deliberate choices

- **No conversion table.** Every load-range-to-ply table I have seen is
  unreliable, and the two products that publish plies contradict the popular
  ones. The article says plainly that it will not supply one.
- **No claim that P-metric is better than LT.** The verified fact is a price,
  weight and capacity comparison between two specific tires. LT construction
  exists for reasons this article could not source, and it says so.
- **No load-at-pressure arithmetic.** Max load is quoted at a stated inflation
  pressure that was not read on all five, so no derating is attempted.
- **Deferred to the vehicle on capacity.** Load range cannot raise a payload
  rating; that comes off the door jamb. Stated explicitly to head off the most
  common misreading.
- **Corrected an error before commit:** the article first called the KO3 the
  "Trail-Terrain" — the spec block read was the All-Terrain T/A KO3. Fixed in
  all three languages. Also fixed a ranking sentence that called the KO3
  "third-weakest" when it is in fact the lowest of the five.

### Photos

Five verified Pexels photos, each `/photo/<id>/` title read individually:
7019611 (tire with pebbles in treads), 5578887 (truck tire close-up), 9576099
(black tires), 7019607 (truck chassis and tires), 7019610 (dirty tire).
Captions tie each photo to a specific spec field rather than describing the
stock image.

### Operational

Articles 48 and 49 were **both** held for this build — 48 is still an unpushed
draft from the previous run. Build: 69 URLs unchanged, 0 hits for either slug in
sitemap, no pages, no photo directories, `docs/` byte-identical.

---

## Article 50 — `50-truck-tuner-carb-eo-guide.md`

`slug: truck-tuner-carb-eo-guide` | category: Tuning | vehicle: truck (+suv) |
`status: draft` | EN 1,220 / KR 308 / ES 497 | 23 `###`, 5 photos

The supplied topic queue was stale for the **sixth** consecutive run — items 2–5
are published articles 26, 28, 30, 31. Chose by category gap and product-class
fit instead: Tuning is tied thinnest at 4 published, and all four existing Tuning
articles are platform build-orders (Tundra, Civic Si, Miata). **There was no
truck programmer article at all**, and programmer listings publish a CARB EO
field, which is this site's core competence.

### Verified live 19 Nov 2026

| Device | Price | Rating | EO published | Writes |
|---|---|---|---|---|
| Superchips GM Flashcal 2545 | $268.95 | 4.0 · 18 | none | speedo/gears/TPMS, **no tune** |
| SCT X4 Power Flash 7015 | $377.99 | 4.25 · 79 | none | **pre-loaded** tunes |
| Bully Dog BDX 40470 | $377.99 | 3.5 · 16 | none | pre-loaded + 10 custom |
| Superchips Flashpaq F5 Pro 3874 | $448.95 | 4.5 · 8 | none | **NO pre-loaded tunes** |
| DiabloSport inTune i3 8200 | $448.95 | 4.5 · 18 | **D-770, D-802-19** | pre-loaded, 50-state |

### The finding

**Exactly one of five publishes a CARB EO number.** The i3 lists
`CARB EO Number(s): D-770 / D-802-19` and `Emissions: California EO Approved`.
The other four return nothing for CARB, Executive Order, EO#, 50-State or
emissions — all five terms searched on each page.

Both EO numbers were verified independently, not taken from the listing:
- **D-770** title read in full: *"Relating to Exemptions Under Section 27156 of
  the California Vehicle Code — DiabloSport inTune 12 CE, inTune 13 CE, inTune
  12, inTune 13, Predator 2, and Trinity 2 Programmers."* The i3 is **not named
  in that title**, which is precisely why the second number matters.
- **D-802-19** covers "GM V-8 Tunes... manufactured and marketed by Powerteq...
  and its subsidiaries DiabloSport, Edge Products, and Superchips."

Second finding: **the $448.95 "Pro" ships with zero pre-loaded tunes** and exists
to load HP Tuners dealer files, while the $377.99 SCT X4 is pre-loaded. "Pro"
means unlocked for custom files, not more in the box.

Third: the cheapest device ($268.95) is a **recalibrator, not a tuner** — 26–38
in. speedo correction, gear swaps, TPMS, no engine calibration.

### Deliberate choices

- **`CA Warning` was checked before it was written about, and kept out.** Every
  listing carries that badge; clicking it reads *"Cancer and Reproductive Harm"*
  — Proposition 65, unrelated to CARB. Conflating the two would have been a false
  emissions claim. The article says so explicitly to pre-empt the misreading.
- **Absence of an EO is reported as absence, not as prohibition.** The text says
  the listing does not let you confirm legality, and separately states the rule
  for parts with no applicable EO. It does not assert the four lack one.
- **No horsepower or torque figures for any device.** None publishes a dyno number
  for a specific application on the listing page.
- **Bully Dog's "not for use on applications with deleted emission controls"**
  framed as a restriction, not a compliance claim.
- **CARB's searchable EO database was unreachable** — ww2.arb.ca.gov restructured;
  `/applications/aftermarket-parts-database`, `/executive-orders-search`,
  `/msprog/aftermkt/...` all 404, and `ssl.arb.ca.gov/AftermarketParts/` returns
  "Request Rejected". The EO titles were verified via web search of the documents
  instead, and the failure is disclosed in the article's "could not verify".

### Photos

Five verified Pexels photos, each `/photo/<id>/` title read individually:
12271947, 4116193, 6870326, 12271949, 12271948. All OBD/diagnostic-tool
photography. Captions tie each to a spec field.

Note: a heredoc with a missing trailing newline silently swallowed three sidecars
into one file. Caught by `wc -l` (should have been 5 separate 1-line files, got
2 files with one 956 bytes long). Rewritten with Write.

### Operational

Articles 48, 49 **and** 50 were all held for this build — 48 and 49 are still
unpublished drafts from earlier runs. Build: 69 URLs unchanged, 0 hits for all
three slugs in sitemap, no pages, no photo directories, `docs/` byte-identical.

### Queue note for future runs

The supplied 5-item queue has now been stale six times running. Do not re-walk
it. Current published category counts: Engine 14, Exhaust 7, Suspension 5,
Brakes 5, Wheels & Tires 4, Tonneau & Bed 4, Electrical 4, Tuning 4 — plus
drafts 48 (Electrical), 49 (Wheels & Tires), 50 (Tuning). Once those publish,
the thinnest are Suspension and Brakes at 5 each.

---

## PUBLISHED — articles 48, 49, 50 (2026-11-19)

All three were flipped from `status: draft` to `status: published` and deployed.
Live sitemap went 69 -> 72 URLs, feed 48 -> 51 items, search index 47 -> 50.

| # | Page | Category |
|---|---|---|
| 48 | `/electrical/led-headlights-street-legal-dot.html` | Electrical |
| 49 | `/wheels-tires/load-range-ply-rating-guide.html` | Wheels & Tires |
| 50 | `/tuning/truck-tuner-carb-eo-guide.html` | Tuning |

Verified live after deploy: all three return 200, each serves its 5 `<img>`
blocks, sitemap 72 `<loc>`, feed 51 `<item>`. All three dated 2026-11-19, and
git confirms zero prior adds to `docs/` for any of them, so publish date and
first-existence agree.

### Deploy incident, and the lesson

The first Pages build for commit `0354370` errored with **duration 0** and the
API's only detail is `"Page build failed."`. Cause: I ran
`gh api -X POST repos/.../pages/builds` manually while GitHub's own automatic
build for the same push was already queued, producing two builds for one
commit; the loser errored instantly. Re-triggering cleanly built in the normal
time.

**Do not POST a Pages build after a push.** Pushing to `main` already queues
one. Only trigger manually if a deploy has genuinely stalled with no build in
flight, and check `pages/builds` for an existing entry on the same commit first.

The commit itself was sound throughout: 107 files, no non-ASCII filenames, all
15 image references resolving locally, `.nojekyll` tracked, 573 files in docs/.

### Updated category counts (published)

Engine 14, Exhaust 7, Suspension 5, Brakes 5, Wheels & Tires 5,
Tonneau & Bed 4, Electrical 5, Tuning 5.

Thinnest now: **Tonneau & Bed at 4**, then Suspension / Brakes / Wheels & Tires
/ Electrical / Tuning at 5 each. Next run should look at Tonneau & Bed, or at
Suspension and Brakes which have had no new article in this session.

---

## DRAFT — article 51, bedliner coverage (2026-11-19)

Written as `status: draft`, held out of the build. EN 1,582 words, KR 394
hangul, ES 459 words, 18 `###`, 5 photos at
`content/photos/bedliner-coverage-guide/`.

`category: Tonneau & Bed`, `vehicle: truck`. Live at
`/tonneau-bed/bedliner-coverage-guide.html` once published — **not published.**

### The finding

**Seven kits, $18.99 to $211.99. Only two publish a coverage figure, and those
two disagree by 2.5x on the same gallon.** Every number below re-read live
2026-11-19.

| Kit | Part | Price | Rating | Volume | Coverage printed |
|---|---|---|---|---|---|
| Dupli-Color Truck Bed Coating | TR250 | $18.99 | 4.5 · 10 | 16.50 oz. aerosol | none |
| Rust-Oleum Professional Grade | 340455 | $26.99 | **Not yet reviewed** | 24.00 oz. | none |
| POR-15 OEM Bed Liner | 49704 | $44.99 | 5 · 2 | 1.00 qt. brush-on | none |
| KBS Bed Liner | 150074 | $86.99 | 5 · 1 | 1.00 gallon | none |
| Herculiner Brush-On | HCL1B8 | $105.99 | 4.5 · 17 | 1.00 gallon | **55-60 sq. ft.** |
| Summit Premium Urethane | SUM-914250 | $174.99 | 4.5 · 17 | 5.00 qt. + gun | none |
| SEM Rock-It XC | 46650 | $211.99 | 4.75 · 6 | 1.00 gallon | **150 sq. ft.** |

`key_fact`: SEM 150 vs Herculiner 55-60 from the same gallon.
`fun_fact`: SEM ships 4 qt at **80% filled**; Summit ships 5 qt at **75%
filled**. Neither is a gallon of coating.

### Verified during research, worth not re-deriving

- **"Restricted" is shipping, not CARB.** Dialog: contiguous 48 + Canada, no
  USPS. On all seven listings.
- **"CA Warning" is Proposition 65**, not CARB. On all seven listings.
- **None of the seven is emissions equipment.** SEM's *50-state compliant* is a
  VOC formulation statement, not a CARB EO. Stated in all three languages.
- **Rust-Oleum has no rating.** "Not Yet Reviewed". An early extraction returned
  4.5 · 17 for it — that was the SEM carousel card bleeding in. Caught by
  re-reading the page head before `Part Number:`; zero star widgets there.
- **POR-15 publishes no coverage figure.** 1 quart, brush-on, water-based.
- **POR-15 URL needs its item number.** `/part/p-o-r-15/49704` alone is a 404;
  the live path is `/part/p-o-r-15/49704/2936154`, found by scraping
  `a[href*="/part/"]` off a keyword search.

### Operational

Draft-hold build: article 51 and its photo dir moved to /tmp, `python3 build.py`,
restored. Build: **50 articles, 72 sitemap URLs (unchanged from the 48/49/50
deploy), 51 feed items, 50 search-index guides, 60 product photos.**
Containment verified after: **0** sitemap hits for `bedliner-coverage-guide`,
no page file, no photo path under `docs/`, **0** in `feed.xml`, **0** in
`search-index.json`, and `git status --porcelain docs/` empty.

### Updated category counts (published, article 51 still draft)

Engine 14, Exhaust 7, Suspension 5, Brakes 5, Wheels & Tires 5,
Tonneau & Bed **4**, Electrical 5, Tuning 5.

Article 51 makes Tonneau & Bed 5 when it publishes. The thinnest category after
that becomes **Suspension and Brakes at 5 each**, neither of which has had a new
article in this session.

### Queue note, eighth stale run

The supplied 5-item queue (muffler delete, exhaust flapper, AFM disabler,
tonneau MPG, CAI sound) is still the same list, and items 2-5 remain published
articles 26, 28, 30 and 31. Not re-walked. Gap check found bedliner coverage as
an untouched subject across 50 articles.

---

## DRAFT — article 52, crossover toolbox vs tonneau clearance (2026-11-19)

Written as `status: draft`, held out of the build. EN 1,347 words, KR 266
hangul, ES 493 words, 15 `###`, 5 photos at
`content/photos/crossbed-toolbox-tonneau-clearance/`.

`category: Tonneau & Bed`, `vehicle: truck`. Publishes to
`/tonneau-bed/crossbed-toolbox-tonneau-clearance.html` — **not published.**

### The finding

**Six boxes, $218.99 to $678.99. Published heights run 12.0 in. to 19.25 in.
— a 7.25-inch spread — and height does not track price.**

| Box | Part | Price | Rating | W × H × D (in.) | Doors | Location | Material |
|---|---|---|---|---|---|---|---|
| Dee Zee Specialty | DZ 6170P | $218.99 | 5 · 1 | 70.5 × **14.75** × 14.375 | 1 | Front | Plastic |
| UnderCover SwingCase | SC100D | $239.99 | 4.5 · 24 | 29.75 × **15.25** × 8.187 | 1 | **Side** | ABS |
| Dee Zee Red Label | DZ 8170TB | $487.99 | **none** | 69.75 × **13.2** × 20.0 | 1 | Front | Aluminum |
| UWS Standard-Profile | EC10161 | $631.95 | **none** | 60 × **19.25** × 13.5 | 1 | Front | Aluminum |
| UWS Slim Line | EC10252 | $656.95 | **none** | 60 × **12.0** × 9.25 | 1 | Front | Aluminum |
| UWS Gull Wing | EC10051 | $678.99 | **none** | 63 × **19.25** × 13.0 | **2** | Front | Aluminum |

`key_fact`: 12.0 to 19.25 in. spread, not tracking price. Cheapest aluminum
($487.99) is second-lowest; most expensive ($678.99) is joint-tallest.
`fun_fact`: only the **side-mount** SwingCase states a tonneau restriction; all
five front-of-bed crossover boxes say nothing about it.

### Verified, worth not re-deriving

- **Four of six boxes have zero reviews.** UWS EC10051, EC10161, EC10252 and
  Dee Zee DZ8170TB all read *"Write the First Review"*. A body-wide regex
  reported 4.5·17 and 4·1 for these — **all carousel-card bleed from neighbour
  products**. The only reliable pattern is: slice body text between
  `Part Number:` minus 320 chars and plus 260 chars, and look for
  `Write the First Review` there. Body-wide rating regexes on Summit pages are
  wrong and I nearly published four false ratings.
- **All five front-of-bed boxes confirmed to contain zero occurrences of
  "tonneau", "clearance" or "compatib"** anywhere in their page text. Checked
  each individually with `/tmp/tn.py`. This is what the fun_fact rests on.
- The SwingCase note is quoted verbatim from its spec block `Notes:` field.
- **Summit search paths:** `/search/part-type/truck-bed-toolboxes` 302s to
  `/search/part-type/truck-toolboxes-and-utility-boxes`. `?keyword=crossover%20toolbox`
  works. Scrape `a[href*="/part/"]`, never assemble URLs from part numbers.

### Pexels lessons from this run

- **`og:image` DOES work on a `/photo/<id>/` page** — it returns that photo. It
  is the *search* page where og:image is wrong. Downloading via curl from that
  URL with `?auto=compress&cs=tinysrgb&h=627&fit=crop&w=1200` gives a valid
  1200×627 JPEG.
- **`ev()` returning empty inside a Python loop is a session symptom, not a page
  symptom.** The download loop printed empty URLs because the MCP session had
  died mid-loop. Direct `curl` with a known-good URL worked first time.
- Verify every photo by navigating to its `/photo/<id>/` and reading
  `document.title` — done for all five before download.

### Operational

Draft-hold build held **both** drafts (51 and 52) plus both photo dirs.
Build: 50 articles, **72 sitemap URLs** (still unchanged from the 48/49/50
deploy), 51 feed items, 50 search-index guides, 60 product photos.
Containment verified for both slugs: 0 sitemap, 0 feed, 0 search-index, 0 files
under `docs/`, and `git status --porcelain docs/` empty.

### Category counts

Published: Engine 14, Exhaust 7, Brakes 5, Electrical 5, Suspension 5, Tuning 5,
Wheels & Tires 5, Tonneau & Bed 4.

Drafts pending: 51 (Tonneau & Bed), 52 (Tonneau & Bed). Publishing both takes
Tonneau & Bed to 6, which would make **Suspension and Brakes the thinnest at 5
each** — and neither has had a new article since article 44 and 47 respectively.

### Queue note, ninth stale run

The supplied 5-item queue is unchanged again: muffler delete (done, 25), exhaust
flapper (published as 26), AFM disabler (published as 28), tonneau MPG
(published as 30), CAI sound (published as 31). Items 2-5 do not need writing.

Gap check this run: demanded topics in Tonneau & Bed measured on YouTube —
"crossbed toolbox tonneau" 105K + 106K views, the strongest signal found.
Rejected bed mats (max 45K views) and bed extenders (42K) as too thin to justify
a spec-driven article, and because Summit's toolbox spec blocks publish real
dimensional data while bed mats mostly do not.

---

## Article 53 — sway-bar-end-link-spec-guide

**Status:** DRAFT ONLY. Never built into `docs/`. Contained by draft-hold.
**File:** `content/articles/53-sway-bar-end-link-spec-guide.md`
**Category:** Suspension · **vehicle:** truck · **vehicle_also:** [suv]
**Photos:** `content/photos/sway-bar-end-link-spec-guide/` — 5 Pexels JPEGs (1200x627) + 5 one-line sidecars.

### Why this topic

Suspension was the thinnest category (5 published) against the largest measured
YouTube demand of the candidates checked: sway bar end links returned 2.9M,
2.2M and 1.4M view videos. Rejected in the same pass for thin demand: bed mats
(45K), bed extenders (42K).

### All figures read live from Summit product pages, 19 Nov 2026

| Link | Price | Rating | Bushing | Frame bushings | Length published as | Sold as | URL |
|---|---|---|---|---|---|---|---|
| MOOG K700539 | $22.99 | 4.25 · 21 | Polyurethane | No | Length 8.500 in. AND Sleeve 4.560 in. | individually | /part/moog-chassis-parts/k700539/2609631 |
| Energy 9.8120G | $28.99 | 5 · 7 | Polyurethane | No | Sleeve Length 1.625 in. | kit | /part/energy-suspension/9-8120g/43559 |
| Energy 9.8117G | $29.99 | 4.75 · 17 | Polyurethane | No | Sleeve Length 2.625 in. | kit | /part/energy-suspension/9-8117g/43541 |
| ACDelco 20822934 | $40.99 | 4.5 · 4 | **Rubber** | No | Length 5.200 in. | individually | /part/acdelco/20822934/6825167 |
| MOOG K750136 | $44.99 | 4.75 · 19 | not published | No | neither field | individually | /part/moog-chassis-parts/k750136/2488872 |
| SuspensionMAXX SMX-1300L | $169.99 | 4.75 · 56 | Polyurethane | No | none (lift 1-3 in.) | pair | /part/suspensionmaxx/smx-1300l/2457553 |
| JKS JKS2034 | $176.99 | none yet | Polyurethane | No | none (lift 2.5-6.0 in.) | pair | /part/jks-manufacturing/jks2034/8533501 |
| Hellwig 7962 | $184.99 | 4.75 · 17 | Polyurethane | **Yes** | "11 to 14 in. eyelet to eyelet" (Notes) | pair | /part/hellwig/7962/1067977 |

### The finding the article rests on

MOOG K700539 publishes **both** an overall `Length 8.500 in.` and a
`Sleeve Length 4.560 in.` on the same listing — a 3.94 in. gap that proves the
two conventions coexist. From there:

- **Overall convention:** ACDelco (5.200 in.), MOOG K700539's Length field.
- **Sleeve convention:** Energy 9.8120G (1.625 in.), Energy 9.8117G (2.625 in.),
  MOOG K700539's Sleeve field.
- **Prose eyelet-to-eyelet range:** Hellwig 7962 only, and it is in Notes, not a
  numeric spec field.
- **No length anywhere:** MOOG K750136, SuspensionMAXX SMX-1300L, JKS JKS2034.

**Three of eight publish no length at all.** Two of those three substitute a lift
range (SuspensionMAXX 1-3 in., JKS 2.5-6.0 in.); MOOG K750136 substitutes
nothing and defers to a fitment chart.

### Secondary findings

- **Frame bushings included: 1 of 8** (Hellwig only). The other seven include
  *end-link* bushings but exclude *frame* bushings. The exclusion is not a price
  signal — $169.99 SuspensionMAXX and $176.99 JKS exclude them exactly as the
  $22.99 MOOG does.
- **Bushing material:** 6 of 8 polyurethane, ACDelco the sole **rubber**, MOOG
  K750136 publishes none.
- **Sold individually: 3 of 8** (MOOG K700539, MOOG K750136, ACDelco). Two
  $22.99 MOOG singles = $45.98, more than the $40.99 ACDelco pair-equivalent.
- **Only fitment exclusion on the shelf:** SuspensionMAXX "Will not fit Mega Cab
  models."

### Verification notes

- Every price and rating re-read **head-only** with `/tmp/hc.py`, which slices
  `body.innerText` to the region before `Part Number:` and confirms the product
  name precedes the stars. Body-wide `N out of 5 stars` regexes were proven
  unsafe across articles 51-53 — they pick up carousel cards for neighbouring
  products and produced six fabricated ratings before the fix.
- Duplicate values that looked suspicious (Hellwig 7962 and Energy 9.8117G both
  4.75 · 17; Energy 9.8120G 5 · 7) were each re-dumped and confirmed genuine.
- Spec tables read with `/tmp/spec.py` via `body.lastIndexOf('Brand:')`.
- **Self-caught error:** the first draft was written for seven products after
  eight had been verified — JKS JKS2034 was omitted from the table while the
  lede said eight. Rewritten in full with all eight products, and every count
  ("seven of eight exclude frame bushings", "three of eight are singles",
  KR "7개 제외", ES "siete de una") reconciled to the eight-row table.
- Product URLs were scraped from Summit search result hrefs, never assembled from
  part numbers. Search entry points used: `/search/part-type/sway-bar-end-links`
  and `/search?keyword=sway bar end link`.
- **Not CARB-relevant.** Sway bar end links are suspension components — no
  Executive Order exists and the article says so in all three languages.

### Containment record (draft-hold build, 19 Nov 2026)

Held out `51-*.md`, `52-*.md`, `53-*.md` and the three matching `content/photos/`
directories to `/tmp/hold/`, ran `python3 build.py`, restored.

Build output: `parsed 50 articles`, `sitemap: 72 urls`, `search: 50 guides
indexed`, `feed: 51 items`.

| Check | Result |
|---|---|
| sitemap.xml hits for the 3 slugs | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| built page dirs under docs/ | 0 |
| `git status --porcelain docs/` | empty |

Photo-ID greps returned hits only in `docs/suspension/leveling-kit-guide.html`
and `docs/suspension/suspension-upgrades-guide.html`, which reference their
**own** copies of the same Pexels IDs (`../img/photos/leveling-kit-guide/02-34277924.webp`
etc.). No path under `sway-bar-end-link-spec-guide` appears in `docs/`. Not a leak.

---

## Article 54 — remanufactured-vs-new-brake-caliper

**Status:** DRAFT ONLY. Never built into `docs/`. Contained by draft-hold.
**File:** `content/articles/54-remanufactured-vs-new-brake-caliper.md`
**Category:** Brakes · **vehicle:** truck · **vehicle_also:** [suv]
**Photos:** `content/photos/remanufactured-vs-new-brake-caliper/` — 5 Pexels JPEGs (1200x627) + 5 one-line sidecars. IDs 13350018, 34277923, 18038888, 31148136, 3642618 — all verified unused anywhere else on the site.

### Why this topic

Gap check on YouTube (measured live, not from the stale queue): "brake caliper
sticking" returned 1.8M, 1.6M, 974K and 186K view videos. Brakes was the
second-thinnest published category.

### All figures read live from Summit product pages, 19 Nov 2026

| Caliper | Price | Rating | Pistons *per caliper* | Diameter | Material | Finish | Brackets | Pads | Reman | Sold as | Item # |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PowerStop L4634 | $93.99 | none yet | Two | 1.890 in. | Cast iron | Natural | Yes | No | **Yes** | individually | 3700381 |
| PowerStop L4653 | $95.99 | 5 · 1 | Two | 2.008 in. | Cast iron | Natural | Yes | No | **Yes** | individually | 3700394 |
| PowerStop L4255 | $106.99 | none yet | One | 2.870 in. | Cast iron | Natural | No | No | **Yes** | individually | 4572653 |
| PowerStop L4974 | $117.99 | none yet | Two | 2.126 in. | Cast iron | Natural | Yes | No | **Yes** | individually | 3700513 |
| Wilwood 120-13843 | $189.99 | 5 · 2 | Four | 1.750 in. | **Aluminum** | Gray/Silver | No | No | **No** | individually | 6591543 |
| PowerStop S4634 | $260.16 | 5 · 1 | Two | 2.008 in. | Cast iron | Red | Yes | No | **Yes** | pair | 2673785 |
| PowerStop S4255 | $278.99 | 5 · 3 | One | 2.870 in. | Cast iron | Red | No | No | **Yes** | pair | 5258800 |
| PowerStop S5236 | $305.66 | 4 · 5 | Two | 2.130 in. | Cast iron | Red | Yes | No | **Yes** | pair | 3393797 |
| PowerStop S5404 | $310.44 | 5 · 1 | Two | 2.130 in. | Cast iron | Red | Yes | No | **Yes** | pair | 3278272 |
| SSBC-USA A193-5R | $815.99 | none yet | Three | 1.614 in. | Aluminum | Red | Yes | **Yes** (carbon metallic) | **No** | pair | 6447212 |
| SSBC-USA A414-20 | $1,555.00 | none yet | Eight | 1.575 in. | Aluminum | Clearcoat | No | **Yes** (ceramic) | **No** | pair | 6667039 |

Only the Wilwood publishes a rotor thickness: **0.380 in.** The other ten do not.

### The finding the article rests on — the disclosure inversion

Every **PowerStop Performance Powdercoated** caliper (S4634, S4255, S5236,
S5404) publishes **Remanufactured: Yes**, and the word *remanufactured* appears
**nowhere in any of their descriptions**. Their copy says only that the calipers
are "expertly assembled using new pistons, seals, slide pins (where applicable),
dust boots, bleeder screws, and stainless-steel brake pad abutment clips."

The cheaper **Autospecialty OE Replacement** line (L4634, L4653, L4255, L4974)
publishes the same **Remanufactured: Yes** and states it in its first sentence:
*"The calipers and the brackets are remanufactured…"*

Same manufacturer, same field value, opposite disclosure. Verified by regex on
each of the four S-line descriptions (`/reman/i` → no match on all four) and on
the L-line (→ match).

### Secondary findings

- **Piston quantity is per caliper, not per pair.** Proven by SSBC-USA's own
  A193-5R: field says *Three*, sold *as a pair*, description says *"Tri-Power
  3-piston billet aluminum calipers."*
- **Price per caliper spans $93.99 to $777.50 — 8.3x.** Six of eleven are sold
  as pairs and must be halved first.
- **Same-fitment finish premium:** on 1997-2001 F-150, L4634 is $93.99 each and
  S4634 is $260.16/pair = $130.08 each. Identical spec otherwise (cast iron,
  two-piston, brackets, remanufactured).
- **Brackets included 7 of 11** (all four L4255/S4255/Wilwood/A414-20 excluded).
- **Pads included 2 of 11**, both SSBC-USA.
- **Piston diameter runs inverse to count:** largest 2.870 in. = single-piston
  L4255/S4255; smallest 1.575 in. = eight-piston A414-20. Area ratio 2.69x.

### Verification notes

- Every price and rating read **head-only** with `/tmp/hc2.py` (a variant of
  `/tmp/hc.py` that also prints the 150 chars before `Part Number:` so the
  product name can be confirmed against the star rating). Body-wide regexes
  remain banned — they produced six fabricated ratings across articles 51-53.
- Spec blocks read with `/tmp/spec.py`.
- **Duplicate-photo check initially botched.** The first scan matched exact
  filenames (`833320.jpg`) and missed the published site's prefixed form
  (`01-833320.jpg`). Three of the original five IDs — 833320, 34277926,
  6870299 — were already on `big-brake-kits-wheel-diameter`. All five photos
  were replaced with verified-unused IDs and the build re-run.
- **Photo reuse is normal site-wide:** 30 Pexels IDs are shared across
  published directories. Article 53's overlaps (37175105, 34277924, 33024451)
  were checked against the same scan and are consistent with site practice, so
  they were left alone.
- Product URLs scraped from Summit search hrefs, never assembled. Entry points:
  `/search/part-type/brake-calipers`, `/search?keyword=front brake caliper
  f150`, `/search?keyword=powerstop L4255`.
- **Not CARB-relevant.** Brake calipers are not emissions equipment; the article
  says so in all three languages.

### Containment record (draft-hold build, 19 Nov 2026, run twice)

Held out `51-`, `52-`, `53-`, `54-` and the four matching `content/photos/`
directories to `/tmp/hold/`, ran `python3 build.py`, restored.

Build output both runs: `parsed 50 articles`, `sitemap: 72 urls`, `search: 50
guides indexed`, `feed: 51 items`.

| Check | Run 1 | Run 2 (after photo swap) |
|---|---|---|
| sitemap.xml hits for the 4 slugs | 0 | 0 |
| feed.xml hits | 0 | 0 |
| search-index.json hits | 0 | 0 |
| built page dirs under docs/ | 0 | 0 |
| refs to any draft dir under docs/ | 0 | 0 |
| draft photo-ID leak into docs/ | 0 (published IDs only, see above) | 0 |
| `git status --porcelain docs/` | empty | empty |

---

## Article 55 — tpms-sensor-activation-type-guide

**Status:** DRAFT ONLY. Never built into `docs/`. Contained by draft-hold.
**File:** `content/articles/55-tpms-sensor-activation-type-guide.md`
**Category:** Wheels & Tires · **vehicle:** truck · **vehicle_also:** [suv]
**Photos:** `content/photos/tpms-sensor-activation-type-guide/` — 5 Pexels JPEGs (1200x627) + 5 one-line sidecars. IDs 5640691, 3807695, 4870703, 38325916, 5120127, all verified unused site-wide.

### Why this topic

The supplied queue is stale for the eleventh consecutive run — items 2-5
(exhaust flapper, AFM/DFM disabler, tonneau MPG, CAI sound) are all already
published as `26-exhaust-flapper-valve-rattle.md`, `28-afm-dfm-disabler-carb-legal.md`,
`30-tonneau-cover-mpg-test.md` and `31-cold-air-intake-sound.md`. Verified by
filename before starting.

Gap check on YouTube, measured live: "tpms light reset" returned **6M, 4.3M, 3.8M,
1.4M, 457K, 206K** view videos — the strongest demand signal measured this
session, well above the throttle-body/MAF cleaner cluster (2.6M, 690K, 388K,
62K) that was the other candidate. Wheels & Tires was also tied for thinnest
category (5 published).

### All figures read live from Summit product pages, 19 Nov 2026

| Sensor | Price | Rating | Activation type | Frequency | Valve stem | Sold as | Item # |
|---|---|---|---|---|---|---|---|
| Standard TPM2025VK | $9.99 | none yet | not published | not published | — | individually | 3764517 |
| ACDelco 13542523 | $29.99 | 5 · 3 | not published | not published | — | individually | 6824959 |
| Standard QS106M | $31.99 | 2 · 1 | Frequency | **314.9-434 MHz** | **Metal** | individually | 6949973 |
| Standard QS106R | $32.99 | 2 · 6 | Frequency | **314.9-434 MHz** | **Rubber** | individually | 6832376 |
| Dorman 974-009 | $33.99 | 4.5 · 20 | **Pressure drop** | 315 MHz | — | individually | 1634942 |
| Summit SUM-RDE036 | $37.99 | 4 · 9 | Frequency | 433 MHz | — | individually | 4669229 |
| Summit SUM-RDE063 | $37.99 | 5 · 2 | Frequency | 433 MHz | — | individually | 6176446 |
| Mopar 68339096AB | $48.99 | 5 · 3 | not published | not published | — | individually | 7110319 |
| Dorman 974-043 | $52.99 | 4.5 · 9 | Frequency | 433 MHz | — | individually | 2484671 |
| ACDelco 13540604 | $56.99 | 5 · 5 | **Pressurization** | 314.9 MHz | — | individually | 6824882 |
| Ford M-1180-B | $119.99 | 4.5 · 8 | not published | not published | — | **kit** | 3320283 |

### The findings the article rests on

1. **Four distinct values for TPMS Sensor Activation Type on one shelf:**
   Frequency (5 of 11), Pressure drop (Dorman 974-009 only), Pressurization
   (ACDelco 13540604 only), and not published (4 of 11). No listing publishes
   exactly one of the activation/frequency pair — it is both or neither.
2. **Two frequency conventions.** Five sensors give a single frequency; Standard's
   QS106M and QS106R give a *range*, 314.9-434 MHz, because they are
   multi-coverage programmable blanks. Standard's copy: *"ready to be programmed,
   OE-relearned, or ID-cloned"* and *"94 percent coverage."*
3. **Same-line contradiction at Dorman.** 974-009 (Pressure drop / 315 MHz /
   $33.99) and 974-043 (Frequency / 433 MHz / $52.99) share a product line and
   near-identical description text. Brand + price alone picks the wrong part half
   the time.
4. **$1 buys the stem.** QS106M (metal, $31.99) vs QS106R (rubber, $32.99) are
   identical on activation and frequency; the Notes field is the only difference.
5. **Only one kit.** Ford M-1180-B, $119.99, contains 4 sensors + an activation
   tool Ford says *"can be used to retrain sensors after tire rotations."* Four
   ACDelco 13542523 at $29.99 = $119.96, i.e. three cents less with no tool.

### Verification notes

- Every price and rating read **head-only** with `/tmp/hc2.py` (prints the 150
  chars before `Part Number:` so the product name is confirmed against the star
  rating). Body-wide regexes remain banned — they fabricated six ratings across
  articles 51-53.
- Spec blocks read with `/tmp/spec.py`.
- **Rating caution exercised:** Standard QS106M (2 · 1) and QS106R (2 · 6) are
  the lowest-rated items on the shelf and were re-read to confirm they were not
  carousel bleed. Both confirmed against their own product names.
- Product URLs scraped from Summit search hrefs, never assembled. Entry points:
  `/search?keyword=tpms sensor`. `/search/part-type/tire-pressure-monitoring-sensors`
  renders a landing page with no product cards and returned nothing.
- **Not CARB-relevant.** TPMS sensors are not emissions equipment; stated in all
  three languages.
- Photo IDs checked against all of `content/photos/` with a substring grep, not
  an exact-filename match (the mistake caught on article 54, where the site's
  `01-`-prefixed filenames were missed).

### Containment record (draft-hold build, 19 Nov 2026)

Held out `51-` through `55-` and the five matching `content/photos/` directories
to `/tmp/hold/`, ran `python3 build.py`, restored.

Build output: `parsed 50 articles`, `sitemap: 72 urls`, `search: 50 guides
indexed`, `feed: 51 items`.

| Check | Result |
|---|---|
| sitemap.xml hits for the 5 drafts | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| built page dirs under docs/ | 0 |
| refs to any draft slug under docs/ | 0 |
| draft photo-ID leak into docs/ | 0 |
| `git status --porcelain docs/` | empty |

---

## Article 56 — fuse-tap-add-a-circuit-guide

**Status:** DRAFT ONLY. Never built into `docs/`. Contained by draft-hold.
**File:** `content/articles/56-fuse-tap-add-a-circuit-guide.md`
**Category:** Electrical · **vehicle:** truck · **vehicle_also:** [suv]
**Photos:** `content/photos/fuse-tap-add-a-circuit-guide/` — 5 Pexels JPEGs (1200x627) + 5 one-line sidecars. IDs 4617591, 32282233, 4374843, 34054470, 32282232, all verified unused site-wide.

### Why this topic

The supplied queue is stale for the twelfth consecutive run — items 2-5 are all
already published (`26-exhaust-flapper-valve-rattle.md`,
`28-afm-dfm-disabler-carb-legal.md`, `30-tonneau-cover-mpg-test.md`,
`31-cold-air-intake-sound.md`). Verified by filename before starting.

Gap check, all measured live on YouTube:
- "amp wire kit gauge chart" — top 580K, mostly under 30K. Too thin.
- "LED headlight bulb upgrade vs halogen" — top 505K, 446K, 270K, 227K. Medium.
- "E85 tune vs 93" — top 85K. Too thin.
- "spark plug gap and heat range" — top 435K, 321K. Medium.
- **"dash cam hardwire fuse tap" — top 2M, then 459K, 338K, 115K.** Strongest
  Electrical signal measured, and Electrical was tied for thinnest category (5).

Chose the fuse-tap angle because Summit carries a genuine spec surface for it
(fuse style, wire connector included, connector style, accepted wire gauge).

### All figures read live from Summit product pages, 19 Nov 2026

| Part | Line | Fuse style | Price | Rating | Sold as | Wire connector | Gauge | Item # |
|---|---|---|---|---|---|---|---|---|
| Pico 1590PT | Fuse Taps | AGC | $4.99 | 4.5 · 2 | **set of 50** | No | — | 4417883 |
| Pico 1590QT | GM Fuse Block Taps | SFE | $1.99 | 4.5 · 4 | set of 3 | No | — | 2097649 |
| Pico 1590KT | GM Fuse Block Taps | SFE | $2.99 | 3.75 · 3 | set of 9 | No | — | 2097648 |
| Pico 0951PT | GM Fuse Block Taps | GM fuse block | $2.99 | 5 · 4 | individually | No | 16 ga pigtail | 2692743 |
| Pico 0952PT | GM Fuse Block Taps | GM fuse block | $2.99 | 4 · 4 | individually | No | 16 ga pigtail | 2692744 |
| Pico 1592KT | Fuse Taps | ATO/ATC | $2.99 | none yet | set of 4 | No | — | 4417892 |
| Pico 1593KT | Fuse Taps | ATM | $2.99 | none yet | set of 4 | No | — | 4417897 |
| Standard HP3020 | Fuse Taps | AGC | $2.99 | 3 · 1 | set of 7 | No | — | 3320491 |
| Allstar ALL76091 | Fuse Terminals | ATO/ATC | $2.99 | 4 · 1 | set of 5 | No | — | 2936694 |
| Pico 0956PT | Add-A-Circuit | ATM | $3.99 | 5 · 8 | individually | **Yes** | 14-16 ga | 1266750 |
| Pico 0954PT | Add-A-Circuit | Micro | $3.99 | 5 · 2 | individually | **Yes** | 14-16 ga | 3111857 |
| Pico 0955PT | Add-A-Circuit | Low-profile mini | $4.99 | 5 · 1 | individually | **Yes** | 14-16 ga | 2211891 |
| Pico 0957PT | Add-A-Circuit | ATO/ATC | $5.99 | 5 · 4 | individually | **Yes** | 14-16 ga | 1320043 |

### The findings the article rests on

1. **The `Wire Connector Included` field splits the shelf exactly in two:** all
   nine plain taps read **No**; all four Add-A-Circuit holders read **Yes**, each
   specifying a butt connector for **14-16 gauge**. Only $1.00 separates the
   cheapest tap from the cheapest holder, but the holder is the cheaper purchase
   once you price the wire and terminals you'd otherwise buy.
2. **Fuse tab width is published only in the Notes field, never in a spec field,**
   and written three different ways: "brass .250 in. male tab" (1590KT/1590QT),
   "0.250 in. fuse tab" (1592KT), "1/4 in. blade" (1590PT/HP3020). **0.250 in.
   and 1/4 in. are the same measurement.** Only 1593KT at **0.187 in.** differs.
3. **Unit price spans $0.10 to $5.99 — 60x**, not the 3x the sticker prices imply.
   Pico 1590PT ($4.99/50 = $0.10) beats Standard HP3020 ($2.99/7 = $0.43) by
   4.3x per tap *despite the dearer sticker*.
4. **Seven fuse styles across thirteen listings, no part covering two:** SFE, GM
   fuse block, ATO/ATC, ATM, AGC, Micro, low-profile mini.
5. Pico 0951PT vs 0952PT are differentiated only in Notes ("battery cavity" vs
   "ignition cavity") at the same $2.99.

### Verification notes

- Every price and rating read **head-only** with `/tmp/fuse.py` (a purpose-built
  variant that prints the 90 chars before `Part Number:` for name confirmation).
  Body-wide regexes remain banned.
- Notes text read with `/tmp/notes.py`, which returns the `Quantity:` and first
  `Notes:` occurrences — necessary because the tab width exists nowhere else.
- **Self-caught error, second occurrence of this pattern:** I verified **13**
  products but wrote the first draft with **12** — Pico 1590PT (set of 50) was
  omitted — and then set every count to "twelve"/"eight plain taps". Caught it by
  re-counting against my own verification table before building. Fixed: added the
  missing row to all three language tables, corrected twelve→thirteen, eight→nine
  plain taps, and rewrote the unit-price conclusion in EN/KR/ES, because omitting
  the set of 50 also made the cheapest-per-unit claim wrong. This is the same
  failure mode as article 53 (verified 8, wrote 7).
- A partial `str.replace` pass duplicated the new table rows; removed by a
  consecutive-duplicate sweep. Verified `grep -c` = 3 (one per language) after.
- Product URLs scraped from Summit search hrefs, never assembled. Entry point:
  `/search?keyword=fuse tap`.
- **Not CARB-relevant.** Fuse taps are electrical accessories; stated in all
  three languages.

### Containment record (draft-hold build, 19 Nov 2026)

Held out `51-` through `56-` and the six matching `content/photos/` directories
to `/tmp/hold/`, ran `python3 build.py`, restored.

Build output: `parsed 50 articles`, `sitemap: 72 urls`, `search: 50 guides
indexed`, `feed: 51 items`.

| Check | Result |
|---|---|
| sitemap.xml hits for the 6 drafts | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| built page dirs under docs/ | 0 |
| refs to any draft slug under docs/ | 0 |
| draft photo-ID leak into docs/ | 0 |
| `git status --porcelain docs/` | empty |

---

## Article 57 — fuel injector flow rate units (`57-fuel-injector-flow-rate-units-guide.md`)

**Category:** Engine. **Vehicle:** truck, also suv.
**Drafted:** 20 Nov 2026. **Status:** draft, not published.
**Title:** *Thirteen Fuel Injectors, Four Ways of Stating Flow, and Three That State None*

### Topic selection — the queue is stale for the 14th run

Items 2–5 of the supplied queue are all already published (`26-`, `28-`, `30-`,
`31-`). Replaced with measured demand, then filtered on whether Summit has a
spec surface at all.

Rejected on the spec-surface filter, not on demand:

- **turbo vs supercharger** — 3.1M / 1.4M / 900K views, the strongest signal
  measured. `/search/part-type/superchargers-and-turbochargers` returned the same
  five unrelated carousel cards that the scan-tool search did (NGK R5671A-8,
  Clevite CB-663HN, NGK TR6, SUM-900131, Dorman 926-893). No forced-induction
  category exists. No spec surface.
- **OBD2 scanners** — 1.7M / 379K / 284K / 129K. `/search?keyword=obd2 scan tool`
  returned 0 product links.
- **lug nut seat type** — 291K top. Moderate, kept as a fallback.

Selected: **fuel injectors**. `/search/part-type/fuel-injectors` returned **25
real product listings**, and the spec block carries flow rate in two units plus
impedance, plug style, body style, two height measurements and two O-ring
diameters. Demand is moderate (202K / 79K / 25K / 12K) but the spec surface is
the richest on any shelf checked this session.

### The finding

**Summit publishes injector flow rate in two separate fields, and the shelf of
thirteen splits four ways:** 5 publish both lb/hr and cc/min, 4 publish cc/min
only, 1 publishes lb/hr only, 3 publish neither.

The three that publish neither are both ACDelco GM Genuine listings and the
Standard Motor Products FJ504 — all OEM-replacement parts sold by application.

**Every listing that publishes both converts at 10.5 cc/min per lb/hr.**

| Part | lb/hr | cc/min | Ratio |
|---|---|---|---|
| Holley 522-108X | 100 | 1,050.0 | 10.500 |
| Trick Flow TFS-8914080 | 80 | 840.0 | 10.500 |
| ACCEL 150824 | 24 | 252.0 | 10.500 |
| DeatschWerks 16U-LS-1000-8 | 95 | 1,000.0 | 10.526 |
| DeatschWerks 35U-01-0044-8 | 44 | 460.0 | 10.455 |

The two DeatschWerks rows land either side of 10.5 because both underlying
numbers are round. Measured density conversion for petrol is about 10.3
cc/min per lb/hr; the shelf uses a slightly lower density.

**Fun fact:** Injector Dynamics names its injectors below the flow rate it then
publishes. ID1050x is advertised at 1,065.0cc/min, ID1300x at 1,335.0cc/min —
+15 and +35 on their own names, and neither publishes the lb/hr figure.

### Verified table (13 rows, all read live 20 Nov 2026)

| Part | Line | Price | Rating | Sold as | lb/hr | cc/min | Impedance | Plug |
|---|---|---|---|---|---|---|---|---|
| ACDelco 12742701 | GM Genuine | $77.99 | 5.0 (4) | indiv | — | — | — | — |
| ACDelco 12576341 | Replacement | $70.99 | 4.75 (14) | indiv | — | 441.0 | — | USCAR |
| ACDelco 19420334 | GM Genuine | $83.99 | 5.0 (2) | indiv | — | — | — | — |
| Standard FJ504 | Standard | $402.99 | 4.25 (44) | indiv | — | — | — | — |
| Holley 522-108X | Terminator X | $448.95 | 3.0 (7) | set of 8 | 100 | 1,050.0 | 12.2 Ω | USCAR |
| Trick Flow TFS-8914080 | Flow Matched | $629.99 | none yet | set of 8 | 80 | 840.0 | 10.0 Ω | USCAR |
| ACCEL 150824 | ACCEL | $583.95 | 4.75 (73) | set of 8 | 24 | 252.0 | 14.5 Ω | Jetronic/Minitimer |
| Ford M-9593-LU24A | High-Flow | $237.99 | 4.75 (19) | set of 8 | 24 | — | 11-18 Ω | USCAR |
| DeatschWerks 16U-00-0065-8 | DW | $519.99 | 4.75 (6) | set of 8 | — | 700.0 | 12.4 Ω | USCAR |
| DeatschWerks 16U-LS-1000-8 | DW | $799.99 | none yet | set of 8 | 95 | 1,000.0 | — | — |
| DeatschWerks 35U-01-0044-8 | DW | $449.99 | 4.5 (6) | set of 8 | 44 | 460.0 | 12.5 Ω | USCAR |
| ID 1050.34.14.15.8 | ID1050x | $1,182.99 | 5.0 (4) | set of 8 | — | 1,065.0 | — | USCAR |
| ID 1300.34.14.15.8 | ID1300x | $2,060.52 | none yet | set of 8 | — | 1,335.0 | — | USCAR |

### Derived arithmetic (script-verified)

Per-injector price, 9 of 13 being sets of 8:

| Part | Set | Per injector |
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

- Per-injector spread: **$29.75 to $402.99 = 13.5×**.
- **Two listings publish the same 24 lb/hr and differ by 2.45×** — Ford
  M-9593-LU24A at $29.75/injector vs ACCEL 150824 at $72.99/injector. Separated
  by body style (EV6/Pico vs EV1), connector (USCAR vs Jetronic/Minitimer) and
  height (long length per Notes vs 2.85 in. overall). They do not plug into the
  same rail.
- Impedance published on 6 of 13, all high-impedance, 10.0–14.5 Ω. Ford is the
  only listing that publishes a **range (11-18 Ω)** rather than a single figure.
- **O-Rings Included: Yes** and **Wiring Harness Included: No** on all thirteen
  that carry the fields. **Remanufactured: No** on all thirteen.
- Height: four listings publish both Overall and Seat to Seat, and the two are
  never equal (differences 0.339–0.460 in.).
- DW 16U-LS-1000-8 Notes is the only listing that bundles harness parts:
  *"Injectors include spacers, pig tails and o-rings."*

### Emissions framing

Fuel injectors are emissions-related parts under California law. **No listing
carries a CARB EO number in its spec block.** A like-for-like OEM replacement
(the ACDelco and Standard application-sold parts) does not change the
calibration; an upgrade to a larger injector does, and without an EO covering the
combination it is not legal for street use in California. Stated in all three
languages. Summit's "Restricted" flag means shipping, and the Prop 65 warning is
a chemical-exposure notice — neither is an emissions statement.

### Verification notes

- MCP session died repeatedly (`no session with given id`). Working pattern
  throughout: **one `evaluate_in_page` per bash call, always the first call after
  `init()`**, and a fresh tab when a tab group went stale. Two `navigate`s in one
  call reliably killed the session.
- Rating extraction used the head-only pattern around `Part Number:` — never a
  body-wide `N out of 5 stars` regex, which picks up neighbouring carousel cards.
- Pexels: `og:image` verified per photo by navigating to `/photo/<id>/` and
  reading `document.title`. Duplicate check against `content/photos/` used a
  **substring** scan, not `^`-anchored — the site stores published photos as
  `01-<id>.jpg`, so an anchored match misses them. That caught 8651903, which
  article 23 (`tundra-v35a-teardown`) already uses; replaced with 4538357.
- No URL slug change, no AdSense/ads.txt edit, no affiliate link.

### Containment record (draft-hold build, 20 Nov 2026)

Held out `51-` through `57-` and the seven matching `content/photos/`
directories to `/tmp/hold/`, ran `python3 build.py`, restored.

Build output: `wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `search: 50
guides indexed`, `feed: 51 items`, `redirects: 11 stub(s) (7 retired language)`.

| Check | Result |
|---|---|
| sitemap.xml hits for the 7 drafts | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| built page dirs under docs/ | 0 |
| refs to any draft slug under docs/ | 0 |
| draft photo-ID leak into docs/ | 0 |
| `git status --porcelain docs/` | empty |

**Note on a failed first pass.** An earlier build in this run was killed
mid-flight (`pkill`) after two concurrent builds were started by mistake. That
left `docs/` half-written and produced 7 broken redirect stubs pointing at
non-existent KR/ES targets. `git checkout -- docs/` restored the committed state
and a single clean build reproduced the correct stubs
(`url=../../suspension/leveling-kit-guide.html`) with `git status --porcelain
docs/` empty. **Never run two builds at once, and never kill one mid-write.**

---

## Article 58 — spark plug heat range, seat and reach (`58-spark-plug-heat-range-seat-reach-guide.md`)

**Category:** Engine. **Vehicle:** truck, also suv.
**Drafted:** 20 Nov 2026. **Status:** draft, not published.
**Title:** *Thirteen Spark Plugs, and the Heat Range Number Means Nothing Across Brands*

### Topic selection — queue stale for the 15th run

Items 2–5 are all published (`26-`, `28-`, `30-`, `31-`). Replaced with measured
demand: "spark plug heat range explained" → **321K / 160K / 77K / 15K**.

Spec surface confirmed before committing: `/search/part-type/spark-plugs`
returned **26 real listings**, and the spec block carries heat range, seat style,
reach in both inches and mm, resistor, tip material, core material, center
electrode type, wrench diameter, shorty flag and thread size.

### The finding

**Three listings publish Manufacturer Heat Range: 7 and no two are
interchangeable** — all three NGK:

| Part | Heat | Seat | Resistor | Tip | Reach | Price |
|---|---|---|---|---|---|---|
| NGK R5671A-7 | 7 | Gasket | No | Nickel alloy | 0.750 in. | $6.99 |
| NGK LFR7AIX | 7 | Gasket | Yes | Iridium | 1.043 in. | $9.99 |
| NGK LTR7IX-11 | 7 | Tapered | Yes | Iridium | 0.984 in. | $12.99 |

**Fun fact:** Ford M-12405-35T leaves Manufacturer Heat Range blank, then puts
*"This plug is one heat range colder than stock park plugs"* in its Notes field —
so the number the article is about sits in a free-text field nobody filters on,
while the spec field above it is empty.

### Verified table (13 rows, read live 20 Nov 2026)

| Part | Price | Sold as | Heat | Seat | Resistor | Tip | Reach |
|---|---|---|---|---|---|---|---|
| NGK TR6 | $4.99 | indiv | 6 | Tapered | Yes | Nickel alloy | 0.708 in. |
| NGK R5671A-7 | $6.99 | indiv | 7 | Gasket | No | Nickel alloy | 0.750 in. |
| NGK R5671A-8 | $7.99 | indiv | 8 | Gasket | No | Nickel alloy | 0.750 in. |
| NGK R5671A-9 | $7.99 | indiv | 9 | Gasket | No | Nickel alloy | 0.750 in. |
| NGK R5671A-10 | $7.99 | indiv | 10 | Gasket | No | Nickel alloy | 0.750 in. |
| NGK R5671A-11 | $6.99 | indiv | 11 | Gasket | No | Nickel alloy | 0.750 in. |
| NGK LFR7AIX | $9.99 | indiv | 7 | Gasket | Yes | Iridium | 1.043 in. |
| Brisk RR12S | $11.99 | indiv | 12 | Tapered | Yes | Silver | 0.984 in. |
| ACDelco 19417055 | $11.99 | indiv | **—** | Tapered | Yes | Iridium | 0.689 in. |
| NGK LTR7IX-11 | $12.99 | indiv | 7 | Tapered | Yes | Iridium | 0.984 in. |
| ACDelco 19459511 | $12.99 | indiv | 14 | Tapered | Yes | Iridium | 0.984 in. |
| ACCEL 0416S-4 | $44.96 | set of 4 | 6 | Gasket | Yes | Copper | 0.750 in. |
| Ford M-12405-35T | $64.99 | set of 6 | **—** | Tapered | Yes | Iridium | 0.750 in. |

### Derived arithmetic (script-verified)

- Heat range published on **11 of 13**; missing on ACDelco 19417055 and Ford.
- Seat style: **7 Gasket / 6 Tapered**. Both styles appear at both ends of the
  price range.
- Resistor: **8 Yes / 5 No**; the five No are all NGK R5671A variants.
- Reach span **0.689 – 1.043 in., difference 0.354 in.** Every listing that
  publishes reach publishes it in inches *and* mm and the two always agree.
- Per-plug price **$4.99 – $12.99 = 2.60×**. Sets: Ford $64.99/6 = $10.83,
  ACCEL $44.96/4 = $11.24 — the Ford set is **cheaper per plug** than the ACCEL
  four-pack despite the higher sticker.
- R5671A by heat range: 7→$6.99, 8→$7.99, 9→$7.99, 10→$7.99, 11→$6.99.
  **Cheapest and dearest at the two ends of the range**, spread only 1.14×.

### Emissions framing

Spark plugs are emissions-related, and heat range is the one spec here that can
change combustion. **No listing carries a CARB EO number in its spec block.** A
plug matched to factory spec on thread/reach/seat/heat is a replacement part and
does not alter calibration; the five non-resistor R5671A plugs are sold as racing
plugs and their own product line says so. Stated in all three languages.

### Verification notes

- **`/tmp/nrun.py` and `/tmp/lib.py` were deleted mid-session** (only those two;
  the per-topic extractors survived). Rebuilt both from scratch against the
  BrowserOS Neo MCP handshake — SSE `data:` frames, `Mcp-Session-Id` header,
  `initialize` + `notifications/initialized` before `tools/call`. Verified working
  before continuing research. Tab 609/610 were lost with the old session.
- Ratings and prices read with the head-only pattern around `Part Number:`, never
  a body-wide stars regex.
- Photo duplicate check ran against **all** `content/photos/` dirs including the
  article-57 dir, using an unanchored substring scan. All five photos verified
  free before download and each confirmed by navigating to `/photo/<id>/` and
  reading `document.title`.
- Photo pool for this topic is thin on Pexels — the only literal spark-plug photo
  available is titled "Close-up of Old Rusty Spark Plugs", so it is used as a
  supporting image rather than the hero, and the hero is an engine-bay shot.
- No URL slug change, no AdSense/ads.txt edit, no affiliate link.

### Containment record (draft-hold build, 20 Nov 2026)

Held out `51-` through `58-` and the eight matching `content/photos/` directories
to `/tmp/hold/`, ran `python3 build.py`, restored.

Build output: `wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `search: 50
guides indexed`, `feed: 51 items`, `redirects: 11 stub(s) (7 retired language)`.

| Check | Result |
|---|---|
| sitemap.xml hits for the 8 drafts | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| built page dirs under docs/ | 0 |
| draft photo-ID leak into docs/ (all 5) | 0 |
| `git status --porcelain docs/` | empty |

---

## Article 59 — Mustang 0-60 across 61 years

**File:** `content/articles/59-mustang-0-60-by-generation.md` (DRAFT, never built)
**Category:** Tuning · **Vehicle:** sports-car (`vehicle_also: [truck, sedan]`)
**Title:** *Zero to 60 Across 61 Years of Mustang: Where It Got Slower*
**Published field:** 2026-11-21

### Source

Every figure read live from one published performance index on **21 November
2026**: `zeroto60times.com/vehicle-make/ford-0-60-mph-times/`. That page carries
the whole Ford range, not just the Mustang, in per-model sections of the form
`YEAR Model Trim / 0-60 mph N / Quarter mile N`. Parsed by reading
`document.body.innerText` — the page has **zero `<table>` elements** and zero
`tr`s, so table-based scraping returns nothing. The BrowserOS saved-output file
at `~/.browseros/tool-output/evaluate_in_page-*.txt` holds the full 59,009-byte
body; `/tmp/ford_full.txt` is a copy.

### Population math (verify before editing any count in the article)

| Quantity | Value |
|---|---|
| Entries in `FORD MUSTANG` section | 127 |
| Entries in `FORD MUSTANG CONVERTIBLE` section | 27 |
| Total listed | 154 |
| Announced but unpublished (`0-60 To Be Released`) | 2 (both 2026) |
| Records publishing a 0-60 time | 152 |
| Tuner / concept / one-off entries excluded | 40 |
| **Factory records the article counts against** | **112** |
| Of those, titled pre-2011 | 72 |
| Distinct factory model years | 52 |

Tuner exclusion list used: Roush, Steeda, Kenny Brown, Vortech, Livernois, MRT,
BBK, Baer, Racecraft, Gurney, Beechmont, Sutton, CR Supercars, Kemp, SAAC,
FR500, Experimental (the Boss 351 V10), Kenne-Bell, Rytek, Allen Engine, SVE
Super Stallion, Power House, M81 McLaren, Concept.

**Saleen is NOT in this index.** An earlier version of this note named it; a
grep for `saleen` across all 152 records returns zero. Do not cite it.

The 40 excluded, by exact index name, are in `/tmp/mustang_recs.json` filtered
by the keyword list in the writing script. Re-derive rather than trusting the
count if the index is ever re-read.

### Verified findings

- **Slowest factory Mustang: 1974 Mustang II, 15.5 / 19.2.** Fastest: 2025 GTD,
  2.8 / 10.6. Ratio **5.54×**.
- **1966 Mustang = 10.8.** The 1974 car is **4.7s slower** than a car eight model
  years older, and **1.5s worse in the quarter** (19.2 vs 17.7).
- **1971 Boss 351 (5.8) → 1974 Mustang II (15.5) = 9.7s lost in three model years.**
- **First-gen peak:** Boss 429 **5.3 / 12.3**; only **0.2s** off the 2018 GT
  Performance Pack's 12.1 quarter, half a century later.
- **1985 GT (6.3) still behind 1969 Mach 1 (5.7)** — 16 years, 0.6s.
- **2001 SVT Cobra Competition (4.4) held as the factory benchmark for a decade.**
  2011 GT 5.0 matched it; 2012 Boss 302 beat it at 4.1; 2018 GT PP cleared it at
  3.8.
- **2024 Dark Horse appears three times:** Handling Pack **3.7/12.0**, base
  **4.1/12.5**, Handling Pack Manual **4.2/12.6** — 0.5s spread, same model year.
- **2025 F-150 XLT SuperCrew PowerBoost Hybrid 4X4 = 5.0 / 13.5.** Quicker than the
  1970 Boss 429 (5.3); level with 2008 Bullitt (5.0), 2010 GT Premium (5.0) and
  2005 GT Premium manual (5.0); 1.5s quicker than the 2007 V6 (6.5).
- **Truck ceiling:** 2022 Lightning Lariat ER SuperCrew **3.8**, 2023 Raptor R
  SuperCrew **3.6**, vs 2005 Ford GT **3.5**. Gap 0.1–0.3s.
- **2024 EcoBoost Premium 4.7 beats the 1970 Boss 429's 5.3.**
- **2024 Dark Horse (4.1) beats all 72 pre-2011 factory entries**; nearest is the
  2001 SVT Cobra Competition at 4.4.
- 1964 GT opens at 7.5; 2025 GTD closes at 2.8 → **2.68×** over the full run.

### Corrections made during writing (do not undo)

1. First draft said "127 entries, 22 tuner, 115 factory." **Wrong** — 127 is the
   coupe section only; 154 is the true listing count and 37 the true tuner count.
   Both numbers rewritten.
2. First draft said the Dark Horse "is quicker than every pre-2011 Mustang except
   the 2000 SVT Cobra R at 4.6 — actually quicker than that one too." Confusing
   and mis-stated; replaced with the verified "all seventy-five of them" line.
3. First draft said the Dark Horse at 4.1 "is slower than the 2018 GT PP at 3.8."
   True but misleading — the Dark Horse has three listings and one of them is
   3.7. Replaced with the three-row spread table, which is the better story.
4. First draft said the 2013 GT 5.0 varies "a seventh of a second" between coupe
   and manual. **Wrong** — it is 5.1 vs 4.4, a **full second**. Also removed the
   word "coupe", since the index does not say what gearbox the 5.1 car had.
5. Changed "2.7×" to "2.68×" for arithmetic accuracy.
6. **The 37/115 population split was wrong.** 37 came from an incomplete
   keyword list. The true exclusion is **40**, leaving **112 factory records**,
   of which **72** are pre-2011 (not 75). Every sentence quoting a count —
   seo_desc, the EN lede, the section intro, "all seventy-two of them", "across
   a hundred and twelve entries", and the KR/ES ledes — was rewritten. Verified
   by script against `/tmp/mustang_recs.json`; re-run before editing any count.
7. The title said "Nine Generations." The index times **52 distinct factory
   model years** and has no generation labels at all, so "nine" was invented.
   Title changed to "Across 61 Years of Mustang" in all three languages.
8. Claim "it took until 2018 for a regular production Mustang to beat 4.4" was
   misleading — 2012 already beat it (Boss 302, 4.1). Rewritten to say 2011
   matched, 2012 beat, 2018 cleared by three tenths.
9. "Saleen" was named among excluded tuners but appears **zero times** in the
   index. Removed from the article and from this note.
10. Truck names shortened to the exact index strings: "2022 F-150 Lightning
    Lariat Extended Range **SuperCrew**", "2023 **Raptor R SuperCrew**".

### Photos

Six Pexels images, all verified by navigating to `/photo/<id>/` and reading
`document.title`, all confirmed unused against the existing 197 photo IDs:

| ID | Title as published by Pexels |
|---|---|
| 2994380 | Red Ford Mustang |
| 16063063 | Shelby Mustang Car |
| 32434665 | Vintage Mustang at Arras Car Show |
| 10390687 | A Vintage Car at a Parking Lot |
| 16284856 | Black Ford Mustang on Street |
| 19948562 | Back View of a Black Ford Mustang on a Street in City |

Sidecars are one line each with a trailing newline (verified with `wc -l` and
`xxd` on the last byte). Rejected: 22815218 (404 on the CDN).

**Hero order:** `photos.py::find_photos` sorts filenames, so the lowest number is
the hero. Files were renamed to `01-` through `06-` to put the on-topic red
Mustang (2994380) first and the generic vintage car (10390687) third. Renaming
touched only the prefix — the Pexels ID is preserved in the filename, which is
what keeps duplicate detection working against the other 197 IDs in the repo.

### Constraints honoured

- No price, review count or spec invented. No product spec table — this article
  cites no parts, only published performance figures.
- No URL slug change, no AdSense/ads.txt edit, no affiliate link.
- Commission disclosure present on EN, KR and ES.

### Length

EN 1,789 words / 10 `###`. KR 741 hangul. ES 377 words.

### Containment record (draft-hold builds, 21 Nov 2026)

Held out `19-`, `24-` through `59-` to `/tmp/hold/`, ran `python3 build.py`,
restored, then re-ran with only `59-` held to `/tmp/hold3/`, and once more to
`/tmp/hold5/` for the final clean build.

| Check | Result |
|---|---|
| sitemap.xml hits for `mustang-0-60` | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| built page dir under docs/sports-car/ | only `index.html` |
| `docs/img/photos/mustang-0-60-by-generation` | absent |
| `grep -rl mustang-0-60-by-generation docs/` | no matches |
| clean rebuild without the draft | 58 articles, 94 html, 80 sitemap urls, 59 feed items |

**Build-safety note:** `build.py` calls `shutil.rmtree(docs/)` first, so it is
normal for `docs/` to show 1 HTML file mid-build — that is not a hang. Never
start a second build while one is running, and never kill one mid-write: that is
what corrupted `docs/` on 20 Nov. Wait on the PID (`kill -0 $PID`), not on
`pgrep -f "python3 build.py"` — the latter matches the wait loop's own shell
wrapper and never exits.

---

## Article 60 — F-150 0-60 across 34 years

**File:** `content/articles/60-f150-0-60-by-generation.md` (DRAFT, never built)
**Category:** Engine · **Vehicle:** truck (`vehicle_also: [sports-car, suv]`)
**Title:** *The F-150 Hit 5.1 Seconds in 2004 and Then Stood Still for Eighteen Years*
**Published field:** 2026-11-21

### Source

Same index and same parse as article 59, read live **21 November 2026**:
`zeroto60times.com/vehicle-make/ford-0-60-mph-times/`. The F-150 sits in four
sections — `F-150 REGULAR CAB` (16), `F-150 SUPERCAB` (23), `F-150 SUPERCREW`
(42), `F-150 LIGHTNING` (5) — for **86 entries**. Body text is at
`/tmp/ford_full.txt`; parsed records at `/tmp/f150_recs.json`.

### Population math

| Quantity | Value |
|---|---|
| Entries across the four F-150 sections | 86 |
| Announced but unpublished (`0-60 To Be Released`) | 4 (all 2026) |
| Records publishing a 0-60 time | 82 |
| Tuner / specialist excluded | 5 |
| **Factory records the article counts against** | **77** |

Excluded by exact name: `1994 J&M Performance Ford F-150 SVT Lightning`,
`1998 Roush Stage 2 F-150 Regular Cab`, `2004 Roush Stage 3 Ford F-150
SuperCab`, `2020 Mil-Spec Ford F-150 Baja XLT SuperCrew`, `2023 Ford F-150 XLT
FP700`.

### Verified findings

- **2004 SVT Lightning 5.1 / 13.6 is the pre-2022 floor.** Tied only by the 2017
  Raptor SuperCab (5.1 / 13.8). Nothing beat it until the **2022 Lightning Lariat
  Extended Range SuperCrew at 3.8 / 12.5** — 18 model years.
- **Slowest entry overall: 1997 XLT SuperCab 4X4, 10.4 / 17.9.** 1997 is the only
  model year where **no listing is quicker than 8.3** (all seven).
- **Widest single-year spread: 2004, 4.7s** (9.8 XLT Regular Cab vs 5.1 Lightning)
  — still the widest with the Roush removed.
- **2010 Raptor: 5.4L 8.3 vs 6.2L 6.6 = 1.7s** inside one year and one trim name.
- **2011: EcoBoost FX4 SuperCrew 6.0 beat SVT Raptor SuperCrew 6.6.**
- **2018 diesel is not the slow one across the board.** Platinum SuperCrew Diesel
  4X4 7.7 is 2.2s behind the XLT SuperCrew 4X4 at 5.5, but the XL SuperCab Diesel
  (7.1) is *quicker* than the gas XL SuperCab (7.6). State both or neither.
- **1997 drivetrain delta is 0.5s, not 1.1** (XLT SuperCab 9.9 vs 4X4 10.4). The
  year's real gap is 2.1s, quickest (Lariat SuperCab 8.3) to slowest.
- **2025 XLT SuperCrew PowerBoost Hybrid 4X4 = 5.0 / 13.5** beats every SVT
  Lightning (7.1, 5.8, 5.6, 5.2, 5.1) and every Raptor except the two Raptor Rs
  at 3.6.
- **2021 has 8 listings, all SuperCrew**, five within 0.1s. It is the second-most
  crowded year; **2018 has 9**.

### Corrections made during writing (do not undo)

1. Cut three invented specs about the 2004 Lightning — "supercharged",
   "two-wheel drive", "regular cab with no back seat". The index states none of
   them. Same cut in KR and ES.
2. "Exactly as quick as a supercharged truck from the Bush administration" —
   unsourced rhetorical flourish, replaced with "a truck from 2004".
3. Claimed 1997 was "four years after the truck it replaced was quicker" — the
   index has no 1996 F-150 at all. Rewritten to name the missing 1997 Lightning
   and the skip from 1994 to 1999.
4. Said the "choice between 2WD and 4WD was worth more than a second" — it is
   **0.5s**. Rewritten, and the year's true 2.1s gap added.
5. Said 2021 was "no single year as crowded" — **2018 has 9 listings to 2021's
   8**. Rewritten.
6. Said "a 5.0-litre V8 King Ranch and a 2.7 EcoBoost XLT are 0.1s apart" — the
   index never names the King Ranch's engine, and the real delta is 0.1s between
   *other* 2021 rows. Sentence removed; the true 0.1s cluster named instead.
7. Said the 2018 diesel "was the slowest engine in the lineup" — the gas **XL
   SuperCab at 7.6 is slower than the diesel XL at 7.1**. Rewritten with both.
8. Said the 2021 King Ranch "is also the most expensive one" — no price data in
   the index. Changed to "sits at the top of the range".
9. 2017 Raptor SuperCab quarter is **13.8**, not 13.9. Table corrected.
10. A frontmatter edit joined the `fun_fact` and `category` lines onto one row.
    Caught by parsing the block with `yaml.safe_load` — always do this before
    committing a new article.

### Photos

Six Pexels images, each identity verified by navigating to `/photo/<id>/` and
reading `document.title`, all confirmed unused against the existing 203 IDs:

| Prefix | ID | Title as published by Pexels |
|---|---|---|
| 01 | 38953358 | Vintage Red Ford Ranger F150 Truck Close-Up |
| 02 | 39483481 | Vintage Truck Parked in Houston Downtown |
| 03 | 31859157 | Vintage F150 Truck on a Rural Road at Sunset |
| 04 | 8066253 | Person Driving a Black Ford F 150 on Dirt Road |
| 05 | 34188797 | Classic Pickup Truck Racing on Drag Strip |
| 06 | 33336584 | Ford F-150 Pickup Truck at Dealership Lot |

Rejected: 29780802 (CDN returned "Source is unreachable"). Resolution is set by
`photos.py:::configure` before the build, which rewrites the `<img>` width and
height; captures were 1200×627 at `h=627&fit=crop`.

Hero order runs oldest-to-newest: 38953358 (the F-150 heritage shot) leads, and
the dealership photo of a current truck closes the set.

### Constraints honoured

- No price, review count or spec invented. No product table — this article cites
  no parts, only published performance figures.
- No URL slug change, no AdSense/ads.txt edit, no affiliate link.
- Commission disclosure present on EN, KR and ES.
- The disclosure conflict is still unresolved and still surfaced: 0 of 50
  published articles carry it, the site runs AdSense, and an earlier instruction
  said to remove it. Kept here per the standing rule.

### Length

EN 1,466 words / 8 `###` / 3 tables. KR 1,313 hangul. ES 833 words.

### Containment record (draft-hold build, 21 Nov 2026)

Held `51-` through `60-` to `/tmp/holdB/`, ran one `nohup python3 build.py`,
restored.

| Check | Result |
|---|---|
| sitemap.xml hits for `f150-0-60` | 0 |
| feed.xml hits | 0 |
| search-index.json hits | 0 |
| `grep -rl "f150-0-60\|mustang-0-60" docs/` | 0 files |
| clean rebuild without the drafts | 50 articles, 72 sitemap urls, 51 feed items |
| `git status --porcelain docs/` after rebuild | empty (byte-identical to HEAD) |

**Note on a pre-existing containment leak found and fixed this run:** the
working tree's `docs/` had been built with drafts 51–58 *included* (80 sitemap
urls against HEAD's 72). Every count and containment check above was taken
after rebuilding clean. Check `git status --porcelain docs/` before committing —
a non-empty result means a previous build published a draft.

### Verification script

`/tmp/verify60.py` holds all 40 numeric assertions with expected values and
reports mismatches. It caught two errors above. Re-run it after any edit to a
figure in this article.

---

## Article 61 — Ranger 0-60 across 42 years

**File:** `content/articles/61-ranger-0-60-by-generation.md` (DRAFT, never built)
**Category:** Engine · **Vehicle:** truck (`vehicle_also: [suv, sports-car]`)
**Title:** *The 2021 Ranger Raptor Was Slower Than a Ranger From 1993*
**Published field:** 2026-11-21

### Source

Same index and parse as articles 59 and 60, read live **21 November 2026**.
Ranger appears in four sections — `FORD RANGER REGULAR CAB` (5), `FORD RANGER
SUPERCAB` (9), `FORD RANGER SUPERCREW` (11), `FORD RANGER DOUBLE CAB` (3).

**One external fact used and verified separately:** the T6 Ranger is
`Production 2011–present, Model years 2019–present (North America)`, read from
Wikipedia's *Ford Ranger (T6)* article the same day. That is what explains the
2013/2016 diesel entries and the 2001→2013 gap. Do not assert the gap without
this.

### Population math

| Quantity | Value |
|---|---|
| Ranger entries in the index | 28 |
| Untimed (`0-60 To Be Released`, 2026) | 1 |
| With a published time | 27 |
| Non-factory excluded | 3 |
| **Factory records** | **24** |
| Distinct model years | 11 |
| Model years with no entry (1982–2024) | 32 |

**Note the parser drops the untimed 2026 entry**, so `/tmp/ford.json` holds 27
Ranger rows, not 28. The article says 28 listed / 27 timed, which is correct
against the page; a script reading only `ford.json` will see 27 and look wrong.

Excluded by exact name: `1996 Ranger SVT V8 Regular Cab (Prototype)` 7.2,
`2002 Ranger Thunderbolt SLP SuperCab` 6.5, `2021 Ranger MS-RT 2.0 EcoBlue 213
SuperCrew 4X4` 8.7.

### Verified findings

- **2021 Raptor 2.0 EcoBlue SuperCrew 4X4 = 10.2.** A **1993 XLT Regular Cab =
  8.3**, so the halo truck is **1.9s slower** than a truck 28 years older.
- **2021 Raptor is 4.1s slower than the 2019 XL STX SuperCab at 6.1** — the
  volume work truck of its own generation.
- **2021 Lariat Tremor SuperCrew 4X4 = 7.0**, three-plus seconds quicker than the
  Raptor in the same model year.
- **2021 has the widest single-year spread in the dataset: 4.0s** (7.0 → 11.0).
  Next: 2016 at 1.8, 1993 at 1.6. **Tightest is 2019 at 0.6.**
- **All five diesel entries have no quarter-mile time — and they are the only
  five such records in the whole set.** All five sit among the seven slowest.
  This is a measurement difference, not a verdict; say so.
- **2013 and 2016 entries are all diesel Double Cabs** (12.1, 10.1, 11.9) — the
  global T6 truck, never sold in the US.
- **2024 Raptor = 5.5 / 14.3**, the quickest factory Ranger in the index. That is
  **4.7s quicker than the 2021 Raptor** and 2.8s quicker than the 1993 XLT.
- **2024 spread is 1.1s** across four trims (5.5 / 5.9 / 6.2 / 6.6).
- **Ten of the fourteen pre-2019 factory Rangers are quicker than the 2021
  Raptor.**
- **The two quickest pre-2019 entries are both excluded tuners** — SLP at 6.5 is
  quicker than the SVT prototype at 7.2. Get that order right.

### Corrections made during writing (do not undo)

1. First draft said "every one of the six slowest is a diesel." **Two of the six
   are the 1982 and 1983 trucks at 14.8.** Rewritten.
2. First draft said "five of the six diesel entries" — **there are five diesel
   entries total, and all five lack a quarter.** Rewritten in EN, KR and ES.
3. First draft said "four of the six slowest are diesel." True, but it
   undersells the finding and invites an argument about rank. Replaced with
   "all five are among the seven slowest," which is exact.
4. First draft said the 1993 comparison was "against the *slowest* part of the
   Ranger's early record." **1982 and 1983 at 14.8 are slower than 1993's 8.3.**
   Rewritten to the accurate and stronger claim: the excluded tuners are the
   only pre-2019 entries beating 1993 by more than a second, so removing them
   makes the comparison fair rather than generous.
5. All six photo captions rewritten. The originals asserted model years and test
   locations the images cannot support. Captions now describe only what is
   visible plus figures already verified above.

### Photos

Six Pexels images, each title verified by `evaluate_in_page` with
**`settle: true`** (without it the call returns only footer noise), all checked
against the 209 previously-used IDs:

| Prefix | ID | Title as published by Pexels |
|---|---|---|
| 01 | 16058145 | Ford Ranger Pick-up Truck |
| 02 | 16058149 | Orange Ford Ranger in City |
| 03 | 31124855 | Racing Ford Ranger Car |
| 04 | 31905071 | Ford Raptor Offroad Adventure in Urban Setting |
| 05 | 16058146 | Back View of Ford Ranger |
| 06 | 31124853 | Off-road Ford Truck in Autumn Forest Setting |

Rejected: **38970630** (a fire truck despite appearing in the Ranger search),
**16539442** ("Red Classic Ford F-250 Ranger" — an F-250 *trim* called Ranger, a
different vehicle), **14325401** (F-150), plus every generic non-Ford pickup in
the results.

### Constraints honoured

- No price, review count or spec invented. No product table.
- No URL slug change, no AdSense/ads.txt edit, no affiliate link.
- Commission disclosure present on EN, KR and ES.

### Length

EN 1,447 words / 9 `###` / 4 tables. KR 1,290 hangul. ES 780 words.

### Containment record (draft-hold build, 21 Nov 2026)

Held `51-` through `61-` (11 drafts) to `/tmp/holdC/`, ran one
`nohup python3 build.py`, restored.

| Check | Result |
|---|---|
| clean rebuild | 50 articles, 72 sitemap urls, 51 feed items, 50 indexed |
| `ranger-0-60` in sitemap / feed / search-index | 0 / 0 / 0 |
| `grep -rl` all three draft slugs in `docs/` | 0 files |
| `docs/img/photos/ranger-0-60-by-generation` | absent |
| `git status --porcelain docs/` | empty (byte-identical to HEAD) |

### Verification script

`/tmp/verify61.py` — 60 assertions, **must be run from `/tmp`** (it opens
`ford.json` by relative path). It caught the diesel-count errors above. Three of
its own assertions were initially wrong (dict identity comparison, a reversed
ordering, and expecting 28 rows from a parser that drops the untimed entry) — a
failing test is not automatically an article bug. Re-read the index before
"fixing" the article to match it.

---

## Article 62 — Bronco 0-60 across 46 years (with a 25-year hole)

**File:** `content/articles/62-bronco-0-60-by-generation.md` (DRAFT, never built)
**Category:** Engine · **Vehicle:** truck (`vehicle_also: [suv, sports-car]`)
**Title:** *The Bronco's Fastest Version Took 56 Years to Arrive, and One Package
Moved It Two Seconds*
**Published field:** 2026-11-21

### Source

Same index and parse as 59–61, read live **21 November 2026**. Two sections:
`FORD BRONCO` (20 rows) and `FORD BRONCO SPORT` (3 rows).

### Population math — the exclusions are the whole point

| Quantity | Value |
|---|---|
| Rows across both sections | 23 |
| Untimed (2026 Bronco + 2026 Bronco Sport) | 2 |
| With a published time | 21 |
| Bronco Sport (different vehicle) | 2 |
| Body-on-frame timed | 19 |
| Prototypes | 2 |
| **Factory records** | **17** |
| Distinct model years | 7 (1978, 1980, 1988, 1996, 2021, 2022, 2024) |

**The Bronco Sport must be excluded.** It is a compact crossover sharing only
the badge; its 2021 Badlands ran **6.2**, which would tie the quickest real
Bronco of that year and mislead in both directions. Say the exclusion out loud in
the article, because a reader who checks the index will find those rows.

Excluded prototypes: `1966 Bronco (Prototype)` at **21.2** (slowest thing in the
section, and the source of the 56-year span) and `1994 White Lightning
(Prototype)` at **7.7**.

### Verified findings

- **The same 2021 trim, three listings:** First Edition **8.0**, First Edition
  4-Door **8.3**, First Edition **w/ Sasquatch Package 6.3**. Package delta
  **1.7s** vs the two-door and **2.0s** vs the four-door.
- **2021 factory set: 6.2, 6.3, 6.5, 6.6, 7.0, 7.7, 8.0, 8.3 — spread 2.1s.**
  The **First Edition (4-Door) at 8.3 is the slowest of the eight**, despite the
  name.
- **Old Bronco ran backwards twice:** 1978 **13.7** → 1980 **14.1** (newer truck
  0.4s slower, same trim name), then 1988 **10.0** (**4.1s quicker than 1980**),
  then 1996 **11.3** (**1.3s slower than 1988**).
- **1996 XL is the only factory Bronco with no quarter-mile time.**
- **2022 Raptor 4-Door = 5.8 / 14.6**, quickest factory Bronco ever, 0.4s ahead
  of the 2021 Wildtrak and **15.4s** ahead of the 1966 prototype.
- **2024 is two entries: Heritage 7.3, Badlands w/ Sasquatch 8.4 — both slower
  than the 2021 Wildtrak.** The fastest Bronco year is 2022.
- **8 of the 17 factory records are 2021** — nearly half the record from the year
  the nameplate returned.
- **No Bronco entries 1996→2021.** That is the nameplate not existing, not
  missing data. Do not describe it as a gap in the source.

### Corrections made during writing (do not undo)

1. Said the 1988 XLT was "a 4.1-second improvement" — **13.7→10.0 is 3.7**. The
   4.1 figure is **1980→1988** (14.1→10.0). Rewritten to name 1980.
2. Said the 1996 XL "was slower than every Bronco after 2020 by more than three
   seconds." **The nearest is 8.4 (2024 Sasquatch): 11.3−8.4 = 2.9.** Rewritten
   to "at least 2.9 seconds."
3. Headed a section "2021 is the busiest single year in the entire Ford index"
   and wrote "no other Ford nameplate has that many." **False — the F-150 has
   9 in 2018** (and 7 in 1997 and 2011; Mustang peaks at 7). The eight-Bronco
   figure is correct only after excluding the two Bronco Sports; the raw count
   is 10. Retitled "2021 holds almost half the entire Bronco record" and framed
   against the F-150's nine.
4. **An edit that removed the false claim also silently deleted the line
   "Here is the whole year, quickest first."** Caught on re-read; restored. Check
   for dropped transitions whenever an Edit removes a whole sentence.
5. Six photo captions rewritten. The first draft claimed "the 4-door carried a
   quarter-mile penalty in every 2021 listing" — **the 4-door First Edition at
   16.5 was actually quicker through the quarter than the two-door at 16.6**.
   Replaced with the two verified quarter figures. One image (36413628) was
   replaced with 10680864 because its title did not confirm it was a Bronco.

### Photos

Six Pexels images, all title-verified and unused against 215 prior IDs:

| Prefix | ID | Title as published by Pexels |
|---|---|---|
| 01 | 15784450 | Ford Bronco Parked in Yard |
| 02 | 29088925 | Modern Ford Bronco SUV on a Sunny Day |
| 03 | 33448378 | Front View of Red Bronco SUV Outdoors |
| 04 | 13811113 | Back View of a Ford Bronco |
| 05 | 31078543 | Ford Bronco at Omani Rocky Terrain |
| 06 | 10680864 | Ford Bronco on the Parking Lot |

Rejected: **31078529** ("Modern Ford Bronco **Sport** SUV") — the crossover this
article explicitly excludes. Also rejected: 36413628 (unconfirmed Bronco),
10695899 (a warning sign), 29753516 (interior only).

### Length

EN 1,510 words / 9 `###`. KR 1,340 hangul. ES 800 words.

### Containment record (21 Nov 2026) — and a concurrency failure worth recording

**The first attempt at this build was corrupted.** Two builds were started
concurrently: a `nohup ... &` chain that never launched, followed by a second
launch while a build from an earlier wait loop was still running. Both wrote to
`docs/` at once, and `git status --porcelain docs/` came back with **7 modified
files** — the `/kr/` and `/es/` redirect stubs had flipped from pointing at
English twin pages to pointing at *live KR/ES pages*.

That is `inventory_retired_langs()` (build.py:2149) working exactly as designed
and being fed corruption: it reads the **previous** `docs/` tree to regenerate
those stubs, so a half-written tree produces wrong stubs. The fix was
`git checkout -- docs/`, confirm zero builds running, then exactly one build.

| Check | Result |
|---|---|
| `ps aux \| grep [b]uild.py` before starting | 0 |
| rebuild | 50 articles, 72 sitemap urls, 51 feed items, "retired languages: 7 url(s) stubbed" |
| `bronco-0-60` / `ranger-0-60` / `f150-0-60` / `mustang-0-60` in sitemap, feed, search | 0 / 0 / 0 / 0 |
| `grep -rl` those slugs in `docs/` | 0 files |
| `docs/img/photos/bronco-0-60-by-generation` | absent |
| `git status --porcelain docs/` | **empty** |

**Two process traps confirmed again this run:**

1. `pgrep -f "python3 build.py"` matches nothing — the process shows as
   `Python build.py` (capital P, macOS framework build). Wait on the captured
   `$!` or `kill -0`, never on a pattern.
2. `cmd1 && cmd2 &` backgrounds the **entire chain**, so `nohup python3 build.py
   > log 2>&1 &` placed after `&&` may never run at all — the log stays 0 bytes
   and no process exists. Start the build as the first command of its own call.

### Verification script

`/tmp/verify62.py` — 68 assertions. Must run from `/tmp` (relative `ford.json`).
It caught all three factual errors above. Re-run after any figure edit.

---

## Article 63 — Focus 0-60 by trim (2000–2024)

**File:** `content/articles/63-focus-0-60-by-trim.md` (DRAFT, never built)
**Category:** Engine · **Vehicle:** sports-car (`vehicle_also: [sedan, truck]`)
**Title:** *A Focus ST-Line Is Four Seconds Slower Than a Focus ST. One Letter
Difference.*
**Published field:** 2026-11-21

### Source

Same index and parse as 59–62, read live **21 November 2026**.

### Population math — the trickiest of the set

**60 timed Focus entries. 6 excluded. 54 factory. 22 model years.**

The exclusions are **not** just the five entries that begin with a tuner name.
The sixth is `2004 Ford Focus Saleen N2O Hatchback` at **5.7** — a **Saleen**
build recorded under a Ford-titled name. A naive `^\\d{4} Ford ` filter keeps it
and reports 55 factory records. Full exclusion list:

| Entry | 0-60 |
|---|---|
| 2002 Jackson Racing ZX3 Hatchback | 8.4 |
| 2003 Supercharged SVT Hatchback | 6.4 |
| 2004 Saleen N2O Hatchback | 5.7 |
| 2004 Roush ZX3 Rally Hatchback | 7.0 |
| 2008 BBR ST 350 | 4.8 |
| 2013 COBB Tuning ST Hatchback | 5.5 |

Note the `2008 Ford Focus ST Mountune` at **5.7** is **kept** — Mountune is a
Ford-approved upgrade package sold through dealers, unlike the six above. If that
judgement is revisited, the 2008 row in the by-year table changes.

| Quantity | Value |
|---|---|
| Factory records | **54** |
| Model years | **22** (2000–2024, missing 2006 and 2007) |
| Factory records with no quarter-mile | **25** |
| Records per model year | 1 to 5 |

### Verified findings

- **The badge trap.** 2021: `Focus ST (Auto)` **5.8** vs `Focus ST-Line Edition
  (MHEV)` **9.7** → **3.9s**. 2023 `ST Track Pack` **5.5** vs 2024 `ST-Line X
  Edition` **9.9** → **4.4s**.
- **2016, 2017, 2018 Focus RS all ran 4.5**, and the 2018 posted **13.3** through
  the quarter — the quickest quarter in the entire Focus record. **No Focus RS
  after 2018.**
- **The RS is 0.6s quicker than a 2004 F-150 SVT Lightning (5.1)** and **1.7s
  behind the quickest Mustang in the index, a 2025 GTD at 2.8**.
- **2024's quickest factory Focus is 9.9** — because the ST-Line X is the *only*
  2024 entry. It is slower than the quickest 2003 Focus (7.2).
- **Slowest factory Focus on record: 2014 1.0T EcoBoost 100 Titanium Estate Wagon
  at 12.3.** That is **6.9s** behind the 2010 RS500 at 5.4.
- Electric: 2013 Focus Electric **10.2**, 2016 **9.9** — both slower than a 2000
  Focus SE at **8.9**.

### Corrections made during writing (do not undo) — nine of them

This is the worst error rate in the series so far. Verify figures before writing,
not after.

1. Population said **55 factory / 23 model years**. Truth: **54 / 22**. Caused by
   keeping the Saleen N2O. Fixed in title, seo_title, seo_desc, EN lede, the
   source paragraph, KR and ES.
2. "Five carry a tuner name" → **six**. Fixed in all three languages.
3. "Two of those excluded cars are quicker than the fastest factory Focus" —
   **false and nonsensical as written.** The BBR at 4.8 is *slower* than the
   RS's 4.5. Paragraph rewritten.
4. "33 of the 55 factory records have no quarter" → **25 of 54**.
5. "23 model years out of 25" → **22 model years, 2006 and 2007 missing.**
6. "entries per year from one to seven" → **one to five**.
7. **"Any of the pre-2011 Mustangs is slower than 4.5" — invented.** The index
   has **four** pre-2011 Mustang entries under 4.5, including a **2007 FR500GT
   at 3.9**. Replaced with the true version: the RS is faster than *most* of the
   Mustang record, not all of it, and the claim now names the FR500GT.
8. "12.3 seconds is **5.1** seconds slower than a 2010 Focus RS" — **6.9**.
   The 2010 car with a published time is the **RS500 at 5.4**; there is no 4.5
   in 2010. Wrong in EN, KR and ES; fixed in all three.
9. Photo captions asserted which years the images showed (27138933, 27138926,
   27138967). The images do not carry that information. Rewritten to describe
   what is visible plus figures already verified.

### Photos

Six Pexels images, title-verified, all unused against 221 prior IDs:

| Prefix | ID | Title as published by Pexels |
|---|---|---|
| 01 | 12745117 | Back of a Red Ford Focus RS with a Spoiler and Stickers |
| 02 | 27561641 | Ford Focus |
| 03 | 12399883 | A Pink Ford Focus Race Car |
| 04 | 27138933 | Silver Ford Focus Car Parked on the Road |
| 05 | 27138926 | A Silver Ford Focus Parked on the Side of a Street |
| 06 | 27138967 | Back of Silver Ford Focus Car Parked in the Street |

Rejected: **14101380** (a Ford Fiesta ST, not a Focus) and 31982175 /
9521320-era interior-only shots.

### Length

EN 1,505 words / 8 `###`. KR 1,300 hangul. ES 790 words.

### Containment record (21 Nov 2026)

One build, `nohup ... &` as the **first** command with `$!` captured.

| Check | Result |
|---|---|
| rebuild | 50 articles, 72 sitemap urls, 51 feed items, "retired languages: 7 url(s) stubbed" |
| `focus-0-60` / `bronco-0-60` / `ranger-0-60` / `f150-0-60` in sitemap, feed, search | 0 / 0 / 0 / 0 |
| `grep -rl` draft slugs in `docs/` | 0 files |
| `docs/img/photos/focus-0-60-by-trim` | absent |
| `git status --porcelain docs/` | **empty** |

### Verification script

`/tmp/verify63.py` — 90 assertions, must run from `/tmp`. Its first run failed
five assertions and **four of the five were genuine article errors**, plus one
was the script not knowing the Saleen exclusion. When a verifier fails, check the
data first; do not assume the test is wrong.

## Article 64 — Explorer 0-60 by generation (DRAFT)

**File:** `content/articles/64-explorer-0-60-by-generation.md` — `status: draft`
**Slug:** `explorer-0-60-by-generation` · **Commit:** `e816f5c`
**Source:** zeroto60times Ford index, read live 21 Nov 2026

### Population

| Step | Count |
|---|---|
| Raw Explorer sections | `FORD EXPLORER` 29, `SPORT TRAC` 2, `ELECTRIC` 1 |
| Untimed (2027 Explorer Electric, "To Be Released") | 1 |
| Timed | 30 |
| Tuner / prototype | 0 |
| **Factory, used in article** | **30** |
| Model years represented | **21** of 35 (1991–2025) |

### Verified figures

1991 Eddie Bauer 4X4 **10.8/17.9** · 1992 **10.5/17.8** · 1994 Limited **10.9/18.0** ·
1995 Eddie Bauer **10.9/17.9**, XLT **11.6/18.2** · 1996 XLT V8 4X4 **8.8/16.8** ·
1997 XLT **8.5/16.5** · 1999 XLT **8.3/16.4** · 2000 XLT 4X2 **8.3/16.2** ·
2001 Sport **8.3/16.3**, Sport Trac **8.5/16.6** · 2002 4X4 **8.8/16.6** ·
2006 V8 **7.9/16.2** · 2007 Sport Trac Limited **8.1/16.3** · 2011 XLT **7.6**, no quarter ·
2012 Limited EcoBoost AWD **7.7/16.1** · 2013 Sport AWD **5.9/14.5** ·
2016 Sport AWD **5.8** no quarter, 2.3T EcoBoost AWD **8.2/16.3**, 2.0T **9.2/16.9** ·
2017 Platinum AWD **5.8/14.4** · 2020 ST **5.2/13.8**, XLT AWD **6.2/14.9**, XLT **6.8/15.3**,
Hybrid Limited **7.7/15.7** · 2022 Timberline AWD **6.4/14.9** · 2023 ST-Line AWD **6.2/14.8** ·
2025 ST **5.1/13.8**, Platinum AWD **5.9/14.5**, Active **6.1/14.7**

### Derived claims (computed, not quoted)

- 10.8 → 5.1 = **5.7 seconds** over **34 model years**
- Running-best trajectory: 10.8 (1991), 10.5 (1992), 8.8 (1996), 8.5 (1997),
  8.3 (1999), 7.9 (2006), 7.6 (2011), 5.9 (2013), 5.8 (2016), 5.2 (2020), 5.1 (2025)
- **1996 step: −1.7** (10.5 → 8.8) · **2013 step: −1.7** (7.6 → 5.9) · 3.4 = **60%** of 5.7
- 2016 spread 9.2 − 5.8 = **3.4** · 2020 spread 7.7 − 5.2 = **2.5** · 2025 spread 6.1 − 5.1 = **1.0**
- Explorer ST vs ST-Line 6.2 − 5.2 = **1.0** (Focus ST vs ST-Line = **3.9**)
- 2011 XLT 7.6 is quicker than 2020 Hybrid 7.7
- 2002 4X4 8.8 equals 1996 V8 8.8 exactly

### Corrections made before publish

1. **"2.9 more arrived between 2011 and 2013" — wrong.** Running-best 7.6 → 5.9 is **1.7**.
   The 2.9 was per-year 2012→2013 (7.7→5.9), not record-to-record. Rewrote EN/KR/ES to
   present two symmetric 1.7 steps, which is the stronger and true framing.
2. "1988 … 4.1-second improvement" (carried style from the Bronco piece) — not applicable
   here; no such claim shipped.
3. EN 1,088 words (under the 1,200 floor) and ES 422 (under 500) — expanded with the
   2020 four-entry lineup table (all four with published quarter-miles) and the
   2016/2020 quarter-mile contrast. No padding: both additions are index-derived.
4. ES table for the 2016 spread was missing; added with the same three figures as EN/KR.

### Photos

| File | Pexels ID | Verified title |
|---|---|---|
| `01-18430075.jpg` | 18430075 | White Ford Explorer Car Parked on a Beach at Sunset |
| `02-12173185.jpg` | 12173185 | Black Ford Suv on Road |
| `03-9727536.jpg` | 9727536 | White Ford Car on Muddy Road |
| `04-13543209.jpg` | 13543209 | Photo of SUV on Dirt Road |
| `05-12173179.jpg` | 12173179 | Steering Wheel in a Ford Car |
| `06-28957912.jpg` | 28957912 | Front View of Ford SUV in Erbil City Street |

Every title read live via `document.title` after navigation. 04 is the only one whose
title does not name Ford; its Pexels tag list does, and the caption does not claim a
model year for it.

### Lengths

EN **1,228** words · 10 `###` · 5 tables · KR 456 words (hangul > 600) · ES **636** words

### Containment

Drafts 51–64 held to `/tmp/held64`, one build, drafts restored. Build reported
`parsed 50 articles`, `sitemap: 72 urls`, `feed: 51 items`, `retired languages: 7 url(s) stubbed`.
`git status --porcelain docs/` → **0**. All six draft slugs grep to **0** files under `docs/`.
No Explorer image under `docs/img/photos/`.

### Verification

`/tmp/verify64.py` — 55 assertions, all pass. **Must be run from `/tmp`** (opens
`ford.json` by relative path; running from the repo raises `FileNotFoundError` and
exits 1 with an empty failure list).

## Article 65 — Taurus 0-60 by trim (DRAFT)

**File:** `content/articles/65-taurus-0-60-by-trim.md` — `status: draft`
**Slug:** `taurus-0-60-by-trim` · **Commit:** `066efa3`
**Source:** zeroto60times Ford index, re-read live 22 Nov 2026

### Population

| Step | Count |
|---|---|
| `FORD TAURUS` section rows | 26 |
| `FORD TAURUS WAGON` section rows (separate section, easy to miss) | 5 |
| Total parsed | 31 |
| Tuner excluded (`1996 Vector Performance Taurus SHO`, 8.2) | 1 |
| **Factory, used in article** | **30** |
| Model years | **15** of 31 calendar years |
| **Missing quarter miles** | **0** — the only fully complete set found so far |

The index splits the Taurus into two sections. The JSON parser merges them; the
article reports them separately, because the wagon list is where the best finding is.

### Verified figures (all re-read live 22 Nov 2026)

1986 LX Wagon **10.7/17.8** · 1988 LX **9.2/17.1** · 1989 SHO **6.7/15.1** ·
1991 SHO **6.6/15.2** · 1992 LX **9.3/16.8**, SHO **6.8/15.2**, LX Wagon **10.5/17.7** ·
1993 GL 3.0L **11.0/17.8**, SHO Boss V Wagon **7.3/15.6** · 1994 GL 3.8L **10.3/17.5**,
LX **9.2/16.8**, SHO **7.6/15.6** · 1996 GL **9.9/17.3**, SHO **7.4/15.5**, LX Wagon **8.9/16.7** ·
1997 LX **8.4/16.3** · 2000 SE **8.2/16.2**, SE Wagon **10.9/18.1** ·
2008 Taurus **6.8/15.5**, X Limited **7.7/16.0** · 2009 AWD **7.1/15.6** ·
2010 SHO **5.2/13.6**, Taurus **7.0/15.3**, AWD **7.4/15.6** ·
2013 SHO **5.2/13.7**, Police Car **5.3/13.9**, V6 **6.6/15.1**, V6 AWD **6.9/15.2**,
2.0 EcoBoost **7.4/15.7** · 2016 2.0 EcoBoost **7.4/15.6**

### Derived claims (computed)

- 1988 LX 9.2 → 1989 SHO 6.7 = **2.5** (the badge's debut)
- 1989 6.7 → 1991 6.6 = **0.1 quicker**; 1991 6.6 → 1994 7.6 = **0.9 slower**
- 1991 6.6 → 2010 5.2 = **1.4** over **19 model years**
- SHO premium: 1992 **2.5**, 1994 **1.6**, 1996 **2.5**, 2010 **1.8**, 2013 **1.4**
- 2008 Taurus 6.8 is **0.2 slower** than the 1991 SHO (17 model years)
- 1993 SHO Boss V Wagon 7.3 beats 1994 SHO sedan 7.6 by **0.3** and 1996 SHO 7.4 by **0.1**
- 1986 wagon 10.7 → 2000 wagon 10.9: **0.2 slower** across 14 model years
- 1996 wagon 8.9 → 2000 wagon 10.9: **2.0 lost**
- 1986 10.7 → 2010 5.2 = **5.5** over 24 model years
- Record steps: 1988 −1.5, 1989 −2.5, 1991 −0.1, 2010 −1.4
- 2013 lineup spread 7.4 − 5.2 = **2.2**
- Slowest 0-60 = **1993 GL 3.0L, 11.0**; slowest quarter = **2000 SE Wagon, 18.1** (different cars)

### Corrections made before publish

1. **"the 2000 SE Wagon is the slowest Taurus in the record" — wrong.** It is the
   slowest through the **quarter** (18.1). The slowest **0-60** is the 1993 GL 3.0L
   at 11.0. Corrected in EN, KR and ES with the distinction stated explicitly.
2. Verifier's own error: asserted 1989→1994 SHO as 1.0 slower; it is **0.9**.
   The 1.0 belongs to 1991→1994. Fixed the assertion, not the article (the article
   already said 1991→1994).
3. Initial `find` on the JSON listed 31 factory rows because the wagon section was
   merged into the sedan count. Re-derived from the two live sections separately.

### Photos

| File | Pexels ID | Verified title |
|---|---|---|
| `01-8152065.jpg` | 8152065 | A Ford Taurus Parked Near a Forest |
| `02-14073068.jpg` | 14073068 | Ford Taurus Parked in Autumn |
| `03-9633660.jpg` | 9633660 | White Sedan Parked on the Parking Area |
| `04-37349031.jpg` | 37349031 | Black Sedan Parked on Urban Streetside |
| `05-29458514.jpg` | 29458514 | White Sedan Parked Outdoors on Dirt Road |
| `06-14073074.jpg` | 14073074 | A Car Covered with Autumn Leaves |

Only **two** of the six titles name a Taurus; Pexels has very little Taurus
coverage. The other four are captioned on the figures, not on the car's identity —
no caption claims a model year for an image that does not show one. Searched
`ford taurus`, `taurus sedan`, `ford taurus wagon`, `taurus sho`, `taurus`,
`ford sedan`, `american sedan`; the taurus-SHO query returned cattle.

### Lengths

EN **1,288** words · 8 `###` · 4 tables · KR 924 hangul · ES **757** words

### Containment

Drafts 51–65 held to `/tmp/held65`, one build, drafts restored. Build:
`parsed 50 articles`, `sitemap: 72 urls`, `feed: 51 items`,
`retired languages: 7 url(s) stubbed`. `git status --porcelain docs/` → **0**.
All draft slugs grep to **0** files under `docs/`. No Taurus image published.

### Verification

`/tmp/verify65.py` — 60 assertions, all pass. Rebuilds the population from
`/tmp/taurus_live.txt` (the live pull), not from `ford.json`. Must be run from `/tmp`.

## Article 66 — Fiesta 0-60 by trim (DRAFT)

**File:** `content/articles/66-fiesta-0-60-by-trim.md` — `status: draft`
**Slug:** `fiesta-0-60-by-trim` · **Commit:** `fc36f88`
**Source:** zeroto60times Ford index, re-read live 22 Nov 2026

### Population

| Step | Count |
|---|---|
| `FORD FIESTA` section rows | 28 |
| Tuner / prototype / mixed-make | **0** |
| **Factory, used in article** | **28** |
| Model years | **15** of 34 calendar years (1989–2022) |
| **With a quarter mile** | **10** (36%) |
| **Without** | **18** (64%) |

The first article in this series with nothing to exclude — every one of the 28 is
a `YYYY Ford Fiesta`. Worth noting as the cleanest population so far.

### Verified figures (re-read live 22 Nov 2026)

1989 XR2 **9.9** · 2005 Diesel **10.8** · 2008 ST Mountune **6.7**, ST500 **7.6** ·
2009 Diesel **14.4**, 1.25 **12.9**, Zetec-S Mountune Ed. **7.6**, 1.4i Style+ **13.4** ·
2010 ECOnetic Diesel **11.9** · 2011 S 1600 **7.9**, SES **9.1/16.9**, SES Sedan **9.5/17.4** ·
2012 SEL Sedan **9.2/16.8** · 2013 Titanium ECOnetic **12.5** · 2014 ST Mountune **6.2**,
ST **6.6/15.0**, EcoBoost **9.7/17.1**, 1.0T **9.4/17.3**, SE Sedan **9.5/17.2** ·
2015 1.0T Sedan **8.6/16.7** · 2016 SE **8.7/16.8** · 2017 ST **6.9/15.1**, ST200 **6.5** ·
2018 Active **9.1** · 2020 ST **6.3**, 1.0T Trend MHEV **9.1** · 2022 ST **6.3**,
1.0T ST-Line Vignale **8.6**

### Derived claims (computed)

- Spread **8.2** (6.2 ST Mountune 2014 → 14.4 Diesel 2009) — wider than the
  Explorer's entire 34-year 5.7 gain
- 2009 intra-year spread **6.8** (7.6 → 14.4) — **widest single-year split of any
  Ford nameplate with ≥4 entries** (verified against the full index: C-Max 2013
  is 7.9 but on 3 entries; Fiesta 2009 is next at 6.8 on 4). Claim scoped and verified.
- 2005→2009 diesel **+3.6 slower**; 2009 diesel is **4.5** slower than the 1989 XR2
- 2009→2010 recovers **2.5**; 2010→2013 slips **0.6**; best diesel still **1.1** behind 2005
- ST: 2014 6.6 → 2017 6.9 (**+0.3**) → 2020 6.3 (−0.6); 2014→2022 net **0.3**
- Mountune value: **0.9** on a 2008 ST, **0.4** on a 2014 ST, **0.0** on a 2009 Zetec-S
- ST200 6.5 is **0.4** quicker than the 2017 ST, but **0.3 slower** than the 2014 ST Mountune
- 2022 ST 6.3 is **0.1** off the 2014 ST Mountune's 6.2
- Badge gap 2022: ST 6.3 vs ST-Line Vignale 8.6 = **2.3**; 2020: ST 6.3 vs MHEV 9.1 = **2.8**
- 2011 sedan 9.5 vs hatchback 9.1 = **0.4**
- Quarter-mile spread **2.4** (15.0 → 17.4), on 10 entries only

### Corrections made before publish

1. **"Three tenths quicker than the 2008 ST500 at 7.6" — wrong.** 7.6 − 6.7 = **0.9**.
   Wrong in EN and KR; both fixed, and the ES summary line was extended to state
   the 0.9 explicitly rather than omitting it.
2. Initial claim framing ("widest single-year split of any Ford nameplate") would have
   been false unqualified — the 1994 Mustang year spans 23.1s across makes but across
   17 entries of *different nameplates*. Re-derived per (year, nameplate) and scoped the
   claim to nameplates with ≥4 entries in that year, which is true.

### Photos

| File | Pexels ID | Verified title |
|---|---|---|
| `01-12310882.jpg` | 12310882 | A Parked Red Ford Fiesta |
| `02-16511322.jpg` | 16511322 | View of a Ford Fiesta ST on a Street in City |
| `03-10733048.jpg` | 10733048 | A Parked Red Car |
| `04-9943259.jpg` | 9943259 | Gray Car Parked in Park |
| `05-7384900.jpg` | 7384900 | A Car Parked on the Roadside |
| `06-10514072.jpg` | 10514072 | Red Car Parked at a Parking Lot |

Only two titles name a Fiesta. Pexels coverage of the Fiesta is thin; the
`fiesta` query returns Mexican party decorations. The other four are captioned on
figures, and no caption claims a model year for an image that does not show one.

### Lengths

EN **1,529** words · 9 `###` · 3 tables · KR 1,196 hangul · ES **973** words

### Containment

Drafts 51–66 held to `/tmp/held66`, one build, drafts restored. Build:
`parsed 50 articles`, `sitemap: 72 urls`, `feed: 51 items`,
`retired languages: 7 url(s) stubbed`. `git status --porcelain docs/` → **0**.
All draft slugs grep to **0**; no Fiesta image published.

### Verification

`/tmp/verify66.py` — 63 assertions, all pass. Rebuilds the population from
`/tmp/fiesta_live.txt` (live pull). Must be run from `/tmp`.

---

## Article 67 — Exhaust cutouts: eight kits and a uniform 15% discount (DRAFT)

**File:** `content/articles/67-exhaust-cutout-guide.md` · **Commit:** `8700225`
**Slug:** `exhaust-cutout-guide` · **Category:** Exhaust · **Vehicle:** truck (+suv, sports-car)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

The supplied queue was stale — items 2–5 already exist as published articles 26, 28, 30 and
31 — so this came from live demand instead. YouTube autocomplete returned a dense cluster
(`exhaust cutout`, `exhaust cutout install`, `exhaust cutout valve`, `exhaust cutout 5.3
silverado`, `electric exhaust cutout`, `exhaust cutout wiring`) and the Silverado search
results carried 115K, 84K, 77K, 66K and 52K views. The site had only passing mentions, in
article 26 at lines 125, 139, 148 and 247.

### Source

Live AmericanTrucks Silverado cutout catalog and individual product pages, all read
**22 November 2026**. Catalog search `?q=cutout` returned **8** kits; the eight product
URLs were harvested from the same page and each was opened individually.

### The finding

**Every one of the eight kits is discounted by exactly 15%.** Computed, not stated:

| SKU | Price | List | Discount |
|---|---|---|---|
| S159140 | $153.00 | $180.00 | 15.0% |
| 303530 | $171.47 | $201.73 | 15.0% |
| S103674 | $172.12 | $202.50 | 15.0% |
| S103673 | $172.12 | $202.50 | 15.0% |
| S159141 | $172.12 | $202.50 | 15.0% |
| S102267 | $181.56 | $213.60 | 15.0% |
| 303522D | $317.27 | $373.26 | 15.0% |
| 303525D | $317.27 | $373.26 | 15.0% |

So the promotion ranks nothing, and the article says so rather than pretending one kit is
the bargain. The ranking comes instead from the one genuinely odd thing in the catalog: at
3-inch the XForce "Control Valve Cutout Kit" (VKV13, S159140) is **$153.00** while the
XForce "Cutout Kit" (VK13, S103674) is **$172.12**.

### Population

Eight kits, four diameters: 2.25" ×1, 2.50" ×3, 3" ×3, 4" ×1.
Price range $153.00–$317.27. Two brands (5 XForce, 3 Granatelli).

### Verified per-kit data

| Kit | Dia | Price | List | SKU | Notes |
|---|---|---|---|---|---|
| XForce Control Valve Cutout Kit | 3" | $153.00 | $180.00 | S159140 | VKV13 |
| Granatelli Single System | 3" | $171.47 | $201.73 | 303530 | aluminized |
| XForce Cutout Kit | 3" | $172.12 | $202.50 | S103674 | VK13 |
| XForce Cutout Kit | 2.50" | $172.12 | $202.50 | S103673 | VK12 |
| XForce Control Valve Cutout Kit | 4" | $172.12 | $202.50 | S159141 | VKV15 |
| Granatelli Cutout System | 2.50" | $181.56 | $213.60 | S102267 | stainless |
| Granatelli Dual System | 2.25" | $317.27 | $373.26 | 303522D | aluminized |
| Granatelli Dual System | 2.50" | $317.27 | $373.26 | 303525D | aluminized |

**Both spec blocks read verbatim**, and they differ — this is what killed the first draft's
claim that they were the same part:

- VKV13 ($153.00): *"Valve and Control Kit Included | Stainless Steel Construction |
  Designed for Fabrication Use | Used for Bypass or Exhaust Dump Application | Universal
  Fit; Some Adaptation May Be Required"*
- VK13 ($172.12): *"Bypasses Your Stock Muffler to Produce a Thick, Throaty Sound | Open
  and Close Cutout Functionality | Exhaust Residue Buildup Is Removed with a
  Self-Cleaning Flange | For Fabrication Uses | Designed for All 1999-2026 Chevy
  Silverado 1500s"*

### Derived claims

- `172.12 − 153.00 = 19.12` (the XForce 3-inch gap)
- `317.27 − 181.56 = 135.71`; `317.27 / 181.56 = 1.750` (dual vs single, Granatelli 2.50")
- Diameter counts and ranges, per the table above
- 15% for all eight, per the table above

### Corrections made during the build

1. **"the catalog's spec blocks for the two read the same" — FALSE.** Wrote it from the
   VKV13 block alone, without reading VK13. When VK13 was read it turned out to sell sound
   and a self-cleaning flange instead of construction. The fun_fact, the section body, the
   "which to buy" advice and both the KR and ES equivalents all had to be rewritten. This
   was the single largest error in the article.
2. "The $19.12 buys you…" framing assumed the dearer kit was worse value. Rewritten to
   describe what each is sold on rather than which is the better buy, since the catalog
   does not establish that.
3. EN ran to 2,230 words on the first pass against a 1,200–1,800 target; trimmed to 1,799
   across several passes with no factual loss.
4. EN was missing the commission disclosure line entirely; added.
5. Two Korean lines contained Chinese characters (`차底下`) where `차체 하부` was meant;
   fixed.
6. `temporary-emergency exceptions` was cited in Sources after being cut from the body;
   collapsed to "repair exception" to match what the article actually says.
7. The Sources note originally said spec language came from "the XForce 3-inch kit"
   singular; corrected to both, and a line added explaining why review counts are omitted.

### Review counts: deliberately not cited

All four XForce SKUs display **21**; both Granatelli SKUs on the same search display **22**.
A count that is identical across every product of a brand is a brand-level aggregate, not a
per-item count, so citing "21 reviews" as if it described the VKV13 would be false. Recorded
in Sources so a later editor does not re-add it.

### Legal sources, read verbatim

- **42 U.S.C. § 7522(a)(3)(A)** — removing or rendering inoperative any emission control
  device installed in compliance.
- **§ 7522(a)(3)(B)** — bars selling/offering/installing any part whose *"principal effect"*
  is *"to bypass, defeat, or render inoperative"* a compliance device.
- **40 CFR 1068.101(b)** — tampering. Manufacturer/dealer up to **$44,539** per engine or
  piece of equipment; anyone else up to **$4,454** each. Repair exception confirmed.
- **Cal. Veh. Code § 27151** — (a) no modification that amplifies noise beyond § 27150 or
  Article 2.5; (b) **95 dbA** safe harbour under **6,000 lb** GVWR, non-motorcycle, tested
  to the most current SAE standard, expressly including *"nonoriginal exhaust equipment."*
  Amended by Stats. 2022, Ch. 295, Sec. 18 (AB 2956), effective **1 January 2023**.

No measured dBA figure is stated for the product itself. The only dBA number in the article
is the statutory 95, and the verifier asserts that.

### Lengths

EN 1,799 words (including tables) · KR 1,359 words / 2,848 hangul · ES 1,935 words.
9 `###` headings, 2 tables. EN primary, KR/ES shorter on the derived discussion.

### Photos

Six, all from Pexels, all verified by title and description before download, all confirmed
1200×627 after:

| File | Pexels ID | Title |
|---|---|---|
| `01-8985514.jpg` | 8985514 | A vehicle elevated on a lift in an auto repair shop |
| `02-34133277.jpg` | 34133277 | Assorted Car Exhaust Parts in Industrial Workshop |
| `03-10551343.jpg` | 10551343 | Person Welding Car |
| `04-8986143.jpg` | 8986143 | Gray Metal Pipe Parts (rusted exhaust under a vehicle) |
| `05-31558500.jpg` | 31558500 | Close-up of Dual Chrome Exhaust Pipes |
| `06-10827691.jpg` | 10827691 | Close Up Shot of a Car Muffler |

Captions are in the sidecars and make no claim the photo cannot support; none of them
purport to show a cutout installed, because none of the photos does.

### Containment record

All 17 drafts moved to `/tmp/held67`, one build, restored. Build signature:
`wrote 50 articles x 1 langs` · `sitemap: 72 urls` · `feed: 51 items` ·
`redirects: 11 stub(s) (7 retired language)`. `git status --porcelain docs/` = **0 lines**.
`grep -c exhaust-cutout-guide docs/sitemap.xml` = 0, as do 64, 65 and 66. No draft photo
directory under `docs/img/photos/`.

### Verifier

`/tmp/verify67.py`, 98 assertions, 0 failures. Covers: structure and the three commission
lines; all eight SKU rows with price, list and diameter; the 15% arithmetic for each; the
diameter-table counts; 19.12 / 135.71 / 1.75; every legal figure and citation; absence of
any dBA figure other than 95; absence of both brand review counts; presence of both
distinct spec blocks; word counts; and the six photos with their captions.

---

## Article 68 — Oil catch cans: fifteen kits, and price that does not follow capacity (DRAFT)

**File:** `content/articles/68-oil-catch-can-guide.md` · **Commit:** `c328c93`
**Slug:** `oil-catch-can-guide` · **Category:** Engine · **Vehicle:** truck (+suv)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

Chosen from live demand, not from the supplied queue (see the Article 67 note — that queue
was stale for the second time). `grep -ril "catch can" content/articles/` returned **zero**
matches across all 67 existing articles, so this is a genuine gap rather than a rewrite.

Autocomplete returned a dense cluster: `oil catch can`, `oil catch can install`, `oil catch
can explained`, `oil catch can benefits`, `oil catch can gdi`. View counts read live off
`ytd-video-renderer` on 22 November 2026: 3.7M, 2.3M, 2.2M, 1M, 1M, 999K, 623K, 230K.

### Source

Live Summit Racing, read **22 November 2026**. The
[Silverado 1500 oil catch can filter](https://www.summitracing.com/search/make/chevrolet/model/silverado-1500/part-type/oil-catch-cans)
returned **15** products; each was opened individually for its spec block.

**AmericanTrucks could not be used for this topic.** Both its search endpoints
(`catalogsearch/result/?q=catch+can` and `search?keywords=`) return a 404 page for this
query, so no AmericanTrucks price appears anywhere in the article. That is a coverage gap
in that retailer, not a sourcing failure.

### The finding

**Capacity and price do not track each other.** The cleanest proof is a within-brand pair:

| Part | Price | Capacity | Dia × H | Finish | Fittings |
|---|---|---|---|---|---|
| Moroso 85529 | $233.97 | 7.50 oz. | 3.00 × 4.00 in | natural | 3/8 in hose barb ×3 |
| Moroso 85533 | $253.99 | 7.50 oz. | 3.00 × 4.00 in | black | 3/8 in hose barb ×3 |

Every spec field is identical except finish. `253.99 − 233.97 = 20.02` — **$20.02 for the
colour**, on a tank of identical capacity.

Cross-brand the same holds: $137.99 K&N 81-0805 holds 6 oz, twice the 3 oz of the $158.39
Mishimoto MMBCC-K2-14. The most expensive listing (PPE 114023000, $359.99) publishes no
capacity figure at all.

### Population — all fifteen, as read

| Part | Price | Capacity | Fitting |
|---|---|---|---|
| J&L 3084D-B | $152.99 | 3 oz. | 3/8 in NPT; driver side |
| J&L 3085D-B | $152.99 | 3 oz. | 3/8 in NPT |
| J&L 3086D-B | $152.99 | 3 oz. | 3/8 in NPT |
| J&L 3085D-C | $152.99 | 3 oz. | 3/8 in NPT; clearcoat |
| J&L 3084D-C | $152.99 | 3 oz. | 3/8 in NPT; clearcoat |
| K&N 81-0805 | $137.99 | 6 oz. | stock |
| K&N 81-0804 | $146.99 | 6 oz. | stock |
| Corsa CC0011 | $138.11 | 3 oz. | quick connect |
| Mishimoto MMBCC-K2-14 | $158.39 | 3 oz. | female threads, size unpublished |
| Mishimoto MMBCC-T1-19 | $179.99 (list $199.99) | 3 oz. | M16 × 1.5 |
| Moroso 85481 | $226.62 | *not published* | 3/8 in hose barb; polished |
| Moroso 85529 | $233.97 | 7.50 oz. | 3/8 in hose barb |
| Moroso 85533 | $253.99 | 7.50 oz. | 3/8 in hose barb |
| Radium 20-0233-FL | $199.99 | 7 oz. | -10 AN O-ring |
| PPE 114023000 | $359.99 | *not published* | 1 in barbs; plastic |

Four capacities in the published set: 3 oz ×8, 6 oz ×2, 7 oz ×1, 7.50 oz ×2, unpublished ×2.

### Verbatim quotes that carry weight

- Corsa: *"Although currently not CARB approved CORSA Performance catch cans may help reduce
  emissions by capturing hydrocarbon emissions"* — the manufacturer stating its own part
  lacks an EO.
- PPE fitment note: *"Does not fit GMC Sierra 3.0L Duramax. Use 114023050 for Sierra 1500
  applications."*
- J&L 3084D-B notes: *"Fits on driver side of engine."*
- Moroso: *"will help increase your engine's performance"* and *"better air equals better
  performance"* — quoted as the manufacturer's airflow argument, **not** repeated as a
  measured gain.
- PPE description on the mechanism: contaminants *"mix with EGR gases, causing harmful
  sticky carbon buildup in the plastic intake manifold, swirl valves, and intake valves."*

### Videos, read 22 November 2026

| Video | Views | Published |
|---|---|---|
| DONSLIFE, "Forced to Remove My Oil Catch Can After Just 5,000 Miles!…" | 230,394 | 21 Oct 2022 |
| LONESTAR HAWAIIAN, "Silverado Oil Catch Can - Did NOT Go According to Plan…" | 218,149 | 6 Jun 2021 |
| "Buyer BEWARE: 2019-2021 Silverado Oil Catch Can - LOUD Hissing" | 73,871 | 20 Jun 2021 |
| "K&N Oil Catch Can 1,000 Mile Update on Silverado 5.3 L" | 34,125 | 2 Jun 2024 |

The DONSLIFE description was expanded and read in full: the stated reason is *"extreme cold
weather made me remove it"* and that emptying daily in freezing temps *"wasn't practical."*
His chapter list runs "Removing the catch can" 1:34, "Inspecting collected oil" 2:35,
"Why remove in winter" 4:23. The video reports the can had collected oil at 5,000 miles.

### Corrections made during the build

1. **Title said "the Two Ways They Disappoint" while the body argues neither owner
   complaint is a failure.** Renamed to "Why Owners Take Them Off" and the matching EN/KR/ES
   headings changed, so the title no longer contradicts the argument.
2. **"no manufacturer in these listings claims [power]" — FALSE.** Moroso's copy says
   "will help increase your engine's performance." Replaced in all three languages with a
   statement that Moroso is the one listing making a performance claim and that it grounds
   the claim in airflow, not a published figure.
3. **Listed Mishimoto MMBCC-K2-14 as "female 3/8-inch NPT".** The listing gives "Female
   threads" with no size. Corrected in EN, KR and ES.
4. **ES table originally used `7.50` where the rest of the ES copy uses a comma decimal.**
   Normalised the table to `7,50`; the verifier's oz-set check had to learn about it.

### Lengths

EN **1,616** words · 6 `###` · 1 table · KR 990 words / 2,214 hangul · ES **1,051** words

### Photos

Six real Pexels photographs, all 1200×627, in `content/photos/oil-catch-can-guide/`.

| File | ID | Caption subject |
|---|---|---|
| `01-37177077.jpeg` | 37177077 | engine bay, intake plumbing exposed |
| `02-9381003.jpeg` | 9381003 | air filter being lifted out |
| `03-8651903.jpeg` | 8651903 | cylinder head, camshaft visible |
| `04-37509621.jpeg` | 37509621 | engine bay with oil can |
| `05-6870297.jpeg` | 6870297 | checking oil on a dipstick |
| `06-1409999.jpeg` | 1409999 | exposed engine under maintenance |

No photo shows a catch can, because Pexels does not have one. Captions describe only what is
in frame and connect it to the text; none claims the part is fitted.

### Containment

18 drafts held to `/tmp/held68`, one build, drafts restored. Build: `parsed 50 articles`,
`wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. `git status --porcelain docs/` → **0**.
Every draft slug greps to **0** in `docs/sitemap.xml`.

### Verification

`/tmp/verify68.py` — **77 assertions, 0 failures**. Covers: structure and three commission
lines; all thirteen table/source prices; the four J&L variants; the 7.50/7,50 decimal
handling; `253.99 − 233.97 = 20.02`; all four view counts and dates; the Corsa CARB quote,
PPE fitment note, J&L side note and Moroso performance quote; absence of dyno/SAE claims;
a **closed-set price check** (any `$x.xx` outside the fifteen verified values fails); the oz
value set; word counts by the house `.split()` rule; and the six photos with sidecars.

Must be run from `/tmp`.

---

## Article 69 — Six 3.73 gear sets, identical specs, and 18 parts none include (DRAFT)

**File:** `content/articles/69-regear-cost-gear-ratio.md`
**Slug:** `regear-cost-gear-ratio` · **Category:** Drivetrain · **Vehicle:** truck (+suv)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

Chosen from live demand, not from the supplied queue — that queue was stale for the **third
time** (its five items are published as articles 25, 26, 28, 30 and 31; see the note at the
top of this file). `grep -ril` found **zero** ring-and-pinion or gear-ratio coverage across
all 68 existing articles, so this is a genuine gap.

Autocomplete returned `4.10 vs 4.56 gears silverado`, `gear ratio for 35 inch tires` and
`best gear ratio for 35 inch tires`. YouTube carried 580K, 523K, 199K and 88K-view videos
on the cluster.

### Source

Live Summit Racing, read **22 November 2026**. Population came from the
[Silverado 1500 ring and pinion filter](https://www.summitracing.com/search/part-type/ring-and-pinion-gears?keyword=silverado),
which reported **20 items** for a 2023 Silverado 1500. Every price, ratio, tooth count,
dimension, inclusion flag and note was read from the product's own spec block on its own
page — never from a search-results tile.

### The finding

**Six 3.73:1 sets for the same GM 8.5/8.6 in. axle agree on every published spec field, and
span $153.89 to $411.99.**

| Set | Price | Ring teeth | Pinion teeth | Ring dia. | Pinion shaft | Splines |
|---|---|---|---|---|---|---|
| Motive GM10-373A | $153.89 | 41 | 11 | 8.500 in. | 1.626 in. | 30 |
| Excel GM85373 | $163.33 | 41 | 11 | 8.500 in. | 1.626 in. | 30 |
| Motive GM10-373 | $240.29 | 41 | 11 | 8.500 in. | 1.626 in. | 30 |
| Richmond 49-0041-1 | $274.00 | 41 | 11 | 8.500 in. | 1.626 in. | 30 |
| USA Standard ZG GM8.5-373 | $300.99 | 41 | 11 | 8.500 in. | 1.626 in. | 30 |
| Yukon YG GM8.5-373 | $411.99 | 41 | 11 | 8.500 in. | 1.626 in. | 30 |

`411.99 − 153.89 = 258.10`. The ratio does not explain that spread.

Three supporting proofs, each independent:

1. **The ratio is arithmetic.** 41 ÷ 11 = 3.727; 41 ÷ 10 = 4.100; 41 ÷ 9 = 4.556; 41 ÷ 12 =
   3.417. Excel calls 41/10 **4.10:1**; Motive calls the same 41/10 **4.11:1**. Same gear,
   two names.
2. **Ratio does not set price within a brand.** Motive's A-suffix GM10-342A (3.42), GM10-456A
   (4.56) and GM10-411A (4.11) are all **$152.99**. The plain line is $240.29 for both ratios.
3. **All 18 inclusion fields are No on every bare set** — installation kit through crush
   sleeve through differential oil. The one Yes is the $711.89 MGK-221 combo, which is
   $558.00 more than the cheapest bare set. The difference is the rest of the parts list,
   not the gears.

**The sharpest finding, added late.** Motive's plain GM10-411 ($240.29) and A-suffix
GM10-411A ($152.99) are the same brand, same 41/10 teeth, same published 4.11:1, same 8.500
in. / 1.626 in. / 30 splines. The plain set's note says *"Will work with ABS ring."* The
A-suffix set's note says *"Will not work with ABS ring."* **The one that costs $87.30 less is
the one carrying the warning.** That is what the article is actually about: the Notes field
does work the spec table cannot.

### Corrections caught before commit

Two, both worth recording because both would have shipped a wrong number:

- **`$558.00`, not `$557.99`.** The first draft asserted `711.89 − 153.89 = 557.99`. That is
  simply wrong arithmetic; the verifier caught it. Corrected in all three languages.
- **A guessed part URL silently served a different product.** I navigated to
  `/part/motive-gear/gm10-411/990534`; Summit redirected it to a Flaming River steering part,
  and a stale read made it look like the GM10-373 page. The previous page's values were
  returned and briefly looked like confirmation. Recovered by searching Summit for the MPN
  and reading `/part/motive-gear/gm10-411/988575` directly. **Lesson: verify item identity
  in-page, not by assuming the URL you typed resolved to what you asked for.**

### What the article does not claim

No installation labour cost, because none was read from a source. No horsepower, durability
or fuel-economy change for any ratio, because no listing publishes one. No claim about which
ratio suits a given tire size — that depends on transmission and use. Emissions: a plain No,
because ring and pinion are drivetrain parts with no CARB Executive Order to check.

### Lengths

EN **1,521** words · 7 `###` · 3 tables · KR 744 words / 1,053 hangul · ES **817** words

### Photos

Six real Pexels photographs, all 1200×627 `.jpeg`, in
`content/photos/regear-cost-gear-ratio/`, each with a sidecar caption describing only what is
in frame. No photo shows a ring and pinion set being installed; captions do not claim it is.

### Containment

19 drafts held to `/tmp/drafthold`, one build, drafts restored. Build: `parsed 50 articles`,
`wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. `git status --porcelain docs/` → **0**.
`regear` greps to **0** in `docs/sitemap.xml`.

### Verification

`/tmp/verify69.py` — **96 assertions, 0 failures**. Run from the repo root. Covers: structure,
section order and the three commission lines; frontmatter completeness and `status: draft`;
all eighteen 3.73 table rows sharing one spec tuple; the six-price set; every ratio division;
the 4.10/4.11 same-gear pair; the 18 inclusion Nos plus the MGK-221 Yes; the three-ratio
one-price table; both ABS-reluctor note variants, the Yukon counter-note and the
plain-vs-A-suffix flip; absence of invented CARB IDs and unsourced performance figures; a
**closed-set price check** that fails on any `$x.xx` outside the verified values, with
`$164.99` allowed **only** inside the correction paragraph; and the six photos with sidecars.

## Article 70 — Twenty-one pinion angle shims, and the brand that charges $25 more for the same angle (DRAFT)

**File:** `content/articles/70-pinion-angle-shim-guide.md`
**Slug:** `pinion-angle-shim-guide` · **Category:** Drivetrain · **Vehicle:** truck (+suv)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

Chosen from live demand, not from the supplied queue — that queue was stale for the **fourth
time** (its five items are published as articles 25, 26, 28, 30 and 31; see the note at the
top of this file). `grep -ril` found **zero** `pinion-angle` coverage across all 69 existing
articles, so this is a genuine gap and the natural sequel to article 69.

Autocomplete returned the `pinion angle shim` cluster; YouTube carried 445K, 420K, 97K and
63K-view videos. A lifted leaf-spring truck is exactly the audience that searches it.

### Source

Live Summit Racing, read **22 November 2026**. Population came from the
[pinion angle shims part-type page](https://www.summitracing.com/search/part-type/pinion-angle-shims),
which reported **201 results**; the first page of 25 was read in full and the 21 parts
covering six brands were carried forward. Every price was read from **that part's own price
element** on its own page — never from a search-results tile, and never from the first
`$x.xx` pair in the page text, which returns cross-sell and shipping add-on prices.

### The finding

**Within five of the six brands, every angle costs exactly the same as every other angle.
The sixth prices by part, and its spread does not follow the angle either.**

| Brand | Parts | Price | Angles |
|---|---|---|---|
| Fishbone Offroad | 4 | $25.49 | 2.5°, 4°, 6°, 8° |
| Calvert Racing | 2 | $30.99 | 2°, 4° |
| Belltech | 6 | $35.99 | 1°, 2°, 3°, 4°, 5°, 6° |
| Tuff Country | 1 | $35.99 | 2° |
| Superlift | 2 | $39.99 | 3°, 6° |
| SPC Performance | 2 | $59.99 | 1°, 1.5° |
| Warrior Products | 4 | $59.99–$84.99 | 2°, 4°, 6°, 6° |

Belltech spans the entire useful street range in six parts at one price. SPC charges $59.99
for half a degree of difference (1° and 1.5°). Warrior runs a **$25.00 spread** across four
parts, and its two 6° shims — 800052 at $68.99 and 800062 at $84.99 — are **$16.00 apart**
while differing in the published fields only by width.

Second finding: the *Width (in.)* field publishes one dimension of three. Superlift carries
length, flat-vs-contoured face and axis convention in prose only (*"Shims measure 2 in. x
4.750 in. Shims have 1 flat side and 1 contoured side."*), and Tuff Country carries centre-pin
inclusion in prose only (*"Shims include 3/8 in. center pins."*). No listing here has a length
field at all.

### Two defects caught before commit

- **A stale count.** The draft said "nineteen listings" twice and "sixteen of the twenty-one
  read 2.500 in. or 3.000 in. or 2.000 in." The table has **21** rows and the width split is
  **16 / 2 / 3**. Corrected; the verifier now fails on both.
- **Three of five photo captions described photographs I had not opened.** Caption 02 claimed
  "a person crouched at the side of a car"; the image is a **Toyota badge close-up**. Caption
  04 claimed a technician at a service bay; the image is a **BMW on a lift in a white-tiled
  garage**. Caption 05 claimed the rear exhaust and underbody; the image is a **garage door
  with a car's tail light and a stack of tyres**. All five were replaced with photographs I
  opened and read one by one, and every caption now describes only what is in frame.

### What the article does not claim

No installation labour cost, because none was read from a source. No claim about which angle
a given lift needs — that depends on the measured driveline angle, and the article says so.
No load rating, torque spec or service life, because none of the twenty-one listings publishes
one. Emissions: a plain No, because a shim is a suspension part with no CARB Executive Order
to check.

### Lengths

EN **1,465** words · 7 `###` · KR 399 words / 894 hangul · ES **607** words

### Photos

Five real Pexels photographs, all 1200×627 `.jpeg`, in `content/photos/pinion-angle-shim-guide/`,
each with a sidecar caption describing only what is in frame. Photograph 04 shows an actual
rear leaf spring pack and axle tube; no photograph shows a shim being fitted, and no caption
claims it does.

### Containment

20 drafts held to `/tmp/hold`, one build, drafts restored. Build: `parsed 50 articles`,
`wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. `git status --porcelain docs/` → **0**.
`pinion` greps to **0** in `docs/sitemap.xml`.

Note: the hold list is computed from frontmatter (`status != published`), not from a fixed
filename range. Articles 19 and 24–50 are published now, so the older 19/24–50 hold list is
obsolete; the live drafts are 51–70.

### Verification

`/tmp/verify70.py` — **103 assertions, 0 failures**. Run from the repo root. Covers: structure,
section order and the three commission lines with the file ending on one; frontmatter
completeness and `status: draft`; the spelled-out count in the H1 matching the 21 table rows;
every row price in the verified set; a **closed-set price check** over the whole document;
per-brand price uniformity for the five flat brands and four distinct Warrior prices; the
$25.00 spread and the $16.00 two-6° gap recomputed from the table; the 16/2/3 width split both
in the table and in the prose; material counts 12/8/1 recomputed from the table; the Superlift
and Tuff Country note quotes; absence of stale "nineteen" counts, invented CARB IDs and
unsourced performance figures; jpg/sidecar basename pairing, the five removed photo IDs, and a
caption-length floor; and 5 photos with 5 sidecars.

## Article 71 — Slalom is gone from both magazines that used to publish it (DRAFT)

**File:** `content/articles/71-instrumented-test-metrics-guide.md`
**Slug:** `instrumented-test-metrics-guide` · **Category:** Engine · **Vehicle:** truck (+suv, sports-car, sedan)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

Requested by the user as **"0-60, brake test, slalom"**. `grep -ril` found **zero**
slalom, brake-test or braking-distance coverage across all 70 existing articles, so the
metric cluster is a genuine gap even though nine articles already quote 0-60 figures.

Autocomplete confirmed demand for the exact cluster, including the compound query
`slalom and figure 8 test`:

- `slalom test` → `slalom test car`, `slalom test drive`, `slalom test pick up`, `hilux slalom test`, `bmw slalom test`, `mercedes slalom test`
- `figure 8 test` → `figure 8 tested`, `figure 8 driving test`, `figure 8 driving test car`, `slalom and figure 8 test`
- `skidpad test` → `skidpad test`

### Source

Two **primary** sources — the outlets' own published testing methodology, read live
**22 November 2026**:

- Car and Driver, "Car and Driver's Comprehensive Car Testing Explained," Dave
  VanderWerp, updated 20 Jan 2026, `/features/a32018270/how-we-test-cars/`
- MotorTrend, "How MotorTrend Tests Cars," `/about-us/how-motortrend-tests-cars`

Not used: the `zeroto60times.com` index that articles 60-66 draw their 0-60 figures
from. It was checked and publishes **only** 0-60 and quarter mile — 760 mentions of
"0-60" and 673 of "quarter" on the Ford page, and **zero** of braking or slalom. It
cannot support a braking or handling claim, so it is not cited here.

### The finding

**Slalom appears nowhere in the published procedures of either outlet.** Searched, not
assumed: `indexOf('slalom')` returns **-1** on both pages.

| Outlet | Handling test it publishes | What it reports |
|---|---|---|
| Car and Driver | 300-foot skidpad | Average lateral g, both directions |
| MotorTrend | Figure eight (two 200 ft circles, centres 500 ft apart) | Lateral g 0.60-1.20, lap 21-31 s, average g |

Supporting findings, all read from those pages:

- **C/D reports the second-best of six stops, not the best**, to avoid rewarding a
  one-off; the sixth stop comes after ~1 mile of cooling to reveal brake fade.
- **0-60 includes 1-foot rollout**, ~0.3 s, subtracted since a 2019 procedure change —
  so every published time is about 0.3 s quicker than a true standing start.
- **The two outlets use different standard days.** C/D corrects to 60 °F sea level;
  MotorTrend corrects per SAE J1349 to 77 °F. Their figures are not interchangeable.
- **Almost every car laps a skidpad faster counterclockwise**, because the driver sits
  on the inside and less load shifts to the stressed outside tyres.

### Two verifier false failures (not article defects)

- The table cell reads `Average of **the best run…**`, so a lower-case search missed it.
- `CARB EO` appears once, inside the Korean negation (시험 방법에 CARB EO가 걸리는 일은
  없고). The check was narrowed to assert no EO *number* exists, which is the real risk.

### What the article does not claim

No acceleration, braking or cornering figure for any vehicle beyond the two examples
the outlets themselves use (F-150 Raptor R, Mercedes-Benz G-Class from C/D). No claim
that either procedure is better — differences are reported, not ranked. No slalom number
for any car, because no source read publishes one. The headline is explicitly scoped to
*these two pages as published on that date*, not to every publication. Emissions: a
plain No, because a test method carries no CARB Executive Order.

### Lengths

EN **1,339** words · 6 `###` · 4 tables · KR 752 words / 1,939 hangul · ES **1,224** words

### Photos

Five real Pexels photographs, all 1200×627 `.jpeg`, in
`content/photos/instrumented-test-metrics-guide/`. Each was opened and read before its
caption was written — the check that failed on article 70. Frames: a race car on a
circuit, chequered flags, a drilled front brake disc with a red caliper, a line of
traffic cones, and a race car being worked on in a paddock. No photo shows a slalom
being timed, and no caption claims one is.

### Containment

21 drafts held to `/tmp/hold` (selected by frontmatter `status != published`), one
build, drafts restored. Build: `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. `git status --porcelain docs/` → **0**.
`instrumented`, `slalom` and `skidpad` each grep to **0** in `docs/sitemap.xml`.

### Verification

`/tmp/verify71.py` — **102 assertions, 0 failures**. Covers: structure and section
order; frontmatter with `status: draft`; H1 not vehicle-framed; the slalom-absence
claim; every C/D and MotorTrend procedure detail quoted; the 140 ft / 200 ft braking
examples; the skidpad and figure-eight dimensions; both source URLs and the read date;
absence of unsourced performance figures and EO numbers; absence of the commission line
(AdSense only); word-count floors per language and no hangul in ES; the two-outlet
comparison table; the emissions answer in all three languages; and 5 photos with 5
sidecars whose basenames pair up.

---

## Article 72 — Seven U-joints, two axes, and a millimetre column that doesn't agree with its own inches (DRAFT)

**File:** `content/articles/72-u-joint-spec-two-axis-guide.md`
**Slug:** `u-joint-spec-two-axis-guide` · **Category:** Drivetrain · **Vehicle:** truck (+suv, sports-car)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

Chosen to fill a genuine blank slate. `grep -ril` for u-joint, universal joint and
driveshaft across the existing 71 articles returned **0-2 incidental mentions** — no
article treats driveline joints as its subject.

Demand verified via YouTube autocomplete before writing, then view counts read live:

| Query | Top videos' views |
|---|---|
| `u joint replacement` | 5.8M, 1.6M |
| `bad u joint symptoms` | 1.5M, 725K |
| `u joint vs cv joint` | 306K, 239K |

### Source

Seven parts, each read live off **its own** Summit Racing listing on **22 November
2026** — the spec block and that part's own price element, not search-result text and
not a category page. Population from a
[keyword search for "u-joint"](https://www.summitracing.com/search?keyword=u-joint),
which returned **25 product links**.

| Part | Price | Style | Cap A/B (in.) | Length A/B (in.) | Greasable | Solid | Snap ring |
|---|---|---|---|---|---|---|---|
| MOOG 369 | $13.99 | Spicer 1310 | 1.063 / 1.063 | 3.220 / 3.220 | **Yes** | No | not published |
| Spicer 5-153X | $18.99 | Spicer 1310 | 1.063 / 1.063 | 3.218 / 3.218 | **Yes** | No | External |
| Spicer 5-1310X | $19.99 | Spicer 1310 | 1.062 / 1.062 | 3.219 / 3.219 | **No** | No | External |
| Spicer 5-1350X | $26.99 | Spicer 1350 | 1.188 / 1.188 | 3.625 / 3.625 | No | No | External |
| MOOG 348 | $28.99 | **1310→1350 combination** | **1.063 / 1.188** | **3.218 / 3.622** | Yes | No | not published |
| Spicer 5-760X | $30.99 | Spicer 1310-WJ | 1.188 / 1.188 | **2.188 / 2.188** | No | **Yes** | **Internal** |
| Sikky U-JOINT1350 | $35.99 | Spicer 1350 | 1.188 / 1.188 | 3.625 / 3.625 | No | No | External |

### The finding

**The cheapest 1310 is not the one with a grease fitting.** At the same published style
code — `Spicer 1310` on both — the **Spicer 5-1310X at $19.99 reads
`Greasable = No`** while the **Spicer 5-153X at $18.99 reads `Greasable = Yes`**.
Dimensions differ only in the third decimal (1.062 vs 1.063 cap; 3.219 vs 3.218
length). The 5-1310X is the **Life Series** line and the 5-153X the **Light Duty**
line, and nothing in the spec block explains the consequence. `Greasable` is the field
that does, and it is the field most easily skipped.

Supporting findings, each verified:

1. **The second axis is only for one part in seven.** Six joints publish identical
   Axis 1 / Axis 2 pairs. **MOOG 348 does not** — 1.063/1.188 cap and 3.218/3.622
   length — because it is a conversion joint, stated in its own listing as
   `Spicer 1310 to Spicer 1350 combination`.
2. **A style name is not a dimension.** Spicer 5-760X carries `Spicer 1310-WJ`, is
   **1.031 in. shorter** than the other 1310 (2.188 vs 3.219 in.), has the 1350 cap
   size at 1.188 in., reads `Solid = Yes`, and uses **internal** snap rings where
   every other joint here is external.
3. **MOOG publishes no `Snap Ring Type` field at all** on either of its two parts,
   while all five Spicer/Sikky parts publish `External` or `Internal`. Reported as
   "not published", not inferred.
4. **The millimetre column is truncated, not rounded.** Of the **16** distinct
   inch/mm pairs, **15** are inch × 25.4 truncated to two decimals
   (`1.188 → 30.17`, not 30.18; `3.625 → 92.07`, not 92.08). The **16th does the
   opposite**: MOOG 369's `3.220 in.` reads **81.79 mm**, where truncation gives 81.788
   truncated = 81.78. So the conversion is not applied one way, and a dimension read in
   mm can be up to 0.01 mm shorter than the same dimension read in inches.

### What the article does not claim

- **Not** that $22.00 is the spread of the catalog — that is the spread of these seven,
  from the first page of 25 links.
- **No** torque, load rating or service interval, because **none of the seven listings
  publishes one**. All seven quoted fields are fields that exist on the page.
- **No** inference of snap-ring type from cap type; "not published" means absent.
- **No** claim about Summit's internal conversion code — only what the 16 published
  pairs do.
- **No** CARB claim beyond an absence: no listing carries a CARB or EO field, which is
  an absence in the data, not a ruling about any vehicle.

### Excluded, and why it matters

Five further products from the same search were read and **excluded on their
`Part Type` field**, because it reads `U-Joint Fasteners` or `Steering U-Joints,
Couplers and Rag Joints` rather than `U-Joints`: Strange U1610HD ($94.99, a girdle),
Lares 200/201/202 (rag joints) and Borgeson 990012 ($76.99, rag joint). A girdle and a
rag joint are not universal joints.

### Lengths

EN **1,404** · KR **897** (1,626 hangul) · ES **1,306**. 22 `###` subheads, 8 tables.

### Photos

`content/photos/u-joint-spec-two-axis-guide/` — five frames, each **downloaded and
opened** before captioning: `01-8986137` (vehicle on a two-post hoist, driveshaft and
U-joint visible from below), `02-7568431` (greasy hand holding a bare metal component),
`03-8651900` (front arch with wheel and liner removed), `04-37175105` (rear leaf spring
pack and axle), `05-7019602` (mechanic under a car with a work lamp). Pexels has no
U-joint product photography — searches for `universal joint`, `propeller shaft` and
`yoke` returned pipe fittings, aircraft propellers and oxen — so no caption claims a
U-joint is shown where one is not.

### Containment

Drafts selected by frontmatter `status != published` (**22** files, 51–72), one build,
drafts restored. Build: `parsed 50 articles`, `wrote 50 articles x 1 langs`,
`sitemap: 72 urls`, `feed: 51 items`, `redirects: 11 stub(s) (7 retired language)`.
All 22 draft slugs grep to **0** in `docs/sitemap.xml` and **0** draft HTML pages exist
in `docs/`.

**Note for next time:** the hold selector must read the whole file, not a fixed
`read(1200)` head — the first attempt truncated long frontmatter-matter blocks,
misclassified 23 published articles as drafts and pulled live content out of the build,
and had to be restored before building cleanly. Read the file in full and regex
`^status:` across it.

### Verification

`/tmp/verify72.py` — **147 assertions, 0 failures**. It re-derives every figure from a
`PARTS` table of the seven verified rows: min/max/spread, the $7.00 1310→1350 step, the
$9.00 Sikky premium, the $1.00 greasable inversion, the 1.031 in. length gap, the
16-pair millimetre count with truncation at 15 and half-up at 6, and the single
non-truncating exception pinned to MOOG 369's 3.220/81.79. Also covers: structure and
section order; `status: draft`; the two exclusion `Part Type` values and the three named
excluded parts; exactly 7 Summit part links and the read date; absence of torque,
load-rating and CARB-EO invention; absence of the commission line (AdSense only); no
Silverado framing; 5 photos with 5 paired sidecars.

---

## Article 73 — Seat style decides which lug nut spec rows exist at all (DRAFT)

**File:** `content/articles/73-lug-nut-seat-style-spec-guide.md`
**Slug:** `lug-nut-seat-style-spec-guide` · **Category:** Wheels & Tires · **Vehicle:** truck (+suv, sports-car, sedan)
**Status:** draft · **Date:** 2026-11-22

### Why this topic

**The standing queue was checked first and is entirely stale.** Items 1-5 map to
articles that are all `status: published` — 25, 26, 28, 30, 31 — so there was nothing
to write from it. Under the standing "continue making content" authorization this
topic was generated from live demand instead.

Chosen for a genuine blank slate: `grep -ril` across all 72 existing articles returned
**0** for `thread pitch`, `conical seat` and `acorn`, and **1** for `lug nut` (a passing
mention in `04-wheels-buying-guide`).

Demand read live via YouTube autocomplete and result view counts:

| Query | Evidence |
|---|---|
| `lug nut torque` | autocomplete: `lug nut torque specs`, `...torque wrench`, `...torque multiplier`, `...torque sticks`, `...torque specs chevy silverado 1500` |
| `lug nut seat types` | 292K, 246K, 47K, 46K, 42K views on top results |
| `conical vs ball seat lug nuts` | 49K, 9.3K, 9.2K views |

### Source

Nine parts, each read live off **its own** Summit Racing listing on **22 November
2026** — the spec block and that part's own price element. Population from two keyword
searches, `lug nut set` and `shank lug nut`, **26 product links each**.

| Part | Price | Set | Thread | Seat | Conical type | OAL | Shank L/D | Washer | Wrench |
|---|---|---|---|---|---|---|---|---|---|
| MR 5350K5 | $20.99 | 20 | 1/2-20 | Conical 60° | Bulge | 0.87 | — | No | 3/4 in. / 19 mm |
| MR 5358K5 | $20.99 | 20 | 9/16-18 | Conical 60° | Bulge | 0.87 | — | No | 3/4 in. / 19 mm |
| MR 5450K5 | $27.99 | 20 | 1/2-20 | Conical 60° | Bulge | 1.42 | — | No | 3/4 in. / 19 mm |
| Summit SUM-755564 | $36.99 | 20 | 1/2-20 | Conical 60° | Bulge | 1.38 | — | No | 3/4 or 13/16 in. |
| McGard 64000 | $15.99 | 4 | 1/2-20 | Conical 60° | Standard | 1.50 | — | No | 13/16 in. |
| McGard 64073 | $28.99 | 4 | M14×1.5 | Conical 60° | Bulge | 1.64 | — | No | 22 mm only |
| Cragar A-27802-4 | $15.99 | 4 | 7/16-20 | **ET/Ultra conical 60° with shank** | **Standard with shank** | **—** | 0.30 / 0.62 | No | 3/4 in. |
| Weld 601-1426 | $22.99 | 4 | 1/2-20 | **Shank** | **—** | **—** | 1.38 / 0.69 | **Yes** | 13/16 in. |
| MR 5096PK8 | $95.99 | 32 | M14×2.0 | **Shank** | **—** | **—** | **—** | **Yes** | **—** |

### The finding

**The seat style field gates which other fields exist.** Across all nine, the split is
not approximate:

| Seat | Parts | Publishes conical type | Publishes OAL | Washer included |
|---|---|---|---|---|
| Conical 60° | 6 | **6 of 6** | **6 of 6** | **No on 6 of 6** |
| Shank | 2 | **0 of 2** | **0 of 2** | **Yes on 2 of 2** |

**No row publishes both an overall length and a shank dimension.** A conical nut seats
on a 60-degree taper, so overall length is a real dimension; a shank nut seats on a
straight bore with a captive washer, so shank length and diameter are the dimensions
that matter and overall length is not the spec. The field set follows the geometry —
so comparing the two families on overall length compares a number to a blank, and the
blank is a different part, not a missing measurement.

The Cragar is the hybrid that proves the rule: seat `ET/Ultra conical 60° with shank`,
conical type `Standard with shank`, publishes shank 0.30/0.62, publishes **no** OAL.

Second finding — **set price and unit price rank two parts almost opposite ways.** Both
1/2-20, conical 60°, steel, chrome, 6-point: McGard 64000 at **$15.99 for 4 = $4.00 a
nut**; MR 5350K5 at **$20.99 for 20 = $1.05 a nut**. The cheaper purchase at the till
costs **3.8× more per nut** — 1.31× the price for 5× the count. Across all nine the
per-nut spread is **$1.05 to $7.25 ($6.20, 6.9×)** while set prices run $15.99 to
$95.99. The **$95.99 set of 32 is $3.00/nut, cheaper per nut than the $15.99 set of
four at $4.00** — different thread and seat, so it will not fit the same vehicle.

Third: two MR sets share thread, seat, conical type, material, colour, head and wrench
size, differing in overall length (0.87 vs 1.42 in.) and price ($20.99 vs $27.99). The
**$20.99 one is the open-end design** — $7.00 for a through-hole.

### What the article does not claim

- **Not** that nine parts represent the category — two pages of 26 links were read.
- **No torque figure anywhere,** because torque belongs to the vehicle, not the nut, and
  none of the nine listings publishes one. The verifier fails on any `ft-lb`/`Nm` match.
- **"Not published" means the field is absent from the listing** — not zero, not inferred
  from the seat style.
- **No load rating, tensile or material grade,** because no listing publishes one.
- **No CARB claim** beyond an absence: none of the nine carries a CARB or EO field.

### Lengths

EN **1,420** · KR **976** (1,651 hangul) · ES **1,227**. 15 `###` subheads, 7 tables.

### Photos

`content/photos/lug-nut-seat-style-spec-guide/` — five frames, each **downloaded and
opened** before captioning: `01-4062370` (polished five-spoke wheel with five fasteners
visible), `02-6503529` (steel wheel, lug holes with bare-metal counterbores), `03-28867253`
(bins of loose hardware-store bolts), `04-35612803` (dark multi-spoke alloy, fasteners set
deep between spokes), `05-5086485` (chrome wheel on a blue car). Pexels has no lug-nut
product photography; no caption claims a specific nut is shown.

### Containment

Drafts selected by frontmatter `status != published` reading **the whole file** (**23**
files, 51-73), one build, drafts restored. Build: `wrote 50 articles x 1 langs`,
`sitemap: 72 urls`, `feed: 51 items`, `redirects: 11 stub(s) (7 retired language)`.
All 23 draft slugs grep to **0** in `docs/sitemap.xml`, **0** draft HTML pages exist in
`docs/`, and `git status --porcelain docs` → **0**.

### Verification

`/tmp/verify73.py` — **132 assertions, 0 failures**. It re-derives every per-nut figure
and ratio from a `P9` table of the nine verified rows: the 3.81× unit ratio, the 1.31×
price / 5× count relation, the $6.20 and 6.9× spread, the $3.00 vs $4.00 inversion, and
the 6-of-6 / 0-of-2 field-presence rule. Also covers the no-row-has-both rule, exactly
9 Summit part links, the read date, absence of any torque/load/tensile figure, absence
of the commission line (AdSense only), no Silverado framing, and 5 paired photo
sidecars.

**Verifier bug fixed this run:** six false failures, all checker error — bold spans
ending in a period (`**3.8× more per nut.**`) defeated substring matches written without
one, and `load rating` / `stud engagement` were banned as bare substrings while appearing
legitimately in the sentence declaring them absent. Replaced with numeric-adjacency
regexes, the same fix applied to article 71's CARB check.

---

## Article 74 — loaded strut vs bare shock spec guide

**File:** `content/articles/74-loaded-strut-vs-bare-shock-spec-guide.md` (status: draft)
**Category:** Suspension | **Vehicles:** truck, suv, sedan, sports-car

### Why this topic

Chosen from live demand after the standing queue's five items proved already published
(25, 26, 28, 30, 31 — all `status: published`). YouTube view counts read live:
**3.6M** ("Why Not to Buy a Cheap Quick Strut Assembly"), **331K** (Monroe Quick-Strut
installation tips), **226K** (Monroe Quick-Strut complete assembly), **210K**
("I REFUSE TO INSTALL THESE AS A PROFESSIONAL MECHANIC"), **181K** (Corolla strut
replacement). Autocomplete cluster: `shocks and struts`, `shocks and struts vs coilovers`,
`shocks and struts replacement`, `quick strut assembly`.

This is a **spec-forensics** piece in the same family as 72 (U-joints) and 73 (lug nuts),
and the first Suspension entry in it. Article 70 covers pinion-angle shims; nothing on
the site covered dampers at all.

### Source

Twelve `Shocks and Struts` listings, read **22 November 2026** from each product's own
spec block and its own price element on the live Summit Racing site. Population from
three keyword searches: `quick strut assembly` (28 links), `kyb excel-g strut` (25),
`bilstein 5100 shock` (25).

| Part | Type | Price | Extended | Collapsed | Boot |
|---|---|---|---|---|---|
| KYB 343127 | bare | $37.99 | 13.58 | 8.66 | No |
| KYB 236001 | bare | $69.99 | 19.65 | 12.87 | No |
| SUM-SA11081 | loaded | $75.99 | — | — | Yes |
| KYB 3350090 | bare | $96.99 | 19.36 | 13.19 | No |
| SUM-SA15180 | loaded | $97.99 | — | — | Yes |
| Monroe 171347L | loaded | $104.99 | 17.93 | 13.62 | Yes |
| SUM-SA11071 | loaded | $109.99 | — | — | Yes |
| Bilstein 24-185776 | bare | $123.99 | 24.37 | 14.88 | Yes |
| Monroe 172248 | loaded | $128.99 | 24.98 | 19.83 | Yes |
| Monroe 172292 | loaded | $131.99 | 21.19 | 15.20 | **No** |
| Monroe 272729 | loaded | $132.99 | — | — | Yes |
| Monroe 172949 | loaded | $155.99 | — | — | Yes |

### The finding

**The expensive part publishes less.** All 4 bare shocks publish extended *and*
collapsed length; only 3 of 8 loaded assemblies publish either. Same for mounts: 3 of 4
bare publish an upper mount, **0 of 8** loaded do.

Monroe's own Quick-Strut line rules out "brand house style" — it splits 3 publish / 2 not,
and the two silent ones are the $132.99 and the **$155.99**, the dearest part in the set.
The $128.99 172248, $27.00 cheaper, publishes both numbers.

Travel (extended − collapsed), computed from two published fields, runs 4.31 in. (Monroe
171347L) to **9.49 in. (Bilstein 24-185776)** — a 5.18 in. spread, more than double. On
five of eight loaded assemblies that comparison cannot be run at all.

### Correction caught before commit

My first draft claimed boot inclusion *did* split by type — "every one of the eight reads
Boot Included: Yes. Every bare shock reads No." Both halves are false. The $131.99 Monroe
172292 is loaded and reads `No`; the bare Bilstein reads `Yes`. Rewritten in all three
languages to state the real rule: boot inclusion is the one field that does **not** follow
part type, and 7/8 loaded vs 3/4 bare is the accurate count. `/tmp/verify74.py` now
asserts both counts and bans the two wrong phrases.

### What the article does not claim

- No spring rate, damping force, gas pressure, installed height or torque figure is
  quoted — none of the twelve listings publishes one.
- No torque figure at all: torque belongs to the vehicle, not the damper.
- No claim twelve parts represent the category; three search pages were read.
- No CARB/EO field exists on any of the twelve; stated as an absence, not a ruling.

### Lengths

EN 1,322 / KR 955 (1,734 hangul) / ES 1,169 words. Three EN tables.

### Photos

`content/photos/loaded-strut-vs-bare-shock-spec-guide/` — 5 frames, all Pexels with
sidecars: `01-34357291` (a shock and its coil spring separated on a bench — the exact
step a quick strut removes), `02-8986137` (underside of a car on a two-post lift),
`03-34277924` (custom suspension assembly on a workshop floor), `04-13393008` (bare coil
spring on fabric), `05-9562265` (single coil spring). Captions describe only what is
visible; none asserts a specific brand is shown.

### Containment

Frontmatter `status: draft` **24** held to `/tmp/hold`, one build, drafts restored.
Build: `wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. Article 74's slug greps to **0** in
`docs/sitemap.xml`; `docs/suspension/loaded-strut-vs-bare-shock-spec-guide.html` does
**not** exist. 0 leaked fragments across all `docs/**/*.html`.

### Verification

`/tmp/verify74.py` — **149 assertions, 0 failures** on first run. Re-derives all seven
travel figures from the `P12` extended/collapsed pairs, the 4-of-4 / 3-of-8 / 0-of-8 /
3-of-4 / 2-of-4 field-presence rules, the 7-of-8 and 3-of-4 boot counts, both price
ranges, the $38.00 and $27.00 gaps, exactly 12 Summit part links and 3 search links, the
read date, absence of any torque/spring-rate/damping figure, absence of the commission
line (AdSense only), no Silverado framing, and 5 paired photo sidecars.

## Article 75 — sway bar diameter, hollow vs solid

**File:** `content/articles/75-sway-bar-diameter-hollow-vs-solid.md` (status: draft)
**Category:** Suspension | **Vehicles:** truck, suv, sports-car, sedan

### Why this topic

Requested as a **cornering comparison** in the format of a Korean Short ("독일 3사
최고의 코너링은?", 1분CAR) — a head-to-head on handling. A lap-time or "which corners
best" piece is not sourceable: nobody publishes instrumented cornering data for these
parts, and inventing a ranking is exactly what the standing rules forbid. So the
comparison was moved onto the hardware that decides the outcome and **does** publish
numbers — bar diameter and construction.

Keywords verified live before writing: `how to measure sway bar diameter`, `sway bar too
stiff`, `sway bar or no sway bar`, `rear sway bar upgrade`, `hollow vs solid end links`.
View counts: **2.6M** ("Are Aftermarket Sway Bars Worth It?"), **4.4M / 2.2M / 1.1M**
(end-link replacement), **94K**, **88K** (Whiteline before/after), **55K**.

Article 53 (`53-sway-bar-end-link-spec-guide.md`) covers end-link **length** — 8.500 in.
Length vs 4.560 in. Sleeve Length. This piece is bar **diameter and construction**. No
overlap.

### Source

Twelve `Sway Bars` listings, read **22 November 2026** from each product's own spec block
and its own price element on the live Summit Racing site. Population from one keyword
search (`sway bar`, **25 product links**), filtered to `Part Type = Sway Bars`. Five
brands: QA1, Hellwig, Summit, UMI, Classic Performance. Twelve for twelve.

### The finding

**Two listings publish the same 1.125 in. bar as 28.58 mm and as 29.00 mm.** A second
pair turns 1.313 in. into 33.33 mm (Summit) and 33.35 mm (Hellwig). An inch is 25.4 mm
exactly, so 1.125 → 28.5750 and 1.313 → 33.3502. Summit's 29.00 is **+0.4250 mm** off;
its 33.33 is −0.0202 mm off. Ten of the twelve convert within 0.01 mm; the two that do
not are both Summit. **The millimetre figure is the one forums and autocomplete use**, so
the unit people quote most is the one that disagrees most.

Supporting findings:

1. **QA1 52870 ($214.99) and QA1 52816 ($845.99) publish identical field sets** — same
   1.250 in., hollow, 4130 chromoly, front, fixed, black. **$631.00 apart (3.94×).** The
   published specs do not distinguish them; the difference lives in fitment data.
2. **All four hollow bars publish no wall thickness** (0 of 4). Hollow stiffness depends
   on outside diameter *and* wall thickness, so the catalog gives the outer number and
   stops — even though the diameter it does publish invites the d⁴ calculation.
3. **d⁴ stiffness ratios** computed from the published diameters: 1.000→1.375 in. is
   **37.5% more diameter but 3.57× the stiffness**; 1.000→1.125 is 1.60×; 1.125→1.313 is
   1.86×.
4. Construction does not drive price: hollow spans $214.99–$845.99, solid $152.99–$717.99.

### What it does not claim

- No lap time, no "corners best", no handling verdict. The d⁴ ratios are labelled as
  standard mechanics under equal material and arm length, **not** a prediction.
- No bar rate, stiffness figure in lbs/in, wall thickness, arm length, bushing durometer
  or torque figure — none of the twelve publishes one.
- No CARB/EO field on any of the twelve; stated as an absence, not a ruling.
- Twelve bars are a sample from one search page, not the category.

### Lengths

EN 1,418 / KR 1,066 (1,786 hangul) / ES 1,345 words. Five EN tables.

### Photos

`content/photos/sway-bar-diameter-hollow-vs-solid/` — 5 frames, all Pexels with sidecars:
`01-32152042` (a sway bar bolted across the underside of a lifted truck — visually
confirmed), `02-7019602` (mechanic under a car with a hand lamp), `03-36003974` (vernier
caliper closed on a round bar — visually confirmed, the exact measuring action),
`04-8985514` (car on a two-post lift), `05-40300577` (mechanic inspecting the underside).
Captions describe only what is visible; none asserts a specific brand is shown.

### Containment

Frontmatter `status: draft` **25** held to `/tmp/hold75`, one build, drafts restored.
Build: `wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. Article 75's slug greps to **0** in
`docs/sitemap.xml` and `sway-bar-diameter` matches **0** files anywhere under `docs/`.

### Verification

`/tmp/verify75.py` — **153 assertions, 0 failures**. Re-derives all twelve published-mm
deltas from the inch column (catching a prose slip on the first run: the solid-bar
diameter list omitted CPP7423's 1.250 in., corrected in all three languages), the
10-consistent / 2-inconsistent split, the hollow/solid price ranges, the $631.00 QA1 gap
plus a check that the pair shares every field but price, all five d⁴ ratios, the 12 part
links and 1 search link, the read date, the absences (rate, wall thickness, torque, EO),
and 5 paired photo sidecars.

## Article 76 — best half-ton truck engine, EPA comparison

**File:** `content/articles/76-best-half-ton-truck-engine-epa-comparison.md` (status: draft)
**Category:** Engine | **Vehicles:** truck, suv

### Why this topic

Requested as *"article like this"* against Ben Hardy's **"Which Silverado Engine Is
Best? Let's Find Out!"** (556K views, 3y ago) — a head-to-head of every engine option in
one truck. That is a **format**, not a parts catalog, so the source had to be an
authority that publishes every engine option with a number attached. The EPA's fuel
economy dataset is exactly that: one record per configuration, primary source, no
marketing copy.

Demand verified live. Autocomplete: `which silverado engine is best`, `silverado engine
comparison`, `silverado 5.3 vs 6.2`, `silverado 3.0 duramax vs 5.3`, `silverado 2.7 turbo
vs 5.3`, `f150 3.5 ecoboost vs 5.0`, `which f150 engine is best`, `ram 1500 engine
options`. View counts: **556K** (the source video), **462K** ("Every Half-Ton Truck
Engine Ranked (Best to Worst)"), **108K** ("The ONLY 3 Chevy Silverado Engines That Last
300,000 Miles"), **93K** ("Which Silverado or Sierra Engine Should You Buy?"), **76K**,
**53K**, **32K**. The 462K result is the one that confirms the **cross-brand** version of
the format, which is what this article builds.

Deliberately **not** a "best engine" verdict piece. Power, torque, towing, payload and
reliability are absent from this dataset, so the article ranks only on what EPA actually
publishes and says so in its own section.

### Source

Twenty-four EPA records for **model year 2026**, read **22 November 2026** from
`fueleconomy.gov`, plus twelve model-year-2023 records used only for the year-over-year
section. 2026 is the newest year with complete half-ton listings for all three brands —
2027 exists for Silverado and Ram but not for the F-150, verified live against the
agency's own year index.

Methodology verified against the agency's rendered page rather than assumed:
`fuelCost08` is the **annual** figure (15,000 miles, 45% highway / 55% city, current fuel
prices) and `youSaveSpend` is the **five-year** difference against *the average new
vehicle*, stated as 28 MPG for 2026. Getting that backwards would have mislabelled every
dollar figure in the piece.

### The finding

**The most efficient half-ton engine ranks 18th of 24 on annual fuel cost.** The
Silverado's 3.0 L diesel returns 25 MPG combined — the best in the set — and EPA puts its
annual fuel bill at $3,700. The 5.3 L V8 in the same 2WD truck returns 17 MPG and costs
$3,550. Eight MPG better, $150 a year worse. In 4WD the inversion widens: 23 MPG vs 17,
and $4,000 vs $3,550.

Supporting findings:

1. **Two engines with an identical published rating, $850 a year apart.** Silverado 4WD
   5.3 and 4WD 6.2 both publish 17 MPG; in EPA's unrounded field the 6.2 is the more
   efficient of the two (16.8199 vs 16.7074), and it costs $850 more a year because it is
   rated on premium.
2. **One displacement, three answers.** Ram's 3.0 L I6 turbo across standard 4WD / HO /
   RHO: 20, 17 and 15 MPG; $3,000, $4,400 and $5,000 a year.
3. **"Hybrid" is two technologies in one field.** Seven records carry it — two full
   hybrids and five 48-volt mild hybrids — spanning 24 MPG down to 17.
4. **The Ram 3.0 L is no longer a diesel.** 2023: `Diesel`, 24 MPG. 2026: same
   displacement, cylinders and gearbox, `Regular Gasoline`, 20 MPG. Same label, different
   engine.
5. **Year over year, nothing improved.** Of eleven matched configurations, eight lost fuel
   economy and three were flat. Ford's 3.3 L V6 is gone from the list entirely.

### Corrections caught before commit

The first draft carried three factual errors, all caught by `/tmp/verify76.py`
recomputing from the saved TSV dumps:

- **"Four records carry Hybrid"** — it is **seven**. Two more Ram records and a second
  Ford hybrid were missing, and the quoted spread was six MPG when it is seven.
- **"Both Silverado V8s" carry cylinder deactivation** — there are **three** Silverado V8
  records, not two, and all three have it.
- **"Ten matched configurations, six worse / four flat"** — it is **eleven** matched, and
  **eight worse / three flat**, once the Ram 4WD 3.0 pair is counted.

Separately, the main ranking table was rebuilt from the data after the verifier's new
sort assertion showed row 17 ($3,850) sitting above row 18 ($3,700), and a placeholder
blank row 24 was replaced by the real 24th record.

### What it does not claim

- No power, torque, towing, payload or reliability ranking — none of those fields exists
  in the dataset, and the article says so.
- **No engine price.** EPA publishes a per-vehicle MSRP *range* ($36,900–$63,000 for the
  2WD diesel Silverado, a $26,100 span) that cannot isolate what any engine costs.
- No fuel price per gallon is published on the record, so every dollar figure moves if
  that assumption changes — stated in the article.
- No handling or driving verdict, and no torque figure at all.
- EPA certifications are reported as the standards an engine was certified against, not
  as a ruling that any vehicle is legal to modify.

### Lengths

EN 1,445 prose words plus the 24-row data table / KR 1,169 / ES 1,526.

### Containment

Frontmatter `status: draft` **26** held to `/tmp/hold76`, one build, drafts restored.
Build: `wrote 50 articles x 1 langs`, `sitemap: 72 urls`, `feed: 51 items`,
`redirects: 11 stub(s) (7 retired language)`. The slug greps to **0** in
`docs/sitemap.xml`, `best-half-ton-truck-engine` matches **0** files under `docs/`, and
the distinctive strings `Every Half-Ton` and `16.8199` leak to **0** files.

### Verification

`/tmp/verify76.py` — **205 assertions, 0 failures**. Loads both TSV dumps and re-derives
all 24 annual costs, the $2,500–$6,250 range, the $3,750 and $18,750 spreads, all fourteen
distinct cost values, the diesel's **rank of exactly 18**, the $150 / $450 comparisons,
the 6.2-vs-5.3 unrounded pair and its $850 / $4,250 gaps, the Ram 3.0 trio, the seven
hybrid records and their MPGs, the eight deactivation records, all eleven year-over-year
pairs with the 8/3/0 split, the two lineup changes, the 36 source links, and a table-sort
assertion that the published ranking is monotonic in cost. Also bans any power, torque or
engine-price figure from appearing.
