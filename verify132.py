#!/usr/bin/env python3
"""Re-derive every figure in 132-truck-tuner-fits-no-truck.md from the capture.

Uses tuners2026.py -- the same classifier the article's numbers came from -- so
the article and this file cannot drift apart silently. The classifier was
revised four times while the article was drafted, each revision removing a
group the tune-device pattern had wrongly caught, so the exclusions are
asserted on named SKUs rather than trusted as a block.

Run: python3 verify132.py
"""
import re
import statistics
import sys

import tuners2026 as T

TSV = 'content/data/truck-tuners-2026-12-22.tsv'
MD = 'content/articles/132-truck-tuner-fits-no-truck.md'

CHECKS = [0]
FAILS = []


def check(ok, label, detail=None):
    CHECKS[0] += 1
    if not ok:
        FAILS.append('%s  %r' % (label, detail))


def main():
    rows = T.load(TSV)
    flat = re.sub(r'\s+', ' ', open(MD, encoding='utf-8').read())

    tuners = [r for r in rows if T.kind(r) == 'tuner']

    # --- totals -----------------------------------------------------------
    check(len(rows) == 202, '202 unique products', len(rows))
    check(len(tuners) == 81, '81 tune devices', len(tuners))
    for k, n in (('efi-conversion', 16), ('forced-induction', 11), ('other', 94)):
        check(len([r for r in rows if T.kind(r) == k]) == n,
              '%s is %d' % (k, n), len([r for r in rows if T.kind(r) == k]))
    check(len(tuners) + 16 + 11 + 94 == 202, 'the four groups sum to 202', None)
    check(len(rows) - len(tuners) == 121, '121 are not tune devices', len(rows) - len(tuners))

    # The exclusions, asserted on the SKUs that forced each rule.
    for sku, want in (('EDL-15665', 'forced-induction'),   # $11,545 E-Force supercharger
                      ('SNE-550-849K', 'efi-conversion'),  # Holley Sniper 2300
                      ('JMS-EGT9617NG', 'other'),          # EGT sensor kit
                      ('HPT-H-002-09', 'other'),           # OBDII adapter cable
                      ('MCG-65300', 'other'),              # spline drive socket
                      ('SRC-1845', 'tuner'),               # a real Flashpaq
                      ('EGE-31505-4', 'tuner')):           # Juice inline module
        got = next((T.kind(r) for r in rows if r['sku'] == sku), None)
        check(got == want, '%s classifies as %s' % (sku, want), got)

    # --- the fitment gap --------------------------------------------------
    half = [r for r in tuners if T.named_trucks(r)]
    heavy_only = [r for r in tuners if T.named_heavy(r) and not T.named_trucks(r)]
    check(len(half) == 9, '9 tuners name a half-ton', len(half))
    check(len(tuners) - len(half) == 72, '72 name no half-ton', len(tuners) - len(half))
    check(len(heavy_only) == 14, '14 name a heavy-duty truck only', len(heavy_only))

    per = {}
    for r in tuners:
        for t in T.named_trucks(r):
            per[t] = per.get(t, 0) + 1
    for t, n in (('Silverado', 4), ('Sierra', 4), ('Ram 1500', 3),
                 ('Tundra', 1), ('Ranger', 1)):
        check(per.get(t) == n, '%s is named %d times' % (t, n), per.get(t))
    for t in ('F-150', 'Tacoma', 'Colorado', 'Canyon'):
        check(per.get(t, 0) == 0, '%s is named zero times' % t, per.get(t))
    check(sum(per.values()) == 13, 'the per-truck column sums to 13 (4 multi-truck cards)',
          sum(per.values()))

    multi = [r for r in tuners if len(T.named_trucks(r)) > 1]
    check(len(multi) == 4, 'four cards name more than one truck',
          [(r['sku'], T.named_trucks(r)) for r in multi])
    check(all(set(T.named_trucks(r)) == {'Silverado', 'Sierra'} for r in multi),
          'every multi-truck card names exactly Silverado + Sierra',
          [(r['sku'], T.named_trucks(r)) for r in multi])

    # The Ram anchoring bug: 2500/3500 must not land in the half-ton column.
    ram_hd = [r for r in tuners if re.search(r'ram\s*(2500|3500)', T.text(r), re.I)]
    check(len(ram_hd) > 0, 'the capture contains Ram HD tuners', len(ram_hd))
    check(all('Ram 1500' not in T.named_trucks(r) or
              re.search(r'ram\s*1500', T.text(r), re.I) for r in ram_hd),
          'no Ram HD card is filed as a Ram 1500 on the HD designation alone', None)

    # --- the "nothing at all" group ---------------------------------------
    VEH = re.compile(r'\b(chevy|chevrolet|ford|dodge|gmc|toyota|nissan|jeep|ram|'
                     r'cummins|duramax|powerstroke|gas|diesel|vehicle|truck|pickup)\b', re.I)
    nothing = [r for r in tuners if not T.named_trucks(r) and not T.named_heavy(r)
               and not VEH.search(T.text(r))]
    check(len(nothing) == 6, 'six tuners name nothing at all', [r['sku'] for r in nothing])
    credit = [r for r in nothing if 'Credit' in r['line']]
    check(len(credit) == 5, 'five of the six are HP Tuners credit packages',
          [r['sku'] for r in credit])

    # --- CARB -------------------------------------------------------------
    carb = [r for r in tuners if T.mentions_carb(r)]
    check(len(carb) == 1, 'exactly one tuner mentions CARB', [r['sku'] for r in carb])
    check(bool(carb) and carb[0]['sku'] == 'SRC-4845',
          'the CARB card is the Superchips Flashpaq', carb and carb[0]['sku'])
    check(bool(carb) and 'CARB Edition' in carb[0]['desc'],
          'and its description says "CARB Edition"', carb and carb[0]['desc'])
    check(bool(carb) and not re.search(r'\bD-\d{3}', carb[0]['desc']),
          'and it prints no EO number', carb and carb[0]['desc'])
    check(bool(carb) and all(re.search(x, carb[0]['desc'])
                             for x in ('Chevy', 'Dodge', 'Ford', 'GMC')),
          'and it names four makes', carb and carb[0]['desc'])

    # --- price ------------------------------------------------------------
    priced = [T.price(r) for r in tuners if T.price(r)]
    check(len(priced) == 81, 'all 81 tuners publish a price', len(priced))
    vals = sorted(priced)
    check(abs(vals[0] - 195.00) < 0.005, 'cheapest tuner is $195.00', vals[0])
    check(abs(vals[-1] - 1599.99) < 0.005, 'dearest tuner is $1,599.99', vals[-1])
    check(abs(statistics.median(vals) - 649.99) < 0.005, 'median is $649.99',
          statistics.median(vals))
    check(round(vals[-1] / vals[0]) == 8, 'spread is 8x', round(vals[-1] / vals[0]))
    sale = [r for r in tuners if T.list_price(r)]
    check(len(sale) == 51, '51 of 81 are on sale', len(sale))
    cheapest = min(tuners, key=T.price)
    check(cheapest['sku'] == 'HPT-ECM-00-L5P-K',
          'the cheapest device is the HP Tuners ECM upgrade kit', cheapest['sku'])
    check(abs(T.price(cheapest) - 195.00) < 0.005, 'and it is $195.00', T.price(cheapest))
    dearest = max(tuners, key=T.price)
    check(dearest['sku'] == 'EGE-22602-4',
          'the dearest is the Edge Pulsar Insight CTS4', dearest['sku'])
    check('Juice' in ' '.join(r['line'] for r in tuners),
          'the Juice modules are present', None)
    juice = sorted(set(T.price(r) for r in tuners if 'Juice' in r['line']))
    check(juice == [1449.99, 1499.99], 'Juice modules run $1,449.99-$1,499.99', juice)

    # --- copy -------------------------------------------------------------
    for phrase in ['202', '81', '72', '121', '16', '11', '94', '20', '798',
                   'Nine of eighty-one', 'Seventy-two of eighty-one',
                   'One card of eighty-one', 'Six name literally nothing',
                   '$195.00', '$1,599.99', '8×', '$649.99', '51 of 81',
                   '$448.95', 'CARB Edition', 'F-150', 'Tacoma', 'Colorado', 'Canyon',
                   'Silverado', 'Sierra', 'Ram 1500', 'Tundra', 'Ranger',
                   '3.0L Diesel', 'GT Platinum Tuner, Each', '13.99']:
        check(phrase in flat, 'article prints %r' % phrase)

    for stale in ['Eighty-five', '85 tuner', '62 of the', '62 name',
                  'the honest count of', '32×', '$599.99', '$49.99',
                  'name nine makes']:
        check(stale not in flat, 'article does not print stale %r' % stale)

    if FAILS:
        print('FAIL %d of %d checks' % (len(FAILS), CHECKS[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('PASS -- %d checks, all figures re-derived from the capture' % CHECKS[0])


if __name__ == '__main__':
    main()
