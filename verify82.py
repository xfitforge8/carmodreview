#!/usr/bin/env python3
"""Re-derive every figure in 82-brake-pad-listing-field-guide.md from the TSV."""
import csv
import re
import statistics as st
import sys

TSV = 'content/data/brake-pads-silverado-2026-11-25.tsv'
ART = 'content/articles/82-brake-pad-listing-field-guide.md'

rows = list(csv.DictReader(open(TSV), delimiter='|'))
s = open(ART).read()
flat = ' '.join(s.split())

for r in rows:
    r['p'] = float(r['price'])
    r['rv'] = int(r['reviews']) if r['reviews'] else 0
    r['ra'] = float(r['rating']) if r['rating'] else None

by = {r['mpn']: r for r in rows}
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


BLK = [r for r in rows if r['material']]
NB = len(BLK)

# ---------------------------------------------------------------- population
ck(len(rows) == 43, '43 listings in TSV')
ck(len({r['mpn'] for r in rows}) == 43, 'no duplicate part numbers')
has('Forty-three brake pads for one truck, eight brands, $28.99 to $299.99')
ck(len({r['brand'] for r in rows}) == 8, 'eight brands (got %d)' % len({r['brand'] for r in rows}))
has('The eight brands are ACDelco (6), Brembo (2), EBC (12), Hawk (2), Mevotech (5), PowerStop')
for b, c in (('ADO', 6), ('BBO', 2), ('EBC', 12), ('HWK', 2),
             ('MEV', 5), ('PWR', 12), ('AGB', 1), ('TBI', 3)):
    ck(sum(1 for r in rows if r['brand'] == b) == c, '%s has %d listings' % (b, c))
has('"Results 1 - 25 of 43"')

ps = sorted(r['p'] for r in rows)
ck(ps[0] == 28.99, 'lowest $28.99')
ck(ps[-1] == 299.99, 'highest $299.99')
ck(abs(st.median(ps) - 105.99) < .005, 'median $105.99')
has('$28.99 to $299.99')

# ---------------------------------------------------------------- shapes
CODED = [r for r in rows if r['shape']]
ck(len(CODED) == 36, '36 coded listings (got %d)' % len(CODED))
ck(len(rows) - len(CODED) == 7, '7 uncoded')
has('Thirty-six of the forty-three part numbers carry a four-digit shape code')
has('Seven do not')

EXP = {'2173': (11, 41.99, 130.99, '3.12'),
       '2174': (8, 28.99, 105.99, '3.66'),
       '2407': (4, 66.99, 114.99, '1.72'),
       '3067': (3, 160.99, 242.99, '1.51'),
       '3097': (3, 109.99, 138.40, '1.26'),
       '3098': (3, 74.01, 127.49, '1.72'),
       '1910': (2, 105.99, 110.99, '1.05'),
       '966': (2, 162.89, 172.79, '1.06')}
for sh, (cnt, lo, hi, ratio) in EXP.items():
    g = sorted(r['p'] for r in rows if r['shape'] == sh)
    ck(len(g) == cnt, 'shape %s count %d (got %d)' % (sh, cnt, len(g)))
    ck(abs(g[0] - lo) < .005, 'shape %s low $%.2f' % (sh, lo))
    ck(abs(g[-1] - hi) < .005, 'shape %s high $%.2f' % (sh, hi))
    ck(abs(g[-1] / g[0] - float(ratio)) < .006, 'shape %s ratio %s' % (sh, ratio))
ck(sum(EXP[k][0] for k in EXP) == 36, 'shape counts sum to 36')
ck(len({r['shape'] for r in CODED}) == 8, 'eight distinct shape codes')
has('Eight shape codes account for the thirty-six coded pads')
has('| `2173` | **11** | $41.99 – $130.99 | **3.12×** |')
has('| `2174` | **8** | $28.99 – $105.99 | **3.66×** |')

unc = [r['mpn'] for r in rows if not r['shape']]
ck(sorted(unc) == sorted(['ADO-85663434', 'ADO-85082348', 'ADO-87866865',
                          'ADO-84987498', 'ADO-85537461',
                          'BBO-P10101N', 'BBO-P10103']), 'the seven uncoded pads')
ck(sum(1 for m in unc if m.startswith('ADO')) == 5, 'five uncoded ACDelco')
ck(sum(1 for m in unc if m.startswith('BBO')) == 2, 'two uncoded Brembo')
has('`85663434`, `85082348`, `87866865`, `84987498`, `85537461`, `P10101N`, `P10103`')

# ---------------------------------------------------------------- 2173 table
g = sorted([r for r in rows if r['shape'] == '2173'], key=lambda r: r['p'])
ck(len(g) == 11, 'eleven 2173 parts')
ck(len({r['brand'] for r in g}) == 6, 'six brands in 2173')
has('Eleven listings, six brands, $41.99 to $130.99')
for mpn, pr in (('ADO-17D2173CB', 41.99), ('AGB-EHT2173H', 49.99),
                ('PWR-16-2173', 50.99), ('PWR-17-2173', 56.99),
                ('PWR-Z23-2173', 64.99), ('PWR-Z36-2173', 79.99),
                ('TBI-TIM-D2173SD', 93.99), ('EBC-UD2173', 105.99),
                ('MEV-TXBPM2173', 111.99), ('MEV-TXBPC2173', 123.99),
                ('MEV-TXBSM2173', 130.99)):
    ck(abs(by[mpn]['p'] - pr) < .005, '%s is $%.2f' % (mpn, pr))
has('ACDelco `17D2173CB` is **$41.99**')
has('Mevotech `TXBSM2173` is **$130.99**')
ck(by['ADO-17D2173CB']['p'] == 41.99 and by['MEV-TXBSM2173']['p'] == 130.99,
   'the $41.99 vs $130.99 pair')

# ---------------------------------------------------------------- PWR ladder
LAD = {'2173': [50.99, 56.99, 64.99, 79.99],
       '2407': [66.99, 72.99, 93.99, 114.99],
       '2174': [28.99, 36.99, 37.99, 46.99]}
for sh, prices in LAD.items():
    got = sorted(r['p'] for r in rows if r['brand'] == 'PWR' and r['shape'] == sh)
    ck(got == prices, 'PowerStop %s ladder %s (got %s)' % (sh, prices, got))
ck(abs((79.99 - 50.99) - 29.00) < .005, '2173 step $29.00')
ck(abs((114.99 - 66.99) - 48.00) < .005, '2407 step $48.00')
ck(abs((46.99 - 28.99) - 18.00) < .005, '2174 step $18.00')
has('`$50.99 → $56.99 → $64.99 → $79.99`')
has('`$66.99 → $72.99 → $93.99 → $114.99`')
has('`$28.99 → $36.99 → $37.99 → $46.99`')
has('It is $29.00 on `2173`, $48.00 on `2407`, and $18.00 on `2174`')

# ---------------------------------------------------------------- disclosure
ck(sum(1 for r in rows if r['position']) == 17, '17 state position (got %d)'
   % sum(1 for r in rows if r['position']))
ck(sum(1 for r in rows if not r['position']) == 26, '26 omit position')
has('**17 of 43**')
has('Twenty-six of the forty-three descriptions')

MAT = ('ceramic', 'semi-metallic', 'metallic', 'carbon', 'hybrid', 'organic',
       'ferro-carbon')
nmat = sum(1 for r in rows if any(m in r['desc'].lower() for m in MAT))
ck(nmat == 20, '20 name a compound word in the description (got %d)' % nmat)
ck(43 - nmat == 23, '23 name no compound word there')
has('Twenty-three never name it there')
ck(sum(1 for r in rows if r['desc'].strip() and len(r['desc'].split()) <= 6) == 16,
   '16 descriptions are six words or fewer')

bare = [r['mpn'] for r in rows if r['desc'].strip() == 'Disc Brake Pad']
ck(len(bare) == 9, 'nine literally "Disc Brake Pad" (got %d)' % len(bare))
ck(all(m.startswith('EBC') for m in bare), 'all nine are EBC')
ck(len([r for r in rows if r['brand'] == 'EBC']) == 12, 'twelve EBC listings')
has('Nine of the twelve EBC listings are literally just the four')

ck(sum(1 for r in rows if 'Rotor Thickness' in r['desc']) == 2, 'two rotor-thickness pads')
ck(all(m.startswith('HWK') for m, r in by.items() if 'Rotor Thickness' in r['desc']),
   'both are Hawk')
ck(all('0.575 in.' in r['desc'] for r in rows if 'Rotor Thickness' in r['desc']),
   'both say 0.575 in.')
has('**2 of 43**')

# ---------------------------------------------------------------- grade/temp
GR = re.compile(r'\b[A-H]{2}-?rated\b|\bgrade[d]? [A-H]{2}\b')
TP = re.compile(r'\d[\d,]*\s*(?:degrees?\s*F|°\s*F)')
grade = sorted(r['mpn'] for r in rows if GR.search(r['detail']))
temp = sorted(r['mpn'] for r in rows if TP.search(r['detail']))
EBC3 = ['EBC-ED93067', 'EBC-ED93097', 'EBC-ED93098']
ck(grade == EBC3, 'three EBC pads publish a letter grade (got %s)' % grade)
ck(temp == EBC3, 'the same three publish a temperature (got %s)' % temp)
ck(all('GG-rated' in by[m]['detail'] and '1,400 degrees F' in by[m]['detail'] for m in EBC3),
   'all three carry the identical GG-rated / 1,400 degrees F wording')
ck(len(rows) - len(grade) == 40, '40 listings publish no letter grade')
ck(sum(1 for r in BLK if re.search(r'\bcoefficient\b', r['detail'], re.I)) == 0,
   'no block uses the word coefficient')
has('**Three listings in these forty-three mention a letter grade**')
has('The other forty publish nothing comparable')
has('| A friction letter grade | **3 of 43** | Three EBC Extra-Duty pads, in prose |')
has('| A temperature figure | **3 of 43** | The same three listings |')
has('`AMECA-tested and GG-rated as "highest in friction"`')
has('`in temperatures exceeding 1,400 degrees F`')
ck(by['EBC-ED93097']['desc'].startswith('Disc Brake Pad'), 'ED93097 has a bare desc')
has('all three EBC Extra-Duty')

# ---------------------------------------------------------------- spec block
NB = 39
ck(sum(1 for r in rows if r['material']) == NB, '39 listings have a spec block (got %d)'
   % sum(1 for r in rows if r['material']))
noblk = [r['mpn'] for r in rows if not r['material']]
ck(sorted(noblk) == sorted(['ADO-87866865', 'TBI-TIM-D1910SD',
                            'TBI-TIM-D2173SD', 'TBI-TIM-D2174SD']),
   'the four blockless listings (got %s)' % noblk)
has('**39 of the 43**')
has('Three of those four are the Timbren pads and the fourth is ACDelco `87866865`')

ck(all(r['stock_calipers'] == 'Yes' for r in BLK), 'Stock Calipers is Yes on all 39')
ck(all(r['stock_rotors'] == 'Yes' for r in BLK), 'Stock Rotors is Yes on all 39')
ck([r['mpn'] for r in BLK if r['slotted'] == 'No'] == ['ADO-85537461'],
   'only 85537461 says No to slotted')
ck([r['mpn'] for r in BLK if r['drilled'] == 'No'] == ['ADO-85537461'],
   'only 85537461 says No to cross-drilled')
has('38 of 39 say `Yes` to slotted and to cross-drilled rotors')
has('ACDelco `85537461`, which says `No` to both')

ck(all(r['qty'] == 'Sold as a set.' for r in BLK), 'every Quantity is "Sold as a set."')
ck(all(r['construction'] == 'Integrally molded' for r in BLK),
   'every construction is Integrally molded')
has('`Sold as a set.` on every part that publishes it')
has('`Integrally molded` on every single part that publishes it')

# shims vs hardware
sh_y = sum(1 for r in BLK if r['shims'] == 'Yes')
hw_y = sum(1 for r in BLK if r['hardware'] == 'Yes')
ck(sh_y == 36, '36 say shims included (got %d)' % sh_y)
ck(hw_y == 16, '16 say hardware included (got %d)' % hw_y)
both = [r['mpn'] for r in BLK if r['shims'] == 'Yes' and r['hardware'] == 'No']
rev = [r['mpn'] for r in BLK if r['shims'] == 'No' and r['hardware'] == 'Yes']
ck(len(both) == 20, '20 ship a shim without hardware (got %d)' % len(both))
ck(rev == [], 'no block is the reverse')
has('**36 say shims are included and only 16 say hardware is**')
has('on 20 of the 39')

# material taxonomy
MATC = {'Ceramic': 13, 'Carbon fiber ceramic': 6, 'Aramid fiber': 6,
        'Semi-metallic': 5, 'Carbon granular': 3, 'Organic': 3,
        'Ferro-carbon': 2, 'Hybrid': 1}
for k, v in MATC.items():
    ck(sum(1 for r in BLK if r['material'] == k) == v,
       'material %s appears %d times' % (k, v))
ck(len({r['material'] for r in BLK}) == 8, 'eight distinct materials')
has('`Ceramic` (13), `Carbon fiber ceramic` (6), `Aramid fiber` (6), `Semi-metallic` (5)')

# FMSI
FM = [r for r in rows if r['fmsi']]
ck(len(FM) == 26, '26 listings publish an FMSI row (got %d)' % len(FM))
has('Twenty-six of the forty-three listings publish an FMSI row at all')
has('| An FMSI reference row | **26 of 43** |')
agree, disagree = [], []
for r in FM:
    d = r['fmsi'].lstrip('D')
    (agree if d in r['mpn'] else disagree).append(r['mpn'])
ck(len(agree) == 21, '21 FMSI rows agree with the part number (got %d)' % len(agree))
ck(sorted(disagree) == sorted(['ADO-85082348', 'EBC-DP63097', 'EBC-DP63098',
                               'EBC-DP43097R', 'EBC-DP43098R']),
   'the five FMSI rows that disagree (got %s)' % disagree)
has('twenty-one carry the FMSI shape number inside their own part number and five do not')
for mpn, f in (('ADO-85082348', 'D2232'), ('EBC-DP63097', 'D2173'),
               ('EBC-DP63098', 'D2174'), ('EBC-DP43097R', 'D2173'),
               ('EBC-DP43098R', 'D2174')):
    ck(by[mpn]['fmsi'] == f, '%s publishes %s' % (mpn, f))
has('| `85082348` | `D2232` |')
has('| `DP63097` | `D2173` |')
ck(abs(by['EBC-DP63097']['p'] - by['PWR-Z36-2173']['p'] - 30.00) < .005,
   'DP63097 is $30.00 above Z36-2173')
has('they sit **$30.00 apart**')
# agreement between part-number shape and FMSI where both exist
ck(len(agree) == 21, '21 FMSI rows agree with the part number (got %d)' % len(agree))
ck(sorted(disagree) == sorted(['ADO-85082348', 'EBC-DP63097', 'EBC-DP63098',
                               'EBC-DP43097R', 'EBC-DP43098R']),
   'the five FMSI rows that disagree (got %s)' % disagree)

# ---------------------------------------------------------------- verbatim claims
has('`Ceramic` (13), `Carbon fiber ceramic` (6), `Aramid fiber` (6), `Semi-metallic` (5)')
ck(by['BBO-P10103']['material'] == 'Semi-metallic', 'Brembo P10103 is Semi-metallic')
ck(by['EBC-ED93097']['material'] == 'Carbon granular', 'ED93097 is Carbon granular')
ck(by['PWR-Z36-2173']['material'] == 'Carbon fiber ceramic', 'Z36-2173 is carbon fiber ceramic')
ck(by['ADO-17D2173CB']['p'] == 41.99 and 'Ceramic' in by['ADO-17D2173CB']['desc'],
   'Ceramic at $41.99')
ck(by['MEV-TXBPC2173']['p'] == 123.99 and 'Ceramic' in by['MEV-TXBPC2173']['desc'],
   'Ceramic at $123.99')
has('`Ceramic` appears at $41.99 and at $123.99 on the same shape')
has('`high-friction`')

# 2407 all Front, 2174 four Rear
ck(all(r['position'] == 'Front' for r in rows if r['shape'] == '2407'),
   'all four 2407 state Front')
ck(sum(1 for r in rows if r['shape'] == '2174' and r['position'] == 'Rear') == 4,
   'four of eight 2174 state Rear')
has('all four `2407` listings say Front, and four of the eight `2174` listings say Rear')

# ---------------------------------------------------------------- structure
has('## Sources')
# English only as of 2 December 2026: the KR/ES translations were removed.
ck('## KR' not in s, 'retired KR section should be gone')
ck('## ES' not in s, 'retired ES section should be gone')
has('Notes on method')
has('25 November 2026')
ck(len(re.findall(r'\n## (KR|ES)', s)) == 0, 'no retired-language sections')
ck('![' not in s, 'no inline markdown images')
ck('commission' not in s.lower(), 'no commission disclosure anywhere')
ck('affiliate' not in s.lower(), 'no affiliate disclosure anywhere')
ck('sponsor' not in s.lower(), 'no sponsored-link language anywhere')

# ---------------------------------------------------------------- prices
listed = set('%.2f' % r['p'] for r in rows)
derived = {'29.00', '48.00', '18.00', '30.00', '39.99', '3.12', '3.66', '0.45', '0.55'}
quoted = set(q.replace(',', '') for q in re.findall(r'\$([\d,]+\.\d\d)', s))
extra = quoted - listed - derived
ck(not extra, 'every dollar figure traces to the TSV or a stated derivation (extra: %s)'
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
