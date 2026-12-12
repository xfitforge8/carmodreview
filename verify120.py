#!/usr/bin/env python3
"""Verify article 120 against its saved capture.

The article makes one structural claim (ratio does not move price) and two
arithmetic claims (an $86 gap on the same axle, a $67 gap across a 0.01 ratio
difference). Each is re-derived here rather than compared against prose.

  python3 verify120.py
"""
import collections
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, 'content', 'articles',
                   '120-f150-ring-pinion-ratio-doesnt-set-price.md')
DATA = os.path.join(ROOT, 'content', 'data',
                    'f150-ring-pinion-2026-12-12.tsv')

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


rows = list(csv.DictReader(open(DATA, encoding='utf-8'), delimiter='\t'))
body = open(ART, encoding='utf-8').read()

check(len(rows) == 15, f'capture holds 15 kits, found {len(rows)}')

# --- the core claim: price is flat within a brand+axle -------------------
flat = collections.defaultdict(set)
for r in rows:
    flat[(r['brand'], r['axle'])].add(r['price_usd'])

for key, prices in flat.items():
    if key[0] == 'Nitro Gear & Axle':
        continue  # single ratio; nothing to be flat across
    check(len(prices) == 1,
          f'{key[0]} on the {key[1]} axle has one price across all ratios, '
          f'found {sorted(prices)}')

motive = {r['ratio'] for r in rows if r['brand'] == 'Motive Gear'}
check(motive == {'3.31', '3.55', '3.73', '4.10', '4.30', '4.56', '4.89'},
      f'Motive lists seven ratios, found {sorted(motive)}')
check(len(motive) == 7, 'the seven-ratio claim is exact')
check('$429.99' in body, 'the Motive price is printed')

# --- the $86 gap on the same axle and ratio ----------------------------
def price(brand, ratio):
    got = [float(r['price_usd']) for r in rows
           if r['brand'] == brand and r['ratio'] == ratio]
    return got[0] if got else None

for ratio in ('3.73', '4.56'):
    a, b = price('EXCEL from Richmond', ratio), price('Motive Gear', ratio)
    check(a is not None and b is not None, f'both brands list {ratio}')
    if a and b:
        check(round(b - a, 2) == 86.00, f'{ratio}: Motive minus EXCEL is 86.00, '
                                        f'computed {round(b - a, 2)}')
check('$86.00' in body, 'the 86.00 gap is printed')

# Same axle, same ratio, two prices - the assertion the article rests on.
exc_axle = {r['axle'] for r in rows if r['brand'] == 'EXCEL from Richmond'}
mot_axle = {r['axle'] for r in rows if r['brand'] == 'Motive Gear'}
check(exc_axle == mot_axle == {'9.75'}, 'both brands are the same 9.75 axle')

# --- the 4.10 / 4.09 comparison ----------------------------------------
check(price('Motive Gear', '4.10') == 429.99, 'Motive 4.10 is 429.99')
check(price('Richmond', '4.09') == 362.99, 'Richmond 4.09 is 362.99')
gap = round(429.99 - 362.99, 2)
check(gap == 67.00, f'the 4.10/4.09 price gap is 67.00, computed {gap}')
check('$67.00' in body, 'the 67.00 gap is printed')
check('0.01' in body, 'the 0.01 labelling difference is stated')

# The two kits must be on different axles, or the warning is meaningless.
rich_axle = {r['axle'] for r in rows if r['brand'] == 'Richmond'}
check(rich_axle == {'8.8'}, 'Richmond is the 8.8 axle, not the 9.75')

# --- the year ranges ----------------------------------------------------
mot_years = {r['years'] for r in rows if r['brand'] == 'Motive Gear'}
rich_years = {r['years'] for r in rows if r['brand'] == 'Richmond'}
check(mot_years == {'11-27'}, f'Motive years are 11-27, found {mot_years}')
check(rich_years == {'15-27'}, f'Richmond years are 15-27, found {rich_years}')
check('11-27' in body and '15-27' in body, 'both year ranges are printed')

# --- the Nitro caveat ---------------------------------------------------
nitro = [r for r in rows if r['brand'] == 'Nitro Gear & Axle']
check(len(nitro) == 1, 'one Nitro row')
check('JSON-LD' in nitro[0]['source'], 'the Nitro price is marked JSON-LD only')
check('JSON-LD only' in body, 'the article discloses the weaker Nitro source')
check('$405.00' in body, 'the Nitro price is printed')

# --- honesty boundaries -------------------------------------------------
check('have not installed' in body.lower(), 'the article disclaims installing')
check('No photograph' in body, 'the article admits it has no photograph')
check('inventing a ranking' in body and 'not rank these brands' in body.replace('\n', ' '),
      'the article refuses to rank brands')
check('2026-12-12' in body, 'the reading date is on the page')

if fails:
    print(f'{len(fails)} failure(s):')
    for f in fails:
        print('  FAIL:', f)
    sys.exit(1)
print(f'{len(rows)} kits, {len(body.split())} words, all checks passed')
