"""Vehicle-type taxonomy.

The site files every guide under a category -- Engine, Exhaust, Suspension --
which answers "what part" and not "what car". That was fine while every guide
was about a Silverado, but the catalog now reaches a Golf GTI, an Audi cabin
and a Bentley screen, and a reader arriving at /exhaust/ has no way to ask for
the half of it that applies to their vehicle.

This module adds the second axis. Each guide gets one primary vehicle type and
any number of secondary ones, and the build emits a page per type that
cross-cuts the categories.

Two sources, in this order:

  1. `vehicle:` in the article's front matter. Explicit, reviewable, and the
     only source a new guide needs to be filed correctly.
  2. Scoring the body text, when no field is set. This exists so a guide can
     never ship unfiled, not so that it can be filed accurately -- it cannot
     tell a Tundra teardown that mentions a Lexus from a luxury-car guide.

A guide the scorer is not confident about lands in `any`, which is a real page
and not a dumping ground: some guides genuinely apply to anything with four
wheels, and saying so is more honest than guessing.

## The size ladder

The first taxonomy here split cars into `sports-car` and `sedan`, which is a
split by *intent* rather than by *vehicle*. It reads well on a spec sheet and
badly on a site: a reader who owns a Camry and a reader who owns an M3 were
both told the site had nothing for them unless they thought of themselves as
driving a "sedan" or a "sports car" first. Most people know what size car they
drive and would describe it that way.

So cars are filed by body size -- full-size, mid-size, compact -- with coupes
kept separate because that is the one size class shoppers actually search by,
and because a coupe buyer is buying a shape rather than a footprint. Trucks and
SUVs stay as they were: they are already how those owners describe their own
vehicles, and splitting a Silverado by "full-size car" would be actively wrong.

## Why the thresholds are asymmetric

`CONFIDENT` gates the automatic path only. A type declared in front matter goes
live with a single guide, because an author saying "this is a truck guide" is a
claim about the guide rather than a guess about it. A type reached by scoring
needs `MIN_AUTO` guides before it gets a page, because a scorer that is wrong
once should not be able to mint a URL on its own.

## Retired slugs

`sports-car`, `sedan` and `general` are gone. Their guides were re-filed by hand
and `RETIRED` maps each one to where it went, so the build can emit a redirect
rather than leaving a 404 on a URL that has been live since the axis shipped.
The mapping is one slug to one replacement because each retired bucket was a
clean split: `sedan` was mostly compact and mid-size cars, `sports-car` was
mostly coupes.
"""

# slug -> (label, blurb). The blurb is what the page says under its H1; it is
# deliberately about the *vehicle* and not about the guides, matching the hub
# intros in build.py.
VEHICLES = {
    'truck': (
        'Pickup Trucks',
        'Half-ton and up, plus the mid-size trucks that share their parts.',
    ),
    'suv': (
        'SUVs',
        'Body-on-frame and crossover, including the full-size SUVs that are a '
        'truck underneath.',
    ),
    'full-size': (
        'Full-Size Cars',
        'Large sedans and the big saloons that share their parts.',
    ),
    'mid-size': (
        'Mid-Size Cars',
        'Family four-doors: Camry, Accord and the sport compacts near them.',
    ),
    'compact': (
        'Compact Cars',
        'Small four-doors and the hot hatches built on the same platform.',
    ),
    'coupe': (
        'Coupes and Sports Cars',
        'Two-doors and anything bought for the drive rather than the seats.',
    ),
    'luxury': (
        'Luxury Vehicles',
        'Cars whose infotainment, cabin and service costs are the subject.',
    ),
    'any': (
        'Any Vehicle',
        'Guides that apply regardless of what you drive.',
    ),
}

# A longer standfirst per vehicle page. The one-line blurb above is a label --
# it says what is in the bucket, which is the whole of what a 61-word Luxury
# page had to offer a crawler deciding whether to index it. These say what the
# guides actually answer, in the same voice as the category hubs' HUB_INTRO.
VEHICLE_INTRO = {
    'truck': (
        'Pickup truck parts are where the aftermarket makes the most promises '
        'and the specifications are hardest to check, because the same part '
        'number often covers four model years and two bed lengths. These guides '
        'work from the published fitment tables rather than the marketing copy: '
        'what a leveling kit does to ball joint geometry, which gear sets fit '
        'which axle, and which intake or tune is actually legal in California. '
        'Prices are the ones we read on the listing, with the date we read '
        'them.'),
    'suv': (
        'SUVs split into two groups that share almost nothing: the body-on-frame '
        'trucks wearing a wagon body, and the crossovers built on a car '
        'platform. A part that fits one is usually wrong for the other, and the '
        'listing rarely makes the difference obvious. These guides keep the two '
        'apart, then cover what each actually changes -- ride height and '
        'geometry, tire load range, brake capacity, and the electrical '
        'behaviour that differs between the two groups.'),
    'full-size': (
        'A full-size sedan is a long wheelbase and a heavy curb weight, and '
        'almost every aftermarket decision follows from those two numbers: the '
        'spring rate that holds the body up, the brake disc that can absorb the '
        'mass, the tire load rating that is not optional. These guides treat '
        'size as the specification it is rather than as a trim level, and where '
        'a part number only exists for the large platform they say so.'),
    'mid-size': (
        'Mid-size cars are where most aftermarket money is spent and where the '
        'published numbers are least comparable, because the same part is sold '
        'across three or four model years with one fitment line covering all of '
        'them. These guides work from the listing text and the manufacturer data '
        'together: what actually bolts on, what the tune is worth in isolation, '
        'and the order to buy parts in so the calibration matches the hardware.'),
    'compact': (
        'Compact cars and the hot hatches built on them share a platform and '
        'not much else. A base model and a performance trim can be two seconds '
        'apart to 60 and use different brakes, different spring rates and a '
        'different gearbox, while sharing a listing category and a parts '
        'catalog. These guides separate the trim from the platform before '
        'recommending anything, and name the figure they are working from.'),
    'coupe': (
        'Coupes and sports cars are bought for a measurable change, which makes '
        'them the easiest category to oversell: a number on a box is not a '
        'number at the wheels. These guides cover the order to buy parts in so '
        'the calibration matches the hardware, what a tune actually changes '
        'versus what it claims, and which bolt-ons need supporting parts before '
        'they are worth fitting. Where a figure came from a manufacturer or a '
        'published test, it is named.'),
    'luxury': (
        'Luxury vehicles are the category where the interesting question is '
        'rarely performance. The parts people search for are the ones that fix '
        'something the manufacturer did on purpose -- a screen that replaced '
        'physical buttons, a folded rear window, a service item priced to '
        'discourage you from doing it yourself. These guides take those '
        'questions on their own terms: what the part does, what it costs, and '
        'what the car does differently once it is fitted.'),
    'any': (
        'Guides that apply whatever you drive: tooling, methods and the parts '
        'that behave the same way on any platform.'),
}

# Order matters: it is the order the vehicle strip renders in, and the order
# the sitemap lists the pages. Trucks first because that is the bulk of the
# catalog and the reader most likely to be here, then the size ladder from
# largest to smallest, which is the order a shopper would think in.
ORDER = ['truck', 'suv', 'full-size', 'mid-size', 'compact', 'coupe',
         'luxury', 'any']

# Where the retired slugs went. One target each, because each retired bucket
# split cleanly enough that a redirect to its majority replacement is honest --
# and because a 301 to a page that lists most of the same guides is better for
# a reader than either a 404 or a page that no longer exists.
RETIRED = {
    'sports-car': 'coupe',
    'sedan': 'mid-size',
    'general': 'any',
}

# Words that identify a vehicle class when they appear in a guide's body. Only
# used when front matter is silent. Multi-word entries are matched as
# substrings, so 'F-150' and 'F150' are listed separately rather than being
# normalised -- cheaper to read and it cannot silently miss a spelling.
SIGNALS = {
    'truck': [
        'Silverado', 'Sierra', 'F-150', 'F150', 'F-250', 'F250', 'Ram 1500',
        'RAM 1500', 'Tundra', 'Tacoma', 'Colorado', 'Canyon', 'Ranger',
        'Wrangler', 'Gladiator', 'pickup', 'half-ton', 'bed length',
        'tonneau', 'tailgate', 'bed cover',
    ],
    'suv': [
        'Tahoe', 'Suburban', 'Escalade', 'Yukon', '4Runner', 'Bronco',
        'Explorer', 'Durango', 'Wagoneer', 'Expedition', 'Sequoia', 'SUV',
    ],
    'full-size': [
        'Taurus', 'Impala', 'Charger', 'Challenger', '300C', 'Crown Victoria',
        'full-size sedan', 'Caprice', 'SS Sedan',
    ],
    'mid-size': [
        'Accord', 'Camry', 'Altima', 'Sonata', 'Malibu', 'Fusion', 'Legacy',
        'Outback', 'mid-size',
    ],
    'compact': [
        'Civic', 'Corolla', 'Elantra', 'Jetta', 'Golf', 'GTI', 'WRX',
        'Focus', 'Fiesta', 'Mazda3', 'Impreza', 'hot hatch', 'sport compact',
    ],
    'coupe': [
        'Mustang', 'Camaro', 'Corvette', 'BRZ', 'GR86', 'Miata', 'Porsche',
        'Cayman', 'Boxster', 'Supra', 'coupe', 'sports car', 'two-door',
    ],
    'luxury': [
        'Audi', 'Bentley', 'BMW', 'Mercedes', 'Lexus', 'Genesis', 'Cadillac',
        'Land Rover', 'Jaguar', 'infotainment',
    ],
}

# How many scored mentions a type needs to be confidently the primary one, and
# how far ahead of the runner-up. Both have to hold. A guide that mentions a
# truck twice and a coupe twice is not confidently either.
CONFIDENT = 3
MARGIN = 2

# Guides a type needs before it earns a page of its own.
#
# Two, not one. A vehicle page with a single guide is a worse copy of that
# guide: the reader who searched for it wanted the article, and the page that
# ranks for the vehicle term has nothing on it the article does not. Two is
# enough that the page does a job -- it puts two guides next to each other and
# says what they have in common -- and it is the same bar the site already
# applies to category hubs, one of which ships with a single guide.
#
# It is not three. Three was the first instinct and it hid every type but
# trucks on a 28-article site, which makes the whole axis invisible to a reader
# and pointless to build. Hiding an empty page is the goal; hiding a page that
# would help because the catalog is young is not.
MIN_PAGES = 2


def score(text):
    """Raw mention count per vehicle type across a guide's body."""
    out = {}
    for vtype, words in SIGNALS.items():
        n = 0
        for w in words:
            n += text.count(w)
        if n:
            out[vtype] = n
    return out


def classify(meta, body_text):
    """Return (primary, [secondary...]) for one guide.

    `meta` is the article front matter. `body_text` is the English body, used
    only when the front matter says nothing.
    """
    declared = (meta.get('vehicle') or '').strip()
    also = meta.get('vehicle_also') or []
    if isinstance(also, str):
        also = [also]
    also = [str(x).strip() for x in also if str(x).strip()]

    if declared in VEHICLES:
        # A declared type is authoritative; `also` adds cross-listings.
        return declared, [x for x in also if x in VEHICLES and x != declared]

    counts = score(body_text)
    if not counts:
        return 'any', []
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], ORDER.index(kv[0])
                                                    if kv[0] in ORDER else 99))
    top, n = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0
    if n >= CONFIDENT and n - second >= MARGIN:
        # Anything else that scored at all becomes a secondary entry, so a
        # truck guide that spends a section on SUVs is findable from both.
        extra = [v for v, c in ranked[1:] if c >= CONFIDENT]
        return top, extra
    return 'any', []


def group(arts):
    """Map vehicle slug -> list of articles, newest first.

    `arts` is the list build.py assembles, each entry a dict with 'meta'.
    Every article lands in exactly one primary bucket and optionally more.
    """
    buckets = {v: [] for v in VEHICLES}
    for a in arts:
        meta = a['meta']
        primary, also = a.get('vehicle_primary'), a.get('vehicle_also') or []
        if primary not in VEHICLES:
            continue
        for v in [primary] + [x for x in also if x in VEHICLES]:
            buckets[v].append(a)
    for v in buckets:
        buckets[v].sort(
            key=lambda a: (str(a['meta'].get('published') or ''),
                           a['meta'].get('slug') or ''),
            reverse=True)
    return buckets


def live(buckets):
    """The vehicle slugs that have earned a page at MIN_PAGES or more."""
    return [v for v in ORDER if len(buckets.get(v, [])) >= MIN_PAGES]
