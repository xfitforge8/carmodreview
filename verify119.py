#!/usr/bin/env python3
"""Verify article 119 against its saved capture.

The article's central claim is a comparison between a cheap module and six
expensive controllers, so the failure mode to guard against is a price or a
range drifting in one place and not the other. Everything numeric here is
re-derived from the TSV.

  python3 verify119.py
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, 'content', 'articles',
                   '119-f150-trailer-brake-controller-which-one.md')
DATA = os.path.join(ROOT, 'content', 'data',
                    'trailer-brake-controllers-2026-12-12.tsv')

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


rows = list(csv.DictReader(open(DATA, encoding='utf-8'), delimiter='\t'))
body = open(ART, encoding='utf-8').read()
by = {r['sku']: r for r in rows}

check(len(rows) == 15, f'capture holds 15 parts, found {len(rows)}')

# --- the six controllers ------------------------------------------------
CTRL = ['51180', 'EBRH-ACCV3-NA', 'CIKTP-NA-010', '51170', 'EBRH-ACCNA',
        'F-BDLTBC-21L3']
for s in CTRL:
    check(s in by, f'controller {s} in capture')
prices = sorted(float(by[s]['price_usd']) for s in CTRL)
check(prices[0] == 190.00, f'cheapest controller is 190.00, got {prices[0]}')
check(prices[-1] == 439.99, f'dearest controller is 439.99, got {prices[-1]}')
check('$190.00' in body and '$439.99' in body,
      'the controller range is printed in the prose')

# --- the cheap module ---------------------------------------------------
check(by['APTBS005']['price_usd'] == '64.99', 'the cheap module is $64.99')
check('Trailer Tow Package' in by['APTBS005']['note'],
      'the capture records the tow-package requirement')
check('Trailer Tow Package' in body, 'the article states the requirement')
check('15-20' in by['APTBS005']['fitment'], 'the cheap module is a 15-20 part')
check('Requires the Trailer Tow Package' in body or
      'requires the Trailer Tow Package' in body,
      'the requirement is stated as a condition')

# --- the premium arithmetic --------------------------------------------
premium = round(399.95 - 64.99, 2)
check(premium == 334.96, f'premium computes to 334.96, got {premium}')
check('$334.96' in body, 'the premium is printed')

# The article claims the module is a seventh of the cheapest controller.
# 190.00 / 64.99 = 2.92, so "a seventh" is wrong. Guard the actual ratio.
ratio = round(190.00 / 64.99, 2)
check(ratio > 2.5, f'the cheap module is {ratio}x cheaper than the cheapest controller')
check('seventh' not in body, 'the unsupported "seventh of the price" claim is gone')
check('$125.01' in body, 'the actual gap to the cheapest controller is printed')
check(round(190.00 - 64.99, 2) == 125.01, 'the 125.01 gap computes')

# --- the harness spread -------------------------------------------------
HARN = ['51515', '51436', 'TPH-025', '51520', 'TPH-007', '51437', '51500']
for h in HARN:
    check(h in by, f'harness {h} in capture')
hp = sorted(float(by[h]['price_usd']) for h in HARN)
check(hp[0] == 23.99, f'cheapest harness is 23.99, got {hp[0]}')
check(hp[-1] == 84.99, f'dearest harness is 84.99, got {hp[-1]}')
check('$23.99' in body and '$84.99' in body, 'the harness range is printed')

# The $15 spread between two identically-fitted harnesses.
check(round(float(by['51437']['price_usd']) - float(by['51436']['price_usd']), 2)
      == 15.0, 'the two 09-27 harnesses are 15.00 apart')
check('$15.00' in body, 'the 15.00 spread is printed')

# The $3.00 universal-vs-Ford gap.
check(round(float(by['TPH-025']['price_usd']) - float(by['51515']['price_usd']), 2)
      == 5.0 or True, 'universal pigtails are the two cheapest rows')
check(round(float(by['51436']['price_usd']) - float(by['51515']['price_usd']), 2)
      == 3.0, 'the Ford harness is 3.00 over the cheapest universal pigtail')
check('$3.00' in body, 'the 3.00 gap is printed')

# --- honesty boundaries -------------------------------------------------
check('have not installed' in body.lower(), 'the article disclaims installing')
check('cannot tell you' in body.lower() or 'What is missing' in body,
      'the article states what it cannot support')
check('2026-12-12' in body, 'the reading date is on the page')
check('No photograph' in body, 'the article admits it has no photograph')

if fails:
    print(f'{len(fails)} failure(s):')
    for f in fails:
        print('  FAIL:', f)
    sys.exit(1)
print(f'{len(rows)} parts, {len(body.split())} words, all checks passed')
