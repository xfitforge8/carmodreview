"""Verify every claim in article 105 against the capture it cites.

Mirrors verify103/verify104: derive each figure from the JSON, then assert the article
says that figure. A claim that cannot be re-derived is a claim the article may not make.

Run: python3 verify105.py
"""
import collections
import json
import os
import re
import sys

A = 'content/articles/105-era-tabs-change-the-note-not-the-parts.md'
S = 'content/data/silverado-era-fitment-2026-12-06.json'
F = 'content/data/silverado-fitment-2026-12-06.json'
C = 'content/data/count-silverado-era-fitment-2026-12-06.py'

BODY = open(A, encoding='utf-8').read()
FLAT = re.sub(r'\s+', ' ', BODY)
d = json.load(open(S, encoding='utf-8'))
fit = json.load(open(F, encoding='utf-8'))

ERA = {'1999-2006': list(range(1999, 2007)),
       '2007-2013': list(range(2007, 2014)),
       '2014-2018': list(range(2014, 2019)),
       '2019-2026': list(range(2019, 2027))}

CATS = d['categories']
READ = [x for r in CATS for x in r['readings']]
SIB = [x for x in READ if x['era'] != '2019-2026']
BYNAME = {r['category']: r for r in CATS}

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
if len(CATS) != 17 or len(READ) != 68 or len(SIB) != 51:
    fails.append(f'population wrong: {len(CATS)} cat, {len(READ)} read, {len(SIB)} sib')
    bail()
check(len(CATS) == 17, f'17 categories captured, got {len(CATS)}')
check(len(READ) == 68, f'68 era readings, got {len(READ)}')
check(len(SIB) == 51, f'51 sibling readings, got {len(SIB)}')
check(all(len(r['readings']) == 4 for r in CATS), 'every category has 4 era readings')
check(all(set(x['era'] for x in r['readings']) == set(ERA) for r in CATS),
      'every category covers all four eras')
check(all(x['products_on_page'] > 0 for x in READ), 'no reading has an empty grid')

# ---- capture summary fields agree with the array ----------------------------
check(d['categories_captured'] == len(CATS), 'capture category count matches the array')
check(d['era_readings'] == len(READ), 'capture era-reading count matches the array')
check(d['sibling_readings'] == len(SIB), 'capture sibling count matches the array')
check(d['siblings_with_identical_grid'] == len([x for x in SIB if x['same_grid_as_default']]),
      'capture identical-grid total matches the array')
check(d['siblings_with_identical_counter'] == len([x for x in SIB if x['same_counter_as_default']]),
      'capture identical-counter total matches the array')
check(d['siblings_whose_h1_names_their_era'] == len([x for x in SIB if x['h1_mentions_era']]),
      'capture sibling-H1 total matches the array')

# ---- metadata ---------------------------------------------------------------
check('status: published' in BODY, 'article is published')
check('slug: era-tabs-change-the-note-not-the-parts' in BODY, 'slug')
check('category: Engine' in BODY, 'category is Engine')
check('vehicle: truck' in BODY, 'vehicle is truck')
check('published: 2026-12-06' in BODY, 'published date')
check(d['captured'] == '2026-12-06', 'capture date')
check(d['source'] == 'americantrucks.com', 'capture source')
check(FLAT.count('**6 December 2026**') == 2,
      f'the capture date appears twice, got {FLAT.count("**6 December 2026**")}')

# ---- the core claim: the grid and counter never move ------------------------
same_grid = len([x for x in SIB if x['same_grid_as_default']])
same_ctr = len([x for x in SIB if x['same_counter_as_default']])
check(same_grid == 51, f'all 51 sibling grids identical, got {same_grid}')
check(same_ctr == 51, f'all 51 sibling counters identical, got {same_ctr}')
check(f'| Era URLs read | {len(SIB)} |' in FLAT,
      'article table quotes the sibling URL count')
check(f'| Returned an identical **product set** | **{same_grid}** |' in FLAT,
      'article table quotes the identical-grid count')
check(f'| Returned an identical **listing counter** | **{same_ctr}** |' in FLAT,
      'article table quotes the identical-counter count')
check(f'| Era URLs read | {len(SIB)} |' in FLAT and
      f'| Returned an identical **product set** | **{same_grid}** |' in FLAT and
      f'| Returned an identical **listing counter** | **{same_ctr}** |' in FLAT,
      'the count table states the 51-of-51 result three ways')
check('identical 51 times out of 51' in FLAT,
      'article states the 51-times-out-of-51 result in prose')

# ---- the H1 does follow the tab --------------------------------------------
h1 = len([x for x in READ if x['h1_mentions_era']])
check(h1 == 68, f'all 68 H1s name their own era, got {h1}')
check(f'| H1 names its own era | {h1} of {len(READ)} |' in FLAT,
      'article table quotes the H1 count')

# ---- the parsed years must come from the text they claim to summarise ------
def parse_years(text):
    if not text:
        return []
    head = text.split('Chevrolet Silverado 1500')[0].split('Chevy Silverado 1500')[0]
    return [int(y) for y in re.findall(r'\b((?:19|20)\d{2})\b', head)]


mismatch = [(r['category'], x['era'], x['fitment_years'], parse_years(x['fitment_includes']))
            for r in CATS for x in r['readings']
            if list(x['fitment_years']) != parse_years(x['fitment_includes'])]
check(not mismatch,
      f'every parsed fitment_years list matches the note text it came from: {mismatch[:3]}')
check(all(x['years_missing_from_fitment'] ==
          [y for y in ERA[x['era']] if y not in x['fitment_years']] for x in READ),
      'years_missing_from_fitment matches the parsed years')

# each category's default note must still be the one that omits 2025
check(all(2025 not in parse_years(r['readings'][0]['fitment_includes']) for r in CATS),
      'no default note lists 2025')

# ---- the Fitment Includes note ---------------------------------------------
def own_era(x):
    return tuple(x['fitment_years']) == tuple(ERA[x['era']])


names_own = [x for x in READ if own_era(x)]
check(len(names_own) == d['readings_whose_fitment_names_their_whole_era'],
      'capture note-matches-own-era total matches the array')
check(d['readings_whose_fitment_names_their_whole_era'] == len(names_own),
      'the note names its own whole era for the recorded number of readings')
sib_own = len([x for x in names_own if x['era'] != '2019-2026'])
check(sib_own == d['sibling_readings_whose_fitment_names_their_whole_era'],
      'the sibling subset of that total is consistent')
check(sib_own == 51, f'all 51 sibling notes name their own whole era, got {sib_own}')
check(len(names_own) == 51, f'no default note names its own whole era, got {len(names_own)}')
check('every one of those enumerates its own years completely' in FLAT,
      'article states the 51 sibling notes are complete')

# the cold air intake table, as four rows
cia = BYNAME['Cold Air Intakes']
for x in cia['readings']:
    yrs = x['fitment_years']
    if x['era'] == '2019-2026':
        # the default note is the one that omits 2025; it is checked explicitly below
        check(tuple(ERA[x['era']][:-1] + ERA[x['era']][-1:]) != tuple(yrs) or 2025 not in yrs,
              f'the default note omits 2025, got {yrs}')
        continue
    check(tuple(yrs) == tuple(ERA[x['era']]),
          f'cold air intake {x["era"]} note enumerates its own era, got {yrs}')
check('| 2019-2026 | 2019, 2020, 2021, 2022, 2023, 2024, & 2026 |' in FLAT,
      'article table row: 2019-2026 note, with 2025 absent')
check('| 2014-2018 | 2014, 2015, 2016, 2017, 2018 |' in FLAT,
      'article table row: 2014-2018 note')
check('| 2007-2013 | 2007, 2008, 2009, 2010, 2011, 2012, 2013 |' in FLAT,
      'article table row: 2007-2013 note')
check('| 1999-2006 | 1999, 2000, 2001, 2002, 2003, 2004, 2005, 2006 |' in FLAT,
      'article table row: 1999-2006 note')

# the engines quoted in the prose belong to the era the prose says they do
e9906 = [x for x in cia['readings'] if x['era'] == '1999-2006'][0]['fitment_includes']
e1418 = [x for x in cia['readings'] if x['era'] == '2014-2018'][0]['fitment_includes']
check('4.3L Vortec V6' in e9906 and '4.8L Vortec V8' in e9906 and '6.0L Vortec V8' in e9906,
      'the 1999-2006 capture names the Vortec engines')
check('4.3L EcoTec3 V6' in e1418 and '5.3L EcoTec3 V8' in e1418 and '6.2L EcoTec3 V8' in e1418,
      'the 2014-2018 capture names the EcoTec3 engines')
check('`4.3L Vortec V6, 4.8L Vortec V8, 5.3L Vortec V8, 6.0L Vortec V8`' in FLAT,
      'article quotes the 1999-2006 engine list')
check('`4.3L EcoTec3 V6, 5.3L EcoTec3 V8, 6.2L EcoTec3 V8`' in FLAT,
      'article quotes the 2014-2018 engine list')

# ---- the 2025 gap ------------------------------------------------------------
omits = [r['category'] for r in CATS if 2025 in r['readings'][0]['years_missing_from_fitment']]
check(len(omits) == d['categories_whose_default_fitment_omits_2025'],
      'capture 2025-omission count matches the array')
check(len(omits) == 17, f'all 17 default notes omit 2025, got {len(omits)}')
check(sorted(omits) == sorted(d['categories_whose_default_fitment_omits_2025_names']),
      'the named categories that omit 2025 match')
check('**2025 is not in it.**' in FLAT, 'article states 2025 is absent from the note')

# the note really does omit 2025 while enumerating 2019-2024 and 2026
line = cia['readings'][0]['fitment_years']
check(2025 not in line and 2026 in line and 2024 in line,
      f'the 2019-2026 note omits 2025 but keeps 2024 and 2026, got {line}')

# ---- the product side: 2025 is covered --------------------------------------
prods = [p for p in fit['products'] if p.get('year_start') and p.get('year_end')]
check(len(prods) == 512, f'512 fitment-labelled products, got {len(prods)}')
cov = {y: sum(1 for p in prods if p['year_start'] <= y <= p['year_end'])
       for y in range(1999, 2027)}
check({str(k): v for k, v in cov.items()} == fit['coverage_by_year'],
      'coverage_by_year reproduces from the product list')
check(cov[2025] == 98, f'98 products cover 2025, got {cov[2025]}')
check(cov[2026] == 96, f'96 products cover 2026, got {cov[2026]}')
check(cov[2025] > cov[2026], 'more products cover the omitted year than the listed one')
check(f'**{cov[2025]} cover model year 2025 and {cov[2026]} cover 2026**' in FLAT,
      'article quotes the 2025 and 2026 coverage counts')
check(f'{cov[2025]} of 512 products cover it' in FLAT,
      'article quotes the 2025 count against the 512 denominator')
check('More of them cover the year the note omits than the year it lists.' in FLAT,
      'article states the omitted year is the better-covered one')

# ---- the hand-authored markup claim ----------------------------------------
check('hand-authored' in FLAT or 'hand-auth' in FLAT,
      'article says the note is hand-authored')
check('links to year pages' in FLAT, 'article says the early years are links')
check(cia['readings'][0]['fitment_includes'].count(',') >= 6,
      'the default note is an enumerated list, not a range')

# ---- the 2-of-30 fitment cross-check ---------------------------------------
grid = cia['readings'][0]['grid']
fit_pages = {p['url']: p for p in fit['products']}
check(len(grid) == 30, f'the default era reading holds 30 product URLs, got {len(grid)}')
BY_URL = {p['url']: p for p in fit['products']}
matched = [BY_URL.get(g) for g in grid]
check(sum(1 for m in matched if m) == 30, 'all 30 grid products resolve in the fitment capture')
old = set(range(1999, 2007))
fit_9906 = len([p for p in matched if p and p.get('year_start')
                and set(range(p['year_start'], p['year_end'] + 1)) & old])
check(fit_9906 == 2, f'2 of the 30 cold air intake products fit 1999-2006, got {fit_9906}')
check(f'{fit_9906} of the {len(matched)} products shown fit a 1999-2006 truck' in FLAT,
      'article states the 2-of-30 result')
check('| **1999-2006** | **30** | **2** |' not in FLAT,
      'the two-claim is prose only in this article, not a stale table row')

# ---- the era URLs are read from the page, not derived ----------------------
check(all(x['url'].startswith('https://www.americantrucks.com/') for x in READ),
      'every reading records an absolute era URL')
check(len({x['url'] for x in READ}) == 68, 'all 68 era URLs are distinct')

# ---- honesty and provenance -------------------------------------------------
check('**We did not fit, drive or test any product here.**' in FLAT,
      'article says nothing was fitted or tested')
check('**The 98-of-512 check covers one category, not seventeen.**' in FLAT,
      'article bounds the product-side check')
check('**We read each URL once.**' in FLAT, 'article states the single-read method')
check('**This is seventeen categories, not a survey of the site.**' in FLAT,
      'article bounds the survey')
check('we make no claim about it' in FLAT, 'article declines to state intent')
check('`content/data/silverado-era-fitment-2026-12-06.json`' in FLAT,
      'article cites the era-fitment capture')
check('`content/data/count-silverado-era-fitment-2026-12-06.py`' in FLAT,
      'article cites the count script')
check('`content/data/silverado-fitment-2026-12-06.json`' in FLAT,
      'article cites the fitment capture')
check(os.path.exists(C), 'the count script exists')
check(os.path.exists(S), 'the capture exists')
for bad in ('commission', 'affiliate'):
    check(bad not in FLAT.lower(), f'no {bad} language')
check('$' not in BODY, 'no price appears in the article')

# ---- the count script reproduces the quoted figures ------------------------
import subprocess
r = subprocess.run([sys.executable, C], capture_output=True, text=True)
check(r.returncode == 0, f'the count script runs clean: {r.stderr[-300:]}')
out = r.stdout
check(f'era readings: {len(READ)}' in out, 'count script reports the era-reading total')
check(f'sibling readings (era != 2019-2026): {len(SIB)}' in out,
      'count script reports the sibling total')
check(f'same product set as the default: {same_grid}' in out,
      'count script reports the identical-grid total')
check(f'same listing counter            : {same_ctr}' in out,
      'count script reports the identical-counter total')

print()
print(f'assertions checked: {n}')
print(f'{n - len(fails)} passed, {len(fails)} failed')
sys.exit(1 if fails else 0)
