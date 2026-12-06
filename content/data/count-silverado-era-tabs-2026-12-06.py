#!/usr/bin/env python3
"""Re-derive every figure in article 104 from the captured data.

Capture: content/data/silverado-era-tabs-2026-12-06.json
  americantrucks.com, 17 Silverado 1500 categories, each read at its 2019-2026 URL and
  at all three sibling era URLs, live on 2026-12-06.

No network access. Every number in the article falls out of this file.

Claims it checks:
  1. 17 categories were read, 12 top-level and 5 sub, each listing 4 era tabs
  2. 51 sibling comparisons, and every one returns the same product set
  3. every one also returns the same "Showing 1-N of X" counter, total included
  4. 46 of 51 keep the same order; 5 permute it without changing the set
  5. no sibling anywhere reports a smaller total than its own category
  6. the era URLs are not derivable from the category URL
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'silverado-era-tabs-2026-12-06.json')

d = json.load(open(SRC, encoding='utf-8'))
C = d['categories']


def sibs(r):
    return [s for s in r['siblings'] if 'error' not in s]


# ---- 1. the population ------------------------------------------------------
print(f"categories captured: {len(C)}")
print(f"  top-level: {len([r for r in C if r['level'] == 'top'])}")
print(f"  subcategory: {len([r for r in C if r['level'] == 'sub'])}")
print(f"categories listing 4 era tabs: {len([r for r in C if len(r['era_tabs']) == 4])}")
print()

# ---- 2. the sibling comparisons ---------------------------------------------
all_sibs = [s for r in C for s in sibs(r)]
print(f"sibling URL comparisons: {len(all_sibs)}")
print(f"  same product set : {len([s for s in all_sibs if s['same_set']])}")
print(f"  same counter     : {len([s for s in all_sibs if s['same_counter']])}")
print(f"  same order       : {len([s for s in all_sibs if s['same_order']])}")
print(f"  order differs    : {len([s for s in all_sibs if not s['same_order']])}")
print()

# ---- 3. overlap, in absolute products ---------------------------------------
ov = collections.Counter(s['overlap_with_main'] for s in all_sibs)
print('products shared with the parent page, per sibling URL:')
for k in sorted(ov):
    print(f'  {k} of {k}: {ov[k]} URL(s)')
print()

# ---- 4. which categories permute --------------------------------------------
print('categories where a sibling reorders the same set:')
for r in C:
    bad = [s for s in sibs(r) if not s['same_order']]
    if bad:
        for s in bad:
            print(f'  {r["category"]}: {s["url"].rsplit("/", 1)[-1]}')
print()

# ---- 5. no sibling shrinks the total ----------------------------------------
def total(showing):
    """'Showing 1-30 of 516 Cold Air Intakes' -> 516. None if unparseable."""
    if not showing:
        return None
    try:
        part = showing.split(' of ', 1)[1]
        return int(part.split()[0].replace(',', '').replace('+', ''))
    except (IndexError, ValueError):
        return None


smaller = []
for r in C:
    mt = total(r['showing'])
    for s in sibs(r):
        st = total(s.get('showing'))
        if st is not None and mt is not None and st < mt:
            smaller.append((r['category'], s['url'], mt, st))
print(f"siblings reporting a smaller total than their category: {len(smaller)}")
for x in smaller:
    print('  ', x)

totals = collections.Counter()
for r in C:
    totals[r['showing']] += 1
print()
print('distinct "Showing" strings across the 17 parent pages:')
for k, v in sorted(totals.items(), key=lambda kv: -kv[1]):
    print(f'  {v:>2}x  {k}')
print()

# ---- 6. the era URLs do not follow from the category URL --------------------
def slug(url):
    return url.rsplit('/', 1)[-1]


disjoint = []
n_tabs = 0
for r in C:
    cat = slug(r['url'])
    stem = cat.replace('-2019.html', '')
    for s in r['era_tabs']:
        # the selected tab is not a sibling; its URL is the page's own URL
        if 'Selected' in s['label']:
            continue
        n_tabs += 1
        if not slug(s['url']).startswith(stem):
            disjoint.append((r['category'], cat, slug(s['url'])))
print(f"sibling era tab URLs: {n_tabs}")
print(f"  whose URL does not share the category's slug stem: {len(disjoint)}")
for x in disjoint:
    print(f'  {x[0]:<14} {x[1]:<46} -> {x[2]}')
print()

# ---- 7. page sizes ----------------------------------------------------------
sizes = collections.Counter(r['products_on_page'] for r in C)
print('products rendered on the 2019-2026 page:')
for k in sorted(sizes):
    print(f'  {k} products: {sizes[k]} categor(y/ies)')
print()
for r in C:
    if r['products_on_page'] != 30:
        print(f'  {r["category"]}: {r["showing"]!r} -> {r["products_on_page"]} products in JSON-LD')
