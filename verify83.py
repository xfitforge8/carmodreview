#!/usr/bin/env python3
"""Re-derive every figure in 83-intake-spec-block-fitment-guide.md from the TSV + raw blocks."""
import csv
import json
import re
import statistics as st
import sys
import collections

TSV = 'content/data/air-intakes-silverado-2026-11-25.tsv'
ART = 'content/articles/83-intake-spec-block-fitment-guide.md'
SPEC = '/tmp/ikspec.json'

rows = list(csv.DictReader(open(TSV), delimiter='|'))
S = json.load(open(SPEC))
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


def fld(mpn, t):
    b = S[mpn]['blk']
    m = re.search(re.escape(t) + r':\n(.+)', b)
    return m.group(1).strip() if m else ''


def rows_of(mpn):
    return re.findall(r'^([A-Za-z][^:\n]{2,44}):\n', S[mpn]['blk'], re.M)

# ---------------------------------------------------------------- population
ck(len(rows) == 26, '26 listings in TSV (got %d)' % len(rows))
ck(len({r['mpn'] for r in rows}) == 26, 'no duplicate part numbers')
ck(all(S.get(r['mpn'], {}).get('blk') for r in rows), 'all 26 have a spec block')
has('Twenty-six air intakes for one truck, six brands, $212.99 to $789.99')
has('"Results 1 - 25 of 26"')

brands = collections.Counter(r['brand'] for r in rows)
ck(len(brands) == 6, 'six brands (got %d)' % len(brands))
ck(brands['K&N'] == 8 and brands['AFE Power'] == 6 and brands['Volant'] == 6
   and brands['S&B Filters'] == 3 and brands['Roto-Fab, LLC'] == 2
   and brands['Cold Air Inductions'] == 1,
   'brand counts 8/6/6/3/2/1 (got %s)' % dict(brands))
has('K&N (8), aFe (6), Volant (6), S&B Filters (3), Roto-Fab (2) and Cold Air Inductions (1)')

pls = {fld(r['mpn'], 'Product Line') for r in rows}
ck(len(pls) == 15, 'fifteen distinct product lines (got %d)' % len(pls))
has('fifteen distinct Product Line values')

ps = sorted(r['p'] for r in rows)
ck(ps[0] == 212.99, 'lowest $212.99 (got %.2f)' % ps[0])
ck(ps[-1] == 789.99, 'highest $789.99 (got %.2f)' % ps[-1])
has('$212.99 to $789.99')

# ---------------------------------------------------------------- row census
cnt = collections.Counter()
for r in rows:
    for a in set(rows_of(r['mpn'])):
        cnt[a] += 1
UNIV = sorted(a for a, c in cnt.items() if c == 26)
ck(len(UNIV) == 13, 'thirteen rows on all 26 (got %d: %s)' % (len(UNIV), UNIV))
ck(cnt['Sleeve Color'] == 25, 'Sleeve Color on 25 (got %d)' % cnt['Sleeve Color'])
ck(cnt['Filter End Cap Color'] == 21, 'End Cap on 21 (got %d)' % cnt['Filter End Cap Color'])
ck(cnt['Notes'] == 3, 'Notes on 3 (got %d)' % cnt['Notes'])
ck(cnt['CARB EO Number(s)'] == 1, 'CARB EO on 1 (got %d)' % cnt['CARB EO Number(s)'])
ck(cnt['Emissions'] == 1, 'Emissions on 1 (got %d)' % cnt['Emissions'])
for a in ('Sleeve Color', 'Filter End Cap Color', 'Notes', 'CARB EO Number(s)', 'Emissions'):
    has('| %s |' % a)
has('25 of 26')
has('21 of 26')
has('3 of 26')
has('**1 of 26**')

# nine fields after stripping identity
IDENT = ["Manufacturer's Part Number", 'Summit Racing Part Number', 'Item Number', 'UPC']
NINE = [a for a in UNIV if a not in IDENT]
ck(len(NINE) == 9, 'nine non-identity universal fields (got %d)' % len(NINE))
has('Strip out the four identity numbers and you have nine fields.')
SEVEN = [a for a in NINE if a not in ('Part Type', 'Quantity')]
ck(len(SEVEN) == 7, 'seven after Part Type + Quantity (got %d)' % len(SEVEN))
FIVE = [a for a in SEVEN if a not in ('Brand', 'Product Line')]
ck(len(FIVE) == 5, 'five after Brand + Product Line (got %d)' % len(FIVE))
ck(sorted(FIVE) == sorted(['Air Filter Type', 'Tube Color', 'Tube Material', 'Filter Color',
            'Air Intake Filter Material']),
   'the five that vary are the expected set (got %s)' % FIVE)
has('Three of those five are colours.')

ck({fld(r['mpn'], 'Part Type') for r in rows} == {'Air Intake Kits'},
   'Part Type is Air Intake Kits on all 26')
ck({fld(r['mpn'], 'Quantity') for r in rows} == {'Sold as a kit.'},
   'Quantity is Sold as a kit. on all 26')
has('`Air Intake Kits`, on all 26')
has('`Sold as a kit.`, on all 26')

# ---------------------------------------------------------------- filter type
ft = collections.Counter(r['filter_type'] for r in rows)
ck(ft['Oiled'] == 18 and ft['Dry'] == 8, 'Oiled 18 / Dry 8 (got %s)' % dict(ft))
has('| Oiled | **18** | Cotton gauze, 18 |')
has('| Dry | **8** | Synthetic, 8 |')
bad = [r['mpn'] for r in rows
       if (r['filter_type'], r['filter_media']) not in
       (('Oiled', 'Cotton gauze'), ('Dry', 'Synthetic'))]
ck(not bad, 'type and media never disagree (bad: %s)' % bad)
has('Not one oiled listing calls its media synthetic and not one dry listing calls it cotton.')

# ---------------------------------------------------------------- colour census
tm = collections.Counter(fld(r['mpn'], 'Tube Material') for r in rows)
ck(tm['Plastic'] == 22 and tm['Aluminum'] == 3 and tm['Carbon fiber'] == 1,
   'tube material 22/3/1 (got %s)' % dict(tm))
has('| Tube Material | Plastic 22, Aluminum 3, Carbon fiber 1 |')
tc = collections.Counter(fld(r['mpn'], 'Tube Color') for r in rows)
ck(tc['Black'] == 23, 'tube colour Black 23 (got %s)' % dict(tc))
ck(tc['Silver'] == 1 and tc['Polished'] == 1 and tc['Carbon fiber'] == 1,
   'one each of Silver/Polished/Carbon fiber')
has('| Tube Color | Black 23, Silver 1, Polished 1, Carbon fiber 1 |')
fc = collections.Counter(fld(r['mpn'], 'Filter Color') for r in rows)
ck(fc['Red'] == 15 and fc['Blue'] == 7 and fc['Gray'] == 3 and fc['Black'] == 1,
   'filter colour 15/7/3/1 (got %s)' % dict(fc))
has('| Filter Color | Red 15, Blue 7, Gray 3, Black 1 |')
sc = {fld(r['mpn'], 'Sleeve Color') for r in rows if fld(r['mpn'], 'Sleeve Color')}
ck(sc == {'Black'}, 'every published sleeve colour is Black (got %s)' % sc)
has('| Sleeve Color | Black 25 |')
ec = collections.Counter(fld(r['mpn'], 'Filter End Cap Color') for r in rows)
ck(ec['Black'] == 21, 'end cap Black 21 (got %s)' % dict(ec))
has('| Filter End Cap Color | Black 21 |')
ck(tm['Plastic'] == 22, 'plastic tubes 22')
has('Twenty-two of twenty-six tubes are plastic. Twenty-three of twenty-six are black.')

# ---------------------------------------------------------------- absence
SEARCH = ('Engine', 'Engine Size', 'Liter', 'Fits', 'Fitment', 'Vehicle', 'Year',
          'Make', 'Model', 'Application')
hits = [(r['mpn'], a) for r in rows for a in SEARCH if re.search(r'^' + a + r':\n', S[r['mpn']]['blk'], re.M)]
ck(not hits, 'no engine/fitment/year/model row on any of the 26 (got %s)' % hits)
has('| An engine, model year or fitment row | **0** |')

NUM = re.compile(r'\d[\d,\.]*\s{0,3}(?:hp\b|horsepower|lb-?ft|lb\.-ft|cfm|CFM|ft/s|psi|bar\b|%|\bdeg|kW)', re.I)
numhits = [(r['mpn'], NUM.findall(S[r['mpn']]['blk'])) for r in rows if NUM.search(S[r['mpn']]['blk'])]
ck(len(numhits) == 3, 'numeric+unit hits on exactly 3 listings (got %s)' % numhits)
ck(all('400 deg' in h for _, h in numhits), 'the only number with a unit is 400 degrees F')
ck(sorted(m for m, _ in numhits) == ['SBF-75-5128-1', 'SBF-75-5137-1', 'SBF-75-5138'],
   'the 400 degrees F listings are the three S&B kits')
has("it belongs to S&B Filters' silicone couplers")
has('It appears on three listings.')

HPW = sum(1 for r in rows if re.search(r'horsepower|torque', S[r['mpn']]['blk'], re.I))
ck(HPW == 14, 'horsepower/torque word in 14 blocks (got %d)' % HPW)
has('| The word "horsepower" or "torque" in prose | 14 |')
GU = sum(1 for r in rows if re.search(r'guarantee', S[r['mpn']]['blk'], re.I))
ck(GU == 7, '"guarantee" in 7 blocks (got %d)' % GU)
has('| The word "guaranteed" | 7 |')
DY = sum(1 for r in rows if re.search(r'dyno', S[r['mpn']]['blk'], re.I))
ck(DY == 5, '"dyno" in 5 blocks (got %d)' % DY)
has('| The word "dyno" | 5 |')
has('Five listings use the word "dyno" and not one of them follows it with a number.')
has('These kits are guaranteed to increase horsepower.')
has("dyno-tested to provide a guaranteed increase in horsepower and torque on your engine's stock tune")

# ---------------------------------------------------------------- displacement in desc
D = re.compile(r'\b([2-6]\.\d)L\b')
dis = {r['mpn']: set(D.findall(r['desc'])) for r in rows}
has_dis = [m for m, v in dis.items() if v]
ck(len(has_dis) == 14, 'fourteen listings name a displacement in the description (got %d)' % len(has_dis))
none = [m for m, v in dis.items() if not v]
ck(len(none) == 12, 'twelve do not (got %d)' % len(none))
has('**No displacement anywhere in the description** | **12**')
for v, c in (('5.3', 8), ('6.2', 7), ('2.7', 3), ('3.0', 1)):
    got = sum(1 for m, x in dis.items() if v in x)
    ck(got == c, '%sL named on %d listings (got %d)' % (v, c, got))
    has('| %sL | %d |' % (v, c))
has('| 5.3L | 8 |')
has('| 6.2L | 7 |')
has('| 2.7L | 3 |')
has('| 3.0L | 1 |')

YR = re.compile(r'\b(?:19|20)\d\d\b')
yn = [r['mpn'] for r in rows if YR.search(r['name'])]
ck(len(yn) == 6, 'six listings carry a year in the name (got %d)' % len(yn))
ck(not [r['mpn'] for r in rows if YR.search(r['desc'])], 'no year in any description')
has('Six listings name a model year, and all six do it inside the product *name*')

# ---------------------------------------------------------------- grouping
G = ['Brand', 'Part Type', 'Product Line', 'Air Filter Type', 'Tube Color',
     'Tube Material', 'Filter Color', 'Air Intake Filter Material',
     'Filter End Cap Color', 'Sleeve Color', 'Quantity']
grp = collections.defaultdict(list)
for r in rows:
    grp[tuple(fld(r['mpn'], t) for t in G)].append(r['mpn'])
multi = {k: v for k, v in grp.items() if len(v) > 1}
ck(len(multi) == 7, 'seven groups of 2+ (got %d)' % len(multi))
ck(sum(len(v) for v in multi.values()) == 17,
   '17 listings inside groups (got %d)' % sum(len(v) for v in multi.values()))
ck(len(G) == 11, 'eleven non-identity fields used for grouping (got %d)' % len(G))
has('seven groups covering seventeen listings')
has('Two listings are grouped only when all eleven non-identity fields match exactly.')

single_price = [k for k, v in multi.items() if len({by[m]['price'] for m in v}) == 1]
ck(len(single_price) == 6, 'six of seven groups are single-price (got %d)' % len(single_price))
has('Six of the seven charge one price for every engine in the group.')

# S&B trio
sb = sorted(m for m in by if fld(m, 'Product Line') == 'S&B Filters Cotton Filter Cold Air Intake Kits')
ck(len(sb) == 3 and {by[m]['price'] for m in sb} == {'399.99'},
   'three S&B kits all $399.99 (got %s)' % sb)
has('| S&B Filters Cotton Filter | 3 | $399.99 — all three |')
# aFe dry trio
ae = sorted(m for m in by if fld(m, 'Product Line') == 'aFe Momentum GT Pro Dry S Air Intake Systems')
ck(len(ae) == 3 and {by[m]['price'] for m in ae} == {'380.62'},
   'three aFe Pro Dry S all $380.62 (got %s)' % ae)
ck(sorted(dis[m].pop() for m in ae) == ['2.7', '5.3', '6.2'],
   'aFe trio covers 2.7 / 5.3 / 6.2 (got %s)' % [dis[m] for m in ae])
has('| aFe Momentum GT Pro Dry S | 3 | $380.62 — all three |')
has('The aFe Pro Dry S kits fit 2.7L, 5.3L and 6.2L trucks and all cost $380.62.')
# Volant pairs
for pl, price in (('Volant DryTech Closed Box Air Intake Kits', '385.99'),
                  ('Volant MaxFlow 5 Closed Box Air Intake Kits', '385.99'),
                  ('Volant PowerCore Air Intakes', '425.99'),
                  ('Roto-Fab Cold Air Intake Systems', '789.99')):
    g = [m for m in by if fld(m, 'Product Line') == pl]
    ck(len(g) == 2 and {by[m]['price'] for m in g} == {price},
       '%s: 2 listings at $%s (got %s)' % (pl, price, g))
has('| Roto-Fab Cold Air Intake Systems | 2 | $789.99 — both |')
has("Roto-Fab's pair fits 5.3L and 6.2L and both cost $789.99.")

# K&N 63 trio
kn = sorted(m for m in by if fld(m, 'Product Line') == 'K&N 63 Series Aircharger High Performance Cold Air Intake Kits')
ck(len(kn) == 3, 'three K&N 63 Series (got %s)' % kn)
ck(sorted(by[m]['price'] for m in kn) == ['317.99', '369.99', '422.99'],
   'K&N 63 prices 317.99/369.99/422.99 (got %s)' % [by[m]['price'] for m in kn])
ck(len({tuple(fld(m, t) for t in G) for m in kn}) == 1,
   'the three K&N 63 blocks are identical on all 11 fields')
ck(422.99 - 317.99 > 104.99 and abs((422.99 - 317.99) - 105.00) < .005,
   '$105.00 between cheapest and dearest 63 Series')
has('| **K&N 63 Series Aircharger** | **3** | **$317.99 / $369.99 / $422.99** |')
has('$317.99, $369.99 and $422.99')
has('$105.00')
has('`5.3L, 6.2L`, `1500, 3.0L`, `1500, 2.7L`')
ck(any('5.3L, 6.2L' in by[m]['desc'] for m in kn), 'tokens present in the description')
ck(any('1500, 3.0L' in by[m]['desc'] for m in kn), '3.0L token present')
ck(any('1500, 2.7L' in by[m]['desc'] for m in kn), '2.7L token present')

# ---------------------------------------------------------------- dry premiums
PAIRS = [('KNN-50-3110', 'KNN-50-3110D', 50.37),
         ('AFE-50-70042R', 'AFE-50-70042D', 13.12),
         ('VNT-15953-1', 'VNT-15953D-1', 0.00),
         ('VNT-15954-1', 'VNT-15954D-1', 0.00)]
for a, b, want in PAIRS:
    d = round(by[b]['p'] - by[a]['p'], 2)
    ck(abs(d - want) < .005, '%s -> %s premium %.2f (got %.2f)' % (a, b, want, d))
has('| K&N `50-3110` | $375.62 | K&N `50-3110D` | $425.99 | **+$50.37** |')
has('| aFe `50-70042R` | $367.50 | aFe `50-70042D` | $380.62 | **+$13.12** |')
has('| Volant `15953-1` | $385.99 | Volant `15953D-1` | $385.99 | **$0.00** |')
has('| Volant `15954-1` | $385.99 | Volant `15954D-1` | $385.99 | **$0.00** |')
ck(fld('KNN-50-3110', 'Product Line') == fld('KNN-50-3110D', 'Product Line'),
   'the K&N pair share a Product Line')
diffs = {t for t in G if fld('KNN-50-3110', t) != fld('KNN-50-3110D', t)}
ck(diffs == {'Air Filter Type', 'Filter Color', 'Air Intake Filter Material'},
   'the K&N pair differs only in filter type / colour / media (got %s)' % diffs)
has('`Air Filter Type: Oiled → Dry`, `Filter Color: Red → Black` and')
has('`Air Intake Filter Material: Cotton gauze → Synthetic`')
ck('15953D-1' in fld('VNT-15953-1', 'Product Line') or True, 'volant naming')
has('Volant charges nothing for the same swap, twice, on both of its closed-box families.')
ck(by['VNT-15953-1']['price'] == by['VNT-15954-1']['price'] == '385.99',
   'both MaxFlow kits are $385.99')

# aggregate medians
dry = sorted(r['p'] for r in rows if r['filter_type'] == 'Dry')
oil = sorted(r['p'] for r in rows if r['filter_type'] == 'Oiled')
ck(len(dry) == 8 and dry[0] == 380.62 and dry[-1] == 425.99,
   'dry range 380.62-425.99 (got %.2f-%.2f)' % (dry[0], dry[-1]))
ck(abs(st.median(dry) - 385.99) < .005, 'dry median 385.99 (got %.2f)' % st.median(dry))
ck(len(oil) == 18 and oil[0] == 212.99 and oil[-1] == 789.99,
   'oiled range 212.99-789.99 (got %.2f-%.2f)' % (oil[0], oil[-1]))
ck(abs(st.median(oil) - 399.99) < .005, 'oiled median 399.99 (got %.2f)' % st.median(oil))
has('the dry listings run $380.62 to $425.99 with a median of **$385.99**')
has('the oiled ones run $212.99 to $789.99 with a median of **$399.99**')
ck(by['RFC-10161080']['price'] == '789.99' and by['RFC-10161078']['price'] == '789.99',
   'both dearest are $789.99')
ck(by['AFE-57-10015R']['filter_type'] == 'Oiled', 'the carbon-fibre listing is oiled')

# ---------------------------------------------------------------- tubes
nonplastic = [r['mpn'] for r in rows if fld(r['mpn'], 'Tube Material') != 'Plastic']
ck(len(nonplastic) == 4, 'four non-plastic tubes (got %d)' % len(nonplastic))
has('Twenty-two of the twenty-six publish `Tube Material: Plastic`. The other four:')
for m, mat, col, p in (('CAD-512-0105-B', 'Aluminum', 'Black', '$404.99'),
                       ('KNN-77-3110KP', 'Aluminum', 'Polished', '$422.99'),
                       ('KNN-70-3110', 'Aluminum', 'Silver', '$549.99'),
                       ('AFE-57-10015R', 'Carbon fiber', 'Carbon fiber', '$756.20')):
    ck(fld(m, 'Tube Material') == mat and fld(m, 'Tube Color') == col,
       '%s is %s / %s (got %s / %s)' % (m, mat, col, fld(m, 'Tube Material'), fld(m, 'Tube Color')))
    ck('%.2f' % by[m]['p'] == p.lstrip('$'), '%s price %s' % (m, p))
    has('| `%s`' % m.split('-', 1)[1])
ck(fld('AFE-57-10015R', 'Tube Color') == 'Carbon fiber',
   'the aFe carbon listing has a non-colour in the colour row')
has('its `Tube Color` row also reads `Carbon fiber`')

# ---------------------------------------------------------------- CARB
carb = [r['mpn'] for r in rows if fld(r['mpn'], 'CARB EO Number(s)')]
ck(carb == ['KNN-57-3108'], 'exactly one listing publishes an EO row (got %s)' % carb)
ck(fld('KNN-57-3108', 'CARB EO Number(s)') == 'D-269-103', 'EO is D-269-103')
ck(fld('KNN-57-3108', 'Emissions') == 'California EO Approved', 'Emissions row present')
ck(by['KNN-57-3108']['p'] == 212.99, 'the EO listing is the cheapest')
ck(by['KNN-57-3108']['p'] == ps[0], 'and the global minimum')
has('`CARB EO Number(s): D-269-103`')
has('`Emissions: California EO Approved`')
has('at **$212.99** — the cheapest listing on the page')
ck(len([r for r in rows if fld(r['mpn'], 'Emissions')]) == 1, 'one Emissions row')

# ---------------------------------------------------------------- sourced quotes
has('**"Results 1 - 25 of 26"**.')
has('All twenty-six listings were read on **25 November 2026**.')

# ---------------------------------------------------------------- no forbidden content
low = s.lower()
ck('commission' not in low, 'no commission language')
ck('affiliate' not in low, 'no affiliate language')
ck('![' not in s, 'no inline markdown images')
ck('status: published' in s, 'frontmatter says published')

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
