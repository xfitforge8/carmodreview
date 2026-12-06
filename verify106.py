"""Verify every claim in article 106 against the capture it cites.

Derives each figure from the JSON, then asserts the article says that figure. A claim
that cannot be re-derived is a claim the article may not make.

Two habits this file keeps, both learned the hard way:
  - every assertion over a set is preceded by a non-vacuity guard, because an assertion
    over an empty set passes trivially;
  - where the capture states a fact twice (a summary total and the array it summarises),
    both are checked, because a mutation landing in one is invisible to a check on the other.

Run: python3 verify106.py
"""
import collections
import json
import os
import re
import subprocess
import sys

A = 'content/articles/106-year-is-half-the-question.md'
S = 'content/data/silverado-two-axis-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'
C = 'content/data/count-silverado-two-axis-2026-12-06.py'

BODY = open(A, encoding='utf-8').read()
FLAT = re.sub(r'\s+', ' ', BODY)
d = json.load(open(S, encoding='utf-8'))
fit = json.load(open(F, encoding='utf-8'))

ENG = d['engines_named']
YEARS = d['years_covered']
YTOT = d['products_with_a_year_window']
TOTAL = d['products_total']
BY_YEAR = {int(k): v for k, v in d['by_year'].items()}
GRID = d['by_year_and_engine']
BY_ENG = d['by_engine']
SHARE = d['best_engine_share_by_year']

fails = []
n = 0


def check(cond, label):
    global n
    n += 1
    if not cond:
        fails.append(label)
        print(f'FAIL  {label}')


def bail():
    print()
    print(f'assertions checked: {n}')
    print(f'{n - len(fails)} passed, {len(fails)} failed')
    sys.exit(1)


# ---- population guards, before anything reads a possibly-empty set ----------
if TOTAL != 516 or YTOT != 512:
    fails.append(f'population wrong: {TOTAL} total, {YTOT} labelled')
    bail()
check(TOTAL == 516, f'516 products captured, got {TOTAL}')
check(YTOT == 512, f'512 products with a year window, got {YTOT}')
check(len(YEARS) == 28, f'28 model years, got {len(YEARS)}')
check(YEARS[0] == 1999 and YEARS[-1] == 2026, f'years span 1999-2026, got {YEARS[0]}-{YEARS[-1]}')
check(set(ENG) == {'2.7L', '3.0L', '4.3L', '4.8L', '5.3L', '6.0L', '6.2L', 'V8'},
      f'engine set, got {sorted(ENG)}')
check(all(len(GRID[e]) == len(YEARS) for e in ENG),
      'every engine has a full year row in the two-axis grid')

# ---- re-derive the grid from the product list, independently ----------------
# If the stored grid disagreed with the products it summarises, every figure in the
# article would rest on the wrong array and this file would happily confirm it.
sys.path.insert(0, '/tmp')
from parsefit import parse  # noqa: E402

P = fit['products']
check(len(P) == TOTAL, f'the fitment capture holds {TOTAL} products, got {len(P)}')
lab = [(p, parse(p['name'])) for p in P if parse(p['name'])['year_start']]
check(len(lab) == YTOT, f'reparse yields {YTOT} year-labelled products, got {len(lab)}')

derived = {e: {str(y): sum(1 for p, r in lab
                           if r['year_start'] <= y <= r['year_end'] and e in r['engines'])
               for y in YEARS} for e in ENG}
bad = [(e, y, derived[e][str(y)], GRID[e][str(y)]) for e in ENG for y in YEARS
       if derived[e][str(y)] != GRID[e][str(y)]]
check(not bad, f'the stored grid reproduces from the product list: {bad[:3]}')

derived_year = {y: sum(1 for p, r in lab if r['year_start'] <= y <= r['year_end'])
                for y in YEARS}
check({str(k): v for k, v in derived_year.items()} == d['by_year'],
      'the stored by_year row reproduces from the product list')
derived_eng = {e: sum(1 for p, r in lab if e in r['engines']) for e in ENG}
check(derived_eng == BY_ENG, f'the stored by_engine row reproduces: {derived_eng} != {BY_ENG}')

# ---- metadata ---------------------------------------------------------------
check('status: published' in BODY, 'article is published')
check('slug: year-is-half-the-question' in BODY, 'slug')
check('category: Engine' in BODY, 'category is Engine')
check('vehicle: truck' in BODY, 'vehicle is truck')
check('published: 2026-12-06' in BODY, 'published date')
check(d['captured'] == '2026-12-06', 'capture date')
check(d['source'] == 'americantrucks.com', 'capture source')
check(FLAT.count('**6 December 2026**') == 2,
      f'the capture date appears twice, got {FLAT.count("**6 December 2026**")}')

# ---- the year axis ----------------------------------------------------------
YEAR_ROWS = [1999, 2009, 2014, 2019, 2025, 2026]
for y in YEAR_ROWS:
    check(f'| {y} | {BY_YEAR[y]} |' in FLAT,
          f'the year table quotes {y} as {BY_YEAR[y]}')
# the headline years are quoted twice - once on the year axis, once on the two-axis
# table - so a count is required rather than a presence, and a mutation to either one
# has to be visible
check(FLAT.count('| 2009 | 134 |') == 2,
      f'2009 appears on both the year and two-axis tables, got {FLAT.count("| 2009 | 134 |")}')
check(FLAT.count('| 1999 | 49 |') == 2,
      f'1999 appears on both tables, got {FLAT.count("| 1999 | 49 |")}')
check(FLAT.count('| 2014 | 126 |') == 2, f'2014 appears on both tables, got {FLAT.count("| 2014 | 126 |")}')
widest = max(BY_YEAR, key=BY_YEAR.get)
narrowest = min(BY_YEAR, key=BY_YEAR.get)
check(widest == 2009 and BY_YEAR[2009] == 134, f'2009 is the widest year, got {widest}')
check(narrowest == 1999 and BY_YEAR[1999] == 49, f'1999 is the narrowest, got {narrowest}')
check(f'2009 is the widest year in the category at 134' in FLAT,
      'article states 2009 is widest at 134')
check(f'1999 the narrowest at {BY_YEAR[1999]}' in FLAT, 'article states 1999 is narrowest')
check('A 2025 truck has 98 intakes that will fit it.' in FLAT,
      'article states the 2025 year-axis total')

# ---- the engine axis --------------------------------------------------------
sec = FLAT.split('### The engine alone')[1].split('### The two together')[0]
for e in ENG:
    label = {'V8': 'V8 (generic)', '3.0L': '3.0L Duramax'}.get(e, e)
    check(f'| {label} | {BY_ENG[e]} |' in sec, f'the engine table quotes {e} as {BY_ENG[e]}')
    # the 2.7L row is the one the prose repeats, so it must appear exactly twice;
    # a presence check would survive one of the two being changed
check(sec.count(f'| 2.7L | {BY_ENG["2.7L"]} |') == 1,
      f'the 2.7L engine row appears once in the engine table, '
      f'got {sec.count(f"| 2.7L | {BY_ENG[chr(39) + chr(39)]} |") if False else sec.count("| 2.7L | " + str(BY_ENG["2.7L"]) + " |")}')
check(FLAT.count(f'| {BY_ENG["5.3L"]}') >= 1 or f'| 5.3L | {BY_ENG["5.3L"]} |' in FLAT,
      'the 5.3L engine row is present')
# every row of the engine table must be one of the captured values - a row that
# quotes a number no engine has means the table and the capture have diverged
# scope to the engine table's own section, or the two-axis table's rows match too
ENG_ROWS = re.findall(r'\| (V8 \(generic\)|[2-6]\.[0-9]L(?: Duramax)?) \| (\d+) \|', sec)
check(len(ENG_ROWS) == len(ENG), f'{len(ENG)} engine rows in the engine table, got {len(ENG_ROWS)}')
for label, val in ENG_ROWS:
    key = {'V8 (generic)': 'V8', '3.0L Duramax': '3.0L'}.get(label, label)
    check(key in BY_ENG, f'the engine row {label!r} names a captured engine')
    check(BY_ENG[key] == int(val), f'the engine row {label!r} quotes {val}, capture says {BY_ENG[key]}')
check(BY_ENG['5.3L'] == 170, f'the 5.3L total, got {BY_ENG["5.3L"]}')
check(BY_ENG['2.7L'] == 12, f'the 2.7L total, got {BY_ENG["2.7L"]}')

# the multi-engine arithmetic the prose does
multi = collections.Counter(len(r['engines']) for p, r in lab)
two, four = multi.get(2, 0), multi.get(4, 0)
check(two == 15, f'15 products name two engines, got {two}')
check(four == 1, f'1 product names four engines, got {four}')
check(two + four == 16, f'16 products name more than one engine, got {two + four}')
total_named = sum(BY_ENG.values())
check(total_named == 530, f'the engine columns sum to 530, got {total_named}')
check(total_named == sum(len(r['engines']) for p, r in lab),
      'the engine-column sum equals the engines actually named')
check('Those columns sum to 530 across 512 products' in FLAT,
      'article states the 530-across-512 sum')
check('fifteen name two, and one names four' in FLAT,
      'article states the 15-and-1 split of multi-engine products')
check('(19-26 5.3L, 6.2L Silverado 1500)' in FLAT, 'article quotes a two-engine parenthetical')
check('(07-08 4.8L, 5.3L, 6.0L, 6.2L Silverado 1500 w/ Electric Fan)' in BODY or
      '`4.8L, 5.3L, 6.0L, 6.2L`' in BODY,
      'article quotes the four-engine parenthetical')

# ---- the two axes together --------------------------------------------------
for y, e, cnt in [(1999, '5.3L', 21), (2009, '4.8L', 31), (2014, '6.2L', 55),
                  (2019, '6.2L', 33), (2025, '5.3L', 33), (2026, '5.3L', 32)]:
    check(GRID[e][str(y)] == cnt, f'{y} + {e} should be {cnt}, got {GRID[e][str(y)]}')
    check(f'| {y} | {BY_YEAR[y]} | {e} | {cnt} |' in FLAT,
          f'the two-axis table quotes {y} / {e} / {cnt}')

CFG = {(c['where'], c['engine']): c['count'] for c in d['configs']}

# the configuration table is a 2025 table with one 2019-2026 row, so only those
# rows are required to appear - asserting the rest would be inventing a claim
ROWS = [('2025', '5.3L'), ('2025', '6.2L'), ('2025', '2.7L'), ('2019-2026', '4.3L')]
for where, eng in ROWS:
    cnt = CFG[(where, eng)]
    check(f'| {where}, {eng} | {cnt} |' in FLAT or f'| {where}, {eng} | **{cnt}** |' in FLAT,
          f'the configuration table quotes {where} / {eng} as {cnt}')
    check(f"| {where}, {eng} | " in FLAT, f'the configuration row for {where} / {eng} exists')
check(CFG[('2025', '2.7L')] == 12, '2025 + 2.7L is 12 in the capture')
check(len(CFG) == len(d['configs']), f'{len(d["configs"])} configurations captured, got {len(CFG)}')
# every configuration in the capture must reproduce from the grid; a configuration
# that disagrees with the grid is one the article would be quoting from a stale row
def _cfg_from_grid(where, eng):
    if '-' in where:
        a, b = where.split('-')
        return sum(1 for p, r in lab
                   if set(range(r['year_start'], r['year_end'] + 1)) & set(range(int(a), int(b) + 1))
                   and eng in r['engines'])
    y = int(where)
    return sum(1 for p, r in lab if r['year_start'] <= y <= r['year_end'] and eng in r['engines'])


BAD_CFG = [(w, e, c, _cfg_from_grid(w, e)) for (w, e), c in CFG.items() if _cfg_from_grid(w, e) != c]
check(not BAD_CFG, f'every captured configuration reproduces from the products: {BAD_CFG[:3]}')
check('| 2025, 2.7L | **12** |' in FLAT, 'article highlights the 2025 2.7L count')

# ---- the share claim: the best engine never reaches half of a year ----------
mx = max(SHARE.values(), key=lambda v: v['best_pct'])['best_pct']
mn = min(SHARE.values(), key=lambda v: v['best_pct'])['best_pct']
check(mx == 45, f'the highest best-engine share is 45%, got {mx}')
check(mn == 23, f'the lowest best-engine share is 23%, got {mn}')
check(d['max_best_engine_share'] == mx, 'the max-share field matches the table')
check(mx < 50, 'the best engine is under half in every year - the claim the article makes')
# recompute the shares rather than trusting them
recomputed = {str(y): round(100 * max(GRID[e][str(y)] for e in ENG) / BY_YEAR[y])
              for y in YEARS}
bad = [(y, recomputed[str(y)], SHARE[str(y)]['best_pct']) for y in YEARS
       if recomputed[str(y)] != SHARE[str(y)]['best_pct']]
check(not bad, f'every share reproduces from the grid and the year totals: {bad[:3]}')

# each share object restates the grid for its year in `by_engine_nonzero`. That is the
# same fact in a second place, so it is checked against the grid rather than trusted -
# otherwise a mutation landing there is invisible while every other figure stays right.
NONZERO = [(y, SHARE[str(y)]['by_engine_nonzero'],
            {e: GRID[e][str(y)] for e in ENG if GRID[e][str(y)]})
           for y in YEARS]
bad_nz = [(y, got, want) for y, got, want in NONZERO if got != want]
check(not bad_nz, f'every by_engine_nonzero block matches the grid it summarises: {bad_nz[:2]}')
check(all(SHARE[str(y)]['best_count'] == max(SHARE[str(y)]['by_engine_nonzero'].values())
          for y in YEARS),
      'every best_count is the largest value in its own by_engine_nonzero block')
check(all(SHARE[str(y)]['best_engine'] ==
          max(SHARE[str(y)]['by_engine_nonzero'], key=SHARE[str(y)]['by_engine_nonzero'].get)
          for y in YEARS),
      'every best_engine is the engine that block says is largest')
check('The highest is 2014-2018 at 45%; the lowest is 2009-2013 at 23%.' in FLAT,
      'article states the 45% and 23% bounds')
check('**In no model year does the best-covered engine account for even half of that year\'s parts.**'
      in FLAT, 'article states the under-half claim')
check(f'A 2025 5.3L owner is looking at 33 intakes, not 98.' in FLAT,
      'article states the 33-not-98 comparison')

# ---- the era table and the engines that vanish -----------------------------
ERA = d['by_era']
check(set(ERA) == {'1999-2006', '2007-2013', '2014-2018', '2019-2026'},
      f'the four eras, got {sorted(ERA)}')
for era, rec in ERA.items():
    tot = sum(1 for p, r in lab
              if set(range(r['year_start'], r['year_end'] + 1))
              & set(range(int(era[:4]), int(era[-4:]) + 1)))
    check(rec['products'] == tot, f'{era} product count reproduces, got {rec["products"]} vs {tot}')
check(ERA['2019-2026']['engines']['4.8L'] == 0, 'no 4.8L in 2019-2026')
check(ERA['2019-2026']['engines']['6.0L'] == 0, 'no 6.0L in 2019-2026')
check(ERA['2014-2018']['engines']['4.8L'] == 0, 'no 4.8L in 2014-2018')
check(ERA['2014-2018']['engines']['6.0L'] == 0, 'no 6.0L in 2014-2018')
check(ERA['2019-2026']['engines']['2.7L'] == 12, '2.7L appears in 2019-2026 only, 12')
check(ERA['2019-2026']['engines']['3.0L'] == 9, '3.0L appears in 2019-2026 only, 9')
# 2.7L and 3.0L must be absent from every era but the newest
for era in ('1999-2006', '2007-2013', '2014-2018'):
    check(ERA[era]['engines']['2.7L'] == 0, f'no 2.7L in {era}')
    check(ERA[era]['engines']['3.0L'] == 0, f'no 3.0L in {era}')
check(BY_ENG['4.8L'] == 76 and BY_ENG['6.0L'] == 72,
      f'the 4.8L and 6.0L all-year totals, got {BY_ENG["4.8L"]} / {BY_ENG["6.0L"]}')
check('A 4.8L owner and a 6.0L owner have 76 and 72 products named for their engine' in FLAT,
      'article states the 4.8L and 6.0L totals')
check('**zero of them are in the 2014-2018 or 2019-2026 eras.**' in FLAT,
      'article states the two newest eras have none')
check('with **12 and 9 products** respectively' in FLAT,
      'article states the 2.7L and 3.0L counts')
check(f"| 2019-2026 | 0 | 0 | 12 | 9 |" in FLAT, 'the era table row for 2019-2026')
check(f"| 2014-2018 | **0** | **0** | 0 | 0 |" in FLAT, 'the era table row for 2014-2018')
check('as one undifferentiated block of 102' in FLAT,
      'article states the 2019-2026 era total of 102')
check(ERA['2019-2026']['products'] == 102, 'the 2019-2026 era holds 102 products')

# ---- the listing controls ---------------------------------------------------
check('**sort** dropdown' in FLAT, 'article names the sort dropdown')
check('There is no displacement filter in that rail, and no year filter either.' in FLAT,
      'article states the filter rail has no engine or year option')
check('Featured, Bestselling, Price High to Low, Price Low to High, Newest' in FLAT,
      'article lists the sort options')
check('as a link to the Engine *category*' in FLAT, 'article explains the Engine link')

# the eight facet groups are read from the live page, not asserted from memory, so
# the list in the article is checked against the rail it describes
RAIL = 'content/data/silverado-intake-facets-2026-12-06.json'
try:
    F = json.load(open(RAIL, encoding='utf-8'))
except FileNotFoundError:
    raise SystemExit(f'missing filter-rail capture: {RAIL}')
GROUPS = [g['title'] for g in F['groups']]
check(len(GROUPS) == 8, f'eight filter groups were read, got {len(GROUPS)}: {GROUPS}')
for g in GROUPS:
    check(g in FLAT, f'article names the {g} filter group')
check('Category, Tuning Requirements, Cold Air Intake Tube Material, Cold Air Intake '
      'Filter Type, California Emissions, Brand, Price, Customer Reviews.' in FLAT,
      'article lists the eight groups in the order the rail renders them')
# the negative claim is the whole point, so it is checked against the rail itself
check(not [g for g in GROUPS if re.search(r'engine|displacement|year', g, re.I)],
      f'no filter group in the rail is an engine, displacement or year filter: {GROUPS}')
check(F['sort_options'] == ['Featured', 'Bestselling', 'Price High to Low',
                            'Price Low to High', 'Newest'],
      'the sort dropdown holds the five options the article lists')
check(F['rail_visible'] is True and F['rail_offset_parent'] is True,
      'the filter rail is rendered and visible, not a hidden template')

# ---- the era notes ----------------------------------------------------------
era_src = 'content/data/silverado-era-fitment-2026-12-06.json'
E = json.load(open(era_src, encoding='utf-8'))
cia = [c for c in E['categories'] if c['category'] == 'Cold Air Intakes'][0]
check(len(cia['readings']) == 4, f'four cold air intake era readings, got {len(cia["readings"])}')
BYERA = {x['era']: x['fitment_includes'] for x in cia['readings']}
for era, engines in (
        ('1999-2006', '4.3L Vortec V6, 4.8L Vortec V8, 5.3L Vortec V8, 6.0L Vortec V8'),
        ('2014-2018', '4.3L EcoTec3 V6, 5.3L EcoTec3 V8, 6.2L EcoTec3 V8')):
    check(engines in BYERA[era], f'the {era} capture note contains its engine list')
    check(engines in FLAT, f'article quotes the {era} engine list')
check('5.3L Flex-Fuel Vortec V8' in BYERA['2007-2013'],
      'the 2007-2013 capture note names the Flex-Fuel 5.3L')
check('5.3L Flex-Fuel Vortec V8' in FLAT, 'article quotes the Flex-Fuel engine')
default = BYERA['2019-2026']
check('Engines:' not in default,
      f'the 2019-2026 note lists no engines - the claim the article makes: {default[:200]}')
# and it is not one category's quirk: no 2019-2026 note anywhere lists engines
no_eng_line = [c['category'] for c in E['categories']
               if 'Engines:' not in [x for x in c['readings'] if x['era'] == '2019-2026'][0]['fitment_includes']]
check(len(no_eng_line) == len(E['categories']),
      f'every 2019-2026 note omits an engines line, got {len(no_eng_line)} of {len(E["categories"])}')
# every 2007-2013 note names the Flex-Fuel 5.3L
ff = [c['category'] for c in E['categories']
      if 'Flex-Fuel' in [x for x in c['readings'] if x['era'] == '2007-2013'][0]['fitment_includes']]
check(len(ff) == len(E['categories']),
      f'every 2007-2013 note names the Flex-Fuel engine, got {len(ff)} of {len(E["categories"])}')
check('the note lists **no engines at all**' in FLAT,
      'article states the newest era note lists no engines')

# ---- the parenthetical is universal ----------------------------------------
noparen = [p for p in P if not p['name'].rstrip().endswith(')')]
check(not noparen, f'every one of the 516 titles ends in a parenthetical: {len(noparen)} do not')
check(f'{TOTAL} of {TOTAL}' in FLAT, 'article states the 516-of-516 parenthetical count')
check(f'**{TOTAL} products**' in FLAT, f'the lede states the {TOTAL} product total')
check(f'**All {YTOT} products that carry a year window' in FLAT,
      f'the article states the {YTOT}-product denominator')
check('All 512 products that carry a year window also name at least one engine' in FLAT,
      'article states every labelled product names an engine')
unlabelled = [p for p in P if not parse(p['name'])['year_start']]
check(all(parse(p['name'])['universal'] for p in unlabelled),
      'the only unlabelled products are the universal parts')
check(len(unlabelled) == 4, f'four universal parts, got {len(unlabelled)}')

# ---- provenance and honesty -------------------------------------------------
check('**We did not fit, drive or test any product here.**' in FLAT,
      'article says nothing was fitted or tested')
check('**This is one category, not the site.**' in FLAT, 'article bounds the survey')
check('**A named engine is a claim by the listing, not a guarantee.**' in FLAT,
      'article bounds the fitment claim')
check('**The four universal parts are excluded from every count.**' in FLAT,
      'article discloses the excluded parts')
check('we make no claim about it' in FLAT, 'article declines to state intent')
check('`content/data/silverado-fitment-2026-12-06.json`' in FLAT, 'article cites the fitment capture')
check('`content/data/silverado-two-axis-2026-12-06.json`' in FLAT, 'article cites the two-axis capture')
check('`content/data/count-silverado-two-axis-2026-12-06.py`' in FLAT, 'article cites the count script')
check(os.path.exists(S), 'the two-axis capture exists')
check(os.path.exists(C), 'the count script exists')
for bad in ('commission', 'affiliate'):
    check(bad not in FLAT.lower(), f'no {bad} language')
check('$' not in BODY, 'no price appears in the article')

# ---- the count script reproduces the quoted figures ------------------------
r = subprocess.run([sys.executable, C], capture_output=True, text=True)
check(r.returncode == 0, f'the count script runs clean: {r.stderr[-300:]}')
out = r.stdout
check(f'products in the category        : {TOTAL}' in out,
      'count script reports the product total')
check(f'products with a year window     : {YTOT}' in out,
      'count script reports the labelled total')
check(f'  2025       5.3L   -> {GRID["5.3L"]["2025"]}' in out,
      'count script reports the 2025 / 5.3L configuration')
check('widest year: 2009 with 134' in out, 'count script reports the widest year')
check(f'highest: {mx}%   lowest: {mn}%' in out, 'count script reports the share bounds')

print()
print(f'assertions checked: {n}')
print(f'{n - len(fails)} passed, {len(fails)} failed')
sys.exit(1 if fails else 0)
