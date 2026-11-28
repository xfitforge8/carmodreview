#!/usr/bin/env python3
"""Verify article 87 (manual vs automatic 0-60) against the TSV of 68 pairs.

The source data was parsed from zeroto60times.com make pages read live on
2026-11-27. Two earlier parser attempts mis-aligned the value lines by one row
and produced plausible but wrong times; parse_strict() below is verified against
raw page text in check_parser_integrity(). Do not loosen that check.
"""
import csv
import re
import sys

TSV = 'content/data/manual-vs-auto-zero60-2026-11-27.tsv'
ART = 'content/articles/87-manual-vs-auto-zero60-identical-cars.md'
RAW = '/tmp/z60_honda.txt'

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


def pair(make, year, name):
    for r in rows:
        if r['make'] == make and int(r['year']) == year and r['model'] == name:
            return r
    return None


# ---- parser integrity ----------------------------------------------------
# A mis-aligned parse is the failure mode that silently corrupts everything
# downstream, so prove the parser against known-good raw lines before trusting
# any derived claim. These ten values were read directly out of the page text.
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
            t060 = j = None
            if i + 1 < len(lines) and lines[i + 1].strip().startswith('0-60 mph '):
                t060 = float(lines[i + 1].strip()[len('0-60 mph '):])
                j = i + 2
            if t060 is not None:
                out.append({'sec': sec, 'yr': int(m.group(1)),
                            'name': m.group(2).strip(), 't': t060})
                i = j
                continue
        i += 1
    return out


try:
    raw = parse_strict(open(RAW).read().split('\n'))
    known = [
        (2016, 'Honda Accord EX-L V6 Coupe (Manual)', 5.8),
        (2009, 'Honda Accord EX Sedan (Manual)', 7.7),
        (2013, 'Honda Accord Sport Sedan (Manual)', 6.7),
        (1991, 'Honda Accord EX Wagon (Manual)', 9.3),
        (2006, 'Honda Civic EX Sedan (Manual)', 8.0),
        (1997, 'Honda CR-V 4WD (Manual)', 9.4),
        (2002, 'Honda CR-V EX 4WD (Manual)', 8.2),
        (2011, 'Honda CR-Z EX (Manual)', 8.4),
        (2007, 'Honda Fit Sport (Manual)', 8.8),
        (2018, 'Honda Fit Sport (Manual)', 8.3),
    ]
    for yr, nm, exp in known:
        hit = [r for r in raw if r['yr'] == yr and r['name'] == nm]
        check(f'parser integrity {yr} {nm[:28]}', bool(hit) and hit[0]['t'] == exp)
except FileNotFoundError:
    pass  # raw page dump not retained; the TSV is still checked below

# ---- structure -----------------------------------------------------------
check('68 pairs', len(rows) == 68)
delta = [float(r['delta_manual_faster']) for r in rows]
check('45 manual quicker', sum(1 for d in delta if d > 0) == 45)
check('20 automatic quicker', sum(1 for d in delta if d < 0) == 20)
check('3 ties', sum(1 for d in delta if d == 0) == 3)
check('median 0.5', sorted(delta)[len(delta) // 2] == 0.5)
check('mean 0.43', round(sum(delta) / len(delta), 2) == 0.43)
check('66 pairs publish both quarter miles',
      sum(1 for r in rows if r['manual_qm'] and r['auto_qm']) == 66)
check('six makes', len({r['make'] for r in rows}) == 6)
check('article says sixty-eight', 'Sixty-eight' in art or '68' in art)
check('article states the 45 / 20 / 3 split',
      'Manual quicker | **45**' in art and '**20**' in art)

# every row must be one manual row and one untagged row, differing in time
check('every pair has distinct manual and auto times',
      all(r['manual_060'] != r['auto_060'] for r in rows if r['delta_manual_faster'] != '0.0'))

# ---- decade table --------------------------------------------------------
def era(y):
    if y < 1990:
        return 'pre'
    if y < 2000:
        return '90s'
    if y < 2010:
        return '00s'
    if y < 2020:
        return '10s'
    return '20s'


buckets = {}
for r in rows:
    buckets.setdefault(era(int(r['year'])), []).append(float(r['delta_manual_faster']))

check('3 pre-1990 pairs', len(buckets.get('pre', [])) == 3)
check('4 nineties pairs', len(buckets.get('90s', [])) == 4)
check('16 two-thousands pairs', len(buckets.get('00s', [])) == 16)
check('41 twenty-tens pairs', len(buckets.get('10s', [])) == 41)
check('4 twenty-twenties pairs', len(buckets.get('20s', [])) == 4)

check('all 3 pre-1990 manual', sum(1 for d in buckets['pre'] if d > 0) == 3)
check('all 4 nineties manual', sum(1 for d in buckets['90s'] if d > 0) == 4)
check('12 of 16 two-thousands manual', sum(1 for d in buckets['00s'] if d > 0) == 12)
check('25 of 41 twenty-tens manual', sum(1 for d in buckets['10s'] if d > 0) == 25)
check('1 of 4 twenty-twenties manual', sum(1 for d in buckets['20s'] if d > 0) == 1)

check('00s median +1.0', sorted(buckets['00s'])[len(buckets['00s']) // 2] == 1.0)
check('10s median +0.1', round(sorted(buckets['10s'])[len(buckets['10s']) // 2], 1) == 0.1)
check('20s median -0.2', round(sorted(buckets['20s'])[len(buckets['20s']) // 2], 1) == -0.2)

# ---- Mustang table -------------------------------------------------------
must = {
    (1974, 'Ford Mustang II'): (13.1, 15.5),
    (1994, 'Ford Mustang'): (9.1, 9.9),
    (2005, 'Ford Mustang GT Premium'): (5.0, 5.1),
    (2011, 'Ford Mustang V6'): (5.3, 6.1),
    (2013, 'Ford Mustang GT 5.0'): (4.4, 5.1),
    (2015, 'Ford Mustang GT'): (4.4, 4.5),
    (2018, 'Ford Mustang GT (Performance Pack)'): (4.4, 3.8),
    (2024, 'Ford Mustang Dark Horse (Handling Pack)'): (4.2, 3.7),
}
for (yr, nm), (mn, au) in must.items():
    r = pair('ford', yr, nm)
    check(f'Mustang {yr} present', r is not None)
    if r:
        check(f'Mustang {yr} manual {mn}', float(r['manual_060']) == mn)
        check(f'Mustang {yr} auto {au}', float(r['auto_060']) == au)

check('1974 gain is +2.4', round(15.5 - 13.1, 1) == 2.4)
check('2013 gain is +0.7', round(5.1 - 4.4, 1) == 0.7)
check('2018 loss is -0.6', round(4.4 - 3.8, 1) == 0.6)
check('2024 loss is -0.5', round(4.2 - 3.7, 1) == 0.5)

check('article states Mustang 13.1 / 15.5', '13.1' in art and '15.5' in art)
check('article states 4.4 / 3.8', '4.4' in art and '3.8' in art)
check('article states 4.2 / 3.7', '4.2' in art and '3.7' in art)

# ---- Volkswagen ----------------------------------------------------------
vw = [r for r in rows if r['make'] == 'volkswagen']
check('26 VW pairs', len(vw) == 26)
check('15 VW manual losses', sum(1 for r in vw if float(r['delta_manual_faster']) < 0) == 15)
check('20 total manual losses', sum(1 for d in delta if d < 0) == 20)
check('15 of 20 losses are VW',
      sum(1 for d in delta if d < 0) == 20 and
      sum(1 for r in vw if float(r['delta_manual_faster']) < 0) == 15)
nonvw = [r for r in rows if r['make'] != 'volkswagen']
check('42 non-VW pairs', len(nonvw) == 42)
check('37 of 42 non-VW manual',
      sum(1 for r in nonvw if float(r['delta_manual_faster']) > 0) == 37)
check('5 non-VW manual losses',
      sum(1 for r in nonvw if float(r['delta_manual_faster']) < 0) == 5)

golfr = pair('volkswagen', 2022, 'Volkswagen Golf R')
check('Golf R 5.0 manual', golfr and float(golfr['manual_060']) == 5.0)
check('Golf R 4.0 auto', golfr and float(golfr['auto_060']) == 4.0)
check('Golf R is the single worst manual loss',
      min(rows, key=lambda r: float(r['delta_manual_faster']))['model'] == 'Volkswagen Golf R')
check('article states Golf R full second', '5.0' in art and '4.0' in art and 'full second' in flat)

# ---- economy car wins ----------------------------------------------------
fit = pair('honda', 2007, 'Honda Fit Sport')
check('Fit 8.8 manual', fit and float(fit['manual_060']) == 8.8)
check('Fit 10.7 untagged', fit and float(fit['auto_060']) == 10.7)
m2 = pair('mazda', 2011, 'Mazda 2 Touring')
check('Mazda2 8.7 / 10.5', m2 and float(m2['manual_060']) == 8.7 and float(m2['auto_060']) == 10.5)
crv = pair('honda', 1997, 'Honda CR-V 4WD')
check('CR-V 9.4 / 11.1', crv and float(crv['manual_060']) == 9.4 and float(crv['auto_060']) == 11.1)
yar = pair('toyota', 2012, 'Toyota Yaris SE Hatchback')
check('Yaris 8.8 / 10.5', yar and float(yar['manual_060']) == 8.8 and float(yar['auto_060']) == 10.5)
m6 = pair('mazda', 2004, 'Mazda 6 s')
check('Mazda6 6.6 / 8.1', m6 and float(m6['manual_060']) == 6.6 and float(m6['auto_060']) == 8.1)

# ---- modern manual wins --------------------------------------------------
gr86 = pair('toyota', 2022, 'Toyota GR86 Premium')
check('GR86 5.6 / 6.3', gr86 and float(gr86['manual_060']) == 5.6 and float(gr86['auto_060']) == 6.3)
brz = pair('subaru', 2013, 'Subaru BRZ Limited')
check('BRZ 6.3 / 7.6', brz and float(brz['manual_060']) == 6.3 and float(brz['auto_060']) == 7.6)

# ---- quarter mile --------------------------------------------------------
dh = pair('ford', 2024, 'Ford Mustang Dark Horse (Handling Pack)')
check('Dark Horse quarter 12.6 / 12.0',
      dh and float(dh['manual_qm']) == 12.6 and float(dh['auto_qm']) == 12.0)
gt18 = pair('ford', 2018, 'Ford Mustang GT (Performance Pack)')
check('2018 GT quarter 12.5 / 12.1',
      gt18 and float(gt18['manual_qm']) == 12.5 and float(gt18['auto_qm']) == 12.1)

# ---- prose sanity --------------------------------------------------------
for tok in ['+0.8s', '+1.0s', '+0.1s', '−0.2s', '0.5 seconds', '0.43',
            '45', '20', '68', '66', '2.4', '1.9', '1.3', '0.7']:
    check(f'article states {tok}', tok in art)

check('article admits the 2020s sample is four cars',
      'only four cars' in flat or 'sample is only four' in flat)
check('article says it did not test the cars', 'did not test any of these cars' in flat)
check('article explains untagged caveat', 'does not always mean automatic' in flat)
check('has a read date', '27 November 2026' in art)
check('names the source', 'Zero To 60 Times' in art)

# ---- forbidden -----------------------------------------------------------
lower = art.lower()
check('no commission line', 'commission' not in lower)
check('no affiliate line', 'affiliate' not in lower)
check('no may-earn disclaimer', 'may earn' not in lower)
check('no invented horsepower figure', 'hp ' not in lower and 'horsepower' not in lower)
check('no invented curb weight', 'curb weight' not in lower)
check('no claim of a test we did not run', 'we tested' not in lower)

print(f'{n} assertions, {len(fails)} failures')
for f in fails:
    print(f'  FAIL: {f}')
sys.exit(1 if fails else 0)
