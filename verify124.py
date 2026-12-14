#!/usr/bin/env python3
"""Re-derive every figure in article 124 from the capture, not from the prose.

The capture is content/data/minivan-2026-12-12.tsv, one row per Summit Racing
listing whose own name or description line names a minivan model, as the
search-result card printed it on 12 December 2026. No product page was read, so
nothing here may check a spec block field.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(ROOT, 'content', 'data', 'minivan-2026-12-12.tsv')
ART = os.path.join(ROOT, 'content', 'articles',
                   '124-minivan-performance-parts-what-exists.md')

body = open(ART, encoding='utf-8').read()
rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='|'))
FAILS = []


def check(ok, msg):
    if not ok:
        FAILS.append(msg)


def price(r):
    try:
        return float(r['price'].replace('$', '').replace(',', ''))
    except (ValueError, KeyError):
        return None


by_sku = {r['sku']: r for r in rows}


def mpn_of(sku):
    """The manufacturer part number the article prints, from the listing name.

    The article names parts the way a shopper reads them -- "H&R 51810",
    "K&N 33-2174" -- which is the trailing token in the product line, not
    Summit's own SKU. Both resolve so the verifier checks the article's own
    spelling.
    """
    line = by_sku[sku]['line']
    # Two shapes in this capture: "... - 51810" and "EBC USR Series Sport
    # Rotors USR7025", where the MPN is simply the last word.
    m = re.search(r'[-–]\s*(\S+)\s*$', line)
    return m.group(1) if m else line.split()[-1]

# --- the set ------------------------------------------------------------
check(len(rows) == 161, f'capture holds 161 products, found {len(rows)}')
check(len(by_sku) == 161, 'every SKU in the capture is unique')

prices = sorted(p for p in (price(r) for r in rows) if p)
check(prices[0] == 6.99, f'cheapest is 6.99, found {prices[0]}')
check(prices[-1] == 1632.99, f'dearest is 1,632.99, found {prices[-1]}')
spread = round(prices[-1] / prices[0], 1)
check(spread == 233.6, f'spread is 233.6x, computed {spread}')

# No Odyssey-brand battery leaks into the fitted set.
check(not [s for s in by_sku if s.startswith('ODY-')],
      'no Odyssey-brand battery SKU is in the 161')
check(not [r for r in rows if re.search(r'Performance Series Batteries|Drycell Battery',
                                        r['line'], re.I)],
      'no battery is counted as a minivan part')

# --- the eleven performance parts ---------------------------------------
# Self-described: "performance", "sport", "track day", "washable", or a
# lowering/sport spring. The two SPC alignment parts are sold under the brand
# name "SPC Performance" and are counted with them.
# 'sport' alone is not enough: TRANS SPORT is a van model and Bishko's
# literature lines contain "sport". The descriptor forms are what count.
PERF = re.compile(r'sport (spring|rotor)|lowering|track day|washable|\bperformance\b', re.I)
perf = [r for r in rows if PERF.search(r['line'] + ' ' + r['desc'])]
check(len(perf) == 11, f'11 self-described performance parts, found {len(perf)}')

# The Sources block says how those eleven were found: seven on descriptor words in
# the description, four more only because the brand name carries the word. The
# split has to re-derive, or the sourcing note is just a claim.
DESCRIPTOR = re.compile(r'sport (spring|rotor)|lowering|track day|washable', re.I)
on_descriptor = [r for r in perf if DESCRIPTOR.search(r['line'] + ' ' + r['desc'])]
on_brand = [r for r in perf if r not in on_descriptor]
check(len(on_descriptor) == 7,
      f'seven of the eleven match on descriptor words, found {len(on_descriptor)}')
check(len(on_brand) == 4,
      f'four match only via a brand name, found {len(on_brand)}')
for r in on_brand:
    check(re.search(r'performance', r['line'], re.I),
          f'{r["sku"]} reaches the eleven through a "Performance" brand name')

TABLE = [
    ('SPS-71621', 6.99, 'Toe shims for the Sienna'),
    ('SPS-67576', 46.99, 'Rear camber and toe kit for the Odyssey'),
    ('KNN-33-2174', 55.19, 'Panel air filter, 1999-2004 Odyssey'),
    ('PWR-TDSK709', 158.99, 'Rear rotor and pad kit, 1995-1998 Odyssey'),
    ('HWK-HTC4452', 159.50, 'Front rotors, 2001-2007 Caravan'),
    ('PWR-S15266', 258.99, 'Front caliper pair, 2018-2026 Odyssey'),
    ('EBC-USR7025', 306.99, 'Front rotors, Ford/Lincoln/Mercury minivans'),
    ('EBC-GD7192', 339.99, 'Front rotors, Chrysler/Dodge minivans'),
    ('HNR-51810', 424.99, 'Sport springs, 2000-2004 Odyssey'),
    ('HNR-51815', 500.99, 'Sport springs, 2005-2007 Odyssey'),
    ('HNR-51816', 500.99, 'Sport springs, 2011-2016 Odyssey'),
]
check(len(TABLE) == 11, 'the table lists eleven products')
for sku, want, _ in TABLE:
    check(sku in by_sku, f'{sku} is in the capture')
    check(price(by_sku[sku]) == want, f'{sku} is {want}, capture says {price(by_sku[sku])}')
    check(mpn_of(sku) in body, f'{sku} is named in the article')
    check(sku in {r['sku'] for r in perf}, f'{sku} is one of the eleven performance parts')

# The article's claim about what those eleven are.
def klassen(r):
    t = r['line'].lower()
    if re.search(r'rotor|caliper|brake pad|brake kit', t):
        return 'brake'
    if re.search(r'spring', t):
        return 'spring'
    if re.search(r'toe|shim|camber', t):
        return 'align'
    if re.search(r'air filter', t):
        return 'filter'
    return 'other'
counts = {}
for r in perf:
    counts[klassen(r)] = counts.get(klassen(r), 0) + 1
check(counts.get('brake') == 5, f'five of the eleven are brakes, found {counts.get("brake")}')
check(counts.get('spring') == 3, f'three are springs, found {counts.get("spring")}')
check(counts.get('align') == 2, f'two are alignment, found {counts.get("align")}')
check(counts.get('filter') == 1, f'one is an air filter, found {counts.get("filter")}')
check(counts.get('other', 0) == 0, f'nothing else, found {counts.get("other")}')

# --- the headline claim: none of the eleven adds power -------------------
# The word "performance" is a brand and a marketing word on this shelf, never a
# power claim. What would make one of the eleven a power adder is a part in the
# intake, fuel or exhaust path that its own description says changes output --
# a kit, a tuner, a header, a cam. None of the eleven is that.
POWER = re.compile(r'cold air intake|air intake kit|tuner|programmer|header|'
                   r'supercharg|turbocharg|camshaft|throttle body|injector', re.I)
power_adders = [r for r in perf if POWER.search(r['line'] + ' ' + r['desc'])]
check(not power_adders,
      f'none of the eleven is a power adder, found {[r["sku"] for r in power_adders]}')
# The one part in the intake path is an element, and its own description says
# so -- "Air Filter Element", not a kit.
kn_ = by_sku['KNN-33-2174']
check('Air Filter Element' in kn_['desc'],
      'the one intake part describes itself as a filter element, not a kit')
check(not re.search(r'kit', kn_['desc'], re.I),
      'the K&N description contains no "kit"')

# --- no power adders ----------------------------------------------------
# 'blower' alone matches a blower-motor resistor, which is an HVAC part.
FORCED = re.compile(r'supercharg|turbocharg|turbo kit|supercharger|procharger', re.I)
check(not [r for r in rows if FORCED.search(r['line'] + ' ' + r['desc'])],
      'no forced induction anywhere in the 161')
TUNER = re.compile(r'tuner|programmer|handheld|flashpaq|bully dog|diablosport', re.I)
check(not [r for r in rows if TUNER.search(r['line'])],
      'no tuner or programmer for these vans')
HEADER = re.compile(r'header|downpipe|test pipe', re.I)
check(not [r for r in rows if HEADER.search(r['line'])],
      'no header or downpipe')

# Cold-air: not one kit. Only a drop-in panel element.
CAI = re.compile(r'cold air intake|air intake kit', re.I)
check(not [r for r in rows if CAI.search(r['line'])],
      'no cold-air intake kit in the capture')
filters = [r for r in rows if re.search(r'air filter', r['line'], re.I)]
check(len(filters) == 1, f'exactly one air filter, found {len(filters)}')
kn = filters[0]
check(kn['sku'] == 'KNN-33-2174', f'the one filter is KNN-33-2174, found {kn["sku"]}')
check(price(kn) == 55.19, 'the K&N is 55.19')
check(re.search(r'Panel', kn['desc']), 'the K&N description says Panel')
check(re.search(r'11\.13 in\. Long, 5\.75 in\. Wide, 0\.94 in\. Tall', kn['desc']),
      'the K&N states 11.13 x 5.75 x 0.94 in.')
check(re.search(r'3\.5L', kn['desc']), 'the K&N names the 3.5L')

# Cat-back: exactly two.
cat = [r for r in rows if re.search(r'cat-back', r['desc'], re.I)]
check(len(cat) == 2, f'two cat-back systems, found {len(cat)}')
check(sorted(r['sku'] for r in cat) == ['BRE-106-0218', 'BRE-106-0254'],
      f'the two are BRE-106-0218 and BRE-106-0254, found {[r["sku"] for r in cat]}')
check(price(by_sku['BRE-106-0218']) == 331.99, 'BRE-106-0218 is 331.99')
check(price(by_sku['BRE-106-0254']) == 450.99, 'BRE-106-0254 is 450.99')
for r in cat:
    check('Aluminized' in r['desc'], f'{r["sku"]} is aluminized steel')
    # Neither is sold as a performance part.
    check(not PERF.search(r['line'] + ' ' + r['desc']),
          f'{r["sku"]} is not described as performance')

# --- the category counts printed in the table ---------------------------
def kind(r):
    """One category per row, most specific test first.

    Order matters: every end link is also a suspension part and every
    converter is also an exhaust part, so the narrow construction has to be
    tried before the broad one or the counts double-count.
    """
    t = r['line'].lower()
    if re.search(r'literature|\bbooks?\b|\bmanual', t):
        return 'docs'
    if re.search(r'air filter', t):
        return 'intake'
    if re.search(r'catalytic|cat-back|exhaust|intermediate pipe|tailpipe|y-pipe|front pipe', t):
        return 'exhaust'
    if re.search(r'dash cover|interior accessory|floor liner|console|mirror|ventgard|'
                 r'inner fender|hood|grille|taillight', t):
        return 'appearance'
    if re.search(r'strut|shock', t):
        return 'struts'
    if re.search(r'link|bushing', t):
        return 'links'
    if re.search(r'control arm|tie rod|ball joint', t):
        return 'arms'
    if re.search(r'brake|rotor|caliper', t):
        return 'brakes'
    if re.search(r'spring|sway bar|camber|toe|4-link', t):
        return 'chassis'
    if re.search(r'hitch', t):
        return 'towing'
    return 'repair'

CAT = {'links': 37, 'appearance': 34, 'exhaust': 25, 'repair': 21, 'struts': 18,
       'arms': 9, 'brakes': 7, 'chassis': 6, 'docs': 2, 'towing': 1, 'intake': 1}
got = {}
for r in rows:
    k = kind(r)
    got[k] = got.get(k, 0) + 1
for k, want in CAT.items():
    check(got.get(k) == want, f'{k} holds {want}, computed {got.get(k)}')
check(sum(got.values()) == 161, f'the categories sum to 161, computed {sum(got.values())}')
check(got.get('other', 0) == 0, f'nothing is left unclassified, found {got.get("other")}')

# --- the search-hit table -----------------------------------------------
# Read back from the raw capture, one query at a time.
RAW = os.path.join(ROOT, 'content', 'data', 'minivan-queries-2026-12-12.json')
HITS = {
    'honda odyssey': (25, 0),
    'toyota sienna': (25, 0),
    'dodge grand caravan': (26, 0),
    'kia sedona': (25, 0),
    'nissan quest': (26, 0),
    'chrysler town and country': (26, 26),
    'mazda5': (7, 7),
    'minivan': (26, 25),
}
MV = re.compile(r'minivan|\bodyssey\b|sienna|caravan|town\s*(and|&)\s*country|'
                r'mazda 5|mazda5|sedona|\bquest\b|previa|\boasis\b|silhouette|'
                r'trans sport|lumina apv', re.I)
if os.path.exists(RAW):
    import json
    raw = json.load(open(RAW, encoding='utf-8'))
    groups = {}
    for r in raw:
        groups.setdefault(r[9], []).append(r)
    for q, (want_rows, want_hits) in HITS.items():
        sub = groups.get(q, [])
        check(len(sub) == want_rows, f'{q!r} returned {want_rows}, capture has {len(sub)}')
        fitted = [r for r in sub
                  if not r[3].startswith('ODY-') and MV.search(r[1] + ' ' + r[2])]
        check(len(fitted) == want_hits,
              f'{q!r} has {want_hits} fitted, computed {len(fitted)}')
    # The two Odyssey-brand batteries sit in the raw capture.
    bats = {r[3] for r in raw if r[3].startswith('ODY-')}
    check(bats == {'ODY-48-720', 'ODY-34-PC1500T'},
          f'the two Odyssey-brand batteries are in the raw capture, found {bats}')
else:
    check(False, f'missing the raw per-query capture at {RAW}')

# --- the springs and the 2008-2010 hole ---------------------------------
spr = [r for r in rows if re.search(r'sport spring', r['line'] + ' ' + r['desc'], re.I)]
check(len(spr) == 3, f'three sport spring sets, found {len(spr)}')
check(sorted(r['sku'] for r in spr) == ['HNR-51810', 'HNR-51815', 'HNR-51816'],
      f'the three are H&R 51810/51815/51816, found {[r["sku"] for r in spr]}')
for r in spr:
    check(re.search(r'ody ssey|ODYSSEY', r['line'], re.I),
          f'{r["sku"]} is an Odyssey spring')
check(not [r for r in rows if re.search(r'spring', r['line'], re.I)
           and re.search(r'sienna', r['line'], re.I)],
      'no lowering spring exists for the Sienna')
# The year ranges, and the hole between them.
YEARS = sorted(re.search(r'(\d{4}-\d{4})', r['line']).group(1) for r in spr)
check(YEARS == ['2000-2004', '2005-2007', '2011-2016'],
      f'the three cover 2000-2004, 2005-2007, 2011-2016, found {YEARS}')
check(not [y for y in YEARS if y.startswith('2008')],
      'no spring covers a 2008-2010 Odyssey')

# --- the two EBC rotors -------------------------------------------------
usr, gd = by_sku['EBC-USR7025'], by_sku['EBC-GD7192']
check(price(usr) == 306.99 and price(gd) == 339.99, 'the EBC pair are 306.99 and 339.99')
check(round(price(gd) - price(usr), 2) == 33.00, 'the EBC pair are 33.00 apart')
check('Slotted' in usr['desc'], 'USR7025 is slotted')
check(re.search(r'Slotted, Dimpled', gd['desc']), 'GD7192 is slotted and dimpled')
check(re.search(r'Ford, Lincoln, Mercury', usr['desc']), 'USR7025 fits Ford/Lincoln/Mercury')
check(re.search(r'Chrysler, Dodge', gd['desc']), 'GD7192 fits Chrysler/Dodge')
# Neither states a dimension.
for r in (usr, gd):
    check('Diameter' not in r['desc'], f'{r["sku"]} states no diameter')
    check(not re.search(r'\d+\.?\d*\s*mm', r['desc']), f'{r["sku"]} states no thickness')

# --- every product the article's tables name exists --------------------
for sku, _, _ in TABLE:
    check(mpn_of(sku) in body, f'{sku} ({mpn_of(sku)}) is named in the article')
for extra in ['BRE-106-0218', 'BRE-106-0254']:
    check(mpn_of(extra) in body, f'{extra} ({mpn_of(extra)}) is named in the article')

if FAILS:
    print(f'FAIL — {len(FAILS)} check(s)')
    for f in FAILS:
        print('  *', f)
    sys.exit(1)
print(f'OK — 161 products, every figure re-derived from {os.path.basename(TSV)}')
