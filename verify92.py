#!/usr/bin/env python3
"""Re-derive every figure in article 92 from the raw TSV and the stated inputs.

The article is a table of arithmetic: 16 prices, one per-mile saving, 16 payback
figures. Any of those can drift from the source without the prose looking wrong,
which is exactly how an invented number reaches a near-final draft. So nothing
here is checked against what the article says -- every number is recomputed from
the TSV row and the two measured economy figures, then asserted to appear.
"""
import csv
import re
import sys

ART = 'content/articles/92-tonneau-cover-fuel-savings-payback.md'
TSV = 'content/data/tonneau-payback-2026-12-01.tsv'

# The video's own pump-calculated figures, as used in the article.
GAL = 3.505          # EIA US regular, week of 2026-11-30
BASE_MPG = 22.1      # cover off
ON_MPG = 23.9        # cover on ("just a hair under 24")
YEARS_ASSUMED = 15000

fails = 0
checks = 0


def check(cond, msg):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1
        print(f'  FAIL: {msg}')


def num(s):
    return float(str(s).replace(',', '').replace('$', ''))


src = open(ART, encoding='utf-8').read()
en = src.split('## EN')[1].split('## Sources')[0]
rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t'))

# ---- derived economics -------------------------------------------------------
saving_per_mile = GAL / BASE_MPG - GAL / ON_MPG
saving_per_1000 = saving_per_mile * 1000
gain = ON_MPG - BASE_MPG
pct = (ON_MPG / BASE_MPG - 1) * 100

print(f'inputs: gain {gain:.2f} mpg, {pct:.2f}%, ${saving_per_1000:.2f} per 1000 mi')

check(abs(gain - 1.8) < 1e-9, f'gain is {gain}, article says 1.8')
check(abs(saving_per_1000 - 11.94) < 0.005, f'saving/1000 is {saving_per_1000:.4f}, article says $11.94')

# Every literal the prose states about the economics.
#
# Presence alone is not enough for the headline saving. "$11.94" appears eight
# times in the EN section, so a half-applied refresh that updates seven of them
# and leaves one stale still satisfies an `in` test -- and that is exactly the
# defect this file exists to catch. These figures are therefore also checked by
# absence of the superseded value and by a count, so a partial edit fails here
# instead of shipping.
for literal in ['$3.505', '22.1', '23.9', '1.8 mpg', '$11.94', '$0.15860', '$0.14665',
                '$158.60', '$146.65', '14,315', '108,835', '7.6']:
    check(literal in en, f'prose is missing stated figure {literal!r}')

# The superseded values must be gone from the EN section entirely. Two deliberate
# exceptions are excluded by name below: the 28 November video publication date
# and the discontinued listing, which the article names on purpose.
STALE = ['$12.41', '$0.01241', '$3.642', '$0.16480', '$0.15238', '$164.80',
         '$152.38', '15,308', '104,741', '$10.97', '17,316', '6.8×', '17 different']
for stale in STALE:
    check(stale not in en, f'EN prose still carries the superseded figure {stale!r}')

check(en.count('$11.94') == 5, f'new saving stated {en.count("$11.94")} times, expected 5')
check(en.count('$10.56') == 1, f'25-mpg saving stated {en.count("$10.56")} times, expected exactly 1')
check(en.count('14,315') == 4, f'shortest payback stated {en.count("14,315")} times, expected 4')
check(en.count('108,835') == 3, f'longest payback stated {en.count("108,835")} times, expected 3')

# ---- the 16-row payback table ------------------------------------------------
table = re.findall(r'^\| ([^|]+?) \| \$([\d,]+\.\d\d) \| ([\d,]+) \| \*?\*?([\d,]+)\*?\*? \| '
                   r'\*?\*?([\d.]+)\*?\*? \|$', en, re.M)
check(len(table) == len(rows), f'table has {len(table)} rows, TSV has {len(rows)}')

def norm_name(n):
    """Product names as the article writes them vs as the retailer lists them.

    The article's table drops the brand prefix ("BAK Industries") and the
    trailing "Tonneau Cover" that every listing carries, because a table column
    full of retail listing titles reads like a pasted screenshot. Strip both
    from either side before comparing.
    """
    n = n.strip()
    for prefix in ('BAK Industries ', 'BAK '):
        if n.startswith(prefix):
            n = n[len(prefix):]
    if n.endswith(' Tonneau Cover'):
        n = n[:-len(' Tonneau Cover')]
    return n.strip()


by_name = {}
for r in rows:
    by_name[norm_name(r['product'])] = r

for name, price, reviews, miles, years in table:
    name = name.strip()
    check(norm_name(name) in by_name, f'table row {name!r} is not in the TSV')
    name = norm_name(name)
    if name not in by_name:
        continue
    src_row = by_name[name]
    p = num(price)
    check(abs(p - num(src_row['price_usd'])) < 0.005,
          f'{name}: table ${p}, TSV ${src_row["price_usd"]}')
    check(int(reviews.replace(',', '')) == int(src_row['reviews']),
          f'{name}: table {reviews} reviews, TSV {src_row["reviews"]}')
    want_miles = round(p / saving_per_mile)
    check(int(miles.replace(',', '')) == want_miles,
          f'{name}: table {miles} mi, recomputed {want_miles}')
    want_years = p / saving_per_mile / YEARS_ASSUMED
    check(abs(float(years) - float(f'{want_years:.1f}')) < 0.06,
          f'{name}: table {years} yr, recomputed {want_years:.2f}')

# ---- the claims made about the table as a whole ------------------------------
prices = sorted(num(r['price_usd']) for r in rows)
check(prices[0] == 170.99, f'cheapest cover is {prices[0]}, article says $170.99')
check(prices[-1] == 1299.99, f'dearest cover is {prices[-1]}, article says $1,299.99')
ratio = prices[-1] / prices[0]
check(abs(ratio - 7.6) < 0.05, f'price ratio {ratio:.2f}, article says 7.6x')
check(len(rows) == 16, f'TSV has {len(rows)} rows, article says 16')

# Cheapest payback named as the shortest in the article.
cheapest_payback = prices[0] / saving_per_mile
check(round(cheapest_payback) == 14315, f'cheapest payback {round(cheapest_payback)}')
check(cheapest_payback / YEARS_ASSUMED < 1.05, 'cheapest should pay back in about one year')

# The 25-mpg erosion claim.
alt_mpg = 25.0
alt_saving = GAL / alt_mpg - GAL / (alt_mpg * (1 + pct / 100))
check(abs(alt_saving * 1000 - 10.56) < 0.02,
      f'25-mpg saving/1000 is ${alt_saving*1000:.2f}, article says $10.56')
check(round(prices[0] / alt_saving) == 16194, f'25-mpg payback {round(prices[0]/alt_saving)}')

# The $3.805 gas-price sensitivity (two weeks before the stated week).
check(abs(3.805 / 3.505 - 1 - 0.086) < 0.002, 'gas sensitivity should be about 8.6%')

# Annual figure for the average driver.
check(abs(saving_per_mile * 13500 - 161) < 1.5, 'annual saving should be about $161')

# ---- structural and house-style rules ----------------------------------------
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

words = [w for w in re.sub(r'[#|]', ' ', en).split() if w]
check(1100 <= len(words) <= 1900, f'EN prose is {len(words)} words')

# Every claim of a specific number must trace to the TSV, the video, or the EIA.
check('eia.gov' in src and 'youtube.com/watch?v=_O4FHvWSqCg' in src,
      'source URLs missing')

# The prices must be dated.
check('1 December 2026' in en, 'price read date missing from prose')
# The gas week is stated three times (lede, calculation, sources). A refresh that
# updates two of them still satisfies `in`, so the superseded week is checked for
# absence and the count is pinned.
check('30 November 2026' in en, 'fuel price week missing from prose')
check('23 November 2026' not in src, 'superseded fuel-price week still present')
check(src.count('30 November 2026') == 3,
      f'fuel-price week stated {src.count("30 November 2026")} times, expected 3')

# ---- internal links ----------------------------------------------------------
# Guides are written with `article:<slug>` placeholders that build.py resolves
# relative to the page's own directory. A bare relative path resolves from one
# category and 404s from every other, so the placeholder is the rule and a bare
# path is a defect.
import glob

BY_SLUG = {}
for _p in glob.glob('content/articles/*.md'):
    _s = open(_p, encoding='utf-8').read()
    _m = re.search(r'^slug:\s*(\S+)\s*$', _s, re.M)
    if _m:
        BY_SLUG[_m.group(1)] = re.search(r'^status:\s*draft\s*$', _s, re.M) is not None

check('article:' in src, 'expected at least one article: placeholder link')
BATCH = {'front-air-dam-removal-mpg-test'}
for slug in re.findall(r'\]\(article:([a-z0-9-]+)\)', src):
    check(slug in BY_SLUG, f'links to unknown guide {slug!r}')
    if slug in BY_SLUG:
        check(not BY_SLUG[slug] or slug in BATCH,
              f'links to {slug!r}, which is still a draft and has no page')
for bad in re.findall(r'\]\((?!https?:|article:|cat:|page:|#)[^)]*\.html\)', src):
    check(False, f'bare relative link {bad!r} should be an article: placeholder')

print(f'\n{checks} assertions, {fails} failures')
sys.exit(1 if fails else 0)
