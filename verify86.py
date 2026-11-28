#!/usr/bin/env python3
"""Verify article 86 (hitch anti-rattle) against the TSV read live 2026-11-27."""
import csv
import sys

TSV = 'content/data/hitch-anti-rattle-2026-11-27.tsv'
ART = 'content/articles/86-hitch-rattle-which-fix-silverado.md'

rows = list(csv.DictReader(open(TSV), delimiter='\t'))
art = open(ART, encoding='utf-8').read()

fails = []
n = 0


def check(desc, cond):
    global n
    n += 1
    if not cond:
        fails.append(desc)


# ---- structure -----------------------------------------------------------
check('sixteen rows', len(rows) == 16)
prices = [float(r['price']) for r in rows]
revs = [int(r['reviews']) for r in rows]

check('cheapest 24.99', min(prices) == 24.99)
check('dearest 180.00', max(prices) == 180.00)
check('range stated in article', '$24.99 to $180.00' in art)
check('15 of 16 under $100', sum(1 for p in prices if p < 100) == 15)
check('one part at $180', prices.count(180.00) == 1)

# ---- the can/cannot split ------------------------------------------------
yes = [r for r in rows if r['addresses_rattle'] == 'yes']
no = [r for r in rows if r['addresses_rattle'] == 'no']
check('eleven can address a rattle', len(yes) == 11)
check('five cannot', len(no) == 5)

cannot_prices = sorted(float(r['price']) for r in no)
check('misfit prices match article',
      cannot_prices == [29.99, 29.99, 49.99, 49.99, 180.00])

types_no = sorted(r['type'] for r in no)
check('misfit types are the five named',
      types_no == ['alignment', 'base_deck', 'dring', 'dring', 'step_hardware'])

check('article calls out the $180 deck', 'Sloggn Gear Receiver Hitch Mounted Base Deck' in art
      or '$180.00 base deck' in art)
check('article calls out both D-rings', art.count('D-Ring') + art.count('D-ring') >= 2)
check('article calls out the alignment tool', 'alignment tool' in art.lower())

# ---- Rhino combo ---------------------------------------------------------
rhino = [r for r in rows if r['name'].startswith('Rhino')]
check('two Rhino listings', len(rhino) == 2)
check('both Rhino at 26.90', all(r['price'] == '26.90' for r in rhino))
check('Rhino sizes are 2 and 2.50',
      sorted(r['receiver_in'] for r in rhino) == ['2', '2.50'])
check('Rhino both are combos', all('Combo' in r['name'] for r in rhino))
check('article states 26.90 combo', '$26.90' in art)
check('article says size step is free for Rhino', 'size difference is free' in art)

# ---- Gen-Y $1.00 step ----------------------------------------------------
geny = [r for r in rows if r['name'].startswith('Gen-Y')]
check('two Gen-Y listings', len(geny) == 2)
gy = {r['receiver_in']: float(r['price']) for r in geny}
check('Gen-Y 2in 28.99', gy.get('2') == 28.99)
check('Gen-Y 2.5in 29.99', gy.get('2.50') == 29.99)
check('Gen-Y delta is 1.00', round(gy['2.50'] - gy['2'], 2) == 1.00)
check('article states the $1.00 step', '$1.00' in art)

# ---- unbranded clamps ----------------------------------------------------
plain = [r for r in rows if r['name'] in ('2-Inch Hitch Anti-Rattle Clamp',
                                          '2-1/2-Inch Anti-Rattle Clamp')]
check('two unbranded clamps', len(plain) == 2)
pl = {r['receiver_in']: r for r in plain}
check('unbranded 2in 54.99', pl['2']['price'] == '54.99')
check('unbranded 2.5in 59.99', pl['2.50']['price'] == '59.99')
check('unbranded delta 5.00',
      round(float(pl['2.50']['price']) - float(pl['2']['price']), 2) == 5.00)
check('both unbranded have 4 reviews',
      pl['2']['reviews'] == pl['2.50']['reviews'] == '4')
check('article says unbranded clamps are dearest genuine',
      'do not name a manufacturer' in art or 'do not name a brand' in art)
# The dearest clamp overall must be one of the unbranded pair.
dearest_clamp = max((r for r in rows if r['type'] == 'clamp'),
                    key=lambda r: float(r['price']))
check('dearest clamp is unbranded', dearest_clamp['name'] == '2-1/2-Inch Anti-Rattle Clamp')

# ---- reviews -------------------------------------------------------------
check('seven listings carry reviews', sum(1 for r in revs if r > 0) == 7)
check('nine carry none', sum(1 for r in revs if r == 0) == 9)
check('total reviews 45', sum(revs) == 45)
check('max reviews 20', max(revs) == 20)
rugged = [r for r in rows if 'Rugged Ridge' in r['name']][0]
check('Rugged Ridge has the 20', rugged['reviews'] == '20')
check('Rugged Ridge is 35.99', rugged['price'] == '35.99')
bf = [r for r in rows if 'Tightener Anti-Rattle Clamp' in r['name']
      and 'Rhino' not in r['name']][0]
check('BF clamp has 11 reviews', bf['reviews'] == '11')
check('BF clamp 27.89', bf['price'] == '27.89')
check('Rhino both have zero reviews', all(r['reviews'] == '0' for r in rhino))

# ---- article prose -------------------------------------------------------
for tok in ['$24.99', '$26.90', '$27.89', '$28.99', '$29.99', '$35.99',
            '$44.00', '$49.99', '$54.99', '$59.99', '$180.00', '$1.00', '$5.00',
            '45', '20 reviews', '11 reviews']:
    check(f'article states {tok}', tok in art)

flat = ' '.join(art.split())
check('article says eleven / five split',
      'eleven are things that address movement and five are not' in flat)
check('article gives the shake test', 'shake' in art.lower())
check('no invented clearance figure', 'half-inch of clearance' not in art)
check('no invented gap measurement', 'thousandth' not in art.lower())
check('article says we did not install or test', 'did not install or test' in art)
check('has a read date', '27 November 2026' in art)

# ---- forbidden -----------------------------------------------------------
lower = art.lower()
check('no commission line', 'commission' not in lower)
check('no affiliate line', 'affiliate' not in lower)
check('no may-earn disclaimer', 'may earn' not in lower)
check('no CARB claim invented', 'carb' not in lower)
check('no 0-60 claim', '0-60' not in lower)
check('no invented torque spec', 'ft-lb' not in lower or 'publish' in lower)

print(f'{n} assertions, {len(fails)} failures')
for f in fails:
    print(f'  FAIL: {f}')
sys.exit(1 if fails else 0)
