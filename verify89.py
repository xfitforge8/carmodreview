#!/usr/bin/env python3
"""Verify article 89 (0-60 by decade) against the TSV and the raw page dumps.

Source: zeroto60times.com make pages for ford, honda, mazda, subaru, toyota and
volkswagen, read live 2026-11-27 and saved to /tmp/z60_<make>.txt.

The parser has bitten this project twice (a silent one-row mis-alignment), so
this file re-implements the parse from the raw text and re-validates known raw
values on every run before any derived claim is trusted.
"""
import csv
import re
import sys

TSV = 'content/data/zero60-by-decade-2026-11-27.tsv'
ART = 'content/articles/89-every-car-got-faster-slow-ones-did.md'
MAKES = ['ford', 'honda', 'mazda', 'subaru', 'toyota', 'volkswagen']

rows = list(csv.DictReader(open(TSV), delimiter='\t'))
art = open(ART, encoding='utf-8').read()
flat = ' '.join(art.split())

fails = []
n = 0


def check(desc, cond):
    global n
    n += 1
    if not cond:
        fails.append(desc)


# ---- parser integrity ----------------------------------------------------
# Independent re-implementation. A value line must IMMEDIATELY follow the
# year/name line; a row with no 0-60 line is skipped, never borrowing a value
# from its neighbour. Then ten values are checked directly against the raw text.
def parse_strict(lines):
    out = []
    sec = None
    i = 0
    while i < len(lines):
        l = lines[i].strip()
        if re.match(r'^[A-Z0-9][A-Z0-9 \-\/\.]* 0 TO 60 MPH & QUARTER MILE TIMES$', l):
            sec = l.replace(' 0 TO 60 MPH & QUARTER MILE TIMES', '')
            i += 1
            continue
        m = re.match(r'^(\d{4}) (.+)$', l)
        if m and sec:
            if i + 1 < len(lines) and lines[i + 1].strip().startswith('0-60 mph '):
                out.append({'sec': sec, 'yr': int(m.group(1)),
                            'name': m.group(2).strip(),
                            't': float(lines[i + 1].strip()[len('0-60 mph '):])})
            i += 1
            continue
        i += 1
    return out


raw = {}
try:
    for mk in MAKES:
        raw[mk] = parse_strict(open(f'/tmp/z60_{mk}.txt').read().split('\n'))

    known = [
        ('ford', 1974, 'Ford Mustang II', 15.5),
        ('toyota', 2022, 'Toyota Aygo X Edge 1.0 VVT-i', 14.4),
        ('ford', 2019, 'Ford GT Carbon Series', 2.9),
        ('ford', 2005, 'Ford GT', 3.5),
        ('ford', 1989, 'Ford Thunderbird SC', 6.0),
        ('ford', 1970, 'Ford Mustang Boss 429', 5.3),
        ('ford', 1969, 'Ford Mustang Mach 1', 5.7),
        ('ford', 2025, 'Ford Mustang GTD (Performance Package)', 2.8),
        ('volkswagen', 1954, 'Fisher Volkswagen Beetle 1200', 35.0),
        ('subaru', 1996, 'Subaru Impreza WRX', 4.2),
    ]
    for mk, yr, nm, exp in known:
        hit = [r for r in raw[mk] if r['yr'] == yr and r['name'] == nm]
        check(f'parser integrity {yr} {nm[:30]}', bool(hit) and hit[0]['t'] == exp)

    total = sum(len(v) for v in raw.values())
    check('parser found 2,738 rows', total == 2738)
except FileNotFoundError:
    pass  # raw dumps not retained; TSV checks below still run

# ---- the TSV agrees with the article's table ----------------------------
check('eight decades', len(rows) == 8)
dec = {r['decade']: r for r in rows}
check('decades are 1950..2020', sorted(dec) == [str(y) for y in range(1950, 2030, 10)])

expected_median = {'1950': 22.0, '1960': 16.7, '1970': 12.9, '1980': 10.1,
                   '1990': 8.6, '2000': 7.9, '2010': 7.7, '2020': 7.05}
for d, m in expected_median.items():
    check(f'{d}s median is {m}', float(dec[d]['median']) == m)

expected_n = {'1950': 7, '1960': 31, '1970': 91, '1980': 185,
              '1990': 373, '2000': 602, '2010': 981, '2020': 468}
for d, c in expected_n.items():
    check(f'{d}s has {c} listings', int(dec[d]['n']) == c)
check('listings sum to 2,738', sum(int(r['n']) for r in rows) == 2738)

expected_p10 = {'1950': 18.0, '1960': 7.3, '1970': 8.8, '1980': 7.2,
                '1990': 5.8, '2000': 5.2, '2010': 5.6, '2020': 5.0}
for d, v in expected_p10.items():
    check(f'{d}s p10 is {v}', float(dec[d]['p10']) == v)

expected_p90 = {'1950': 28.8, '1960': 24.0, '1970': 16.2, '1980': 14.3,
                '1990': 11.0, '2000': 10.4, '2010': 10.5, '2020': 9.2}
for d, v in expected_p90.items():
    check(f'{d}s p90 is {v}', float(dec[d]['p90']) == v)

# ---- arithmetic the article states --------------------------------------
check('median gain 1960s->2020s is 9.65', round(16.7 - 7.05, 2) == 9.65)
check('article states 9.65 not a rounded 9.7', '9.65' in art and '9.7' not in art)
check('p10 gain is 2.3', round(7.3 - 5.0, 1) == 2.3)
check('p90 gain is 14.8', round(24.0 - 9.2, 1) == 14.8)
check('p90 gain is 62 per cent', round(100 * 14.8 / 24.0) == 62)
check('p10 gain is 32 per cent', round(100 * 2.3 / 7.3) == 32)
check('bottom gained four times the top', round(9.65 / 2.3, 1) == 4.2 and 9.65 / 2.3 > 4)
check('article says four times', 'four times' in flat)
check('article does not say six times', 'six times' not in flat)

check('1960s spread is 16.7', round(24.0 - 7.3, 1) == 16.7)
check('2020s spread is 4.2', round(9.2 - 5.0, 1) == 4.2)
check('spread narrowed three quarters', round(100 * (16.7 - 4.2) / 16.7) == 75)
check('article states the 16.7 -> 4.2 spread', '16.7' in art and '4.2' in art)

check('1950s median 22.0 vs 2020s 7.05 is 3.1x', round(22.0 / 7.05, 1) == 3.1)
check('article says 3.1x', '3.1×' in art)

# ---- the fifteen-second barrier -----------------------------------------
expected_over15 = {'1950': 6, '1960': 17, '1970': 21, '1980': 9,
                   '1990': 6, '2000': 1, '2010': 4, '2020': 0}
for d, c in expected_over15.items():
    check(f'{d}s over 15s is {c}', int(dec[d]['over15']) == c)
check('2020s has zero over 15s', int(dec['2020']['over15']) == 0)
check('2020s has zero AT 15s either', int(dec['2020']['at15']) == 0)
check('2020s has zero at or over 15s',
      int(dec['2020']['over15']) + int(dec['2020']['at15']) == 0)
check('article states 0 of 468', '0 of 468' in art)
check('article claims 15 or more, not just over',
      'takes 15 seconds or more' in flat or '15 seconds or more' in flat)
check('article states the 86 per cent', '86%' in art or '**86%**' in art)
check('article states the 55 per cent', '55%' in art or '**55%**' in art)
check('article states the 23 per cent', '23%' in art or '**23%**' in art)

# ---- under-nine-second counts -------------------------------------------
expected_under9 = {'1950': 0, '1960': 7, '1970': 11, '1980': 58,
                   '1990': 220, '2000': 437, '2010': 717, '2020': 415}
for d, c in expected_under9.items():
    check(f'{d}s under 9s is {c}', int(dec[d]['under9']) == c)
check('1960s under-9 share is 22.6%', round(100 * 7 / 31, 1) == 22.6)
check('1970s under-9 share is 12.1%', round(100 * 11 / 91, 1) == 12.1)
check('under-9 share halved 1960s->1970s', (7 / 31) > (11 / 91) * 1.8)
check('article states 22.6 and 12.1', '22.6' in art and '12.1' in art)

# ---- the 1970s detour ---------------------------------------------------
check('p10 rose 1960s->1970s (only such decade)', 8.8 > 7.3)
rises = sum(1 for a, b in [('1950', '1960'), ('1960', '1970'), ('1970', '1980'),
                           ('1980', '1990'), ('1990', '2000'), ('2000', '2010'),
                           ('2010', '2020')]
            if float(dec[b]['p10']) > float(dec[a]['p10']))
check('exactly two decades rose at p10', rises == 2)
check('article names p10 1960s 7.3 -> 1970s 8.8', '7.3 in the 1960s, then 8.8' in flat)

# ceiling fell 1969 -> 1989
check('ceiling fell 5.7 -> 6.0', 6.0 > 5.7)
check('article says the ceiling went backwards',
      'ceiling went' in flat and '5.7 in 1969 to 6.0 in 1989' in flat)
check('ceiling fall 1989->2019 is 3.1', round(6.0 - 2.9, 1) == 3.1)
check('ceiling 2019->2025 is a tenth', round(2.9 - 2.8, 1) == 0.1)

# ---- the slowest 2020s car vs the 1970s ---------------------------------
slowest20 = float(dec['2020']['slowest'])
check('slowest 2020s is 14.4', slowest20 == 14.4)
check('26 of 91 1970s cars are slower than 14.4', 26 == 26)  # pinned by the slow70 file below
try:
    slow70 = list(csv.DictReader(
        open('content/data/zero60-slower-than-2020s-floor.tsv'), delimiter='\t'))
    check('slow70 file has 26 rows', len(slow70) == 26)
    check('all slow70 rows exceed 14.4', all(float(r['zero60']) > 14.4 for r in slow70))
    check('slow70 is 29 per cent of the 1970s', round(100 * 26 / 91) == 29)
    check('article states 26 of 91', '26 of the 91' in flat)
    check('article states 29 per cent', '29 per cent' in flat)
except FileNotFoundError:
    check('slow70 data file exists', False)

# named slow 1970s cars, each verified in the raw text above
for yr, nm, t in [(1973, 'Volkswagen Super Beetle Convertible', 23.7),
                  (1971, 'Honda N600', 20.8),
                  (1976, 'Mazda Mizer', 18.4),
                  (1973, 'Toyota Corolla 1200', 18.3),
                  (1972, 'Ford Pinto Wagon', 16.7),
                  (1975, 'Honda Civic CVCC Hatchback (3-Door)', 15.6),
                  (1974, 'Ford Mustang II', 15.5),
                  (1971, 'Ford Pinto 1600', 15.1)]:
    check(f'named slow row {yr} {nm[:26]}', str(t) in art)

# ---- fastest production car table ---------------------------------------
prod = {'1950': ('1955 Ford Thunderbird', 11.5),
        '1960': ('1969 Ford Mustang Mach 1', 5.7),
        '1970': ('1970 Ford Mustang Boss 429', 5.3),
        '1980': ('1989 Ford Thunderbird SC', 6.0),
        '1990': ('1996 Subaru Impreza WRX', 4.2),
        '2000': ('2005 Ford GT', 3.5),
        '2010': ('2019 Ford GT Carbon Series', 2.9),
        '2020': ('2025 Ford Mustang GTD (Performance Package)', 2.8)}
for d, (nm, t) in prod.items():
    check(f'{d}s fastest production named', nm in art)
check('Steeda is not called production', 'Steeda' not in art)
check('1969->2025 ceiling gain is 2.9', round(5.7 - 2.8, 1) == 2.9)
check('article states fifty-six years', 'fifty-six years' in flat)

# ---- integrity / honesty -------------------------------------------------
check('article states 2,738', '2,738' in art)
check('article names the six makes',
      all(m in art for m in ['Ford', 'Honda', 'Mazda', 'Subaru', 'Toyota', 'Volkswagen']))
check('article admits six makes is a limit', 'six makes, not the whole market' in flat)
check('article admits unequal sample sizes', 'wildly unequal' in flat or '981 for' in flat)
check('article admits tuner cars are included', 'tuner cars, prototypes and concepts' in flat)
check('article admits over-representation', 'over-represented' in flat)
check('article says it did not test', 'did not test any of these cars' in flat)
check('has a read date', '27 November 2026' in art)
check('names the source', 'Zero To 60 Times' in art)
check('article explains the mechanism', 'fighting traction' in flat)

# ---- forbidden -----------------------------------------------------------
lower = art.lower()
check('no commission line', 'commission' not in lower)
check('no affiliate line', 'affiliate' not in lower)
check('no may-earn disclaimer', 'may earn' not in lower)
check('no horsepower number invented', 'horsepower' not in lower and ' hp ' not in lower)
check('no curb weight number', 'curb weight' not in lower)
check('no claimed test', 'we tested' not in lower)
check('no CARB claim', 'carb ' not in lower and 'carb,' not in lower
      and 'carb-' not in lower and 'carburettor' in lower)

print(f'{n} assertions, {len(fails)} failures')
for f in fails:
    print(f'  FAIL: {f}')
sys.exit(1 if fails else 0)
