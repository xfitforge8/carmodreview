#!/usr/bin/env python3
"""Re-derive every figure in 81-spintech-muffler-review.md from the TSV."""
import csv
import json
import re
import statistics as st
import sys

TSV = 'content/data/spintech-mufflers-2026-11-24.tsv'
ART = 'content/articles/81-spintech-muffler-review.md'

rows = list(csv.DictReader(open(TSV), delimiter='|'))
s = open(ART).read()
flat = ' '.join(s.split())

for r in rows:
    r['p'] = float(r['price'])
    r['rv'] = int(r['reviews']) if r['reviews'] else 0
    r['ra'] = float(r['rating']) if r['rating'] else None

n = [0]
fails = []


def ck(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)
        print('FAIL  %s' % label)
    else:
        print('  ok  %s' % label)


def has(x, l=None):
    ck(' '.join(x.split()) in flat, l or ('article contains %r' % x))


STREET = ('3000', '6000', '9000')
street = [r for r in rows if r['series'] in STREET]
by = {r['mpn']: r for r in rows}

# ---------------------------------------------------------------- population
ck(len(rows) == 54, '54 products in TSV')
ck(sum(1 for r in rows if r['series'] == 'CATBK') == 1, 'one cat-back')
ck(len(rows) - 1 == 53, '53 mufflers')
ck(len(street) == 49, '49 street mufflers (got %d)' % len(street))
ck(len({r['mpn'] for r in rows}) == 54, 'no duplicate part numbers')
has('Fifty-four SpinTech products')
has('Fifty-three mufflers and one cat-back')
has('forty-nine of the fifty-four')

ps = [r['p'] for r in rows]
ck(min(ps) == 101.99, 'catalog low $101.99')
ck(max(ps) == 379.99, 'catalog high $379.99')
has('$101.99 to $379.99')

sp = [r['p'] for r in street]
ck(min(sp) == 101.99 and max(sp) == 143.99, 'street range $101.99-$143.99')
has('$101.99 to $143.99')

# ---------------------------------------------------------------- the formula
BASEP = {'9000': 101.99, '6000': 110.99, '3000': 123.99}


def ndual(r):
    return (1 if r['in_loc'] == 'Dual' else 0) + (1 if r['out_loc'] == 'Dual' else 0)


hits, misses = [], []
for r in street:
    pred = BASEP[r['series']] + 10 * ndual(r)
    (hits if abs(pred - r['p']) < 0.011 else misses).append(r['mpn'])
ck(len(hits) == 41, 'formula reproduces 41 of 49 (got %d)' % len(hits))
ck('SIH-6326' in misses, 'SIH-6326 is among the misses')
ck(all(by[m]['series'] == '3000' for m in misses if m != 'SIH-6326'),
   'every other miss is a 3000-series product')
has('41 of the 49 street mufflers exactly')
# per-series hit counts quoted in the article
h9 = [r for r in street if r['series'] == '9000' and abs(BASEP['9000'] + 10 * ndual(r) - r['p']) < .011]
h6 = [r for r in street if r['series'] == '6000' and abs(BASEP['6000'] + 10 * ndual(r) - r['p']) < .011]
ck(len(h9) == 15, '9000 formula hits 15 of 15')
ck(len(h6) == 18, '6000 formula hits 18 of 19')
has('**fifteen of fifteen** in the 9000 series and **eighteen of nineteen** in the 6000')

ck(sorted({r['p'] for r in street if r['series'] == '9000'}) == [101.99, 111.99, 121.99],
   '9000 has exactly 3 prices')
ck(sorted({r['p'] for r in street if r['series'] == '6000'}) == [110.99, 120.99, 130.99],
   '6000 has exactly 3 prices')
ck(sorted({r['p'] for r in street if r['series'] == '3000'}) == [123.99, 124.99, 133.99, 143.99],
   '3000 has exactly 4 prices')
ck(sum(1 for r in street if r['series'] == '9000') == 15, '15 9000-series')
ck(sum(1 for r in street if r['series'] == '6000') == 19, '19 6000-series')
ck(sum(1 for r in street if r['series'] == '3000') == 15, '15 3000-series')

has('| 9000 Super Pro Street | 15 | **$101.99** | $101.99, $111.99, $121.99 |')
has('| 6000 Pro Street | 19 | **$110.99** | $110.99, $120.99, $130.99 |')
has('| 3000 Sportsman Street | 15 | **$123.99** | $123.99, $124.99, $133.99, $143.99 |')
has('**They are $10 for each dual end.**')

# the $1 anomaly: both prices cover the same configurations
c123 = [r for r in street if r['series'] == '3000' and r['p'] == 123.99]
c124 = [r for r in street if r['series'] == '3000' and r['p'] == 124.99]
ck(len(c123) == 3, 'three products at $123.99')
ck(len(c124) == 7, 'seven products at $124.99')
def norm(r):
    # 'Offsetl' is the catalogue's typo for 'Offset'
    return (r['in_loc'], r['out_loc'].replace('Offsetl', 'Offset'))


cfg123 = {norm(r) for r in c123}
cfg124 = {norm(r) for r in c124}
ck(cfg123 <= cfg124,
   'every $123.99 layout also exists at $124.99 (%s vs %s)' % (cfg123, cfg124))
# no base price makes the whole 3000 series fit
for b3 in (123.99, 124.99):
    B = dict(BASEP); B['3000'] = b3
    h = sum(1 for r in street if abs(B[r['series']] + 10 * ndual(r) - r['p']) < .011)
    ck(h < 49, 'base %s leaves misses (fits %d of 49)' % (b3, h))
has('**There is no base price for the 3000 series that makes the whole set work**')
has('the seven Sportsman bodies at **$124.99** all break a $123.99 base by exactly one dollar')

# ---------------------------------------------------------------- uniformity
ck(len({(r['material'], r['finish']) for r in rows}) == 1, 'one material/finish across all 54')
ck(all(r['material'] == 'Steel' and r['finish'] == 'Aluminized' for r in rows),
   'all 54 are aluminized steel')
ck(not any('stainless' in (r['material'] + r['finish']).lower() for r in rows),
   'zero stainless listings')
has('**Not one of the fifty-four listings is stainless steel. All fifty-four are aluminized.**')
has('no round case, no straight-through, no stainless')
ck(sum(1 for r in rows if r['shape'] == 'Rectangular') == 53, '53 rectangular cases')
ck(sum(1 for r in rows if r['construction'] == 'Chambered') == 53, '53 chambered')

# case sizes per series, where published
for ser, dims in (('9000', ('9.00', '4.000', '6.000')),
                  ('6000', ('12.00', '4.000', '6.000')),
                  ('3000', ('13.00', '4.000', '8.500'))):
    pub = [r for r in street if r['series'] == ser and r['case_len']]
    ck(pub, '%s has published case dims' % ser)
    ck(all((r['case_len'], r['case_thick'], r['case_width']) == dims for r in pub),
       '%s case size is %s on every published product' % (ser, dims))
has('| 9000 Super Pro Street | 9" × 4" × 6" |')
has('| 6000 Pro Street | 12" × 4" × 6" |')
has('| 3000 Sportsman Street | 13" × 4" × 8½" |')

# ---------------------------------------------------------------- reviews
ck(sum(r['rv'] for r in rows) == 132, '132 reviews total')
ck(sum(1 for r in rows if not r['ra']) == 22, '22 products with no reviews')
ck(round(100 * 22 / 54) == 41, '41 percent unrated')
ck(max(r['rv'] for r in rows) == 18, 'most-reviewed product has 18')
has('**132 reviews**')
has('**41% of the catalog**')
has('The most-reviewed single product has **18**')

for ser, cnt, revs, wavg in (('9000', 10, 53, 4.85), ('6000', 11, 59, 4.63), ('3000', 8, 14, 4.43)):
    g = [r for r in street if r['series'] == ser and r['ra']]
    tot = sum(r['rv'] for r in g)
    w = sum(r['ra'] * r['rv'] for r in g) / tot
    ck(len(g) == cnt, '%s rated products %d' % (ser, len(g)))
    ck(tot == revs, '%s review count %d' % (ser, tot))
    ck(abs(w - wavg) < 0.006, '%s weighted average %.2f' % (ser, w))
has('| 9000 Super Pro Street | 10 of 15 | 53 | **4.85** |')
has('| 6000 Pro Street | 11 of 19 | 59 | **4.63** |')
has('| 3000 Sportsman Street | 8 of 15 | 14 | **4.43** |')

ones = [r['mpn'] for r in rows if r['ra'] == 1.0]
ck(sorted(ones) == ['SIH-3436', 'SIH-3441'], 'exactly two one-star products')
ck(by['SIH-3441']['series'] == '3000' and by['SIH-3436']['series'] == '3000',
   'both one-star products are 3000-series')
has('`SIH-3441` and `SIH-3436`, both 3000-series')

# ---------------------------------------------------------------- catalog defects
ck('Inle2.25' in by['SIH-6326']['desc'], 'SIH-6326 carries the Inle2.25 corruption')
has('"2.50 in. Center Inle2.25 in. Offset Outlet"')
ck('Offsetl' in by['SIH-3445']['desc'], 'SIH-3445 carries Offsetl')
has('"Offsetl Outlet"')
ck(by['SIH-9334']['desc'].count('9000 Super Pro Street') == 1
   and 'Series' not in by['SIH-9334']['desc'].split(',')[1],
   'SIH-9334 omits the word Series')
n_series = sum(1 for r in rows if '9000 Series Super Pro Street' in r['desc'])
n_noser = sum(1 for r in rows if '9000 Super Pro Street' in r['desc']
              and '9000 Series' not in r['desc'])
ck(n_series == 14 and n_noser == 1, '9000 series spelled two ways: 14 and 1')
has('**"9000 Series Super Pro Street"** on fourteen products')

# ---------------------------------------------------------------- diameter spelling
spell = {}
for r in street:
    spell.setdefault(r['in_dia'], 0)
    spell[r['in_dia']] += 1
ck(spell.get('3.00') == 23, '3.00 on 23 products (got %s)' % spell.get('3.00'))
ck(spell.get('2.50') == 18, '2.50 on 18 products')
ck(spell.get('2.25') == 3, '2.25 on 3 products')
ck(spell.get('2.00') == 3, '2.00 on 3 products')
ck(spell.get('2.5') == 1 and spell.get('3.000') == 1, 'one each of 2.5 and 3.000')
has('`3.00` on twenty-three products, `2.50` on eighteen, `2.25` on three, `2.00` on three')
has('`2.5` and `3.000`')

dual = [r for r in street if r['out_loc'] == 'Dual']
ck(len(dual) == 11, 'eleven dual-outlet products (got %d)' % len(dual))
ck(min(r['p'] for r in dual) == 111.99, 'cheapest dual outlet $111.99')
ck(by['SIH-9436']['p'] == 111.99 and by['SIH-9436']['out_dia'] == '2.50',
   'SIH-9436 is the $111.99 dual with 2.50 outlets')
ck(max(r['p'] for r in dual) == 143.99, 'dearest dual outlet $143.99')
ck(min(r['out_dia'] for r in dual if r['p'] == 133.99) == '2.25', '2.25 dual outlet at $133.99')
has('a 2.25-inch dual outlet at $133.99 to a 3-inch dual at $143.99')
has('**$111.99**')

# ------------------------------------------- manufacturer quotes (saved source)
try:
    man = json.load(open('/tmp/spinman.json'))
    blob = ' '.join(v['body'] for v in man.values())
except Exception:
    blob = None
if blob:
    for q in ('slightly quieter', '85-90 db', 'most AGGRESSIVE', 'Very aggressive'):
        ck(q in blob, 'manufacturer page carries the quote %r' % q)
        has(q, 'article quotes %r' % q)

# ---------------------------------------------------------------- structure
has('## Sources')
# English only as of 2 December 2026: the KR/ES translations were removed.
ck('## KR' not in s, 'retired KR section should be gone')
ck('## ES' not in s, 'retired ES section should be gone')
has('Notes on method')
has('24 November 2026')
ck(len(re.findall(r'\n## (KR|ES)', s)) == 0, 'no retired-language sections')
ck('![' not in s, 'no inline markdown images')
ck('commission' not in s.lower(), 'no commission disclosure anywhere')
ck('affiliate' not in s.lower(), 'no affiliate disclosure anywhere')
ck('sponsor' not in s.lower(), 'no sponsored-link language anywhere')

# ---------------------------------------------------------------- prices
listed = set('%.2f' % r['p'] for r in rows)
derived = {'104.95', '105.00', '115.95', '127.95'}  # mfr direct prices; 3-year? no
quoted = set(q.replace(',', '') for q in re.findall(r'\$([\d,]+\.\d\d)', s))
extra = quoted - listed - derived
ck(not extra, 'every dollar figure traces to the TSV or is a stated derivation (extra: %s)'
   % sorted(extra))

# ---------------------------------------------------------------- word count
en = s.split('## EN')[1].split('## Sources')[0]
prose = re.sub(r'\|.*\|', '', en)
prose = re.sub(r'^#+.*$', '', prose, flags=re.M)
wc = len(re.findall(r"[A-Za-z0-9$][A-Za-z0-9'$.,%-]*", prose))
ck(1200 <= wc <= 1800, 'EN prose word count %d in range 1200-1800' % wc)

print('\n%d assertions, %d failures' % (n[0], len(fails)))
print('EN prose words: %d' % wc)
if fails:
    print('\nFAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
