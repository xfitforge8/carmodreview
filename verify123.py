#!/usr/bin/env python3
"""Re-derive every figure in article 123 from the capture, not from the prose.

The capture is content/data/torque-converters-2026-12-12.tsv, one row per Summit
Racing torque converter as its search-result description line printed it on
12 December 2026. No product page was read, so nothing here may check a spec
block field -- only the description, the product name, the price and the list
price.
"""
import csv
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(ROOT, 'content', 'data', 'torque-converters-2026-12-12.tsv')
ART = os.path.join(ROOT, 'content', 'articles',
                   '123-torque-converter-stall-doesnt-set-price.md')

body = open(ART, encoding='utf-8').read()
rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='|'))
FAILS = []


def check(ok, msg):
    if not ok:
        FAILS.append(msg)


def price(r):
    return float(r['price'].replace('$', '').replace(',', ''))


STALL = re.compile(r'(\d[\d,]*)\s*(?:-\s*(\d[\d,]*)\s*)?(?:rpm\s*)?(?:Flash\s*)?Stall',
                   re.I)


def stall(r):
    """The stall band this description states, as (low, high), or None."""
    m = STALL.search(r['desc'])
    if not m:
        return None
    lo = int(m.group(1).replace(',', ''))
    hi = int(m.group(2).replace(',', '')) if m.group(2) else lo
    return (lo, hi)


DIAM = re.compile(r'(\d+(?:\.\d+)?)\s*in\.\s*Diameter', re.I)


def diam(r):
    """Converter diameter in inches, or None.

    Only the 'N in. Diameter' construction counts. SUM-700339 and SUM-700342
    both say '2.650 in. Hub Height', which is not a diameter, and the FTI
    SRLS40082 says '9.50 in.,' without the word at all -- that one is counted
    separately below.
    """
    m = DIAM.search(r['desc'])
    return float(m.group(1)) if m else None


by_sku = {r['sku']: r for r in rows}

# --- the set ------------------------------------------------------------
check(len(rows) == 25, f'capture holds 25 products, found {len(rows)}')
check(len(by_sku) == 25, 'every SKU in the capture is unique')

prices = sorted(price(r) for r in rows)
check(prices[0] == 299.99, f'cheapest is 299.99, found {prices[0]}')
check(prices[-1] == 1429.99, f'dearest is 1429.99, found {prices[-1]}')
spread = round(prices[-1] / prices[0], 2)
check(spread == 4.77, f'spread is 4.77x, computed {spread}')

# --- the ten that cover 3,000 rpm ---------------------------------------
three_k = [r for r in rows if stall(r) and stall(r)[0] <= 3000 <= stall(r)[1]]
check(len(three_k) == 10, f'10 products cover a 3,000 rpm stall, found {len(three_k)}')
tk = sorted(price(r) for r in three_k)
check(tk[0] == 299.99, f'the 3,000 rpm set starts at 299.99, found {tk[0]}')
check(tk[-1] == 1429.99, f'the 3,000 rpm set ends at 1429.99, found {tk[-1]}')
check(round(tk[-1] / tk[0], 2) == 4.77,
      f'the 3,000 rpm set spans 4.77x, computed {tk[-1] / tk[0]:.2f}')
check(round(tk[-1] / tk[0], 2) == spread,
      'the 3,000 rpm set spans the same range as the whole shelf')

# The cheapest and the dearest product on the page are both in that set.
check(price(min(rows, key=price)) == 299.99 and stall(min(rows, key=price)) == (2800, 3200),
      'the cheapest product states 2,800-3,200')
check(price(max(rows, key=price)) == 1429.99, 'the dearest product is 1,429.99')

# The table in the article, row by row.
TABLE = [
    ('SUM-G2698', 299.99, '2,800–3,200', 'TH350 / TH400'),
    ('SUM-G2704-10', 439.99, '3,000', '700R4 / 4L60 / 4L60E'),
    ('HUP-GM30', 497.99, '3,000', 'TH350 / TH400'),
    ('SUM-700335', 509.99, '2,800–3,200', '4L60E / 4L65E'),
    ('SUM-700360-BC', 619.99, '2,800–3,200', 'Powerglide / TH350 / TH400'),
    ('FTI-SB3000LS', 659.99, '3,000', '4L60E / 4L65E'),
    ('SUM-700344', 849.99, '3,000–3,200', '6L80E / 6L90E'),
    ('SUM-700342', 849.99, '3,000–3,200', '4L80E'),
    ('FTI-SRLS43082', 1099.99, '2,800–3,000', '4L80E / 4L85E'),
    ('FTI-SRL83082-3', 1429.99, '2,800–3,000', '6L80E / 6L85E / 6L90E'),
]
for sku, want_price, want_stall, want_fit in TABLE:
    r = by_sku[sku]
    check(price(r) == want_price, f'{sku} is {want_price}, capture says {price(r)}')
    lo, hi = stall(r)
    want = want_stall.replace(',', '')
    got = f'{lo:,}' if lo == hi else f'{lo:,}–{hi:,}'
    check(got == want_stall.replace('–', '–'),
          f'{sku} stall reads {want_stall}, capture says {got}')
    # Every transmission named in the table appears in the description.
    for part in [x.strip() for x in want_fit.split('/')]:
        check(re.search(re.escape(part), r['desc'], re.I),
              f'{sku} description names {part}')
check(len(TABLE) == 10, 'the 3,000 rpm table lists ten products')

# --- the $299.99 / $619.99 pair -----------------------------------------
cheap, dear = by_sku['SUM-G2698'], by_sku['SUM-700360-BC']
check(diam(cheap) == 10.0 and diam(dear) == 10.0, 'both pair members state 10 in.')
check(stall(cheap) == (2800, 3200) and stall(dear) == (2800, 3200),
      'both pair members state 2,800-3,200')
check(re.search(r'TH350', cheap['desc']) and re.search(r'TH350', dear['desc']),
      'both pair members name TH350')
check(re.search(r'TH400', cheap['desc']) and re.search(r'TH400', dear['desc']),
      'both pair members name TH400')
gap = round(price(dear) - price(cheap), 2)
check(gap == 320.00, f'the pair is 320.00 apart, computed {gap}')
ratio = round(price(dear) / price(cheap), 2)
check(ratio == 2.07, f'the pair is 2.07x apart, computed {ratio}')
# Only the dear one names a billet cover.
check(re.search(r'billet cover', dear['desc'], re.I), 'the dear pair member names a billet cover')
check(not re.search(r'billet', cheap['desc'], re.I), 'the cheap pair member names no billet part')
billet = [r['sku'] for r in rows if re.search(r'billet', r['desc'], re.I)]
check(sorted(billet) == ['FTI-SRLS40082', 'SUM-700360-BC'],
      f'two listings name billet, found {billet}')

# --- the 300 mm line ----------------------------------------------------
ls = by_sku['SUM-700335']
check(re.search(r'300\s*mm', ls['desc'], re.I), 'SUM-700335 states 300mm')
check(re.search(r'10 in\.\s*Diameter', ls['desc'], re.I), 'SUM-700335 states 10 in. Diameter')
check(round(300 / 25.4, 2) == 11.81, f'300mm is 11.81 in., computed {300 / 25.4:.2f}')
check(round(11.81 / 10.0, 2) == 1.18, '11.81 in. is 18% larger than 10 in.')
mm_rows = [r['sku'] for r in rows if re.search(r'\d+\s*mm\b', r['desc'], re.I)]
check(mm_rows == ['SUM-700335'], f'only one listing states millimetres, found {mm_rows}')

# --- how stall is stated ------------------------------------------------
single = [r for r in rows if stall(r) and stall(r)[0] == stall(r)[1]]
ranged = [r for r in rows if stall(r) and stall(r)[0] != stall(r)[1]]
none_stated = [r for r in rows if not stall(r)]
check(len(single) == 9, f'9 state a single stall figure, found {len(single)}')
check(len(ranged) == 14, f'14 state a range, found {len(ranged)}')
check(len(none_stated) == 2, f'2 state no stall, found {len(none_stated)}')
check(sorted(r['sku'] for r in none_stated) == ['FTI-SRLS40082', 'LUK-TC0017'],
      f'the two silent listings are FTI-SRLS40082 and LUK-TC0017, found '
      f'{[r["sku"] for r in none_stated]}')

widths = {}
for r in ranged:
    w = stall(r)[1] - stall(r)[0]
    widths[w] = widths.get(w, 0) + 1
check(widths == {200: 6, 400: 5, 300: 2, 600: 1},
      f'range widths are 6x200, 5x400, 2x300, 1x600, found {widths}')
check(len([r for r in ranged if (stall(r)[1] - stall(r)[0]) == 200]) == 6,
      'six ranges are 200 rpm wide')

# --- the title/description mismatch -------------------------------------
check(stall(by_sku['LUK-TC0017']) is None, 'LUK-TC0017 states no stall in the description')
check(re.search(r'stock stall', by_sku['LUK-TC0017']['line'], re.I),
      'LUK-TC0017 calls itself "Stock Stall" in the product name')
check(price(by_sku['LUK-TC0017']) == 572.99, 'LUK-TC0017 is 572.99')
check(stall(by_sku['FTI-SRLS40082']) is None,
      'FTI-SRLS40082 states no stall in the description')
check(re.search(r'3,200 stall', by_sku['FTI-SRLS40082']['line'], re.I),
      'FTI-SRLS40082 states 3,200 stall in the product name')
check(price(by_sku['FTI-SRLS40082']) == 1099.00, 'FTI-SRLS40082 is 1,099.00')
check(stall(by_sku['HUP-GM30']) == (3000, 3000), 'HUP-GM30 states 3,000 in the description')
# Its product name carries no stall figure -- "Pro-Street 30 Series" has a number,
# but not one in the "N Stall" construction the other listings use.
check(STALL.search(by_sku['HUP-GM30']['line']) is None,
      f'HUP-GM30 product name states no stall, found {by_sku["HUP-GM30"]["line"]!r}')
# The two places a stall figure lives, and the row that flips.
in_desc = {r['sku'] for r in rows if stall(r)}
in_name = {r['sku'] for r in rows if STALL.search(r['line'])}
check(len(in_desc) == 23, f'23 descriptions state a stall, found {len(in_desc)}')
check(len(in_name) == 23, f'23 product names state a stall, found {len(in_name)}')
check(sorted(in_desc - in_name) == ['HUP-GM30'],
      f'the description-only row is HUP-GM30, found {sorted(in_desc - in_name)}')
check(sorted(in_name - in_desc) == ['FTI-SRLS40082'],
      f'the name-only row is FTI-SRLS40082, found {sorted(in_name - in_desc)}')
check(len(in_desc | in_name) == 24, '24 of 25 state a stall in one place or the other')

# --- the FTI ladder -----------------------------------------------------
# Sorted by price the four land 3,200 / 2,800 / 3,000 / 2,600 -- the price does
# not follow the stall in either direction.
ladder = sorted([r for r in rows if r['sku'].startswith('FTI-SB')], key=price)
check(len(ladder) == 4, f'four FTI SB converters, found {len(ladder)}')
check([stall(r)[0] for r in ladder] == [3200, 2800, 3000, 2600],
      f'by price the stalls run 3,200/2,800/3,000/2,600, found '
      f'{[stall(r)[0] for r in ladder]}')
seq = [r['price'] for r in ladder]
check(seq == ['$632.99', '$632.99', '$659.99', '$659.99'],
      f'ladder prices are 632.99, 632.99, 659.99, 659.99, found {seq}')
# Printed by stall instead, the price alternates.
by_stall = sorted([r for r in rows if r['sku'].startswith('FTI-SB')],
                  key=lambda r: stall(r)[0])
check([r['price'] for r in by_stall] == ['$659.99', '$632.99', '$659.99', '$632.99'],
      f'by stall the prices alternate, found {[r["price"] for r in by_stall]}')
check(round(price(by_sku['FTI-SB2600LS']) - price(by_sku['FTI-SB2800LS']), 2) == 27.00,
      'the 2,600 rpm unit costs 27.00 more than the 2,800 rpm unit')
check(round(price(by_sku['FTI-SB3000LS']) - price(by_sku['FTI-SB3200LS']), 2) == 27.00,
      'the 3,000 rpm unit costs 27.00 more than the 3,200 rpm unit')
# What actually separates them.
ls_bolt = [r['sku'] for r in rows if re.search(r'LS Bolt Pattern', r['desc'], re.I)]
check(ls_bolt == ['FTI-SB3200LS'], f'only FTI-SB3200LS states an LS bolt pattern, found {ls_bolt}')
l70 = [r['sku'] for r in rows if re.search(r'4L70', r['desc'], re.I)]
check(len(l70) == 2 and 'FTI-SB2800LS' in l70,
      f'two listings name the 4L70E and one is FTI-SB2800LS, found {l70}')
check('FTI-SB2600LS' not in l70 and 'FTI-SB3000LS' not in l70,
      'the 2,600 and 3,000 rpm units stop at 4L65E')
for r in [by_sku[s] for s in ('FTI-SB2600LS', 'FTI-SB2800LS',
                              'FTI-SB3000LS', 'FTI-SB3200LS')]:
    check(diam(r) == 11.0, f'{r["sku"]} is 11.0 in.')
    check(re.search(r'lockup', r['desc'], re.I), f'{r["sku"]} states lockup')
    check(re.search(r'4L60E', r['desc']), f'{r["sku"]} names 4L60E')

# --- the correlation ----------------------------------------------------
stated = [r for r in rows if stall(r)]
check(len(stated) == 23, f'23 converters state a stall, found {len(stated)}')
r_val = round(statistics.correlation([stall(r)[0] for r in stated],
                                     [price(r) for r in stated]), 3)
check(r_val == 0.551, f'the stall/price correlation is 0.551, computed {r_val}')

# --- the diameter groups ------------------------------------------------
sized = [r for r in rows if diam(r)]
check(len(sized) == 14, f'14 state an "N in. Diameter", found {len(sized)}')
# The FTI SRLS40082 says "9.50 in.," without the word Diameter.
any_in = [r for r in rows if re.search(r'\d+(?:\.\d+)?\s*in\.', r['desc'], re.I)]
check(len(any_in) == 15, f'15 state a size in inches in any construction, found {len(any_in)}')
check(sorted({r['sku'] for r in any_in} - {r['sku'] for r in sized}) == ['FTI-SRLS40082'],
      'the one extra inch figure is FTI-SRLS40082 at 9.50 in.')
check(diam(by_sku['SUM-700339']) == 12.0, 'SUM-700339 states a 12 in. diameter')
# It also says "2.650 in. Hub Height", which is a hub measurement and not a
# diameter -- the reason the article counts sizes only from the "... Diameter"
# construction and says so.
check(re.search(r'2\.650 in\. Hub Height', by_sku['SUM-700339']['desc']),
      'SUM-700339 also states a 2.650 in. hub height')

groups = {}
for r in sized:
    groups.setdefault(diam(r), []).append(r)
check(sorted(groups) == [10.0, 11.0, 12.0],
      f'diameter groups are 10, 11, 12 in., found {sorted(groups)}')
check(len(groups[10.0]) == 5, f'five at 10 in., found {len(groups[10.0])}')
check(len(groups[11.0]) == 6, f'six at 11 in., found {len(groups[11.0])}')
check(len(groups[12.0]) == 3, f'three at 12 in., found {len(groups[12.0])}')

# --- the ten that state no size ----------------------------------------
NOSIZE = ['BMM-20404', 'SUM-G2704-13', 'HUP-GM25', 'SUM-G2704-10', 'BMM-70418',
          'HUP-GM30', 'LUK-TC0017', 'FTI-SRLS43082', 'FTI-SRL83082-3',
          'FTI-SRL80082-3']
check(len(NOSIZE) == 10, 'the no-size table lists ten products')
for sku in NOSIZE:
    r = by_sku[sku]
    check(not re.search(r'\d+(?:\.\d+)?\s*in\.|\d+\s*mm\b', r['desc'], re.I),
          f'{sku} states no size in its description')
    check(sku in body, f'{sku} is named in the article')
over_1k = [s for s in NOSIZE if price(by_sku[s]) > 1000]
check(len(over_1k) == 3, f'three of the ten cost more than 1,000, found {len(over_1k)}')
check(sorted(over_1k) == ['FTI-SRL80082-3', 'FTI-SRL83082-3', 'FTI-SRLS43082'],
      f'the three are the FTI SRL units, found {sorted(over_1k)}')

# --- transmission families ---------------------------------------------
FAM = {
    'TH350/TH400': (r'TH350|THM350|TH400|THM400', 8),
    '700R4/4L60': (r'700R4|4L60|4L65|4L70', 9),
    '4L80E/4L85E': (r'4L80|4L85', 4),
    '6L80E/6L90E': (r'6L80|6L85|6L90', 4),
}
for label, (pat, want) in FAM.items():
    hit = [r for r in rows if re.search(pat, r['desc'], re.I)]
    check(len(hit) == want, f'{label} matches {want} products, found {len(hit)}')
covered = {r['sku'] for r in rows
           if any(re.search(p, r['desc'], re.I) for p, _ in FAM.values())}
check(len(covered) == 25, f'all 25 name a transmission, found {len(covered)}')
# No row crosses two of the four families above -- every one names a single
# family, and SUM-700360-BC is the only row that adds Powerglide to its fitment.
multi = [r['sku'] for r in rows
         if sum(1 for p, _ in FAM.values() if re.search(p, r['desc'], re.I)) > 1]
check(multi == [], f'no row names two of the four families, found {multi}')
glide = [r['sku'] for r in rows if re.search(r'powerglide', r['desc'], re.I)]
check(glide == ['SUM-700360-BC'],
      f'SUM-700360-BC is the only row naming a Powerglide, found {glide}')

# --- every product the article names exists in the capture -------------
for sku in by_sku:
    check(sku in body, f'{sku} is named in the article')

if FAILS:
    print(f'FAIL — {len(FAILS)} check(s)')
    for f in FAILS:
        print('  *', f)
    sys.exit(1)
print(f'OK — 25 products, every figure re-derived from {os.path.basename(TSV)}')
