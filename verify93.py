#!/usr/bin/env python3
"""Re-derive every figure in article 93 from the raw TSV and the measured runs.

Article 93 makes one arithmetic claim repeated three ways: a 2.08 mpg loss on an
F-250 is worth $32.34 per 1,000 miles and about $485 a year, and it is 2.6x the
1.8 mpg tonneau result. All of that hangs off two pump figures, so the figures
get recomputed here rather than trusted.
"""
import csv
import re
import sys

ART = 'content/articles/93-front-air-dam-removal-mpg.md'
TSV = 'content/data/airdam-mpg-2026-07-22.tsv'

GAL = 3.642          # EIA US regular, week of 2026-11-23
TONNEAU_SAVING = 3.642 / 22.1 - 3.642 / 23.9   # from article 92's inputs
YEARS_ASSUMED = 15000

fails = 0
checks = 0


def check(cond, msg):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1
        print(f'  FAIL: {msg}')


rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t'))
on_row = next(r for r in rows if r['air_dam'] == 'ON')
off_row = next(r for r in rows if r['air_dam'] == 'OFF')
on_mpg = float(on_row['avg_mpg'])
off_mpg = float(off_row['avg_mpg'])

loss_mpg = on_mpg - off_mpg
loss_pct = (off_mpg / on_mpg - 1) * 100
c_on = GAL / on_mpg
c_off = GAL / off_mpg
extra_1000 = (c_off - c_on) * 1000
extra_year = (c_off - c_on) * YEARS_ASSUMED
ratio = extra_1000 / (TONNEAU_SAVING * 1000)

print(f'runs: {on_mpg} on, {off_mpg} off -> loss {loss_mpg:.2f} mpg ({loss_pct:.2f}%)')
print(f'cost/mi ${c_on:.5f} -> ${c_off:.5f}, extra ${extra_1000:.2f}/1000mi, '
      f'${extra_year:.2f}/yr, {ratio:.2f}x tonneau')

# ---- the stated figures ------------------------------------------------------
check(abs(loss_mpg - 2.08) < 0.005, f'loss is {loss_mpg:.3f}, article says 2.08')
check(abs(loss_pct - (-12.7)) < 0.05, f'loss pct is {loss_pct:.2f}, article says 12.7%')
check(abs(extra_1000 - 32.34) < 0.02, f'extra/1000 is ${extra_1000:.2f}, article says $32.34')
check(abs(extra_year - 485) < 1.0, f'annual is ${extra_year:.2f}, article says about $485')
check(abs(ratio - 2.6) < 0.06, f'ratio to tonneau is {ratio:.2f}, article says 2.6x')

src = open(ART, encoding='utf-8').read()
en = src.split('## EN')[1].split('## Sources')[0]

for literal in ['16.38', '14.30', '2.08 mpg', '12.7%', '$0.22234', '$0.25469',
                '$222.34', '$254.69', '$32.34', '$485', '2.6', '405 hp', '444 lb-ft',
                '$3.642', '62.67']:
    check(literal in en, f'prose is missing stated figure {literal!r}')

# ---- the comparison claims ---------------------------------------------------
check(abs(TONNEAU_SAVING * 1000 - 12.41) < 0.01,
      'the tonneau saving should recompute to $12.41/1000mi')

# The 22 mpg restatement near the end.
alt = 22.0
alt_extra = (GAL / (alt * (1 - 0.127)) - GAL / alt) * 1000
check(abs(alt_extra - 24) < 1.0, f'22-mpg restatement is ${alt_extra:.2f}, article says about $24')

# Gallons implied by each run must be consistent with the stated mileage.
miles_on = float(on_row['route_mi'])
check(abs(miles_on / on_mpg - 3.826) < 0.02,
      f'run 1 implies {miles_on/on_mpg:.3f} gal, expected about 3.826')

# ---- structural and house-style rules ---------------------------------------
check('## Sources' in src, 'missing ## Sources')
# English only as of 2 December 2026: the KR/ES translations were removed. The rule
# that mattered -- sources sit above any other trailing section -- is kept, and the
# retired sections are now checked for absence instead of order.
for gone in ('## KR', '## ES'):
    check(gone not in src, f'{gone} section should have been removed')
check('commission' not in src.lower(), 'commission language must not appear')
# Publishing this article is a legitimate later step, so the rule is not "must
# still be a draft" -- it is that status: has one of the two values the build
# understands. A typo ('publshed') would drop the page from the site without
# this build ever complaining.
_m = re.search(r'^status:\s*(\S+)\s*$', src, re.M)
check(_m is not None and _m.group(1) in ('draft', 'published'),
      f'status must be draft or published, got {_m.group(1) if _m else None!r}')
check(re.search(r'^published: \d{4}-\d{2}-\d{2}$', src, re.M) is not None,
      'published date missing')

body = '\n'.join(l for l in en.splitlines()
                 if not l.strip().startswith('|') and not l.strip().startswith('#'))
words = body.split()
check(1100 <= len(words) <= 1900, f'EN prose is {len(words)} words')

check('youtube.com/watch?v=Bd-m7kQvBLs' in src, 'video source URL missing')
check('eia.gov' in src, 'fuel price source missing')
check('doi.org/10.4271/881874' in src, 'SAE source missing')
check('22 July 2026' in en, 'video date missing from prose')
check('23 November 2026' in en, 'fuel price week missing from prose')

# Internal links this article promises must exist as real guides. Articles are
# written with `article:<slug>` placeholders and resolved by build.py relative to
# whatever directory the page lands in; a bare relative path would be correct
# from one category and a 404 from every other, so it is checked as a slug.
import glob
import os

BY_SLUG = {}
for _p in glob.glob('content/articles/*.md'):
    _s = open(_p, encoding='utf-8').read()
    _m = re.search(r'^slug:\s*(\S+)\s*$', _s, re.M)
    if _m:
        BY_SLUG[_m.group(1)] = re.search(r'^status:\s*draft\s*$', _s, re.M) is not None

check('article:' in src, 'expected at least one article: placeholder link')
# This draft and article 92 were written together and are meant to ship in the
# same batch -- 92 is the tonneau payback study this article compares against, and
# publishing one without the other would leave a live link into a 404 or an
# orphaned comparison. Named explicitly so a third draft cannot join the set by
# accident: anything else that is still a draft fails here.
BATCH = {'tonneau-cover-fuel-savings-payback'}
for slug in re.findall(r'\]\(article:([a-z0-9-]+)\)', src):
    check(slug in BY_SLUG, f'links to unknown guide {slug!r}')
    if slug in BY_SLUG:
        check(not BY_SLUG[slug] or slug in BATCH,
              f'links to {slug!r}, which is still a draft and has no page')
    check('.' not in slug, f'{slug!r} should be a bare slug, not a path')

# The same rule the published site enforces: no bare relative .html links, which
# only resolve from one category and 404 from the rest.
for bad in re.findall(r'\]\((?!https?:|article:|cat:|page:|#)[^)]*\.html\)', src):
    check(False, f'bare relative link {bad!r} should be an article: placeholder')

print(f'\n{checks} assertions, {fails} failures')
sys.exit(1 if fails else 0)
