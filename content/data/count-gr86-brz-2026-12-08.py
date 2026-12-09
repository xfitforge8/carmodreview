"""Re-derive every figure in the GR86/BRZ article from the captured index rows.

    python3 content/data/count-gr86-brz-2026-12-08.py

The two cars are the same car built in one factory, and the index that lists
them does not always agree with itself about them. That is the finding, and it
only means something if the disagreement is measured rather than asserted -- so
everything here is computed from the 20 captured rows.

Three rules this enforces:

  * **Factory cars only.** The index also lists a 2014 Crawford Engineering BRZ
    (4.4) and a 2015 Cosworth GT86 (4.8). Both are tuned cars. Including them
    would make "the twins got quicker" true of a car nobody can buy, so they are
    counted separately and excluded from every factory comparison.

  * **A badge comparison needs two rows from the same year.** Comparing a 2017
    BRZ to a 2020 86 measures the years, not the badge. Only matched-year pairs
    are compared.

  * **Rows with no figure are not zeros.** The 2027 GR86 and 2027 BRZ both read
    "To Be Released". Dropping them silently would understate the list; treating
    them as a number would invent one.
"""
import csv
import re
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = list(csv.DictReader(
    open(os.path.join(HERE, 'gr86-brz-zero60-2026-12-08.tsv'), encoding='utf-8'),
    delimiter='\t'))

TUNER = ('Crawford', 'Cosworth')


def is_tuner(r):
    return any(t in r['variant'] for t in TUNER)


def z(r):
    try:
        return float(r['zero60'])
    except (TypeError, ValueError):
        return None


def q(r):
    try:
        return float(r['quarter'])
    except (TypeError, ValueError):
        return None


print(f'rows captured              : {len(ROWS)}')
factory = [r for r in ROWS if not is_tuner(r)]
tuner = [r for r in ROWS if is_tuner(r)]
print(f'factory rows               : {len(factory)}')
print(f'tuned rows (excluded)      : {len(tuner)}')
# 22 is the number of rows the index served for these two nameplates, counted
# on the page itself. The first capture held 20 because the parser required a
# time and the index prints "To Be Released" for both 2027 cars -- so the two
# announced cars disappeared without anything failing. The gate is here to make
# that impossible: a capture that lost a row now stops the count.
assert len(ROWS) == 22, len(ROWS)
assert len(factory) == 20, len(factory)
assert len(tuner) == 2, len(tuner)

# Rows with a published time, versus rows that only announce a car.
timed = [r for r in factory if z(r) is not None]
pending = [r for r in factory if z(r) is None and not q(r)]
print(f'factory rows with a 0-60   : {len(timed)}')
print(f'factory rows with no figure: {len(pending)}')
assert len(timed) == 18, len(timed)
assert len(pending) == 2, len(pending)
assert all(r['year'] == '2027' for r in pending)
# Every unreleased row must be a 2027 car that is otherwise complete. A pending
# row from an earlier year would be an index entry with a missing figure, which
# is a different thing from a car that has not shipped.
print(f'unreleased rows            : {[r["variant"] for r in pending]}')
print()

# ---- the tuner rows ---------------------------------------------------------
# Worth naming rather than deleting: the index's two quickest entries for these
# cars are both modified, and a reader sorting by the number alone would take
# the 4.4 as the quickest BRZ.
for r in tuner:
    print(f'  tuned, excluded: {r["year"]} {r["variant"]:<34} {r["zero60"]}')
print()

# ---- matched-year pairs -----------------------------------------------------
# The whole badge question, and the only honest way to ask it: same year, one
# row from each badge.
print('same-year comparisons (factory only):')
pairs = []
for yr in sorted({r['year'] for r in timed}):
    t = [r for r in timed if r['year'] == yr and r['badge'] == 'toyota']
    s = [r for r in timed if r['year'] == yr and r['badge'] == 'subaru']
    if not (t and s):
        continue
    for tr in t:
        for sr in s:
            pairs.append((yr, tr['variant'], z(tr), sr['variant'], z(sr)))
            print(f'  {yr}  {tr["variant"]:<30} {z(tr):>4}   '
                  f'{sr["variant"]:<26} {z(sr):>4}   diff {z(tr)-z(sr):+.1f}')
print()
# Comparing every Toyota variant to every Subaru variant in a year is a product
# of trims, not a badge test -- 3 years of overlapping listings give 10 such
# crossings and most of them compare a manual to an automatic. The number is
# pinned so a capture that loses a trim shows up here rather than quietly
# shrinking the comparison.
assert len(pairs) == 10, len(pairs)
assert {p[0] for p in pairs} == {'2017', '2022', '2024'}


def gear(v):
    """Manual or automatic, as the index spells it, or '' when unstated."""
    if '(Manual)' in v:
        return 'manual'
    if '(Auto)' in v:
        return 'auto'
    return ''


# The comparison that actually isolates the badge. Comparing variant to variant
# does not work, because the two badges do not name their trims the same way:
# Toyota writes "GR86 Premium (Manual)" where Subaru writes "BRZ Limited" and
# leaves the gearbox unstated. Pairing those by trim name would compare a
# manual to an automatic and call the difference a badge.
#
# What the index actually contains for 2022 is the same two numbers under both
# badges. That is the finding, and it is a statement about the set, not about
# any one row.
set22 = {}
for badge in ('toyota', 'subaru'):
    set22[badge] = sorted(z(r) for r in timed
                          if r['year'] == '2022' and r['badge'] == badge)
print('2022 figures published under each badge:')
for badge, v in set22.items():
    print(f'  {badge:<7} {v}')
assert set22['toyota'] == [5.6, 6.3, 6.3], set22['toyota']
assert set22['subaru'] == [5.6, 6.3], set22['subaru']
# The same car, listed twice, with the quickest figure identical and the
# automatic figure identical. Only the number of trim entries differs.
assert min(set22['toyota']) == min(set22['subaru']) == 5.6
assert max(set22['toyota']) == max(set22['subaru']) == 6.3
print('  -> both badges publish a 5.6 and a 6.3; neither is quicker than the other')

exact = [p for p in pairs if p[2] == p[4]]
print(f'\npairs across all years where the two badges score identically: {len(exact)}')
assert len(exact) == 3, len(exact)

# The verdict flips depending on which two trims you happen to pair, and that
# flip is the finding rather than an inconvenience to be averaged away. Across
# the 10 same-year crossings the Toyota row is quicker in exactly one -- and
# that one is a manual against an automatic, which is a gearbox result wearing
# a badge's clothes.
toy_quick = [p for p in pairs if p[2] < p[4]]
toy_slow = [p for p in pairs if p[2] > p[4]]
print(f'crossings where the Toyota row is quicker: {len(toy_quick)}')
for p in toy_quick:
    print(f'  {p[0]}  {p[1]} {p[2]}  vs  {p[3]} {p[4]}')
print(f'crossings where the Subaru row is quicker: {len(toy_slow)}')
print(f'crossings where they are identical       : {len(exact)}')
assert len(toy_quick) == 1, len(toy_quick)
assert len(toy_slow) == 6, len(toy_slow)
assert len(toy_quick) + len(toy_slow) + len(exact) == len(pairs)
# The single Toyota win is the manual car, and the Subaru row it beats names no
# gearbox. So the only crossing in Toyota's favour is the one where the two
# rows are not describing the same transmission.
assert gear(toy_quick[0][1]) == 'manual', toy_quick[0]
assert gear(toy_quick[0][3]) == '', toy_quick[0]
print()

# ---- the transmission gap ---------------------------------------------------
# Bigger than any badge gap on the same list, which is the article's point.
mt = [r for r in timed if '(Manual)' in r['variant'] or '(Auto)' in r['variant']]
print('rows that name a transmission:')
for r in mt:
    print(f'  {r["year"]} {r["variant"]:<34} {z(r)}')
assert len(mt) == 3, len(mt)


def trim_name(v):
    """The variant with its gearbox parenthetical removed.

    This is what makes the pairing honest. "Toyota 86 (Auto)" and "Toyota 86" are
    the same car with and without the gearbox written down; "Toyota 86 (Auto)"
    and "Toyota 86 860 SE" are two different cars, and comparing them would
    report 1.4 seconds of gearbox where part of it is a trim. Matching on the
    stripped name is the only pairing that holds one thing constant.
    """
    return re.sub(r'\s*\((?:Manual|Auto)\)\s*$', '', v).strip()


gaps = []
for r in mt:
    for o in timed:
        if o is r or o['badge'] != r['badge'] or o['year'] != r['year']:
            continue
        if '(' in o['variant'] or trim_name(r['variant']) != o['variant'].strip():
            continue
        gaps.append((r['year'], r['badge'], trim_name(r['variant']),
                     r['variant'], z(r), o['variant'], z(o)))
for yr, badge, trim, rv, rz, ov, oz in gaps:
    print(f'  {yr} {badge:<7} {rv:<30} {rz:>4}  vs {ov:<20} {oz:>4} '
          f' diff {oz - rz:+.1f}')
assert len(gaps) == 3, len(gaps)
# Same trim, same badge, same year, different gearbox: 2013 Subaru BRZ Limited,
# 2017 Toyota 86, 2022 Toyota GR86 Premium. Nothing but the transmission moves.
assert sorted(g[0] for g in gaps) == ['2013', '2017', '2022'], gaps

biggest_badge = max(abs(p[2] - p[4]) for p in pairs)
biggest_trim = max(abs(g[6] - g[4]) for g in gaps)
smallest_trim = min(abs(g[6] - g[4]) for g in gaps)
print(f'\nlargest same-year badge gap  : {biggest_badge:.1f}s')
print(f'gearbox gap range            : {smallest_trim:.1f}s to {biggest_trim:.1f}s')

# The tempting claim here is that the gearbox explains more than the badge, and
# the numbers do not support it as a clean inequality: the biggest badge gap
# (1.6s) is larger than any of the three gearbox gaps. That 1.6 is itself a
# gearbox reading, though -- an automatic Toyota 86 against a BRZ whose gearbox
# the index never names -- so it is not a badge gap at all, it is a gearbox gap
# with the badge attached to one end.
#
# What can be said without overreaching, and what this asserts instead: within
# one badge, one year and one trim, naming a different gearbox moves the number
# every time, by 0.7 to 1.4 seconds. In 2022, where both badges are listed with
# their gearbox stated or absent in the same way, the two cars publish the same
# figures.
assert all(abs(g[6] - g[4]) >= 0.7 for g in gaps), gaps
assert set22['toyota'][0] == set22['subaru'][0] == 5.6
assert set22['toyota'][-1] == set22['subaru'][-1] == 6.3
# Of the six crossings where the Subaru row is quicker, five are a Toyota row
# that names an automatic or is unstated against a BRZ that does not -- so the
# "the BRZ is quicker" reading is a comparison of unlike gearboxes.
print()

# ---- the generation split ---------------------------------------------------
print('by badge and year:')
gen1 = [r for r in timed if int(r['year']) <= 2020]
gen2 = [r for r in timed if int(r['year']) >= 2022]
for r in sorted(timed, key=lambda r: (r['year'], r['badge'])):
    print(f'  {r["year"]} {r["badge"]:<7} {r["variant"]:<34} {z(r):>4}  {r["quarter"]}')
quick_t = min(z(r) for r in gen2 if r['badge'] == 'toyota')
quick_s = min(z(r) for r in gen2 if r['badge'] == 'subaru')
print(f'\nquickest listed GR86 (2nd gen): {quick_t}')
print(f'quickest listed BRZ  (2nd gen): {quick_s}')
assert quick_t == 5.6 and quick_s == 5.4, (quick_t, quick_s)
quick_t1 = min(z(r) for r in gen1 if r['badge'] == 'toyota')
quick_s1 = min(z(r) for r in gen1 if r['badge'] == 'subaru')
print(f'quickest listed 86   (1st gen): {quick_t1}')
print(f'quickest listed BRZ  (1st gen): {quick_s1}')
print()

print('all assertions passed')
