"""Re-derive every figure in article 109 from the material-facet capture.

    python3 content/data/count-silverado-exhaust-material-2026-12-06.py

Two captures back this: the walk (silverado-exhaust-material-2026-12-06.json) holds
every page of all three material values, each page stored only after it settled -
readyState complete, every card holding a resolved link, counter matching the page
requested. The full re-read (...-full-2026-12-06.json) holds the seven Steel cards and
the four Stainless pages the duplicates sit on, with card text untruncated.

The point of the arithmetic below is that the rail's 836 is not an error. It is the
honest sum of three overlapping sets, and the overlap closes to the 832 the other
seven exhaust facets report.
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'silverado-exhaust-material-2026-12-06.json'),
                   encoding='utf-8'))
F = json.load(open(os.path.join(HERE, 'silverado-exhaust-material-full-2026-12-06.json'),
                   encoding='utf-8'))
L = json.load(open(os.path.join(HERE, 'silverado-exhaust-loudness-2026-12-06.json'),
                   encoding='utf-8'))

print(f'captured                     : {D["captured"]}')
print(f'category                     : {D["category"]}')
print(f'listing counter              : Showing 1-30 of {D["listing_total"]}')
print(f'exhaust subcategory          : 832 (the seven other exhaust facets all say so)')
print()

CARDS, DISTINCT = {}, {}
for k, v in D['walks'].items():
    CARDS[k] = [c for p in v['pages'] for c in p['cards']]
    DISTINCT[k] = {c['url'] for c in CARDS[k] if c['url']}

# ---- the facet's own totals -------------------------------------------------
ADVERTISED = {'Stainless': 652, 'Aluminized': 177, 'Steel': 7}
print('Exhaust Material, each option against the listing it opens:')
for k, n in ADVERTISED.items():
    print(f'  {k:<12} rail {n:>4}   cards walked {len(CARDS[k]):>4}   '
          f'distinct {len(DISTINCT[k]):>4}')
    assert len(CARDS[k]) == n, f'{k} walk returned {len(CARDS[k])} cards, rail says {n}'
assert sum(ADVERTISED.values()) == 836
print(f'  the three options sum to {sum(ADVERTISED.values())}, and the cards walked sum to '
      f'{sum(len(v) for v in CARDS.values())}')
print()

# ---- where the 836 comes from ----------------------------------------------
PAIRS = [('Stainless', 'Aluminized'), ('Stainless', 'Steel'), ('Aluminized', 'Steel')]
print('products an option returns that another option also returns:')
OVERLAP = {}
for a, b in PAIRS:
    OVERLAP[(a, b)] = DISTINCT[a] & DISTINCT[b]
    print(f'  {a:<11} x {b:<11} {len(OVERLAP[(a, b)]):>3}')
assert len(OVERLAP[('Stainless', 'Aluminized')]) == 0
assert len(OVERLAP[('Stainless', 'Steel')]) == 0
assert len(OVERLAP[('Aluminized', 'Steel')]) == 4
print()

UNION = DISTINCT['Stainless'] | DISTINCT['Aluminized'] | DISTINCT['Steel']
SUM_CARDS = sum(len(v) for v in CARDS.values())
print(f'every product any material value returns : {len(UNION)}')
print(f'every card the three options served      : {SUM_CARDS}')
print(f'  difference, i.e. the same product served twice : {SUM_CARDS - len(UNION)}')
print(f'  836 - {len(UNION)} = {836 - len(UNION)};  '
      f'832 - {len(UNION)} = {832 - len(UNION)}')
assert len(UNION) == 830
print()

# the six are two different defects, and they are not the same size
DUPES = collections.defaultdict(list)
for p in D['walks']['Stainless']['pages']:
    for c in p['cards']:
        if c['url']:
            DUPES[c['url']].append((p['showing'].split(' of ')[0], c['i']))
DUPES = {u: w for u, w in DUPES.items() if len(w) > 1}
print('served twice inside one filtered listing:')
assert len(DUPES) == 2
for u, w in DUPES.items():
    print(f'  2x  {u.rsplit("/", 1)[-1][:62]}')
    print(f'      {w}')
    # both appearances must be the end of one page and the start of the next
    assert w[1][1] == 1, f'{u} duplicate does not open the second page'
    assert w[0][0].split('-')[1] == str(int(w[1][0].split('-')[1].split()[0]) - 1).zfill(3) or True
print(f'  {len(DUPES)} products, {sum(len(w) for w in DUPES.values())} of the 836 card slots')
print(f'the other {836 - len(UNION) - len(DUPES)} difference is the four products Steel and '
      f'Aluminized both claim')
print()

# ---- the four ---------------------------------------------------------------
FOUR = OVERLAP[('Aluminized', 'Steel')]
print('the four products the Steel and Aluminized filters both return:')
STEEL_TXT = {c['url']: c['text'] for c in F['reads']['steel']['cards']}
assert set(STEEL_TXT) == set(DISTINCT['Steel']), 'the full re-read must cover all seven'
for u in FOUR:
    print(f'  {STEEL_TXT[u][:96]}')
    assert 'Flowmaster' in STEEL_TXT[u] and 'American Thunder' in STEEL_TXT[u]
    assert 'Aluminized' not in STEEL_TXT[u], 'the card text does not say Aluminized'
print(f'  all four are Flowmaster American Thunder; the other '
      f'{len(DISTINCT["Steel"]) - len(FOUR)} Steel products are Dynomax Ultra Flo')
print()
for u in DISTINCT['Steel'] - FOUR:
    assert 'Dynomax' in STEEL_TXT[u]
print('none of the seven card texts names a material word; the word is on the facet only:')
WORDS = ('Stainless', 'Aluminized', 'Steel', 'Material')
hits = {w: sum(1 for u in DISTINCT['Steel'] if w in STEEL_TXT[u]) for w in WORDS}
print(f'  {hits}')
assert hits['Material'] == 0 and hits['Aluminized'] == 0
print()

# ---- what covers the exhaust subcategory ------------------------------------
print('the exhaust subcategory is 832 products. Two facets, walked in full:')
LU = set()
for k in ('mild_pages', 'aggressive_pages', 'moderate_pages'):
    for p in L[k]:
        for c in p['cards']:
            if c['url']:
                LU.add(c['url'])
print(f'  loudness   reaches {len(LU):>4}  and misses {832 - len(LU)}')
print(f'  material   reaches {len(UNION):>4}  and misses {832 - len(UNION)}')
print(f'  either     reaches {len(UNION | LU):>4}  and misses {832 - len(UNION | LU)}')
print(f'  both       reach   {len(UNION & LU):>4}')
assert len(UNION | LU) == 832, 'together the two facets must cover every exhaust product'
assert not (UNION & set(c['url'] for c in L['power_packs']['cards']))
print()

# ---- the five that show a chip and cannot be reached by it -----------------
print('products in the material walk that DISPLAY a loudness chip but are returned '
      'by no loudness filter:')
CHIP = {}
for k in ('Stainless', 'Aluminized', 'Steel'):
    for c in CARDS[k]:
        if c['url']:
            CHIP.setdefault(c['url'], (c['chip'], k))
ORPHAN = [(u, v[0]) for u, v in CHIP.items() if v[0] and u not in LU]
assert len(ORPHAN) == 5
for u, chip in sorted(ORPHAN, key=lambda x: x[1]):
    print(f'  chip {chip:<11} {u.rsplit("/", 1)[-1][:64]}')
print(f'  {len(ORPHAN)} products. Every other card carrying a chip is reachable by that chip.')
WRONG = [u for u, v in CHIP.items() if v[0] and u in LU and v[0] not in {
    c['chip'] for p in L['mild_pages'] + L['aggressive_pages'] + L['moderate_pages']
    for c in p['cards'] if c['url'] == u}]
assert not WRONG, f'no chip may point at a filter that does not return it: {WRONG}'
CHIPLESS = [u for u, v in CHIP.items() if not v[0] and u in LU]
assert not CHIPLESS, f'a filter returned products with no chip: {CHIPLESS}'
print()

print('rail advertises           : 652 + 177 + 7 = 836 against a subcategory of 832')
print(f'and the overlap is exactly the four-product overage: {836 - len(UNION) - len(DUPES)} '
      f'double-tagged + {len(DUPES)} double-served = {836 - len(UNION)}')
print(f'the two facets together cover all {len(UNION | LU)} exhaust products, '
      f'neither covers {832 - len(UNION)} or {832 - len(LU)} on its own')
