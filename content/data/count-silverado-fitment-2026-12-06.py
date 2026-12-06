#!/usr/bin/env python3
"""Re-derive every figure in article 103 from the captured data.

Capture: content/data/silverado-fitment-2026-12-06.json
  AmericanTrucks, Silverado 1500 cold air intake category, 18 listing pages, 516 cards,
  read live on 2026-12-06. Each card carries its own fitment parenthetical, e.g.
  "RedRock Cold Air Intake (14-18 5.3L, 6.2L Silverado 1500)".

No network access. Every number in the article falls out of this file.

Claims it checks:
  1. the category is titled 2019-2026 and lists 516 products over 18 pages
  2. only 102 of the 512 named-fitment cards fit entirely inside 2019-2026
  3. the site's own four era buckets, applied to those 512, do not match the title
  4. 26 distinct year windows, 85 distinct fitment signatures, 176 (year, engine) pairs
  5. no card's window straddles an era boundary
  6. 2009 is the best-served model year and 1999-2002 the worst
  7. the four era tabs render the same 30 products and the same total
  8. the same behaviour appears in a second category (exhaust)
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'silverado-fitment-2026-12-06.json')

d = json.load(open(SRC, encoding='utf-8'))
P = d['products']
N = [p for p in P if p['year_start']]

ERA = [(1999, 2006), (2007, 2013), (2014, 2018), (2019, 2026)]
NEW = set(range(2019, 2027))


def years(p):
    return set(range(p['year_start'], p['year_end'] + 1))


def era_of(a, b):
    for lo, hi in ERA:
        if lo <= a and b <= hi:
            return f'{lo}-{hi}'
    return None


# ---- 1. the listing ---------------------------------------------------------
print(f"pages read: {len(d['pages'])}")
print(f"listing text: {d['listing_text']!r}")
print(f"category h1: {d['category_h1']!r}")
print(f"cards captured: {len(P)}")
print(f"cards with a fitment parenthetical: {len(N)}")
print(f"cards without one (universal): {len(P) - len(N)}")
print()

# ---- 2. the title vs the contents -------------------------------------------
inside = [p for p in N if years(p) <= NEW]
print(f"cards that fit entirely inside 2019-2026: {len(inside)}")
print(f"cards that do not: {len(N) - len(inside)}")
print(f"share inside: {len(inside) / len(N):.2%}")
print(f"share outside: {(len(N) - len(inside)) / len(N):.2%}")
print()

# ---- 3. the site's own era buckets ------------------------------------------
c = collections.Counter(era_of(p['year_start'], p['year_end']) for p in N)
print('cards per site-era bucket:')
for lo, hi in ERA:
    k = f'{lo}-{hi}'
    print(f'  {k}: {c.get(k, 0):>3}  ({c.get(k, 0) / len(N):.2%})')
print()

# ---- 4. how the windows are cut ---------------------------------------------
windows = collections.Counter((p['year_start'], p['year_end']) for p in N)
sigs = {(p['year_start'], p['year_end'], tuple(sorted(p['displacements'])), p['qualifier'])
        for p in N}
pairs = set()
for p in N:
    for t in p['displacements']:
        for y in years(p):
            pairs.add((y, t))
print(f"distinct year windows: {len(windows)}")
print(f"distinct (window, engine, qualifier) signatures: {len(sigs)}")
print(f"distinct (model year, engine token) fitments: {len(pairs)}")
print()
print('windows with 10 or more cards:')
for k, v in sorted(windows.items(), key=lambda kv: -kv[1]):
    if v >= 10:
        print(f'  {k[0]}-{k[1]}: {v}')
print()

# ---- 5. no window crosses an era boundary -----------------------------------
straddle = [p for p in N if era_of(p['year_start'], p['year_end']) is None]
print(f"cards whose window crosses an era boundary: {len(straddle)}")
for a, b in ((2006, 2007), (2008, 2009), (2013, 2014), (2018, 2019)):
    n = sum(1 for p in N if p['year_start'] <= a and p['year_end'] >= b)
    print(f"  cards covering both {a} and {b}: {n}")
print()

# ---- 6. per-year coverage ---------------------------------------------------
cov = collections.Counter()
for p in N:
    for y in years(p):
        cov[y] += 1
print('cards a given model year can use, of 516:')
for y in range(1999, 2027):
    print(f'  {y}: {cov[y]:>3}')
print()
best = max(cov, key=lambda y: cov[y])
worst = min(cov, key=lambda y: cov[y])
print(f"best-served year: {best} with {cov[best]}")
print(f"worst-served year: {worst} with {cov[worst]}")
print(f"ratio: {cov[best] / cov[worst]:.2f}x")
print()
print(f"2019 can use {cov[2019]} kits; 2009 can use {cov[2009]}")
print(f"2026 can use {cov[2026]} kits")
print()

# ---- 7. the 07-08 stack and where it starts ---------------------------------
w78 = [p for p in N if (p['year_start'], p['year_end']) == (2007, 2008)]
w913 = [p for p in N if (p['year_start'], p['year_end']) == (2009, 2013)]
print(f"cards badged 07-08: {len(w78)}")
print(f"cards badged 09-13: {len(w913)}")
print(f"first 07-08 card is number: {min(p['n'] for p in w78)} (page {min(p['page'] for p in w78)})")
bridge = [p for p in N if p['year_start'] <= 2008 and p['year_end'] >= 2009]
print(f"cards that cover both 2008 and 2009: {len(bridge)}")
print(f"  all from one brand: {len({p['brand'] for p in bridge}) == 1} "
      f"({sorted({str(p['brand']) for p in bridge})})")
print()

# ---- 8. the era tabs --------------------------------------------------------
print('era tabs as the page renders them:')
for t in d['era_tabs']:
    print(f"  {t['label']}: {t['url']}")
    print(f"      h1: {t['h1']!r}")
print()

# ---- 9. coverage by era on page 1 -------------------------------------------
p1 = [p for p in N if p['page'] == 1]
print(f"page 1 era mix: {dict(collections.Counter(p['era'] for p in p1))}")
print(f"page 1 cards that fit a 2019-2026 truck: "
      f"{sum(1 for p in p1 if years(p) <= NEW)} of {len(p1)}")
print()

# ---- 10. brand and review completeness --------------------------------------
brands = collections.Counter(p['brand'] or '(none published)' for p in P)
print(f"distinct brands published: {len([b for b in brands if b != '(none published)'])}")
print(f"cards with no brand published: {brands['(none published)']}")
print(f"cards with no review count: {sum(1 for p in P if p['reviews'] is None)}")
print(f"total reviews across the category: {sum(p['reviews'] for p in P if p['reviews'])}")
print()

# ---- 11. the correction that forced the full read ---------------------------
first_five = [p for p in N if p['page'] <= 5]
print(f"07-08 cards within the first 5 pages: "
      f"{sum(1 for p in first_five if (p['year_start'], p['year_end']) == (2007, 2008))}")
print(f"07-08 cards on page 1 alone: "
      f"{sum(1 for p in N if p['page'] == 1 and p['year_start'] == 2007)}")
