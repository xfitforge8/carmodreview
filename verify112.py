"""Verify article 112 - the same URL returns different products each load.

The article's shape invites specific blind spots, and the verifier has to cover each:

  * "every read is internally clean" and "the reads disagree" are opposite-sounding
    claims that must BOTH be true. A verifier that only checks disagreement would pass
    an article built on broken pages; one that only checks cleanliness would pass an
    article whose whole point had quietly vanished.

  * "six of twelve" is a count over a grid. Every cell is checked against the capture,
    not just the total, because a total of six is reachable by several wrong grids.

  * "the same products move" is a set claim about adjacent pages. It is checked by
    name on both sides - what leaves and what arrives - so a plausible rewrite of that
    paragraph fails.

  * "832 cards over 825 distinct" comes from a different walk than the one captured
    here. It is checked as arithmetic and checked to be stated as a property of the
    walk, not of the category.

Run: python3 verify112.py
"""
import json
import os
import re
import sys

A = 'content/articles/112-same-url-different-products.md'
D = 'content/data/silverado-exhaust-listing-stability-2026-12-06.json'
C = 'content/data/count-silverado-exhaust-listing-stability-2026-12-06.py'

PAGES = [18, 19, 22, 23]
CARD_N = 30

FAILS = []
N = 0


def check(cond, msg):
    global N
    N += 1
    if not cond:
        FAILS.append(msg)


for p in (A, D, C):
    check(os.path.exists(p), f'{p} exists')
if FAILS:
    print('\n'.join(FAILS))
    sys.exit(1)

RAW = open(A, encoding='utf-8').read()
BODY = RAW.split('---', 2)[2]
FLAT = re.sub(r'\s+', ' ', BODY)
DD = json.load(open(D, encoding='utf-8'))

# ---- metadata --------------------------------------------------------------
check(re.search(r'^status: published$', RAW, re.M), 'the article is published')
check(re.search(r'^vehicle: truck$', RAW, re.M), 'vehicle is truck')
check(re.search(r'^category: Exhaust$', RAW, re.M), 'category is Exhaust')
check(re.search(r'^slug: same-url-different-products$', RAW, re.M), 'slug is set')
check('2026-12-06' in RAW, 'the read date is stated')
check('**6 December 2026**' in BODY, 'the read date appears in the prose, bolded')
check('5 December 2026' not in FLAT, 'no drift to 5 December survives')

# ---- the capture: sixteen reads, each internally clean ---------------------
READS = 0
for pg in PAGES:
    check(str(pg) in DD, f'page {pg} is in the capture')
    if str(pg) not in DD:
        continue
    reads = DD[str(pg)]
    check(len(reads) == 4, f'page {pg} has four reads, got {len(reads)}')
    for i, urls in enumerate(reads, start=1):
        READS += 1
        check(len(urls) == CARD_N,
              f'p{pg} read{i} serves {CARD_N} cards, got {len(urls)}')
        check(len(set(urls)) == CARD_N,
              f'p{pg} read{i} has no product twice on the page')
        check(all(u and u.startswith('http') for u in urls),
              f'p{pg} read{i} has resolved product links')
check(READS == 16, f'the capture holds sixteen reads, got {READS}')
check(f'{READS} reads' in FLAT or 'sixteen reads' in FLAT,
      f'the article states the {READS}-read total')
check('fifteen reads' not in FLAT, 'no stale fifteen-read claim survives')
check('sixteen reads in total' in FLAT,
      'the sixteen-read total is stated as a total')
check('six of the twelve' in FLAT.lower() or 'Six of the twelve' in FLAT,
      'the article states six of twelve repeat reads differed')

# ---- the disagreement, cell by cell ---------------------------------------
OVERLAP = {}
CHANGED = 0
COMPARISONS = 0
for pg in PAGES:
    readings = DD[str(pg)]
    base = set(readings[0])
    OVERLAP[pg] = []
    for i, urls in enumerate(readings[1:], start=2):
        COMPARISONS += 1
        ov = len(base & set(urls))
        OVERLAP[pg].append(ov)
        if ov != CARD_N:
            CHANGED += 1
check(COMPARISONS == 12, f'twelve comparisons, got {COMPARISONS}')
check(CHANGED == 6, f'six of twelve reads differed, measured {CHANGED}')
LOW = min(ov for v in OVERLAP.values() for ov in v)
check(LOW == 25, f'the lowest overlap measured is 25 of 30, got {LOW}')
check(f'as low as {LOW} of 30' in FLAT,
      f'the prose states the measured minimum overlap of {LOW}')

# the printed table: three cells per row, each one of the measured values
TABLE = {}
for ln in BODY.split('\n'):
    m = re.match(r'\|\s*(\d\d)\s*\|\s*(.*?)\s*\|\s*$', ln)
    if m and int(m.group(1)) in PAGES:
        TABLE[int(m.group(1))] = m.group(2).split('|')
check(len(TABLE) == 4, f'the table has four data rows, got {len(TABLE)}')

def cell_ov(cell):
    m = re.search(r'(\d+) of 30', cell)
    return int(m.group(1)) if m else None

for pg in PAGES:
    check(pg in TABLE, f'the table has a row for page {pg}')
    if pg not in TABLE:
        continue
    cells = TABLE[pg]
    check(len(cells) == 3, f'p{pg} row has three cells, got {len(cells)}')
    got = [cell_ov(c) for c in cells]
    check(got == OVERLAP[pg],
          f'p{pg} table row matches the capture: {got} vs {OVERLAP[pg]}')

# every bolded cell in the table is a real change, every plain one a match
for pg in PAGES:
    cells = TABLE.get(pg, [])
    for cell, ov in zip(cells, OVERLAP.get(pg, [])):
        is_bold = '**' in cell
        check(is_bold == (ov != CARD_N),
              f'p{pg} cell "{cell}" bold exactly when the set changed')

# ---- what moves: named products, both directions -------------------------
def diff(pg, a, b):
    A, B = set(DD[str(pg)][a]), set(DD[str(pg)][b])
    return A - B, B - A


l18, g18 = diff(18, 0, 2)
l19, g19 = diff(19, 0, 2)
check(len(l18) == 3 and len(g18) == 3, 'p18 27-state loses three and gains three')
check(len(l19) == 3 and len(g19) == 3, 'p19 27-state loses three and gains three')

LOST = ' '.join(u.lower() for u in (l18 | l19))
GAIN = ' '.join(u.lower() for u in (g18 | g19))
check('brexhaust' in LOST, 'BRExhaust is among the products that leave p18/p19')
check('jba' in LOST, 'JBA is among the products that leave p18/p19')
check('mpi' in LOST, 'MPI is among the products that leave p18/p19')
check('hvs' in GAIN, 'HVS is among the products that arrive at p18/p19')
check('gemini-xv' in GAIN, 'AFE Gemini XV is among the products that arrive')
check('s-type' in GAIN, 'Borla S-Type is among the products that arrive')

# The article names these products in bold, with their full family name. Asserting the
# bolded string (not a substring anywhere in the prose) is what makes renaming one fail.
for full, msg in [
    ('**BRExhaust Direct-Fit Single**', 'the article names the BRExhaust Direct-Fit Single'),
    ('**JBA Single**', 'the article names the JBA Single'),
    ('**MPI Performance Series Dual**', 'the article names the MPI Performance Series Dual'),
    ('**HVS 2.50-Inch Stainless Dual**', 'the article names the HVS 2.50-Inch Stainless Dual'),
    ('**AFE Gemini XV**', 'the article names the AFE Gemini XV'),
    ('**Borla S-Type Dual**', 'the article names the Borla S-Type Dual'),
]:
    check(full in BODY, msg)

l22, g22 = diff(22, 0, 1)
l23, g23 = diff(23, 0, 2)
check(len(l22) == 5 and len(g22) == 5, 'p22 25-state loses five and gains five')
check(len(l23) == 5 and len(g23) == 5, 'p23 25-state loses five and gains five')
check(all('hvs' in u.lower() for u in l22), 'p22 25-state loses only HVS systems')
check(any('mpi' in u.lower() for u in g22), 'p22 25-state gains MPI systems')
check(any('ppe' in u.lower() for u in g22), 'p22 25-state gains PPE systems')
check('four MPI/PPE' in FLAT,
      'the article states how many MPI/PPE systems arrive at p22')
check(len(l22) == 5, f'the article claims five HVS products leave p22, measured {len(l22)}')
check('loses five' in FLAT, 'the prose says five HVS systems leave')
check('loses four' not in FLAT, 'no stale four-loss claim survives')

# ---- the earlier walk the article cites ----------------------------------
# the first full walk: 832 cards, 825 distinct, 7 products served twice
FIRST_CARDS, FIRST_DISTINCT = 832, 825
check(FIRST_CARDS - FIRST_DISTINCT == 7, 'seven double-served products')
check(f'**{FIRST_CARDS} cards covering only {FIRST_DISTINCT} distinct products**' in BODY,
      f'the article states {FIRST_CARDS} cards over {FIRST_DISTINCT} distinct')
check('**832 cards covering only 826' not in BODY, 'the 825 is not stated as 826')
check('seven products served twice' in FLAT, 'the article explains the seven')
check('stable at 832' in FLAT, 'the total is stated as stable at 832')
check('stable at 831' not in FLAT, 'no stale 831 total survives')

# and it must be attributed to the walk, not to the category
check('It is a property of walking it' in FLAT,
      'the article says the 825 is a property of walking, not of the category')
check('That 825 is not a property of the category' in FLAT,
      'the article explicitly disclaims the 825 as a category property')

# ---- the honest bounds ----------------------------------------------------
for phrase, msg in [
    ('We did not fit, drive or listen', 'the article discloses nothing was fitted'),
    ('We read four pages, not 28', 'the article bounds its page coverage'),
    ('Sixteen reads is a small sample', 'the article bounds its sample size'),
    ('This is one listing', 'the article bounds the finding to one listing'),
    ('We did not measure what a shopper sees',
     'the article declines to claim what a human would see'),
    ('we do not guess at them', 'the article declines to allege a cause'),
]:
    check(phrase in FLAT, msg)

for word in ('commission', 'affiliate', 'we earn'):
    check(word not in FLAT.lower(), f'no {word} language appears')

# ---- it must not overclaim -----------------------------------------------
check('does not invalidate' in FLAT,
      'the article distinguishes what it does and does not invalidate')
check('It does not invalidate a count read from a single page' in FLAT,
      'the article protects the single-page counter')
check('**Trust the counter, not the pages.**' in BODY,
      'the article tells the reader to trust the counter, not the pages')
check('Distrust the counter' not in FLAT,
      'the article does not tell the reader to distrust the counter')
check('It does not invalidate the filter rail' in FLAT,
      'the article protects the filter rail')
check('did not test it' in FLAT,
      'the article admits the rail result sets were not tested for stability')

# ---- provenance: both files are cited by exact path ----------------------
check('`content/data/silverado-exhaust-listing-stability-2026-12-06.json`' in BODY,
      'the article cites the stability capture by exact path')
check('`content/data/count-silverado-exhaust-listing-stability-2026-12-06.py`' in BODY,
      'the article cites the count script by exact path')

print()
print(f'assertions checked: {N}')
print(f'{N - len(FAILS)} passed, {len(FAILS)} failed')
if FAILS:
    for f in FAILS:
        print('  FAIL', f)
    sys.exit(1)
