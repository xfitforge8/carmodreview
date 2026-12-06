"""Recompute every figure in article 111 from the rail capture.

The article's spine is a subtraction repeated nine times: each facet group's option
counts added up and compared with the 832 exhaust products that exist. Five agree; four
do not, each for a different reason. Nothing here trusts the prose - every sum is
rebuilt from captured option counts, and each of the four deviations is reconciled
against the pages walked for it.

Run: python3 content/data/count-silverado-exhaust-rail-2026-12-06.py
"""
import json
import re
import sys

RAIL = 'content/data/silverado-exhaust-rail-2026-12-06.json'
LOUD = 'content/data/silverado-exhaust-loudness-2026-12-06.json'

EXHAUST = 832          # the Exhaust Systems subcategory
LISTING = 838          # the whole category, exhaust + power packs
POWER_PACKS = 6

D = json.load(open(RAIL, encoding='utf-8'))
L = json.load(open(LOUD, encoding='utf-8'))


def num(s):
    if s is None:
        return None
    s = str(s).replace(',', '').strip()
    return int(s) if s.isdigit() else None


GROUPS = {}
for g in D['rail']['groups']:
    counts = [num(o['count']) for o in g['options']]
    counts = [c for c in counts if c is not None]
    GROUPS[g['title']] = {'n': len(g['options']), 'sum': sum(counts), 'counts': counts}

# ---- the rail's own shape --------------------------------------------------
assert D['rail']['facet_nodes'] == 101, D['rail']['facet_nodes']
assert len(D['rail']['groups']) == 10, len(D['rail']['groups'])
assert 'Show 22 More' in D['rail']['expanders'], D['rail']['expanders']
assert D['listing_showing'] == 'Showing 1-30 of 838 Exhaust Systems', D['listing_showing']

# ---- five groups sum to the subcategory, four do not -----------------------
QUIET = ['Exhaust System Type', 'Exhaust Tip Finish', 'Exhaust Tubing Diameter',
         'Exhaust Tip Outlet Style', 'Exhaust Exit Location']
for name in QUIET:
    assert GROUPS[name]['sum'] == EXHAUST, (name, GROUPS[name]['sum'])
assert len(QUIET) == 5

DEVIANT = {'Category': 838, 'Exhaust Material': 836, 'Exhaust Loudness': 838,
           'Brand': 1462, 'Price': 841}
for name, want in DEVIANT.items():
    assert GROUPS[name]['sum'] == want, (name, GROUPS[name]['sum'], want)
# and no *other* group sums to 832 undiscovered
EIGHT_THIRTY_TWO = [n for n, v in GROUPS.items() if v['sum'] == EXHAUST]
assert sorted(EIGHT_THIRTY_TWO) == sorted(QUIET), EIGHT_THIRTY_TWO

# ---- Category: 832 + 6, and the packs are outside the exhaust facet --------
CAT = GROUPS['Category']['counts']
assert CAT == [EXHAUST, POWER_PACKS], CAT
assert EXHAUST + POWER_PACKS == LISTING

PP = L['power_packs']
assert PP['showing'] == 'Showing 1-6 of 6 Exhaust Systems', PP['showing']
assert len(PP['cards']) == POWER_PACKS, len(PP['cards'])
assert PP['ready'] == 'complete'
PP_URLS = {c['url'] for c in PP['cards']}
assert len(PP_URLS) == POWER_PACKS

# ---- Loudness: 838 cards, 827 distinct, and no Power Packs -----------------
LOUD_OPTS = GROUPS['Exhaust Loudness']['counts']
assert sum(LOUD_OPTS) == 838, LOUD_OPTS
RAIL_COUNT = {g['title']: {o['name']: num(o['count']) for o in g['options']}
              for g in D['rail']['groups']}
assert RAIL_COUNT['Exhaust Loudness'] == {'Moderate': 553, 'Aggressive': 186, 'Mild': 99}, \
    RAIL_COUNT['Exhaust Loudness']

WALK = {}
all_urls = []
for key, name in (('moderate_pages', 'Moderate'), ('aggressive_pages', 'Aggressive'),
                  ('mild_pages', 'Mild')):
    cards = [c for p in L[key] for c in p['cards']]
    urls = [c['url'] for c in cards]
    assert len(cards) == RAIL_COUNT['Exhaust Loudness'][name], (name, len(cards))
    WALK[name] = {'cards': len(cards), 'distinct': len(set(urls))}
    all_urls += urls

LOUD_CARDS = sum(v['cards'] for v in WALK.values())
LOUD_DISTINCT = len(set(all_urls))
assert LOUD_CARDS == 838, LOUD_CARDS
assert LOUD_DISTINCT == 827, LOUD_DISTINCT
assert LOUD_CARDS - LOUD_DISTINCT == 11, LOUD_CARDS - LOUD_DISTINCT
assert WALK['Moderate'] == {'cards': 553, 'distinct': 549}, WALK['Moderate']
assert WALK['Aggressive'] == {'cards': 186, 'distinct': 185}, WALK['Aggressive']
assert WALK['Mild'] == {'cards': 99, 'distinct': 99}, WALK['Mild']
# the Power Packs are in the listing and in no loudness filter
assert not (PP_URLS & set(all_urls)), 'power packs must not appear in the loudness walk'
# the exhaust subcategory is five products wider than the loudness walk reaches
assert EXHAUST - LOUD_DISTINCT == 5, EXHAUST - LOUD_DISTINCT

# ---- Price: seven non-empty bands summing to 841 --------------------------
PRICE = [(o['name'], num(o['count'])) for o in
         [x for x in D['rail']['groups'] if x['title'] == 'Price'][0]['options']]
assert len(PRICE) == 8, PRICE
assert PRICE[0] == ('$100.00 & Under', 0), PRICE[0]
NONZERO = [(n, c) for n, c in PRICE if c > 0]
assert len(NONZERO) == 7, NONZERO
assert sum(c for _, c in NONZERO) == 841, sum(c for _, c in NONZERO)
assert 841 - LISTING == 3, 841 - LISTING

# each non-empty band walked to the count the rail promised it
for name, count in NONZERO:
    w = D['walks']['Price:' + name]
    got = sum(p['n'] for p in w['pages'])
    assert got == count, (name, got, count)
    assert w['total'] == count, (name, w['total'], count)

# ---- the 841 is five surplus slots, and it resolves exactly ---------------
PO = D['price_overlap']
assert PO['total_cards'] == 841, PO['total_cards']
assert PO['union'] == 836, PO['union']
assert PO['total_cards'] - PO['union'] == 5, PO['total_cards'] - PO['union']

SHARED = PO['pairs']
assert len(SHARED) == 1, SHARED
assert SHARED[0]['a'] == '$750.00 - $1,000.00', SHARED[0]['a']
assert SHARED[0]['b'] == '$1,000.00 - $1,500.00', SHARED[0]['b']
assert SHARED[0]['n'] == 3, SHARED[0]['n']
assert all('mach-force-xp' in u for u in SHARED[0]['urls']), SHARED[0]['urls']

DUPES = {k: v for k, v in PO['dupe_within'].items() if v}
assert set(DUPES) == {'$1,000.00 - $1,500.00', '$1,500.00 & Up'}, sorted(DUPES)
assert sum(len(v) for v in DUPES.values()) == 2, DUPES
assert SHARED[0]['n'] + sum(len(v) for v in DUPES.values()) == 5

# 836 distinct priced products against the listing's 838
assert LISTING - PO['union'] == 2, LISTING - PO['union']

# ---- the zero band is a fallback grid, not an empty result ---------------
ZB = D['zero_band']
assert ZB['option'] == '$100.00 & Under'
assert ZB['showing'] == '', ZB['showing']
assert ZB['cards'] == 8, ZB['cards']
assert ZB['grids'] == 1 and ZB['grid_cls'] == 'col_9 image_grid results', ZB['grid_cls']
assert ZB['ready'] == 'complete' and ZB['pending_links'] == 0
assert len(ZB['card_urls']) == 8, len(ZB['card_urls'])

# ---- the deviation table the article prints -------------------------------
for name, want in DEVIANT.items():
    d = GROUPS[name]['sum'] - EXHAUST
    assert d == want - EXHAUST, (name, d)

print('rail: 101 facet nodes, %d groups' % len(GROUPS))
for name in QUIET:
    print(f'  {name:26} {GROUPS[name]["sum"]:5}  (832, reconciles)')
for name, want in DEVIANT.items():
    print(f'  {name:26} {GROUPS[name]["sum"]:5}  ({want - EXHAUST:+d})')
print()
print(f'loudness: {LOUD_CARDS} cards, {LOUD_DISTINCT} distinct, '
      f'{LOUD_CARDS - LOUD_DISTINCT} duplicate cards')
print(f'  Moderate {WALK["Moderate"]}  Aggressive {WALK["Aggressive"]}  '
      f'Mild {WALK["Mild"]}')
print(f'  power packs in loudness walk: {len(PP_URLS & set(all_urls))}')
print(f'  exhaust subcategory {EXHAUST} - loudness {LOUD_DISTINCT} = '
      f'{EXHAUST - LOUD_DISTINCT} products no loudness filter returns')
print()
print(f'price: {len(NONZERO)} non-empty bands summing {sum(c for _, c in NONZERO)}, '
      f'{841 - LISTING} over the listing')
print(f'  {PO["total_cards"]} cards -> {PO["union"]} distinct products '
      f'({PO["total_cards"] - PO["union"]} surplus slots)')
print(f'  {SHARED[0]["n"]} shared across the '
      f'{SHARED[0]["a"]} / {SHARED[0]["b"]} boundary')
for name, v in DUPES.items():
    print(f'  {len(v)} page-boundary duplicate inside {name}')
print(f'  union {PO["union"]} vs listing {LISTING}: {LISTING - PO["union"]} in no band')
print()
print(f'zero band: {ZB["option"]} advertised 0, page serves {ZB["cards"]} cards '
      f'with showing={ZB["showing"]!r}')
print('count script OK')
