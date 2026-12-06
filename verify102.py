#!/usr/bin/env python3
"""Verify every claim in article 102 against the two captured data files.

Article: content/articles/102-silverado-intake-500-plus-ceiling.md

The verifier re-derives each figure from the JSON rather than searching the article for a
number and confirming the number is in the JSON. Where a claim is comparative ("more
products over the line than the sister site") both sides are computed here.

Run: python3 verify102.py
"""
import collections
import json
import os
import re
import statistics
import sys

A = 'content/articles/102-silverado-intake-500-plus-ceiling.md'
SLV = 'content/data/silverado-intakes-2026-12-06.json'
CHG = 'content/data/charger-intakes-2026-12-02.json'
CHR = 'content/data/charger-intakes-reviews-2026-12-02.json'
COUNT = 'content/data/count-silverado-intakes-2026-12-06.py'

fails = []
n = 0


def check(ok, msg):
    global n
    n += 1
    if not ok:
        fails.append(msg)


raw = open(A, encoding='utf-8').read()
# Strip the YAML block so prose assertions cannot be satisfied by frontmatter text.
body = raw.split('---', 2)[2] if raw.startswith('---') else raw
FLAT = re.sub(r'\s+', ' ', body)
FRONT = raw.split('---')[1] if raw.startswith('---') else ''

slv = json.load(open(SLV, encoding='utf-8'))
chg = json.load(open(CHG, encoding='utf-8'))
chr_ = json.load(open(CHR, encoding='utf-8'))

S = slv['products']
C = chg['products']
CR = chr_['products']

# ---- file and metadata ------------------------------------------------------
check(os.path.exists(SLV), 'the Silverado capture exists')
check(slv['captured'] == '2026-12-06', f'silverado capture dated 6 Dec, got {slv["captured"]}')
check('status: published' in FRONT, 'the article is published')
check('vehicle: truck' in FRONT, 'the article is filed under truck')
check('category: Engine' in FRONT, 'the article is filed under Engine')
check('slug: silverado-intake-500-plus-ceiling' in FRONT, 'the slug is unchanged and stable')
check('2026-12-06' in FRONT, 'the frontmatter carries the capture date')
check(FLAT.count('6 December 2026') == 3,
      f'all three body mentions of the capture date read 6 December, got '
      f'{FLAT.count("6 December 2026")}')
check(re.sub(r'\s+', ' ', FRONT).count('6 December 2026') == 1
      or '2026-12-06' in FRONT,
      'the frontmatter carries the capture date')

# ---- claim 1: the sample is one page ---------------------------------------
check(len(S) == 30, f'30 cards in the capture, got {len(S)}')
check(slv.get('listing_total') == 516, f'the category total is 516, got {slv.get("listing_total")}')
check(FLAT.count('Showing 1-30 of 516') == 2,
      f'the article states the 516 total twice, got {FLAT.count("Showing 1-30 of 516")}')
check(FLAT.count('516') == 4,
      f'every mention of 516 is accounted for, got {FLAT.count("516")}')
check('516' in FLAT and 'first page of 516' in FLAT,
      'the honesty section says the 30 are the first page of 516')
check(not re.search(r'read all 30 products', FLAT, re.I),
      'the article does not claim to have read the whole category')
check('every card on the first page' in FLAT,
      'the article scopes the reading to cards on the first page')
check(not re.search(r'all 516', FLAT), 'the article does not claim to have read all 516')

# ---- claim 2-4: seventeen over 500, six values, one string ------------------
over = [p for p in S.values() if int(p['reviews']) > 500]
vals = sorted({int(p['reviews']) for p in over})
heads = {p['reviews_heading'] for p in over}

check(len(over) == 17, f'17 products clear 500 reviews, got {len(over)}')
check(FLAT.count('17 products clear 500 reviews') == 1,
      'the article states the 17 in prose')
check(re.sub(r'\s+', ' ', FRONT).count('Seventeen of the 30') == 1,
      'the key_fact states the seventeen')
check(FLAT.count('Seventeen products, six numbers, one string') == 1,
      'the section heading states the seventeen')
check(vals == [882, 883, 2158, 2817, 2819, 2820], f'the six true values, got {vals}')
check(heads == {'500+'}, f'every one of them displays 500+, got {heads}')
check(len(vals) == 6, f'six distinct values, got {len(vals)}')

span = vals[-1] / vals[0]
check(round(span, 1) == 3.2, f'the span is 3.2x, got {span:.2f}')
under = vals[-1] / 500
check(round(under, 1) == 5.6, f'the top is understated 5.6x against the printed 500, got {under:.2f}')


def has_num(text, value, kind='int'):
    """Is `value` present as its own token, in either plain or comma form?"""
    if kind == 'int':
        pat = r'(?<![\d.])' + (f'{value:,}|{value}') + r'(?![\d.])'
    else:
        pat = r'(?<![\d.])' + re.escape(str(value)) + r'(?![\d.])'
    return re.search(pat, text) is not None


for v in vals:
    check(has_num(FLAT, v), f'the true count {v} appears in the article')
check(FLAT.count('3.2×') == 3, f'the 3.2x span appears three times, got {FLAT.count("3.2×")}')
check(FLAT.count('5.6×') == 2,
      f'the 5.6x understatement appears twice, got {FLAT.count("5.6×")}')

# the table must map each value to the right number of products
by_val = collections.defaultdict(list)
for p in over:
    by_val[int(p['reviews'])].append(p)
expect_counts = {2820: 3, 2819: 1, 2817: 5, 2158: 1, 883: 3, 882: 4}
for v, want in expect_counts.items():
    got = len(by_val[v])
    check(got == want, f'value {v} has {want} products, got {got}')
    row = re.search(r'\|\s*\*\*' + f'{v:,}' + r'\*\*\s*\|\s*\*\*500\+\*\*\s*\|\s*(\d+)\s*\|', body)
    check(row is not None, f'the table has a row for {v}')
    if row:
        check(int(row.group(1)) == want,
              f'the table row for {v} says {want} products, got {row.group(1)}')

# brand attribution in the table
for v, want_brand in ((2820, 'S&B'), (2819, 'S&B'), (2817, 'S&B'),
                      (2158, 'K&N'), (883, 'RedRock'), (882, 'RedRock')):
    got = {p['brand'] for p in by_val[v]}
    check(got == {want_brand}, f'the {v} pool is all {want_brand}, got {got}')
    row = re.search(r'\|\s*\*\*' + f'{v:,}' + r'\*\*\s*\|\s*\*\*500\+\*\*\s*\|\s*\d+\s*\|\s*(\S+)\s*\|',
                    body)
    check(row is not None and row.group(1) == want_brand,
          f'the table row for {v} names {want_brand}, got {row.group(1) if row else None}')

# ---- claim 5: the S&B three-review split -----------------------------------
sb = [p for p in S.values() if p['brand'] == 'S&B']
check(len(sb) == 9, f'nine S&B kits, got {len(sb)}')
sb_dist = collections.Counter(int(p['reviews']) for p in sb)
check(dict(sb_dist) == {2817: 5, 2819: 1, 2820: 3},
      f'S&B split is 5/1/3, got {dict(sb_dist)}')
check('2,817 — five kits' in FLAT, 'the article lists 2,817 as five kits')
check('2,819 — one kit' in FLAT, 'the article lists 2,819 as one kit')
check('2,820 — three kits' in FLAT, 'the article lists 2,820 as three kits')

# the widget sample is 8 of 9 S&B pages, not 9. The article must not say nine.
sb_w = [p for p in sb if p['widget']]
check(len(sb_w) == 8, f'eight S&B pages carry a widget, got {len(sb_w)}')
check('eight of those nine S&B pages' in FLAT,
      'the article says eight of the nine S&B pages were re-read')
check('all nine S&B pages and read every review widget' not in FLAT,
      'the article does not claim all nine S&B pages were re-read')

# the two S&B widget texts differ only in Bang For Your Buck, and only in the 2,820 pool
sbj = [p for p in sb_w]
sb_texts = {p['widget_raw'] for p in sbj}
check(len(sb_texts) == 2, f'two distinct S&B widget texts, got {len(sb_texts)}')
bfb = {p['widget']['subscores']['Bang For Your Buck'] for p in sbj}
check(bfb == {4.5, 4.6}, f'the two texts differ on BFB 4.5/4.6, got {sorted(bfb)}')
for field in ('dist', 'install'):
    got = {json.dumps(p['widget'][field], sort_keys=True) for p in sbj}
    check(len(got) == 1, f'every S&B widget agrees on {field}, got {got}')
for field in ('Performance Gain', 'Fit', 'Quality'):
    got = {p['widget']['subscores'][field] for p in sbj}
    check(len(got) == 1, f'every S&B widget agrees on {field}, got {got}')
check({p['widget']['count_shown'] for p in sbj} == {'500+'},
      'every S&B widget shows 500+ even where the JSON-LD differs')

# the BFB split is confined to the 2,820 pool, and the 4.5 belongs to the 19-26 6.2L kit
low_bfb = [p for p in sbj if p['widget']['subscores']['Bang For Your Buck'] == 4.5]
check({int(p['reviews']) for p in low_bfb} <= {2817, 2819, 2820},
      'the 4.5 pages are all inside the S&B pools')
hi_bfb_2820 = [p for p in sbj if int(p['reviews']) == 2820
               and p['widget']['subscores']['Bang For Your Buck'] == 4.6]
check(len(hi_bfb_2820) == 2, f'two of the three 2,820 kits score 4.6, got {len(hi_bfb_2820)}')
check({p['fit'] for p in hi_bfb_2820} == {'14-16 5.3L Silverado 1500'},
      f'the two 4.6 kits are the 14-16 5.3L pair, got {[p["fit"] for p in hi_bfb_2820]}')
lo_2820 = [p for p in sbj if int(p['reviews']) == 2820
           and p['widget']['subscores']['Bang For Your Buck'] == 4.5]
check(len(lo_2820) == 1, f'one of the three 2,820 kits scores 4.5, got {len(lo_2820)}')
check(lo_2820 and lo_2820[0]['fit'] == '19-26 6.2L Silverado 1500',
      f'the 4.5 kit is the 19-26 6.2L, got {[p["fit"] for p in lo_2820]}')
check(FLAT.count('4.5 on Bang For Your Buck') == 1
      and '19-26 6.2L' in FLAT,
      'the article names the 4.5 kit by fitment')
check(FLAT.count('Bang For Your Buck, 4.5 against 4.6') == 1,
      'the article states the 4.5/4.6 BFB split once')
check('14-16 5.3L' in FLAT, 'the article names the two 4.6 kits by fitment')

# the stability probe lives in the capture and must be non-vacuous
bp = (slv.get('stability') or {}).get('bfb_probe') or {}
check(bp.get('complete_runs') == 3,
      f'the BFB probe completed 3 runs, got {bp.get("complete_runs")}')
check(bp.get('stable') is True, 'every 2,820 page held its BFB value across runs')
check(set((bp.get('per_page') or {}).values()) == {'4.5', '4.6'},
      f'the probe recorded both values, got {bp.get("per_page")}')
check(len(bp.get('per_page') or {}) == 3,
      f'the probe covers all three 2,820 pages, got {len(bp.get("per_page") or {})}')
check('three times each' in FLAT, 'the article states the three-reload probe on those pages')

# ---- claim 6: nine distinct widgets across 25 pages ------------------------
# every captured widget must carry both the parsed form and the raw text; a record with
# one but not the other is a broken capture, and every widget assertion below depends on it.
check(all((p.get('widget') is not None) == ('widget_raw' in p and p['widget_raw'] is not None)
          for p in S.values()),
      'every product carries both a parsed widget and its raw text, or neither')
W = {k: p for k, p in S.items() if p.get('widget') and p.get('widget_raw')}
check(len(W) == 25, f'25 pages re-read, got {len(W)}')
if len(W) == 0:
    print(f'assertions checked: {n}')
    for f in fails:
        print(f'  FAIL {f}')
    raise SystemExit(1)
texts = {p['widget_raw'] for p in W.values()}
check(len(texts) == 9, f'nine distinct widget texts, got {len(texts)}')
check(FLAT.count('nine distinct widget texts') == 1,
      'the article states nine distinct widget texts once')
check(FLAT.count('nine distinct widget') == 2,
      f'both the heading and the prose say nine distinct widget texts, got '
      f'{FLAT.count("nine distinct widget")}')
check(FLAT.count('Ten of the eleven count pools render one text apiece') == 1,
      'the article says ten of eleven pools render one text')
check(FLAT.count('We opened 25 of the 30 pages') == 1,
      'the article states the 25-of-30 sample')
check(FLAT.count('Across the 25 product pages we re-read') == 1,
      'the widget sample is stated as 25 pages')

# the per-pool table
pool = collections.defaultdict(lambda: [0, set()])
for p in W.values():
    k = int(p['reviews'])
    pool[k][0] += 1
    pool[k][1].add(p['widget_raw'])
for v, (pages, ts) in pool.items():
    row = re.search(r'\|\s*' + f'{v:,}' + r'\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|', body)
    check(row is not None, f'the widget table has a row for {v}')
    if row:
        check(int(row.group(1)) == pages,
              f'the {v} row says {pages} pages, got {row.group(1)}')
        check(int(row.group(2)) == len(ts),
              f'the {v} row says {len(ts)} distinct texts, got {row.group(2)}')
check(pool[2820][0] == 3 and len(pool[2820][1]) == 2,
      'the 2,820 pool is the one with two texts')

# ---- claim 7: the histogram sums -------------------------------------------
sums = collections.Counter(p['widget']['dist_sum'] for p in W.values())
check(sums[101] == 16, f'16 widgets sum to 101%, got {sums[101]}')
check(sums[99] == 2, f'2 widgets sum to 99%, got {sums[99]}')
check(sums[100] == 7, f'7 widgets sum to 100%, got {sums[100]}')
check(sum(sums.values()) == 25, f'all 25 accounted for, got {sum(sums.values())}')
check(FLAT.count('Sixteen of the 25 widgets') == 1,
      'the article states 16 of 25 sum to 101%')
check(FLAT.count('| **101%** | 16 |') == 1, 'the sum table says 16 pages sum to 101%')
check(FLAT.count('| **99%** | 2 |') == 1, 'the sum table says 2 pages sum to 99%')

# the 101 group is exactly the 500+ group
g101 = {int(p['reviews']) for p in W.values() if p['widget']['dist_sum'] == 101}
check(g101 == {882, 883, 2158, 2817, 2819, 2820},
      f'every count over 500 sums to 101 and only they do, got {sorted(g101)}')
check(g101 == set(vals),
      'the 101% group and the 500+ group are the same six values')

# the RedRock bars are 68/20/7/2/4
rr = [p for p in W.values() if p['brand'] == 'RedRock']
check(len(rr) == 7, f'seven RedRock pages carry a widget, got {len(rr)}')
rr_bars = {tuple(p['widget']['dist'][k] for k in ('5', '4', '3', '2', '1')) for p in rr}
check(rr_bars == {(68, 20, 7, 2, 4)}, f'the RedRock bars are 68/20/7/2/4, got {rr_bars}')
check('68 / 20 / 7 / 2 / 4' in FLAT, 'the article quotes the RedRock bars')

# ---- claim 8: the bars disagree with the printed average -------------------
bad = []
for p in W.values():
    d = p['widget']['dist']
    calc = sum(int(k) * v for k, v in d.items()) / sum(d.values())
    if round(calc, 1) != float(p['widget']['rating_shown']):
        bad.append((p, calc))
check(len(bad) == 7, f'7 pages round away from their printed average, got {len(bad)}')
for p, calc in bad:
    check(p['brand'] == 'RedRock', f'the mismatched page is RedRock, got {p["brand"]}')
    check(round(calc, 3) == 4.446, f'the recomputed mean is 4.446, got {calc:.3f}')
    check(float(p['widget']['rating_shown']) == 4.5,
          f'the printed average is 4.5, got {p["widget"]["rating_shown"]}')
check(len(re.findall(r'4\.446(?!\d)', FLAT)) == 2,
      f'the recomputed mean 4.446 appears twice, got '
      f'{len(re.findall(r"4[.]446(?!d)", FLAT))}')
check(len(re.findall(r'the mean is 4\.446(?!\d)', FLAT)) == 1,
      'the article computes the mean as 4.446 once')
check(FLAT.count('seven of those pages') == 1, 'the article says seven of those pages')
check('The page prints **4.5**' in FLAT, 'the article says the page prints 4.5')

# the S&B pool DOES reconcile, which is what makes the contrast meaningful
sbrec = [p for p in W.values() if p['brand'] == 'S&B']
for p in sbrec:
    d = p['widget']['dist']
    calc = sum(int(k) * v for k, v in d.items()) / sum(d.values())
    check(round(calc, 1) == float(p['widget']['rating_shown']),
          f'S&B {p["order"]} reconciles ({calc:.3f} -> {round(calc, 1)} vs '
          f'{p["widget"]["rating_shown"]})')
check('86/11/2/1/1 gives 4.782' in FLAT, 'the article shows the S&B pool reconciling')

# ---- claim 9: photo counts -------------------------------------------------
have = [p for p in S.values() if p['photos'] is not None]
check(len(have) == 29, f'29 cards publish a photo count, got {len(have)}')
xs = [int(p['reviews']) for p in have]
ys = [int(p['photos']) for p in have]
mx, my = statistics.mean(xs), statistics.mean(ys)
num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
den = (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** 0.5
r = num / den
check(round(r, 2) == 0.28, f'pearson r is 0.28, got {r:.3f}')
check(FLAT.count('r = 0.28') == 3,
      f'the correlation appears three times as r = 0.28, got {FLAT.count("r = 0.28")}')

big = [p for p in have if int(p['reviews']) > 500]
small = [p for p in have if int(p['reviews']) <= 500]
check(min(int(p['photos']) for p in big) == 4,
      f'the least-photographed 500+ card has 4, got {min(int(p["photos"]) for p in big)}')
check(max(int(p['photos']) for p in big) == 468,
      f'the most-photographed 500+ card has 468, got {max(int(p["photos"]) for p in big)}')
check(min(int(p['photos']) for p in small) == 10,
      f'the least-photographed sub-500 card has 10, got {min(int(p["photos"]) for p in small)}')
check(max(int(p['photos']) for p in small) == 236,
      f'the most-photographed sub-500 card has 236, got {max(int(p["photos"]) for p in small)}')
check('4 to 468' in FLAT, 'the article states the 500+ photo range')
check('10 to 236' in FLAT, 'the article states the sub-500 photo range')

top = max(have, key=lambda p: int(p['photos']))
check(int(top['reviews']) == 2158 and top['brand'] == 'K&N',
      f'the most-photographed card is the K&N at 2,158, got {top["brand"]} {top["reviews"]}')
check('K&N kit at 2,158 reviews and 468' in FLAT,
      'the article names the most-photographed card')
low = [p for p in big if int(p['photos']) == 4]
check(len(low) == 1 and int(low[0]['reviews']) == 2819,
      f'the 4-photo card is the 2,819 kit, got {[(p["reviews"], p["photos"]) for p in low]}')
check('2,819 reviews and **4** photos' in FLAT, 'the article names the 4-photo card')

# ---- claim 10: the sister-site comparison ----------------------------------
cover = [p for p in C.values() if int(p['reviews']) > 500]
cvals = sorted({int(p['reviews']) for p in cover})
check(len(cover) == 8, f'8 Charger products clear 500, got {len(cover)}')
check(cvals == [776, 845, 970, 5755], f'the Charger values are 776/845/970/5755, got {cvals}')
check({p['reviewsHeading'] for p in cover} == {'500+'},
      'every Charger product over 500 also shows 500+')
check('776, 845, 970 and 5,755' in FLAT, 'the article lists the four Charger values')
check('8 of 30 products clear 500' in FLAT, 'the article states 8 of 30 on the Charger side')
check('17 against 8' in FLAT, 'the article compares 17 against 8')
check('6 against 4' in FLAT, 'the article compares 6 values against 4')
check(len(over) > len(cover), 'the Silverado category really does have more over 500')
check(len(vals) > len(cvals), 'the Silverado category really does hide more values')
check(not re.search(r'we read all 30 products in the\s+AmericanMuscle', FLAT, re.I),
      'the article does not repeat the old whole-category framing for the sister site')
check(chg.get('listing_total') == 688,
      f'the Charger capture records 688, got {chg.get("listing_total")}')

# ---- claim 11: reload stability -------------------------------------------
st = slv.get('stability') or {}
check(st.get('reloads') == 3, f'the stability test reloaded 3 times, got {st.get("reloads")}')
check(st.get('cards_compared') == 30, f'it compared 30 cards, got {st.get("cards_compared")}')
check(st.get('all_cards_identical') is True, 'every card was identical across reloads')
check(st.get('sb_kits_checked') == 9, f'it checked 9 S&B kits, got {st.get("sb_kits_checked")}')
vals_per = st.get('sb_values_per_kit') or {}
check(len(vals_per) == 9, f'nine S&B kits recorded, got {len(vals_per)}')
for k, v in vals_per.items():
    check(len(v) == 3 and len(set(v)) == 1,
          f'the kit values are 3 identical runs: {k[:40]} -> {v}')
# non-vacuity: the stability test must not have "passed" on an empty comparison
check(st.get('cards_compared', 0) > 0 and len(vals_per) > 0,
      'the stability result is not vacuous')
check(FLAT.count('all 30 cards') == 1 and FLAT.count('three times') >= 2,
      'the article describes the three-reload, 30-card test')
check(FLAT.count('every one returned the same') == 1,
      'the article says every card returned the same count')

# ---- claim 12: pooling ------------------------------------------------------
for label, prods, rk in (('silverado', S, 'reviews'), ('charger', C, 'reviews')):
    pools = collections.defaultdict(list)
    for p in prods.values():
        pools[(int(p[rk]), p.get('rating'))].append(p)
    shared = {k: v for k, v in pools.items() if len(v) > 1}
    covered = sum(len(v) for v in shared.values())
    if label == 'silverado':
        check(len(pools) == 11, f'silverado has 11 combos, got {len(pools)}')
        check(len(shared) == 6, f'silverado has 6 shared pools, got {len(shared)}')
        check(covered == 25, f'silverado pools cover 25, got {covered}')
    else:
        check(len(pools) == 12, f'charger has 12 combos, got {len(pools)}')
        check(len(shared) == 6, f'charger has 6 shared pools, got {len(shared)}')
        check(covered == 24, f'charger pools cover 24, got {covered}')

# ---- the blank brand --------------------------------------------------------
blank = [p for p in S.values() if not p['brand']]
check(len(blank) == 1, f'one product has a blank brand, got {len(blank)}')
if len(blank) != 1:
    print(f'assertions checked: {n}')
    for f in fails:
        print(f'  FAIL {f}')
    raise SystemExit(1)
b = blank[0]
check(b['url'].endswith('hps-silverado1500-shortram-cold-air-intake-red-827-603r.html'),
      f'the blank-brand product is the Shortram listing, got {b["url"]}')
check(b['spec'] is not None and 'Brand' not in dict(b['spec']),
      'the blank-brand product omits the Brand row from its spec table')
check(b['brand'] is None, 'the blank brand is recorded as blank, not filled in')
check('Shortram Cold Air Intake; Red' in FLAT,
      'the article names the blank-brand listing')
check('blank' in FLAT, 'the article describes the brand as blank')
check('It is counted separately and not attributed to any manufacturer' in FLAT,
      'the article does not attribute the blank brand to a manufacturer')

# ---- spec fields ------------------------------------------------------------
specs = collections.defaultdict(collections.Counter)
for rec in S.values():
    if not rec.get('spec'):
        continue
    for f, v in rec['spec']:
        specs[f][v] += 1
check(len(specs['Cold Air Intake Type']) == 1,
      'the type field carries one value across the category')
check(len(specs['Tuning Requirements']) == 1,
      'the tuning field carries one value across the category')
check(len(specs['Cold Air Intake Filter Type']) == 2,
      f'the filter field carries 2 values, got {len(specs["Cold Air Intake Filter Type"])}')
check(len(specs['Cold Air Intake Tube Material']) == 2,
      f'the tube field carries 2 values, got {len(specs["Cold Air Intake Tube Material"])}')
check(specs['Cold Air Intake Filter Type']['Oiled'] == 19
      and specs['Cold Air Intake Filter Type']['Dry'] == 11,
      f'filter type is 19 oiled / 11 dry, got {dict(specs["Cold Air Intake Filter Type"])}')
check(specs['Cold Air Intake Tube Material']['Plastic'] == 21
      and specs['Cold Air Intake Tube Material']['Aluminum'] == 9,
      f'tube material is 21 plastic / 9 aluminum, got {dict(specs["Cold Air Intake Tube Material"])}')

# the article must name exactly the three fields that vary and the two that do not
varies = sorted(f for f in specs if len(specs[f]) > 1)
constant = sorted(f for f in specs if len(specs[f]) == 1)
check(varies == ['Brand', 'Cold Air Intake Filter Type', 'Cold Air Intake Tube Material'],
      f'the three fields that vary are brand / filter / tube, got {varies}')
check(constant == ['Cold Air Intake Type', 'Tuning Requirements'],
      f'the two constant fields are type / tuning, got {constant}')
check('three spec fields that carry information' in FLAT,
      'the article points at three informative spec fields')
check(FLAT.count('on all 30') == 2,
      f'both constant fields are stated as running on all 30, got {FLAT.count("on all 30")}')
check(FLAT.count('No Tune Required') == 1,
      f'the tuning field is quoted as constant, got {FLAT.count("No Tune Required")}')
check(FLAT.count('Cold Air Intake Type') == 1,
      'the type field is named once')
check('19 oiled, 11\n   dry' in body or '19 oiled, 11 dry' in FLAT,
      'the article gives the 19 oiled / 11 dry split')
check('21 plastic, 9 aluminum' in FLAT, 'the article gives the 21 plastic / 9 aluminum split')
check('do differ between kits' not in FLAT,
      'the article no longer claims all published fields differ')
check('four spec fields' not in FLAT, 'the article no longer claims four informative fields')

# no spec table may disagree with the brand its own JSON-LD publishes
disagree = []
for rec in S.values():
    fields = dict(rec.get('spec') or [])
    if rec['brand'] and fields.get('Brand') != rec['brand']:
        disagree.append((rec['order'], rec['brand'], fields.get('Brand')))
check(not disagree, f'every spec Brand agrees with its JSON-LD brand, found {disagree}')

# ---- house style and honesty ------------------------------------------------
check('We did not fit, drive or test any of these intakes' in FLAT,
      'discloses that nothing was fitted or tested')
check(FLAT.count('not alleging anything about the reviews') == 1,
      'does not allege intent')
check('deceptive' not in FLAT.lower(), 'does not call the pattern deceptive')
check('is evidence that any individual review is inauthentic' in FLAT,
      'does not claim the reviews are fake')
check('No price is quoted in this article' in FLAT,
      'states that no price is quoted, since none is')
check('arithmetic, not proof of manipulation' in FLAT,
      'the star-bar finding is described as arithmetic')
check(FLAT.count('landed on a different product') == 1,
      'discloses the discarded capture behind the 25-of-30 sample')
check('not the category' in FLAT, 'states the sample is not the category')

# commission must never appear
check(not re.search(r'commission', raw, re.I), 'no commission language')
check('affiliate' not in raw.lower(), 'no affiliate language')

# ---- every cited data file exists ------------------------------------------
for f in re.findall(r'(content/data/[A-Za-z0-9._-]+)', raw):
    check(os.path.exists(f), f'the cited file {f} exists on disk')
for f in re.findall(r'`(count-[A-Za-z0-9._-]+\.py)`', raw):
    check(os.path.exists(os.path.join('content/data', f)),
          f'the cited count script {f} exists')

# ---- the count script must actually run ------------------------------------
import subprocess
cp = subprocess.run([sys.executable, COUNT], capture_output=True, text=True)
check(cp.returncode == 0, f'the count script runs cleanly: {cp.stderr[-300:]}')
out = cp.stdout
for probe in ('products above 500 true reviews: 17',
              'they hold 6 distinct true values',
              'distinct widget texts across those 25 pages: 9',
              'phase'):
    if probe == 'phase':
        continue
    check(probe in out, f'the count script prints {probe!r}')

print(f'assertions checked: {n}')
if fails:
    print(f'FAILURES: {len(fails)}')
    for f in fails:
        print(f'  FAIL {f}')
    raise SystemExit(1)
print('0 failures')
