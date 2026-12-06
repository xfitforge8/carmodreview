"""Verify article 91 against the live capture, independently of any analysis code.

Same discipline as verify90: re-implement the parse, assert known raw values the
article quotes verbatim, and only then believe the derived statistics.
"""
import re, sys, collections

ART = 'content/articles/91-gti-0-60-every-year-1981-2025.md'
art = open(ART, encoding='utf-8').read()

fails = []
n_checks = [0]
def ck(name, cond):
    n_checks[0] += 1
    if not cond:
        fails.append(name)

# ------------------------------------------------------- independent re-parse
def parse_tsv(path):
    """The live capture is one 'name<TAB>time' row per line. Re-implemented here
    from scratch -- nothing is imported from the analysis script."""
    out = []
    for l in open(path, encoding='utf-8').read().strip().split('\n'):
        if '\t' not in l:
            continue
        name, t = l.rsplit('\t', 1)
        name = name.strip()
        if not re.match(r'^\d{4} ', name):
            continue
        out.append({'yr': int(name[:4]), 'name': name, 't': float(t)})
    return out

def parse_dump(path):
    """The older dump is two lines per row: the name, then '0-60 mph <t>'."""
    lines = [l.strip() for l in open(path, encoding='utf-8').read().split('\n')]
    out = []
    for i, l in enumerate(lines):
        m = re.match(r'^(\d{4}) (.+)$', l)
        if not m:
            continue
        if i + 1 < len(lines) and lines[i + 1].startswith('0-60 mph '):
            try:
                t = float(lines[i + 1][len('0-60 mph '):])
            except ValueError:
                continue
            out.append({'yr': int(m.group(1)), 'name': f'{m.group(1)} {m.group(2)}',
                        't': t})
    return out

RAW = parse_tsv('content/data/vw-0-60-index-2026-12-06.tsv')
DUMP = parse_dump('content/data/vw-0-60-index-2026-12-06.dump.txt')

# The two sources must agree row for row, or neither is trustworthy.
# Compared as a multiset of (name, time): the index really does list two
# '2006 Volkswagen Jetta TDI' rows, so a dict comparison would hide a mismatch.
ck('live and dump have the same row count', len(RAW) == len(DUMP) == 532)
ck('no row or value disagrees between sources',
   sorted((r['name'], r['t']) for r in RAW) == sorted((r['name'], r['t']) for r in DUMP))

# ------------------------------------------------------ raw spot-checks first
# If any of these fail, every derived number below is untrustworthy.
SPOT = [
    ('1981 Volkswagen GTI 3-Door', 8.7),
    ('1990 Volkswagen GTI Wolfsburg', 10.2),
    ('1996 Volkswagen GTI', 9.0),
    ('1996 Volkswagen GTI VR6', 6.9),
    ('2012 Volkswagen GTI Edition 35', 5.4),
    ('2022 Volkswagen GTI', 5.2),
    ('2022 Volkswagen Golf R', 4.0),
    ('2025 Volkswagen GTI Autobahn', 5.6),
    ('2025 Volkswagen Golf R', 4.1),
    ('1985 Callaway Volkswagen GTI Stage II Turbo (3-Door)', 7.2),
]
for want_name, want_t in SPOT:
    hit = [r for r in RAW if r['name'].strip() == want_name]
    ck(f'raw spot-check present: {want_name}', len(hit) == 1)
    if hit:
        ck(f'raw spot-check value: {want_name} == {want_t}',
           abs(hit[0]['t'] - want_t) < 1e-9)



# --------------------------------------------------------------- the filter
TUNER = ('callaway', 'neuspeed', 'oettinger')
def is_tuner(n):
    return any(t in n.lower() for t in TUNER)

gti = [r for r in RAW
       if re.search(r'\bgti\b', r['name'].lower())
       and 'polo' not in r['name'].lower()
       and not re.search(r'\bup\s+gti', r['name'].lower())]
stock = [r for r in gti if not is_tuner(r['name'])]

ck('57 core GTI rows before tuner filter', len(gti) == 57)
ck('54 stock GTI rows', len(stock) == 54)
ck('3 tuner rows excluded', len(gti) - len(stock) == 3)

byyr = collections.defaultdict(list)
for r in stock:
    byyr[r['yr']].append(r)
ck('30 model years with stock data', len(byyr) == 30)

best = {y: min(v, key=lambda r: r['t']) for y, v in byyr.items()}

# The article's own table: every row quoted, checked against the source
TABLE = [
    (1981, 'GTI 3-Door', 8.7), (1983, 'Rabbit GTI 3-Door', 9.7),
    (1985, 'GTI', 8.9), (1987, 'GTI 16V', 8.5), (1988, 'GTI 16V', 8.4),
    (1990, 'GTI Wolfsburg', 10.2), (1991, 'GTI', 8.3),
    (1995, 'GTI VR6', 6.9), (1996, 'GTI VR6', 6.9), (1997, 'GTI VR6', 6.9),
    (2000, 'GTI GLS 1.8T', 7.2), (2002, 'GTI 1.8T 25th Anniversary', 6.5),
    (2004, 'GTI 1.8T (Manual)', 6.4), (2005, 'GTI', 6.4),
    (2006, 'GTI 3-Door', 6.1), (2007, 'GTI 3-Door', 6.1),
    (2009, 'GTI', 6.0), (2010, 'GTI 3-Door', 6.0), (2011, 'GTI', 6.4),
    (2012, 'GTI Edition 35', 5.4), (2015, 'GTI Autobahn Performance Pack', 5.6),
    (2016, 'GTI Clubsport S', 5.6), (2017, 'GTI Sport', 5.9),
    (2018, 'GTI SE', 5.7), (2019, 'GTI Rabbit Edition', 5.8),
    (2020, 'GTI TCR', 5.4), (2021, 'GTI Clubsport', 5.4),
    (2022, 'GTI', 5.2), (2023, 'GTI 40th Anniversary', 5.6),
    (2025, 'GTI Autobahn', 5.6),
]
ck('article table has 30 rows', len(TABLE) == 30)
for yr, short, want in TABLE:
    ck(f'table year {yr} present', yr in best)
    if yr in best:
        ck(f'table {yr} is {short}', best[yr]['name'] == f'{yr} Volkswagen {short}')
        ck(f'table {yr} time == {want}', abs(best[yr]['t'] - want) < 1e-9)
    ck(f'article quotes {yr} row', f'| {yr} |' in art)

# -------------------------------------------------- the headline claims
orig = best[1981]['t']
ck('1981 original is 8.7', orig == 8.7)
ck('quickest ever is 5.2', min(r['t'] for r in stock) == 5.2)
ck('quickest ever is the 2022 GTI', best[2022]['t'] == 5.2)
ck('total gain is 3.5', round(orig - 5.2, 2) == 3.5)
ck('article says 3.5 seconds', '3.5 second' in art)
ck('article says 8.7', '8.7' in art)
ck('article says 5.2', '5.2' in art)

# three model years slower than the 1981 original (quickest row per year)
slower = sorted(y for y in best if best[y]['t'] > orig)
ck('exactly 3 years slower than 1981', slower == [1983, 1985, 1990])
ck('article says three model years', 'three model years' in art.lower())
ck('article does not say four model years', 'four model years' not in art.lower())
ck('1983 is 9.7', best[1983]['t'] == 9.7)
ck('1985 is 8.9', best[1985]['t'] == 8.9)
ck('1990 is 10.2', best[1990]['t'] == 10.2)
ck('1990 delta is +1.5', round(best[1990]['t'] - orig, 2) == 1.5)
ck('1983 delta is +1.0', round(best[1983]['t'] - orig, 2) == 1.0)
ck('article says +1.5 for 1990', '**+1.5**' in art)
ck('article says +1.0 for 1983', '**+1.0**' in art)

# The plain base GTI: slower than 1981 in 1985, 1996 and 2000
def is_plain(name):
    """A plain GTI has no drivetrain or special-edition qualifier."""
    rest = name[5:].replace('Volkswagen ', '').replace('GTI', '').strip()
    return rest in ('', '3-Door', '(Manual)')

plain = {}
for r in stock:
    if is_plain(r['name']):
        plain.setdefault(r['yr'], []).append(r)
pbest = {y: min(v, key=lambda r: r['t']) for y, v in plain.items()}
pback = sorted(y for y in pbest if pbest[y]['t'] > orig)
ck('plain base GTI went backwards in 1985, 1996, 2000', pback == [1985, 1996, 2000])
ck('1996 plain GTI is 9.0', pbest[1996]['t'] == 9.0)
ck('2000 plain GTI is 9.8', pbest[2000]['t'] == 9.8)
ck('2000 plain GTI delta is +1.1', round(pbest[2000]['t'] - orig, 2) == 1.1)
ck('1996 plain GTI delta is +0.3', round(pbest[1996]['t'] - orig, 2) == 0.3)
ck('article states 2000 base 9.8', '| 2000 | **9.8** | **+1.1** |' in art)
ck('article states 1996 base 9.0', '| 1996 | 9.0 | **+0.3** |' in art)
ck('article says nineteen years after launch', 'nineteen years after launch' in art)

# slowest ever
slowest = max(stock, key=lambda r: r['t'])
ck('slowest stock GTI is the 1990 Wolfsburg', slowest['name'] == '1990 Volkswagen GTI Wolfsburg')
ck('article names it slowest', 'slowest GTI' in art)

# the 2000 model-year spread (7.2 to 9.8)
rows2000 = [r for r in stock if r['yr'] == 2000]
ck('2000 has 4 stock rows', len(rows2000) == 4)
ck('2000 fastest is 7.2', min(r['t'] for r in rows2000) == 7.2)
ck('2000 slowest is 9.8', max(r['t'] for r in rows2000) == 9.8)
ck('2000 spread is 2.6', round(max(r['t'] for r in rows2000) - min(r['t'] for r in rows2000), 2) == 2.6)
ck('article says 2.6-second spread', '2.6-second\nspread' in art or '2.6-second spread' in art.replace('\n', ' '))

# thresholds
for thr, yr, val in ((8.0, 1995, 6.9), (7.0, 1995, 6.9), (6.0, 2012, 5.4), (5.5, 2012, 5.4)):
    first = min(y for y in best if best[y]['t'] < thr)
    ck(f'first under {thr} is {yr}', first == yr)
    ck(f'{yr} value is {val}', best[yr]['t'] == val)
ck('article says under 8.0 at 1995', '| Under 8.0 | 1995 (6.9) | 14 |' in art)
ck('article says under 6.0 at 2012', '| Under 6.0 | 2012 (5.4) | 31 |' in art)
ck('1981 to 1995 is 1.8s in 14yr',
   round(orig - 6.9, 2) == 1.8 and 1995 - 1981 == 14)
ck('article says 1.8 seconds in 14 years', '1.8 seconds in 14 years' in art)
ck('article says 31 years', '31 years' in art)

# record progression: 11 records, 2012 held 10 years
recs, rec = [], None
for y in sorted(best):
    if rec is None or best[y]['t'] < rec:
        recs.append((y, best[y]['t']))
        rec = best[y]['t']
ck('11 record-setting model years', len(recs) == 11)
ck('record list matches',
   recs == [(1981, 8.7), (1987, 8.5), (1988, 8.4), (1991, 8.3), (1995, 6.9),
            (2002, 6.5), (2004, 6.4), (2006, 6.1), (2009, 6.0), (2012, 5.4),
            (2022, 5.2)])
ck('2012 record stood 10 years', 2022 - 2012 == 10)
ck('article says stood for 10 years', 'stood for a decade' in art.lower() or '**10 years**' in art)
ck('article says eleven model years', 'Eleven model years' in art)

# nothing beat 5.4 between 2012 and 2021
between = [y for y in best if 2012 < y < 2022 and best[y]['t'] < 5.4]
ck('nothing beat 5.4 between 2012 and 2021', between == [])

# Golf R comparisons
ck('2022 Golf R is 4.0', [r for r in RAW if r['name'] == '2022 Volkswagen Golf R'][0]['t'] == 4.0)
ck('2025 Golf R is 4.1', [r for r in RAW if r['name'] == '2025 Volkswagen Golf R'][0]['t'] == 4.1)
ck('2022 GTI-R gap is 1.2', round(5.2 - 4.0, 2) == 1.2)
ck('2025 GTI-R gap is 1.5', round(5.6 - 4.1, 2) == 1.5)
ck('article states 1.2 gap', '| 2022 | 5.2 | 4.0 | **1.2** |' in art)
ck('article states 1.5 gap', '| 2025 | 5.6 | 4.1 | **1.5** |' in art)

# excluded rows really are present in the source and really are excluded
for nm, t in (('1985 Callaway Volkswagen GTI Stage II Turbo (3-Door)', 7.2),
              ('2000 Neuspeed Volkswagen GTI', 7.8),
              ('2004 Oettinger Performance VW GTI', 6.1)):
    hit = [r for r in RAW if r['name'] == nm]
    ck(f'tuner row in source: {nm}', len(hit) == 1 and hit[0]['t'] == t)
    ck(f'tuner row excluded from stock: {nm}', nm not in [r['name'] for r in stock])
ck('article names Callaway 7.2', 'Callaway GTI Stage II Turbo at 7.2' in art)
ck('article names Neuspeed 7.8', 'Neuspeed GTI at 7.8' in art)
ck('article names Oettinger 6.1', 'Oettinger GTI at 6.1' in art)

# Polo / Up GTI really are in the source and really are excluded
for nm in ('2011 Volkswagen Polo GTI', '2015 Volkswagen Polo GTI',
           '2019 Volkswagen Polo GTI', '2022 Volkswagen Polo GTI',
           '2019 Volkswagen Up GTI'):
    ck(f'polo/up row in source: {nm}', any(r['name'] == nm for r in RAW))
    ck(f'polo/up excluded: {nm}', nm not in [r['name'] for r in stock])
p22 = [r for r in RAW if r['name'] == '2022 Volkswagen Polo GTI'][0]['t']
ck('2022 Polo GTI is 6.0', p22 == 6.0)
ck('article says Polo GTI 6.0', 'Polo GTI at 6.0' in art)
ck('Polo would not have beaten the 2022 GTI anyway', p22 > 5.2)

# the 15 empty model years the article lists
missing = [y for y in range(1981, 2026) if y not in byyr]
ck('15 model years with no row', len(missing) == 15)
ck('missing years match the article',
   missing == [1982, 1984, 1986, 1989, 1992, 1993, 1994, 1998, 1999, 2001,
               2003, 2008, 2013, 2014, 2024])
ck('article lists 1982 1984 1986 1989', '1982, 1984, 1986, 1989' in art)
ck('article lists the 1992-1994 gap', '1992 through 1994' in art)
ck('article lists the trailing gap', '2013, 2014 and 2024' in art)

# ------------------------------------------------------- editorial guards
low = art.lower()
ck('no invented horsepower', 'horsepower' not in low and 'hp ' not in low and '300-' not in low)
ck('no CARB claim', 'carb ' not in low and 'carb,' not in low and 'carb-' not in low)
ck('no commission line', 'commission' not in low and 'may earn' not in low)
ck('no affiliate language', 'affiliate' not in low)
ck('no price claim', '$' not in art and 'price' not in low)
ck('does not claim we tested', 'we tested' not in low)
ck('explicitly says we did not test', 'we did not run any of these cars' in low)
ck('states the date read', '27 november 2026' in low)
ck('names the index', 'zero to 60 times' in low)
ck('does not frame it as Silverado-only', 'silverado' not in low)
ck('does not promote a /posts/ URL', '/posts/' not in art)

# Sections and length
ck('has the EN section', '## EN' in art)
ck('has exactly one EN section', art.count('## EN') == 1)
# English only as of 2 December 2026: the KR/ES translations were removed from
# the sources, so a leftover section is now a failure rather than a requirement.
for gone in ('## KR', '## ES'):
    ck(f'retired section {gone} is gone', gone not in art)
en = art.split('## EN')[1]
if '## Sources' in en:
    en = en.split('## Sources')[0]
wen = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.]*", en))
ck(f'EN in range ({wen})', 1100 <= wen <= 1900)

# front matter sanity
ck('status is published', re.search(r'^status: published$', art, re.M) is not None)
ck('has a slug', re.search(r'^slug: gti-0-60-every-year-1981-2025$', art, re.M) is not None)
ck('has seo_title', re.search(r'^seo_title:', art, re.M) is not None)
ck('category is Tuning', re.search(r'^category: Tuning$', art, re.M) is not None)

print(f'EN words: {wen}')
print(f'{len(SPOT)} raw spot-checks, {n_checks[0]} assertions, {len(fails)} failure(s)')
for f in fails:
    print('  FAIL:', f)
sys.exit(1 if fails else 0)
