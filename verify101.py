"""Assertions for article 101.

Two captures, both dated 2 December 2026:
  content/data/charger-intakes-2026-12-02.json          category listing JSON-LD
  content/data/charger-intakes-reviews-2026-12-02.json  review widget text, 14 pages

Every structural claim in the article is re-derived here from those files. The counting
rules are written out in this file rather than imported from the counting script, so the
two can disagree — an imported rule would only test the prose against itself.
"""
import collections
import html
import json
import re
import statistics

A = 'content/articles/101-charger-intake-reviews-pooled.md'
CAT = 'content/data/charger-intakes-2026-12-02.json'
REV = 'content/data/charger-intakes-reviews-2026-12-02.json'
CAPTURED = '2026-12-02'

src = open(A, encoding='utf-8').read()
fails = []
n = [0]


def check(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)


# ---- frontmatter -----------------------------------------------------------
fm = re.match(r'^---\n(.*?)\n---\n', src, re.S)
check(fm is not None, 'frontmatter is delimited')
head = fm.group(1) if fm else ''

import yaml  # noqa: E402

try:
    meta = yaml.safe_load(head)
    ok_yaml = isinstance(meta, dict)
except Exception as e:  # noqa: BLE001
    meta, ok_yaml = {}, False
    check(False, f'frontmatter is not valid YAML: {e}')
check(ok_yaml, 'frontmatter parses to a mapping')
check(meta.get('status') == 'draft',
      f'drafts only: article 101 must not be published, got {meta.get("status")!r}')
check(meta.get('slug') == 'charger-intake-reviews-pooled', f'slug, got {meta.get("slug")!r}')
check(str(meta.get('published')) == CAPTURED, 'published is the capture date')
check(str(meta.get('last_updated')) == CAPTURED, 'last_updated is the capture date')
check(meta.get('category') == 'Engine', f'category Engine, got {meta.get("category")!r}')
check(meta.get('vehicle') == 'sedan', f'vehicle sedan, got {meta.get("vehicle")!r}')
for key in ('title', 'seo_title', 'seo_desc', 'key_fact', 'fun_fact'):
    v = meta.get(key)
    check(isinstance(v, dict) and isinstance(v.get('en'), str) and v['en'].strip(),
          f'{key}.en is a non-empty string')
check(len(meta.get('key_fact', {}).get('en', '')) > 100, 'key_fact carries real prose')
check(len(meta.get('fun_fact', {}).get('en', '')) > 100, 'fun_fact carries real prose')

check('## EN' in src, 'has an EN section')
for gone in ('## KR', '## ES'):
    check(gone not in src, f'retired section {gone} must be absent')
for lang in ('kr', 'es'):
    check(re.search(r'^  %s:' % lang, head, re.M) is None,
          f'retired frontmatter key {lang} is absent')

FLAT = re.sub(r'\s+', ' ', src)

# ---- the captures ----------------------------------------------------------
cat = json.load(open(CAT, encoding='utf-8'))
rev = json.load(open(REV, encoding='utf-8'))
check(cat.get('captured') == CAPTURED, 'the category capture is dated 2 December 2026')
check(rev.get('captured') == CAPTURED, 'the widget capture is dated 2 December 2026')

P = cat['products']
for p in P.values():
    p['brand'] = html.unescape(p['brand'])   # the page escapes one ampersand
check(len(P) == 30, f'30 products in the category, got {len(P)}')
# 30 is one page, NOT the category. The article states "Showing 1-30 of 688" and must
# never describe the sample as the whole category.
check(cat.get('listing_total') == 688,
      f'the capture records the category total of 688, got {cat.get("listing_total")}')
# The 688 figure appears three times: the lede, the honesty section and the Sources line.
# Asserting presence alone would survive a mutation of any single copy, so assert the count.
check(FLAT.count('Showing 1-30 of 688') == 3,
      f'the article states the 688 total three times, found {FLAT.count("Showing 1-30 of 688")}')
check('We read the first page of the' in FLAT,
      'the lede describes the sample as the first page')
check('the first page of 688, not the whole category' in FLAT,
      'the honesty section says the 30 are the first page of 688')
check('those 30 products are the first page of 688' in FLAT.lower(),
      'the article says the 30 are the first page of 688')
check('all 30 products in the' not in FLAT,
      'the article does not claim to have read all 30 products in the category')
# Each capture key is the product URL's basename. Asserting this catches a record that
# was renamed or mis-keyed, which otherwise looks like a perfectly valid 30-product set.
_BAD_KEYS = [k for k, p2 in P.items() if k not in (p2.get('url') or '')]
check(not _BAD_KEYS, f'every capture key appears in its own product URL: {_BAD_KEYS}')
check(len({p2.get('url') for p2 in P.values()}) == len(P),
      'every product has a distinct URL')
check(len({p2.get('sku') for p2 in P.values()}) == len(P),
      'every product has a distinct SKU')


def spec(p, name):
    for row in p['spec']:
        k, _, v = row.partition(' = ')
        if k.strip() == name:
            return v.strip()
    return None


def engine(fit):
    m = re.search(r'(\d\.\d)L', fit)
    return m.group(1) if m else None


# ---- claim 1: thirty products, twelve combinations --------------------------
pools = collections.defaultdict(list)
for k, p in P.items():
    pools[(int(p['reviews']), p['rating'])].append(p)
check(len(pools) == 12, f'12 distinct (count, rating) combinations, got {len(pools)}')
# A mutation that changes one product's rating must move a pool, not vanish into it.
_rating_spread = collections.defaultdict(set)
for _p in P.values():
    _rating_spread[int(_p['reviews'])].add(_p['rating'])
check(all(len(v) == 1 for v in _rating_spread.values()),
      f'each count maps to exactly one rating, got '
      f'{ {c: sorted(v) for c, v in _rating_spread.items() if len(v) > 1} }')
check(len({_p['rating'] for _p in P.values()}) == 5,
      f'the category holds 5 distinct ratings, got '
      f'{sorted({_p["rating"] for _p in P.values()})}')
check('Those thirty products carry only twelve distinct rating-and-count combinations' in FLAT,
      'the article states the 30 first-page products carry 12 combinations')

# the one-to-one sentence: no count carries two ratings
by_count = collections.defaultdict(set)
for p in P.values():
    by_count[int(p['reviews'])].add(p['rating'])
check(all(len(v) == 1 for v in by_count.values()),
      'no review count carries two different ratings')
check('None of the 30 products shares a review count with a different rating' in FLAT,
      'the article states the count-to-rating pairing is one-to-one')

# ---- claim 2: six shared pools, 24 products --------------------------------
shared = {k: v for k, v in pools.items() if len(v) > 1}
covered = sum(len(v) for v in shared.values())
check(len(shared) == 6, f'6 combinations are shared, got {len(shared)}')
check(covered == 24, f'24 products sit in shared pools, got {covered}')
check('those six pools account for **24 of the 30 products**' in FLAT,
      'the article states the six pools cover 24 products')
check('Six of those twelve are each shared by more than one part number' in FLAT,
      'the article states six of twelve are shared')
# "Six of those twelve" and "those six cover" are two statements of one count in the
# same sentence; a mutation that changed only the first left both checks passing.
# Parse both numbers out of the sentence and require them to agree with each other
# and with the capture.
WORDS = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8}
sent = re.search(r'(\w+) of those twelve are each shared by more than one part number,'
                 r' and those (\w+) cover', FLAT)
check(sent is not None, 'the shared-pool sentence is locatable as one unit')
if sent:
    a = WORDS.get(sent.group(1).lower(), sent.group(1) if sent.group(1).isdigit() else None)
    b = WORDS.get(sent.group(2).lower(), sent.group(2) if sent.group(2).isdigit() else None)
    a = int(a) if a is not None else None
    b = int(b) if b is not None else None
    check(a == len(shared), f'"{sent.group(1)} of those twelve" is {len(shared)}')
    check(b is not None and b == a, f'"and those {sent.group(2)}" matches the first count {a}')
# the closing figure in that same sentence must be the disjoint coverage
cov = re.search(r'and those \w+ cover (\*\*)?(\d+)(\*\*)? of the (\d+)', FLAT)
check(cov is not None, 'the "cover N of the M products" figure is locatable')
if cov:
    check(int(cov.group(2)) == covered, f'the covered figure is {covered}')
    check(int(cov.group(4)) == len(P), f'the denominator is {len(P)}')
    # and coverage is a disjoint count, not a sum of overlapping pools
    allin = [p for p in P.values()]
    inpool = [p for p in allin if len(pools[(int(p['reviews']), p['rating'])]) > 1]
    check(len(inpool) == covered,
          f'covered is the number of products in a shared pool, got {len(inpool)}')

# Parse the pool table and check every row against the capture.
tbl = re.search(r'\| Count / rating \| Part numbers \| Engine lines \|(.+?)\n\n', src, re.S)
check(tbl is not None, 'the pool table is locatable')
rows = []
if tbl:
    for line in tbl.group(1).splitlines():
        line = line.strip()
        if not line.startswith('|') or set(line) <= set('|-: '):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) == 3:
            rows.append(cells)
print(f'  pool table rows parsed: {len(rows)}')
check(len(rows) == 6, f'the pool table has 6 data rows, got {len(rows)}')

for cells in rows:
    cnt_m = re.search(r'([\d,]+)', cells[0])
    rat_m = re.search(r'(\d\.\d)', cells[0])
    check(cnt_m is not None and rat_m is not None,
          f'pool row is parsable: {cells[0]!r}')
    if not (cnt_m and rat_m):
        continue
    cnt = int(cnt_m.group(1).replace(',', ''))
    rat = rat_m.group(1)
    key = (cnt, rat)
    check(key in pools, f'pool {key} exists in the capture')
    if key not in pools:
        continue
    # the part-number cell states how many part numbers are in the pool
    stated = re.search(r'\*\*?(\d+)\*\*?|\b(\d+)\b', cells[1])
    got = int(next(g for g in stated.groups() if g)) if stated else None
    check(got == len(pools[key]),
          f'pool {key} states {got} part numbers, capture has {len(pools[key])}')
    # the engine-lines cell must state the real displacement split. Checking only that
    # the pool exists let a mutation rewrite "3.6L ×3, 5.7L ×3, 6.4L ×3" to a wrong
    # split and still pass, because no assertion ever read that cell.
    stated_eng = {e: int(c) for e, c in re.findall(r'(\d\.\d)L ×(\d+)', cells[2])}
    real_eng = collections.Counter(engine(p['fit']) for p in pools[key])
    real_eng.pop(None, None)
    if stated_eng:
        check(stated_eng == dict(real_eng),
              f'pool {key} engine split is {dict(real_eng)}, table says {stated_eng}')
    elif re.search(r'\d\.\dL', cells[2]):
        # a displacement is mentioned without a per-engine count: it must at least be
        # a displacement that occurs in the pool
        for e in re.findall(r'(\d\.\d)L', cells[2]):
            check(e in real_eng,
                  f'pool {key} mentions {e}L but the pool has {sorted(real_eng)}')

# ---- claim 3: the nine-part pool spans three displacements ------------------
big = max(shared.values(), key=len)
check(len(big) == 9, f'the largest pool is 9 part numbers, got {len(big)}')
big_eng = collections.Counter(engine(p['fit']) for p in big)
big_eng.pop(None, None)
check(sorted(big_eng) == ['3.6', '5.7', '6.4'],
      f'the nine-part pool spans 3.6L/5.7L/6.4L, got {sorted(big_eng)}')
check(set(big_eng.values()) == {3},
      f'it holds three of each displacement, got {dict(big_eng)}')
check(len({p['brand'] for p in big}) == 1, 'the nine-part pool is one brand')
big_prices = sorted({round(float(p['price']), 2) for p in big})
check(big_prices == [405.90, 415.80, 469.80],
      f'it holds three price points, got {big_prices}')

check('nine separate AFE part numbers' in FLAT, 'the article names nine AFE part numbers')
check('three for the 3.6L, three for the 5.7L, three for the 6.4L' in FLAT,
      'the article states the three-way displacement split')
for price in ('$405.90', '$415.80', '$469.80'):
    check(price in FLAT, f'the nine-part pool price {price} is quoted')
    check(any(abs(float(p['price']) - float(price[1:])) < 0.005 for p in big),
          f'{price} is a price in the nine-part pool')
# The sentence lists the pool's prices as a set; re-derive the set from the capture so
# a drifted list is caught even when each individual figure still appears elsewhere.
_pp = re.search(r'at three different price points \(([^)]+)\)', FLAT)
check(_pp is not None, 'the nine-part price-point sentence is locatable')
if _pp:
    _quoted = sorted(float(x.replace(',', '').replace('$', ''))
                     for x in re.findall(r'\$([\d,]+\.\d\d)', _pp.group(1)))
    check(_quoted == big_prices,
          f'the price-point list is exactly {big_prices}, got {_quoted}')
    check(len(_quoted) == 3, f'the sentence names three price points, got {len(_quoted)}')

# ---- claim 4: the 500+ ceiling --------------------------------------------
over = [p for p in P.values() if int(p['reviews']) > 500]
vals = sorted({int(p['reviews']) for p in over}, reverse=True)
heads = {p['reviewsHeading'] for p in over}
check(len(over) == 8, f'8 products exceed 500 true reviews, got {len(over)}')
check(vals == [5755, 970, 845, 776], f'four distinct true values, got {vals}')
check(heads == {'500+'}, f'all eight display 500+, got {heads}')
check('Eight products clear 500 true reviews' in FLAT,
      'the article states eight products clear 500')
check('5,755, 970, 845 and 776' in FLAT, 'the article lists the four true values')
check('776-review part and a 5,755-review part both display' in FLAT
      or '776 reviews and a part with 776 reviews' in FLAT
      or 'A 776-review kit and a 5,755-review kit both show' in FLAT,
      'the article contrasts 776 and 5,755 under one displayed string')
# the table of capped products
for cnt, shown in ((5755, '500+'), (970, '500+'), (845, '500+'), (776, '500+')):
    check(f'| {cnt:,} | **{shown}** |' in src,
          f'the ceiling table lists {cnt:,} as {shown}')

# ---- claim 5: widget text identical within each pool -----------------------
R = rev['products']
check(len(R) == 14, f'14 product pages were re-read, got {len(R)}')
# every shared pool must still have at least one page in the widget capture, or the
# identity claim is being made about a pool nothing was read from
for _k in shared:
    _have = [sku for sku, r in R.items()
             if (r['jsonld_reviews'], r['jsonld_rating']) == _k]
    check(len(_have) >= 1, f'pool {_k} still has a re-read page, got {_have}')
# the three SKUs the article names individually must all be in the capture
for _sku in ('CR1589', 'CR1591', 'CR1592', 'CR3313', 'CR3310', 'CR3311',
             'CR2386', 'CR2389'):
    check(_sku in R, f'{_sku} is in the widget capture')
widgets = collections.defaultdict(set)
for sku, r in R.items():
    widgets[(r['jsonld_reviews'], r['jsonld_rating'])].add(r['raw_widget'])
for k, texts in widgets.items():
    check(len(texts) == 1, f'pool {k} renders one widget text, got {len(texts)}')
    check(len(texts.pop()) if texts else False, f'pool {k} widget is non-empty')
check(len(widgets) == 6, f'the 14 pages span all 6 shared pools, got {len(widgets)}')
# Every widget heading must be either the true count or the "500+" cap. A heading that
# drifted to an arbitrary value would otherwise pass, since nothing read it.
for _sku, _r in R.items():
    _h = _r.get('heading')
    _true = int(_r['jsonld_reviews'])
    _ok = (_h == str(_true)) or (_true > 500 and _h == '500+')
    check(_ok, f'{_sku} heading {_h!r} is the true count {_true} or the 500+ cap')
check(set(widgets) == set(shared), 'the pools re-read are exactly the shared pools')
check('character-for-character identical' in FLAT,
      'the article states the widget text is identical within pools')
_nh = re.search(r'(\w+) independent histograms do not line up', FLAT)
check(_nh is not None, 'the histogram-count sentence is locatable')
if _nh:
    _w = {'five': 5, 'six': 6, 'seven': 7}
    check(_w.get(_nh.group(1).lower(), -1) == len(widgets),
          f'"{_nh.group(1)} histograms" must be the {len(widgets)} pools read')
for sku_pool in (('CR1589', 'CR1591', 'CR1592'), ('CR3313', 'CR3310', 'CR3311'),
                 ('CR2386', 'CR2389')):
    texts = {R[s]['raw_widget'] for s in sku_pool if s in R}
    check(len(texts) == 1, f'{sku_pool} render one identical widget')
check('82% / 14% / 2% / 0% / 1%' in FLAT, 'the 227 pool histogram is quoted')
check('63% / 26% / 6% / 2% / 3%' in FLAT, 'the 5,755 pool histogram is quoted')
check('83% / 13% / 2% / 3% / 0%' in FLAT, 'the 198 pool histogram is quoted')
# and those three histograms must be the ones the capture holds
def hist(sku):
    r = R.get(sku)
    if not r or not r.get('dist'):
        return 'MISSING'
    return '/'.join(str(r['dist'][k]) for k in ('5', '4', '3', '2', '1'))
check(hist('CR1589') == '82/14/2/0/1', f'227 histogram from capture, got {hist("CR1589")}')
check(hist('CR3313') == '63/26/6/2/3', f'5755 histogram from capture, got {hist("CR3313")}')
check(hist('CR2386') == '83/13/2/3/0', f'198 histogram from capture, got {hist("CR2386")}')
# the pooled histograms must be distinct from each other, or the claim is trivial
hists = {k: hist(v[0]['sku'] if False else next(iter(R)) ) for k in []}
distinct_hists = {''.join(str(R[s]['dist'][x]) for x in '54321') for s in R}
check(len(distinct_hists) == 6,
      f'there are 6 distinct histograms, one per pool, got {len(distinct_hists)}')

# ---- claim 6: percentages that do not sum to 100 ---------------------------
bad = {sku: r['dist_sum'] for sku, r in R.items() if r['dist_sum'] != 100}
check(sorted(set(bad.values())) == [99, 101],
      f'star bars sum to 99 and 101 somewhere, got {sorted(set(bad.values()))}')
p99 = [s for s, v in bad.items() if v == 99]
p101 = [s for s, v in bad.items() if v == 101]
check(len(p99) == 3, f'the 227 pool is the 99% one, got {p99}')
check(all(R[s]['jsonld_reviews'] == 227 for s in p99), 'every 99% widget is a 227 pool page')
check(len(p101) == 2, f'the 198 pool is the 101% one, got {p101}')
check(all(R[s]['jsonld_reviews'] == 198 for s in p101), 'every 101% widget is a 198 pool page')
check('82 + 14 + 2 + 0 + 1 = 99' in FLAT, 'the article shows the 99% arithmetic')
check('83 + 13 + 2 + 3 + 0 = 101' in FLAT, 'the article shows the 101% arithmetic')

# ---- claim 7: the 182 pool's count against its own heading -----------------
mism = {sku: (r['heading'], r['widget_count']) for sku, r in R.items()
        if r['heading'] and r['widget_count'] and not r['widget_count'].endswith('+')
        and r['heading'] != r['widget_count']}
check(len(mism) == 2, f'two pages show the heading/count mismatch, got {mism}')
check(all(h == '182' and w == '183' for h, w in mism.values()),
      f'the mismatch is 182 vs 183, got {set(mism.values())}')
check(all(R[s]['jsonld_reviews'] == 182 for s in mism),
      'the mismatched pages both belong to the 182 pool')
check('Customer Reviews (182)' in FLAT, 'the article quotes the 182 heading')
check('4.7 out of 5 / 183 customer ratings' in FLAT, 'the article quotes the 183 count')
check('184-character widget' in FLAT,
      'the article scopes the 183 to the widget rather than a carousel')
# that scoping must be true: the widget that carried 183 must be short
for s in mism:
    check(len(R[s]['raw_widget']) < 400,
          f'{s} widget is the narrow summary, got {len(R[s]["raw_widget"])} chars')

# ---- claim 8: the vacuous spec field --------------------------------------
types = collections.Counter(spec(p, 'Cold Air Intake Type') for p in P.values())
check(types == collections.Counter({'Cold Air Intake': 30}),
      f'the type field has one value on all 30, got {dict(types)}')
check('`Cold Air Intake Type` reads "Cold Air Intake" on all 30 products' in FLAT,
      'the article states the type field is vacuous on all 30')
check('All thirty.' in FLAT, 'the article emphasises all thirty')
check('the real specification space is four' in FLAT,
      'the article reduces the real spec space to four fields')

# ---- claim 9: spec row counts ---------------------------------------------
rc = collections.Counter(len(p['spec']) for p in P.values())
check(rc[5] == 29 and rc[4] == 1, f'29 publish 5 rows and 1 publishes 4, got {dict(rc)}')
total_rows = sum(len(p['spec']) for p in P.values())
check(total_rows == 149, f'149 spec rows in total, got {total_rows}')
four = [p for p in P.values() if len(p['spec']) == 4]
check(len(four) == 1, 'exactly one product publishes four rows')
if four:
    f0 = four[0]
    check(f0['brand'] == 'Store Brand', f'the 4-row product is the store brand, got {f0["brand"]!r}')
    check(not any(r.startswith('Brand') for r in f0['spec']),
          'it omits the Brand row')
check('Twenty-nine products publish all five rows' in FLAT,
      'the article states 29 publish all five')
check('One publishes four' in FLAT, 'the article states one publishes four')
check('the store-brand listing' in FLAT, 'the article identifies it as the store brand')

# ---- claim 10: filter split and medians -----------------------------------
for ft, want_n in (('Oiled', 17), ('Dry', 13)):
    v = sorted(float(p['price']) for p in P.values()
               if spec(p, 'Cold Air Intake Filter Type') == ft)
    check(len(v) == want_n, f'{ft} count is {want_n}, got {len(v)}')
    med = statistics.median(v)
    check(f'${med:.2f}' in FLAT, f'the {ft.lower()} median ${med:.2f} is quoted')
    check(f'**{want_n}**' in FLAT or f'{want_n} {ft.lower()}' in FLAT or
          f'{want_n} {"oiled" if ft == "Oiled" else "dry"}' in FLAT,
          f'the {ft} count is stated')
check('Filter type: 17 oiled, 13 dry' in FLAT, 'the article states 17 oiled and 13 dry')

oiled_ex = sorted(float(p['price']) for p in P.values()
                  if spec(p, 'Cold Air Intake Filter Type') == 'Oiled'
                  and p['brand'] != 'SR Performance')
check(len(oiled_ex) == 14, f'14 oiled kits remain after removing SR, got {len(oiled_ex)}')
check(f'${statistics.median(oiled_ex):.2f}' in FLAT,
      f'the oiled median excluding SR is ${statistics.median(oiled_ex):.2f}')
oiled_med = statistics.median(sorted(float(p['price']) for p in P.values()
                                     if spec(p, 'Cold Air Intake Filter Type') == 'Oiled'))
dry_med = statistics.median(sorted(float(p['price']) for p in P.values()
                                   if spec(p, 'Cold Air Intake Filter Type') == 'Dry'))
check(abs((dry_med - statistics.median(oiled_ex)) - 17.07) < 0.02,
      'the quoted ~$17 gap is the dry median minus the ex-SR oiled median')
check('roughly **$17**' in FLAT, 'the article states the ~$17 gap')

# the three SR prices
sr = sorted(float(p['price']) for p in P.values() if p['brand'] == 'SR Performance')
check(sr == [119.99, 129.99, 143.99], f'the three SR prices, got {sr}')
for pr in sr:
    check(f'${pr:.2f}' in FLAT, f'the SR price ${pr:.2f} is quoted')

# tube material
tubes = collections.Counter(spec(p, 'Cold Air Intake Tube Material') for p in P.values())
check(tubes['Plastic'] == 22 and tubes['Aluminum'] == 6 and tubes['Carbon Fiber'] == 2,
      f'tube materials are 22/6/2, got {dict(tubes)}')
check('Tube material: 22 plastic, 6 aluminum, 2 carbon fibre' in FLAT,
      'the article states the tube breakdown')

# tuning
tune = collections.Counter(spec(p, 'Air Intake Tuning Requirements') for p in P.values())
check(tune['No Tune Required'] == 26, f'26 say no tune, got {tune["No Tune Required"]}')
check(f'Tuning: {tune["No Tune Required"]} say' in FLAT,
      f"the stated no-tune count is the capture's {tune['No Tune Required']}")
check(f'{tune["No Tune Required, But Recommended"]} say "No Tune Required, But Recommended"'
      in FLAT, "the stated tune-recommended count is the capture's")
check(tune['No Tune Required, But Recommended'] == 4,
      f'4 recommend a tune, got {tune["No Tune Required, But Recommended"]}')
recommended = sorted(float(p['price']) for p in P.values()
                     if spec(p, 'Air Intake Tuning Requirements') == 'No Tune Required, But Recommended')
check(recommended == [119.99, 129.99, 143.99, 423.00],
      f'the four tune-recommended prices, got {recommended}')
check('$423.00' in FLAT, 'the one non-SR tune-recommended price is quoted')
# the cheapest part overall must be one of the tune-recommended four
cheapest = min(P.values(), key=lambda x: float(x['price']))
check(float(cheapest['price']) == 119.99, f'cheapest is $119.99, got {cheapest["price"]}')
check(spec(cheapest, 'Air Intake Tuning Requirements') == 'No Tune Required, But Recommended',
      'the cheapest part is NOT in the strict no-tune set')
check('**$119.99** SR Performance kit, is not one of them' in FLAT,
      'the article says the $119.99 kit is not in the strict set')

# price spread
allp = sorted(float(p['price']) for p in P.values())
check(abs(allp[-1] / allp[0] - 6.30) < 0.01, f'the spread is 6.3x, got {allp[-1]/allp[0]:.2f}')
check('**6.3× spread**' in FLAT, 'the article states the 6.3x spread')
check(f'median\nof **${statistics.median(allp):.2f}**' in src,
      f'the median price ${statistics.median(allp):.2f} is quoted as the median')
_nums = set(re.findall(r'median[^.]{0,40}?\$(\d[\d,]*\.\d\d)', FLAT))
check(f'{statistics.median(allp):.2f}' in _nums,
      f'a median sentence states ${statistics.median(allp):.2f}, got {sorted(_nums)}')
check('$119.99 to $755.99' in FLAT, 'both price extremes are quoted')

# brand counts
brands = collections.Counter(p['brand'] for p in P.values())
for b, c in (('AFE', 15), ('K&N', 5), ('SR Performance', 3), ('Injen', 3),
             ('JLT', 2), ('Corsa Performance', 1), ('Store Brand', 1)):
    check(brands[b] == c, f'{b} count is {c}, got {brands[b]}')
check('AFE 15, K&N 5, SR Performance 3, Injen 3, JLT 2, Corsa 1, Store Brand 1' in FLAT,
      'the article lists the brand counts')

# ---- the span of the 5,755 pool -------------------------------------------
pool3 = shared[(5755, '4.4')]
fits = sorted(p['fit'] for p in pool3)
check(any('3.5L' in f for f in fits), 'the 5,755 pool contains a 3.5L')
check(any('5.7L' in f for f in fits), 'the 5,755 pool contains a 5.7L')
check(any('6.4L' in f for f in fits), 'the 5,755 pool contains a 6.4L')
check(any('06-10' in f for f in fits), 'the 5,755 pool reaches back to 2006-2010')
check('2006–2010 3.5L' in FLAT, 'the article names the 2006-2010 3.5L fitment')

# ---- the honesty section ---------------------------------------------------
check('We did not fit, drive or test any of these intakes' in FLAT,
      'discloses that nothing was fitted, driven or tested')
check('We opened 14 of the 30 pages, not all 30' in FLAT,
      'discloses the 14-of-30 page sample')
check('Family-level review aggregation is a normal retail pattern' in FLAT,
      'does not allege intent')
check('a shared score is not evidence that any individual review is inauthentic' in FLAT,
      'does not claim the reviews are fake')
check('6.3× price spread is not a performance comparison' in FLAT,
      'does not imply price buys performance')
check('artifact of the page\'s HTML entities and not a finding' in FLAT,
      'the ampersand artifact is disclosed as our own, not a site defect')

# ---- things the article must not do ---------------------------------------
WITHDRAWN = ('We tested', 'we tested', 'we measured', 'we installed', 'We installed',
             'we fitted', 'We fitted one', 'we drove', 'We drove', 'we weighed',
             'may earn a commission', '<iframe')
for banned in WITHDRAWN:
    check(banned not in src, f'must not appear: {banned!r}')
check('commission' not in src.lower(), 'no commission language anywhere')

# ---- the counting script agrees -------------------------------------------
import subprocess  # noqa: E402
import sys  # noqa: E402

r = subprocess.run([sys.executable, 'content/data/count-charger-intakes-2026-12-02.py'],
                   capture_output=True, text=True)
check(r.returncode == 0, f'the counting script runs clean: {r.stderr[:300]}')
out = r.stdout
for line in ('products in the category: 30',
             'distinct (count, rating) combinations: 12',
             'combinations shared by >1 part number: 6',
             'products covered by shared combinations: 24',
             'largest pool size: 9',
             'products above 500 true reviews: 8',
             'distinct true values: [5755, 970, 845, 776]',
             'pages re-read: 14',
             'row counts: {4: 1, 5: 29}',
             'total rows: 149'):
    check(line in out, f'the counting script reports: {line}')

# ---- data files are cited and dates consistent ---------------------------
import os  # noqa: E402
check('charger-intakes-2026-12-02.json' in src, 'the category data file is cited')
check('charger-intakes-reviews-2026-12-02.json' in src, 'the widget data file is cited')
for _f in re.findall(r'(charger-intakes[a-z0-9\-]*\.json)', src):
    check(os.path.exists(os.path.join('content/data', _f)),
          f'the cited data file {_f} exists on disk')
check('count-charger-intakes-2026-12-02.py' in src, 'the counting script is cited')
check('2026-12-01' not in src, 'no drifted capture date')
check('category on **2 December 2026**' in FLAT,
      'the body dates the category read 2 December 2026')
check(src.count('2 December 2026') >= 3,
      f'the capture date is stated repeatedly, got {src.count("2 December 2026")}')


print()
print(f'assertions checked: {n[0]}')
if fails:
    print(f'FAILURES: {len(fails)}')
    for f in fails:
        print(f'  FAIL {f}')
    raise SystemExit(1)
print('0 failures')
