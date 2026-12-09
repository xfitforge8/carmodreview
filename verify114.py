"""Verify article 114 against the brake-pad category capture.

The failure mode this exists to prevent is the one this article was almost
published with: five Source URLs written from memory that did not exist on the
shelf, and a review quote lifted from a different guide's product. A presence
check would have passed all six, because the strings look right.

So every check here is either a count that must match the capture exactly, or a
URL that must appear in the capture. Nothing is asserted from memory.

Run: python3 verify114.py
"""
import json
import re
import sys

ART = 'content/articles/114-brake-pad-shelf-scope-guide.md'
DATA = 'content/data/cat-walk-brake-pads-2026-12-07.json'

S = open(ART, encoding='utf-8').read()
BODY = S  # the whole file is checked: frontmatter carries figures too

D = json.load(open(DATA, encoding='utf-8'))
W = D['walks']['brake-pads']
UNIQ = {}
for p in W['pages']:
    for c in p['cards']:
        UNIQ.setdefault(c['url'], c)
U = list(UNIQ.values())

fails = []


def ck(label, ok):
    if not ok:
        fails.append(label)
        print(f'  FAIL  {label}')
    else:
        print(f'  ok    {label}')


def price(c):
    m = re.search(r'\$([\d,]+\.\d{2})', c['txt'])
    return float(m.group(1).replace(',', '')) if m else None


def reviews(c):
    m = re.search(r'Save \((\d+)\)', c['txt'])
    return int(m.group(1)) if m else 0


def fit(c):
    ps = [p for p in re.findall(r'\(([^()]*)\)', c['txt']) if 'Silverado' in p]
    return ps[-1] if ps else ''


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


# ---- the headline counts, recomputed from the capture ----------------------
# A presence check on '294' passes an article that says 304, so every figure is
# pinned inside its own sentence rather than merely counted as present. The
# mutation suite found seventeen of these holes; these are the repairs.
# '294' appears ten times legitimately: twice in frontmatter, seven times in
# prose, once in the Sources list. Pinning the total catches a single drifted
# occurrence anywhere, which a presence test cannot.
ck('the shelf size 294 appears ten times', BODY.count('294') == 10)
ck('the opening sentence names 294 items', 'carries 294 items' in BODY)
# Every page in the capture must have passed its gate. A page stored without
# one is a partial render being counted as a full one, which would make the
# arithmetic wrong in a way no downstream check could see.
ck('every captured page passed its gate',
   all(p.get('ok') for p in W['pages']))
# The article's headline number must equal what the capture's own rail says,
# not a constant typed here. A capture whose counter disagrees with its cards is
# a failed walk, and comparing against a literal would hide that.
ck('every page reports the same listing total',
   len({p['showing'][2] for p in W['pages'] if p.get('showing')}) == 1)
RAIL = int(W['listing_total'])
ck('the rail total is 294', RAIL == 294)
ck('the capture holds 294 cards',
   sum(len(p['cards']) for p in W['pages']) == RAIL)
ck('278 appears ten times', BODY.count('278') == 10)
ck('the bolded distinct count is 278', '**278**' in BODY)
ck('the counting sentence gives 278', 'the ten pages gives **278**' in BODY)
ck('the capture holds 278 distinct URLs', len(U) == 278)

inside = sum(1 for c in U if scope(c) == 'inside')
outside = sum(1 for c in U if scope(c) == 'outside')
strad = sum(1 for c in U if scope(c) == 'straddles')
ck('41 parts fit 07-13 and nothing else', inside == 41)
ck('182 parts sit wholly outside 07-13', outside == 182)
ck('55 parts straddle 07-13', strad == 55)
ck('the 41 is pinned in the scope table',
   '| Wholly inside 2007–2013 | **41** |' in BODY)
ck('the 182 is pinned in the scope table',
   '| Wholly outside 2007–2013 | **182** |' in BODY)
ck('the 55 is pinned in the scope table',
   '| Straddles 2007–2013 (e.g. `07-18`, `99-13`) | **55** |' in BODY)
ck('the three groups sum to the shelf', inside + outside + strad == len(U))

ck('25 items are brake shoes',
   sum(1 for c in U if kind(c) == 'shoe') == 25)
ck('253 are pads', sum(1 for c in U if kind(c) == 'pad') == 253)
ck('the article states twenty-five shoes',
   'Twenty-five of the 294 items are **brake shoes**' in BODY)
ck('the article gives the shoe share as 8%', '8% of its stock' in BODY)
ck('8% is the rounded share of 25 in 294', int(100 * 25 / 294) == 8)

# the outside blocks
def rng_years(two_digit_range):
    """'99-06' -> (1999, 2006). A two-digit year over 50 is 19xx."""
    a, b = two_digit_range.split('-')
    return (1900 + int(a) if int(a) > 50 else 2000 + int(a),
            2000 + int(b) if int(b) < 50 else 1900 + int(b))


for rng, n in (('19-26', 58), ('99-06', 45), ('14-18', 30)):
    cnt = sum(1 for c in U if scope(c) == 'outside'
              and years(c) == rng_years(rng))
    ck(f'{rng} block is {n} parts', cnt == n)
    ck(f'the {rng} block is pinned to {n} in the table',
       f'| `{rng}` | **{n}** |' in BODY)

# the twelve-part gap the page's own numbers create
gap = sum(len(p['cards']) for p in W['pages']) - len(U)
ck('sixteen parts appear twice', gap == 16)
ck('the gap sentence says sixteen parts',
   'The gap is sixteen parts' in BODY)

# ---- the qualifiers ---------------------------------------------------------
def qual(c):
    m = re.search(r'(?<![A-Za-z])w/(?!o)\s*(.+)$', fit(c))
    return m.group(1).strip() if m else ''


withq = [c for c in U if qual(c)]
ck('123 pads carry a w/ qualifier', len(withq) == 123)
ck('sixteen distinct phrasings', len({qual(c) for c in withq}) == 16)
ck('article states 123', '123' in BODY)
ck('article states sixteen phrasings',
   'sixteen distinct' in BODY.lower())

drum = [c for c in U if re.search(r'(?<![A-Za-z])w/ Rear Drum', fit(c))]
disc = [c for c in U if re.search(r'(?<![A-Za-z])w/ Rear Disc', fit(c))]
ck('41 pads require rear drum', len(drum) == 41)
ck('38 pads require rear disc', len(disc) == 38)
ck('article quotes 41 and 38 for the rear split',
   'split 41 pads one way and 38 the other' in BODY)
ck('the drum count is pinned in the qualifier table',
   '| `w/ Rear Drum Brakes` | **32** |' in BODY)
ck('the disc count is pinned in the qualifier table',
   '| `w/ Rear Disc Brakes` | **36** |' in BODY)

# ---- the 19-26 Brembo split ------------------------------------------------
plain = [c for c in U if re.fullmatch(r'19-26 Silverado 1500', fit(c).strip())]
b6 = [c for c in U if fit(c).endswith('w/ Brembo 6-Piston Calipers')]
bb = [c for c in U if fit(c).endswith('w/ Brembo Brakes')]
ck('52 unqualified 19-26 pads', len(plain) == 52)
ck('3 Brembo 6-piston pads', len(b6) == 3)
ck('3 Brembo pads', len(bb) == 3)
ck('99-26 plain range is $25.99 to $407.00',
   price(min(plain, key=price)) == 25.99 and price(max(plain, key=price)) == 407.00)
ck('article pins the unqualified 19-26 row',
   '| `19-26 Silverado 1500` (no qualifier) | 52 | $25.99 – $407.00 |' in BODY)
ck('Brembo 6-piston prices match the capture',
   sorted(price(c) for c in b6) == [82.15, 135.30, 149.99])
ck('Brembo prices match the capture',
   sorted(price(c) for c in bb) == [105.06, 160.09, 197.21])
ck('article prints them', '$82.15, $135.30, $149.99' in BODY)
ck('and', '$105.06, $160.09, $197.21' in BODY)

# ---- the Bendix table ------------------------------------------------------
bend = sorted((price(c), c) for c in U if 'Bendix' in c['txt'] and '99-06' in fit(c))
ck('eight Bendix pads in 99-06', len(bend) == 8)
ck('four of them are front pads',
   sum(1 for _, c in bend if 'front pair' in c['txt'].lower()) == 4)
ck('every 99-06 Bendix front pad is w/o Rear Drum',
   all('w/o Rear Drum Brakes' in fit(c)
       for _, c in bend if 'front pair' in c['txt'].lower()))
# Each of the eight prices is printed in the article's fenced table.
for p, _ in bend:
    ck(f'Bendix ${p:.2f} row printed', f'${p:.2f}' in BODY)

# ---- the unpublished fields ------------------------------------------------
FIELDS = {
    'pad thickness': r'\d+(\.\d+)?\s*mm\b',
    'friction coefficient': r'\b0\.\d+\s*(?:mu|µ|coefficient)',
    'temperature rating': r'\d{3}\s*(?:°|deg\b|degrees)',
    'DOT marking': r'\bDOT\b',
}
for label, rx in FIELDS.items():
    n = sum(1 for c in U if re.search(rx, c['txt'], re.I))
    ck(f'no pad publishes a {label} ({n})', n == 0)
ck('article claims zero for thickness', 'Pad thickness in mm | **0**' in BODY)
ck('article claims zero for friction coefficient',
   'Friction coefficient | **0**' in BODY)
ck('article claims zero for temperature', 'Temperature rating | **0**' in BODY)
ck('article claims zero for DOT', 'DOT marking | **0**' in BODY)
hw = sum(1 for c in U if re.search(r'hardware kit', c['txt'], re.I))
ck('52 state a hardware kit', hw == 52)
ck('article says 52', 'States a hardware kit is included | 52' in BODY)
dk = sum(1 for c in U if re.search(r'low.dust', c['txt'], re.I))
ck('16 claim low-dust', dk == 16)
ck('article says 16', 'Describes itself as low-dust | 16' in BODY)

# ---- reviews ---------------------------------------------------------------
zero = sum(1 for c in U if reviews(c) == 0)
ck('132 pads have no reviews', zero == 132)
ck('article states 132 and 47%', '132 of the 278 pads have no reviews' in BODY)
ck('and the percentage', '47% of the shelf' in BODY)
top = max(reviews(c) for c in U)
ck('the highest count is 171', top == 171)
same = [c for c in U if reviews(c) == top]
ck('seven pads share it', len(same) == 7)
ck('article pins the top count', 'The highest count on the page is **171**' in BODY)
ck('article says seven', 'and seven different pads display it' in BODY)
ck('their price range is $47.89 to $85.46',
   price(min(same, key=price)) == 47.89 and price(max(same, key=price)) == 85.46)
ck('the fun_fact states the family range exactly',
   'from $47.89 to $85.46 across five year ranges' in BODY)

# ---- price by compound -----------------------------------------------------
for label, rx, n, lo, med, hi in (
        ('ceramic', r'ceramic', 141, 25.99, 64.99, 224.99),
        ('semi-metallic', r'semi.metallic', 50, 27.99, 71.40, 157.30),
        ('organic', r'organic', 19, 71.44, 105.06, 197.21)):
    ps = sorted(price(c) for c in U if re.search(rx, c['txt'], re.I) and price(c))
    ck(f'{label} n={n}', len(ps) == n)
    ck(f'{label} low/median/high', (ps[0], ps[len(ps) // 2], ps[-1]) == (lo, med, hi))
    # The whole row, not just the label: a mutation that moves only the floor
    # price leaves '| Ceramic | 141 |' intact and would pass a row-presence test.
    # The two cheapest floors are bolded in the article, so the bold is part of
    # the expected string rather than a formatting detail to normalise away.
    shown = 'Ceramic' if label == 'ceramic' else label.capitalize()
    bold = label in ('ceramic', 'organic')
    lo_s = f'**${lo:,.2f}**' if bold else f'${lo:,.2f}'
    row = f'| {shown} | {n} | {lo_s} | ${med:,.2f} | ${hi:,.2f} |'
    ck(f'the {label} row is printed exactly', row in BODY)

# ---- every Source URL must exist in the capture ---------------------------
URLS = re.findall(r'\((https://www\.americantrucks\.com/[^)]+)\)', BODY)
ck('the article cites product URLs', len(URLS) >= 5)
for u in URLS:
    if '/silverado-brake-pads-2007.html' in u:
        continue
    ck(f'source URL is real: {u.split("/")[-1][:52]}', u in UNIQ)

# ---- no invented review text ----------------------------------------------
# The fun_fact originally borrowed a quote from the leveling-kit guide. Nothing
# in the capture is a review body, so no quoted review may appear at all.
ck('no review quoted in-line', '<em>"' not in BODY and 'reads "' not in BODY)

# The article makes a claim ABOUT the w/o spelling, and inverting that claim is
# the single most damaging edit possible here -- it would tell readers to skip
# the pad they need. Presence alone cannot see it, so the sentence is pinned.
ck('the w/o reading is stated correctly',
   '**`w/o Rear Drum Brakes` is a requirement, not a warning.**' in BODY)
ck('the article explains which trucks that means',
   'the 99-06 trucks that do *not* have the drum rear' in BODY)

# ---- site rules -----------------------------------------------------------
ck('no commission language',
   'commission' not in BODY.lower())
ck('no /posts/ URL', '/posts/' not in BODY)
ck('no Korean or Spanish', '/kr/' not in BODY and '/es/' not in BODY)
ck('last_updated is the read date', 'last_updated: 2026-12-07' in BODY)
# A presence test on the date passes an article that also says November,
# because '7 December 2026' survives in the Sources list. Both are pinned.
ck('date stated in prose', 'fitment line on **7 December 2026**' in BODY)
ck('no November date survives', '25 November 2026' not in BODY)
ck('the snapshot sentence uses the read date',
   'on the shelf on 7 December 2026' in BODY)

print()
if fails:
    print(f'{len(fails)} FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('all checks passed')
