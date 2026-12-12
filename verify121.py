#!/usr/bin/env python3
"""Verify article 121 against its saved capture.

Four numeric claims: a $202.00 gap across two identical titles, a 4.07x spread
across the catalog, seven MBRP rows all at exactly 15.0%, and three fixed-price
groups. Each is re-derived from the grid capture, never compared to prose.

  python3 verify121.py
"""
import collections
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, 'content', 'articles',
                   '121-charger-exhaust-identical-title-202-gap.md')
DATA = os.path.join(ROOT, 'content', 'data',
                    'charger-exhaust-grid-2026-12-12.tsv')

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


rows = list(csv.DictReader(open(DATA, encoding='utf-8'), delimiter='\t'))
body = open(ART, encoding='utf-8').read()
flat = body.replace('\n', ' ')

check(len(rows) == 30, f'capture holds 30 products, found {len(rows)}')

price = lambda r: float(r['sale_usd'])
by_brand = collections.defaultdict(list)
for r in rows:
    by_brand[r['brand']].append(r)

# --- the Borla pair: two rows, one title, $202 apart --------------------
BORLA_TITLE = ('Borla ATAK Cat-Back Exhaust '
               '(15-23 6.4L HEMI Charger w/ MDS Valves)')
pair = [r for r in rows if r['product'] == BORLA_TITLE]
check(len(pair) == 2, f'two rows carry the identical Borla title, found {len(pair)}')
if len(pair) == 2:
    got = sorted(price(r) for r in pair)
    check(got == [1847.99, 2049.99], f'the pair is 1847.99 and 2049.99, got {got}')
    gap = round(got[1] - got[0], 2)
    check(gap == 202.00, f'the gap computes to 202.00, got {gap}')
    # Both must claim the same fitment, or the comparison is not like-for-like.
    check(len({r['fitment'] for r in pair}) == 1,
          'both rows claim the identical fitment string')
    check(pair[0]['fitment'] == '15-23 6.4L HEMI Charger w/ MDS Valves',
          'the shared fitment is the 6.4L MDS one')

check('$202.00' in body, 'the 202.00 gap is printed')
check('$2,049.99' in body and '$1,847.99' in body, 'both prices are printed')
check('Axle-Back' in body and 'Cat-Back' in body, 'the system-type difference is named')
check('No Tips' in body, 'the tip-finish difference is named')

# --- the catalog spread -------------------------------------------------
prices = [price(r) for r in rows]
lo, hi = min(prices), max(prices)
check(lo == 592.28, f'cheapest is 592.28, got {lo}')
check(hi == 2409.99, f'dearest is 2409.99, got {hi}')
spread = round(hi / lo, 2)
check(spread == 4.07, f'the spread is 4.07x, computed {spread}')
check('4.07' in body, 'the 4.07x spread is printed')
check('$592.28' in body and '$2,409.99' in body, 'the range endpoints are printed')

# --- seven brands, and the per-brand ranges -----------------------------
check(len(by_brand) == 7, f'seven brands, found {len(by_brand)}')
counts = {b: len(v) for b, v in by_brand.items()}
check(counts == {'MBRP': 7, 'Borla': 7, 'Corsa': 6, 'SLP': 4,
                 'Solo Performance': 3, 'AWE': 2, 'Flowmaster': 1},
      f'brand counts differ: {counts}')
for b, (a, z) in {'MBRP': (701.24, 1113.49), 'SLP': (592.28, 744.83),
                  'AWE': (1435.00, 1515.00), 'Corsa': (2039.99, 2409.99),
                  'Borla': (1847.99, 2159.99),
                  'Solo Performance': (817.98, 1199.98)}.items():
    got = (min(price(r) for r in by_brand[b]), max(price(r) for r in by_brand[b]))
    check(got == (a, z), f'{b} range is {a}-{z}, computed {got}')

# --- the MBRP 15.0% claim -----------------------------------------------
mbrp = by_brand['MBRP']
check(all(r['list_usd'] for r in mbrp), 'every MBRP row carries a struck list price')
pcts = {round((1 - price(r) / float(r['list_usd'])) * 100, 1) for r in mbrp}
check(pcts == {15.0}, f'all seven MBRP discounts are 15.0%, found {sorted(pcts)}')
check('15.0%' in body, 'the 15.0% is printed')
check('0 of 7' in flat and '0 of 6' in flat,
      'the article states Borla and Corsa carry no struck prices')
for b in ('Borla', 'Corsa', 'SLP'):
    check(not any(r['list_usd'] for r in by_brand[b]),
          f'{b} rows none carry a list price, as the article says')

discounted = sum(1 for r in rows if r['list_usd'])
check(discounted == 9, f'9 of 30 rows are discounted, found {discounted}')
check('Nine of the thirty' in flat or '9 of 30' in flat,
      'the article states the 9-row count')

# The four worked MBRP examples must be exact.
for listed, sale in (('824.99', '701.24'), ('1309.99', '1113.49'),
                     ('954.99', '811.74'), ('834.99', '709.74')):
    hit = [r for r in mbrp if r['list_usd'] == listed]
    check(hit, f'an MBRP row lists at {listed}')
    if hit:
        check(hit[0]['sale_usd'] == sale, f'{listed} sells at {sale}, '
                                          f"got {hit[0]['sale_usd']}")
        # Prices are rounded to the cent, so the recomputed percentage carries
        # a hair of rounding error. Compare at the precision the article prints.
        pct = round((1 - float(sale) / float(listed)) * 100, 1)
        check(pct == 15.0, f'{listed}->{sale} is 15.0%, computed {pct}')

# --- the fixed-price groups --------------------------------------------
def same_price(title_frag, want, n):
    hit = [r for r in rows if title_frag in r['product']]
    check(len({r['sale_usd'] for r in hit}) == 1,
          f'{title_frag} rows share one price')
    check(all(r['sale_usd'] == want for r in hit),
          f'{title_frag} is {want} on every row')
    check(len(hit) == n, f'{title_frag} covers {n} rows, found {len(hit)}')
    return hit


m = same_price('Armor Lite Race Profile Cat-Back Exhaust with Polished Tips',
               '701.24', 3)
check(len({r['fitment'] for r in m}) == 3, 'the three MBRP rows are three engines')
check({r['fitment'].split()[0] for r in m} == {'17-23', '15-23'},
      'the MBRP group spans two year ranges')
same_price('Corsa Performance Xtreme Valved Cat-Back Exhaust with Black Tips',
           '2249.99', 2)
# Two rows share $744.83; the other two SLP rows are 592.28 and 606.90.
same_price('SLP LoudMouth Cat-Back Exhaust (11-14 6.4L', '744.83', 1)
same_price('SLP LoudMouth Cat-Back Exhaust (06-10 6.1L', '744.83', 1)
check(len(by_brand['SLP']) == 4, 'SLP lists four products in total')

check('$701.24' in body and '$2,249.99' in body and '$744.83' in body,
      'the shared prices are printed')

# --- the sound badge ----------------------------------------------------
moderate = [r for r in rows if r['sound'] == 'Moderate']
check(len(moderate) == 2, f'two Moderate rows, found {len(moderate)}')
check(len(rows) - len(moderate) == 28, '28 rows read Aggressive')
check('Twenty-eight of thirty' in flat or '28 of 30' in flat,
      'the article states the 28/30 split')

# The two Street Profile rows must disagree on the badge, or the point is void.
street = [r for r in rows if 'Armor Lite Street Profile' in r['product']]
check(len(street) == 2, f'two Street Profile rows, found {len(street)}')
if len(street) == 2:
    check(len({r['sound'] for r in street}) == 2,
          'the two Street Profile rows carry different sound badges')
    check({r['sale_usd'] for r in street} == {'709.74', '811.74'},
          'the two Street Profile prices are 709.74 and 811.74')

# --- the 1,665.16 gap to the dearest SLP --------------------------------
slp_hi = max(price(r) for r in by_brand['SLP'])
top = round(max(prices) - slp_hi, 2)
check(top == 1665.16, f'dearest SLP to page top is 1665.16, computed {top}')
check('$1,665.16' in body, 'the 1,665.16 figure is printed')

# --- honesty boundaries -------------------------------------------------
check('have not installed' in flat, 'the article disclaims installing')
check('No photograph' in body, 'the article admits it has no photograph')
check('not a question these listings answer' in flat,
      'the article refuses to rank by sound')
check('2026-12-12' in body, 'the reading date is on the page')
check('decibel' in flat, 'the article states no decibel figure exists')

if fails:
    print(f'{len(fails)} failure(s):')
    for f in fails:
        print('  FAIL:', f)
    sys.exit(1)
print(f'{len(rows)} products, {len(body.split())} words, all checks passed')
