"""Re-derive every figure in article 108 from the loudness capture.

Prints each number the article quotes, computed from the JSON rather than stored
beside it. Run:

    python3 content/data/count-silverado-exhaust-loudness-2026-12-06.py

If a printed figure stops matching the article, the article is wrong - this script
is the source, not a summary of it.

The capture holds the filter rail, the six-product Power Packs subcategory, and
every page of all three loudness filters - 4 pages of Mild, 7 of Aggressive and 19
of Moderate - each recorded through a settle gate that refuses to store a page until
every card on it carries a resolved link. That gate matters: an earlier walk of the
same filters recorded 90 cards as chip-less purely because their links had not been
applied when it read them, which would have made a capture race look like a page
defect. Nothing here is taken from that discarded walk.
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'silverado-exhaust-loudness-2026-12-06.json'),
                   encoding='utf-8'))

PASSES = (('Mild', 'mild_pages'), ('Aggressive', 'aggressive_pages'),
          ('Moderate', 'moderate_pages'))

print(f'captured                     : {D["captured"]}')
print(f'category                     : {D["category"]}')
print(f'listing counter              : Showing 1-30 of {D["listing_total"]}')
print()


def cards(key):
    return [c for p in D[key] for c in p['cards']]


def distinct(key):
    return {c['url'] for c in D[key] for c in [c] if c['url']}


# ---- the rail's own arithmetic ---------------------------------------------
R = D['rail']
print('filter rail - each group, the counts its options advertise:')
SUMS = {}
for g in R['groups']:
    vis = [o for o in g['options'] if not o['hidden']]
    s = 0
    for o in vis:
        c = o['count'].replace(',', '').strip()
        if c.isdigit():
            s += int(c)
    SUMS[g['title']] = s
    print(f'  {g["title"]:<26} {len(vis):>2} option(s)  sum {s:>5}')
print()

LOUD = SUMS['Exhaust Loudness']
EXHAUST_FACETS = ['Exhaust System Type', 'Exhaust Tip Finish', 'Exhaust Tubing Diameter',
                  'Exhaust Tip Outlet Style', 'Exhaust Exit Location']
print(f'Exhaust Loudness sums to {LOUD}, which equals the listing total of {D["listing_total"]}.')
for t in EXHAUST_FACETS:
    print(f'  {t:<26} sums to {SUMS[t]}')
assert all(SUMS[t] == 832 for t in EXHAUST_FACETS), 'the five facets must agree on 832'
assert SUMS['Category'] == 838 and SUMS['Exhaust Loudness'] == 838
assert SUMS['Price'] == 841
print()

# ---- the subcategory split -------------------------------------------------
PP = D['power_packs']['cards']
print(f'Power Packs subcategory      : {D["power_packs"]["showing"]}')
CHIPS_PP = collections.Counter(c['chip'] for c in PP)
assert CHIPS_PP == {None: 6}, f'every power pack must be chipless, got {CHIPS_PP}'
print(f'  products returned          : {len(PP)}')
print(f'  products carrying a chip   : {sum(v for k, v in CHIPS_PP.items() if k)}')
print()

# ---- what each filter actually returns --------------------------------------
print('each loudness filter, walked to its last page:')
DISTINCT = {}
for name, key in PASSES:
    cs = cards(key)
    urls = {c['url'] for c in cs if c['url']}
    DISTINCT[name] = urls
    chips = collections.Counter(c['chip'] for c in cs)
    print(f'  {name:<11} cards {len(cs):>4}   distinct {len(urls):>4}   chips {dict(chips)}')
SUM_CARDS = sum(len(cards(k)) for _, k in PASSES)
assert SUM_CARDS == D['listing_total'], f'restricted totals must sum to 838, got {SUM_CARDS}'
print(f'  the three announced totals sum to {SUM_CARDS}, the listing total exactly')
print()

# ---- the same products under two labels ------------------------------------
print('products the Mild filter and the Aggressive filter both return:')
OVERLAP = DISTINCT['Mild'] & DISTINCT['Aggressive']
assert len(OVERLAP) == 6
for c in cards('mild_pages'):
    if c['url'] in OVERLAP:
        print(f'  chip on the card: {c["chip"]:<11} {c["text"][:88]}')
assert all(c['chip'] == 'Aggressive' for c in cards('mild_pages') if c['url'] in OVERLAP)
print()
assert not (DISTINCT['Mild'] & DISTINCT['Moderate']), 'Mild and Moderate must not overlap'
assert not (DISTINCT['Aggressive'] & DISTINCT['Moderate']), 'Aggressive and Moderate must not'
print('Mild x Moderate       : 0 products in common')
print('Aggressive x Moderate : 0 products in common')
print()

# ---- the union, which is what the filters can actually reach ---------------
UNION = DISTINCT['Mild'] | DISTINCT['Aggressive'] | DISTINCT['Moderate']
PP_URLS = {c['url'] for c in PP if c['url']}
assert not (PP_URLS & UNION), 'no power pack should appear under any loudness filter'
print(f'distinct exhaust products reachable through all three filters: {len(UNION)}')
print(f'Power Packs, reachable through none of them                  : {len(PP_URLS)}')
print(f'union including the power packs                              : {len(UNION | PP_URLS)}')
print(f'category counter                                             : {D["listing_total"]}')
print(f'exhaust products no loudness filter will return              : {832 - len(UNION)}')
print()

# ---- duplicate pages -------------------------------------------------------
print('the same product served twice inside one filtered listing:')
for name, key in PASSES:
    cnt = collections.Counter(c['url'] for p in D[key] for c in p['cards'] if c['url'])
    dups = {u: n for u, n in cnt.items() if n > 1}
    print(f'  {name:<11} {len(dups)} duplicated URL(s); '
          f'{len(cards(key))} cards over {len(set(cnt))} distinct products')
    for u, n in dups.items():
        where = [p['showing'].split(' of ')[0] for p in D[key]
                 for c in p['cards'] if c['url'] == u]
        print(f'      {n}x  {u.rsplit("/", 1)[-1][:70]}')
        print(f'          pages: {where}')
print()

# ---- the era the filters are supposed to serve -----------------------------
# The main capture sliced each card's text to 160 characters, which clipped the
# fitment parenthetical off 22 cards. fitment_by_url holds those cards' fitments read
# in full by a second pass, so the window is never guessed from a truncated string.
FIT = re.compile(r'\(([^()]*(?:Silverado|Sierra|Universal)[^()]*)\)')
FITMAP = D['fitment_by_url']
assert not D['fitment_fails'], f'fitment recovery did not finish: {D["fitment_fails"]}'


def fitment(card):
    if card['url'] in FITMAP:
        return FITMAP[card['url']]
    for m in FIT.findall(card['text'] or ''):
        if re.search(r'Silverado|Sierra|Universal|Adaptation', m):
            return m
    return None


def window(card):
    """The year window a card's fitment parenthetical opens with, as (lo, hi)."""
    f = fitment(card)
    if not f:
        return None
    # the recovered fitments still carry their own brackets; the sliced ones do not
    m = re.match(r'[(\s]*(\d{2})-(\d{2})\b', f)
    if not m:
        return None
    lo, hi = int(m.group(1)), int(m.group(2))
    lo += 2000 if lo < 50 else 1900
    hi += 2000 if hi < 50 else 1900
    return (lo, hi)


def bucket(card):
    w = window(card)
    if not w:
        return 'no year window'
    if w[0] >= 2007 and w[1] <= 2013:
        return 'wholly inside 2007-2013'
    if w[0] < 2007 and w[1] < 2007:
        return 'ends before 2007'
    if w[0] > 2013:
        return 'starts after 2013'
    return 'straddles the window'


print('the category is labelled 2007-2013. What each filter returns by fitment year:')
ERAS = {}
for name, key in PASSES:
    b = collections.Counter(bucket(c) for c in cards(key))
    ERAS[name] = b
    print(f'  {name} ({len(cards(key))} cards):')
    for k in ('wholly inside 2007-2013', 'straddles the window',
              'starts after 2013', 'ends before 2007', 'no year window'):
        if b.get(k):
            print(f'      {k:<24} {b[k]:>4}')
print()

MILD = cards('mild_pages')
INSIDE = [c for c in MILD if bucket(c) == 'wholly inside 2007-2013']
print(f'a 2008 Silverado owner who clicks Mild gets {len(MILD)} products, '
      f'of which {len(INSIDE)} name a window wholly inside 2007-2013')
COVERS_08 = [c for c in MILD if (w := window(c)) and w[0] <= 2008 <= w[1]]
print(f'  cards whose window contains 2008 at all: {len(COVERS_08)}')
assert ERAS['Mild']['wholly inside 2007-2013'] == len(INSIDE)
print()

# ---- the loudness labels across the whole category -------------------------
print('what every product in the union is labelled, counting each product once:')
LABELS = collections.Counter()
for u in UNION:
    labels = {c['chip'] for p in D['mild_pages'] + D['aggressive_pages'] + D['moderate_pages']
              for c in p['cards'] if c['url'] == u}
    LABELS[frozenset(labels)] += 1
for k, v in LABELS.most_common():
    print(f'  {sorted(x or "none" for x in k)}  {v}')
print()

print('rail advertises           : Moderate 553, Aggressive 186, Mild 99 = 838')
print(f'filters can actually reach: {len(UNION)} exhaust products + {len(PP_URLS)} power packs')
print(f'and {SUMS["Price"]} is what the Price buckets add up to against a counter of 838')
