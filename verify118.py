#!/usr/bin/env python3
"""Verify article 118 against the saved capture, independently of its prose.

The article is small and every number in it came from three listings read on
one day. That is exactly the shape of piece where a figure drifts during
editing and nobody notices, so the numbers are re-derived from the TSV here
rather than compared against a second copy of the same prose.

  python3 verify118.py
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, 'content', 'articles',
                   '118-kn-nextgen-50-silverado-real-install.md')
DATA = os.path.join(ROOT, 'content', 'data', 'kn-nextgen-2026-12-12.tsv')

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


rows = list(csv.DictReader(open(DATA, encoding='utf-8'), delimiter='\t'))
by = {r['mpn']: r for r in rows}
body = open(ART, encoding='utf-8').read()

# --- the capture itself -------------------------------------------------
check(len(rows) == 3, f'capture holds 3 kits, found {len(rows)}')
for mpn in ('50-3110', '50-3110D', '70-3110'):
    check(mpn in by, f'{mpn} present in the capture')

# --- prices -------------------------------------------------------------
check(by['50-3110']['price_usd'] == '425.99', 'oiled 50 is $425.99')
check(by['50-3110D']['price_usd'] == '425.99', 'dry 50 is $425.99')
check(by['70-3110']['price_usd'] == '549.99', '70 is $549.99')
check(f"${by['50-3110']['price_usd']}" in body, 'the $425.99 price is printed')
check('$549.99' in body, 'the $549.99 price is printed')

# The dry filter is free on this kit. That is the whole point of the pair.
check(by['50-3110']['price_usd'] == by['50-3110D']['price_usd'],
      'the dry and oiled 50 are the same price in the capture')
check('$0.00' in body or 'costs nothing extra' in body or 'charges nothing' in body,
      'the article states the dry filter costs nothing extra')

# The $124 gap is arithmetic, so it is checked rather than trusted.
gap = round(float(by['70-3110']['price_usd']) - float(by['50-3110']['price_usd']), 2)
check(gap == 124.0, f'70 minus 50 is 124.00, computed {gap}')
check('$124' in body, 'the $124 gap is printed')

# The $50.37 figure and the November prices are quoted from article 83's own
# table, which recorded this exact pair on 25 November. If that table ever
# changes, this article's "it was not free three weeks ago" claim stops being
# supported, so the two are tied together here.
art83 = open(os.path.join(ROOT, 'content', 'articles',
                          '83-intake-spec-block-fitment-guide.md'),
             encoding='utf-8').read()
row83 = [l for l in art83.splitlines() if '50-3110' in l and '50-3110D' in l]
check(row83, 'article 83 carries a 50-3110 / 50-3110D row')
if row83:
    check('375.62' in row83[0], 'article 83 records the oiled kit at 375.62')
    check('425.99' in row83[0], 'article 83 records the dry kit at 425.99')
    check('50.37' in row83[0], 'article 83 records the 50.37 premium')
check('$375.62' in body and '$50.37' in body,
      'this article prints the November price and the premium it wrote about')

# --- fitment ------------------------------------------------------------
check('5.3L' in by['50-3110']['fitment'], 'the 50 is a 5.3L fitment')
check('V8' in by['70-3110']['fitment'] and '5.3' not in by['70-3110']['fitment'],
      'the 70 is listed as V8, not 5.3L')
check('19-26' in body, 'the year range is printed')

# --- stock and reviews --------------------------------------------------
check(by['50-3110']['in_stock'] == 'TRUE', 'the fitted kit is in stock')
check(by['50-3110']['reviews'] == '69', 'the fitted kit reads 69 reviews')
check('69' in body, 'the review count is printed')
check(by['70-3110']['reviews'] == '7', 'the 70 reads 7 reviews')

# --- the CARB finding, which is the reason the piece exists -------------
for mpn in ('50-3110', '50-3110D', '70-3110'):
    check(by[mpn]['carb_hits_page'] == '0',
          f'{mpn} page source has zero CARB-family hits')
    check(by[mpn]['carb_hits_visible'] == '0',
          f'{mpn} visible text has zero CARB-family hits')
check('zero times' in body, 'the article states the zero count')
check('not telling you it is legal' in body,
      'the article refuses to infer legality')

# --- the carousel trap --------------------------------------------------
# The article tells the reader about the $259.99 decoy. If that number is in
# the capture as a note, it must also be in the prose, or the warning is gone.
check('259.99' in by['50-3110']['notes'], 'the decoy price is recorded in the capture')
check('$259.99' in body, 'the decoy price is disclosed to the reader')

# --- attribution boundaries --------------------------------------------
check('did not time' in body.lower() or 'not my timing' in body.lower(),
      'the article disclaims timing the install')
check('not dyno' in body.lower() or 'did not dyno' in body.lower(),
      'the article disclaims dynoing the part')
check('No photograph' in body or 'no photograph' in body.lower(),
      'the article admits it has no photograph')
check('2026-12-12' in body, 'the reading date is on the page')

# --- duration and honesty of the hour claim -----------------------------
check('about an hour' in body, 'the hour figure is attributed')
check('one out of three' in body or 'one-of-three' in body,
      'the difficulty rating is printed as the seller rates it')

if fails:
    print(f'{len(fails)} failure(s):')
    for f in fails:
        print('  FAIL:', f)
    sys.exit(1)
print(f'{len(rows)} kits, {len(body.split())} words, all checks passed')
