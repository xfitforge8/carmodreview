"""The prose body of a category hub, below its list of guides.

Why this exists, separately from HUB_INTRO in build.py:

A hub was a heading, a 40-word standfirst and a list of links. The links were
fine -- the hub auto-lists every guide in its category, newest first -- but the
page's own text ran from 142 to 299 words, and most of that was the dek. For a
page whose entire job is to rank for a category term, that is a page with
nothing to rank *with*.

These bodies add the four things a category page can say that its individual
guides cannot:

  * where the money actually leaks in this category,
  * the three fields to check before ordering anything,
  * three guides to start with, and why those three,
  * the one mistake the category is built to let you make.

Every figure below is quoted from a published guide in the same category and
carries the same provenance that guide does -- a listing we read, a filter that
does not add up, a specification the manufacturer published. Nothing here is a
new measurement, and nothing here is a number that appears nowhere else on the
site. Where a category has no honest figure to quote, the prose says what the
guides cover instead of inventing one.

Deliberately one dict per axis rather than one per page: CATEGORY_BODY is keyed
by the category *slug* (so 'engine' covers both Engine and Drivetrain, which
share a hub), and VEHICLE_BODY is keyed by the vehicle slug in vehicles.py.

The markup is returned raw and run through resolve_links(), so `article:<slug>`
resolves to whatever directory that guide was actually built in. A hub and a
guide live in different directories from each other, so a hand-written relative
path here would be a 404 waiting for the next re-filing.
"""

# ───────────────────────────────────────────────────── category hubs


CATEGORY_BODY = {

    'brakes': """
  <h2>Where money leaks in this category</h2>
  <p>The expensive mistake with brakes is almost never the price of the part.
  It is buying a part that is not for your truck. The listing headed
  &ldquo;2007&ndash;2013 Chevy Silverado Brake Pads&rdquo; carries <strong>278
  distinct parts, and 41 of them fit that range and nothing else</strong>. 182
  fit year ranges entirely outside it and 55 straddle it, so the year in the
  heading narrows almost nothing. Read the fitment row on the part, not the
  category you found it in.</p>
  <p>The second leak is smaller and happens more often. The cheapest thing in
  the whole brake cluster is a <strong>$9.99 ACDelco rotor retaining bolt with
  55 reviews</strong> &mdash; more reviews than any rotor on the same shelf. It
  is the part that decides whether the rotor comes off freely or the job turns
  into a cutting session, and it is the part people forget to order.</p>
  <p>The third is disclosure. All four PowerStop &ldquo;Performance
  Powdercoated&rdquo; calipers carry <code>Remanufactured: Yes</code> in their
  structured data, and the word remanufactured appears nowhere in any of their
  descriptions. The cheaper Autospecialty line is also remanufactured and says
  so in its first sentence. Same manufacturer, same field value, opposite
  disclosure &mdash; which means the description is the last place to look for
  this and the spec table is the first.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>The pad shape number inside the part number.</strong> It is the
    only field that tells you two pads are interchangeable &mdash; not the
    brand, not the compound, not the price. Eleven of forty-three listings on
    one shelf carry shape 2173 and they span six brands from $41.99 to
    $130.99.</li>
    <li><strong>Rotor discard thickness, not rotor diameter.</strong> Resurface
    or replace is one subtraction: a 1.180&nbsp;in. nominal rotor with a
    1.120&nbsp;in. discard leaves 0.060&nbsp;in. of usable material, and a disc
    with 0.015&nbsp;in. left cannot be machined back into spec however good the
    surface looks.</li>
    <li><strong>Wet boiling point on the fluid.</strong> Every DOT&nbsp;4 has to
    clear 446&nbsp;&deg;F dry and 311&nbsp;&deg;F wet by law. The dry figure is
    on the front of the bottle and the wet figure is the one your car lives at
    once the fluid has absorbed moisture.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:brake-pads-rotors-guide">Brake Pads and Rotors: The
    Upgrade That Makes You Faster</a> &mdash; start here because it establishes
    the mechanism everything else depends on: clamping force, friction
    coefficient, rotor diameter, and then the tire, which is not part of the
    brake system at all and is the limit on all three.</li>
    <li><a href="article:brake-pad-shelf-scope-guide">The Brake Pad Page for a
    2007&ndash;2013 Silverado Is Three-Quarters Not That Truck</a> &mdash; the
    full count behind the paragraph above, and the reason fitment is the first
    thing this hub tells you to check.</li>
    <li><a href="article:big-brake-kits-wheel-diameter">Big Brake Kits: The
    Wheel Diameter Field Decides Before the Price</a> &mdash; because the one
    field that can cost more than the kit is the minimum wheel diameter, and if
    you are running 18s the $3,200 kit is not a choice you can make without
    buying wheels as well.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Buying stopping power. A pad-and-rotor change on a street car is a
  maintenance decision with a dust and noise trade-off attached, and the
  upgrade that actually shortens a stop is usually four tires. The guides here
  will tell you which compound trades dust for bite and how to bed it; what
  they will not tell you is that a $400 pad set on a worn all-season will
  out-brake anything.</p>
""",

    'wheels-tires': """
  <h2>Where money leaks in this category</h2>
  <p>The load rating is the single most common overspend on a truck that never
  tows. Read the door sticker, divide the heavier GAWR by two, and that is what
  each tire has to carry fully loaded. For a mostly-street half-ton the answer
  is usually <strong>SL, not Load Range E</strong> &mdash; and E is the upgrade
  people buy because it sounds like more.</p>
  <p>It is also not the number it appears to be. On one shelf of five
  285/70-17 tires, the Load Range E model lists <strong>10 tread plies and only
  3 sidewall plies</strong>; the Load Range C model lists 6 and 6. Ply rating
  was retired as a standard decades ago and survives as marketing, so the two
  fields describe different things, and the sidewall count is the one that is
  not the old ply system at all.</p>
  <p>Spacers leak money in the opposite direction, because price does not track
  anything you can measure. Three quarter-inch spacers cost $13.99, $39.99 and
  $70.01 &mdash; a five-fold spread at identical thickness &mdash; while a
  2-inch bolt-on with studs at $89.99 costs $70 <em>less</em> than a 1.25-inch
  bolt-on at $159.99.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>Offset.</strong> Diameter, width and bolt pattern are easy and
    rarely wrong. Offset is what causes nearly every rubbing and clearance
    problem, and it is what moves the scrub radius and changes how the steering
    feels. It is also checkable against the listing's own numbers: backspacing
    equals (width + 1) &divide; 2 + offset &divide; 25.4, and across five real
    wheels from 6.5 to 9 inches wide that arithmetic lands within 0.04&nbsp;in.
    every time.</li>
    <li><strong>Load index, derived from your GAWR.</strong> Not the load range
    letter, which is a shorthand, and not the ply rating, which is a retired
    standard. The sticker on the door jamb is the authority.</li>
    <li><strong>Seat style, which decides whether the wheel bolts on at
    all.</strong> It is also the field that decides which other fields the
    listing even carries: all six conical-seat nuts publish an overall length
    and <code>Washer Included: No</code>, while both pure shank nuts publish no
    overall length at all and <code>Washer Included: Yes</code>.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:4x4-tire-buying-guide">Tires for a Mostly-Street 4x4:
    Load Range, Size, and the E-Rated Trap</a> &mdash; the GAWR arithmetic above,
    worked through, and the reason Load Range E is the wrong default purchase
    for a truck that mostly drives to work.</li>
    <li><a href="article:wheels-buying-guide">Aftermarket Wheels: Offset,
    Width, and the Numbers That Decide Fitment</a> &mdash; the fitment guide
    proper, and the one to read before you fall for a wheel photo.</li>
    <li><a href="article:wheel-offset-vs-backspacing">Offset and Backspacing:
    One Number Describes the Other</a> &mdash; because it gives you the
    arithmetic to check a listing against itself, which is the only defence
    against a spec row that was typed rather than measured.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Buying the heavy-duty option for a light-duty truck. E-rated tires on a
  half-ton that tows twice a year cost more, ride worse, and buy capacity the
  sticker says you do not need. The second version of the same mistake is
  buying a sensor without checking how it activates: one shelf of eleven TPMS
  sensors lists four different activation types, and four of the eleven publish
  neither an activation type nor a frequency at all.</p>
""",

    'electrical': """
  <h2>Where money leaks in this category</h2>
  <p>Almost every electrical question on a modern vehicle is one question in
  disguise: <strong>is this a setting or a part?</strong> Auto-up on the
  passenger windows is a part. There is no menu entry to switch it on, no
  dealer procedure that adds it, and no software update that grants it &mdash;
  the function is in the driver's door module and it is only there for one
  window. People spend a long time looking for the setting before they accept
  that.</p>
  <p>The second leak is a listing that answers a question with a word instead of
  a number. A $148.99 LED bulb kit says <code>Street Legal: Yes</code> and
  publishes no lumen figure, no DOT marking and no certification anywhere on the
  page. A $464.75 pair states DOT-approved and lists two certification fields.
  On lighting the honest signal is not the lumens claim &mdash; it is whether
  the listing can name a standard at all.</p>
  <p>The third is buying half of a two-part assembly. Nine plain fuse taps read
  <code>Wire Connector Included: No</code>; four Pico Add-A-Circuit holders read
  <code>Yes</code> with a butt connector for 14&ndash;16 gauge wire. A tap is a
  metal blade you crimp to yourself. A holder comes with a lead. Both are sold
  under nearly the same words.</p>
  <p>The fourth is the assumption that the fixed version of a bad interface
  exists. Where manufacturers have gone back &mdash; Audi has said its next
  interiors move toward mechanical controls, and Bentley's retrofit adds a
  faster screen while deleting most of the climate buttons below it &mdash; the
  change arrives on the next car, not on yours. What is available for the car you
  own is a part, an app, or nothing.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>Whether the thing you want to change is a setting, a part, or a
    calibration.</strong> Getting this wrong is the most expensive mistake in the
    category, because it determines whether the answer costs nothing, $30, or a
    trip to a specialist.</li>
    <li><strong>Whether the listing can name a standard.</strong> A DOT marking,
    a certification field, an SAE number. A claim of legality with no standard
    behind it is a marketing sentence, and it is the field you would need if an
    inspector asked.</li>
    <li><strong>Whether the kit includes the connector.</strong> For anything
    that splices into factory wiring, the difference between a tap and a holder
    is the difference between a five-minute job and a drive to the parts store.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:auto-up-windows">Why Only One Window Goes Up By
    Itself, and What You Can Do</a> &mdash; the clearest example on the site of a
    feature that is a part and not a preference, and the reset procedure that
    people mistake for a fix.</li>
    <li><a href="article:led-headlights-street-legal-dot">LED Headlights: The
    Street Legal Field Is Published, the Lumens Are Not</a> &mdash; read it
    before buying any bulb, because it is about which listings can be checked
    and which cannot.</li>
    <li><a href="article:fuse-tap-add-a-circuit-guide">Nine Fuse Taps and Four
    Add-A-Circuit Holders, and Only Four Include a Wire</a> &mdash; the smallest
    purchase in the category and the one most often made twice.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Assuming the newer car is the better one to work on. It is not, and the
  reason is not nostalgia. A retrofit can be genuinely additive &mdash; Bentley
  will fit a faster, larger screen into a second-generation Continental GT
  &mdash; and still delete most of the physical climate controls below it. Audi
  has said publicly that its next interiors go back toward mechanical controls.
  Before you buy an upgrade, find out what it removes.</p>
""",

    'tonneau': """
  <h2>Where money leaks in this category</h2>
  <p>Fitment is what goes wrong here, not brand. Three things decide whether a
  cover fits before any of the interesting questions get asked: bed length,
  bed option, and whether the listing is for your model year. A cover bought on
  price and returned on fitment has cost you shipping twice and a weekend.</p>
  <p>The second leak is a spec row read as a sentence. <code>Full Bed
  Access: No</code> does not mean you lose the bed &mdash; it means the canister
  is installed by default. A $1,999.95 retractable scores No and lists a
  <em>removable</em> canister as its first feature, so the full bed is there
  whenever you take it out. A $1,599.99 model scores Yes with a fixed
  eleven-inch canister and keeps the bed usable around it. The field is a
  statement about the default position, not about the range.</p>
  <p>The third is buying a cover for fuel economy. At the 1.8&nbsp;mpg a
  Silverado 1500 gained in a controlled before-and-after highway test and
  $3.505 a gallon, a cover saves $11.94 per 1,000 miles. That pays back a
  $170.99 soft roll-up in 14,315 miles and a $1,299.99 retractable in
  108,835. The saving is real and identical in both cases; the price is seven
  times higher.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>Bed length, bed option and model year &mdash; in that
    order.</strong> A short bed and a standard bed take different part numbers
    from the same product line, and the listing's own fitment line is the only
    place that distinction reliably appears.</li>
    <li><strong>Whether you are keeping the stake pockets.</strong> If you run
    or plan to run a bed rack, the deciding dimension is not the rack and not the
    cover, it is the pocket. A rack that clamps into the stake pockets overlaps
    the rail the cover needs; one that mounts to the inner bed rail leaves them
    alone, and that is the only arrangement that reliably works.</li>
    <li><strong>Height, if you carry a crossover toolbox.</strong> The boxes on
    one shelf publish 12.0&nbsp;in. to 19.25&nbsp;in. of height &mdash; a
    7.25-inch spread that does not track price &mdash; and height above the bed
    rail is the number that decides whether a cover closes over it.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:tonneau-covers-explained">Tonneau Covers: What $190
    Buys and What $1,500 Buys</a> &mdash; the category sorted by the job it does
    rather than the name on the box, which is the only comparison that survives
    contact with a real truck.</li>
    <li><a href="article:tonneau-cover-mpg-test">Do Tonneau Covers Improve MPG?
    Three Tests, Three Answers</a> &mdash; because the honest answer is a spread,
    not a number, and the spread is what tells you when a cover is not worth
    buying on economy.</li>
    <li><a href="article:tonneau-cover-spec-row-guide">Tonneau Cover Spec Rows:
    What &ldquo;Full Bed Access&rdquo; Actually Tells You</a> &mdash; the field
    that is most misread on the most expensive covers.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Buying the cover before deciding on the rest of the bed. The rack, the
  toolbox and the bedliner all have to coexist with it, and each of them
  constrains a different dimension: the rack needs the stake pocket, the toolbox
  needs vertical clearance, and the liner is sold by coverage figures that, where
  they exist at all, disagree by 2.5&times; for the same gallon. Decide what
  else goes in the bed first, then buy the cover that fits around it.</p>
""",

    'tuning': """
  <h2>Where money leaks in this category</h2>
  <p>The category name itself. One shelf of &ldquo;2021&ndash;2027 F-150
  Performance Chips and Tuners&rdquo; lists <strong>104 products and not one of
  them contains the word chip in its name</strong>. Of the 101 with a real
  price, 23 are not tune devices at all &mdash; mounts, cables, splitters,
  throttle boosters, gauge kits and speedometer calibrators. More than a fifth of
  what the category sells will not change your calibration.</p>
  <p>The second leak is legality. Of five handheld programmers priced $268.95 to
  $448.95, <strong>exactly one publishes a CARB Executive Order number</strong>
  &mdash; the DiabloSport inTune i3, which lists EO D-770 and D-802-19 and an
  emissions row reading California EO Approved. The other four have no EO field,
  no emissions row and no California statement anywhere on the page. If you
  register the car in California, that field is the whole purchase decision and
  it is on the listing before you pay.</p>
  <p>The third is sequence. A calibration that already covers the hardware you
  plan to add makes the hardware worth less on its own, and the arithmetic is
  openly published: KTuner's own dyno sheet for a 17&ndash;21 Civic Si claims
  +56&nbsp;wtq and +34&nbsp;whp from a 23&nbsp;PSI basemap at $749, while the
  most-reviewed exhaust on that platform costs $999.99 and publishes no number
  at all.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>Which state the car is registered in, and whether the device
    names an EO.</strong> Not whether it is <em>probably</em> fine &mdash; whether
    there is a number you can hand to an inspector. Absence of a statement is
    not a statement of legality.</li>
    <li><strong>Whether the device changes the calibration at all.</strong> Read
    the feature list for what it does, not the category name for what it is
    near. A throttle booster changes pedal mapping and nothing else.</li>
    <li><strong>The order you intend to buy parts in.</strong> Nearly every
    build-order guide on this site reaches the same conclusion for the same
    reason: if the flash already delivers the gain, the bolt-on is a sound
    purchase and the power purchase is the flash.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:truck-tuner-carb-eo-guide">One of Five Truck
    Programmers Publishes a CARB EO Number</a> &mdash; the field-by-field
    comparison, and the one article to read first if the car is registered in
    California.</li>
    <li><a href="article:f150-chip-tune-guide">There Is No Chip in an F-150. The
    Category That Sells Them Lists 104 Products and Names It Zero
    Times.</a> &mdash; the clearest demonstration on the site that a category
    name is not a specification.</li>
    <li><a href="article:civic-si-bolt-ons-tune-order">Civic Si Bolt-Ons and
    Tune: What to Buy First, and What It Actually Gains</a> &mdash; a worked
    build order with the manufacturer's own dyno numbers attached to each
    step.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Buying power before you know what the calibration already does. Two cars
  with the same bolt-ons can make different power because the boost and timing
  live in the calibration, not in the parts; equally, a catalog can split a
  platform so cleanly that there is no year where both halves of a build are
  sold from the same shelf. Read what the tune claims first, then decide whether
  the hardware is still worth buying.</p>
""",

    'suspension': """
  <h2>Where money leaks in this category</h2>
  <p>Paying for a brand and receiving a review pool. Rough Country sells sixteen
  3.50-inch Silverado lift kits priced $599.95 to $2,375.95 &mdash; a 3.96&times;
  spread &mdash; and the whole ladder carries just three review counts, plus one
  kit showing a single review. Two kits at the identical sale price of $1,052.96
  display 135 reviews and 1. The number is shared across a brand family, not
  measured per part, so it cannot rank one kit against another. The same is true
  lower down: a $107.96 N3 shock and a $161.96 M1 monotube both display 369
  reviews.</p>
  <p>The second leak is priced per wheel. <strong>Every alignment kit on one
  shelf is priced for a single front wheel and not one title says so.</strong>
  The Moog K80277 is $12.99 and the SPC 82387 is $75.99, so the same front axle
  costs either $25.98 or $151.98 depending on which you picked. Nobody budgets
  for the double.</p>
  <p>The third is a spec field that contradicts the same page. The Rancho
  RS9000XL's structured row reads <code>Shock Type = Non-Adjustable</code>; the
  description a few inches below reads &ldquo;Nine Position Manually Adjustable
  Ride Control.&rdquo; One of those is wrong, and the wrong one is the
  structured field &mdash; the one that gets filtered, sorted and compared.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>The height you measured, not the height in the name.</strong>
    Four leveling kits on one shelf run $36.99 to $529.95 and the geometry does
    not change with the badge; neither does the height. Buy the cheapest kit that
    gets the number you actually want, and put the difference into the
    alignment.</li>
    <li><strong>Whether the kit corrects geometry or only raises the truck.</strong>
    Past about two inches the factory upper control arms cannot hold caster and
    camber, so a kit that keeps them is selling stance rather than suspension
    &mdash; which is a legitimate thing to buy, as long as it is the thing you
    meant to buy.</li>
    <li><strong>Whether the listing gives extended and collapsed length.</strong>
    Every bare shock on one shelf publishes both; only three of the eight loaded
    assemblies publish either. The part that costs more and includes more is the
    part whose listing tells you less about whether it will fit.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:leveling-kit-guide">Leveling Kits: What They Change,
    What They Cost, What You Give Up</a> &mdash; the entry point to the whole
    category, and the honest case that a 1.5-inch spacer, an alignment and
    re-aimed headlights is the entire job on a street truck.</li>
    <li><a href="article:35-lift-kit-n3-vs-m1">Two 3.5-Inch Lift Kits, $207
    Apart: What the M1 Shocks Actually Buy</a> &mdash; two kits that share height,
    arms and tire ceiling, which isolates the one variable the price difference
    is actually buying.</li>
    <li><a href="article:silverado-shock-review-count-shared">A $107.96 Rough
    Country N3 and a $161.96 M1 Monotube Report the Same 369 Reviews</a> &mdash;
    read it before you sort by rating, because the number you are sorting by is
    not per-part.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Buying springs without matching the damper. Lowering changes the spring
  rate and takes away travel; keep the stock damper and it is now under-damped
  for the stiffer spring <em>and</em> over-worked because it has less room to
  move. That is the mechanical reason cheap lowering springs feel bad, and it is
  the reason a coilover kit and a spring kit are different purchases rather than
  different prices for the same thing.</p>
""",

    'exhaust': """
  <h2>Where the money leaks in this category</h2>
  <p>Not one of thirty-five exhaust tips publishes a decibel figure, a sound
  level or a measured tone change. Thirty-three describe appearance; two make a
  sound claim in a feature bullet and neither gives a number. The category sells
  a change in sound and, on the cheapest products in it, publishes nothing that
  measures sound.</p>
  <p>The filters leak too. The loudness filter says it covers all 838 products
  and six have no loudness value. The material filter adds up to 836 in a
  category of 832. The brand filter covers 731 of 838, so 107 products cannot be
  reached through it at all. Five facet groups sum to 832 and four of them do not
  add up, each for a different reason. A filter that silently omits the part you
  wanted will read as &ldquo;nobody makes that.&rdquo;</p>
  <p>And the discount is not a signal. Eight cutout kits run $153.00 to $317.27
  and every single one is discounted by exactly 15% off its list price. When
  everything in a category is on the same sale, the sale tells you nothing.</p>

  <h2>Three fields to check before you order</h2>
  <ul>
    <li><strong>Drone, decided before the muffler.</strong> It is the thing
    people regret, and it is two decisions: keep the resonator, and buy the
    touring muffler. Everything else about the system is downstream of that
    pair.</li>
    <li><strong>Fitment against finish.</strong> The cheapest header on one page
    is $412.95 and listed for 14&ndash;15 V8 trucks; the black painted and
    ceramic versions of what looks like the same part are listed for
    02&ndash;13 4.8L and 5.3L. Three finishes of one part can be three different
    fitments, so read the row rather than the photo.</li>
    <li><strong>Whether the listing publishes a measurement.</strong> A dyno
    claim with a number attached can be compared per dollar; a sound-clip
    adjective cannot. Where a manufacturer does publish one, the spread is worth
    knowing: on one platform the same brand's claims work out to $96 per
    horsepower on the newer car and $277 on the older one.</li>
  </ul>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:exhaust-systems-explained">Exhaust Systems Explained:
    Cat-Back vs Axle-Back, Sound vs Drone, and Legal Reality</a> &mdash; the
    mechanism first, which is the order this whole category makes sense in.</li>
    <li><a href="article:civic-exhaust-dyno-comparison">Every Civic Exhaust AWE
    Publishes a Dyno Claim For, Ranked by Gain Per Dollar</a> &mdash; a worked
    example of what comparison looks like when the manufacturer publishes a
    number instead of a sound clip.</li>
    <li><a href="article:silverado-headers-finish-price-guide">Silverado
    Headers: The Cheapest One Fits a Different Truck</a> &mdash; the clearest
    case on the site of three finishes hiding three fitments.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Replacing the whole system to fix a noise. The chirp or buzz at the tailpipe
  usually comes from a passive exhaust valve opening and closing with exhaust
  pressure, not from a broken exhaust &mdash; which is why a new cat-back is the
  wrong first move. The tick that fades as the engine warms is the other
  example: that is a manifold gasket closing up as the casting expands, and the
  parts to fix it start at $17.99.</p>
""",
}


# ───────────────────────────────────────────────────── vehicle pages
#
# Only the vehicle page that needed it. The truck, SUV and mid-size pages are
# already over the threshold on the strength of their guide counts and their
# section grouping; /luxury/ carries two guides, because the guides that fit it
# are filed under Electrical and only two are classified luxury-first.

VEHICLE_BODY = {
    'luxury': """
  <h2>Where the money leaks in this category</h2>
  <p>Luxury-car upgrades are the one place where the interesting question is
  what the part <em>removes</em>. Bentley will retrofit a faster, larger screen
  into a second-generation Continental GT or Flying Spur, and the upgrade
  deletes most of the physical climate controls below it. That is not a
  side-effect of a bad kit; it is the trade the kit is built on, and it is
  stated nowhere near the price.</p>
  <p>The second leak is the assumption that a manufacturer's direction of travel
  tells you what is available now. Audi's own product management has said the
  next interiors go back toward mechanical controls, which is an admission that
  the all-touch cabin overshot &mdash; and it does not put a volume knob back in
  the car you already own. What fixes that is a part or a piece of software, not
  a model-year upgrade.</p>
  <p>The third is cheap software sold as a subscription. Where a real fix exists
  in this category it tends to be a one-time purchase: $3.99 for an equaliser
  that restores tonal control to a Google built-in GM head unit, rated 4.0 from
  49 reviews. The expensive version of the same fix is a hardware swap.</p>
  <p>The fourth is buying the fix the manufacturer is selling rather than the one
  the car needs. A retrofit is only additive if it keeps what was already there.
  Where the two conflict, the console photograph after the install is the only
  specification that matters, and it is the one page a listing rarely shows.</p>

  <h2>Three things to check before you buy</h2>
  <ul>
    <li><strong>What the upgrade takes away.</strong> Ask for a photograph of the
    centre console after the retrofit, not before. A larger screen that costs
    most of the buttons is a different product from the one the photo shows.</li>
    <li><strong>Whether it restores a control or adds a function.</strong>
    Restoring something the manufacturer deleted is a bounded, checkable job.
    Adding something that was never there means new wiring and a module that may
    not exist.</li>
    <li><strong>Whether the fix is one-time or recurring.</strong> A one-time
    $3.99 purchase and an annual subscription can deliver the same equaliser.</li>
  </ul>

  <h2>What this category is not</h2>
  <p>It is not a performance section, and the guides filed here are not about
  making a heavy car quicker &mdash; there are other pages for that. What they
  have in common is that each one takes a decision the manufacturer made on
  purpose and asks what it costs to undo. A screen that replaced buttons, a
  cabin filter priced to discourage a driveway job, a head unit that shipped with
  three sliders where a proper equaliser used to be: none of those are failures,
  and all of them are things an owner notices every time they drive.</p>
  <p>That also makes this the category where a cheap fix is most likely to be the
  right one, because the problem is usually a control that was removed rather
  than a capability that was never built. The guides below are written from that
  position, and where the cheap fix does not exist they say so instead of
  recommending the expensive one.</p>

  <h2>Three guides to start with</h2>
  <ul>
    <li><a href="article:bentley-infotainment-upgrade">Bentley Will Sell You a
    Better Screen. It Costs Almost Every Button.</a> &mdash; the clearest
    statement in this category of an upgrade that is not additive, and the reason
    the first thing to check is what it deletes.</li>
    <li><a href="article:audi-buttons-return">Audi Says It Went Too Far on
    Screens. The Rollers Are the Tell.</a> &mdash; the manufacturer's own account
    of why the touch-only cabin did not work, which is the argument for the
    retrofits below.</li>
    <li><a href="article:mcequal-equalizer-app">MCEqual Puts a Real Equalizer
    Back in GM's Google-Built Infotainment</a> &mdash; the honest end of the
    category: a $3.99 one-time purchase that adds back control the head unit
    shipped without.</li>
  </ul>

  <h2>The mistake this category is built to let you make</h2>
  <p>Treating the newer cabin as the better one. Two of the guides here are
  manufacturers conceding that point in public. The purchase that actually
  improves a luxury interior is usually the one that restores a control, not the
  one that adds a screen.</p>
""",
}


def body_for(catslug):
    """The body markup for a category hub, or '' when none is written."""
    return CATEGORY_BODY.get(catslug, '')


def vehicle_body_for(vslug):
    """The body markup for a vehicle page, or '' when none is written."""
    return VEHICLE_BODY.get(vslug, '')


def word_count(html_text):
    """Rendered word count, for the build's own check.

    Strip tags, count tokens. Deliberately crude: the point is to catch a body
    that shipped empty or half-written, not to win an argument about whether
    `$9.99` is one word or two.
    """
    import re as _re
    return len(_re.sub(r'<[^>]+>', ' ', html_text).split())
