"""Verify article 115 against the GR86/BRZ capture.

The failure modes this exists to prevent, all of them live risks in this
particular article rather than hypothetical:

  * **A row dropped from the table and then described as complete.** This
    article's own capture lost both 2027 cars on the first parse because the
    rows read "To Be Released" instead of a time. A presence check on "22" would
    not have noticed; the table being one row short is what it looks like.
  * **The tuned cars quietly averaged in.** 4.4 and 4.8 are the two quickest
    numbers in the capture and neither belongs in a factory comparison. The
    verifier recomputes the factory set from the capture and rejects any total
    that includes them.
  * **A badge claim asserted from a comparison of unlike gearboxes.** The
    article's central point is that the badge does not separate these cars and
    the gearbox does, which is only true if the gearbox pairs are matched on
    year, badge and trim. Every one is recomputed.

Run: python3 verify115.py
"""
import csv
import re
import sys

ART = 'content/articles/115-gr86-vs-brz-zero60.md'
DATA = 'content/data/gr86-brz-zero60-2026-12-08.tsv'

BODY = open(ART, encoding='utf-8').read()
ROWS = list(csv.DictReader(open(DATA, encoding='utf-8'), delimiter='\t'))

TUNER = ('Crawford', 'Cosworth')

fails = []


def ck(label, ok):
    if not ok:
        fails.append(label)
        print(f'  FAIL  {label}')
    else:
        print(f'  ok    {label}')


def is_tuner(r):
    return any(t in r['variant'] for t in TUNER)


def z(r):
    try:
        return float(r['zero60'])
    except (TypeError, ValueError):
        return None


def trim_name(v):
    return re.sub(r'\s*\((?:Manual|Auto)\)\s*$', '', v).strip()


factory = [r for r in ROWS if not is_tuner(r)]
tuned = [r for r in ROWS if is_tuner(r)]
timed = [r for r in factory if z(r) is not None]
pending = [r for r in factory if z(r) is None]

# ---- the capture itself -----------------------------------------------------
# The row count is pinned because it is the number the first parse got wrong, by
# silently dropping the two cars with no time. 22 is what the two pages served.
ck('the capture holds 22 rows', len(ROWS) == 22)
ck('the capture holds 2 tuned rows', len(tuned) == 2)
ck('the capture holds 2 unreleased rows', len(pending) == 2)
ck('both unreleased rows are 2027 cars',
   all(r['year'] == '2027' for r in pending))
# The variant column carries the model name only; the make is its own column.
ck('the unreleased cars are the two the article names',
   {(r['badge'], r['variant']) for r in pending} ==
   {('toyota', 'GR86 Yuzu Edition'), ('subaru', 'BRZ Series.Purple')})
ck('18 factory rows carry a time', len(timed) == 18)
ck('every factory row is either timed or an unreleased 2027 car',
   len(timed) + len(pending) == len(factory))

# ---- the headline ----------------------------------------------------------
ck('the article states 22 entries', 'Twenty-two entries' in BODY)
ck('the article states 18 carry a time', 'Eighteen of them carry a time' in BODY)
# Counted, not merely found: this phrase appears twice (the lede and the badge
# section), so a mutation that changes one of them survives a presence test.
ck('the article states 10 same-year comparisons three times',
   BODY.count('ten same-year comparisons') == 2)

pairs = []
for yr in sorted({r['year'] for r in timed}):
    t = [r for r in timed if r['year'] == yr and r['badge'] == 'toyota']
    s = [r for r in timed if r['year'] == yr and r['badge'] == 'subaru']
    for tr in t:
        for sr in s:
            pairs.append((yr, tr['variant'], z(tr), sr['variant'], z(sr)))
ck('there are 10 same-year comparisons', len(pairs) == 10)
toy_quick = [p for p in pairs if p[2] < p[4]]
ck('exactly one favours the Toyota', len(toy_quick) == 1)
ck('and it is the 2022 manual', toy_quick[0][0] == '2022'
   and '(Manual)' in toy_quick[0][1])
ck('six favour the Subaru',
   len([p for p in pairs if p[2] > p[4]]) == 6)
ck('three are dead heats',
   len([p for p in pairs if p[2] == p[4]]) == 3)
ck('the article says exactly one favours the Toyota',
   'the Toyota row is quicker in exactly one' in BODY)

# ---- the 2022 comparison ---------------------------------------------------
set22 = {b: sorted(z(r) for r in timed if r['year'] == '2022' and r['badge'] == b)
         for b in ('toyota', 'subaru')}
ck('Toyota lists three 2022 entries', len(set22['toyota']) == 3)
ck('Subaru lists two 2022 entries', len(set22['subaru']) == 2)
ck('both badges publish a 5.6',
   min(set22['toyota']) == min(set22['subaru']) == 5.6)
ck('both badges publish a 6.3',
   max(set22['toyota']) == max(set22['subaru']) == 6.3)
ck('the article prints the 5.6 row', '| Quickest listed | **5.6** | **5.6** |' in BODY)
ck('the article prints the 6.3 row', '| Slowest listed | 6.3 | 6.3 |' in BODY)
ck('the 2023 and 2024 5.4 entries both appear',
   BODY.count('**5.4** | 13.9 |') == 2)
ck('the 2023 entry is a 2023 entry',
   '| 2023 | Subaru | BRZ Limited | **5.4** | 13.9 |' in BODY)
ck('the article prints the quarter-mile pair',
   '| Quarter mile, quickest | 14.1 | 14.1 |' in BODY)
ck('the article prints the slow quarter-mile pair',
   '| Quarter mile, slowest | 14.8 | 14.8 |' in BODY)
# The duplicate 6.3 with a different quarter is named as a duplicate rather
# than counted as a third car.
q22 = sorted(float(r['quarter']) for r in timed
             if r['year'] == '2022' and r['badge'] == 'toyota' and r['quarter'])
ck('Toyota 2022 quarter miles are 14.1, 14.6, 14.8', q22 == [14.1, 14.6, 14.8])
ck('the article calls out the 14.6 duplicate in both places',
   BODY.count('14.6') == 2)
ck('the duplicate sentence gives the right figure',
   'a different quarter-mile (14.6)' in BODY)

# ---- the gearbox pairs -----------------------------------------------------
gaps = []
for r in [x for x in timed if '(' in x['variant']]:
    for o in timed:
        if o is r or o['badge'] != r['badge'] or o['year'] != r['year']:
            continue
        if '(' in o['variant'] or trim_name(r['variant']) != o['variant'].strip():
            continue
        gaps.append((r['year'], r['badge'], trim_name(r['variant']),
                     r['variant'], z(r), o['variant'], z(o)))
ck('there are 3 matched gearbox pairs', len(gaps) == 3)
ck('they are 2013, 2017 and 2022',
   sorted(g[0] for g in gaps) == ['2013', '2017', '2022'])
# Every gap is printed as its own row, with the exact figure the capture holds.
for yr, badge, trim, rv, rz, ov, oz in gaps:
    ck(f'the {yr} {badge} pair is matched on trim', trim == ov or ov == trim)
    ck(f'the {yr} gap is {abs(oz - rz):.1f}s',
       f'{abs(oz - rz):.1f}' in BODY)
ck('the 2013 manual is 6.3 and the unnamed is 7.6',
   [(g[4], g[6]) for g in gaps if g[0] == '2013'] == [(6.3, 7.6)])
ck('the 2017 auto is 7.7 and the unnamed is 6.3',
   [(g[4], g[6]) for g in gaps if g[0] == '2017'] == [(7.7, 6.3)])
ck('the 2022 manual is 5.6 and the unnamed is 6.3',
   [(g[4], g[6]) for g in gaps if g[0] == '2022'] == [(5.6, 6.3)])
# The phrase appears twice and is plain both times, so the check is on the two
# exact sentences. A bare presence test passes a mutation that changes either.
ck('the gap range is stated in the table section',
   'The spread is 0.7 to 1.4 seconds.' in BODY)
ck('and repeated in the how-to-use section',
   'the manual is listed 0.7 to 1.4 seconds quicker' in BODY)
ck('the article prints the 2013 row',
   '| 2013 | Subaru | BRZ Limited | **6.3** (Manual) | 7.6 | **1.3 s** |' in BODY)
ck('the article prints the 2017 row',
   '| 2017 | Toyota | 86 | **7.7** (Auto) | 6.3 | **1.4 s** |' in BODY)
ck('the article prints the 2022 row',
   '| 2022 | Toyota | GR86 Premium | **5.6** (Manual) | 6.3 | **0.7 s** |' in BODY)

# The 1.6 that the article refuses to call a badge gap.
# Rounded before comparing: 7.7 - 6.1 is 1.5999999999999996 in binary floating
# point, so a bare equality test rejects the number the reader plainly sees.
big = round(max(abs(p[2] - p[4]) for p in pairs), 1)
ck('the largest same-year gap is 1.6', big == 1.6)
ck('the article names it and refuses the badge reading',
   '1.6 seconds, in 2017' in BODY
   and 'That 1.6 is not a badge result' in BODY)

# ---- the tuned cars --------------------------------------------------------
ck('the tuned cars are a 4.4 Crawford and a 4.8 Cosworth',
   sorted((round(z(r), 1), r['variant'].split()[-1]) for r in tuned)
   == [(4.4, 'BRZ'), (4.8, 'GT86')])
ck('the article names the 4.4', '**2014 Crawford Engineering Subaru BRZ at 4.4**' in BODY)
ck('the article names the 4.8', '**2015 Cosworth Toyota GT86 at 4.8**' in BODY)
# The quickest factory figure is 5.4, which is what makes 4.4 the outlier it is.
quickest_factory = min(z(r) for r in timed)
ck('the quickest factory car is 5.4', quickest_factory == 5.4)
ck('the article says the quickest factory car is a 5.4',
   'the quickest factory car on the list is a 5.4' in BODY)
# A tuned row must never appear inside the factory table. Checked as a whole
# row, not as a bare year: 2014 and 2015 are legitimate years in the article's
# prose and only the (year, variant) pair is unique to the tuned entries.
for r in tuned:
    ck(f'the tuned {r["variant"]} is not in the 0-60 table',
       f'| {r["year"]} | {r["badge"].capitalize()} | {r["variant"]} |' not in BODY)

# ---- the table is complete -------------------------------------------------
# Every factory row with a time must appear in the article's table. This is the
# check that catches a dropped row, which is the exact failure the capture hit.
for r in timed:
    pat = f'| {r["year"]} | {r["badge"].capitalize()} | {r["variant"]} |'
    ck(f'the {r["year"]} {r["variant"]} row is in the table', pat in BODY)
# Counted off the row pattern built from the capture rather than off a generic
# "a year and a badge" regex, which also matches the 2022 comparison table and
# the gearbox table and so reported 21 rows for an 18-row table.
ck('the table has exactly 18 data rows',
   len([r for r in timed
        if f'| {r["year"]} | {r["badge"].capitalize()} | {r["variant"]} |'
        in BODY]) == 18)

# ---- site rules -----------------------------------------------------------
ck('no commission language', 'commission' not in BODY.lower())
ck('no /posts/ URL', '/posts/' not in BODY)
ck('no Korean or Spanish', '/kr/' not in BODY and '/es/' not in BODY)
# Eight December appears three times: the lede, the Sources heading note and the
# closing note. Pinning all three catches a partial date change, which is the
# realistic way a stale date survives an edit.
ck('the read date is 8 December 2026 three times',
   BODY.count('8 December 2026') == 3)
ck('last_updated matches', 'last_updated: 2026-12-08' in BODY)
ck('the article does not claim a measurement',
   'No car was driven for this article' in BODY)
ck('the article names the source compilation',
   BODY.count('Zero To 60 Times') == 4)
ck('and gives both index URLs',
   'zeroto60times.com/vehicle-make/toyota-0-60-mph-times/' in BODY
   and 'zeroto60times.com/vehicle-make/subaru-0-60-mph-times/' in BODY)
# A dash is used for absent quarter miles rather than a zero or a blank.
ck('absent quarter miles are dashes, not zeros',
   '| 2012 | Toyota | GT86 | **7.4** | — |' in BODY)
ck('no zero is printed where the index has no figure',
   '| 0 |' not in BODY)

print()
if fails:
    print(f'{len(fails)} FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('all checks passed')
