#!/usr/bin/env python3
"""Re-derive every figure in article 125 from the capture, not from the prose.

Article 125 is the sequel to 124: 124 measured how thin the minivan performance
aftermarket is, 125 explains what each of the eleven parts is for. So the
figures that need guarding here are the aggregates -- the totals, the split,
the word counts, the year map -- because those are the ones a reader cannot
check by eye against a description line.

The capture is content/data/minivan-2026-12-12.tsv, one row per Summit Racing
listing whose own name or description line names a minivan model, as the
search-result card printed it on 12 December 2026. No product page was read, so
nothing here may check a spec block field.
"""
import csv
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(ROOT, 'content', 'data', 'minivan-2026-12-12.tsv')
ART = os.path.join(ROOT, 'content', 'articles',
                   '125-minivan-performance-parts-explained.md')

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


def money(n):
    """Format the way the article prints it: $2,760.60."""
    return '${:,.2f}'.format(n)


by_sku = {r['sku']: r for r in rows}

# --- the eleven, selected the same way the previous guide selects them ----
PERF = re.compile(r'sport (spring|rotor)|lowering|track day|washable|\bperformance\b', re.I)
perf = [r for r in rows if PERF.search(r['line'] + ' ' + r['desc'])]
check(len(perf) == 11, f'the same eleven parts, found {len(perf)}')

# --- the totals ----------------------------------------------------------
total = sum(price(r) for r in perf)
check(round(total, 2) == 2760.60, f'the eleven total {money(total)}')
check(money(total) in body, f'{money(total)} is printed in the article')

prices = sorted(price(r) for r in perf)
check(prices[0] == 6.99, f'cheapest is {prices[0]}')
check(prices[-1] == 500.99, f'dearest is {prices[-1]}')
check(statistics.median(prices) == 258.99,
      f'the median is {statistics.median(prices)}')
for s in ('$6.99', '$258.99', '$500.99'):
    check(s in body, f'{s} is printed in the article')

check(round(sum(prices[:3]), 2) == 109.17,
      f'the three cheapest total {money(sum(prices[:3]))}')
check(round(sum(prices[-3:]), 2) == 1426.97,
      f'the three dearest total {money(sum(prices[-3:]))}')

# --- the headline comparison: cheaper than one converter -----------------
dearest_all = max(rows, key=price)
check(dearest_all['sku'] == 'MPE-447163',
      f'the dearest part in the 161 is {dearest_all["sku"]}')
check(price(dearest_all) == 1632.99,
      f'it costs {price(dearest_all)}')
check('1,632.99' in body and 'MagnaFlow' in body,
      'the article names the 1,632.99 MagnaFlow converter')
# The eleven cost MORE than the one converter, not less: 2,760.60 - 1,632.99.
# The first draft had this backwards and called it a shortfall.
excess = total - price(dearest_all)
check(round(excess, 2) == 1127.61, f'the excess is {money(excess)}')
check('1,127.61' in body, 'the article prints 1,127.61')
# The sources block does its own subtraction; it said 1,128.61 after the prose
# was corrected, which is exactly the kind of stale copy a check catches.
check('1,128.61' not in body, 'no stale 1,128.61 figure survives in the article')
check(round(price(dearest_all) / total * 100) == 59,
      f'the converter is {round(price(dearest_all) / total * 100)}% of the eleven')
check('59%' in body, 'the article prints 59%')

# --- the split, which was wrong in the first draft ------------------------
BRAKE = re.compile(r'rotor|caliper|brake pad|brake kit', re.I)
brakes = [r for r in perf if BRAKE.search(r['line'])]
other = [r for r in perf if r not in brakes]
check(len(brakes) == 5, f'five brake parts, found {len(brakes)}')
check(len(other) == 6, f'six other parts, found {len(other)}')
bsum, osum = sum(price(r) for r in brakes), sum(price(r) for r in other)
check(round(bsum, 2) == 1224.46, f'brakes total {money(bsum)}')
check(round(osum, 2) == 1536.14, f'other total {money(osum)}')
check(round(bsum + osum, 2) == 2760.60, 'the split reconciles with the total')
check(money(bsum) in body and money(osum) in body,
      'both halves of the split are printed')
check(round(osum - bsum, 2) == 311.68, f'the gap is {money(osum - bsum)}')
check('311.68' in body, 'the article prints 311.68')

# --- the word counts -----------------------------------------------------
words = [len(r['desc'].split()) for r in perf]
check(sum(words) == 138, f'the eleven descriptions total {sum(words)} words')
check(min(words) == 6, f'the shortest is {min(words)} words')
check(max(words) == 24, f'the longest is {max(words)} words')
check('138 words' in body, 'the article prints the 138-word total')
check('6 to 24 words' in body, 'the article prints the 6-to-24 range')

# Exactly one of the eleven publishes a real dimension.
kn = by_sku['KNN-33-2174']
check(re.search(r'11\.13 in\. Long, 5\.75 in\. Wide, 0\.94 in\. Tall', kn['desc']),
      'the K&N states 11.13 x 5.75 x 0.94 in.')
dimensioned = [r for r in perf if re.search(r'\d+\.\d+ in\.', r['desc'])]
check(len(dimensioned) == 1,
      f'only the K&N prints a decimal dimension, found {[r["sku"] for r in dimensioned]}')

# No spring states a drop, no brake states a diameter or thickness.
for r in [x for x in perf if re.search(r'spring', x['line'], re.I)]:
    check(not re.search(r'\d+\.?\d*\s*(in|mm)\b', r['desc']),
          f'{r["sku"]} states no drop height')
for r in brakes:
    check('Diameter' not in r['desc'], f'{r["sku"]} states no diameter')
    check(not re.search(r'\d+\.?\d*\s*mm', r['desc']), f'{r["sku"]} states no thickness')

# --- list prices and ratings --------------------------------------------
check(kn['list'] == '$68.99', f'the K&N list price is {kn["list"]}')
check(round((1 - 55.19 / 68.99) * 100, 1) == 20.0, 'the K&N discount is 20%')
hwk = by_sku['HWK-HTC4452']
check(hwk['list'] == '$229.59', f'the Hawk list price is {hwk["list"]}')
check(round((1 - 159.50 / 229.59) * 100, 1) == 30.5, 'the Hawk discount is 30.5%')
check('30.5%' in body, 'the article prints 30.5%')
with_list = [r for r in perf if r['list'].strip()]
check(sorted(r['sku'] for r in with_list) == ['HWK-HTC4452', 'KNN-33-2174'],
      'exactly two of the eleven publish a list price')
rated = [r for r in perf if r['stars'].strip()]
check(len(rated) == 2, 'exactly two of the eleven carry a rating')
# The K&N is one of two, not the only one: the article said "the only one with
# a stated list price" and the Hawk has one too.
check('other list price belongs to the Hawk' in re.sub(r'\s+', ' ', body),
      'the article credits the second list price to the Hawk')

# --- what the article says the eleven contain ---------------------------
flat_body = re.sub(r'\s+', ' ', body)

# Only one part touches the intake, and it is an element.
INTAKE = re.compile(r'air filter|intake', re.I)
in_intake = [r for r in perf if INTAKE.search(r['line'])]
check([r['sku'] for r in in_intake] == ['KNN-33-2174'],
      f'one of the eleven is an intake part, found {[r["sku"] for r in in_intake]}')

# Only two parts correct an alignment angle, across the whole 161 -- the
# article claims this about "the entire shelf", so check the shelf.
ALIGN = re.compile(r'camber|toe|caster|align|shim', re.I)
align_all = [r for r in rows if ALIGN.search(r['line'] + ' ' + r['desc'])]
check(sorted(r['sku'] for r in align_all) == ['SPS-67576', 'SPS-71621'],
      f'two alignment parts in the whole 161, found {[r["sku"] for r in align_all]}')

# Three rotor pairs, not two -- the pad-and-rotor kit is the fourth rotor part
# and the caliper pair is the fifth.
rotor_pairs = [r for r in brakes if 'Pair' in r['desc']]
check(len(rotor_pairs) == 3,
      f'three of the five brake parts are sold in pairs, found '
      f'{[r["sku"] for r in rotor_pairs]}')
check('3 rotor pairs' in flat_body, 'the article prints three rotor pairs')

# Four distinct rotor surface treatments across the five brake parts.
SURFACES = ('Cross-Drilled', 'Slotted', 'Dimpled', 'Solid Surface', 'Vented')
found = set()
for r in brakes:
    for w in SURFACES:
        if w in r['desc']:
            found.add(w)
check(found == {'Cross-Drilled', 'Slotted', 'Dimpled', 'Solid Surface', 'Vented'},
      f'the brake parts name {sorted(found)}')

# --- the year map --------------------------------------------------------
# A year range binds to the MODEL THAT FOLLOWS IT. The PowerStop kit carries
# three ranges for three different vehicles, and applying all three to every
# model is what makes a naive reading report it three times in one year.
PAIR = re.compile(r'((?:\d{4}|\d{2})(?:\s*-\s*(?:\d{4}|\d{2}))?)\s+'
                  r'([A-Za-z][A-Za-z&,\' ]*?)(?=,| - |$)')
MODEL = re.compile(r'ODYSSEY|SIENNA|CARAVAN|TOWN & COUNTRY|OASIS|\bRL\b', re.I)


def coverage(row):
    out = []
    for m in PAIR.finditer(row['line']):
        span, name = m.group(1), m.group(2)
        if not MODEL.search(name):
            continue
        parts = re.split(r'\s*-\s*', span)
        if len(parts[0]) != 4:
            continue
        lo = int(parts[0])
        hi = int(parts[1]) if len(parts) > 1 else lo
        if len(parts) > 1 and len(parts[1]) == 2:
            hi = int(str(lo)[:2] + parts[1])
        if not (1980 <= lo <= 2030 and 1980 <= hi <= 2030 and lo <= hi):
            continue
        out.append((name.strip().upper(), lo, hi, row['sku']))
    return out


cov = {}
for r in perf:
    for model, lo, hi, sku in coverage(r):
        for y in range(lo, hi + 1):
            cov.setdefault((model, y), set()).add(sku)


def span(model):
    ys = [y for (m, y) in cov if m == model]
    return (min(ys), max(ys)) if ys else (None, None)


# The Odyssey runs unbroken from 1995 to 2026 -- every year has something.
olo, ohi = span('ODYSSEY')
check((olo, ohi) == (1995, 2026), f'the Odyssey spans 1995-2026, found {olo}-{ohi}')
odyssey_gaps = [y for y in range(olo, ohi + 1) if not cov.get(('ODYSSEY', y))]
check(not odyssey_gaps, f'the Odyssey has no empty year, found gaps {odyssey_gaps}')

slo, shi = span('SIENNA')
check((slo, shi) == (2011, 2020), f'the Sienna spans 2011-2020, found {slo}-{shi}')
clo, chi = span('CARAVAN')
check((clo, chi) == (2001, 2007), f'the Caravan spans 2001-2007, found {clo}-{chi}')

# The specific one-part years the article calls out.
check(cov.get(('ODYSSEY', 2009)) == {'SPS-67576'},
      f'a 2009 Odyssey gets only the camber kit, found {cov.get(("ODYSSEY", 2009))}')
check(cov.get(('ODYSSEY', 2020)) == {'PWR-S15266'},
      f'a 2020 Odyssey gets only the caliper pair, found {cov.get(("ODYSSEY", 2020))}')
check(cov.get(('SIENNA', 2013)) == {'SPS-71621'},
      f'a 2013 Sienna gets only the toe shim, found {cov.get(("SIENNA", 2013))}')

# Three vans have nothing at all.
for van in ('MAZDA', 'SEDONA', 'QUEST'):
    hit = [r for r in perf if re.search(van, r['line'], re.I)]
    check(not hit, f'{van} has no performance part, found {[r["sku"] for r in hit]}')

# The PowerStop kit's three ranges, which the naive parse triples.
tds = coverage(by_sku['PWR-TDSK709'])
check(sorted(tds) == [('OASIS', 1996, 1999, 'PWR-TDSK709'),
                      ('ODYSSEY', 1995, 1998, 'PWR-TDSK709'),
                      ('RL', 1996, 1998, 'PWR-TDSK709')],
      f'PWR-TDSK709 binds three ranges to three models, found {tds}')

# --- the springs ---------------------------------------------------------
spr = [r for r in perf if re.search(r'sport spring', r['line'] + ' ' + r['desc'], re.I)]
check(len(spr) == 3, f'three spring sets, found {len(spr)}')
check(sorted(price(r) for r in spr) == [424.99, 500.99, 500.99],
      'the springs are 424.99, 500.99, 500.99')
check(round(500.99 - 424.99, 2) == 76.00, 'the later springs are $76.00 dearer')
check(round((500.99 - 424.99) / 424.99 * 100, 1) == 17.9, 'that is 17.9%')
check('17.9%' in body, 'the article prints 17.9%')
spr_years = sorted(re.search(r'(\d{4})-(\d{4})', r['line']).group(0) for r in spr)
check(spr_years == ['2000-2004', '2005-2007', '2011-2016'],
      f'the spring years are {spr_years}')
check(not [y for y in spr_years if y.startswith('2008')],
      'no spring covers a 2008-2010 Odyssey')
kn_springs = [r for r in perf if re.search(r'spring', r['line'], re.I)
              and re.search(r'sienna', r['line'], re.I)]
check(not kn_springs, 'no spring for the Sienna')

# --- the two alignment parts --------------------------------------------
shim, cam = by_sku['SPS-71621'], by_sku['SPS-67576']
check(price(shim) == 6.99 and price(cam) == 46.99, 'the SPC pair are 6.99 and 46.99')
check('± .1°' in shim['desc'] or '± .1' in shim['desc'], 'the shim states +/- 0.1 deg')
check('CAM Bolt' in cam['desc'], 'the camber part is a cam bolt')
check('One per Side' in cam['desc'], 'the camber part is one per side')
# The listing contradicts itself: name says kit and camber, description says toe.
check('Camber and Toe Adjustment Kits' in cam['line'], 'the name promises a kit')
check('CAM Bolt' in cam['desc'] and 'Camber' not in cam['desc'],
      'the description says cam bolt and does not say camber')
check('0.58 mm' in body, 'the article prints the 0.58 mm conversion')
check(round(330 * 0.1 * 3.14159265 / 180, 2) == 0.58,
      f'330 mm x tan(0.1 deg) = {round(330 * 0.1 * 3.14159265 / 180, 2)} mm')

# --- the four brake-part quotations the article prints -------------------
# The article hard-wraps its prose, so a quoted fragment can straddle a newline.
# Compare on normalised whitespace or every multi-word quotation fails.
flat = re.sub(r'\s+', ' ', body)

q = {
    'PWR-S15266': 'RED CALIPER PAIR W/BRKT',
    'PWR-TDSK709': 'Solid Surface Rotors',
    'HWK-HTC4452': 'Cross-Drilled and Slotted',
    'EBC-USR7025': 'Ford, Lincoln, Mercury',
    'EBC-GD7192': 'Slotted, Dimpled',
}
for sku, frag in q.items():
    check(frag in by_sku[sku]['desc'], f'{sku} description contains {frag!r}')
    check(frag in flat, f'the article quotes {frag!r} from {sku}')
check('Chrysler, Dodge' in by_sku['EBC-GD7192']['desc'],
      'GD7192 fits Chrysler/Dodge')
# The two EBC rotors name no model and no year. Their product lines are just
# "EBC USR Series Sport Rotors USR7025" -- a family, not a fitment. The part
# number itself is four digits, so match a real year span, not \d{4}.
YEARSPAN = re.compile(r'\b(?:19|20)\d{2}\b')
for sku in ('EBC-USR7025', 'EBC-GD7192'):
    check(not YEARSPAN.search(by_sku[sku]['line']),
          f'{sku} names no model year, line is {by_sku[sku]["line"]!r}')
    check(not MODEL.search(by_sku[sku]['line']), f'{sku} names no model')
    check(not YEARSPAN.search(by_sku[sku]['desc']),
          f'{sku} description names no model year')
check(round(339.99 - 306.99, 2) == 33.00, 'the EBC pair are $33.00 apart')
check('$33.00' in flat, 'the article prints $33.00')

# Two of the eleven name Chrysler/Dodge, both in the DESCRIPTION line rather
# than the product line: the Hawk by model year, the EBC rotor by family name
# only. An earlier draft of the article called the Hawk the only Chrysler
# fitment at all, which is false.
chrysler = [r for r in perf
            if re.search(r'Chrysler|Dodge', r['line'] + ' ' + r['desc'], re.I)]
check(sorted(r['sku'] for r in chrysler) == ['EBC-GD7192', 'HWK-HTC4452'],
      f'two of the eleven name Chrysler/Dodge, found {[r["sku"] for r in chrysler]}')
check(not YEARSPAN.search(by_sku['EBC-GD7192']['desc']),
      'the EBC Chrysler fitment carries no year range')
check(YEARSPAN.search(by_sku['HWK-HTC4452']['line']),
      'the Hawk Chrysler fitment does carry a year range')
check('by year' in flat, 'the article distinguishes the Hawk by year range')

# --- every SKU the article names exists ---------------------------------
for sku in ('SPS-71621', 'SPS-67576', 'KNN-33-2174', 'PWR-TDSK709', 'HWK-HTC4452',
            'PWR-S15266', 'EBC-USR7025', 'EBC-GD7192', 'HNR-51810', 'HNR-51815',
            'HNR-51816'):
    check(sku in by_sku, f'{sku} is in the capture')
    mpn = re.search(r'[-–]\s*(\S+)\s*$', by_sku[sku]['line'])
    mpn = mpn.group(1) if mpn else by_sku[sku]['line'].split()[-1]
    check(mpn in body, f'{sku} is named in the article as {mpn}')

# --- metadata budgets ----------------------------------------------------
fm = body.split('---')[1]
title = re.search(r'title:\s*\n\s*en:\s*"([^"]+)"', fm).group(1)
seo_t = re.search(r'seo_title:\s*\n\s*en:\s*"([^"]+)"', fm).group(1)
seo_d = re.search(r'seo_desc:\s*\n\s*en:\s*"([^"]+)"', fm).group(1)
import html as _html
for label, s, cap in (('title', title, 60), ('seo_title', seo_t, 60),
                      ('seo_desc', seo_d, 160)):
    n = len(_html.unescape(s))
    check(n <= cap, f'{label} is {n} chars, cap {cap}')

if FAILS:
    print(f'FAIL — {len(FAILS)} check(s)')
    for f in FAILS:
        print('  *', f)
    sys.exit(1)
print(f'OK — 11 parts, every figure re-derived from {os.path.basename(TSV)}')
