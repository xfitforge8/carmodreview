"""Verify every claim in article 108 against the loudness capture.

The article's spine is arithmetic that has to reconcile: the rail's group sums, the
three filters' announced totals, the distinct products behind those totals, the six
power packs with no chip, and the five exhaust products no filter returns. Each is
recomputed here from content/data/silverado-exhaust-loudness-2026-12-06.json rather
than trusted from the prose.

Three shapes in this article invite a false pass, so each is guarded:

  * "six products carry no loudness" is a claim over a set of *absences*, and a check
    that a count is zero passes trivially if the cards vanished. The six cards are
    checked to exist, to be exactly six, and to come back from the Power Packs URL
    with their products' names present;

  * the union arithmetic (827 reachable of 832) balances only if duplicates and
    cross-listed products are counted once, so a mutation that restores a duplicate
    must move the union;

  * the rail sums are compared against the listing counter, and two groups legitimately
    disagree with it. A check that every group equals 838 would fail on a correct page,
    so the assertion names which groups agree and which do not.

Run: python3 verify108.py
"""
import collections
import json
import os
import re
import sys

A = 'content/articles/108-loudness-filter-covers-838-six-have-none.md'
DATA = 'content/data/silverado-exhaust-loudness-2026-12-06.json'
COUNT = 'content/data/count-silverado-exhaust-loudness-2026-12-06.py'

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

PASS_KEYS = {'Mild': 'mild_pages', 'Aggressive': 'aggressive_pages',
             'Moderate': 'moderate_pages'}
CLAIM_TOTAL = {'Mild': 99, 'Aggressive': 186, 'Moderate': 553}


def cards(key):
    return [c for p in D[key] for c in p['cards']]


# ---- the capture is complete ----------------------------------------------
check(D['captured'] == '2026-12-06', 'the capture is dated 6 December 2026')
check(D['listing_total'] == 838, f'the listing total is 838, got {D["listing_total"]}')
check(D['fails'] == [], f'the capture recorded no failures, got {D["fails"]}')
check(not D['fitment_fails'], 'fitment recovery finished on every page')
check(len(D['mild_pages']) == 4, f'Mild was read over 4 pages, got {len(D["mild_pages"])}')
check(len(D['aggressive_pages']) == 7,
      f'Aggressive was read over 7 pages, got {len(D["aggressive_pages"])}')
check(len(D['moderate_pages']) == 19,
      f'Moderate was read over 19 pages, got {len(D["moderate_pages"])}')

# every page must have settled: the capture gate recorded 0 pending links on each,
# and each page's own counter must agree with how many cards it returned
for key in PASS_KEYS.values():
    for p in D[key]:
        check(p['pending_links'] == 0,
              f'{p["showing"]} settled with no unresolved links')
        check(p['ready'] == 'complete', f'{p["showing"]} was recorded fully loaded')
        check(len(p['cards']) == p['n'],
              f'{p["showing"]} returned as many cards as it announced')
        lo, hi, tot = re.match(r'Showing (\d+)-(\d+) of (\d+)', p['showing']).groups()
        check(int(hi) - int(lo) + 1 == p['n'],
              f'{p["showing"]} spans exactly the cards it returned')
        check(p['url'].startswith(D['base']), f'{p["showing"]} was read from the category')

# the announced total must be the same number on every page of one filter
for name, key in PASS_KEYS.items():
    totals = {re.match(r'Showing \d+-\d+ of (\d+)', p['showing']).group(1)
              for p in D[key]}
    check(len(totals) == 1, f'every {name} page announces the same total, got {sorted(totals)}')
    check(int(totals.pop()) == CLAIM_TOTAL[name],
          f'that total is {CLAIM_TOTAL[name]} for {name}')

check(len(D['power_packs']['cards']) == 6, 'the Power Packs subcategory holds six cards')
check(D['power_packs']['showing'] == 'Showing 1-6 of 6 Exhaust Systems',
      f'Power Packs counter reads 1-6 of 6, got {D["power_packs"]["showing"]!r}')
check(D['power_packs']['pending_links'] == 0,
      'the Power Packs page settled with no unresolved links')
check(D['power_packs']['ready'] == 'complete', 'the Power Packs page was fully loaded')
check('power_packs_full' in D, 'the Power Packs were re-read with full card text')
check(D['power_packs_full']['n'] == 6 and D['power_packs_full']['pending_links'] == 0,
      'the full Power Packs re-read settled with six cards and no unresolved links')
check(D['power_packs_full']['showing'] == D['power_packs']['showing'],
      'both Power Packs reads agree on the counter')
# the six are stored twice - once in the sliced read and once in the full re-read. A
# mutation that lands in one copy is invisible to a check that reads only the other,
# so both are asserted against the same fact.
PACKS_SLICED = {c['url']: c['chip'] for c in D['power_packs']['cards']}
PACKS_FULL = {c['url']: c['chip'] for c in D['power_packs_full']['cards']}
check(PACKS_SLICED == PACKS_FULL, 'both Power Packs reads agree on every chip')
check(len(PACKS_SLICED) == 6, 'the sliced read covers six distinct products')
check(len(PACKS_FULL) == 6, 'the full read covers six distinct products')
check({u for u, c in PACKS_SLICED.items() if c} == set(),
      'no power pack in the sliced read carries a chip')
check({u for u, c in PACKS_FULL.items() if c} == set(),
      'no power pack in the full read carries a chip')

# ---- every card is internally coherent ------------------------------------
# A card's ordinal must be 1..n within its page, and the page's cards must be the
# products the page's own counter describes. Without this, mutating one card's index
# or dropping its chip is invisible, because every aggregate stays the same size.
for key in PASS_KEYS.values():
    for p in D[key]:
        ordinals = [c['i'] for c in p['cards']]
        check(ordinals == list(range(1, len(ordinals) + 1)),
              f'{p["showing"]} numbers its cards 1..{len(ordinals)} with no gaps')
        check(all(c['url'] for c in p['cards']),
              f'every card on {p["showing"]} carries a product link')
        check(all(c['text'].strip() for c in p['cards']),
              f'every card on {p["showing"]} carries readable text')
        for c in p['cards']:
            check(c['chip'] in ('Mild', 'Aggressive', 'Moderate', None),
                  f'card {c["i"]} on {p["showing"]} has a known loudness label or none')

# ---- the rail's arithmetic ------------------------------------------------
RAIL = {g['title']: g for g in D['rail']['groups']}
check(len(RAIL) == 11, f'the rail has eleven groups, got {len(RAIL)}')
check(D['rail']['rail_visible'] is True and D['rail']['rail_offset_parent'] is True,
      'the filter rail is rendered and visible, not a hidden template')


def opt_sum(group):
    tot = 0
    for o in group['options']:
        if o['hidden']:
            continue
        c = o['count'].replace(',', '').strip()
        if c.isdigit():
            tot += int(c)
    return tot


SUMS = {t: opt_sum(g) for t, g in RAIL.items()}

# each group's option count and its options' names are asserted, so renaming or
# dropping an option cannot pass just because the sum happened to survive
OPTION_COUNTS = {'Category': 2, 'Exhaust System Type': 3, 'Exhaust Tip Finish': 6,
                 'Exhaust Tubing Diameter': 6, 'Exhaust Material': 3,
                 'Exhaust Tip Outlet Style': 4, 'Exhaust Exit Location': 6,
                 'Exhaust Loudness': 3, 'Brand': 8, 'Price': 8, 'Customer Reviews': 0}
for title, n in OPTION_COUNTS.items():
    visible = [o for o in RAIL[title]['options'] if not o['hidden']]
    check(len(visible) == n,
          f'{title} renders {n} visible option(s), got {len(visible)}')

check([o['name'] for o in RAIL['Exhaust System Type']['options'] if not o['hidden']]
      == ['Cat-Back System', 'Filter-Back System', 'Axle-Back System'],
      'the Exhaust System Type options are the three the article names')
check([o['name'] for o in RAIL['Exhaust Loudness']['options'] if not o['hidden']]
      == ['Moderate', 'Aggressive', 'Mild'],
      'the Exhaust Loudness options are Moderate, Aggressive and Mild in rail order')
check([o['name'] for o in RAIL['Category']['options'] if not o['hidden']]
      == ['Exhaust Systems', 'Power Packs'],
      'the Category group splits into Exhaust Systems and Power Packs')

check(SUMS['Exhaust Loudness'] == 838,
      f'Exhaust Loudness sums to 838, got {SUMS["Exhaust Loudness"]}')
check(SUMS['Category'] == 838, f'Category sums to 838, got {SUMS["Category"]}')

EIGHT_THIRTY_TWO = ['Exhaust System Type', 'Exhaust Tip Finish',
                    'Exhaust Tubing Diameter', 'Exhaust Tip Outlet Style',
                    'Exhaust Exit Location']
for t in EIGHT_THIRTY_TWO:
    check(SUMS[t] == 832, f'{t} sums to 832, got {SUMS[t]}')
check(len(EIGHT_THIRTY_TWO) == 5, 'five exhaust-specific groups agree on 832')

check(SUMS['Exhaust Material'] == 836,
      f'Exhaust Material sums to 836, got {SUMS["Exhaust Material"]}')
check(SUMS['Price'] == 841, f'Price sums to 841, got {SUMS["Price"]}')
check(SUMS['Customer Reviews'] == 0, 'Customer Reviews has no options')

# the article's table of group sums, row by row
for label, expected in [('Category', 838), ('Exhaust System Type', 832),
                        ('Exhaust Tip Finish', 832), ('Exhaust Tubing Diameter', 832),
                        ('Exhaust Tip Outlet Style', 832), ('Exhaust Exit Location', 832),
                        ('Exhaust Loudness', 838), ('Exhaust Material', 836),
                        ('Price', 841), ('Brand', 262), ('Customer Reviews', 0)]:
    check(SUMS[label] == expected, f'the table row for {label} quotes {expected}')
    check(f'| {label} |' in FLAT or f'| **{label}** |' in FLAT,
          f'the article tabulates the {label} group')

# ---- the six power packs --------------------------------------------------
PP = D['power_packs']['cards']
check(len(PP) == 6, f'six power pack cards, got {len(PP)}')
check(all(c['chip'] is None for c in PP),
      f'no power pack card carries a loudness chip, got '
      f'{[c["chip"] for c in PP if c["chip"]]}')
check(all(c['url'] for c in PP), 'every power pack card resolved its product link')

NAMES = ['Corsa', 'Holley', 'AFE']
for n in NAMES:
    check(any(n.lower() in (c['text'] or '').lower() for c in PP),
          f'the power packs include a {n} product')
    check(n in FLAT, f'the article names {n} in the power pack table')

FITMAP = D['fitment_by_url']
check(len(FITMAP) >= 800, f'the fitment recovery map is populated, got {len(FITMAP)}')
PACK_FITS = ['19-26 5.3L Silverado 1500 w/ Factory Dual Exhaust',
             '22-26 5.3L Silverado 1500 w/ Factory Dual Exhaust',
             '19-26 6.2L Silverado 1500 w/ Factory Dual Exhaust',
             '14-18 4.3L, 5.3L Silverado 1500 Double Cab, Crew Cab',
             '14-18 V8 Silverado 1500', '20-26 3.0L Duramax Silverado 1500']
for frag in PACK_FITS:
    check(frag in FLAT, f'the article quotes the fitment {frag!r}')
    check(any(frag in (FITMAP.get(c['url']) or '') for c in PP),
          f'the capture holds a power pack with fitment {frag!r}')
check(len({FITMAP.get(c['url']) for c in PP if FITMAP.get(c['url'])}) == 6,
      'all six power packs have a distinct fitment string')

# The full re-read stores each power pack's fitment twice: once in the card's own
# 'fit' field and once in fitment_by_url. They are the same fact, so a check that
# reads only one of them cannot see a mutation landing in the other. Assert all three
# copies agree - the two fields, and the parenthetical inside the card's own text.
# The full re-read stores each power pack's fitment twice: once in the card's own
# 'fit' field and once in fitment_by_url. They are the same fact, so a check that
# reads only one of them cannot see a mutation landing in the other. Assert all three
# copies agree - the two fields, and the parenthetical inside the card's own text.
PACKS_SLICED_TEXT = {c['url']: c['text'] or '' for c in D['power_packs']['cards']}
FULL_BY_URL = {c['url']: c for c in D['power_packs_full']['cards']}
check(set(PACKS_SLICED_TEXT) == set(FULL_BY_URL),
      'both Power Packs reads cover the same six products')
for c in D['power_packs_full']['cards']:
    slug = c['url'].rsplit('/', 1)[-1][:44]
    check(bool(c.get('fit')), f'the full re-read records a fitment for {slug}')
    check(c.get('fit') == FITMAP.get(c['url']),
          f'power pack {slug} carries the same fitment in both fields, '
          f'{c.get("fit")!r} vs {FITMAP.get(c["url"])!r}')
    check((c.get('fit') or '\x00') in (c['text'] or ''),
          f'power pack {slug} fitment is the one its own card text shows')

# The Power Packs were read twice: the first pass stored 160 characters of card text,
# the second stored the whole card plus its fitment field. That is a third copy of the
# same fitment, sitting in the sliced text. The full read must extend the sliced one
# rather than contradict it, and the fitment must appear in both.
for u, s in PACKS_SLICED_TEXT.items():
    full = FULL_BY_URL[u]
    slug = u.rsplit('/', 1)[-1][:44]
    check(full['text'].startswith(s),
          f'the full Power Packs read extends the sliced one for {slug}')
    if len(s) < 160:          # the sliced read kept this card whole, so the fitment
        check((full.get('fit') or '\x00') in s,      # is in it; two Corsa cards were
              f'power pack {slug} fitment appears in the sliced card text too')
check('| — |' not in FLAT,
      'no power pack row is left with an em dash where a fitment belongs')

check('**none**' in FLAT.lower() or 'none' in FLAT,
      'the article states the power packs carry no chip')

# ---- what each filter returns ---------------------------------------------
CLAIM = {'Mild': 99, 'Aggressive': 186, 'Moderate': 553}
COUNTS, DISTINCT = {}, {}
for name, key in PASS_KEYS.items():
    cs = cards(key)
    COUNTS[name] = len(cs)
    DISTINCT[name] = {c['url'] for c in cs if c['url']}
    check(len(cs) == CLAIM[name],
          f'the {name} filter returns {CLAIM[name]} cards, got {len(cs)}')
    n = int(D[key][0]['showing'].split(' of ')[1].split()[0])
    check(n == CLAIM[name], f'the {name} counter announces {CLAIM[name]}, got {n}')

check(sum(CLAIM.values()) == 838, 'the three announced totals sum to 838')
check(sum(COUNTS.values()) == 838, f'the three card counts sum to 838, got {sum(COUNTS.values())}')

# the article's filter table
for name in ('Mild', 'Aggressive', 'Moderate'):
    check(f'| {name} | {CLAIM[name]} |' in FLAT,
          f'the filter table gives {name} {CLAIM[name]} announced')
check('| **Total** | **838** | **838** | **827** |' in FLAT,
      'the filter table totals 838 announced, 838 cards, 827 distinct')


def table_cell(label):
    """The four numbers in the article's filter-table row for `label`."""
    m = re.search(r'\|\s*\*{0,2}' + re.escape(label) + r'\*{0,2}\s*\|(.+?)\|\s*\n', BODY)
    assert m, f'no filter-table row for {label}'
    return [c.strip().replace('*', '') for c in m.group(1).split('|') if c.strip()]


for name in ('Mild', 'Aggressive', 'Moderate'):
    row = table_cell(name)
    check(row[0] == str(CLAIM[name]),
          f'the {name} row announces {CLAIM[name]}, got {row[0]}')
    check(row[1] == str(len(cards(PASS_KEYS[name]))),
          f'the {name} row returns {len(cards(PASS_KEYS[name]))} cards, got {row[1]}')
    check(row[2] == str(len(DISTINCT[name])),
          f'the {name} row covers {len(DISTINCT[name])} distinct products, got {row[2]}')

# ---- duplicates within one filtered listing -------------------------------
DUPES = {}
for name, key in PASS_KEYS.items():
    cnt = collections.Counter(c['url'] for p in D[key] for c in p['cards'] if c['url'])
    DUPES[name] = {u: n for u, n in cnt.items() if n > 1}

check(len(DUPES['Mild']) == 0, f'Mild holds no duplicated product, got {len(DUPES["Mild"])}')
check(len(DUPES['Aggressive']) == 1,
      f'Aggressive holds one duplicated product, got {len(DUPES["Aggressive"])}')
check(len(DUPES['Moderate']) == 4,
      f'Moderate holds four duplicated products, got {len(DUPES["Moderate"])}')
check(sum(len(v) for v in DUPES.values()) == 5,
      'five products are served twice in total, which is what the article says')
check('Five cards are the same product served twice.' in FLAT,
      'the article states five cards are duplicated')

check(len(DISTINCT['Aggressive']) == 185,
      f'Aggressive covers 185 distinct products, got {len(DISTINCT["Aggressive"])}')
check(len(DISTINCT['Moderate']) == 549,
      f'Moderate covers 549 distinct products, got {len(DISTINCT["Moderate"])}')
check(len(DISTINCT['Mild']) == 99,
      f'Mild covers 99 distinct products, got {len(DISTINCT["Mild"])}')

# ---- the same products under two labels -----------------------------------
OVERLAP = DISTINCT['Mild'] & DISTINCT['Aggressive']
check(len(OVERLAP) == 6, f'six products appear under both labels, got {len(OVERLAP)}')
check(not (DISTINCT['Mild'] & DISTINCT['Moderate']), 'Mild and Moderate share nothing')
check(not (DISTINCT['Aggressive'] & DISTINCT['Moderate']),
      'Aggressive and Moderate share nothing')

MILD_AGGR = [c for c in cards('mild_pages') if c['chip'] == 'Aggressive']
check(len(MILD_AGGR) == 6,
      f'six cards inside the Mild filter are chipped Aggressive, got {len(MILD_AGGR)}')
check({c['url'] for c in MILD_AGGR} == OVERLAP,
      'the six Aggressive-chipped cards are exactly the six the two filters share')
check(all('Magnaflow Street Series' in (c['text'] or '') for c in MILD_AGGR),
      'all six carry the Magnaflow Street Series name')
check('Magnaflow Street Series Dual Exhaust System; Rear Exit' in FLAT,
      'the article names the product line behind the six')
check('6 labelled **Aggressive**' in FLAT,
      'the filter table marks six Mild-filter cards as labelled Aggressive')
check('six of them the same product under two different labels' in FLAT,
      'the verdict counts six products served under two labels')
check('**produces 827 distinct exhaust products**' in FLAT or
      'But they describe 827 distinct exhaust products' in FLAT,
      'the article states the 827 distinct products behind 838 slots')
check('None of the six appears under Mild, Aggressive or Moderate.' in FLAT,
      'the article states no loudness filter returns the power packs')
check('Six products, six empty slots' in FLAT,
      'the article states six power packs carry no chip')
for frag in ['(99-06 5.3L)', '(99-06 4.8L)', '(99-06 4.3L)',
             '(07-13 5.3L)', '(07-13 4.8L)', '(07-08, 10-13 4.3L)']:
    check(frag in FLAT, f'the article lists the fitment {frag}')

# ---- the union, and the products it cannot reach --------------------------
UNION = DISTINCT['Mild'] | DISTINCT['Aggressive'] | DISTINCT['Moderate']
check(len(UNION) == 827, f'the three filters reach 827 distinct products, got {len(UNION)}')
check(832 - len(UNION) == 5,
      f'five exhaust products are reachable by no filter, got {832 - len(UNION)}')
PP_URLS = {c['url'] for c in PP}
check(not (PP_URLS & UNION), 'no power pack appears under any loudness filter')
check(len(PP_URLS) == 6, f'six distinct power pack products, got {len(PP_URLS)}')
check(len(UNION | PP_URLS) == 833, 'the union with the power packs is 833')

check('**827 of 832 leaves five exhaust system products that no loudness value will '
      'return.**' in FLAT,
      'the article states the 827-of-832 shortfall and its size')
check('**None of the six appears under Mild, Aggressive or Moderate.**' in FLAT,
      'the article states that no loudness filter returns the power packs')

# ---- the price group's zero bucket ----------------------------------------
CHECK_ZERO = [o for o in RAIL['Price']['options']
              if o['name'].startswith('$100.00 & Under')]
check(len(CHECK_ZERO) == 1, 'the Price group carries a $100.00 & Under bucket')
check(CHECK_ZERO[0]['count'].strip() == '0',
      f'that bucket advertises 0, got {CHECK_ZERO[0]["count"]!r}')
check('| $100.00 & Under | 0 |' in FLAT, 'the article quotes the zero bucket')
check('**841**' in FLAT, 'the article quotes the Price sum of 841')
check('**Price sums to 841 against a' in FLAT,
      'the article states the Price sum and what it is measured against')
for o in RAIL['Price']['options']:
    check(f'| {o["name"]} | {o["count"]} |' in FLAT,
          f'the price table quotes {o["name"]} at {o["count"]}')

# ---- the fitment reality of a 2007-2013 category --------------------------
FITP = re.compile(r'\(([^()]*(?:Silverado|Sierra|Universal)[^()]*)\)')


def fitment(card):
    if card['url'] in FITMAP:
        return FITMAP[card['url']]
    for m in FITP.findall(card['text'] or ''):
        if re.search(r'Silverado|Sierra|Universal|Adaptation', m):
            return m
    return None


def window(card):
    f = fitment(card)
    if not f:
        return None
    m = re.match(r'[(\s]*(\d{2})-(\d{2})\b', f)
    if not m:
        return None
    lo, hi = int(m.group(1)), int(m.group(2))
    return (lo + (2000 if lo < 50 else 1900), hi + (2000 if hi < 50 else 1900))


def bucket(card):
    w = window(card)
    if not w:
        return 'none'
    if w[0] >= 2007 and w[1] <= 2013:
        return 'inside'
    if w[0] < 2007 and w[1] < 2007:
        return 'before'
    if w[0] > 2013:
        return 'after'
    return 'straddle'


ERAS = {name: collections.Counter(bucket(c) for c in cards(key))
        for name, key in PASS_KEYS.items()}
EXPECT_MILD = {'inside': 20, 'straddle': 9, 'before': 25, 'after': 45, 'none': 0}
for k, v in EXPECT_MILD.items():
    check(ERAS['Mild'][k] == v,
          f'the Mild filter holds {v} products in bucket {k}, got {ERAS["Mild"][k]}')

check(ERAS['Aggressive']['inside'] == 18,
      f'Aggressive holds 18 wholly-inside products, got {ERAS["Aggressive"]["inside"]}')
check(ERAS['Aggressive']['before'] == 17,
      f'Aggressive holds 17 ending before 2007, got {ERAS["Aggressive"]["before"]}')
check(ERAS['Aggressive']['after'] == 110,
      f'Aggressive holds 110 starting after 2013, got {ERAS["Aggressive"]["after"]}')
check(ERAS['Moderate']['inside'] == 107,
      f'Moderate holds 107 wholly-inside products, got {ERAS["Moderate"]["inside"]}')

check('| Wholly inside 2007-2013 | 20 |' in FLAT, 'the article quotes 20 wholly inside')
check('| Ends before 2007 | 25 |' in FLAT, 'the article quotes 25 ending before 2007')
check('| Starts after 2013 | 45 |' in FLAT, 'the article quotes 45 starting after 2013')
check('| Straddles 2007-2013 | 9 |' in FLAT, 'the article quotes 9 straddling')

COVERS_08 = [c for c in cards('mild_pages') if (w := window(c)) and w[0] <= 2008 <= w[1]]
check(len(COVERS_08) == 16,
      f'16 Mild cards name a window containing 2008, got {len(COVERS_08)}')
check('20 of them name a window wholly inside their own era' in FLAT,
      'the article states the 20-of-99 result for a 2008 owner')
check('18 wholly inside' in FLAT,
      'the article states the Aggressive filter holds 18 wholly-inside products')
check('so a loading state could not be mistaken for a missing product' in FLAT,
      'the article discloses the settle gate that makes the six trustworthy')

# the 160-char truncation must not be driving any of this
CLIPPED = [c for key in PASS_KEYS.values() for c in cards(key) if len(c['text']) >= 160]
check(len(CLIPPED) > 0, 'the capture does carry clipped card text, as documented')

# the era counts are built from fitment strings, so the strings themselves are
# asserted, not only the buckets they fall into. A window moved by a year must move
# the count of every card naming it.
WINDOWS = collections.Counter(w for key in PASS_KEYS.values()
                              for c in cards(key) if (w := window(c)))
check(len(WINDOWS) == 35, f'the corpus names 35 distinct windows, got {len(WINDOWS)}')
for w, n in [((2019, 2026), 174), ((2014, 2018), 160), ((1999, 2006), 114),
             ((2009, 2018), 52), ((2009, 2013), 45), ((2007, 2013), 44),
             ((2007, 2008), 32), ((2010, 2013), 8)]:
    check(WINDOWS[w] == n,
          f'{n} cards name a {w[0]}-{w[1]} window, got {WINDOWS[w]}')
check(sum(WINDOWS.values()) ==
      sum(1 for key in PASS_KEYS.values() for c in cards(key) if window(c)),
      'every card with a window is counted exactly once')
UNRECOVERED = [c for c in CLIPPED if c['url'] not in FITMAP and not fitment(c)]
check(not UNRECOVERED,
      f'every clipped card was recovered from fitment_by_url, '
      f'{len(UNRECOVERED)} were not')

# fitment_by_url is a second copy of a fact the card text also carries. Where the
# stored text is complete they must agree, or a mutation to one copy would be
# invisible. Cards whose text was clipped are exempt by construction: the map holds
# the full fitment precisely because the stored text does not.
DISAGREE = []
for key in PASS_KEYS.values():
    for p in D[key]:
        for c in p['cards']:
            if not c['url'] or c['url'] not in FITMAP:
                continue
            if len(c['text'] or '') >= 160:
                continue                      # clipped; the map is the fuller copy
            if FITMAP[c['url']] in (c['text'] or ''):
                continue
            DISAGREE.append((p['showing'], c['i'], FITMAP[c['url']]))
check(not DISAGREE,
      f'the fitment map agrees with every unclipped card, '
      f'{len(DISAGREE)} disagree: {DISAGREE[:3]}')

# The DISAGREE check exempts clipped cards, which is most of the cards that carry a
# fitment at all - so on its own it leaves the text copy of the fitment nearly
# unguarded. The year window is the part the era buckets are built from, and it sits
# at the very start of the parenthetical, well inside the 160 characters the capture
# kept. So the window must be present in the stored text even when the tail was cut:
# a window moved by a year in either copy has to break this.
NO_WINDOW_IN_TEXT = []
for key in PASS_KEYS.values():
    for p in D[key]:
        for c in p['cards']:
            if not c['url'] or c['url'] not in FITMAP:
                continue
            m = re.match(r'[(\s]*(\d{2}-\d{2})\b', FITMAP[c['url']])
            if not m:
                continue                    # universal, or a single-year fitment
            if m.group(1) not in (c['text'] or ''):
                NO_WINDOW_IN_TEXT.append((p['showing'], c['i'], m.group(1)))
check(not NO_WINDOW_IN_TEXT,
      f'the fitment map agrees with the stored card text on every year window, '
      f'{len(NO_WINDOW_IN_TEXT)} disagree: {NO_WINDOW_IN_TEXT[:3]}')

# And the part of the parenthetical that is not the window has to survive the clip
# too, at least for its first twenty characters. This is what stops a qualification
# being swapped ("w/ Factory Dual Exhaust" for "w/o Factory Dual Exhaust") in one
# copy while the other keeps the truth.
CORE_ABSENT = []
for key in PASS_KEYS.values():
    for p in D[key]:
        for c in p['cards']:
            if not c['url'] or c['url'] not in FITMAP:
                continue
            v = FITMAP[c['url']]
            core = v[1:] if v.startswith('(') else v
            if core[:20] not in (c['text'] or ''):
                CORE_ABSENT.append((p['showing'], c['i'], core[:20]))
check(not CORE_ABSENT,
      f'each card text carries the start of its own recorded fitment, '
      f'{len(CORE_ABSENT)} do not: {CORE_ABSENT[:3]}')

# every clipped card must get its fitment from the map, and the map's value must be
# a real fitment string rather than an empty placeholder
CLIPPED_NO_WINDOW = [c for c in CLIPPED if not window(c)]
check(CLIPPED_NO_WINDOW,
      'some clipped cards genuinely cannot supply a window from their stored text')
for c in CLIPPED_NO_WINDOW:
    check(c['url'] in FITMAP,
          f'a clipped card {c["url"].rsplit("/", 1)[-1][:44]} has its fitment in the map')
    check(bool((FITMAP.get(c['url']) or '').strip()),
          'the map supplies that card a non-empty fitment string')
# a Universal fitment is legitimately windowless; every other recovered fitment must
# parse to a window, which is what the era counts depend on
WINDOWLESS = {(c['url'], FITMAP.get(c['url'])) for c in CLIPPED_NO_WINDOW}
UNEXPLAINED = [v for u, v in WINDOWLESS if not (v or '').strip()]
check(not UNEXPLAINED, f'no recovered fitment is blank, got {UNEXPLAINED}')
WINDOWLESS_OK = [v for u, v in WINDOWLESS if v and v.startswith('(Univers')]
check(bool(WINDOWLESS_OK),
      'the recovered set includes the Universal fitments that carry no window')
check(set(WINDOWLESS_OK) == {'(Universal; Some Adaptation May Be Required)'},
      f'the windowless recovered fitments are the Universal ones, got {set(WINDOWLESS_OK)}')


# ---- honesty and provenance ----------------------------------------------
check('**We did not fit, drive or listen to any product here.**' in FLAT,
      'the article disclaims testing')
check('**This is one category, not the site.**' in FLAT,
      'the article bounds the category')
check('**Loudness is the listing\'s own label, not a measurement.**' in FLAT,
      'the article states that loudness is the listing label, not a measurement')
check('**The five unreachable products are counted, not named.**' in FLAT,
      'the article discloses that the five are not identified')
check('**We are describing what the page does, not why.**' in FLAT,
      'the article disclaims intent')
check('we make no claim about it' in FLAT, 'the article makes no intent claim')
check('so a loading state could not be mistaken for a missing product' in FLAT,
      'the article discloses the settle gate that makes the six trustworthy')
check('An earlier pass over the same filters' in FLAT,
      'the article discloses the discarded earlier pass')
check('90 cards as carrying no loudness chip' in FLAT,
      'the article gives the size of the discarded pass')

for bad in ('commission', 'affiliate', 'we may earn', 'sponsored'):
    check(bad not in FLAT.lower(), f'the article contains no {bad!r} language')

check(FLAT.count('6 December 2026') == 3,
      f'the article states the read date in all three places it belongs, '
      f'got {FLAT.count("6 December 2026")}')
check(FLAT.count('**6 December 2026**') == 2,
      f'the read date is bolded both times it appears, got {FLAT.count("**6 December 2026**")}')
check('5 December 2026' not in FLAT, 'no stale 5 December date survives in the prose')
check(D['captured'] == '2026-12-06', 'the capture is dated 6 December 2026')
check('`content/data/silverado-exhaust-loudness-2026-12-06.json`' in FLAT,
      'the article cites the capture file')
check('`content/data/count-silverado-exhaust-loudness-2026-12-06.py`' in FLAT,
      'the article cites the count script')
check(os.path.exists(DATA), 'the cited capture file exists')
check(os.path.exists(COUNT), 'the cited count script exists')

check('status: published' in BODY, 'the article is published')
check('slug: loudness-filter-covers-838-six-have-none' in BODY, 'the slug is fixed')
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
