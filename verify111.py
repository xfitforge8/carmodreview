"""Verify every claim in article 111 against the rail capture.

The article's spine is the same subtraction applied to ten facet groups: add the option
counts, compare with the 832 exhaust products. Five agree and four do not, and the four
fail for four different reasons. Each term is recomputed from the capture.

Six shapes here invite a false pass, and each is guarded:

  * "five groups sum to 832" is a claim about a set, and passes if the other five are
    simply never looked at. Every group is summed and the full ten are accounted for;

  * "Loudness adds to 838" is true and misleading, so the article rests on the walk
    behind it, not the rail. The 838 cards, the 827 distinct products and the eleven
    duplicate cards are each recomputed, and the Power Packs are asserted absent from
    that walk - which is what makes the 838 a coincidence rather than the listing total;

  * the Price reconciliation is four terms that only close together: 3 shared + 2
    page-boundary duplicates = 5 surplus slots, 841 - 5 = 836 distinct. Any one term
    can drift and leave the others looking fine, so all four are pinned;

  * "the bands are adjacent, not overlapping" would be a plausible wrong claim - it was
    in an earlier draft - so the article is checked to say the measured thing: three
    products sit in two bands;

  * the zero band is a claim about a fallback, and 8 cards is also a plausible real
    result. The absent counter and the grid class are asserted with it;

  * article 109's correction is a claim about another article's text, so 109 is read.

Run: python3 verify111.py
"""
import collections
import json
import os
import re
import sys

A = 'content/articles/111-five-facets-sum-to-832.md'
DATA = 'content/data/silverado-exhaust-rail-2026-12-06.json'
LOUD = 'content/data/silverado-exhaust-loudness-2026-12-06.json'
BRAND = 'content/data/silverado-exhaust-brand-facet-2026-12-06.json'
COUNT = 'content/data/count-silverado-exhaust-rail-2026-12-06.py'
A109 = 'content/articles/109-material-filter-sums-to-836.md'

FAILED = []
CHECKED = [0]


def check(ok, what):
    CHECKED[0] += 1
    if not ok:
        FAILED.append(what)
        print(f'  FAIL  {what}')


BODY = open(A, encoding='utf-8').read()
FLAT = re.sub(r'\s+', ' ', BODY)
D = json.load(open(DATA, encoding='utf-8'))
L = json.load(open(LOUD, encoding='utf-8'))
B = json.load(open(BRAND, encoding='utf-8'))

EXHAUST = 832
LISTING = 838
PACKS = 6


def num(s):
    if s is None:
        return None
    s = str(s).replace(',', '').strip()
    return int(s) if s.isdigit() else None


def table_block(header_cell, second_header):
    """The contiguous run of table lines under a given header, as parsed rows."""
    lines = BODY.split('\n')
    for i, ln in enumerate(lines):
        if ln.startswith('|') and header_cell in ln and second_header in ln:
            start = i
            break
    else:
        return []
    out = []
    for ln in lines[start + 2:]:
        if not ln.startswith('|'):
            break
        out.append([c.strip().strip('*').strip() for c in ln.strip('|').split('|')])
    return out


# ---- the capture is complete ----------------------------------------------
check(D['captured'] == '2026-12-06', 'the capture is dated 6 December 2026')
check(D['fails'] == [] or all('$100.00 & Under' in f for f in D['fails']),
      f'the only recorded failure is the zero band, got {D["fails"]}')
check(D['listing_showing'] == 'Showing 1-30 of 838 Exhaust Systems',
      f'the listing counter reads 838, got {D["listing_showing"]!r}')
check(D['listing_cards'] == 30, 'the listing serves 30 cards')

# ---- the rail's shape -----------------------------------------------------
GROUPS = D['rail']['groups']
check(len(GROUPS) == 10, f'the rail has ten groups with counts, got {len(GROUPS)}')
check(D['rail']['facet_nodes'] == 101, f'101 facet nodes, got {D["rail"]["facet_nodes"]}')
check('Show 22 More' in D['rail']['expanders'],
      'the Brand group still carries its expander')
SUMS = {g['title']: sum(num(o['count']) for o in g['options'] if num(o['count']) is not None)
        for g in GROUPS}
check(len(SUMS) == 10, 'every group contributes a sum')

QUIET = ['Exhaust System Type', 'Exhaust Tip Finish', 'Exhaust Tubing Diameter',
         'Exhaust Tip Outlet Style', 'Exhaust Exit Location']
for n in QUIET:
    check(SUMS[n] == EXHAUST, f'{n} sums to {EXHAUST}, got {SUMS[n]}')
check(len(QUIET) == 5, 'five groups sum to the subcategory')
check(sorted(n for n, s in SUMS.items() if s == EXHAUST) == sorted(QUIET),
      f'exactly five groups sum to {EXHAUST}, got '
      f'{sorted(n for n, s in SUMS.items() if s == EXHAUST)}')

DEVIANT = {'Category': 838, 'Exhaust Material': 836, 'Exhaust Loudness': 838,
           'Brand': 1462, 'Price': 841}
for n, want in DEVIANT.items():
    check(SUMS[n] == want, f'{n} sums to {want}, got {SUMS[n]}')

# ---- the ten-group table the article prints -------------------------------
GROUPTABLE = table_block('| Facet group |', 'Sum of counts')
check(len(GROUPTABLE) == 10, f'the article tabulates all ten groups, got {len(GROUPTABLE)}')
seen = []
for row in GROUPTABLE:
    name, opts, total, delta = row[0], row[1], row[2], row[3]
    seen.append(name)
    check(name in SUMS, f'the table row {name!r} is a real group')
    if name in SUMS:
        check(int(opts) == len([o for o in
                                [g for g in GROUPS if g['title'] == name][0]['options']]),
              f'{name} option count is {opts}')
        check(int(total) == SUMS[name], f'{name} table sum is {total}, rail says {SUMS[name]}')
        want = SUMS[name] - EXHAUST
        got = int(delta.replace('+', '')) if delta.replace('+', '').lstrip('-').isdigit() else None
        check(got == want, f'{name} delta is {want:+d}, article says {delta}')
check(sorted(seen) == sorted(SUMS), f'the table names every group once, got {sorted(seen)}')

# ---- Category: a different population -------------------------------------
CAT = [num(o['count']) for o in [g for g in GROUPS if g['title'] == 'Category'][0]['options']]
check(CAT == [EXHAUST, PACKS], f'Category is {EXHAUST} + {PACKS}, got {CAT}')
check(EXHAUST + PACKS == LISTING, 'the two options reach the listing total')

PP = L['power_packs']
check(PP['showing'] == 'Showing 1-6 of 6 Exhaust Systems',
      f'the Power Packs filter announces six, got {PP["showing"]!r}')
check(len(PP['cards']) == PACKS, f'six power pack cards, got {len(PP["cards"])}')
check(PP['n'] == PACKS, f'the Power Packs read counted six cards, got {PP["n"]}')
check(PP['ready'] == 'complete', 'the Power Packs read settled')
check(PP['pending_links'] == 0, 'the Power Packs read has no pending links')
m = re.search(r'Showing (\d+)-(\d+) of ([\d,]+)', PP['showing'])
check(bool(m) and m.group(3) == '6', 'the Power Packs counter announces six, not five')
PP_URLS = {c['url'] for c in PP['cards']}
check(len(PP_URLS) == PACKS, 'the six power packs are six distinct products')

# ---- Loudness: 838 cards, 827 distinct, no power packs --------------------
LOUDC = {g['title']: {o['name']: num(o['count']) for o in g['options']} for g in GROUPS}
check(LOUDC['Exhaust Loudness'] == {'Moderate': 553, 'Aggressive': 186, 'Mild': 99},
      f'the loudness counts are 553/186/99, got {LOUDC["Exhaust Loudness"]}')
check(sum(LOUDC['Exhaust Loudness'].values()) == 838, 'the loudness counts add to 838')

WALK = {}
ALLURLS = []
for key, name in (('moderate_pages', 'Moderate'), ('aggressive_pages', 'Aggressive'),
                  ('mild_pages', 'Mild')):
    cards = [c for p in L[key] for c in p['cards']]
    urls = [c['url'] for c in cards]
    check(len(cards) == LOUDC['Exhaust Loudness'][name],
          f'the {name} walk serves {LOUDC["Exhaust Loudness"][name]} cards, got {len(cards)}')
    WALK[name] = (len(cards), len(set(urls)))
    ALLURLS += urls

check(sum(v[0] for v in WALK.values()) == 838,
      f'the three walks total 838 cards, got {sum(v[0] for v in WALK.values())}')
check(len(set(ALLURLS)) == 827,
      f'those 838 cards are 827 distinct products, got {len(set(ALLURLS))}')
check(838 - len(set(ALLURLS)) == 11,
      f'eleven cards are duplicates, got {838 - len(set(ALLURLS))}')
check(WALK['Moderate'] == (553, 549), f'Moderate is 553/549, got {WALK["Moderate"]}')
check(WALK['Aggressive'] == (186, 185), f'Aggressive is 186/185, got {WALK["Aggressive"]}')
check(WALK['Mild'] == (99, 99), f'Mild is 99/99, got {WALK["Mild"]}')
# the claim that makes the 838 a coincidence
check(not (PP_URLS & set(ALLURLS)),
      'no power pack appears in the loudness walk, which is what makes 838 a coincidence')
check(EXHAUST - len(set(ALLURLS)) == 5,
      f'five exhaust products are outside the loudness walk, got '
      f'{EXHAUST - len(set(ALLURLS))}')

# ---- Price: 841 cards, 836 distinct, resolved to five slots ---------------
PRICE_OPTS = [(o['name'], num(o['count'])) for o in
              [g for g in GROUPS if g['title'] == 'Price'][0]['options']]
check(len(PRICE_OPTS) == 8, f'eight price bands, got {len(PRICE_OPTS)}')
check(PRICE_OPTS[0] == ('$100.00 & Under', 0), f'the zero band leads, got {PRICE_OPTS[0]}')
NONZERO = [(n, c) for n, c in PRICE_OPTS if c > 0]
check(len(NONZERO) == 7, f'seven non-empty bands, got {len(NONZERO)}')
check(sum(c for _, c in NONZERO) == 841, f'the bands sum to 841, got '
                                          f'{sum(c for _, c in NONZERO)}')

for name, count in NONZERO:
    w = D['walks']['Price:' + name]
    got = sum(p['n'] for p in w['pages'])
    check(got == count, f'{name} serves {count} cards, got {got}')
    check(w['total'] == count, f'{name} announces {count}, got {w["total"]}')
    check(w['expected'] == count, f'{name} was gated on its rail count')
    for p in w['pages']:
        check(p['n'] > 0, f'{name} page {p["page"]} is not empty')
    if w['pages']:
        check(w['pages'][0]['showing'].startswith('Showing 1-'),
              f'{name} first page carries a counter, got {w["pages"][0]["showing"]!r}')

PO = D['price_overlap']
check(PO['total_cards'] == 841, f'the price walk totals 841 cards, got {PO["total_cards"]}')
check(PO['union'] == 836, f'those cards are 836 distinct products, got {PO["union"]}')
check(PO['total_cards'] - PO['union'] == 5,
      f'five surplus slots, got {PO["total_cards"] - PO["union"]}')

SHARED = PO['pairs']
check(len(SHARED) == 1, f'exactly one pair of bands shares products, got {len(SHARED)}')
check(SHARED[0]['a'] == '$750.00 - $1,000.00', f'the lower band is 750-1000, got {SHARED[0]["a"]}')
check(SHARED[0]['b'] == '$1,000.00 - $1,500.00', f'the upper band is 1000-1500, got '
                                                 f'{SHARED[0]["b"]}')
check(SHARED[0]['n'] == 3, f'three products sit in both bands, got {SHARED[0]["n"]}')
check(all('Mach Force' in u or 'mach-force' in u for u in SHARED[0]['urls']),
      'the three shared products are all AFE Mach Force XP systems')
DUPES = {k: v for k, v in PO['dupe_within'].items() if v}
check(set(DUPES) == {'$1,000.00 - $1,500.00', '$1,500.00 & Up'},
      f'two bands hold a page-boundary duplicate, got {sorted(DUPES)}')
check(sum(len(v) for v in DUPES.values()) == 2,
      f'two page-boundary duplicates in total, got {sum(len(v) for v in DUPES.values())}')
# Each named duplicate must really be duplicated inside its own band. A count check
# alone lets a substitution through: swap the url for a made-up one and the band still
# holds exactly one entry. So every recorded duplicate is looked up in the walk.
for band, urls in sorted(DUPES.items()):
    w = D['walks']['Price:' + band]
    served = [c['url'] for p in w['pages'] for c in p['cards']]
    for u in urls:
        check(u in served, f'the recorded duplicate {u[-40:]} is served by {band}')
        check(served.count(u) == 2,
              f'{u[-40:]} is served exactly twice inside {band}, got {served.count(u)}')
    check(len(served) - len(set(served)) == len(urls),
          f'{band} has {len(urls)} duplicated cards, got {len(served) - len(set(served))}')
# the shared trio must be real members of both bands too
for u in SHARED[0]['urls']:
    for band in (SHARED[0]['a'], SHARED[0]['b']):
        w = D['walks']['Price:' + band]
        served = [c['url'] for p in w['pages'] for c in p['cards']]
        check(u in served, f'the shared product {u[-40:]} is served by {band}')
check(SHARED[0]['n'] + sum(len(v) for v in DUPES.values()) == 5,
      'three shared plus two duplicated is the five surplus slots')
check(LISTING - PO['union'] == 2,
      f'two products are in no price band, got {LISTING - PO["union"]}')

# ---- the walk internals are not just totals ------------------------------
# A page can lose a card and still sum to the same total if a check only reads the
# counter, so the per-page card count is compared with the page it claims to be.
for name, count in NONZERO:
    w = D['walks']['Price:' + name]
    running = 0
    for p in w['pages']:
        running += p['n']
        check(p['n'] <= 30, f'{name} page {p["page"]} does not exceed a page of 30')
        m = re.search(r'Showing (\d+)-(\d+) of ([\d,]+)', p['showing'] or '')
        check(bool(m), f'{name} page {p["page"]} carries a parsed counter')
        if m:
            lo, hi, tot = (int(m.group(1)), int(m.group(2)),
                           int(m.group(3).replace(',', '')))
            check(hi - lo + 1 == p['n'],
                  f'{name} page {p["page"]} announces {hi - lo + 1} and serves {p["n"]}')
            check(tot == count, f'{name} page {p["page"]} announces {tot}, rail says {count}')
    check(running == count, f'{name} pages add to {count}, got {running}')

# the loudness walk is the same shape and needs the same check, because the article
# quotes its 838 and its 827 and a lost card would move both
LOUDTOT = {}
for key, name in (('moderate_pages', 'Moderate'), ('aggressive_pages', 'Aggressive'),
                  ('mild_pages', 'Mild')):
    running = 0
    for idx, p in enumerate(L[key], start=1):
        running += len(p['cards'])
        check(p.get('ready') == 'complete', f'{name} page {idx} settled')
        check(p.get('pending_links') == 0, f'{name} page {idx} has no pending links')
        check(p['n'] == len(p['cards']),
              f'{name} page {idx} records {p["n"]} and holds {len(p["cards"])} cards')
        check(len(p['cards']) <= 30, f'{name} page {idx} does not exceed 30 cards')
        m = re.search(r'Showing (\d+)-(\d+) of ([\d,]+)', p['showing'] or '')
        check(bool(m), f'{name} page {idx} carries a parsed counter')
        if m:
            lo, hi, tot = (int(m.group(1)), int(m.group(2)),
                           int(m.group(3).replace(',', '')))
            check(hi - lo + 1 == len(p['cards']),
                  f'{name} page {idx} announces {hi - lo + 1} and serves '
                  f'{len(p["cards"])}')
            check(tot == LOUDC['Exhaust Loudness'][name],
                  f'{name} page {idx} announces {tot}, rail says '
                  f'{LOUDC["Exhaust Loudness"][name]}')
            check(lo == running - len(p['cards']) + 1,
                  f'{name} page {idx} is announced at the position it holds, got {lo}')
    check(running == LOUDC['Exhaust Loudness'][name],
          f'{name} pages add to {LOUDC["Exhaust Loudness"][name]}, got {running}')
    LOUDTOT[name] = running

# the eleven duplicate cards are counted from the page data, not asserted as a figure
DUPECARDS = [u for u, n in collections.Counter(ALLURLS).items() if n > 1]
check(len(DUPECARDS) == 11, f'eleven distinct card urls are duplicated, got {len(DUPECARDS)}')
check(sum(collections.Counter(ALLURLS)[u] - 1 for u in DUPECARDS) == 11,
      'the eleven duplicated urls account for eleven extra cards')
check(len(ALLURLS) - len(set(ALLURLS)) == 11, '838 cards and 827 distinct agree on eleven')

# ---- the prose states the two quantities the reconciliation rests on -----
check('Two products in the category land in no' in FLAT,
      'the article states that two products are in no price band')
check(LISTING - PO['union'] == 2,
      f'the two unpriced products are real, got {LISTING - PO["union"]}')
check('The bands overlap at their' in FLAT and
      'boundaries exactly where the notation says they do' in FLAT,
      'the article states the measured overlap rather than denying it')
check('they do not overlap' not in FLAT.lower() and
      'do not overlap anywhere' not in FLAT.lower(),
      'the article does not claim the bands are disjoint')

# ---- the four figures the prose quotes, each pinned where it is written ----
# These are the numbers the article states in words rather than in a table, so a table
# check cannot see them and they need their own assertions against the capture.
check('eleven cards are the same product' in FLAT,
      'the article states eleven duplicate cards')
check(len(DUPECARDS) == 11,
      f'eleven duplicated urls back that claim, got {len(DUPECARDS)}')
check('five exhaust products are simply not' in FLAT,
      'the article states five exhaust products outside the loudness walk')
check(EXHAUST - len(set(ALLURLS)) == 5,
      f'five is the real shortfall, got {EXHAUST - len(set(ALLURLS))}')
check('**Three products are in two bands at once.**' in FLAT,
      'the article states three shared products')
check(SHARED[0]['n'] == 3, f'three is the real share, got {SHARED[0]["n"]}')
check('**Two products are served twice inside a single band**' in FLAT,
      'the article states two page-boundary duplicates')
check(sum(len(v) for v in DUPES.values()) == 2,
      f'two is the real duplicate count, got {sum(len(v) for v in DUPES.values())}')
check('Two products in the category land in no price band at all' in FLAT or
      'Two products in the category land in no' in FLAT,
      'the article states the two unpriced products in words')
# and the per-band duplicate detail the article names is real
check('AFE' in FLAT and 'Vulcan' in FLAT and 'Gemini XV' in FLAT,
      'the article names the two duplicated products')
GEMINI = [u for v in DUPES.values() for u in v if 'gemini-xv' in u.lower()]
check(len(GEMINI) == 1, f'the Gemini XV really is a duplicated card, got {len(GEMINI)}')
VULCAN = [u for v in DUPES.values() for u in v if 'vulcan' in u.lower()]
check(len(VULCAN) == 1, f'the Vulcan really is a duplicated card, got {len(VULCAN)}')
check(any('gemini-xv' in u.lower() for u in ALLURLS +
          [x for v in PO['dupe_within'].values() for x in v]),
      'the Gemini XV is a real product in the capture')

# ---- the zero band is a fallback grid -------------------------------------
ZB = D['zero_band']
check(ZB['option'] == '$100.00 & Under', 'the zero band is the $100-and-under band')
check(ZB['showing'] == '', f'the zero band serves no counter, got {ZB["showing"]!r}')
check(ZB['cards'] == 8, f'the zero band serves eight cards, got {ZB["cards"]}')
check(ZB['grids'] == 1 and ZB['grid_cls'] == 'col_9 image_grid results',
      'the zero band renders one grid with the real result-grid class')
check(ZB['ready'] == 'complete' and ZB['pending_links'] == 0,
      'the zero band page settled')
check(len(ZB['card_urls']) == 8, 'eight card urls were recorded')
# the same eight cards an unrecognised brand returns
FB_BRAND = [c['url'] for c in B['probes']['unlisted_TOTALFLOW']['cards']]
check(ZB['card_urls'] == FB_BRAND,
      'the zero band and an unknown brand serve the identical fallback cards')
check(len(set(ZB['card_urls'])) == 8, 'the eight fallback cards are distinct')

# ---- the article's price table -------------------------------------------
PTABLE = table_block('| Price band |', 'Cards served')
check(len(PTABLE) == 9, f'the price table has eight bands and a Sum, got {len(PTABLE)}')
for row in PTABLE[:-1]:
    name, railc, served = row[0], row[1], row[2]
    real = dict(PRICE_OPTS).get(name)
    check(real is not None, f'the price table row {name!r} is a real band')
    if real is not None:
        check(int(railc) == real, f'{name} rail count is {real}, table says {railc}')
    if name == '$100.00 & Under':
        check('fallback' in served, f'the zero band is marked a fallback, got {served!r}')
    else:
        check(int(served) == real, f'{name} served {served}, rail says {real}')
check(PTABLE[-1][0] == 'Sum' and int(PTABLE[-1][1]) == 841 and int(PTABLE[-1][2]) == 841,
      f'the price table closes on 841/841, got {PTABLE[-1]}')

# ---- the loudness table the article prints --------------------------------
LTABLE = table_block('| Loudness option |', 'Distinct products')
check(len(LTABLE) == 4, f'the loudness table is three options and a Sum, got {len(LTABLE)}')
for row in LTABLE[:-1]:
    name, railc, served, distinct = row[0], row[1], row[2], row[3]
    check(int(railc) == LOUDC['Exhaust Loudness'][name],
          f'{name} rail count is {LOUDC["Exhaust Loudness"][name]}, table says {railc}')
    check((int(served), int(distinct)) == WALK[name],
          f'{name} table says {served}/{distinct}, capture says {WALK[name]}')
check(LTABLE[-1] == ['Sum', '838', '838', '827'],
      f'the loudness table closes on 838/838/827, got {LTABLE[-1]}')

# ---- the prose figures the article rests on -------------------------------
for frag in ('832', '838', '836', '841', '827', '1462', '101', '11'):
    check(frag in FLAT, f'the article states the figure {frag}')
check('Three products are in two bands at once' in FLAT,
      'the article states the measured boundary overlap')
check('Mach Force XP' in FLAT, 'the article names the products shared across the boundary')
check('two products are served twice inside a single band' in FLAT.lower() or
      'Two products are served twice inside a single band' in FLAT,
      'the article states the two page-boundary duplicates')
check('Two products in the category land in no price band at all' in FLAT,
      'the article states the two unpriced products')
check('identical, card for card' in FLAT,
      'the article states that the fallback grid is the same one')
check('one is a different' in FLAT and 'coincidence' in FLAT,
      'the verdict distinguishes the four causes')
check('ten facet groups' in FLAT, 'the article says ten groups, not nine')
check('ten headings' in FLAT, 'the article counts ten headings')
check('nine facet groups' not in FLAT, 'no stale nine-group claim survives')
check('eleven headings' not in FLAT, 'no stale eleven-heading claim survives')

# ---- the correction to article 109 is real --------------------------------
check(os.path.exists(A109), 'article 109 exists')
A109T = re.sub(r'\s+', ' ', open(A109, encoding='utf-8').read())
# 109 must now state the measured figure, not the inherited one. The old phrase is
# allowed to survive only inside the correction note that quotes it.
check('five exhaust facet groups each add up to 832' in A109T,
      'article 109 now states the measured five-facet figure')
check('the other five exhaust facet groups report' in A109T,
      'article 109 verdict now says five, not seven')
check(A109T.count('seven exhaust facets each add up to 832') == 1,
      'the seven-facet phrase survives only once, inside the correction note')
check('Correction, 6 December 2026.' in A109T,
      'article 109 carries the correction note')
check('silverado-exhaust-rail-2026-12-06.json' in A109T,
      'article 109 cites the rail read that corrected it')
check('five exhaust facet groups sum to 832' in FLAT,
      'the correction states what the measurement found')
check('## Correction to article 109' in BODY, 'the correction is a named section')

# ---- honesty and provenance -----------------------------------------------
check('We did not fit, drive or listen' in FLAT,
      'the article discloses that nothing was fitted or driven')
check('This is one category, not the site' in FLAT,
      'the article bounds the finding to one category')
check('we make no claim about it' in FLAT,
      'the article declines to claim intent')
check('reconciled, not audited' in FLAT, 'the article bounds what reconciliation means')
check('commission' not in FLAT.lower(), 'no commission language appears')
check('affiliate' not in FLAT.lower(), 'no affiliate language appears')
check('we earn' not in FLAT.lower(), 'no earnings language appears')
check('`content/data/silverado-exhaust-rail-2026-12-06.json`' in FLAT,
      'the article cites the rail capture')
check('`content/data/silverado-exhaust-loudness-2026-12-06.json`' in FLAT,
      'the article cites the loudness capture')
check('`content/data/count-silverado-exhaust-rail-2026-12-06.py`' in FLAT,
      'the article cites the count script')
for p in (DATA, LOUD, COUNT):
    check(os.path.exists(p), f'the cited file {p} exists')
check(FLAT.count('6 December 2026') >= 3,
      f'the read date is stated where it belongs, got {FLAT.count("6 December 2026")}')

# ---- metadata --------------------------------------------------------------
check('status: published' in BODY, 'the article is published')
check('slug: five-facets-sum-to-832' in BODY, 'the slug is fixed')
check('vehicle: truck' in BODY, 'the vehicle axis is truck')
check('category: Exhaust' in BODY, 'the category axis is Exhaust')
check('published: 2026-12-06' in BODY, 'the published date is 6 December 2026')

# ---- report ---------------------------------------------------------------
print()
print(f'assertions checked: {CHECKED[0]}')
print(f'{CHECKED[0] - len(FAILED)} passed, {len(FAILED)} failed')
if FAILED:
    print()
    for f in FAILED:
        print(f'  FAILED: {f}')
    sys.exit(1)
sys.exit(0)
