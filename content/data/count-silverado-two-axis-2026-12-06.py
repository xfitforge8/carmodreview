"""Re-derive every figure in article 106 from the two-axis capture.

Prints each number the article quotes, computed from the JSON rather than stored
beside it. Run: python3 content/data/count-silverado-two-axis-2026-12-06.py

If any printed figure stops matching the article, the article is wrong - this script
is the source, not a summary of it.
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, 'silverado-two-axis-2026-12-06.json')
F = os.path.join(HERE, 'silverado-fitment-2026-12-06.json')

d = json.load(open(S, encoding='utf-8'))
fit = json.load(open(F, encoding='utf-8'))

# ---- population ------------------------------------------------------------
YTOT = d['products_with_a_year_window']
TOTAL = d['products_total']
ENG = d['engines_named']
YEARS = d['years_covered']

print(f'products in the category        : {TOTAL}')
print(f'products with a year window     : {YTOT}')
print(f'products without a year window  : {len(d["products_without_a_year_window"])}')
print(f'engines named                   : {", ".join(ENG)}')
print()

# ---- the year axis ---------------------------------------------------------
by_year = {int(k): v for k, v in d['by_year'].items()}
assert len(by_year) == len(YEARS), 'by_year must cover every year'
print('year axis - products that cover each model year:')
for y in YEARS:
    print(f'  {y}  {by_year[y]:>4}')
print(f'  widest year: {max(by_year, key=by_year.get)} with {max(by_year.values())}')
print(f'  narrowest year: {min(by_year, key=by_year.get)} with {min(by_year.values())}')
print()

# ---- the engine axis -------------------------------------------------------
by_eng = d['by_engine']
assert set(by_eng) == set(ENG)
print('engine axis - products naming each engine, any year:')
for e in sorted(by_eng, key=lambda k: -by_eng[k]):
    print(f'  {e:<6} {by_eng[e]:>4}')
print(f'  sum, which exceeds {YTOT} because a product may name two engines: {sum(by_eng.values())}')
print()

# ---- the two together ------------------------------------------------------
grid = d['by_year_and_engine']
print('two axes - the cell a shopper actually stands in:')
for y in (1999, 2009, 2014, 2019, 2025, 2026):
    cells = {e: grid[e][str(y)] for e in ENG if grid[e][str(y)]}
    best = max(cells, key=cells.get)
    print(f'  {y}: {by_year[y]:>4} products cover the year, '
          f'largest single engine is {best} at {cells[best]}')
print()

print('named configurations:')
for c in d['configs']:
    print(f"  {c['where']:<10} {c['engine']:<6} -> {c['count']}")
print()

# ---- share of a year the best engine covers --------------------------------
share = d['best_engine_share_by_year']
print('share of each year the best-covered engine accounts for:')
for y in YEARS:
    v = share[str(y)]
    print(f"  {y}  {v['best_count']:>3} of {v['products']:>4}  {v['best_pct']:>3}%  via {v['best_engine']}")
mx = max(share.values(), key=lambda v: v['best_pct'])
mn = min(share.values(), key=lambda v: v['best_pct'])
print(f"  highest: {mx['best_pct']}%   lowest: {mn['best_pct']}%")
assert d['max_best_engine_share'] == mx['best_pct'], 'max share field matches the table'
print()

# ---- the era view ----------------------------------------------------------
print('by era tab - products and the engines that appear at all:')
for era, rec in d['by_era'].items():
    live = {e: n for e, n in rec['engines'].items() if n}
    dead = [e for e, n in rec['engines'].items() if not n]
    print(f"  {era}  products {rec['products']:>4}")
    print(f"      present: {', '.join(f'{e} {n}' for e, n in sorted(live.items(), key=lambda kv: -kv[1]))}")
    if dead:
        print(f"      absent : {', '.join(dead)}")
print()

# ---- the condition axis ----------------------------------------------------
print('conditions and trims that ride alongside the engine (never engines):')
for q, n in sorted(d['qualifiers'].items(), key=lambda kv: -kv[1]):
    print(f'  {n:>4}  {q}')
print()

# ---- the parenthetical is universal ---------------------------------------
prods = fit['products']
assert len(prods) == TOTAL
noparen = [p for p in prods if not p['name'].rstrip().endswith(')')]
print(f'products whose title ends in a parenthetical: {TOTAL - len(noparen)} of {TOTAL}')
print()

print(f'capture: {S}')
print(f'date   : {d["captured"]}')
print(f'source : {d["source"]}')
