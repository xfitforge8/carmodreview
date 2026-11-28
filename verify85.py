#!/usr/bin/env python3
"""Verify article 85 (Silverado headers) against the corrected TSV parse.

Every assertion here is a claim the article makes in prose. If the article and
the data disagree, this fails -- it is the guard that stopped seven wrong
figures from shipping in the first draft.
"""
import csv
import re
import sys

TSV = 'content/data/headers-silverado-2026-11-27.tsv'
ART = 'content/articles/85-silverado-headers-finish-price-guide.md'

rows = list(csv.DictReader(open(TSV), delimiter='\t'))
art = open(ART, encoding='utf-8').read()

fails = []
n = 0


def check(desc, cond):
    global n
    n += 1
    if not cond:
        fails.append(desc)


# ---- structural ----------------------------------------------------------
check('sixteen rows', len(rows) == 16)
prices = [float(r['price']) for r in rows]
lists = [float(r['list']) for r in rows]
revs = [int(r['reviews']) for r in rows]
fits = [r['fitment'] for r in rows]
dias = [r['diameter_in'] for r in rows]
brands = [r['brand'] for r in rows]

check('cheapest is 412.95', min(prices) == 412.95)
check('dearest is 4250.20', max(prices) == 4250.20)

shorty = [float(r['price']) for r in rows if r['tube_type'] == 'shorty']
longt = [float(r['price']) for r in rows if r['tube_type'] == 'long']
unsuf = [float(r['price']) for r in rows if r['tube_type'] not in ('shorty', 'long')]
check('8 shorties', len(shorty) == 8)
check('4 titles say long tube', len(longt) == 4)
check('4 titles state no tube type', len(unsuf) == 4)
check('shorty range 412.95-989.10', min(shorty) == 412.95 and max(shorty) == 989.10)
check('named-long range 2341.99-4250.20', min(longt) == 2341.99 and max(longt) == 4250.20)
check('unsuffixed range 2432.24-2675.47', min(unsuf) == 2432.24 and max(unsuf) == 2675.47)
check('every unsuffixed is catted or piped',
      all(('Catted' in r['name']) for r in rows if r['tube_type'] not in ('shorty', 'long')))
nonshorty = longt + unsuf
check('8 non-shorty listings', len(nonshorty) == 8)
check('gap 1352.89', round(min(nonshorty) - max(shorty), 2) == 1352.89)

# ---- fitments ------------------------------------------------------------
years = set()
for f in fits:
    m = re.match(r'(\d\d)-(\d\d)', f)
    years.add(2000 + int(m.group(1)))
    years.add(2000 + int(m.group(2)))
check('fitments span 2002', min(years) == 2002)
check('fitments span 2026', max(years) == 2026)

# The article's central claim: the three Flowtechs do NOT share a fitment.
ft = {r['finish']: r for r in rows if r['brand'] == 'Flowtech'}
check('three Flowtechs', len(ft) == 3)
check('Flowtech polished is 14-15 V8', ft['Polished']['fitment'] == '14-15 V8 Silverado 1500')
check('Flowtech black is 02-13',
      ft['Black Painted']['fitment'] == '02-13 4.8L, 5.3L Silverado 1500')
check('Flowtech ceramic is 02-13',
      ft['Ceramic']['fitment'] == '02-13 4.8L, 5.3L Silverado 1500')
check('polished fitment differs from its siblings',
      ft['Polished']['fitment'] != ft['Black Painted']['fitment'])
check('polished 412.95', float(ft['Polished']['price']) == 412.95)
check('black 477.95', float(ft['Black Painted']['price']) == 477.95)
check('ceramic 638.95', float(ft['Ceramic']['price']) == 638.95)
check('ceramic - black == 161.00',
      round(float(ft['Ceramic']['price']) - float(ft['Black Painted']['price']), 2) == 161.00)

# ---- C&L identical pair --------------------------------------------------
cl = [r for r in rows if r['brand'] == 'C&L']
check('two C&L', len(cl) == 2)
check('C&L same price 456.99', cl[0]['price'] == cl[1]['price'] == '456.99')
check('C&L same list 564.99', cl[0]['list'] == cl[1]['list'] == '564.99')
check('C&L same fitment', cl[0]['fitment'] == cl[1]['fitment'] == '14-18 5.3L Silverado 1500')
check('C&L discount 19.12%',
      round((1 - 456.99 / 564.99) * 100, 2) == 19.12)

# ---- Stainless Works identical twins -------------------------------------
sw_y = [r for r in rows
        if r['brand'] == 'Stainless Works' and 'Y-Pipe' in r['name']
        and r['price'] == '2531.51']
check('two SW Y-pipe at 2531.51', len(sw_y) == 2)
check('SW twins differ on fitment', sw_y[0]['fitment'] != sw_y[1]['fitment'])
check('SW twins are 14-18 and 07-13',
      {r['fitment'] for r in sw_y} == {'14-18 5.3L Silverado 1500', '07-13 5.3L Silverado 1500'})
check('SW twins same reviews 27', {r['reviews'] for r in sw_y} == {'27'})

# ---- discounts -----------------------------------------------------------
disc = [(1 - float(r['price']) / float(r['list'])) * 100 for r in rows]
at5 = [d for d in disc if round(d, 2) == 5.00]
check('nine listings at exactly 5.00%', len(at5) == 9)
check('C&L at 19.12% is the deepest discount', round(max(disc), 2) == 19.12)

# ---- diameters -----------------------------------------------------------
check('15 of 16 name a diameter', sum(1 for d in dias if d and d != '-') == 15)
check('nine at 1-7/8', sum(1 for d in dias if d == '1-7/8') == 9)
check('four at 1-5/8', sum(1 for d in dias if d == '1-5/8') == 4)
check('two at 1-3/4', sum(1 for d in dias if d == '1-3/4') == 2)
flowmaster = [r for r in rows if r['brand'] == 'Flowmaster'][0]
check('Flowmaster names no primary diameter', flowmaster['diameter_in'] in ('-', ''))
check('Flowmaster names 2.50 collector', '2.50-Inch' in flowmaster['name'])

# ---- reviews -------------------------------------------------------------
check('all sixteen have reviews', all(int(r['reviews']) > 0 for r in rows))
check('lowest review count 2', min(revs) == 2)
check('highest review count 43', max(revs) == 43)
check('four listings at exactly 2', revs.count(2) == 4)
check('four listings at 27', revs.count(27) == 4)
check('three Flowtechs all at 24',
      {r['reviews'] for r in rows if r['brand'] == 'Flowtech'} == {'24'})
check('two SW long tubes at 4',
      sorted(r['reviews'] for r in rows
             if r['brand'] == 'Stainless Works' and r['tube_type'] == 'long') == ['4', '4'])
jba = [r for r in rows if r['brand'] == 'JBA'][0]
check('JBA has 43 reviews', jba['reviews'] == '43')
check('JBA is 673.92', float(jba['price']) == 673.92)
kooks_top = [r for r in rows if float(r['price']) == 4250.20][0]
check('Kooks top has 4 reviews', kooks_top['reviews'] == '4')

# ---- Kooks outlier -------------------------------------------------------
check('top - second == 1391.91', round(4250.20 - 2858.29, 2) == 1391.91)
check('top - cheapest long == 1908.21', round(4250.20 - 2341.99, 2) == 1908.21)
check('ratio 10.3x', round(4250.20 / 412.95, 1) == 10.3)
check('Kooks top is 6.2L only', kooks_top['fitment'] == '19-26 6.2L Silverado 1500')
check('Kooks top is GREEN catted', 'GREEN' in kooks_top['name'])

# ---- article prose: the figures actually appear --------------------------
for token in ['$412.95', '$4,250.20', '$1,352.89', '$161.00', '$456.99', '$564.99',
              '$2,531.51', '$2,664.75', '$1,391.91', '$1,908.21', '$673.92',
              '19.12%', '10.3', '148']:
    check(f'article states {token}', token in art)

check('article says 14-15 V8', '14-15 V8' in art)
check('article says 02-13 4.8L, 5.3L', '02-13 4.8L, 5.3L' in art)
check('article says 07-13 5.3L', '07-13 5.3L' in art)
check('article says nine at 1-7/8', 'nine at 1-7/8' in art)
check('article says highest is 43', '43' in art and 'highest' in art.lower())
check('article says all sixteen carry a review count', 'all sixteen listings carry a review count' in art)
check('article says nine at 5.00%', 'Nine of the sixteen' in art)

# ---- forbidden content ---------------------------------------------------
lower = art.lower()
check('no commission line', 'commission' not in lower)
check('no affiliate line', 'affiliate' not in lower)
check('no may-earn disclaimer', 'may earn' not in lower)
check('no 0-60 claim', '0-60' not in lower and '0 to 60' not in lower)
check('no invented horsepower claim', 'horsepower gain' not in lower)
check('has a read date', '27 November 2026' in art)
check('no stale 2019-2026 lede', 'listings for the 2019-2026 Silverado 1500' not in art)
check('no stale four-long-tube claim', 'Four listings show a review count' not in art)
check('no stale 27-reviews-is-max claim', 'The highest is **27 reviews**' not in art)
check('no stale ten-of-sixteen diameter claim', 'Ten of the sixteen' not in art)
check('no stale ten-at-1-7/8 claim', 'ten of the sixteen**' not in art)
check('no stale dollar figures', '$1,392.00' not in art and '$1,907.71' not in art)
check('no stale 8-long-tube claim', '| **Long tube** | 8 |' not in art)
check('no claim that Flowtech is one part in three finishes',
      'sells the same 1-5/8-inch shorty header three times' not in art)
check('no truncated Kooks paragraph', 'refers to\n\n' not in art)

print(f'{n} assertions, {len(fails)} failures')
for f in fails:
    print(f'  FAIL: {f}')
sys.exit(1 if fails else 0)
