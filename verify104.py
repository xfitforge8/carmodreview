#!/usr/bin/env python3
"""Verify every claim in article 104 against the captured data file.

Article: content/articles/104-era-tabs-do-not-filter.md

The verifier re-derives each figure from the JSON rather than searching the article for a
number and confirming the number is in the JSON. Claims of the form "all 51" are checked
by counting the population first: an assertion over an empty or short list would pass
trivially, so every population is pinned before anything is asserted about its members.

The one claim this file cannot derive from the era-tabs capture alone is the 13/12/3/2
fitment table, which needs the separate intake fitment capture. That one is recomputed
from the second file, not taken on trust.

Run: python3 verify104.py
"""
import collections
import json
import re
import subprocess
import sys

A = 'content/articles/104-era-tabs-do-not-filter.md'
SRC = 'content/data/silverado-era-tabs-2026-12-06.json'
FIT = 'content/data/silverado-fitment-2026-12-06.json'
COUNT = 'content/data/count-silverado-era-tabs-2026-12-06.py'

fails = []
n = 0


def check(ok, msg):
    global n
    n += 1
    if not ok:
        fails.append(msg)


def bail():
    print(f'assertions checked: {n}')
    for f in fails:
        print(f'  FAIL {f}')
    print(f'\n{n - len(fails)} passed, {len(fails)} failed')
    raise SystemExit(1)


raw = open(A, encoding='utf-8').read()
body = raw.split('---', 2)[2] if raw.startswith('---') else raw
FLAT = re.sub(r'\s+', ' ', body)
FRONT = raw.split('---')[1] if raw.startswith('---') else ''

d = json.load(open(SRC, encoding='utf-8'))
C = d['categories']
fit = json.load(open(FIT, encoding='utf-8'))
BY_URL = {p['url'].split('?')[0]: p for p in fit['products']}

def vb(label):
    """'2019-2026 Selected' -> '2019-2026'."""
    return label.replace(' Selected', '').strip()


ERA = {'1999-2006': set(range(1999, 2007)),
       '2007-2013': set(range(2007, 2014)),
       '2014-2018': set(range(2014, 2019)),
       '2019-2026': set(range(2019, 2027))}


def sibs(r):
    return [s for s in r['siblings'] if 'error' not in s]


# ---- metadata ---------------------------------------------------------------
check('slug: era-tabs-do-not-filter' in FRONT, 'slug is the expected one')
check('status: published' in FRONT, 'status is published')
check('published: 2026-12-06' in FRONT, 'published date is the capture date')
check('category: Engine' in FRONT, 'category is Engine')
check('vehicle: truck' in FRONT, 'vehicle is truck')

# ---- population guards ------------------------------------------------------
check(len(C) == 17, f'17 categories captured, got {len(C)}')
check(len([r for r in C if r['level'] == 'top']) == 12,
      f'12 top-level categories, got {len([r for r in C if r["level"] == "top"])}')
check(len([r for r in C if r['level'] == 'sub']) == 5,
      f'5 subcategories, got {len([r for r in C if r["level"] == "sub"])}')
check(all(len(r['era_tabs']) == 4 for r in C), 'every category lists exactly 4 era tabs')
check(all(r['siblings'] for r in C), 'every category has sibling readings')
PAIRS = [s for r in C for s in sibs(r)]

# the capture's own summary fields must agree with what this verifier counts. Without
# these, every "all 51" below could still hold on a file whose headline numbers drifted.
check(d['categories_captured'] == len(C),
      f'capture says {d["categories_captured"]} categories, file holds {len(C)}')
check(d['top_level_categories'] == len([r for r in C if r['level'] == 'top']),
      f'capture top-level count is {d["top_level_categories"]}')
check(d['subcategories'] == len([r for r in C if r['level'] == 'sub']),
      f'capture subcategory count is {d["subcategories"]}')
check(d['sibling_comparisons'] == len(PAIRS),
      f'capture says {d["sibling_comparisons"]} sibling comparisons, file holds {len(PAIRS)}')
# the three headline totals, each recomputed here rather than trusted
check(d['siblings_with_identical_product_set'] == len([s for s in PAIRS if s['same_set']]),
      f'capture says {d["siblings_with_identical_product_set"]} identical sets')
check(d['siblings_with_identical_counter'] == len([s for s in PAIRS if s['same_counter']]),
      f'capture says {d["siblings_with_identical_counter"]} identical counters')
check(d['siblings_with_identical_order'] == len([s for s in PAIRS if s['same_order']]),
      f'capture says {d["siblings_with_identical_order"]} identical orders')
check(d['siblings_whose_order_differs'] == len([s for s in PAIRS if not s['same_order']]),
      f'capture says {d["siblings_whose_order_differs"]} reorder')
check(d['categories_captured'] == d['top_level_categories'] + d['subcategories'],
      'the capture total equals top-level plus subcategories')

if len(PAIRS) != 51 or len(C) != 17 or any(not r['siblings'] for r in C):
    fails.append(f'population is wrong: {len(C)} categories, {len(PAIRS)} sibling reads')
    bail()
check(len(PAIRS) == 51, f'51 sibling comparisons, got {len(PAIRS)}')

# ---- the article's own population table -------------------------------------
check('| Top-level | 12 | 4 | 36 |' in FLAT, 'article table: 12 top-level, 4 tabs, 36 URLs')
check('| Subcategory | 5 | 4 | 15 |' in FLAT, 'article table: 5 sub, 4 tabs, 15 URLs')
check('| **Total** | **17** | | **51** |' in FLAT, 'article table: 17 categories, 51 URLs')
# counted, not present: the phrase appears in both the lede and the verdict, so a
# presence check would survive one of them being changed to sixteen
check(FLAT.count('seventeen Silverado 1500 categories') == 2,
      'article states 17 categories in both the lede and the verdict, '
      f'got {FLAT.count("seventeen Silverado 1500 categories")}')
TOPS = ('Bed Covers, Brakes, Bumpers, Drivetrain, Engine, Exhaust, Exterior, Intake, '
        'Interior, Lift Kits, Lights and Suspension')
check(TOPS in FLAT, 'article names the twelve top-level categories')
top_names = {r['category'] for r in C if r['level'] == 'top'}
check(top_names == {'Bed Covers', 'Brakes', 'Bumpers', 'Drivetrain', 'Engine', 'Exhaust',
                    'Exterior', 'Intake', 'Interior', 'Lift Kits', 'Lights', 'Suspension'},
      f'the twelve top-level names, got {sorted(top_names)}')
sub_names = {r['category'] for r in C if r['level'] == 'sub'}
check(sub_names == {'Mufflers', 'Headers', 'Exhaust Systems', 'Cold Air Intakes',
                    'Cold Air Intake & Tuner Kits'},
      f'the five subcategory names, got {sorted(sub_names)}')
check('Mufflers, Headers, Exhaust Systems, Cold Air Intakes and Cold Air Intake & Tuner Kits'
      in FLAT, 'article names the five subcategories')
for lbl in ('2019-2026', '2014-2018', '2007-2013', '1999-2006'):
    check(sum(1 for r in C if vb(lbl) in [vb(t['label']) for t in r['era_tabs']]) == 17,
          f'all 17 categories offer the {lbl} tab')

# ---- the core claim: every sibling is the same list -------------------------
same_set = [s for s in PAIRS if s['same_set']]
same_ctr = [s for s in PAIRS if s['same_counter']]
same_ord = [s for s in PAIRS if s['same_order']]
check(len(same_set) == 51, f'all 51 siblings share the product set, got {len(same_set)}')
check(len(same_ctr) == 51, f'all 51 siblings repeat the counter, got {len(same_ctr)}')
check(len(same_ord) == 46, f'46 keep the same order, got {len(same_ord)}')
check(len(PAIRS) - len(same_ord) == 5,
      f'5 reorder the set, got {len(PAIRS) - len(same_ord)}')
check(all(s['overlap_with_main'] > 0 for s in PAIRS),
      'no sibling returns zero of the parent products')

# absolute overlap: a 6-product category shares 6, a 15 shares 15, a 30 shares 30
for r in C:
    for s in sibs(r):
        check(s['overlap_with_main'] == r['products_on_page'],
              f'{r["category"]} sibling {s["url"]} shares '
              f'{s["overlap_with_main"]} of {r["products_on_page"]} products')

check('**All 51 returned the same products. All 51 returned the same listing counter, total'
      in FLAT or 'All 51 returned the same products' in FLAT,
      'article states the 51-of-51 result')
check('| Sibling URLs read | 51 |' in FLAT, 'article table: 51 URLs read')
check('| Returned an identical **product set** | **51** |' in FLAT,
      'article table: 51 identical sets')
check('| Returned an identical **listing counter** | **51** |' in FLAT,
      'article table: 51 identical counters')
check('| Returned an identical **product order** | 46 |' in FLAT,
      'article table: 46 identical orders')
check('| Reordered the same set | 5 |' in FLAT, 'article table: 5 reordered')
check('| Reported a smaller total than their own category | **0** |' in FLAT,
      'article table: 0 smaller totals')
check('**51** ' in FLAT or '**51**' in FLAT, 'article bolds the 51')

# ---- the counter never shrinks ----------------------------------------------
def total(showing):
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
    check(mt is not None, f'{r["category"]} has a parseable total')
    for s in sibs(r):
        st = total(s.get('showing'))
        check(st is not None, f'{r["category"]} sibling total parses')
        if st is not None and mt is not None and st < mt:
            smaller.append(s['url'])
check(len(smaller) == 0, f'no sibling lowers the total, got {smaller}')
check(all(total(s['showing']) == total(r['showing'])
          for r in C for s in sibs(r)),
      'every sibling total equals its category total exactly')
check('**Zero of the 51 sibling URLs reports a total smaller than its own category.**' in FLAT,
      'article states the zero-smaller-totals result')

# the counters quoted in the article, each re-read from the file
QUOTED = {
    'Exterior': 10000,
    'Interior': 9506,
    'Lights': 6589,
    'Suspension': 4522,
    'Engine': 4281,
    'Cold Air Intakes': 516,
    'Headers': 136,
}
byname = {}
for r in C:
    byname.setdefault(r['category'], r)
for cat, want in QUOTED.items():
    r = byname.get(cat)
    check(r is not None, f'{cat} present in the capture')
    if not r:
        continue
    got = total(r['showing'])
    check(got == want, f'{cat} total is {want}, capture says {got}')
    check(r['showing'] in FLAT, f'article quotes the {cat} counter')
check(byname['Cold Air Intake & Tuner Kits']['products_on_page'] == 6,
      'the tuner kits category has 6 products')
check('Showing 1-6 of 6 Cold Air Intake & Tuner Kits' in FLAT,
      'article quotes the 6-product counter')

# ---- the five reorderings ---------------------------------------------------
reorder = [(r['category'], s['url'].rsplit('/', 1)[-1])
           for r in C for s in sibs(r) if not s['same_order']]
check(len(reorder) == 5, f'5 reorderings, got {len(reorder)}')
want_reorder = {
    ('Brakes', 'silverado-brakes-parts-2014.html'),
    ('Exhaust', 'silverado-exhaust-2014.html'),
    ('Intake', 'silverado-intake-parts-2007.html'),
    ('Exhaust Systems', 'silverado-exhaust-systems-2014.html'),
    ('Exhaust Systems', 'silverado-exhaust-systems-2007.html'),
}
check(set(reorder) == want_reorder,
      f'the five reorderings are the ones the article lists; got {sorted(reorder)}')
for cat, slug in want_reorder:
    check(f'| {cat} | `{slug}` | same 30 | differs |' in FLAT,
          f'article table row for {cat} / {slug}')

# ---- era tab URLs are not derivable from the category URL -------------------
n_tab = 0
disjoint = []
for r in C:
    stem = r['url'].rsplit('/', 1)[-1].replace('-2019.html', '')
    for t in r['era_tabs']:
        if 'Selected' in t['label']:
            continue
        n_tab += 1
        if not t['url'].rsplit('/', 1)[-1].startswith(stem):
            disjoint.append((r['category'], t['url'].rsplit('/', 1)[-1]))
check(n_tab == 51, f'51 sibling tab URLs, got {n_tab}')
check(len(disjoint) == 12, f'12 URLs do not share the category stem, got {len(disjoint)}')
check('**Twelve of the 51 sibling URLs do not even share their category\'s slug.**' in FLAT,
      'article states the 12')
for cat, slug in (('Bumpers', 'silverado-bumper-2007.html'),
                  ('Exhaust Systems', 'silverado-catback-1999.html'),
                  ('Cold Air Intakes', 'silverado-intake-2014.html'),
                  ('Cold Air Intake & Tuner Kits',
                   'silverado-cold-air-intake-tuner-kits-2014.html')):
    # the article renders these in three shapes: `/slug`, `slug`, and a markdown link
    check(f'`/{slug}`' in FLAT or f'`{slug}`' in FLAT or f'[{slug}]' in FLAT,
          f'article quotes the {cat} era URL {slug}')
check('`/silverado-intake-parts-2014.html`' in FLAT, 'article quotes the Intake 2014 tab')
check(byname['Intake']['url'].endswith('/silverado-intake-2019.html'),
      'the Intake category URL is silverado-intake-2019.html')
check('Twelve of the 51 sibling URLs do not share their category' in FRONT,
      'the key_fact states twelve, not thirteen')
FORCED = {'Bed Covers', 'Bumpers', 'Exhaust Systems', 'Cold Air Intakes',
          'Cold Air Intake & Tuner Kits'}
check({c for c, _ in disjoint} == FORCED,
      f'the categories with a disjoint tab URL, got {sorted({c for c, _ in disjoint})}')
check('Bed Covers, Bumpers, Exhaust Systems, Cold Air Intakes\nand Tuner Kits' in body,
      'the article names the five categories whose tabs are not derivable')
for c in FORCED:
    r = byname[c]
    stem = r['url'].rsplit('/', 1)[-1].replace('-2019.html', '')
    check(any(not t['url'].rsplit('/', 1)[-1].startswith(stem)
              for t in r['era_tabs'] if 'Selected' not in t['label']),
          f'{c} really does have at least one tab URL off its slug stem')

# ---- the fitment cross-check, from the second capture ----------------------
cia = byname['Cold Air Intakes']
grid = cia['grid']
check(len(grid) == 30, f'the cold air intake grid is 30 products, got {len(grid)}')
matched = [BY_URL.get(g) for g in grid]
check(all(m is not None for m in matched),
      f'every grid product appears in the fitment capture; missing '
      f'{[g for g, m in zip(grid, matched) if m is None]}')
fit_counts = {}
for tab, yrs in ERA.items():
    c = 0
    for p in matched:
        if not p or not p['year_start']:
            continue
        if set(range(p['year_start'], p['year_end'] + 1)) & yrs:
            c += 1
    fit_counts[tab] = c
check(fit_counts == {'2019-2026': 13, '2014-2018': 12,
                     '2007-2013': 3, '1999-2006': 2},
      f'fit counts are 13/12/3/2, got {fit_counts}')
for tab, want in (('2019-2026', 13), ('2014-2018', 12), ('2007-2013', 3)):
    check(f'| {tab} | 30 | {want} |' in FLAT, f'article table row: {tab} shows {want} of 30')
check('| **1999-2006** | **30** | **2** |' in FLAT,
      'article table row: 1999-2006 shows 2 of 30 (bolded)')
check('**Click 1999-2006 and 2 of the 30 products fit a 1999-2006 truck.**' in FLAT,
      'article states the 2-of-30 result')
check('Click 2007-2013 and 3 of 30' in FLAT, 'article states the 3-of-30 result')
check(sum(fit_counts.values()) == 13 + 12 + 3 + 2, 'the four fit counts sum as quoted')

# ---- page sizes -------------------------------------------------------------
sizes = collections.Counter(r['products_on_page'] for r in C)
check(sizes[30] == 15, f'15 categories render 30 products, got {sizes[30]}')
check(sizes[15] == 1 and sizes[6] == 1, f'one 15 and one 6, got {dict(sizes)}')
check(d['categories_rendering_30_products'] == 15,
      f'the capture says 15 categories render 30, got {d["categories_rendering_30_products"]}')
check('| Top-level | 12 | 4 | 36 |' in FLAT, 'article table: twelve at four tabs')
check('in the grid the other sixteen use' in FLAT,
      'article says the other sixteen categories use the grid layout')
check(byname['Lift Kits']['products_on_page'] == 15, 'Lift Kits renders 15 products')
check('**Lift Kits renders a different card layout.**' in FLAT,
      'article explains the Lift Kits card layout')
check('It shows 15 products in a horizontal row layout' in FLAT,
      'article states the Lift Kits page size')
not30 = {r['category']: r['products_on_page'] for r in C if r['products_on_page'] != 30}
check(not30 == {'Lift Kits': 15, 'Cold Air Intake & Tuner Kits': 6},
      f'the two categories that do not render 30, got {not30}')
# the capture summarises those two categories in their own block, so the block has to
# agree with the array it summarises - otherwise the file carries two answers
check(sorted((x['category'], x['products_on_page'], x['showing'])
             for x in d['categories_not_rendering_30']) ==
      sorted((name, size, byname[name]['showing']) for name, size in not30.items()),
      'the not-30 summary block matches the categories array it summarises')
check(len(d['categories_not_rendering_30']) == len(not30),
      f'the not-30 summary block lists {len(not30)} categories, '
      f'got {len(d["categories_not_rendering_30"])}')
check(d['categories_rendering_30_products'] + len(d['categories_not_rendering_30']) == len(C),
      'every category is either in the 30-rendering count or the not-30 block')

# ---- honesty and provenance -------------------------------------------------
check('**We did not fit, drive or test any product here.**' in FLAT,
      'article says nothing was fitted, driven or tested')
check('The fitment cross-check covers one category, not seventeen.' in FLAT,
      'article bounds the fitment cross-check')
check('We read each URL once.' in FLAT, 'article states the single-read method')
check('This is seventeen categories, not a survey of the site.' in FLAT,
      'article bounds the survey')
check('we make no claim about it' in FLAT, 'article declines to state intent')
check('`content/data/silverado-era-tabs-2026-12-06.json`' in FLAT,
      'article cites the era-tabs capture')
check('`content/data/count-silverado-era-tabs-2026-12-06.py`' in FLAT,
      'article cites the count script')
check('`content/data/silverado-fitment-2026-12-06.json`' in FLAT,
      'article cites the fitment capture')
check('**6 December 2026**' in body, 'article states the capture date')
check(d['captured'] == '2026-12-06', f'capture date in the file, got {d["captured"]!r}')
for wrong in ('5 December 2026', '7 December 2026', '2026-12-05'):
    check(wrong not in raw, f'no stale date {wrong!r}')

# ---- no forbidden content ---------------------------------------------------
check('commission' not in FLAT.lower(), 'no commission language')
check('affiliate' not in FLAT.lower(), 'no affiliate language')
check('adsense' not in FLAT.lower(), 'no AdSense language')
check(not re.findall(r'\$\d', FLAT), 'no price is quoted')

# ---- the count script must reproduce the figures ---------------------------
r = subprocess.run([sys.executable, COUNT], capture_output=True, text=True)
check(r.returncode == 0, f'the count script runs clean (rc={r.returncode})')
out = r.stdout
for line in ('categories captured: 17',
             'sibling URL comparisons: 51',
             '  same product set : 51',
             '  same counter     : 51',
             '  same order       : 46',
             '  order differs    : 5',
             'siblings reporting a smaller total than their category: 0',
             'sibling era tab URLs: 51',
             "  whose URL does not share the category's slug stem: 12",
             '  30 of 30: 45 URL(s)'):
    check(line in out, f'count script prints {line!r}')

# ---- close ------------------------------------------------------------------
print(f'assertions checked: {n}')
for f in fails:
    print(f'  FAIL {f}')
print(f'\n{n - len(fails)} passed, {len(fails)} failed')
sys.exit(1 if fails else 0)
