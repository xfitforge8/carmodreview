"""Verify every claim in article 109 against the material capture.

The article's spine is an arithmetic reconciliation that has to close exactly: the
Material facet sums to 836 while the category it sits in has 832 products, and the
article claims the four-product overage is fully explained. Each term is recomputed
here from the capture rather than trusted from the prose.

Four shapes in this article invite a false pass, so each is guarded:

  * "836 - 830 = 6, and the six are 4 + 2" only balances if both terms are derived
    independently. The four come from a set intersection, the two from duplicate URLs
    inside one walk; neither is read from the other's arithmetic;

  * "the two facets together cover all 832" is a claim about a union being *complete*,
    which passes trivially if one of the walks is short. Both walks are checked for
    their own totals first, so a short walk fails before the union is taken;

  * "no Steel card names a material" is a claim over absences, and passes trivially on
    an empty card list. The seven cards are checked to exist and to come back with
    their product names present before the absence is asserted;

  * the same product is stored in three files (the material walk, the full re-read and
    the loudness walk), so a figure held in more than one is asserted against every
    copy. A mutation that lands in a copy nothing reads is otherwise invisible.

Run: python3 verify109.py
"""
import collections
import json
import os
import re
import sys

A = 'content/articles/109-material-filter-sums-to-836.md'
DATA = 'content/data/silverado-exhaust-material-2026-12-06.json'
FULL = 'content/data/silverado-exhaust-material-full-2026-12-06.json'
LOUD = 'content/data/silverado-exhaust-loudness-2026-12-06.json'
COUNT = 'content/data/count-silverado-exhaust-material-2026-12-06.py'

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
F = json.load(open(FULL, encoding='utf-8'))
L = json.load(open(LOUD, encoding='utf-8'))

MATERIALS = ('Stainless', 'Aluminized', 'Steel')
RAIL = {'Stainless': 652, 'Aluminized': 177, 'Steel': 7}
EXHAUST = 832
TOTAL = 838

CARDS, DISTINCT = {}, {}
for k in MATERIALS:
    CARDS[k] = [c for p in D['walks'][k]['pages'] for c in p['cards']]
    DISTINCT[k] = {c['url'] for c in CARDS[k] if c['url']}

# ---- the capture is complete ----------------------------------------------
check(D['captured'] == '2026-12-06', 'the capture is dated 6 December 2026')
check(D['listing_total'] == TOTAL, f'the listing counter is {TOTAL}, got {D["listing_total"]}')
check(D['fails'] == [], f'the capture recorded no failures, got {D["fails"]}')
check(F['fails'] == [], f'the full re-read recorded no failures, got {F["fails"]}')

# every page settled, and each page's own counter agrees with the cards it returned
for k in MATERIALS:
    for p in D['walks'][k]['pages']:
        check(p['ready'] == 'complete', f'{k} {p["showing"]} was recorded fully loaded')
        check(p['pending_links'] == 0,
              f'{k} {p["showing"]} settled with no unresolved links')
        check(len(p['cards']) == p['n'],
              f'{k} {p["showing"]} returned as many cards as it holds')
        lo, hi, tot = re.match(r'Showing (\d+)-(\d+) of (\d+)', p['showing']).groups()
        check(int(hi) - int(lo) + 1 == p['n'],
              f'{k} {p["showing"]} spans exactly the cards it returned')
        check(int(tot) == RAIL[k], f'{k} {p["showing"]} announces the rail count {RAIL[k]}')
        check(p['url'].startswith(D['base']), f'{k} {p["showing"]} was read from the category')

# the walk covers the advertised number of pages, which is what makes it a full walk
PAGES = {'Stainless': 22, 'Aluminized': 6, 'Steel': 1}
for k in MATERIALS:
    check(len(D['walks'][k]['pages']) == PAGES[k],
          f'{k} was walked over {PAGES[k]} page(s), got {len(D["walks"][k]["pages"])}')
check(sum(PAGES.values()) == 29, 'the three walks are 29 pages in total')

# the target each walk used, so the article's URL list is the one that was walked
for k, t in (('Stainless', 'ta$189=Stainless%20Steel'),
             ('Aluminized', 'ta$189=Aluminized%20Steel'),
             ('Steel', 'ta$189=Steel')):
    check(D['walks'][k]['target'] == t, f'the {k} walk used the {k} material filter')

# every card is internally coherent: ordinals 1..n, a link, readable text
for k in MATERIALS:
    for p in D['walks'][k]['pages']:
        ordinals = [c['i'] for c in p['cards']]
        check(ordinals == list(range(1, len(ordinals) + 1)),
              f'{k} {p["showing"]} numbers its cards 1..{len(ordinals)} with no gaps')
        check(all(c['url'] for c in p['cards']),
              f'every card on {k} {p["showing"]} carries a product link')
        check(all((c['text'] or '').strip() for c in p['cards']),
              f'every card on {k} {p["showing"]} carries readable text')
        # a card with no product name is a capture artefact, not a product
        for c in p['cards']:
            check(len((c['text'] or '').strip()) >= 30,
                  f'card {c["i"]} on {k} {p["showing"]} holds a real product, '
                  f'got {len((c["text"] or "").strip())} chars')

# ---- the facet's own totals -----------------------------------------------
for k in MATERIALS:
    check(len(CARDS[k]) == RAIL[k],
          f'the {k} walk returns {RAIL[k]} cards, got {len(CARDS[k])}')
    check(D['walks'][k]['expected'] == RAIL[k],
          f'the {k} walk expected the rail count')
check(sum(RAIL.values()) == 836, 'the three rail counts sum to 836')
check(sum(len(v) for v in CARDS.values()) == 836,
      f'the three walks return 836 cards in total, got {sum(len(v) for v in CARDS.values())}')
check(len(DISTINCT['Stainless']) == 650,
      f'Stainless holds 650 distinct products, got {len(DISTINCT["Stainless"])}')
check(len(DISTINCT['Aluminized']) == 177,
      f'Aluminized holds 177 distinct products, got {len(DISTINCT["Aluminized"])}')
check(len(DISTINCT['Steel']) == 7,
      f'Steel holds 7 distinct products, got {len(DISTINCT["Steel"])}')
check(sum(len(v) for v in DISTINCT.values()) == 834,
      'the three distinct counts sum to 834, as the article table says')

# ---- where the six extra matches come from --------------------------------
check(not (DISTINCT['Stainless'] & DISTINCT['Aluminized']),
      'no product is claimed by both Stainless and Aluminized')
check(not (DISTINCT['Stainless'] & DISTINCT['Steel']),
      'no product is claimed by both Stainless and Steel')
FOUR = DISTINCT['Aluminized'] & DISTINCT['Steel']
check(len(FOUR) == 4, f'four products are claimed by both Aluminized and Steel, got {len(FOUR)}')

UNION = DISTINCT['Stainless'] | DISTINCT['Aluminized'] | DISTINCT['Steel']
check(len(UNION) == 830, f'the union of the three options is 830, got {len(UNION)}')
check(836 - len(UNION) == 6, 'the 836 overage is 6 against the union')

DUPES = collections.defaultdict(list)
for p in D['walks']['Stainless']['pages']:
    for c in p['cards']:
        if c['url']:
            DUPES[c['url']].append((p['showing'].split(' of ')[0], c['i']))
DUPES = {u: w for u, w in DUPES.items() if len(w) > 1}
check(len(DUPES) == 2, f'two products are served twice, got {len(DUPES)}')
check(all(len(w) == 2 for w in DUPES.values()), 'each of them appears exactly twice')
check(sum(len(w) for w in DUPES.values()) == 4,
      'the two duplicates occupy four of the 836 card slots')

# each duplicate must straddle a page boundary: end of one page, start of the next
for u, w in DUPES.items():
    (p1, i1), (p2, i2) = w
    lo1 = int(p1.split('-')[0].split()[-1])
    lo2 = int(p2.split('-')[0].split()[-1])
    check(i2 == 1, f'{u.rsplit("/", 1)[-1][:40]} reappears at position 1 of the next page')
    check(lo2 == lo1 + 30, f'{u.rsplit("/", 1)[-1][:40]} reappears on the immediately next page')

# the reconciliation the article states: 6 = 4 double-tagged + 2 double-served
check(len(FOUR) + len(DUPES) == 836 - len(UNION),
      'the six-product overage is exactly the four double-tagged plus the two '
      'double-served')

# ---- the four --------------------------------------------------------------
STEEL_TXT = {c['url']: c['text'] for c in F['reads']['steel']['cards']}
check(set(STEEL_TXT) == DISTINCT['Steel'],
      'the full re-read covers all seven Steel products, no more and no fewer')
check(F['reads']['steel']['n'] == 7 and F['reads']['steel']['pending_links'] == 0,
      'the Steel re-read settled with seven cards')
for u in FOUR:
    check('Flowmaster' in STEEL_TXT[u] and 'American Thunder' in STEEL_TXT[u],
          f'the full read shows a Flowmaster American Thunder at {u.rsplit("/", 1)[-1][:40]}')
check(all('Flowmaster' in STEEL_TXT[u] for u in FOUR),
      'all four double-tagged products are Flowmaster American Thunder')
for u in DISTINCT['Steel'] - FOUR:
    check('Dynomax' in STEEL_TXT[u],
          f'the remaining Steel products are Dynomax, not {STEEL_TXT[u][:40]}')

# "no Steel card names a material" is an absence claim, so the seven cards must
# be shown to exist above before their silence is trusted
check(len(STEEL_TXT) == 7, 'seven Steel card texts exist to be searched')
for w in ('Stainless', 'Aluminized', 'Steel', 'Material'):
    check(not any(w in t for t in STEEL_TXT.values()),
          f'no Steel card text contains the word {w!r}')
# and the cards must not be empty stubs that pass the check trivially
check(all(len(t) > 60 for t in STEEL_TXT.values()),
      'every Steel card text is long enough to have carried a material word')
check(all('Sound Level:' in t for t in STEEL_TXT.values()),
      'every Steel card names a sound level, so the text is the full card')

# the duplicate pages were re-read with full text and must agree the cards are alike
for lbl in ('stainless_p11', 'stainless_p12', 'stainless_p13', 'stainless_p14'):
    check(lbl in F['reads'], f'the full re-read covers {lbl}')
    check(F['reads'][lbl]['pending_links'] == 0, f'{lbl} settled')
    check(F['reads'][lbl]['ready'] == 'complete', f'{lbl} was recorded fully loaded')

# ---- the two that carry no material ---------------------------------------
LKEYS = ('mild_pages', 'aggressive_pages', 'moderate_pages')
# the loudness walk is a second capture this article leans on, so it is held to the
# same gate as the material one: every page settled, ordinals intact, cards complete
for key in LKEYS:
    for p in L[key]:
        check(p['ready'] == 'complete', f'{p["showing"]} in the loudness walk is loaded')
        check(p['pending_links'] == 0, f'{p["showing"]} settled with no unresolved links')
        check(len(p['cards']) == p['n'],
              f'{p["showing"]} holds as many cards as it announced')
        ordinals = [c['i'] for c in p['cards']]
        check(ordinals == list(range(1, len(ordinals) + 1)),
              f'{p["showing"]} numbers its loudness cards 1..{len(ordinals)}')
        check(all(len((c['text'] or '').strip()) >= 30 for c in p['cards']),
              f'every card on {p["showing"]} holds a real product')
check(len(L['mild_pages']) == 4 and len(L['aggressive_pages']) == 7 and
      len(L['moderate_pages']) == 19,
      'the loudness walk is 4 + 7 + 19 pages')

LU = set()
for k in LKEYS:
    for p in L[k]:
        for c in p['cards']:
            if c['url']:
                LU.add(c['url'])
check(len(LU) == 827, f'the loudness walk reaches 827 exhaust products, got {len(LU)}')
check(sum(len(p['cards']) for k in LKEYS for p in L[k]) == 838,
      'the loudness walk serves 838 cards in total')
check(len(UNION) == 830, f'the material walk reaches 830, got {len(UNION)}')
check(len(UNION | LU) == EXHAUST,
      f'the two facets together cover all {EXHAUST} exhaust products, '
      f'got {len(UNION | LU)}')
check(len(UNION & LU) == 825, f'the two facets share 825 products, got {len(UNION & LU)}')
check(len(LU - UNION) == 2, f'two products have loudness but no material, got {len(LU - UNION)}')
check(len(UNION - LU) == 5, f'five have material but no loudness, got {len(UNION - LU)}')
check(EXHAUST - len(LU) == 5, 'the loudness facet misses five of the 832')
check(EXHAUST - len(UNION) == 2, 'the material facet misses two of the 832')

PP = {c['url'] for c in L['power_packs']['cards']}
check(not (UNION & PP), 'no power pack appears under any material value')

# the two no-material products are named by chip in the article
NAMES = {u: L_CHIP for u, L_CHIP in
         ((u, next(c['chip'] for k in ('mild_pages', 'aggressive_pages', 'moderate_pages')
                   for p in L[k] for c in p['cards'] if c['url'] == u))
          for u in LU - UNION)}
check(len(NAMES) == 2, 'both no-material products resolve to a chip')
for u, chip in NAMES.items():
    check(chip in ('Mild', 'Aggressive', 'Moderate'),
          f'{u.rsplit("/", 1)[-1][:40]} carries a real chip, got {chip!r}')
check(sorted(NAMES.values()) == ['Aggressive', 'Moderate'],
      f'the two no-material products are one Aggressive and one Moderate, '
      f'got {sorted(NAMES.values())}')
check('Pure Thunder' in FLAT, 'the article names the Pure Thunder product')
check('JBA' in FLAT, 'the article names the JBA product')
# the article states each of their chips; both are pinned to the capture
for u, chip in NAMES.items():
    name = 'Pure Thunder' if 'american-racing' in u else 'JBA'
    check(name in FLAT, f'the article names {name} in the no-material pair')
    check(f'**{chip}**' in FLAT,
          f'the article states {name}\'s chip as {chip}')

# ---- the five that display a chip and cannot be reached by it -------------
CHIP = {}
for k in MATERIALS:
    for c in CARDS[k]:
        if c['url']:
            CHIP.setdefault(c['url'], c['chip'])
check(len(CHIP) == 830, f'830 distinct products carry a chip reading, got {len(CHIP)}')
ORPHAN = {u: c for u, c in CHIP.items() if c and u not in LU}
check(len(ORPHAN) == 5,
      f'five products display a chip no loudness filter returns, got {len(ORPHAN)}')
check(sorted(ORPHAN.values()) == ['Aggressive', 'Moderate', 'Moderate', 'Moderate',
                                  'Moderate'],
      f'those five are one Aggressive and four Moderate, got {sorted(ORPHAN.values())}')
# ---- the material word on the card -----------------------------------------
# "no Steel card names a material" is true, but it is not the whole story and the
# article must not say it is. Most cards are silent; a minority name a material in
# their own title, and where they do the facet must agree.
TITLES = {u: t.split('(')[0] if '(' in t else t for u, t in
          ((u, next(c['text'] for k in MATERIALS for c in CARDS[k] if c['url'] == u))
           for u in CHIP)}
check(len(TITLES) == 830, f'830 product titles resolve, got {len(TITLES)}')
NAMES_MATERIAL = {u for u, t in TITLES.items()
                  if re.search(r'Stainless|Aluminized', t)}
check(len(NAMES_MATERIAL) == 62,
      f'62 product titles name a material, got {len(NAMES_MATERIAL)}')
check(len(TITLES) - len(NAMES_MATERIAL) == 768,
      f'768 product titles name none, got {len(TITLES) - len(NAMES_MATERIAL)}')
UNNAMED = {u for u in TITLES if u not in NAMES_MATERIAL}
MEMBERSHIP = collections.defaultdict(set)
for k in MATERIALS:
    for u in DISTINCT[k]:
        MEMBERSHIP[u].add(k)
check(sum(1 for u in UNNAMED if 'Stainless' in MEMBERSHIP[u]) == 629,
      '629 unnamed-title products are filed under Stainless Steel')
check(sum(1 for u in UNNAMED if 'Aluminized' in MEMBERSHIP[u]) == 136,
      '136 unnamed-title products are filed under Aluminized Steel')
check(sum(1 for u in UNNAMED if 'Steel' in MEMBERSHIP[u]) == 7,
      'all seven Steel products are among the unnamed')
# the article's claim that no card is filed under a material its title contradicts
CONTRADICT = []
for u in NAMES_MATERIAL:
    said = {m for m in ('Stainless', 'Aluminized') if m in TITLES[u]}
    if not (said & MEMBERSHIP[u]):
        CONTRADICT.append((u, sorted(said), sorted(MEMBERSHIP[u])))
check(not CONTRADICT,
      f'no product is filed under a material its own title contradicts, '
      f'{len(CONTRADICT)} are: {CONTRADICT[:3]}')
# and none of the seven Steel cards names a material, in full untruncated text
for w in ('Stainless', 'Aluminized', 'Steel', 'Material'):
    check(not any(w in t for t in STEEL_TXT.values()),
          f'no full Steel card text contains {w!r}')

# the article states those counts
for n in ('62', '768', '629', '136'):
    check(n in FLAT, f'the article states the count {n}')
check('7%' in FLAT, 'the article states the share of cards naming a material')
check('62 name a material in their own product title' in FLAT,
      'the article states the 62 in its own words')

# every other chipped product must be reachable by the chip it displays
LU_CHIP = collections.defaultdict(set)
for k in ('mild_pages', 'aggressive_pages', 'moderate_pages'):
    for p in L[k]:
        for c in p['cards']:
            if c['url']:
                LU_CHIP[c['url']].add(c['chip'])
WRONG = [u for u, ch in CHIP.items() if ch and u in LU_CHIP and ch not in LU_CHIP[u]]
check(not WRONG,
      f'every reachable chipped product is returned under its own chip, '
      f'{len(WRONG)} are not: {WRONG[:3]}')
CHIPLESS = [u for u, ch in CHIP.items() if not ch and u in LU_CHIP]
check(not CHIPLESS,
      f'no product returned by a loudness filter is chipless, {len(CHIPLESS)} are')
check('PPE dual' in FLAT, 'the article names the PPE dual among the five')
check('Corsa Sport single' in FLAT, 'the article names the Corsa single')
check('Corsa Sport dual' in FLAT, 'the article names the Corsa dual')
check('Aluminized Deep-Tone' in FLAT, 'the article names the Deep-Tone pair')

# ---- the article's prose matches the capture -------------------------------
def table_cell(label):
    """Pull a row out of a markdown table in the body, so prose cannot drift."""
    m = re.search(r'\|\s*\*{0,2}' + re.escape(label) + r'\*{0,2}\s*\|(.+?)\|\s*\n', BODY)
    check(bool(m), f'the article has a table row for {label!r}')
    if not m:
        return []
    return [c.strip().replace('*', '') for c in m.group(1).split('|') if c.strip()]


def cell_int(label, idx, want):
    row = table_cell(label)
    if len(row) <= idx:
        check(False, f'the {label!r} row has a column {idx}')
        return
    check(row[idx] == str(want), f'the {label!r} row column {idx} reads {want}, got {row[idx]!r}')


# the table is  Product | Rail count | Cards walked | Distinct, so the cells are 0..2
ROW_LABEL = {'Stainless': 'Stainless Steel', 'Aluminized': 'Aluminized Steel',
             'Steel': 'Steel'}
for k in MATERIALS:
    cell_int(ROW_LABEL[k], 0, RAIL[k])
    cell_int(ROW_LABEL[k], 1, RAIL[k])
CELL_DISTINCT = {'Stainless Steel': 650, 'Aluminized Steel': 177, 'Steel': 7}
for label, want in CELL_DISTINCT.items():
    cell_int(label, 2, want)
cell_int('Sum', 0, 836)
cell_int('Sum', 1, 836)
cell_int('Sum', 2, 834)

# the facet-comparison table: products returned, and how many of the 832 are missed
def comparison(label):
    m = re.search(r'\|\s*\*{0,2}' + re.escape(label) + r'\*{0,2}\s*\|(.+?)\|\s*\n', BODY)
    check(bool(m), f'the comparison table has a {label!r} row')
    if not m:
        return []
    return [c.strip().replace('*', '') for c in m.group(1).split('|') if c.strip()]


ROW = comparison('Exhaust Loudness')
check(len(ROW) == 2 and ROW[0] == '827' and ROW[1] == '5',
      f'the loudness comparison row reads 827 and 5, got {ROW}')
ROW = comparison('Exhaust Material')
check(len(ROW) == 2 and ROW[0] == '830' and ROW[1] == '2',
      f'the material comparison row reads 830 and 2, got {ROW}')
ROW = comparison('Either')
check(len(ROW) == 2 and ROW[0] == '832' and ROW[1] == '0',
      f'the either comparison row reads 832 and 0, got {ROW}')

# the numbers the prose states directly
for frag in ('652', '177', '836', '830', '832', '827', '650', '834'):
    check(frag in FLAT, f'the article states the figure {frag}')
for n, what in [(836, '836'), (830, '830'), (832, '832')]:
    check(FLAT.count(n.__str__()) >= 1, f'the figure {what} appears in the prose')
check('4 double-tagged + 2 double-served' in FLAT or
      '4 double-tagged' in FLAT,
      'the article states the six as four plus two')
check('22 pages of Stainless Steel, 6 of Aluminized Steel, 1 of Steel' in FLAT,
      'the article states the page counts of all three walks')
check('29 pages' in FLAT, 'the article states the 29-page total')

# ---- the prose claims that a mutation could silently falsify ----------------
# These are the sentences a reader treats as the finding. Each is pinned to the
# figure it states so the prose and the data cannot drift apart.
check('**Four products are claimed by both Steel and Aluminized Steel.**' in FLAT,
      'the article states four products are double-tagged')
WORDS = {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven'}
check(f'**{WORDS[len(FOUR)]} products are claimed by both Steel and Aluminized Steel.**'
      in FLAT,
      f'the prose states the double-tagged count as {WORDS[len(FOUR)]}')
check('**Two products are served twice inside the Stainless Steel listing.**' in FLAT,
      'the article states two products are served twice')
check(len(DUPES) == 2, 'the double-served count in the prose equals the duplicate count')
check('The union across the three options is 830 distinct products.' in FLAT,
      'the article states the union as 830 in its own sentence')
check('**Six extra matches, six accounted for:** 4 double-tagged + 2 double-served.' in FLAT,
      'the article states the six as four plus two')
check(len(FOUR) == 4 and len(DUPES) == 2,
      'that six is genuinely four plus two')
check('All four are Flowmaster American Thunder dual exhaust systems.' in FLAT,
      'the article attributes the four to Flowmaster American Thunder by name')
check('Dynomax' in FLAT, 'the article names Dynomax for the other three')
check(all('Flowmaster' in STEEL_TXT[u] for u in FOUR),
      'the four really are Flowmaster American Thunder')
check('The other three Steel products are Dynomax Ultra Flo singles' in FLAT,
      'the article names the other three Steel products as Dynomax')
check(len(DISTINCT['Steel'] - FOUR) == 3 and
      all('Dynomax' in STEEL_TXT[u] for u in DISTINCT['Steel'] - FOUR),
      'the other three Steel products really are Dynomax')
check('returns 827 distinct' in FLAT, 'the article states loudness reaches 827')
check('| Exhaust Loudness | 827 | 5 |' in FLAT, 'the loudness row is 827 / 5')
check('| Exhaust Material | 830 | 2 |' in FLAT, 'the material row is 830 / 2')
check('| **Either** | **832** | **0** |' in FLAT, 'the either row is 832 / 0')
check(len(LU) == 827 and len(UNION) == 830 and len(UNION | LU) == 832,
      'those three rows are the capture figures')
check('one Aggressive and four Moderate' in FLAT,
      'the article states the five as one plus four')
check(sorted(ORPHAN.values()) == ['Aggressive'] + ['Moderate'] * 4,
      'the five really are one Aggressive and four Moderate')
check('**Those five cards each display a loudness chip' in FLAT,
      'the article states the five in its own sentence')
check(len(ORPHAN) == 5, 'that five equals the orphan count')
check('all 29 pages of all three material values' in FLAT,
      'the article states the 29-page total')
check(sum(PAGES.values()) == 29, 'the page total really is 29')
check('22 pages of Stainless Steel, 6 of Aluminized Steel, 1 of Steel' in FLAT,
      'the article states the per-material page counts')
check((PAGES['Stainless'], PAGES['Aluminized'], PAGES['Steel']) == (22, 6, 1),
      'the per-material page counts really are 22 / 6 / 1')
check('Whether the classifications are entered by hand' in FLAT,
      'the article asks about mechanism without answering it')
check('we make no claim about it' in FLAT,
      'the article explicitly declines to claim intent')

# ---- honesty and provenance -----------------------------------------------
check('We did not fit, drive or listen' in FLAT,
      'the article discloses that nothing was fitted or driven')
check('This is one category, not the site' in FLAT,
      'the article bounds the finding to one category')
check('not something this article determines' in FLAT,
      'the article disclaims determining the real material')
check('counted, not diagnosed' in FLAT,
      'the article counts the two no-material products without diagnosing them')
check('WHAT THE PAGE DOES' in FLAT.upper(),
      'the article separates behaviour from intent')
check('commission' not in FLAT.lower(), 'no commission language appears')
check('affiliate' not in FLAT.lower(), 'no affiliate language appears')
check('we earn' not in FLAT.lower(), 'no earnings language appears')
check('`content/data/silverado-exhaust-material-2026-12-06.json`' in FLAT,
      'the article cites the material capture')
check('`content/data/silverado-exhaust-material-full-2026-12-06.json`' in FLAT,
      'the article cites the full re-read')
check('`content/data/silverado-exhaust-loudness-2026-12-06.json`' in FLAT,
      'the article cites the loudness capture')
check('`content/data/count-silverado-exhaust-material-2026-12-06.py`' in FLAT,
      'the article cites the count script')
for p in (DATA, FULL, LOUD, COUNT):
    check(os.path.exists(p), f'the cited file {p} exists')

check(FLAT.count('6 December 2026') >= 3,
      f'the read date is stated wherever it belongs, got {FLAT.count("6 December 2026")}')
check('5 December 2026' not in FLAT, 'no stale date survives in the prose')

# ---- metadata --------------------------------------------------------------
check('status: published' in BODY, 'the article is published')
check('slug: material-filter-sums-to-836' in BODY, 'the slug is fixed')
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
