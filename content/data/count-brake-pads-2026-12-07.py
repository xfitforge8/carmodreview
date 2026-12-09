"""Re-derive every figure in article 114 from the brake-pad category walk.

    python3 content/data/count-brake-pads-2026-12-07.py

The walk (cat-walk-brake-pads-2026-12-07.json) holds all ten pages of the
2007-2013 Silverado brake pad listing, each page stored only after the card
count matched the "Showing 1-N of M" counter. Two numbers are being separated
here that the listing itself conflates:

  * the **listing total**, which is what the rail advertises (294), and
  * the **distinct products**, which is what you can actually buy (278).

Sixteen URLs appear on more than one page. They are not parse artefacts: the
same URL is served on two pages within one walk, which is the listing reshuffling
between page loads rather than a duplicated record. Every count that describes
"how many pads" says which of the two it means, and this asserts both.

The article's central claim -- that the fitment parenthetical, not the year, is
what decides whether a pad fits -- is checked here against the qualifier
phrases themselves rather than against a hand-kept list.
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'cat-walk-brake-pads-2026-12-07.json'),
                   encoding='utf-8'))
W = D['walks']['brake-pads']


def price(c):
    m = re.search(r'\$([\d,]+\.\d{2})', c['txt'])
    return float(m.group(1).replace(',', '')) if m else None


def reviews(c):
    m = re.search(r'Save \((\d+)\)', c['txt'])
    return int(m.group(1)) if m else 0


def fit(c):
    """The last parenthetical naming a Silverado: that is the fitment line."""
    ps = [p for p in re.findall(r'\(([^()]*)\)', c['txt']) if 'Silverado' in p]
    return ps[-1] if ps else ''


def qual(c):
    """What the fitment line says after the year range.

    The negative lookahead matters: without it "w/o Rear Drum Brakes" matches the
    "w/" inside "w/o" and the qualifier is recorded as "o Rear Drum Brakes" --
    which then counts a pad sold as an EXCLUSION as one sold as a REQUIREMENT.
    That is the exact inversion this article is about, so getting it wrong here
    would have the arithmetic agree with the mistake.
    """
    m = re.search(r'(?<![A-Za-z])w/(?!o)\s*(.+)$', fit(c))
    return m.group(1).strip() if m else ''


def position(c):
    t = c['txt'].lower()
    if 'front and rear' in t:
        return 'both'
    if 'front pair' in t:
        return 'front'
    if 'rear pair' in t:
        return 'rear'
    return '?'


def material(c):
    t = c['txt'].lower()
    for k in ('carbon-fiber', 'carbon fiber', 'ceramic', 'semi-metallic',
              'semi metallic', 'aramid', 'organic', 'metallic'):
        if k in t:
            return k
    return '?'


CARDS = [c for p in W['pages'] for c in p['cards']]
UNIQ = {}
for c in CARDS:
    UNIQ.setdefault(c['url'], c)
U = list(UNIQ.values())

print(f'pages captured               : {len(W["pages"])}')
print(f'listing total (the rail)     : {W["listing_total"]}')
print(f'cards walked                 : {len(CARDS)}')
print(f'distinct product URLs        : {len(U)}')
print()

# ---- the two totals ---------------------------------------------------------
assert len(W['pages']) == 10, len(W['pages'])
assert W['listing_total'] == 294
assert len(CARDS) == 294, len(CARDS)
assert len(U) == 278, len(U)
repeated = {u: [p['n'] for p in W['pages'] if any(c['url'] == u for c in p['cards'])]
            for u in UNIQ}
repeated = {u: ps for u, ps in repeated.items() if len(ps) > 1}
print(f'URLs served on more than one page: {len(repeated)}')
assert len(repeated) == 16
# No page serves the same product twice: the repetition is across page
# boundaries, ie. the listing reshuffled mid-walk.
within = sum(len(p['cards']) - len({c['url'] for c in p['cards']}) for p in W['pages'])
assert within == 0, within
print(f'duplicates within a single page  : {within}')
print()

# ---- the fitment qualifiers -------------------------------------------------
withq = [c for c in U if qual(c)]
Q = collections.Counter(qual(c) for c in U if qual(c))
print(f'pads whose fitment carries a "w/" qualifier: {len(withq)}/{len(U)}')
print(f'distinct qualifier phrases                 : {len(Q)}')
for q, n in Q.most_common():
    print(f'  {n:>3}  {q}')
wo = [c for c in U if re.search(r'(?<![A-Za-z])w/o\s', fit(c))]
print(f'pads whose fitment carries a "w/o" EXCLUSION   : {len(wo)}')
assert len(withq) == 123, len(withq)
assert len(wo) == 13, len(wo)
assert len(Q) == 16, len(Q)
print()

# The rear-brake split is the one that catches people: on the same year range,
# whether the truck has drum or disc rear brakes selects a different pad.
# Counted across the whole fitment line, not the qualifier alone -- some pads
# state "w/ Rear Drum Brakes; 2006 Silverado 1500" and the phrase still decides
# fitment.
drum = [c for c in U if re.search(r'(?<![A-Za-z])w/ Rear Drum', fit(c))]
disc = [c for c in U if re.search(r'(?<![A-Za-z])w/ Rear Disc', fit(c))]
print(f'pads that require rear drum brakes : {len(drum)}')
print(f'pads that require rear disc brakes : {len(disc)}')
assert len(drum) == 41, len(drum)
assert len(disc) == 38, len(disc)

# 99-06 is the range where both a "w/" and a "w/o" form of the same distinction
# are sold side by side, which is the clearest example of the listing spelling
# out an exclusion rather than a requirement.
neg = [c for c in U if 'w/o Rear Drum' in fit(c)]
print(f'99-06 front pads sold as "w/o Rear Drum Brakes": {len(neg)}')
assert len(neg) == 11, len(neg)
print()

# The exclusion, spelled out. Bendix is the clearest case on this shelf: all
# four of its 99-06 FRONT pads are sold as "w/o Rear Drum Brakes", which reads
# as a negative but functions as a requirement -- those pads are for the trucks
# that do NOT have the drum rear. Its rear pads are sold under a completely
# different qualifier (single piston calipers, split again on heavy-duty), so a
# reader matching on brand and year alone has seven Bendix part numbers and
# nothing telling them which of the four are theirs.
bend = sorted((price(c), position(c), fit(c)) for c in U
              if 'Bendix' in c['txt'] and '99-06' in fit(c))
assert len(bend) == 8, len(bend)
print('every Bendix pad in the 99-06 range:')
for p, pos, f in bend:
    print(f'  ${p:>7.2f}  {pos:>5s}  {f}')
assert sum(1 for _, pos, _ in bend if pos == 'front') == 4
assert sum(1 for _, pos, _ in bend if pos == "rear") == 4
# Every front one is the same exclusion; the rear ones split on heavy-duty.
assert all('w/o Rear Drum Brakes' in f for _, pos, f in bend if pos == 'front')
hd = [f for _, pos, f in bend if pos == 'rear']
assert sum('w/o Heavy Duty' in f for f in hd) == 2
assert sum('& Heavy Duty' in f and 'w/o' not in f for f in hd) == 2
print()

# ---- what no listing publishes ---------------------------------------------
print('pads publishing each spec field (of %d):' % len(U))
FIELDS = {
    'pad thickness (mm)':        r'\d+(\.\d+)?\s*mm\b',
    'friction coefficient':      r'\b0\.\d+\s*(?:mu|µ|coefficient)',
    'temperature rating':        r'\d{3}\s*(?:°|deg\b|degrees)',
    'DOT marking':               r'\bDOT\b',
    'hardware included':         r'hardware kit',
    'low-dust claim':            r'low.dust',
}
for label, rx in FIELDS.items():
    n = sum(1 for c in U if re.search(rx, c['txt'], re.I))
    print(f'  {label:24s} {n:>3}')
    if label == 'hardware included':
        assert n == 52, n
    if label == 'DOT marking':
        assert n == 0, n
    if label == 'friction coefficient':
        assert n == 0, n
    if label == 'temperature rating':
        assert n == 0, n
    if label == 'pad thickness (mm)':
        assert n == 0, n
print()

# ---- the review base --------------------------------------------------------
zero = sum(1 for c in U if reviews(c) == 0)
print(f'pads with no reviews at all : {zero}/{len(U)} ({100*zero//len(U)}%)')
assert zero == 132, zero
top = max(reviews(c) for c in U)
print(f'highest "Save (N)" on any pad: {top}')
assert top == 171
shared_top = [c for c in U if reviews(c) == top]
print(f'pads showing that same {top}  : {len(shared_top)}')
assert len(shared_top) == 7, len(shared_top)
print()

# ---- price by material ------------------------------------------------------
# The inversion worth reporting: the pads sold as the plainest material are the
# most expensive, because the only organic pads on this shelf are a premium
# European brand's.
print('price by stated material:')
for label, rx in (('ceramic', r'ceramic'), ('semi-metallic', r'semi.metallic'),
                  ('organic', r'organic')):
    ps = sorted(price(c) for c in U if re.search(rx, c['txt'], re.I) and price(c))
    print(f'  {label:14s} n={len(ps):>3}  ${ps[0]:.2f} / ${ps[len(ps)//2]:.2f} / ${ps[-1]:.2f}')
    if label == 'ceramic':
        assert len(ps) == 141 and ps[0] == 25.99, (len(ps), ps[0])
    if label == 'semi-metallic':
        assert len(ps) == 50 and ps[0] == 27.99, (len(ps), ps[0])
    if label == 'organic':
        assert len(ps) == 19 and ps[0] == 71.44, (len(ps), ps[0])

print()
print('all assertions passed')


# ---- the scope of the shelf -------------------------------------------------
# The page's own h1 says "2007-2013 Chevy Silverado Brake Pads" on all ten
# pages. Most of what it serves is not that. Parsing the fitment line of every
# card puts an exact number on the gap, and this is the article's headline.
def years(c):
    m = re.match(r'(\d\d)-(\d\d) ', fit(c))
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return (1900 + a if a > 50 else 2000 + a,
                2000 + b if b < 50 else 1900 + b)
    m = re.match(r'(\d{4}) ', fit(c))
    if m:
        return (int(m.group(1)), int(m.group(1)))
    return None


def kind(c):
    t = c['txt'].lower()
    if 'brake shoe' in t:
        return 'shoe'
    if 'brake pad' in t or 'pads' in t:
        return 'pad'
    return 'other'


def scope(c):
    y = years(c)
    if not y:
        return 'unparsed'
    if y[0] >= 2007 and y[1] <= 2013:
        return 'inside'
    if y[0] <= 2013 and y[1] >= 2007:
        return 'straddles'
    return 'outside'


assert {p['h1'] for p in W['pages']} == {'2007-2013 Chevy Silverado Brake Pads'}
print('page h1 on all 10 pages   : 2007-2013 Chevy Silverado Brake Pads')
S = collections.Counter(scope(c) for c in U)
print(f'pads wholly inside 07-13  : {S["inside"]}')
print(f'pads straddling 07-13     : {S["straddles"]}')
print(f'pads wholly OUTSIDE 07-13 : {S["outside"]}')
assert S['inside'] == 41, S['inside']
assert S['straddles'] == 55, S['straddles']
assert S['outside'] == 182, S['outside']
assert S['inside'] + S['straddles'] + S['outside'] == len(U)
K = collections.Counter(kind(c) for c in U)
print(f'brake shoes among them    : {K["shoe"]} (the h1 says pads)')
assert K['shoe'] == 25, K['shoe']
assert K['pad'] == 253, K['pad']
print()

# Where the outside stock actually sits, by year range.
OUT = collections.Counter()
for c in U:
    if scope(c) == 'outside':
        y = years(c)
        OUT[f'{y[0]}-{y[1]}'] += 1
for r, n in OUT.most_common():
    print(f'  {r}  {n}')
assert OUT['2019-2026'] == 58
assert OUT['1999-2006'] == 45
assert OUT['2014-2018'] == 30
print()

# ---- the price of buying the wrong decade ----------------------------------
# 2019-2026 has the cheapest pad on the shelf and also the dearest, which is
# worth stating because the year range tells you nothing about the price band.
for label, test in (
        ('99-06', lambda y: y == (1999, 2006)),
        ('07-18 all', lambda y: y is not None and y[0] <= 2007 and y[1] >= 2018),
        ('19-26', lambda y: y == (2019, 2026))):
    ps = sorted(price(c) for c in U if test(years(c)) and price(c))
    if ps:
        print(f'{label:>10}: n={len(ps):>3}  ${ps[0]:.2f} / ${ps[len(ps)//2]:.2f} / ${ps[-1]:.2f}')

print()
print('all scope assertions passed')
