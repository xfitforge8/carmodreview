#!/usr/bin/env python3
"""Re-derive every figure in article 105 from the captured data.

Capture: content/data/silverado-era-fitment-2026-12-06.json
  americantrucks.com, 17 Silverado 1500 categories, each read at all four of its era
  URLs, live on 2026-12-06.

No network access. Every number in the article falls out of this file.

Claims it checks:
  1. 17 categories x 4 era URLs = 68 readings, none missing
  2. the "Fitment Includes" note does follow the tab for most readings
  3. the grid does not: every sibling URL returns the same product set
  4. the counter does not: every sibling repeats its category's total verbatim
  5. the H1 does follow the tab
  6. which readings show another era's note instead of their own
  7. the default 2019-2026 note omits 2025 in every category
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'silverado-era-fitment-2026-12-06.json')

ERA = {'1999-2006': list(range(1999, 2007)),
       '2007-2013': list(range(2007, 2014)),
       '2014-2018': list(range(2014, 2019)),
       '2019-2026': list(range(2019, 2027))}

d = json.load(open(SRC, encoding='utf-8'))
C = d['categories']
R = [x for r in C for x in r['readings']]
SIB = [x for x in R if x['era'] != '2019-2026']


# ---- 1. the population -------------------------------------------------------
print(f"categories captured: {len(C)}")
print(f"era readings: {len(R)}")
print(f"  sibling readings (era != 2019-2026): {len(SIB)}")
print()

# ---- 2. the note does follow the tab ----------------------------------------
names = []
for r in C:
    for x in r['readings']:
        if tuple(x['fitment_years']) == tuple(ERA[x['era']]):
            names.append((r['category'], x['era']))
print(f"readings whose Fitment Includes names its own whole era: {len(names)}")
print(f"  of the 51 siblings: "
      f"{len([n for n in names if n[1] != '2019-2026'])}")
print()

# ---- 3. the grid does not ----------------------------------------------------
print('grid and counter, across the 51 sibling readings:')
print(f"  same product set as the default: "
      f"{len([x for x in SIB if x['same_grid_as_default']])}")
print(f"  same listing counter            : "
      f"{len([x for x in SIB if x['same_counter_as_default']])}")
print(f"  overlap values seen             : "
      f"{sorted({x['overlap_with_main'] for x in SIB})}")
print()

# ---- 4. the H1 does follow the tab ------------------------------------------
print(f"readings whose H1 names their own era: "
      f"{len([x for x in R if x['h1_mentions_era']])} of {len(R)}")
print(f"  of the 51 siblings: "
      f"{len([x for x in SIB if x['h1_mentions_era']])}")
print()

# ---- 5. the fitment note does NOT always follow the tab ---------------------
copied = []
for r in C:
    default = tuple(r['readings'][0]['fitment_years'])
    for x in r['readings']:
        if x['era'] == '2019-2026':
            continue
        if tuple(x['fitment_years']) == default and default != tuple(ERA[x['era']]):
            copied.append((r['category'], x['era'], list(x['fitment_years'])))
print(f"sibling readings showing another era's Fitment Includes line: {len(copied)}")
for c in copied:
    print(f'  {c[0]:<22} {c[1]:<10} -> {c[2]}')
print()

# ---- 6. years dropped from a reading's own era ------------------------------
print('years inside a tab\'s own era but absent from its Fitment Includes line:')
byspec = collections.defaultdict(list)
for r in C:
    dog = {c[1] for c in copied if c[0] == r['category']}
    for x in r['readings']:
        if x['era'] in dog:
            continue
        for y in x['years_missing_from_fitment']:
            byspec[(r['category'], x['era'])].append(y)
for (cat, era), ys in sorted(byspec.items()):
    print(f'  {cat:<22} {era:<10} missing {ys}')
print(f"  readings affected: {len(byspec)}")
print()

# ---- 7. the 2025 gap on the default line ------------------------------------
omits = [(r['category'], r['readings'][0]['years_missing_from_fitment']) for r in C
         if r['readings'][0]['years_missing_from_fitment']]
print(f"categories whose 2019-2026 Fitment Includes omits at least one year: {len(omits)}")
for cat, ys in omits:
    print(f'  {cat:<22} missing {ys}')

print()
print('the exact default Fitment Includes line, as captured:')
lines = collections.Counter(tuple(r['readings'][0]['fitment_years']) for r in C)
for k, v in lines.items():
    print(f'  {v:>2}x  {list(k)}')
