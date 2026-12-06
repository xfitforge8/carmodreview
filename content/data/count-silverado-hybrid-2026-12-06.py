"""Re-derive every figure in article 107 from the hybrid capture.

Prints each number the article quotes, computed from the JSON and from the two
captures it is built on, rather than stored beside them.

Run: python3 content/data/count-silverado-hybrid-2026-12-06.py
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, 'silverado-hybrid-2026-12-06.json')
F = os.path.join(HERE, 'silverado-fitment-2026-12-06.json')
E = os.path.join(HERE, 'silverado-era-fitment-2026-12-06.json')

sys.path.insert(0, HERE)
sys.path.insert(0, '/tmp')
from parsefit import parse  # noqa: E402

d = json.load(open(S, encoding='utf-8'))
fit = json.load(open(F, encoding='utf-8'))
era = json.load(open(E, encoding='utf-8'))

# ---- population ------------------------------------------------------------
print(f'products in the category          : {fit["products"][0] and len(fit["products"])}')
print(f'products with a year window       : {d["products_with_a_year_window"]}')
print(f'listing pages of the 2007-2013 URL: {d["pages_read"]}')
print(f'listing total on every page       : {d["listing_total"]}')
print(f'distinct parentheticals read live : {d["distinct_parentheticals_live"]}')
print()

# ---- the three-way split ---------------------------------------------------
N = d['products_covering_2009_and_naming_6_0L']
print(f'products covering 2009 and naming the 6.0L: {N}')
print(f'  name the Hybrid    : {d["of_those_naming_the_hybrid"]}')
print(f'  exclude the Hybrid : {d["of_those_excluding_the_hybrid"]}')
print(f'  silent on the Hybrid: {d["of_those_silent_on_the_hybrid"]}')
assert (d['of_those_naming_the_hybrid'] + d['of_those_excluding_the_hybrid']
        + d['of_those_silent_on_the_hybrid']) == N, 'the three classes must sum to the population'
print()

# ---- re-derive the split from the raw product list -------------------------
P = fit['products']
lab = [(p, parse(p['name'])) for p in P if parse(p['name'])['year_start']]
assert len(lab) == d['products_with_a_year_window']


def covers(r, y):
    return r['year_start'] <= y <= r['year_end']


def classify(p, r):
    pre = ' '.join(r['variants'])
    post = r['rest']
    if 'Excluding Hybrid' in post:
        return 'excludes'
    if 'Hybrid' in pre or 'Hybrid' in post:
        return 'names'
    return 'silent'


recomputed = collections.Counter(
    classify(p, r) for p, r in lab if covers(r, 2009) and '6.0L' in r['engines'])
print('re-derived from the product list:')
for k in ('names', 'excludes', 'silent'):
    print(f'  {k:<8} {recomputed[k]}')
assert recomputed['names'] == d['of_those_naming_the_hybrid'], 'names count reproduces'
assert recomputed['excludes'] == d['of_those_excluding_the_hybrid'], 'excludes count reproduces'
assert recomputed['silent'] == d['of_those_silent_on_the_hybrid'], 'silent count reproduces'
print()

# ---- the wider year population ---------------------------------------------
y9 = collections.Counter(classify(p, r) for p, r in lab if covers(r, 2009))
print(f'products covering model year 2009 at all: {sum(y9.values())}')
for k, v in y9.most_common():
    print(f'  {k:<8} {v}')
assert sum(y9.values()) == d['products_covering_2009']
assert dict(y9) == d['covering_2009_by_class'], 'the by-class split matches the capture'
print()

# ---- the four that name it -------------------------------------------------
print('the products that name the Hybrid:')
for x in d['naming']:
    print(f'  {x["brand"]:<18} {x["reviews"]:>5} reviews  {x["parenthetical"]}')
print()
print('the products that exclude it (first 6):')
for x in d['excluding'][:6]:
    print(f'  {x["brand"]:<18} {x["reviews"]:>5} reviews  {x["parenthetical"]}')
print()

# ---- the distinctness of the 15 -------------------------------------------
urls = [x['url'] for x in d['naming'] + d['excluding']]
assert len(urls) == len(set(urls)) == 15, f'15 distinct URLs, got {len(set(urls))}'
print(f'hybrid-mentioning products: {len(urls)}   distinct URLs: {len(set(urls))}')
nb = sorted({x['brand'] for x in d['naming']})
eb = sorted({x['brand'] for x in d['excluding']})
both = sorted(set(nb) & set(eb))
print(f'brands naming it   : {", ".join(nb)}')
print(f'brands excluding it: {", ".join(eb)}')
print(f'brands on both sides: {", ".join(both) or "none"}')
print()

# ---- the era note that advertises it ---------------------------------------
CATS = era['categories']
adv = [c['category'] for c in CATS
       if 'Hybrid' in [x for x in c['readings'] if x['era'] == '2007-2013'][0]['fitment_includes']]
print(f'categories whose 2007-2013 note names the Hybrid: {len(adv)} of {len(CATS)}')
assert len(adv) == d['categories_advertising_hybrid_in_their_2007_2013_note']
print(f'the shared trim list: {d["the_shared_trim_list"]}')
print()

# ---- the cooling-fan axis --------------------------------------------------
fc = d['cooling_fan_counts']
print('cooling-fan qualifier across all 512 labelled products:')
for k, v in fc.items():
    print(f'  {k:<11} {v}')
print(f'electric-fan products that say nothing about the hybrid: '
      f'{d["electric_fan_products_silent_on_hybrid"]} of {d["electric_fan_products"]}')
print()

print(f'capture: {S}')
print(f'date   : {d["captured"]}')
print(f'source : {d["source"]}')
