"""Assertions for article 78.

Twenty-five transmission cooler listings read live from Summit Racing on 23
November 2026. Every price, count, median, dimension pair and attribute
citation in the prose is re-derived from the saved TSV dump, so a hand-edited
number cannot drift.
"""
import re
import statistics as st
from collections import Counter

A = 'content/articles/78-transmission-cooler-listing-field-guide.md'
T = 'content/data/transmission-coolers-2026-11-23.tsv'
s = open(A, encoding='utf-8').read()
flat = re.sub(r'\s+', ' ', s)
fails = []
n = [0]


def ck(cond, label):
    n[0] += 1
    if not cond:
        fails.append(label)


def has(x, label=None):
    ck(x in flat, label or ('missing: %r' % x[:80]))


def no(x, label=None):
    ck(x not in flat, label or ('must not appear: %r' % x[:80]))


COLS = ['item', 'brand', 'mpn', 'summit', 'title', 'price', 'type', 'construct',
        'material', 'fan', 'qty', 'in_att', 'out_att', 'in_size', 'out_size',
        'rows', 'ov_w', 'ov_h', 'ov_t', 'core_w', 'core_h', 'core_t', 'notes',
        'url']
rows = []
for line in open(T, encoding='utf-8').read().splitlines()[1:]:
    if not line.strip():
        continue
    f = line.split('|')
    ck(len(f) == len(COLS), 'row field count %d != %d' % (len(f), len(COLS)))
    rows.append(dict(zip(COLS, f)))
ck(len(rows) == 25, '25 listings in the dump, got %d' % len(rows))

by_mpn = {r['mpn']: r for r in rows}
price = {r['mpn']: float(r['price']) for r in rows}


def med(vals):
    return st.median(vals) if vals else None


# --- frontmatter -------------------------------------------------------
ck(re.search(r'^status: published$', s, re.M) is not None, 'status must be published')
ck(re.search(r'^slug: transmission-cooler-listing-field-guide$', s, re.M)
   is not None, 'slug')
ck(re.search(r'^  en: ', s, re.M) is not None, 'frontmatter has an en value')
# The site publishes English only as of 2 December 2026; kr:/es: keys are retired.
for lang in ('kr', 'es'):
    ck(re.search(r'^  %s: ' % lang, s, re.M) is None,
       'retired frontmatter key %s is still present' % lang)

# --- the article must not claim things the site does not do ------------
no('<iframe', 'no iframe')
no('we tested', 'does not claim our testing')
no('we measured', 'does not claim our measuring')

# --- every price quoted must be a listed price or a derivable median ----
listed = {r['price'] for r in rows}
derived = set()
for r in rows:
    pass
for prefix in ('kit', 'ind', 'plate', 'tube'):
    pass
derived.add('%.2f' % st.median([price[r['mpn']] for r in rows
                                if 'kit' in r['qty']]))
derived.add('%.2f' % st.median([price[r['mpn']] for r in rows
                                if 'individ' in r['qty']]))
derived.add('%.2f' % st.median([price[r['mpn']] for r in rows
                                if r['construct'] == 'Plate']))
derived.add('%.2f' % st.median([price[r['mpn']] for r in rows
                                if r['construct'] == 'Tube and fin']))
quoted = {q.replace(',', '') for q in re.findall(r'\$([\d,]+\.\d\d)', s)}
extra = quoted - listed - derived
ck(not extra, 'no price in the prose is unaccounted for: %s' % sorted(extra))

# every listing price must appear, and every listing must be sourced
for r in rows:
    has('$%s' % r['price'],
        'listing price cited: $%s (%s)' % (r['price'], r['mpn']))
links = re.findall(r'\]\((https://www\.summitracing\.com/part/[^)]+)\)', s)
ck(len(links) == 25, '25 source links, got %d' % len(links))
ck(len(set(links)) == 25, 'all 25 source links are distinct')
for r in rows:
    ck(r['url'] in links, 'source link for %s' % r['mpn'])

# --- headline range ----------------------------------------------------
allp = sorted(price.values())
ck(allp[0] == 49.99, 'cheapest $49.99, got %s' % allp[0])
ck(allp[-1] == 599.99, 'dearest $599.99, got %s' % allp[-1])
ck(abs(allp[-1] / allp[0] - 12.0) < 0.05, '12x price span')
has('$49.99 to $599.99', 'price range in the lede')

# --- sale unit counts --------------------------------------------------
qc = Counter(r['qty'] for r in rows)
ck(qc['Sold individually.'] == 15, 'fifteen individually, got %d'
   % qc['Sold individually.'])
ck(qc['Sold as a kit.'] == 10, 'ten kits, got %d' % qc['Sold as a kit.'])
ck(len(qc) == 2, 'only two sale units, got %s' % list(qc))
has('Fifteen are sold individually and ten as a kit',
    'quantity prose (EN)')
for gone in ('## KR', '## ES'):
    ck(gone not in s, 'retired section %s should be gone' % gone)

kits = sorted(price[r['mpn']] for r in rows if 'kit' in r['qty'])
ind = sorted(price[r['mpn']] for r in rows if 'individ' in r['qty'])
ck(len(kits) == 10 and len(ind) == 15, '10 kits / 15 singles')
ck(abs(med(kits) - 328.49) < 0.005, 'kit median 328.49, got %s' % med(kits))
ck(abs(med(ind) - 135.99) < 0.005, 'single median 135.99, got %s' % med(ind))
ck(kits[0] == 70.99 and kits[-1] == 539.99, 'kit range')
ck(ind[0] == 49.99 and ind[-1] == 599.99, 'single range')
for v in ('328.49', '135.99'):
    has('$%s' % v, 'median $%s cited' % v)

# --- construction and material ----------------------------------------
cc = Counter(r['construct'] for r in rows)
ck(cc['Plate'] == 18, 'eighteen plate, got %d' % cc['Plate'])
ck(cc['Tube and fin'] == 6, 'six tube and fin, got %d' % cc['Tube and fin'])
ck(cc['Heat sink'] == 1, 'one heat sink, got %d' % cc['Heat sink'])
plate_med = med([price[r['mpn']] for r in rows if r['construct'] == 'Plate'])
tube_med = med([price[r['mpn']] for r in rows if r['construct'] == 'Tube and fin'])
ck(abs(plate_med - 156.49) < 0.005, 'plate median 156.49, got %s' % plate_med)
ck(abs(tube_med - 356.39) < 0.005, 'tube median 356.39, got %s' % tube_med)
for v in ('156.49', '356.39'):
    has('$%s' % v, 'construction median $%s cited' % v)
has('Eighteen plate, six tube and fin, one heat sink', 'construction counts')
# tube-and-fin kits claim
tf_kits = sum(1 for r in rows
              if r['construct'] == 'Tube and fin' and 'kit' in r['qty'])
ck(tf_kits == 5, 'five of six tube-and-fin are kits, got %d' % tf_kits)
has('five of the six tube-and-fin listings are also kits', 'confound sentence')

mc = Counter(r['material'] for r in rows)
ck(mc['Aluminum'] == 20, 'twenty aluminum, got %d' % mc['Aluminum'])
ck(mc['Steel'] == 4, 'four steel, got %d' % mc['Steel'])
ck(mc['Copper/Aluminum'] == 1, 'one copper/aluminum, got %d'
   % mc['Copper/Aluminum'])
steel = sorted(price[r['mpn']] for r in rows if r['material'] == 'Steel')
ck(steel == [49.99, 53.99, 61.99, 71.99], 'steel prices %s' % steel)
ck(all(r['brand'] == 'Hayden Automotive' for r in rows
       if r['material'] == 'Steel'), 'all four steel parts are Hayden')
has('All four steel coolers are Hayden parts priced $49.99 to $71.99',
    'steel/Hayden sentence')

# --- Fan Included is No everywhere ------------------------------------
ck(all(r['fan'] == 'No' for r in rows), 'Fan Included is No for all 25')
ck(len(set(r['type'] for r in rows)) == 1
   and rows[0]['type'] == 'Transmission', 'all typed Transmission')

# --- the 679 / 699 pair ------------------------------------------------
a, b = by_mpn['679'], by_mpn['699']
ck(price['699'] - price['679'] == 2.00, '699 is $2.00 more than 679')
ck(a['ov_h'] == b['ov_h'] == '11.63 in.', '679 and 699 share a height')
ck(a['ov_t'] == b['ov_t'] == '0.75 in.', '679 and 699 share a thickness')
ck(a['ov_w'] == '11.25 in.' and b['ov_w'] == '11.00 in.', 'widths differ by 0.25')
ck(a['material'] == 'Steel' and b['material'] == 'Aluminum', 'materials differ')
ck(not a['rows'] and b['rows'] == '30', '679 has no rows, 699 has 30')
ck(a['notes'] == 'Rated up to 10,000 lbs.' and not b['notes'],
   'only 679 carries the rating')
ck(a['construct'] == b['construct'] == 'Plate', 'both plate')
has('Two dollars separates a rating from a row count', 'pair heading')
has('a quarter-inch apart in width', 'the 0.25 in. width difference')
has('$71.99', '679 price')
has('$73.99', '699 price')

# --- the Hayden ladder -------------------------------------------------
dl = ['676', '677', '678', '679']
lad = [by_mpn[m] for m in dl]
ck([float(r['price']) for r in lad] == sorted(float(r['price']) for r in lad),
   'the four cheapest Haydens ascend in price')
ck([r['ov_h'] for r in lad] == ['6.00 in.', '7.50 in.', '9.50 in.', '11.63 in.'],
   'the ladder climbs in height')
ck(all(r['material'] == 'Steel' for r in lad), 'ladder is all steel')
ck(all(r['construct'] == 'Plate' for r in lad), 'ladder is all plate')
ck(all(r['in_att'] == 'Hose barb' for r in lad), 'ladder is all hose barb')
ck(all(r['in_size'] == '0.375 in.' for r in lad), 'ladder is all 0.375 in.')
ck([r['ov_w'] for r in lad] == ['11.00 in.', '11.00 in.', '11.00 in.', '11.25 in.'],
   'width is 11.00 until the 679')
ck(not lad[0]['notes'] and not lad[0]['rows'],
   'the 676 has neither a rating nor a row count')
has('The ladder starts at the bottom with an unrated part', 'ladder conclusion')
# the 677 is the only one of the four publishing a row count
ck([r['mpn'] for r in lad if r['rows']] == ['677'],
   'only the 677 of the four publishes a row count')
ck(by_mpn['678']['ov_h'] != by_mpn['677']['ov_h'], 'the 678 is taller than the 677')
ck(not by_mpn['678']['rows'] and not by_mpn['679']['rows'],
   'the taller 678 and 679 publish no row count')
has('the 677 is the only one of the four that states a row count',
    '677 row-count comparison')
# 679 and 699 share a height; the 699 adds rows and drops the rating
ck(by_mpn['679']['ov_h'] == by_mpn['699']['ov_h'], '679 and 699 share height')
ck(price['699'] - price['679'] == 2.00, '699 is $2.00 over 679')
has('the same 11.63 in. height in aluminum with 30 rows published',
    '679/699 fork sentence')

# --- the 778 is the Hayden outlier ------------------------------------
h = by_mpn['778']
hk = [r for r in rows if r['brand'] == 'Hayden Automotive']
ck(h['in_att'] == 'Male threads', '778 has a threaded inlet')
threaded = [r['mpn'] for r in hk if r['in_att'] == 'Male threads']
ck(threaded == ['687', '778'], 'two Haydens have a threaded inlet: %s' % threaded)
has('It is one of only two Haydens with a threaded inlet',
    '778 inlet claim is the pair, not an exclusive')
core = [r['mpn'] for r in hk if r['core_w']]
ck(core == ['687', '778'], 'two Haydens publish a core width: %s' % core)
ck(h['ov_t'] == '1.75 in.', '778 is 1.75 in. thick')
others_t = {r['mpn']: r['ov_t'] for r in hk if r['mpn'] != '778'}
ck(set(others_t.values()) == {'0.75 in.'},
   'the other six Haydens are all 0.75 in.: %s' % others_t)
ck(sum(1 for r in hk if r['ov_t'] == '1.75 in.') == 1,
   '778 is the only Hayden at 1.75 in.')
sizes = sorted(((float(r['ov_w'].split()[0]), r['mpn']) for r in hk),
               reverse=True)
ck(sizes[0][1] == '778', 'the 778 is the widest Hayden: %s' % (sizes[0],))
has('It is one of only two Haydens with a threaded inlet', '778 inlet')
has('the only one that is 1.75 in. thick', '778 thickness')
ck('%.2f in.' % float(by_mpn['687']['core_w'].split()[0]) == '5.50 in.',
   '687 core width 5.50')
has("12.94 in. against the 687's 5.50 in.", 'the 687/778 core-width contrast')

# --- the notes-only tow ratings ---------------------------------------
rated = [r for r in rows if re.search(r'\bGVW\b|\blbs\.', r['notes'])]
ck(len(rated) == 5, 'exactly five listings carry a tow or GVW number, got %d'
   % len(rated))
ck({r['mpn'] for r in rated} == {'677', '678', '687', '679', '13633'},
   'the five are 677/678/687/679/13633: %s' % {r['mpn'] for r in rated})
ck(sum(1 for r in rated if 'GVW' in r['notes']) == 2,
   'two of the five carry a GVW, the rest a tow rating')
ck(by_mpn['687']['notes'].startswith('Intended for full-size vehicles towing '
                                    'up to 2,500 lbs.'),
   '687 note text')
ck(by_mpn['13633']['notes'] == 'Rated up to 34,000 GVW.', '13633 note text')
for r in rated:
    has('$%s' % r['price'], 'rated listing price cited: $%s' % r['price'])
has('Rated up to 34,000 GVW.', '13633 GVW quoted')
has('with a GVW of 14,000 lbs.', '687 GVW quoted')
has('Intended for full-size vehicles towing up to 2,500 lbs.',
    '687 tow rating quoted')
has('Five listings do that, four of them Hayden parts and one Derale',
    'notes-only count')
ck(sum(1 for r in rated if r['brand'] == 'Hayden Automotive') == 4,
   'four of the five rated parts are Hayden')
has('three different things measured', 'the mixed-quantity warning')

# --- no capacity field exists -----------------------------------------
ck(not any('capac' in c.lower() or 'btu' in c.lower() or 'gvw' in c.lower()
           or 'tow' in c.lower() for c in COLS), 'no capacity field in schema')
has('There is no capacity field, no BTU field, no GVW field and no tow-rating '
    'field', 'absent capacity fields named')
has('No torque figure is quoted anywhere in this article',
    'torque disclaimer present')
has('none of these twenty-five listings carries a CARB or Executive Order '
    'field', 'emissions claim is about field absence')

# --- name vs field contradictions -------------------------------------
ck('Fin and Plate' in by_mpn['13633']['title'], '13633 title says fin and plate')
ck(by_mpn['13633']['construct'] == 'Tube and fin',
   '13633 construction field says tube and fin')
has('Derale 9500 Series **13-Row Fin and Plate**', '13633 contradiction named')
ck('Engine Oil' in by_mpn['13320']['title'], '13320 title says engine oil')
ck(by_mpn['13320']['type'] == 'Transmission', '13320 typed transmission')
has('Derale **Engine Oil** Coolers 13320', '13320 contradiction named')
has('this article will not guess', 'no guessing on the type field')

# --- the impossible dimension pairs -----------------------------------
both_w = [r for r in rows if r['ov_w'] and r['core_w']]
ck(len(both_w) == 7, 'seven publish both widths, got %d' % len(both_w))
impossible = []
bad_dim = []
for r in both_w:
    try:
        ow = float(r['ov_w'].split()[0])
        cw = float(r['core_w'].split()[0])
    except (ValueError, IndexError):
        bad_dim.append(r['mpn'])
        continue
    if ow < cw:
        impossible.append((r['mpn'], ow, cw))
ck(len(impossible) == 2, 'exactly two impossible width pairs, got %d' % len(impossible))
ck({m for m, _, _ in impossible} == {'MMTC-F2D-99SL', 'MMTC-RAM-10'},
   'the impossible pair is F2D-99SL and RAM-10: %s' % impossible)
ck(not bad_dim, 'no width field is unparseable: %s' % bad_dim)
for m, ow, cw in impossible:
    has('%.2f in.' % ow, '%s overall width quoted' % m)
    has('%.2f in.' % cw, '%s core width quoted' % m)
identical = [(r['mpn'], r['ov_w']) for r in both_w
             if r['ov_w'] == r['core_w'] and r['ov_w']]
ck(len(identical) == 2, 'two pairs publish identical widths, got %d'
   % len(identical))
ck({m for m, _ in identical} == {'13633', 'MMTC-F2D-17SL'},
   'identical widths are 13633 and F2D-17SL: %s' % identical)
useful = len(both_w) - len(impossible) - len(identical)
ck(useful == 3, 'three listings do distinct work with both widths, got %d' % useful)
has('three of the twenty-five listings where the two width fields do different work',
    'the useful-three count')
# the F2D-99SL overall width matches its own thickness, the suspected swap
f2d = by_mpn['MMTC-F2D-99SL']
ck(f2d['ov_w'] == '1.34 in.' and f2d['ov_t'] == '1.25 in.',
   'F2D-99SL overall width is near its thickness')
ck(not by_mpn['MMTC-RAM-10']['ov_t'], 'RAM-10 thickness is empty')

# --- the literal "Stock" size fields ----------------------------------
stock = [r for r in rows if r['in_size'] == 'Stock']
ck(len(stock) == 5, 'five put Stock in the inlet size, got %d' % len(stock))
ck(all(r['out_size'] == 'Stock' for r in stock), 'all five also in the outlet')
ck({r['mpn'] for r in stock} ==
   {'MMTC-RAM-03TQ', '124064100', '124067000', 'MMTC-K2-14', 'MMTC-F2D-17SL'},
   'the five Stock listings are the ones named')
for r in stock:
    has('$%s' % r['price'], 'Stock listing price cited: $%s' % r['price'])
# the five disagree with each other
ck(by_mpn['MMTC-K2-14']['in_att'] == 'Stock', 'K2-14 attachment is Stock too')
ck(by_mpn['124064100']['in_att'] == 'Quick-connect', 'PPE 124064100 is quick-connect')
ck(by_mpn['124067000']['in_att'] == 'Quick-connect', 'PPE 124067000 is quick-connect')
ck(by_mpn['MMTC-RAM-03TQ']['in_att'] == '', 'RAM-03TQ attachment is blank')
has('the MMTC-RAM-03TQ leaves the attachment field entirely blank',
    'the five are not consistent')
has('`Stock` in an inlet-size field is not a size', 'Stock is not a size')

# --- attachment vocabulary --------------------------------------------
att = Counter(r['in_att'] for r in rows)
real = {k: v for k, v in att.items() if k and k != 'Stock'}
ck(len(real) == 6, 'six real attachment types, got %d: %s' % (len(real), real))
ck(real.get('Hose barb') == 10, 'ten hose barb, got %s' % real.get('Hose barb'))
ck(real.get('Female threads') == 4, 'four female threads')
ck(real.get('Male threads') == 3, 'three male threads')
ck(real.get('Quick-connect') == 3, 'three quick-connect')
ck(real.get('Inverted flare') == 1, 'one inverted flare')
ck(real.get('Female O-ring') == 1, 'one female O-ring')
ck(att.get('Stock') == 2, 'Stock in the attachment field twice')
ck(att.get('') == 1, 'one blank attachment field')
has('hose barb on ten, female threads on four, male threads on three, '
    'quick-connect on three, inverted flare on one, female O-ring on one',
    'attachment counts in EN')

# --- size vocabulary ---------------------------------------------------
sizes = {r['in_size'] for r in rows if r['in_size'] and r['in_size'] != 'Stock'}
ck(len(sizes) == 9, 'nine distinct real size specs, got %d: %s'
   % (len(sizes), sorted(sizes)))
for v in sorted(sizes):
    has(v, 'size spec %r named' % v)

# --- the 5/8 thread written two ways ----------------------------------
d = by_mpn['13633']
ck(d['in_size'] == '5/8 in.-18' and d['out_size'] == '5/8-18 in.',
   'the 13633 spells 5/8 two ways')
has('`5/8 in.-18`', 'inlet spelling quoted')
has('`5/8-18 in.`', 'outlet spelling quoted')

# --- row-count absence ------------------------------------------------
no_rows = [r for r in rows if not r['rows']]
ck(len(no_rows) == 11, 'eleven publish no row count, got %d' % len(no_rows))
has('Eleven of the twenty-five publish no row count at all',
    'row-count absence count')

# --- things the article must NOT claim --------------------------------
no('durometer', 'no engine-mount vocabulary leaked in')
no('load rating', 'no engine-mount vocabulary leaked in')
no('Bushing', 'no engine-mount vocabulary leaked in')
no('CARB EO number', 'does not invent a CARB EO')
no('bolt-on power', 'no unverified performance claim')
no('will lower', 'no unverified temperature claim')

print('assertions checked: %d' % n[0])
print('listings in dump: %d' % len(rows))
print('prices: %d distinct, $%.2f to $%.2f' % (len(set(price.values())),
                                              allp[0], allp[-1]))
if fails:
    print('FAILURES: %d' % len(fails))
    for f in fails:
        print('  FAIL', f)
    raise SystemExit(1)
print('0 failures')
