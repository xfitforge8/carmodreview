#!/usr/bin/env python3
"""Re-derive every figure in 80-exhaust-clamp-types-guide.md from the TSV."""
import csv
import re
import statistics as st
import sys

TSV = 'content/data/exhaust-clamps-2026-11-24.tsv'
ART = 'content/articles/80-exhaust-clamp-types-guide.md'
rows = list(csv.DictReader(open(TSV), delimiter='|'))
s = open(ART).read()
flat = ' '.join(s.split())

for r in rows:
    r['p'] = float(r['price'])
    r['rev'] = int(r['reviews']) if r['reviews'] else 0
    r['rat'] = float(r['rating']) if r['rating'] else None
    d = r['diameter'].replace(' in.', '').strip()
    try:
        r['d'] = '%.3f' % float(d)
    except ValueError:
        r['d'] = ''

n = [0]
fails = []


def ck(c, l):
    n[0] += 1
    if not c:
        fails.append(l)
        print('FAIL  %s' % l)
    else:
        print('  ok  %s' % l)


def has(x, l=None):
    ck(' '.join(x.split()) in flat, l or ('article contains %r' % x))


# ---------------------------------------------------------------- population
ck(len(rows) == 159, '159 clamps in TSV')
ck(sum(1 for r in rows if r['brand'] == 'Summit Racing') == 109, '109 Summit Racing')
ck(sum(1 for r in rows if r['brand'] == 'Vibrant Performance') == 50, '50 Vibrant')
ck(len(set(r['mpn'] for r in rows)) == 159, 'no duplicate part numbers')
has('One hundred fifty-nine exhaust clamps. Two brands')

ps = sorted(r['p'] for r in rows)
ck(ps[0] == 2.99, 'lowest $2.99')
ck(ps[-1] == 199.99, 'highest $199.99')
ck(abs(ps[-1] / ps[0] - 66.9) < 0.05, 'ratio 66.9x')
has('$2.99 to $199.99')

# ---------------------------------------------------------------- style table
EXP = {
    'U-bolt': (23, 2.99, 17.99, 8.99),
    'Guillotine': (5, 6.99, 8.99, 6.99),
    'Band clamp': (41, 5.99, 134.91, 12.99),
    'Lap joint': (10, 8.99, 98.91, 14.49),
    'Butt joint': (13, 7.99, 46.99, 15.99),
    'V-band': (66, 9.99, 199.99, 39.99),
}
for sty, (cnt, lo, hi, med) in EXP.items():
    g = sorted(r['p'] for r in rows if r['style'] == sty)
    ck(len(g) == cnt, '%s count %d (got %d)' % (sty, cnt, len(g)))
    ck(abs(g[0] - lo) < .005, '%s low $%.2f' % (sty, lo))
    ck(abs(g[-1] - hi) < .005, '%s high $%.2f' % (sty, hi))
    ck(abs(st.median(g) - med) < .005, '%s median $%.2f' % (sty, med))
ck(sum(EXP[k][0] for k in EXP) == 158, 'style counts sum to 158 of 159 (one unclassified)')
has('| U-bolt | 23 | **$2.99 – $17.99** | **$8.99** |')
has('| V-band | 66 | **$9.99 – $199.99** | **$39.99** |')
has('| Band clamp | 41 | $5.99 – $134.91 | $12.99 |')

# ---------------------------------------------------------------- 3-inch set
three = [r for r in rows if r['d'] == '3.000']
ck(len(three) == 22, '22 three-inch clamps (got %d)' % len(three))
tp = sorted(r['p'] for r in three)
ck(tp[0] == 3.99 and tp[-1] == 98.91, '3-inch range $3.99-$98.91')
ck(abs(tp[-1] / tp[0] - 24.8) < 0.05, '3-inch ratio 24.8x')
has('twenty-two clamps from $3.99 to $98.91')
for r in three:
    if r['sold_as'] == 'set':
        continue
    ck(r['mpn'] in s, '3-inch table lists %s' % r['mpn'])

# ---------------------------------------------------------------- kit vs each
by = {r['mpn']: r for r in rows}
ck(by['VPE-1491']['p'] == 86.99, 'VPE-1491 $86.99')
ck(by['VPE-1491C']['p'] == 31.99, 'VPE-1491C $31.99')
ck(abs(by['VPE-1491']['p'] - by['VPE-1491C']['p'] - 55.00) < .005, 'gap $55.00')
ck(by['VPE-1491']['sold_as'] == 'kit', 'VPE-1491 sold as kit')
ck(by['VPE-1491C']['sold_as'] == 'each', 'VPE-1491C sold as each')
has('| VPE-1491 | **$86.99** | Sold as a kit |')
has('| VPE-1491C | **$31.99** | Sold individually |')
has('Kit includes 2 flanges and 1 clamp')
has('Clamp only. Made of T300 stainless steel. V-band flanges are not included.')

gaps = []
for mpn, r in by.items():
    if mpn.endswith('C') and mpn[:-1] in by:
        b = by[mpn[:-1]]
        if b['sold_as'] == 'kit' and r['sold_as'] == 'each':
            gaps.append(b['p'] - r['p'])
ck(len(gaps) == 9, 'nine kit/each pairs (got %d)' % len(gaps))
ck(abs(min(gaps) - 54.00) < .005, 'smallest gap $54.00')
ck(abs(max(gaps) - 104.00) < .005, 'largest gap $104.00')
has('$54.00 at the small sizes and $104.00 at 5 inch')

# ---------------------------------------------------------------- ten-packs
sets = [r for r in rows if r['sold_as'] == 'set']
ck(len(sets) == 12, 'twelve ten-packs')
good = 0
for r in sets:
    same = [x for x in rows if x['d'] == r['d'] and x['finish'] == r['finish']
            and x['material'] == r['material'] and x['sold_as'] == 'each'
            and x['brand'] == r['brand']]
    if len(same) != 1:
        continue
    if abs(r['p'] - round(same[0]['p'] * 10 * 0.9, 2)) < 0.015:
        good += 1
ck(good == 12, 'all twelve sets exactly 10.0%% off ten singles (got %d)' % good)
ck(abs(by['BPK-1109']['p'] - 98.91) < .005, 'BPK-1109 $98.91')
ck(abs(by['BPK-1106']['p'] - 98.91) < .005, 'BPK-1106 $98.91')
ck(abs(by['BPK-1110']['p'] - 116.91) < .005, 'BPK-1110 $116.91')
ck(abs(by['BPK-1117']['p'] - 134.91) < .005, 'BPK-1117 $134.91')
has('| BPK-1109, 2.25" polished | $109.90 | **$98.91** | 10.0% |')
has('| BPK-1106, 3.00" natural | $109.90 | **$98.91** | 10.0% |')
has('| BPK-1110, 4.00" natural | $129.90 | **$116.91** | 10.0% |')
has('| BPK-1117, 6.00" natural | $149.90 | **$134.91** | 10.0% |')
ck(abs(10 * 10.99 - 109.90) < .005, '10 x $10.99 = $109.90')
ck(abs(10 * 12.99 - 129.90) < .005, '10 x $12.99 = $129.90')
ck(abs(10 * 14.99 - 149.90) < .005, '10 x $14.99 = $149.90')

# ---------------------------------------------------------------- no torque
TK = ('torque', 'ft-lb', 'ft. lb', 'in-lb', 'n-m', 'nm')
tot = sum(1 for r in rows if any(k in (r['desc'] + r['name']).lower() for k in TK))
ck(tot == 0, 'zero torque figures across all 159 (got %d)' % tot)
has('**Zero of the 159 clamps publish a torque specification.**')

# ---------------------------------------------------------------- material gaps
ug = [r for r in rows if r['material'] == 'Stainless (grade not published)']
ck(len(ug) == 38, '38 ungraded stainless (got %d)' % len(ug))
has('**Thirty-eight listings say "stainless" without naming a grade.**')

nod = [r for r in rows if not r['d']]
ck(len(nod) == 10, '10 clamps publish no diameter (got %d)' % len(nod))
has('**Ten listings publish no diameter at all**')
ck(by['VPE-17119']['diameter'] == '6.250', 'VPE-17119 publishes 6.250')
has('6.250 inches')

# ---------------------------------------------------------------- diameter spelling
ck(sum(1 for r in rows if r['diameter'] in ('3', '3.00', '3.000')) == 22,
   '3-inch spelled three ways across the set')
dias = sorted(set(r['d'] for r in rows if r['d']))
ck(len(dias) == 14, 'fourteen distinct diameters (got %d)' % len(dias))
ck(dias[0] == '1.500' and dias[-1] == '6.250', 'diameters run 1.500 to 6.250')
has('Fourteen distinct diameters are in the set, from 1.500 to 6.250 inches')

# ---------------------------------------------------------------- reviews cited
ck(by['SUM-681300']['rev'] == 107, 'SUM-681300 has 107 reviews')
ck(by['SUM-681300']['rat'] == 4.39, 'SUM-681300 rated 4.39')
has('107 reviews at 4.39')
top2 = sorted(rows, key=lambda r: -r['rev'])[1]
ck(top2['mpn'] == 'SUM-681300', 'SUM-681300 is second-most-reviewed')

# ---------------------------------------------------------------- structural
has('## Sources')
# English only as of 2 December 2026: the KR/ES translations were removed.
ck('## KR' not in s, 'retired KR section should be gone')
ck('## ES' not in s, 'retired ES section should be gone')
has('Notes on method')
has('24 November 2026')
ck(len(re.findall(r'\n## (KR|ES)', s)) == 0, 'no retired-language sections')
ck('![' not in s, 'no inline markdown images')
ck('commission' not in s.lower(), 'no commission disclosure anywhere in the article')
ck('affiliate' not in s.lower(), 'no affiliate disclosure anywhere in the article')
ck('sponsor' not in s.lower(), 'no sponsored-link language anywhere in the article')

# ---------------------------------------------------------------- prices quoted
listed = set('%.2f' % v for v in (r['p'] for r in rows))
derived = set()
for r in sets:
    same = [x for x in rows if x['d'] == r['d'] and x['finish'] == r['finish']
            and x['material'] == r['material'] and x['sold_as'] == 'each'
            and x['brand'] == r['brand']]
    if len(same) == 1:
        derived.add('%.2f' % (same[0]['p'] * 10))
        derived.add('%.2f' % r['p'])
derived.add('%.2f' % (by['VPE-1491']['p'] - by['VPE-1491C']['p']))
derived.update('%.2f' % g for g in gaps)
derived.add('%.2f' % st.median([r['p'] for r in rows if r['style'] == 'Lap joint']))
quoted = set(q.replace(',', '') for q in re.findall(r'\$([\d,]+\.\d\d)', s))
extra = quoted - listed - derived
ck(not extra, 'every dollar figure traces to the TSV or a stated derivation (extra: %s)'
   % sorted(extra))

# ---------------------------------------------------------------- word count
en = s.split('## EN')[1].split('## Sources')[0]
prose = re.sub(r'\|.*\|', '', en)
prose = re.sub(r'^#+.*$', '', prose, flags=re.M)
prose = re.sub(r'<p class="buyrow">.*?</p>', '', prose, flags=re.S)
wc = len(re.findall(r"[A-Za-z0-9$][A-Za-z0-9'$.,%-]*", prose))
ck(1200 <= wc <= 1800, 'EN prose word count %d in range 1200-1800' % wc)

print('\n%d assertions, %d failures' % (n[0], len(fails)))
print('EN prose words: %d' % wc)
if fails:
    print('\nFAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
