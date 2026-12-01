"""Verify article 90 against the raw dumps, independently of the analysis code.

The discipline that matters here: re-implement the parse, spot-check a handful of
known raw values the article quotes verbatim, and only then trust the derived
statistics. An off-by-one in a parser will happily produce a plausible table.
"""
import re, sys, statistics, collections

ART = 'content/articles/90-one-badge-ten-seconds-apart.md'
art = open(ART, encoding='utf-8').read()

fails = []
n_checks = [0]
def check(name, cond):
    n_checks[0] += 1
    if not cond:
        fails.append(name)

# ---------------------------------------------------------------- raw parsing
def parse(path):
    """Independent re-implementation: a row is a 4-digit year followed by a name,
    and the 0-60 must be the IMMEDIATELY next line."""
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

MAKES = ['ford', 'honda', 'mazda', 'subaru', 'toyota', 'volkswagen']
RAW = {}
for m in MAKES:
    RAW[m] = parse(f'/tmp/z60_{m}.txt')

# ------------------------------------------------- spot-check the raw source
# If any of these fail, every derived number below is untrustworthy and the
# script should stop rather than report a clean bill of health.
SPOT = [
    ('volkswagen', '2015 Volkswagen Golf R', 4.5),
    ('volkswagen', '2015 Volkswagen Golf SE 1.6 TDI Estate', 10.8),
    ('volkswagen', '2015 Volkswagen Golf R Estate', 4.9),
    ('volkswagen', '2015 Volkswagen Golf TDI SE (Manual)', 8.6),
    ('subaru',     '2008 Subaru Impreza 2.5 WRX STi Type-UK', 4.6),
    ('subaru',     '2008 Subaru Impreza 2.5i Premium Sedan', 9.5),
    ('toyota',     '2023 Toyota GR Corolla Morizo Edition Hatchback', 4.4),
    ('toyota',     '2023 Toyota Corolla Hybrid SE', 9.3),
    ('ford',       '2021 Ford F-150 Raptor SuperCrew', 5.2),
    ('ford',       '2021 Ford Bronco Wildtrak (4-Door)', 6.2),
]
for make, want_name, want_t in SPOT:
    hit = [r for r in RAW[make] if r['name'].strip() == want_name]
    check(f'raw spot-check {want_name} present', len(hit) == 1)
    if hit:
        check(f'raw spot-check {want_name} == {want_t}', abs(hit[0]['t'] - want_t) < 1e-9)

# --------------------------------------------------------------- grouping
TUNER = ('roush', 'saleen', 'steeda', 'shelby', 'cobb', 'prodrive', 'vortech',
         "flyin' miata", 'hasport', 'aem/', 'hks ', 'apr ', 'cartech', 'kemp',
         'racecraft', 'neuspeed', 'oettinger', 'callaway', 'hpa motorsports',
         'm2 performance', 'mountune', 'dinan', 'brabus', 'alpina', 'hamann',
         'techart', 'renntech', 'livernois', 'jotech', 'stillen', 'edelbrock',
         'unitronic', 'eip tuning', 'comptech', 'judson', 'shorrock', 'mugen',
         'drag competition', 'mag supercharged', 'marchetti', 'remus')
NONRUN = ('concept', 'prototype', 'show car', 'race car', 'ev mode',
          'to be released', 'hybrid mode', 'electric range', 'eco mode')

def excluded(n):
    nl = n.lower()
    return any(t in nl for t in TUNER) or any(x in nl for x in NONRUN)

# Badge precedence. Specific model beats the family badge it sits inside.
RULES = [
    ('polo', 'polo'), ('up gti', 'up'), ('corolla cross', 'corolla cross'),
    ('cx-5', 'cx-5'), ('cx-9', 'cx-9'), ('cr-v', 'cr-v'), ('hr-v', 'hr-v'),
    ('mx-5', 'mx-5'), ('miata', 'mx-5'),
    ('f-150', 'f-150'), ('f150', 'f-150'),
    ('mazda3', 'mazda3'), ('mazda6', 'mazda6'),
    # Bank-specific models before the family badge they sit inside. WRX/STi
    # gets its own group: a 2008 Impreza 2.5i and a 2008 WRX STi are different
    # cars, and the article says so explicitly.
    ('wrx', 'wrx'), ('sti', 'wrx'), ('impreza', 'impreza'),
    ('golf', 'golf'), ('gti', 'golf'), ('rabbit', 'rabbit'),
    ('jetta', 'jetta'), ('passat', 'passat'), ('beetle', 'beetle'),
    ('brz', 'brz'), ('frs', 'brz'),
    ('forester', 'forester'), ('outback', 'outback'), ('legacy', 'legacy'),
    ('mustang', 'mustang'), ('fiesta', 'fiesta'), ('focus', 'focus'),
    ('fusion', 'fusion'), ('escape', 'escape'), ('explorer', 'explorer'),
    ('taurus', 'taurus'), ('ranger', 'ranger'), ('bronco', 'bronco'),
    ('civic', 'civic'), ('accord', 'accord'), ('fit', 'fit'),
    ('pilot', 'pilot'), ('odyssey', 'odyssey'),
    ('corolla', 'corolla'), ('camry', 'camry'), ('celica', 'celica'),
    ('supra', 'supra'), ('prius', 'prius'), ('tacoma', 'tacoma'),
    ('tundra', 'tundra'), ('rav4', 'rav4'), ('highlander', 'highlander'),
    ('sienna', 'sienna'), ('sentra', 'sentra'), ('altima', 'altima'),
    ('maxima', 'maxima'), ('frontier', 'frontier'), ('pathfinder', 'pathfinder'),
]

def badge(n):
    nl = n.lower()
    # Longest-needle-first inside each precedence tier is handled by putting the
    # more specific compound names earlier in RULES above.
    for needle, model in RULES:
        if needle in nl:
            return model
    return None

rows = []
for m in MAKES:
    for r in RAW[m]:
        r = dict(r); r['make'] = m; rows.append(r)

comparable = [r for r in rows if not excluded(r['name'])]
check('total rows is 2738', len(rows) == 2738)

grp = collections.defaultdict(list)
for r in comparable:
    b = badge(r['name'])
    if b:
        grp[(b, r['yr'])].append(r)
groups3 = {k: v for k, v in grp.items() if len(v) >= 3}

# ------------------------------------------------------- the article's claims
check('190 model-year groups', len(groups3) == 190)
check('article says 190 groups', '190 groups' in art or '190개' in art or '190' in art)
check('2,663 comparable rows', len(comparable) == 2663)
check('article says 2,663', '2,663' in art)

spreads = []
for (b, yr), v in groups3.items():
    ts = [x['t'] for x in v]
    spreads.append({'badge': b, 'yr': yr, 'n': len(v),
                    'lo': min(ts), 'hi': max(ts), 'spread': max(ts) - min(ts)})

vals = [d['spread'] for d in spreads]
check('median spread is 2.00', abs(statistics.median(vals) - 2.00) < 0.005)
check('article says median 2.00', '2.00' in art)
check('mean spread is 2.25', abs(statistics.mean(vals) - 2.25) < 0.02)
check('article says mean 2.25', '2.25' in art)

for thr, want, word in ((1, 153, '81%'), (2, 98, '52%'), (3, 48, '25%'), (4, 28, '15%')):
    got = sum(1 for x in vals if x >= thr)
    check(f'>={thr}s count == {want}', got == want)
check('article states 153 of 190', '153 of 190' in art)
check('article states 98 of 190', '98 of 190' in art)
check('article states 48 of 190', '48 of 190' in art)
check('article states 28 of 190', '28 of 190' in art)

# 2015 Golf table — every row quoted in the article, checked against the source
G15 = {r['name'].split(' ', 1)[1]: r['t'] for r in RAW['volkswagen'] if r['yr'] == 2015}
GOLF15 = [
    ('Volkswagen Golf R', 4.5), ('Volkswagen Golf R Estate', 4.9),
    ('Volkswagen GTI Autobahn Performance Pack', 5.6), ('Volkswagen GTI', 5.6),
    ('Volkswagen GTI S Performance Pack (Manual)', 5.8),
    ('Volkswagen GTI S Performance Pack', 5.9), ('Volkswagen GTI S 3-Door', 5.9),
    ('Volkswagen GTI Autobahn', 6.1), ('Volkswagen Golf Plug-In Hybrid GTE', 6.5),
    ('Volkswagen Golf TSI 1.8T (Manual)', 6.7),
    ('Volkswagen Golf SportWagen TSI', 7.5), ('Volkswagen Golf TSI', 7.5),
    ('Volkswagen Golf TDI SEL', 7.8), ('Volkswagen Golf SportWagen TDI SEL', 8.4),
    ('Volkswagen Golf TDI SE (Manual)', 8.6), ('Volkswagen e-Golf SEL Premium', 9.1),
    ('Volkswagen Golf SE 1.6 TDI Estate', 10.8),
]
check('2015 Golf table has 17 rows', len(GOLF15) == 17)
for nm, want in GOLF15:
    check(f'2015 row present: {nm}', nm in G15)
    if nm in G15:
        check(f'2015 row value: {nm} == {want}', abs(G15[nm] - want) < 1e-9)
    check(f'article quotes {want} for {nm}', f'| {want} |' in art or f'{want}**' in art or f'**{want}**' in art)

d15 = [d for d in spreads if d['badge'] == 'golf' and d['yr'] == 2015][0]
check('2015 Golf spread is 6.3', round(d15['spread'], 2) == 6.3)
check('2015 Golf ratio is 2.40', round(d15['hi'] / d15['lo'], 2) == 2.40)
check('article says 2.4x', '2.4×' in art)

# Polo GTI must NOT be inside the Golf group
polo = [r for r in RAW['volkswagen'] if 'polo gti' in r['name'].lower()]
check('Polo GTI rows exist in source', len(polo) >= 3)
for r in polo:
    check(f'Polo GTI excluded from Golf: {r["name"]}',
          r['name'] not in [x['name'] for x in groups3.get(('golf', r['yr']), [])])

# F-150 2021 — the tight case
F21 = {r['name'].split(' ', 1)[1]: r['t'] for r in RAW['ford'] if r['yr'] == 2021 and 'f-150' in r['name'].lower()}
check('F-150 2021 fast end is 5.2', min(F21.values()) == 5.2)
check('F-150 2021 slow end is 6.2', max(F21.values()) == 6.2)
check('F-150 2021 spread is 1.0', round(max(F21.values()) - min(F21.values()), 2) == 1.0)
d21 = [d for d in spreads if d['badge'] == 'f-150' and d['yr'] == 2021][0]
check('F-150 2021 has 8 rows', d21['n'] == 8)
for nm in ('Ford F-150 Raptor SuperCrew', 'Ford F-150 Tremor SuperCrew 4X4',
           'Ford F-150 Lariat PowerBoost SuperCrew 4X4'):
    check(f'F-150 hero row present: {nm}', nm in F21)

# Widest group
widest = max(spreads, key=lambda d: d['spread'])
check('widest is the 1980 Rabbit', widest['badge'] == 'rabbit' and widest['yr'] == 1980)
check('1980 Rabbit spread is 10.8', round(widest['spread'], 2) == 10.8)
check('1980 Rabbit low is 12.1', widest['lo'] == 12.1)
check('1980 Rabbit high is 22.9', widest['hi'] == 22.9)
R80 = {r['name'].split(' ', 1)[1]: r['t'] for r in RAW['volkswagen'] if r['yr'] == 1980 and 'rabbit' in r['name'].lower()}
check('1980 Rabbit Diesel Deluxe is 22.9', R80.get('Volkswagen Rabbit Diesel Deluxe') == 22.9)
check('1980 Rabbit 3-Door is 12.1', R80.get('Volkswagen Rabbit 3-Door') == 12.1)

# Beetle 2003
B03 = {r['name'].split(' ', 1)[1]: r['t'] for r in RAW['volkswagen'] if r['yr'] == 2003 and 'beetle' in r['name'].lower()}
check('2003 Beetle RSi is 6.3', B03.get('Volkswagen Beetle RSi') == 6.3)
check('2003 Beetle GLS Convertible is 12.4', B03.get('Volkswagen Beetle GLS Convertible') == 12.4)

# Corolla 2023
d23 = [d for d in spreads if d['badge'] == 'corolla' and d['yr'] == 2023][0]
check('2023 Corolla spread is 4.9', round(d23['spread'], 2) == 4.9)
check('2023 Corolla low is 4.4', d23['lo'] == 4.4)
check('2023 Corolla high is 9.3', d23['hi'] == 9.3)

# Impreza 2008 — the WRX/STi caveat
I08 = {r['name'].split(' ', 1)[1]: r['t'] for r in RAW['subaru'] if r['yr'] == 2008 and 'impreza' in r['name'].lower()}
check('2008 Impreza STi Type-UK is 4.6', I08.get('Subaru Impreza 2.5 WRX STi Type-UK') == 4.6)
check('2008 Impreza 2.5i Premium Sedan is 9.5', I08.get('Subaru Impreza 2.5i Premium Sedan') == 9.5)

# Tacoma 2024 tightest-with-6 claim
T24 = [r['t'] for r in RAW['toyota'] if r['yr'] == 2024 and 'tacoma' in r['name'].lower()]
if len(T24) >= 6:
    check('Tacoma 2024 spread is 0.7', round(max(T24) - min(T24), 2) == 0.7)

# ------------------------------------------------------- editorial guards
low = art.lower()
check('no invented horsepower', 'horsepower' not in low and '300-' not in low)
check('no CARB claim', 'carb ' not in low and 'carb,' not in low and 'carb-' not in low)
check('no commission line', 'commission' not in low and 'may earn' not in low)
check('no affiliate language', 'affiliate' not in low)
check('does not claim we tested', 'we tested' not in low)
check('states the date read', '27 november 2026' in low)
check('names the six makes', all(m in low for m in ('ford', 'honda', 'mazda', 'subaru', 'toyota', 'volkswagen')))
check('has a limitation section', 'cannot tell you' in low)
check('does not frame it as Silverado-only', low.count('silverado') == 0)

# Section sanity
check('has the EN section', '## EN' in art)
check('has exactly one EN section', art.count('## EN') == 1)
# English only as of 2 December 2026: the KR/ES translations were removed from
# the sources, so a leftover section is now a failure rather than a requirement.
for gone in ('## KR', '## ES'):
    check(f'retired section {gone} is gone', gone not in art)
en = art.split('## EN')[1]
if '## Sources' in en:
    en = en.split('## Sources')[0]
wen = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-\.]*", en))
check(f'EN in range ({wen})', 1100 <= wen <= 1900)
check('EN under 1800', wen <= 1800)
print(f'EN words: {wen}')

print(f'{len(SPOT)} raw spot-checks, {n_checks[0]} assertions, {len(fails)} failure(s)')
for f in fails:
    print('  FAIL:', f)
sys.exit(1 if fails else 0)
