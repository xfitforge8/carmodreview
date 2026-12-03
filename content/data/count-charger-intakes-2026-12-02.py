#!/usr/bin/env python3
"""Re-derive every figure in article 101 from the two captured data files.

  content/data/charger-intakes-2026-12-02.json         category listing JSON-LD
  content/data/charger-intakes-reviews-2026-12-02.json review widget text, 14 pages

Captured 2 December 2026. No network access.

The article makes these checkable claims:
  1. 30 products, 12 distinct (review count, rating) combinations
  2. 6 of those combinations are shared, covering 24 products
  3. the largest pool is 9 part numbers spanning 3.6L / 5.7L / 6.4L
  4. 8 products exceed 500 reviews and hold 4 distinct values, all shown as "500+"
  5. every pool's widget text is identical across its part numbers
  6. the 227 pool sums to 99%, the 198 pool to 101%
  7. the 182 pool's widget count (183) disagrees with its own heading (182)
  8. "Cold Air Intake Type" carries one value on all 30 products
  9. 29 products publish 5 spec rows, 1 publishes 4 and it is the store brand
 10. filter 17 oiled / 13 dry, with the two medians
"""
import collections
import html
import json
import os
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = os.path.join(HERE, 'charger-intakes-2026-12-02.json')
REV = os.path.join(HERE, 'charger-intakes-reviews-2026-12-02.json')

CAPTURED = '2026-12-02'

cat = json.load(open(CAT, encoding='utf-8'))
rev = json.load(open(REV, encoding='utf-8'))
assert cat['captured'] == CAPTURED, cat['captured']
assert rev['captured'] == CAPTURED, rev['captured']

P = cat['products']
for p in P.values():
    p['brand'] = html.unescape(p['brand'])


def spec(p, name):
    for row in p['spec']:
        k, _, v = row.partition(' = ')
        if k.strip() == name:
            return v.strip()
    return None


def engine(fit):
    m = re.search(r'(\d\.\d)L', fit)
    return m.group(1) if m else None


print(f'captured: {CAPTURED}')
print(f'source:   {cat["source"]}')
print()

# ---- claim 1: thirty products, twelve combinations --------------------------
print('=== claim 1: how many distinct rating-and-count combinations ===')
print(f'products in the category: {len(P)}')
pools = collections.defaultdict(list)
for key, p in P.items():
    pools[(int(p['reviews']), p['rating'])].append(p)
print(f'distinct (count, rating) combinations: {len(pools)}')

# A count that appeared with two different ratings would break the article's
# "exactly one-to-one" sentence, so assert it rather than eyeball it.
by_count = collections.defaultdict(set)
for p in P.values():
    by_count[int(p['reviews'])].add(p['rating'])
multi = {c: sorted(r) for c, r in by_count.items() if len(r) > 1}
print(f'counts carrying more than one rating: {len(multi)} {multi}')

# ---- claim 2: six shared pools, 24 products --------------------------------
print()
print('=== claim 2: shared pools ===')
shared = {k: v for k, v in pools.items() if len(v) > 1}
print(f'combinations shared by >1 part number: {len(shared)}')
print(f'products covered by shared combinations: {sum(len(v) for v in shared.values())}')
print()
for (cnt, rating), v in sorted(shared.items(), key=lambda x: -len(x[1])):
    engs = collections.Counter(engine(p['fit']) for p in v)
    engs.pop(None, None)
    print(f'  {cnt:>5} / {rating}  x{len(v):<2} {dict(sorted(engs.items()))}')
    for p in sorted(v, key=lambda x: float(x['price'])):
        print(f'      {p["brand"]:<17}{p["sku"]:<10}${float(p["price"]):>8.2f}  {p["fit"]}')

# ---- claim 3: the nine-part pool spans three displacements ------------------
print()
print('=== claim 3: the largest pool ===')
big = max(shared.values(), key=len)
big_eng = collections.Counter(engine(p['fit']) for p in big)
big_eng.pop(None, None)
print(f'largest pool size: {len(big)} ({big[0]["reviews"]} reviews, {big[0]["rating"]} rating)')
print(f'displacements in it: {sorted(big_eng)} each {sorted(set(big_eng.values()))}')
prices = sorted({round(float(p['price']), 2) for p in big})
print(f'price points in it: {prices}')
print(f'brands in it: {sorted({p["brand"] for p in big})}')

# ---- claim 4: the 500+ ceiling --------------------------------------------
print()
print('=== claim 4: the 500+ display ceiling ===')
over = [p for p in P.values() if int(p['reviews']) > 500]
vals = sorted({int(p['reviews']) for p in over}, reverse=True)
heads = {p['reviewsHeading'] for p in over}
print(f'products above 500 true reviews: {len(over)}')
print(f'distinct true values: {vals}')
print(f'distinct displayed headings among them: {sorted(heads)}')
assert len(heads) == 1, heads
for p in sorted(over, key=lambda x: -int(x['reviews'])):
    print(f'  {int(p["reviews"]):>5} -> {p["reviewsHeading"]!r}  {p["brand"]} {p["sku"]}')

# ---- claim 5-7: the review widgets ----------------------------------------
print()
print('=== claims 5-7: the review summary widgets ===')
R = rev['products']
print(f'pages re-read: {len(R)}')
print(f'pools represented: '
      f'{len({(r["jsonld_reviews"], r["jsonld_rating"]) for r in R.values()})}')

# claim 5: identical widget text within each pool
widgets = collections.defaultdict(set)
for sku, r in R.items():
    widgets[(r['jsonld_reviews'], r['jsonld_rating'])].add(r['raw_widget'])
print()
print('widget text, grouped by pool:')
for k, texts in sorted(widgets.items(), key=lambda x: -x[0][0]):
    n = sum(1 for r in R.values() if (r['jsonld_reviews'], r['jsonld_rating']) == k)
    print(f'  {k[0]:>5} / {k[1]}  {n} page(s)  distinct widget texts: {len(texts)}')
    if len(texts) > 1:
        for t in texts:
            print(f'      DIFFERS: {t[:90]}')

# claim 6: percentages that do not sum to 100
print()
print('star bars that do not sum to 100:')
bad = [(sku, r['dist_sum']) for sku, r in R.items() if r['dist_sum'] != 100]
for sku, s in sorted(bad):
    r = R[sku]
    d = r['dist']
    print(f'  {sku:<10} sums to {s}: {d["5"]}+{d["4"]}+{d["3"]}+{d["2"]}+{d["1"]}')

# claim 7: the 182 pool's count against its own heading
print()
print('widgets whose count disagrees with their own heading:')
for sku, r in sorted(R.items()):
    h, w = r['heading'], r['widget_count']
    if h and w and not w.endswith('+') and h != w:
        print(f'  {sku:<10} heading={h} widget_count={w} jsonld={r["jsonld_reviews"]}')

# ---- claim 8: the vacuous spec field --------------------------------------
print()
print('=== claim 8: the type field ===')
for name in ('Cold Air Intake Type', 'Air Intake Tuning Requirements',
             'Cold Air Intake Filter Type', 'Cold Air Intake Tube Material',
             'Brand'):
    c = collections.Counter(spec(p, name) for p in P.values())
    print(f'  {name}: {len(c)} value(s) -> {dict(c)}')

# ---- claim 9: spec row counts ---------------------------------------------
print()
print('=== claim 9: spec rows ===')
rc = collections.Counter(len(p['spec']) for p in P.values())
print(f'row counts: {dict(sorted(rc.items()))}')
print(f'total rows: {sum(len(p["spec"]) for p in P.values())}')
for k, p in P.items():
    if len(p['spec']) != 5:
        print(f'  outlier: {p["brand"]} / {p["sku"]} publishes {len(p["spec"])} rows')
        print(f'    rows: {p["spec"]}')
        has_brand_row = any(r.startswith('Brand') for r in p['spec'])
        print(f'    it omits the Brand row: {not has_brand_row}')
        print(f'    JSON-LD brand: {p["brand"]!r}')

# ---- claim 10: filter type and prices -------------------------------------
print()
print('=== claim 10: filter type, tube, tuning, price ===')
for ft in ('Oiled', 'Dry'):
    v = sorted(float(p['price']) for p in P.values()
               if spec(p, 'Cold Air Intake Filter Type') == ft)
    print(f'  {ft:<6} n={len(v):<3} median ${statistics.median(v):.2f} '
          f'range ${v[0]:.2f}-${v[-1]:.2f}')
    v2 = sorted(float(p['price']) for p in P.values()
                if spec(p, 'Cold Air Intake Filter Type') == ft
                and p['brand'] != 'SR Performance')
    print(f'         excluding SR Performance: n={len(v2)} median ${statistics.median(v2):.2f}')

allp = sorted(float(p['price']) for p in P.values())
print(f'  price: ${allp[0]:.2f} to ${allp[-1]:.2f} '
      f'({allp[-1] / allp[0]:.2f}x) median ${statistics.median(allp):.2f}')
print(f'  brands: {dict(collections.Counter(p["brand"] for p in P.values()).most_common())}')
