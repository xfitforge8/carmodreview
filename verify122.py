#!/usr/bin/env python3
"""Re-derive every figure in article 122 from the capture, not from the prose.

The capture is content/data/tow-straps-2026-12-12.tsv, one row per Summit Racing
tow-strap product as its own Overview block printed it on 12 December 2026.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(ROOT, 'content', 'data', 'tow-straps-2026-12-12.tsv')
ART = os.path.join(ROOT, 'content', 'articles',
                   '122-tow-strap-load-rating-two-fields.md')

body = open(ART, encoding='utf-8').read()
rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='|'))
FAILS = []


def check(ok, msg):
    if not ok:
        FAILS.append(msg)


def num(s):
    m = re.search(r'([\d,.]+)', s or '')
    return float(m.group(1).replace(',', '')) if m else None


def price(r):
    return float(r['price'])


def load(r):
    """The one load figure this listing states, whichever field it used."""
    return num(r['wl']) or num(r['rating'])


by_sku = {r['sku']: r for r in rows}


def find(code):
    """A row by Summit SKU or by manufacturer part number.

    The article names products the way a shopper reads them — "Stroud Safety
    205-01", "Simpson 35008BK" — which is the MPN, not Summit's own SKU. Both
    resolve here so the verifier checks the article's own spelling.
    """
    if code in by_sku:
        return by_sku[code]
    hits = [r for r in rows if r['mpn'] == code]
    check(len(hits) == 1, f'{code} resolves to exactly one product, found {len(hits)}')
    return hits[0]

# --- the set ------------------------------------------------------------
check(len(rows) == 65, f'capture holds 65 products, found {len(rows)}')
check(len(by_sku) == 65, 'every SKU in the capture is unique')

# --- field usage --------------------------------------------------------
wl_only = [r for r in rows if num(r['wl']) and not num(r['rating'])]
rt_only = [r for r in rows if num(r['rating']) and not num(r['wl'])]
both = [r for r in rows if num(r['wl']) and num(r['rating'])]
neither = [r for r in rows if not num(r['wl']) and not num(r['rating'])]
check(len([r for r in rows if num(r['wl'])]) == 17, '17 rows publish a working load')
check(len([r for r in rows if num(r['rating'])]) == 35, '35 rows publish a rating')
check(len(wl_only) == 11, f'11 working-load-only rows, found {len(wl_only)}')
check(len(rt_only) == 29, f'29 rating-only rows, found {len(rt_only)}')
check(len(both) == 6, f'6 rows publish both, found {len(both)}')
check(len(neither) == 19, f'19 rows publish neither, found {len(neither)}')

# --- the 3x relationship ------------------------------------------------
RATIOS = {
    'WMR-W1437': (3333, 10000, 3.00),
    'KTI-73810': (5000, 15000, 3.00),
    'SIM-35008BK': (1600, 4800, 3.00),
    'SPW-2518': (6666, 20000, 3.00),
    'KFI-101120': (2400, 12000, 5.00),
    'MIO-BNKR-34': (6000, 6000, 1.00),
}
for sku, (wl, rt, ratio) in RATIOS.items():
    r = by_sku[sku]
    check(num(r['wl']) == wl, f'{sku} working load is {wl}, capture says {r["wl"]}')
    check(num(r['rating']) == rt, f'{sku} rating is {rt}, capture says {r["rating"]}')
    got = round(rt / wl, 2)
    check(got == ratio, f'{sku} ratio is {ratio}, computed {got}')

# Five of the six are a whole multiple; exactly four are 3.00x.
threes = [s for s, (_, _, x) in RATIOS.items() if x == 3.00]
check(len(threes) == 4, f'four rows sit at exactly 3.00x, found {len(threes)}')
check(sum(1 for *_, x in RATIOS.values() if x != 1.00) == 5,
      'five of the six state a multiple other than 1.00x')

# The rounding tell: 3333*3 and 6666*3 fall just short of the printed rating.
check(3333 * 3 == 9999, '3,333 x 3 is 9,999')
check(6666 * 3 == 19998, '6,666 x 3 is 19,998')

# --- price range --------------------------------------------------------
prices = sorted(price(r) for r in rows)
check(prices[0] == 16.50, f'cheapest is 16.50, found {prices[0]}')
check(prices[-1] == 339.99, f'dearest is 339.99, found {prices[-1]}')
spread = round(prices[-1] / prices[0], 2)
check(spread == 20.61, f'spread is 20.61x, computed {spread}')

# --- the price bands printed in the table -------------------------------
BANDS = [(0, 30, 15), (30, 60, 23), (60, 120, 12), (120, 200, 8), (200, 10 ** 9, 7)]
for lo, hi, want in BANDS:
    got = len([r for r in rows if lo <= price(r) < hi])
    check(got == want, f'band {lo}-{hi} holds {want}, found {got}')
check(sum(w for *_, w in BANDS) == 65, 'the bands sum to the whole shelf')

# --- pounds per dollar --------------------------------------------------
rated = [r for r in rows if load(r)]
check(len(rated) == 46, f'46 rows publish a load figure, found {len(rated)}')
per = sorted(((load(r) / price(r), r) for r in rated), key=lambda x: -x[0])
best_val, best = per[0]
worst_val, worst = per[-1]
check(round(best_val, 1) == 1028.9, f'best is 1,028.9 lb/$, computed {best_val:.1f}')
check(best['sku'] == 'SMT-13051-B', f'best is SMT-13051-B, found {best["sku"]}')
check(round(worst_val, 1) == 12.7, f'worst is 12.7 lb/$, computed {worst_val:.1f}')
check(worst['sku'] == 'STS-7201', f'worst is STS-7201, found {worst["sku"]}')
check(round(best_val / worst_val, 1) == 80.8,
      f'per-dollar spread is 80.8x, computed {best_val / worst_val:.1f}')

sim = find('35008BK')
check(round(1600 / price(sim), 1) == 35.6, 'Simpson on working load is 35.6 lb/$')
check(round(4800 / price(sim), 1) == 106.8, 'Simpson on rating is 106.8 lb/$')
check(round(106.8 / 35.6, 1) == 3.0, 'the two readings differ 3x')

# --- the Stroud / Racetech comparison -----------------------------------
stroud = find('205-01')
racetech = find('RTTOWLOOP250-1')
check(price(stroud) == 26.99, f'Stroud 205-01 is 26.99, found {price(stroud)}')
check(price(racetech) == 24.99, f'Racetech RTTOWLOOP250-1 is 24.99, found {price(racetech)}')
check(stroud['width'] == '2.000 in.' and racetech['width'] == '2.000 in.',
      'both straps publish a 2.000 in. width')
check(num(stroud['wl']) == 3500 and num(racetech['rating']) == 11000,
      'Stroud states 3,500 working load, Racetech states 11,000 rating')
check(round(11000 / 3500, 2) == 3.14, 'the two published figures differ 3.14x')
implied = round(3500 * 3.0)
check(implied == 10500, f'3,500 working load implies 10,500 at 3x, computed {implied}')

# --- the empty spec blocks ----------------------------------------------
empty = [r for r in rows if r['nfields'] == '0']
check(len(empty) == 6, f'six listings fill no spec field, found {len(empty)}')
empty_sku = sorted(r['sku'] for r in empty)
for sku in ['KTI-73811', 'KTI-73812', 'KTI-73814', 'RTO-RT33018',
            'QDB-156156', 'WSA-2599']:
    check(sku in empty_sku, f'{sku} has an empty spec block')

# Three of the six print the load in the product NAME and nowhere else.
named = [r for r in empty if re.search(r'\d[\d, ]*\s*lb', r['line'] + ' ' + r['kind'], re.I)]
check(len(named) == 3, f'three of the six name the load in the title, found {len(named)}')
check(by_sku['KTI-73812']['line'].endswith('KTI73812'), 'KTI73812 line name recorded')
check('30 000 LB' in by_sku['KTI-73812']['kind'], 'KTI73812 title reads "30 000 LB"')
check('22 500 LB' in by_sku['KTI-73811']['kind'], 'KTI73811 title reads "22 500 LB"')
check('60 000 LB' in by_sku['KTI-73814']['kind'], 'KTI73814 title reads "60 000 LB"')

# --- the Simpson pair ---------------------------------------------------
cheap = find('TOWSTRAPBK')
dear = find('35008BK')
check(price(cheap) == 26.96, f'TOWSTRAPBK is 26.96, found {price(cheap)}')
check(price(dear) == 44.96, f'35008BK is 44.96, found {price(dear)}')
gap = round(price(dear) - price(cheap), 2)
check(gap == 18.00, f'the pair is 18.00 apart, computed {gap}')
for col in ('width', 'length', 'material', 'color', 'end', 'qty'):
    check(cheap[col] == dear[col], f'the pair agree on {col}: {cheap[col]} vs {dear[col]}')
check(num(cheap['rating']) == 4800 and num(dear['rating']) == 4800,
      'both Simpson listings state a 4,800 lb rating')
check(num(cheap['wl']) is None, 'the cheaper Simpson publishes no working load')
check(num(dear['wl']) == 1600, 'the dearer Simpson publishes 1,600 lbs working load')
# The one extra row is the only published difference between price and rating.
check(sum(1 for c in ('wl', 'rating', 'width', 'length', 'material', 'color', 'end')
          if dear[c]) - sum(1 for c in ('wl', 'rating', 'width', 'length', 'material',
                                        'color', 'end') if cheap[c]) == 1,
      'the dearer listing fills exactly one more of the shared spec fields')

# --- every figure printed in the article exists in the capture ----------
# The article names each product the way its own listing does: Summit's SKU in
# the empty-block table, the manufacturer part number everywhere else.
for mpn in ['W1437', 'KTI73810', '35008BK', '2518', '101120', 'BNKR-34',
            'SB13051-B', '7201', '205-01', 'RTTOWLOOP250-1', 'TOWSTRAPBK']:
    find(mpn)
    check(mpn in body, f'{mpn} is named in the article')
for sku in ['KTI-73811', 'KTI-73812', 'KTI-73814', 'RTO-RT33018',
            'QDB-156156', 'WSA-2599']:
    check(sku in body, f'{sku} is named in the article')

# The four 3.00x rows and the two exceptions are all in the ratio table.
for mpn in ['W1437', 'KTI73810', '35008BK', '2518', '101120', 'BNKR-34']:
    check(mpn in body, f'{mpn} appears in the 3x table')

if FAILS:
    print(f'FAIL — {len(FAILS)} check(s)')
    for f in FAILS:
        print('  *', f)
    sys.exit(1)
print(f'OK — 65 products, every figure re-derived from {os.path.basename(TSV)}')
