#!/usr/bin/env python3
"""Re-derive every figure in article 102 from the captured data.

Two captures, both read live:

  content/data/silverado-intakes-2026-12-06.json  AmericanTrucks, 30 cards
                                                   + 25 review widgets
  content/data/charger-intakes-2026-12-02.json    AmericanMuscle, 30 cards
  content/data/charger-intakes-reviews-2026-12-02.json  AmericanMuscle widgets

No network access. Every number in the article should fall out of this file.

The article makes these checkable claims:
  1. both categories show 30 cards, and both listings state a much larger total
  2. Silverado: 17 of 30 cards are above 500 true reviews, holding 6 values
  3. every one of those 17 renders the string "500+"
  4. the six values are 882, 883, 2158, 2817, 2819, 2820 -- a 3.2x span
  5. the widget re-read covers 25 of 30 pages and yields 9 distinct texts
  6. within a true-count pool the widget text is identical, count string included
  7. 2817/2819/2820 share one widget; the three differ only in JSON-LD
  8. 16 of 25 widgets' star bars sum to 101%, 2 sum to 99%
  9. the RedRock 882/883 widgets round to 4.4 against a displayed 4.5
 10. photo counts do not track review counts (r = 0.28)
 11. Charger comparison: 8 over 500, 4 distinct values
"""
import collections
import json
import os
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SLV = os.path.join(HERE, 'silverado-intakes-2026-12-06.json')
CHG = os.path.join(HERE, 'charger-intakes-2026-12-02.json')
CHR = os.path.join(HERE, 'charger-intakes-reviews-2026-12-02.json')

slv = json.load(open(SLV, encoding='utf-8'))
chg = json.load(open(CHG, encoding='utf-8'))
chr_ = json.load(open(CHR, encoding='utf-8'))

S = slv['products']
C = chg['products']
CR = chr_['products']

print(f'silverado captured: {slv["captured"]}   charger captured: {chg["captured"]}')
print(f'silverado source:   {slv["source"]}')
print()

# ---- claim 1: 30 cards, larger totals ---------------------------------------
print('=== claim 1: the listing shows 30 of how many ===')
print(f'silverado cards on page 1: {len(S)}')
print(f'silverado listing text:    {slv["listing_text"]!r}')
print(f'charger cards captured:    {len(C)}')
print(f'charger listing text:      {slv["sister_site"]["listing_text"]!r}')
print()

# ---- claim 2 and 3: the ceiling ---------------------------------------------
print('=== claims 2-4: the 500+ ceiling on Silverado intakes ===')
over = [p for p in S.values() if int(p['reviews']) > 500]
vals = sorted({int(p['reviews']) for p in over})
heads = {p['reviews_heading'] for p in over}
print(f'products above 500 true reviews: {len(over)}')
print(f'they hold {len(vals)} distinct true values: {vals}')
print(f'the distinct displayed strings among them: {sorted(heads)}')
print(f'span: {vals[0]} to {vals[-1]} = {vals[-1] / vals[0]:.2f}x, all printed 500+')
print(f'the worst single overstatement: {vals[-1]} shown as 500 = {vals[-1] / 500:.2f}x')
print()
by_val = collections.defaultdict(list)
for p in over:
    by_val[int(p['reviews'])].append(p)
for v in sorted(by_val, reverse=True):
    g = by_val[v]
    brands = collections.Counter(p['brand'] for p in g)
    print(f'  {v:>5} -> 500+  x{len(g):<2} {dict(brands)}')
print()

# ---- claim 5: widget coverage and distinct texts ----------------------------
print('=== claims 5-7: the review widgets ===')
W = {k: p for k, p in S.items() if p['widget']}
print(f'pages re-read: {len(W)} of {len(S)}')
texts = collections.Counter(p['widget_raw'] for p in W.values())
print(f'distinct widget texts across those {len(W)} pages: {len(texts)}')
print()
for t, n in texts.most_common():
    print(f'  {n} page(s) | {t[:118]}')

# claim 6: identical within a pool, including the count string
print()
print('widget text, grouped by true review count:')
pool = collections.defaultdict(set)
for p in W.values():
    pool[int(p['reviews'])].add(p['widget_raw'])
for v in sorted(pool, reverse=True):
    n = sum(1 for p in W.values() if int(p['reviews']) == v)
    print(f'  {v:>5}: {n} page(s) -> {len(pool[v])} distinct text(s)')

# claim 7: the three S&B counts that collapse into one widget
print()
print('the S&B three-way split:')
for v in (2817, 2819, 2820):
    g = [p for p in W.values() if int(p['reviews']) == v]
    for p in g:
        print(f'  jsonld={p["reviews"]:>5} heading={p["reviews_heading"]:>5} '
              f'widget={p["widget"]["count_shown"]:>5} '
              f'bfb={p["widget"]["subscores"]["Bang For Your Buck"]} '
              f'{p["fit"]}')
sb = [p['widget_raw'] for p in W.values() if int(p['reviews']) in (2817, 2819, 2820)]
print(f'  distinct widget texts across all {len(sb)} of them: {len(set(sb))}')

# ---- claim 8: histogram sums ------------------------------------------------
print()
print('=== claim 8: star bars that do not sum to 100 ===')
sums = collections.Counter(p['widget']['dist_sum'] for p in W.values())
print(f'sum distribution across {len(W)} pages: {dict(sorted(sums.items()))}')
for s in sorted(sums):
    idx = sorted(p['order'] for p in W.values() if p['widget']['dist_sum'] == s)
    truec = sorted({int(p['reviews']) for p in W.values() if p['widget']['dist_sum'] == s})
    print(f'  sums to {s}: {sums[s]} pages, true counts {truec}, orders {idx}')

# ---- claim 9: the histogram disagrees with the stated average ---------------
print()
print('=== claim 9: rating recomputed from each page\'s own bars ===')
bad = []
for p in sorted(W.values(), key=lambda x: -int(x['reviews'])):
    d = p['widget']['dist']
    tot = sum(d.values())
    calc = sum(int(k) * v for k, v in d.items()) / tot
    shown = float(p['widget']['rating_shown'])
    if round(calc, 1) != shown:
        bad.append((p, calc, shown))
print(f'pages where the bars do not round to the displayed rating: {len(bad)}')
for p, calc, shown in bad:
    d = p['widget']['dist']
    print(f'  true={p["reviews"]:>5} shown={shown} bars={d["5"]}/{d["4"]}/{d["3"]}/{d["2"]}/{d["1"]}'
          f' -> {calc:.3f} rounds to {round(calc, 1)}  ({p["brand"]})')

# ---- claim 10: photo counts are not a proxy ---------------------------------
print()
print('=== claim 10: photo counts as a proxy for review counts ===')
have = [p for p in S.values() if p['photos'] is not None]
xs = [int(p['reviews']) for p in have]
ys = [int(p['photos']) for p in have]
mx, my = statistics.mean(xs), statistics.mean(ys)
num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
den = (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** 0.5
print(f'pages with a photo count: {len(have)} of {len(S)}')
print(f'pearson r(reviews, photos): {num / den:.2f}')
big = [p for p in have if int(p['reviews']) > 500]
small = [p for p in have if int(p['reviews']) <= 500]
print(f'above 500 reviews: photo counts {min(int(p["photos"]) for p in big)}'
      f' to {max(int(p["photos"]) for p in big)}')
print(f'at or below 500:   photo counts {min(int(p["photos"]) for p in small)}'
      f' to {max(int(p["photos"]) for p in small)}')

# ---- claim 11: the Charger comparison ---------------------------------------
print()
print('=== claim 11: the same ceiling on the Charger category ===')
cover = [p for p in C.values() if int(p['reviews']) > 500]
cvals = sorted({int(p['reviews']) for p in cover}, reverse=True)
print(f'Charger products above 500: {len(cover)}')
print(f'their distinct true values:  {cvals}')
print(f'their displayed strings:     {sorted({p["reviewsHeading"] for p in cover})}')
print()
print('side by side:')
print(f'  silverado  {len(over):>2} cards over 500 -> {len(vals)} values '
      f'({vals[0]}-{vals[-1]})')
print(f'  charger    {len(cover):>2} cards over 500 -> {len(cvals)} values '
      f'({cvals[-1]}-{cvals[0]})')

# ---- pooling, both categories ----------------------------------------------
print()
print('=== pooling in both categories ===')
for label, prods, rk, hk in (('silverado', S, 'reviews', 'reviews_heading'),
                             ('charger', C, 'reviews', 'reviewsHeading')):
    pools = collections.defaultdict(list)
    for p in prods.values():
        pools[(int(p[rk]), p.get('rating'))].append(p)
    shared = {k: v for k, v in pools.items() if len(v) > 1}
    print(f'  {label:<10} {len(prods)} products -> {len(pools)} distinct '
          f'(count, rating); {len(shared)} shared, covering '
          f'{sum(len(v) for v in shared.values())} products')

# ---- claim 12: the reload test ----------------------------------------------
print()
print('=== claim 12: is the split stored data or render noise ===')
st = slv.get('stability') or {}
print(f'reloads: {st.get("reloads")}')
print(f'cards compared across every reload: {st.get("cards_compared")}')
print(f'every card identical: {st.get("all_cards_identical")}')
print(f'S&B kits checked: {st.get("sb_kits_checked")}')
for k, v in sorted((st.get('sb_values_per_kit') or {}).items()):
    print(f'  {v}  {k[:64]}')

# ---- spec fields ------------------------------------------------------------
print()
print('=== spec fields on the Silverado category ===')
specs = collections.defaultdict(collections.Counter)
blank_brand = []
for rec in S.values():
    if not rec.get('spec'):
        continue
    fields = {f: v for f, v in rec['spec']}
    for f, v in fields.items():
        specs[f][v] += 1
    if 'Brand' not in fields:
        blank_brand.append(rec)
for f in sorted(specs):
    print(f'  {f}: {len(specs[f])} value(s) -> {dict(specs[f])}')

# a spec table that disagrees with its own JSON-LD brand is a capture error, not a finding
disagree = []
for rec in S.values():
    fields = {f: v for f, v in (rec.get('spec') or [])}
    if rec['brand'] and fields.get('Brand') != rec['brand']:
        disagree.append((rec['order'], rec['brand'], fields.get('Brand')))
print()
print(f'spec Brand disagreeing with JSON-LD brand: {len(disagree)}')
for d in disagree:
    print(f'  order {d[0]}: json-ld={d[1]!r} spec={d[2]!r}')

informative = [f for f in specs if len(specs[f]) > 1]
constant = [f for f in specs if len(specs[f]) == 1]
print()
print(f'fields that vary:      {len(informative)} -> {sorted(informative)}')
print(f'fields that are constant: {len(constant)} -> {sorted(constant)}')

print()
print(f'products whose spec table omits the Brand row: {len(blank_brand)}')
for rec in blank_brand:
    print(f'  order {rec["order"]}: {rec["name"][:52]}')
    print(f'    url: {rec["url"]}')
    print(f'    JSON-LD brand: {rec["brand"]!r}')
    print(f'    the Brand row is absent, not blank')
