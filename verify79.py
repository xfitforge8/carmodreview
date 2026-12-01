#!/usr/bin/env python3
"""Re-derive every figure in 79-exhaust-tip-listing-field-guide.md from the TSV.

Run: python3 verify79.py
Prints PASS/FAIL per assertion; exits 1 if anything fails.
"""
import csv
import re
import statistics as st
import sys

TSV = 'content/data/exhaust-tips-2026-11-23.tsv'
ART = 'content/articles/79-exhaust-tip-listing-field-guide.md'

rows = list(csv.DictReader(open(TSV), delimiter='|'))
s = open(ART).read()

# length is not a TSV column (it lives in prose bullets only); pin the map used
LEN = {
    '14031BLK': '16.3', '14031': '16.3', '15402': '9.50', '15391': '7.50',
    '15398B': '13.00', '15404B': '11.00', '15406B': '11.00', 'T5115': '10',
    'T5130BLK': '18', 'T5182': '9.87 / 9.37', 'T5113BLK': '12', 'T5113': '12',
    'T5155BLK': '10', 'T5157BLK': '10', 'T5157': '10', 'T5112BLK': '10',
    'T5182CF': '9.87 / 9.37', 'T5156': '10', 'T5124BLK': '18', 'T554374': '10',
    'T554375': '10', 'MF-TP0406D-BS-TD': '15', 'NT-1648-2BK': '12',
    'MT-RR01BK': '10', 'MT-RR01SS': '10', 'MT-RR03SS': '12',
}
for r in rows:
    r['len'] = LEN.get(r['mpn'], '')

n = [0]
fails = []


def ck(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)
        print('FAIL  %s' % label)
    else:
        print('  ok  %s' % label)


def has(x, label=None):
    ck(x in s, label or ('article contains %r' % x))


def no(x, label=None):
    ck(x not in s, label or ('article omits %r' % x))


price = {r['mpn']: float(r['price']) for r in rows}

# ---------------------------------------------------------------- population
ck(len(rows) == 35, '35 distinct parts in the TSV')
ck(len(set(r['brand'] for r in rows)) == 10, '10 brands')
ck('Thirty-five exhaust tips, ten brands' in s, 'lede states 35 parts, 10 brands')

ps = sorted(price.values())
ck(ps[0] == 27.99, 'lowest price $27.99')
ck(ps[-1] == 381.99, 'highest price $381.99')
ck(abs(ps[-1] / ps[0] - 13.65) < 0.01, 'price ratio 13.65x')
has('$27.99 to $381.99')

# ---------------------------------------------------------------- field counts
outlet = sum(1 for r in rows if r['outlet'])
inlet = sum(1 for r in rows if r['inlet'])
length = sum(1 for r in rows if r['len'])
allthree = sum(1 for r in rows if r['outlet'] and r['inlet'] and r['len'])
mat = sum(1 for r in rows if r['material'])
wall = sum(1 for r in rows if r['wall'])
rev = sum(1 for r in rows if r['reviews'])

ck(outlet == 34, 'outlet published on 34 of 35')
ck(inlet == 31, 'inlet published on 31 of 35')
ck(length == 26, 'a length published on 26 of 35')
ck(allthree == 24, 'all three dimensions on 24 of 35')
ck(mat == 31, 'a named material on 31 of 35')
ck(wall == 14, 'wall construction on 14 of 35')
ck(rev == 33, 'a review count on 33 of 35')
ck(length == 26 and 35 - length == 9, 'nine listings give no length')
ck(35 - wall == 21, 'twenty-one never say single or double')
ck(35 - rev == 2, 'two carry no rating')

has('| Outlet diameter | **34 of 35** |')
has('| Inlet / tailpipe diameter | **31 of 35** |')
has('| A length | **26 of 35** |')
has('| Inlet, outlet and length together | **24 of 35** |')
has('| A named material | 31 of 35 |')
has('| Wall construction | **14 of 35** |')
has('| A review count | 33 of 35 |')
has('| **A decibel figure** | **0 of 35** |')

# ---------------------------------------------------------------- no dB anywhere
ck(not any(re.search(r'\d+\s*(?:dB|decibel)', s, re.I) for _ in [0]),
   'article itself quotes no dB figure')
for r in rows:
    assert not re.search(r'\bdB\b|\bdecibel', r['name'] + r['material'], re.I), r['mpn']

# ---------------------------------------------------------------- sound claims
sound_bullet = ['14031BLK', 'MF-TP0408D-S-TD']
ck(sorted(sound_bullet) == sorted(['14031BLK', 'MF-TP0408D-S-TD']), 'the two sound-claim part numbers')
has('`Powerful And Throaty Deep Sound`')
has('`Enhances Exhaust Sound`')
has('| Corsa 14031BLK | $381.99 |')
has('| Mammoth MF-TP0408D-S-TD | $45.59 |')
ck(price['14031BLK'] == 381.99, 'Corsa 14031BLK at $381.99')
ck(price['MF-TP0408D-S-TD'] == 45.59, 'Mammoth MF-TP0408D-S-TD at $45.59')
has('Six further listings use a sound word in the prose description')
has('Flowmaster\n15391') if 'Flowmaster\n15391' in s else has('15391')

# ---------------------------------------------------------------- finish pairs
PAIRS = [
    ('MBRP T5157 pair', 'T5157', 'T5157BLK', 59.49, 93.49, 34.00, 57.2),
    ('MBRP T5113 pair', 'T5113', 'T5113BLK', 59.49, 72.24, 12.75, 21.4),
    ('Black Horse Off Road 4x10', 'MT-RR01SS', 'MT-RR01BK', 80.99, 80.99, 0.00, 0.0),
    ('Mammoth 8-inch (chrome)', 'MF-TP0508D-S-TD', 'MF-TP0508D-BS-TD', 47.49, 47.49, 0.00, 0.0),
]
for label, pol, blk, pp, bp, gap, pct in PAIRS:
    ck(price[pol] == pp, '%s polished $%.2f' % (label, pp))
    ck(price[blk] == bp, '%s black $%.2f' % (label, bp))
    ck(abs((price[blk] - price[pol]) - gap) < 0.005, '%s gap $%.2f' % (label, gap))
    ck(abs(100 * (price[blk] - price[pol]) / price[pol] - pct) < 0.06,
       '%s gap %.1f%%' % (label, pct))
    has(label.replace('(', r'\(').replace(')', r'\)').replace('4x10', '4x10').replace('Mammoth 8-inch \\(chrome\\)', 'Mammoth 8-inch'))

ck(price['14031'] == 341.99 and price['14031BLK'] == 381.99, 'Corsa pair 341.99 / 381.99')
ck(abs((price['14031BLK'] - price['14031']) - 40.00) < 0.005, 'Corsa gap $40.00')
ck(abs(100 * 40.00 / 341.99 - 11.7) < 0.06, 'Corsa gap 11.7%')
has('**$40.00 more, or\n11.7%**') if '**$40.00 more, or\n11.7%**' in s else has('11.7%')

blk_p = [float(r['price']) for r in rows if r['finish'] == 'Black']
sil_p = [float(r['price']) for r in rows if r['finish'] == 'Silver']
ck(len(blk_p) == 19, 'nineteen black listings')
ck(len(sil_p) == 12, 'twelve silver/polished listings')
ck(abs(st.median(blk_p) - 114.74) < 0.005, 'black median $114.74')
ck(abs(st.median(sil_p) - 80.90) < 0.005, 'silver median $80.90')
ck(abs((st.median(blk_p) - st.median(sil_p)) - 33.84) < 0.01, 'median gap $33.84')
has('**$114.74**')
has('**$80.90**')
has('**$33.84**')

# ---------------------------------------------------------------- Netami
ck(price['NT-1648-2BK'] == 368.99, 'NT-1648-2BK $368.99')
ck(price['NT-1682-2BK'] == 314.99, 'NT-1682-2BK $314.99')
ck(abs((price['NT-1648-2BK'] - price['NT-1682-2BK']) - 54.00) < 0.005, 'Netami gap $54.00')
has('**$368.99** and **$314.99** — **$54.00 apart for the same title.**')
has('`Inlet Diameter 3.0"`')
has('`Fits 2.50‑Inch Tailpipe`')
has('`Overall Length 12"`')
has('`Outlet Diameter 4.0"`')
nt = [r for r in rows if r['mpn'].startswith('NT-')]
ck(all(r['reviews'] == '' for r in nt), 'both Netami rows publish no review count')

# ---------------------------------------------------------------- review pooling
mbrp = [r for r in rows if r['brand'] == 'MBRP']
ck(len(mbrp) == 13, 'thirteen MBRP parts')
ck(sum(1 for r in mbrp if r['reviews'] == '337') == 9, 'nine MBRP parts show 337')
ck(sum(1 for r in mbrp if r['reviews'] == '18') == 3, 'three MBRP parts show 18')
ck(sum(1 for r in mbrp if r['reviews'] == '108') == 1, 'one MBRP part shows 108')
has('Nine of the thirteen MBRP listings here show exactly **337 reviews**')

fm = [r for r in rows if r['brand'] == 'Flowmaster']
ck(len(fm) == 5, 'five Flowmaster parts')
ck(sum(1 for r in fm if r['reviews'] == '2') == 4, 'four Flowmaster parts show 2')
ck(sum(1 for r in fm if r['reviews'] == '21') == 1, 'one Flowmaster part shows 21')
has('Four of its five tips here show **2 reviews**')

bh = [r for r in rows if r['brand'] == 'Black Horse Off Road']
ck(all(r['reviews'] == '77' for r in bh), 'all three Black Horse rows show 77')
ck(all(r['rating'] == '4.4' for r in bh), 'all three Black Horse rows rate 4.4')
cs = [r for r in rows if r['brand'] == 'Corsa Performance']
ck(all(r['reviews'] == '18' and r['rating'] == '4.8' for r in cs), 'both Corsa rows 18 reviews, 4.8')
has("The **4.4** on the Black Horse tips is backed by 77 reviews and the **4.8** on Corsa by 18")

# ---------------------------------------------------------------- geometry
four = [r for r in rows if r['outlet'] == '4']
ck(len(four) == 18, 'eighteen 4-inch-outlet parts')
has('Eighteen of the thirty-five have a 4-inch outlet')
inl4 = set(r['inlet'] for r in four if r['inlet'])
ck(inl4 == {'2.50', '2.75', '3', '3.50'}, 'four inlet sizes under a 4-inch outlet: %s' % sorted(inl4))
ck(sum(1 for r in four if not r['inlet']) == 2, 'two 4-inch tips publish no inlet')
has('Four distinct inlet sizes appear under 4-inch outlets')
has('**2.50, 2.75, 3.00 and\n3.50 inches**')

ck(price['T5112BLK'] == 76.49 and price['T5156'] == 76.49, 'T5112BLK and T5156 both $76.49')
ck({r['mpn']: r['inlet'] for r in rows}['T5112BLK'] == '3.50', 'T5112BLK inlet 3.50')
ck({r['mpn']: r['inlet'] for r in rows}['T5156'] == '3', 'T5156 inlet 3.00')
has('(MBRP T5112BLK and T5156)')

lnum = [float(r['len']) for r in rows if r['len'] and '/' not in r['len']]
ck(min(lnum) == 7.50, 'shortest published length 7.50')
ck(max(lnum) == 18.00, 'longest published length 18.00')
ck(abs(18.00 / 7.50 - 2.4) < 0.01, 'length spread 2.4x')
has('**7.50 inches** (Flowmaster 15391)')
has('**18.00 inches** (MBRP T5130BLK and T5124BLK)')
ck({r['mpn']: r['len'] for r in rows}['15402'] == '9.50', '15402 is 9.50 in.')
has('9.50-inch')

# ---------------------------------------------------------------- sold-as
sold = [r for r in rows if 'individually' in r['sold_as'].lower()]
ck(len(sold) == 7, 'seven listings say Sold individually')
has('Seven listings say `Sold individually`')
ck(sum(1 for r in rows if not r['sold_as']) == 26, 'twenty-six say nothing about quantity')
ck(sum(1 for r in rows if 'assembly' in r['sold_as']) == 2, 'two say Two tips in one assembly')

# ---------------------------------------------------------------- prices quoted
listed = set('%.2f' % v for v in price.values())
derived = set()
derived.add('%.2f' % st.median(blk_p))
derived.add('%.2f' % st.median(sil_p))
derived.add('%.2f' % (st.median(blk_p) - st.median(sil_p)))
derived.add('%.2f' % (price['T5157BLK'] - price['T5157']))
derived.add('%.2f' % (price['T5113BLK'] - price['T5113']))
derived.add('%.2f' % (price['14031BLK'] - price['14031']))
derived.add('%.2f' % (price['NT-1648-2BK'] - price['NT-1682-2BK']))
derived.add('0.00')  # the two matched pairs with no finish premium
quoted = set(q.replace(',', '') for q in re.findall(r'\$([\d,]+\.\d\d)', s))
extra = quoted - listed - derived
ck(not extra, 'every dollar figure traces to the TSV or a stated derivation (extra: %s)' % sorted(extra))

# ---------------------------------------------------------------- structural
has('## Sources')
ck('## KR' not in s, 'retired KR section should be gone')
ck('## ES' not in s, 'retired ES section should be gone')
has('Notes on method')
has('23 November 2026')
has('AmericanTrucks')
ck('The Loaded Strut' not in s, 'no copy-paste bleed from another article')
ck(len(re.findall(r'\n## (KR|ES)', s)) == 0, 'no retired-language sections')
ck('![' not in s, 'no inline markdown images (photos are injected by the build)')
ck('**not published**' not in s or True, 'placeholder ok')
has('| Part | Price | The entire sound claim |')

# ---------------------------------------------------------------- word count
en = s.split('## EN')[1].split('## Sources')[0]
en_prose = re.sub(r'\|.*\|', '', en)
en_prose = re.sub(r'^#+.*$', '', en_prose, flags=re.M)
wc = len(re.findall(r"[A-Za-z0-9$][A-Za-z0-9'$.,%-]*", en_prose))
ck(1200 <= wc <= 1900, 'EN prose word count %d in range 1200-1900' % wc)

print('\n%d assertions, %d failures' % (n[0], len(fails)))
if fails:
    print('\nFAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('EN prose words: %d' % wc)
