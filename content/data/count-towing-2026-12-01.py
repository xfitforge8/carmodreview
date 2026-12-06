#!/usr/bin/env python3
"""Re-derive every figure in article 99 from the captured product pages.

Reads content/data/silverado-towing-2026-12-01.json, which holds the raw
JSON-LD and visible price text for all 30 products in the AmericanTrucks
2019-2026 Silverado 1500 Towing & Hitches category, captured 1 December 2026.

No network access. Run it and every number in the article should fall out.
"""
import json
import os
import re
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'silverado-towing-2026-12-01.json')

CAPTURED = '2026-12-01'

raw = json.load(open(SRC, encoding='utf-8'))
P = [p for p in raw.values() if not p.get('err')]
P.sort(key=lambda p: float(p['price']))

print(f'products captured: {len(P)}')
errors = [p for p in raw.values() if p.get('err')]
print(f'capture errors:    {len(errors)}')

# ---- the store-brand split -------------------------------------------------
# "Store Brand" is what the page's structured data says when the retailer
# cannot name a manufacturer. It is not printed anywhere a shopper can see.
store = [p for p in P if p.get('brand') == 'Store Brand']
named = [p for p in P if p.get('brand') != 'Store Brand']

print()
print('=== store brand vs named brand ===')
print(f'store brand (no manufacturer named): {len(store)}')
print(f'named brand:                         {len(named)}')
print(f'brands named: {collections.Counter(p["brand"] for p in named).most_common()}')

# ---- spec tables -----------------------------------------------------------
with_table = [p for p in P if p.get('table_rows')]
without = [p for p in P if not p.get('table_rows')]

print()
print('=== specification tables ===')
print(f'products with a spec table: {len(with_table)}')
print(f'products with none:         {len(without)}')
print(f'store-brand products with a spec table: '
      f'{sum(1 for p in store if p.get("table_rows"))}')
print(f'named-brand products with a spec table: '
      f'{sum(1 for p in named if p.get("table_rows"))}')
print(f'store-brand set == no-table set: '
      f'{set(p["url"] for p in store) == set(p["url"] for p in without)}')

fields = collections.Counter()
values = collections.defaultdict(collections.Counter)
for p in P:
    for r in (p.get('table_rows') or []):
        k, v = r.split(' = ', 1)
        fields[k.strip()] += 1
        values[k.strip()][v.strip()] += 1

print()
print('=== every spec field in the category ===')
for k in sorted(fields):
    print(f'  {k}: published by {fields[k]} products')
    for v, n in values[k].most_common():
        print(f'      {v!r} x{n}')

print()
print('rows per spec table:',
      sorted(len(p.get('table_rows') or []) for p in P if p.get('table_rows')))

# a table that names no measurable quantity
MEASURABLE = re.compile(
    r'\b(weight|capacity|length|width|height|diameter|gauge|amps?|volts?|'
    r'watts?|lbs?|pounds?|kg|mm|inch|amperage|wire|tow rating|max)', re.I)
qty_fields = [k for k in fields if MEASURABLE.search(k)]
print(f'fields naming a measurable quantity: {len(qty_fields)} {qty_fields}')

# ---- the empty panels ------------------------------------------------------
panels = collections.Counter(p.get('panel_text') for p in without)
print()
print('=== what the 20 empty Tech Specs panels actually contain ===')
for t, n in panels.most_common():
    print(f'  x{n}  {t!r}')

# ---- capacity claims in titles --------------------------------------------
CAP = re.compile(r'([\d,]+)\s*-?\s*lb', re.I)
capacity = [p for p in P if CAP.search(p['cat_name'])]
print()
print(f'titles stating a capacity figure: {len(capacity)} of {len(P)}')
for p in capacity:
    print(f'  {CAP.search(p["cat_name"]).group(0):<10} '
          f'spec fields={[r.split(" = ")[0] for r in (p.get("table_rows") or [])] or "NONE"}'
          f'  {p["cat_name"][:56]}')

# ---- price -----------------------------------------------------------------
prices = sorted(float(p['price']) for p in P)
print()
print('=== price ===')
print(f'spread: ${prices[0]:.2f} to ${prices[-1]:.2f}  ({prices[-1] / prices[0]:.1f}x)')
for label, g in (('store brand', store), ('named brand', named)):
    ps = sorted(float(p['price']) for p in g)
    med = ps[len(ps) // 2]
    print(f'  {label:<12} n={len(g):<3} ${ps[0]:>7.2f} to ${ps[-1]:>7.2f}  '
          f'median ${med:.2f}')

on_sale = [p for p in P if p.get('sale_price')]
print(f'on sale: {len(on_sale)} of {len(P)}')
for p in on_sale:
    print(f'  ${p["sale_price"]:>7} (list ${p["list_price"]:>7}, '
          f'save ${p["save_amt"]} = {p["save_pct"]}%)  {p["cat_name"][:52]}')

# ---- reviews ---------------------------------------------------------------
print()
print('=== reviews ===')
for label, g in (('store brand', store), ('named brand', named)):
    rated = [p for p in g if str(p.get('reviews', '')).isdigit()]
    tot = sum(int(p['reviews']) for p in rated)
    print(f'  {label:<12} {len(rated)} of {len(g)} publish a review count, '
          f'{tot} reviews between them')

pooled = [p for p in P if re.search(r'similar|Accessories Products',
                                    p.get('reviews_heading') or '', re.I)]
print(f'  pooled review headings: {len(pooled)} of {len(P)}')
for p in pooled:
    print(f'    {p["brand"]:<13} {p["reviews_heading"][:52]:<54} '
          f'{p["cat_name"][:36]}')

# ---- duplicate listings ----------------------------------------------------
print()
print('=== identical titles ===')
def norm(s):
    return re.sub(r'\s+', ' ', s or '').strip().lower()

for n, c in collections.Counter(norm(p['cat_name']) for p in P).items():
    if c > 1:
        g = [p for p in P if norm(p['cat_name']) == n]
        print(f'  x{c}  {g[0]["cat_name"]}')
        for p in g:
            print(f'      ${p["price"]:>7}  sku={p.get("sku"):<10} '
                  f'mpn={p.get("mpn"):<10} {p["url"].split("/")[-1][:58]}')

# ---- front tow hooks -------------------------------------------------------
hooks = [p for p in P if 'Front Tow Hooks' in p['cat_name']]
if len(hooks) == 2:
    h = sorted(hooks, key=lambda p: float(p['price']))
    print()
    print('=== the two front tow hooks ===')
    for p in h:
        print(f'  ${p["price"]:>6}  sku={p["sku"]}  mpn={p["mpn"]}  '
              f'rating={p["rating"]}  {p["cat_name"]}')
    print(f'  difference: ${float(h[1]["price"]) - float(h[0]["price"]):.2f}, '
          'and the listing title differs by one word')
