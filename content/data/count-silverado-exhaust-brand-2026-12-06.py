"""Re-derive every figure in article 110 from the Brand facet capture.

    python3 content/data/count-silverado-exhaust-brand-2026-12-06.py

The capture holds the rail's Brand group as the page renders it (60 option nodes),
the probe results for brands the rail lists and brands it does not, and the full card
text of the 827 distinct exhaust products from the loudness walk.

The article's claim is that the rail's brand list is complete, that its 731 is not the
838 it sits inside, and that the 107 difference is products the catalog genuinely does
not brand. Each of those is recomputed below rather than trusted from the prose.
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'silverado-exhaust-brand-facet-2026-12-06.json'),
                   encoding='utf-8'))

TOTAL = D['listing_total']
print(f'captured                     : {D["captured"]}')
print(f'category                     : {D["category"]}')
print(f'listing counter              : {D["rail_showing"]}')
print()

# ---- the panel --------------------------------------------------------------
OPTS = D['brand_group']['options']
NAMES = [o['name'] for o in OPTS]
print(f'Brand group option nodes     : {len(OPTS)}')
print(f'distinct brand names in them : {len(set(NAMES))}')
assert len(OPTS) == 60, f'the group renders 60 nodes, got {len(OPTS)}'
assert len(set(NAMES)) == 30, f'those nodes carry 30 distinct names, got {len(set(NAMES))}'
FIRST, SECOND = OPTS[:30], OPTS[30:]
assert [o['name'] for o in FIRST] == [o['name'] for o in SECOND], \
    'the second block repeats the first, name for name'
assert {o['name']: o['count'] for o in FIRST} == {o['name']: o['count'] for o in SECOND}, \
    'and repeats every count'
assert {o['name']: o['target'] for o in FIRST} == {o['name']: o['target'] for o in SECOND}, \
    'and every filter target'
print('  the 60 nodes are the same 30 brands rendered twice, count for count')
print()

VISIBLE = [o for o in FIRST if not o['hidden']]
print(f'brands visible without expanding : {len(VISIBLE)}')
assert len(VISIBLE) == 8
assert all(o['hidden'] for o in SECOND), 'the duplicate block is entirely hidden'
print(f'the "Show 22 More" trigger reveals: {len(set(NAMES)) - len(VISIBLE)}')
assert len(set(NAMES)) - len(VISIBLE) == 22
assert any('Show 22 More' in t for t in D['expander']['brand_block_text']), \
    'the group itself carries the Show 22 More trigger'
print()

# ---- what the counts add up to ----------------------------------------------
COUNTS = {o['name']: int(o['count']) for o in FIRST}
SUM = sum(COUNTS.values())
print(f'the 30 brands, one count each : {SUM}')
print(f'the listing counter           : {TOTAL}')
print(f'difference                    : {TOTAL - SUM}')
assert SUM == 731, f'the brands sum to 731, got {SUM}'
assert TOTAL - SUM == 107
print()
# the naive sum over all 60 nodes is exactly double, which is why it is not a sum
# anyone should take
DOUBLED = sum(int(o['count']) for o in OPTS)
assert DOUBLED == 2 * SUM == 1462, f'summing all 60 nodes gives {DOUBLED}'
print(f'summing all 60 nodes gives    : {DOUBLED}  (exactly 2 x {SUM} - not a count of anything)')
print()

ORDER = sorted(COUNTS.items(), key=lambda kv: -kv[1])
print('the brands in the order the rail count ranks them:')
for n, c in ORDER:
    print(f'  {n:<30} {c:>4}')
print()
TOP5 = sum(c for _, c in ORDER[:5])
TOP10 = sum(c for _, c in ORDER[:10])
print(f'top 5 brands carry {TOP5} of {SUM} products ({TOP5 / SUM * 100:.1f}%)')
print(f'top 10 carry       {TOP10} ({TOP10 / SUM * 100:.1f}%)')
assert TOP5 == 425 and TOP10 == 593
print()
ONE = [n for n, c in COUNTS.items() if c == 1]
TWO = [n for n, c in COUNTS.items() if c == 2]
print(f'brands with a single product : {len(ONE)}  {ONE}')
print(f'brands with two products     : {len(TWO)}  {TWO}')
assert ONE == ['Bigboz Exhaust', 'Xforce']
assert len(TWO) == 6
print()

# ---- XForce and Xforce ------------------------------------------------------
LOWER = [n for n in COUNTS if n.lower() == 'xforce']
print(f'brand names that differ only by case : {sorted(LOWER)}')
assert sorted(LOWER) == ['XForce', 'Xforce']
assert COUNTS['XForce'] == 5 and COUNTS['Xforce'] == 1
UP_SET = {c['url'] for c in D['xforce']['upper']['cards']}
LO_SET = {c['url'] for c in D['xforce']['lower']['cards']}
print(f'Brand=XForce returns {D["xforce"]["upper"]["showing"]!r}')
print(f'Brand=Xforce returns {D["xforce"]["lower"]["showing"]!r}')
assert D['xforce']['same_set'] and UP_SET == LO_SET and len(UP_SET) == 6
print('  both URLs return the same six products')
assert COUNTS['XForce'] + COUNTS['Xforce'] == 6
print('  and the 5 + 1 split adds up to exactly those six')
print()

# ---- the brand on the card --------------------------------------------------
TITLES = D['loudness_titles']
print(f'distinct exhaust products with a card : {len(TITLES)}')
assert len(TITLES) == 827


def title_card(t):
    """The product's own name, with the card's own badges and counters stripped off."""
    t = re.sub(r'^Save (Sale )?(New )?(\(\d+\) |\(\d+\+\) )?'
               r'(Customer Photos \(\d+\) |Customer Photos \(\d+\+\) )?'
               r'(Open Box Only )?(Clearance )?', '', t)
    i = t.find('(')
    return (t[:i] if i > 0 else t).strip()


NAMED, UNNAMED = [], []
for u, t in TITLES.items():
    ti = title_card(t)
    if any(b in ti for b in COUNTS):
        NAMED.append(u)
    else:
        UNNAMED.append(ti)
print(f'card titles naming one of the 30 brands : {len(NAMED)}')
print(f'card titles naming none of them         : {len(UNNAMED)}')
assert len(NAMED) == 721
assert len(UNNAMED) == 106
print()
print(f'{len(UNNAMED)} unbranded products across {len(set(UNNAMED))} distinct names:')
for t in sorted(set(UNNAMED)):
    print(f'  {t[:90]}')
print()

# ---- what an unlisted brand actually does -----------------------------------
print('brands the rail does NOT name, opened through their own filter URL:')
UNLISTED = [k for k, v in D['probes'].items()
            if not v['listed'] and (v['target'] or '').strip('Brand=')]
for k in UNLISTED:
    v = D['probes'][k]
    print(f'  {k:<26} showing={v["showing"]!r:<38} cards={v["results_n"]}')
    assert v['showing'] == '', f'{k} must be served with no counter'
    assert v['results_n'] == 8, f'{k} must fall back to 8 cards, got {v["results_n"]}'
print('listed brands, for contrast:')
LISTED = [k for k, v in D['probes'].items() if v['listed'] and v['target']]
for k in LISTED:
    v = D['probes'][k]
    print(f'  {k:<26} showing={v["showing"]!r:<38} cards={v["results_n"]}')
    assert v['showing'].startswith('Showing'), f'{k} must carry a counter'
print()
print('an EMPTY Brand filter is not a fallback - it is the unfiltered listing:')
EMPTY = D['probes']['unlisted_empty']
print(f'  Brand= shows {EMPTY["showing"]!r} n={EMPTY["results_n"]}')
assert EMPTY['showing'] == D['rail_showing'] and EMPTY['results_n'] == 30
print()

# ---- the two fallback shapes ------------------------------------------------
FB = D['fallback']
print('the fallback grid, measured on three URLs:')
for k, v in FB.items():
    grids = [(g['cls'], g['n']) for g in v['grids']]
    print(f'  {k:<12} showing={v["showing"]!r:<38} {grids}')
assert FB['TOTALFLOW']['showing'] == '' and FB['TOTALFLOW']['results_n'] == 8
assert FB['CONTROL']['showing'] == 'Showing 1-30 of 838 Exhaust Systems'
assert FB['CONTROL']['results_n'] == 30
print('  an unmatched brand serves 8 cards and no counter; the category serves 30 and one')
print()

print(f'rail advertises 30 brands summing to {SUM} against a listing of {TOTAL}')
print(f'{len(UNNAMED)} of the {len(TITLES)} exhaust products name no brand, '
      f'and {TOTAL} - {SUM} = {TOTAL - SUM}')
print(f'the two XForce entries sum to the six products both of their URLs return')
