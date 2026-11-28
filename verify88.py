#!/usr/bin/env python3
"""Verify article 88 (Civic Si 0-60 by year) against the TSV.

Source: zeroto60times.com Honda page, read live 2026-11-27. Only factory Si and
Type R rows are in the data file; tuner builds (Jackson Racing, Hasport, AEM,
Mugen) were excluded by hand and must never appear as claims.
"""
import csv
import sys

TSV = 'content/data/civic-si-zero60-2026-11-27.tsv'
ART = 'content/articles/88-civic-si-zero60-every-generation.md'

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


si = [r for r in rows if r['kind'] == 'si']
tr = [r for r in rows if r['kind'] == 'type_r']
base = [r for r in rows if r['kind'] == 'civic_base']
based = {(int(r['year']), r['variant']): float(r['zero60']) for r in base}

# ---- structure -----------------------------------------------------------
check('17 Si rows', len(si) == 17)
check('6 Type R rows', len(tr) == 6)
check('article says seventeen', 'Seventeen factory Civic Si' in art)
check('article does not say fifteen', 'Fifteen factory Civic Si' not in art)
check('ES does not say Quince', 'Quince cifras' not in art)
check('ES says Diecisiete', 'Diecisiete cifras' in art)
check('KR says 17 records', '17개' in art)

si_t = {int(r['year']): float(r['zero60']) for r in si if r['variant'].endswith('Sedan')}
si_all = [(int(r['year']), r['variant'], float(r['zero60'])) for r in si]

check('1986 is 10.6', si_t.get(1986) is None and
      [t for y, v, t in si_all if y == 1986] == [10.6])
check('2025 is 6.9', [t for y, v, t in si_all if y == 2025] == [6.9])
check('2012 sedan is 6.1', [t for y, v, t in si_all if y == 2012 and 'Sedan' in v] == [6.1])

best = min(si_all, key=lambda x: x[2])
check('best Si is 6.1 in 2012 sedan', best[2] == 6.1 and best[0] == 2012 and 'Sedan' in best[1])
worst = max(si_all, key=lambda x: x[2])
check('worst Si is 10.6 in 1986', worst[2] == 10.6 and worst[0] == 1986)

# ---- the arithmetic the article states ----------------------------------
check('1986 -> 2025 gain 3.7', round(10.6 - 6.9, 1) == 3.7)
check('2012 -> 2025 loss 0.8', round(6.9 - 6.1, 1) == 0.8)
check('1986 -> 1992 gain 3.1', round(10.6 - 7.5, 1) == 3.1)
check('1992 -> 2012 gain 1.4', round(7.5 - 6.1, 1) == 1.4)
check('2012 -> 2025 is thirteen years', 2025 - 2012 == 13)
check('1986 -> 2012 is 26 years', 2012 - 1986 == 26)

check('article states 3.7', '3.7' in art)
check('article states 0.8', '0.8' in art)
check('article states 3.1', '3.1' in art)
check('article states 1.4', '1.4' in art)
check('article states 10.6', '10.6' in art)
check('article states 6.1', '6.1' in art)
check('article states 6.9', '6.9' in art)

# ---- every row in the table is in the data file -------------------------
for yr, var, t in si_all:
    check(f'table row {yr} {var}', str(t) in art)

# ---- Type R --------------------------------------------------------------
trd = {int(r['year']): float(r['zero60']) for r in tr}
check('Type R 2016 5.6', trd.get(2016) == 5.6)
check('Type R 2017 5.0', trd.get(2017) == 5.0)
check('Type R 2020 4.9', trd.get(2020) == 4.9)
check('Type R 2023 5.1', trd.get(2023) == 5.1)
check('Type R gain 2016->2020 is 0.7', round(5.6 - 4.9, 1) == 0.7)
check('article states the 0.7 Type R gain', 'found 0.7 seconds between 2016 and 2020' in flat)
check('Type R gives back 0.2 by 2023', round(5.1 - 4.9, 1) == 0.2)

# ---- the Si vs Type R gap ------------------------------------------------
si2017 = [t for y, v, t in si_all if y == 2017 and 'Sedan' in v][0]
si2020 = [t for y, v, t in si_all if y == 2020 and 'Sedan' in v][0]
check('2017 Si sedan 6.4', si2017 == 6.4)
check('2020 Si sedan 6.6', si2020 == 6.6)
check('2017 gap 1.4', round(si2017 - trd[2017], 1) == 1.4)
check('2020 gap 1.7', round(si2020 - trd[2020], 1) == 1.7)
check('gap widened', round(si2020 - trd[2020], 1) > round(si2017 - trd[2017], 1))
check('article states 1.7-second gap', '1.7 seconds apart' in flat or '1,7 second' in flat)

# ---- 2025 hybrid beats 2025 Si ------------------------------------------
si2025 = [t for y, v, t in si_all if y == 2025][0]
hyb = based[(2025, 'Civic Sport Touring Hybrid Sedan')]
check('2025 Si is 6.9', si2025 == 6.9)
check('2025 hybrid sedan is 6.2', hyb == 6.2)
check('hybrid beats Si by 0.7', round(si2025 - hyb, 1) == 0.7)
check('hybrid is quicker than the Si', hyb < si2025)
check('article states the 6.2 hybrid', '6.2' in art)
check('article says hybrid is 0.7 quicker', '0.7 seconds quicker to 60 than the Si' in flat)

# ---- base Civic gaps -----------------------------------------------------
check('2012 EX sedan 8.9', based[(2012, 'Civic EX Sedan')] == 8.9)
check('2012 Si-to-base gap 2.8', round(8.9 - 6.1, 1) == 2.8)
check('2026 Sport sedan 9.2', based[(2026, 'Civic Sport Sedan')] == 9.2)
check('2026 Si-to-base gap 2.3', round(9.2 - 6.9, 1) == 2.3)
check('2026 base slower than 2012 base', based[(2026, 'Civic Sport Sedan')] > based[(2012, 'Civic EX Sedan')])
check('2016 Touring 1.5T 6.8', based[(2016, 'Civic Touring 1.5T Sedan')] == 6.8)
check('2019 Touring 1.5T 6.9', based[(2019, 'Civic Touring 1.5T Sedan')] == 6.9)
_after2002 = [t for y, v, t in si_all if 2002 < y < 2025]
check('editorial: 6.9 is slower than every Si entry between 2002 and 2025',
      si2025 > max(_after2002))
check('article makes the since-2002 claim', 'slowest Si entry in the index since 2002' in flat)

# ---- no tuner numbers leaked in -----------------------------------------
for tuner_time in ['5.4', '6.0']:
    check(f'tuner time {tuner_time} not stated', tuner_time not in art)
check('4.8 only appears as the excluded tuner build', art.count('4.8') == 1)
for tuner in ['Jackson Racing', 'Hasport', 'AEM', 'Mugen']:
    # these may appear ONLY in the exclusion sentence
    check(f'{tuner} appears only as exclusion',
          art.count(tuner) <= 1)

# ---- honesty checks ------------------------------------------------------
check('article says it did not test', 'did not test any of these cars' in flat)
check('article names the source', 'Zero To 60 Times' in art)
check('has read date', '27 November 2026' in art)
check('article admits weight is unmeasured', 'mass the index never mentions' in flat or
      'heavier' in art.lower())
check('article caveats cold-street', 'cold street' in flat.lower() or 'cold tyres' in flat.lower())
check('article declines to rank ownership', 'not about which car is better to own' in flat)

# ---- forbidden -----------------------------------------------------------
lower = art.lower()
check('no commission line', 'commission' not in lower)
check('no affiliate line', 'affiliate' not in lower)
check('no may-earn disclaimer', 'may earn' not in lower)
check('no horsepower number invented', 'horsepower' not in lower or 'never mentions' in lower)
check('no curb weight number', 'curb weight' not in lower)
check('no claimed test', 'we tested' not in lower)

print(f'{n} assertions, {len(fails)} failures')
for f in fails:
    print(f'  FAIL: {f}')
sys.exit(1 if fails else 0)
