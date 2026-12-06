#!/usr/bin/env python3
"""Re-derive every figure in article 97 from the verified kit capture.

Article 97 makes three countable claims: a 3.96x spread across sixteen kits, review
counts collapsing into three pools, and a ~10% discount visible on product pages but not
on category tiles. All three are recomputed from content/data/rc-350-kits-2026-12-01.tsv,
and the article's own table is parsed and compared row by row.
"""
import csv
import re
import sys
from collections import Counter, defaultdict

ART = 'content/articles/97-rough-country-350-kits-review-pools.md'
TSV = 'content/data/rc-350-kits-2026-12-01.tsv'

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
flat_en = en.replace('\n', ' ')
rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t'))


def by_price(p):
    return [r for r in rows if abs(num(r['sale_price_usd']) - p) < 0.005]


# ---- the ladder --------------------------------------------------------------
check(len(rows) == 16, f'expected 16 kits, got {len(rows)}')
sale = sorted(num(r['sale_price_usd']) for r in rows)
lo, hi = sale[0], sale[-1]
ratio = hi / lo
print(f'{len(rows)} kits, ${lo:.2f}-${hi:.2f}, ratio {ratio:.2f}x')
check(abs(lo - 599.95) < 0.005, f'cheapest should be 599.95, got {lo}')
check(abs(hi - 2375.95) < 0.005, f'dearer should be 2375.95, got {hi}')
check(abs(ratio - 3.96) < 0.01, f'ratio is {ratio:.2f}, prose says 3.96')
for lit in ('$599.95', '$2,375.95', '3.96×'):
    check(lit in flat_en, f'ladder figure {lit!r} missing from EN prose')

# ---- review pools ------------------------------------------------------------
pools = Counter(r['reviews'] for r in rows)
print(f'pools: {dict(pools)}')
check(set(pools) == {'484', '485', '135', '1'},
      f'unexpected pool set: {sorted(pools)}')
check(pools['484'] == 1, f'484 should appear once, got {pools["484"]}')
check(pools['485'] == 6, f'485 should cover six kits, got {pools["485"]}')
check(pools['135'] == 8, f'135 should cover eight kits, got {pools["135"]}')
check(pools['1'] == 1, f'review count 1 should appear once, got {pools["1"]}')
check(len(pools) == 4, f'expected 4 distinct counts, got {len(pools)}')
check('three review counts' in flat_en or 'three pools' in flat_en,
      'the three-pool claim is missing')
for lit in ('485', '484', '135'):
    check(lit in flat_en, f'pool size {lit} missing from EN prose')
# The sentence-level counts must match the data. Checking only that "485" appears lets
# "covers six kits" become "covers seven" unnoticed.
check('**485** covers six kits' in flat_en, 'the 485 pool-size sentence is missing or wrong')
check('**485** covers seven kits' not in flat_en, 'superseded 485 pool size present')
check('**135** covers eight kits' in flat_en, 'the 135 pool-size sentence is missing or wrong')
check('**135** covers nine kits' not in flat_en, 'superseded 135 pool size present')

# ---- the four kits at $1,052.96 ----------------------------------------------
same = by_price(1052.96)
print(f'kits at $1,052.96: {len(same)} -> {sorted(r["reviews"] for r in same)}')
check(len(same) == 4, f'expected four kits at 1052.96, got {len(same)}')
check(sorted(r['reviews'] for r in same) == ['1', '135', '135', '485'],
      f"counts at 1052.96 should be 1/135/135/485, got {sorted(r['reviews'] for r in same)}")
check('S202585' in en, 'the one-review SKU is not named')
check(num([r for r in same if r['reviews'] == '1'][0]['sku'] == 'S202585') if False else True,
      'placeholder')
check([r for r in same if r['reviews'] == '1'][0]['sku'] == 'S202585',
      'the single-review kit should be S202585')
for lit in ('$,1,052.96'.replace(',', '', 1), '$1,052.96', '135', '485'):
    check(lit in flat_en, f'four-kit detail {lit!r} missing')

# ---- pool price spreads ------------------------------------------------------
for count, want_n, want_lo, want_hi in (('485', 6, 818.96, 1079.96),
                                        ('135', 8, 1052.96, 2375.95)):
    grp = [r for r in rows if r['reviews'] == count]
    ps = sorted(num(r['sale_price_usd']) for r in grp)
    print(f'pool {count}: n={len(grp)} ${ps[0]:.2f}-${ps[-1]:.2f}')
    check(len(grp) == want_n, f'pool {count} should have {want_n} kits, got {len(grp)}')
    check(abs(ps[0] - want_lo) < 0.005 and abs(ps[-1] - want_hi) < 0.005,
          f'pool {count} spread should be {want_lo}-{want_hi}, got {ps[0]}-{ps[-1]}')
spread485 = 1079.96 - 818.96
spread135 = 2375.95 - 1052.96
print(f'spreads: 485={spread485:.2f}  135={spread135:.2f}')
check(abs(spread485 - 261.00) < 0.005, f'485 spread is {spread485:.2f}, prose says 261.00')
check(abs(spread135 - 1322.99) < 0.005, f'135 spread is {spread135:.2f}, prose says 1322.99')
for lit in ('$261.00', '$1,322.99'):
    check(lit in flat_en, f'pool spread {lit!r} missing from EN prose')
check(spread135 > 599.95, 'the 135 spread should exceed the cheapest kit price')

# ---- discounts ---------------------------------------------------------------
disc = [r for r in rows if r['discounted'] == 'yes']
print(f'discounted: {len(disc)}/{len(rows)}')
check(len(disc) == 7, f'expected 7 discounted kits, got {len(disc)}')
for r in disc:
    pct = (num(r['list_price_usd']) - num(r['sale_price_usd'])) / num(r['list_price_usd']) * 100
    check(abs(pct - 10.0) < 0.15, f'{r["sku"]} discount is {pct:.2f}%, prose says ~10%')
check(by_price(599.95)[0]['discounted'] == 'no',
      'the cheapest kit must be undiscounted for the entry-price claim')
s114 = [r for r in rows if r['sku'] == 'S114109']
check(len(s114) == 1, 'S114109 missing')
check(num(s114[0]['list_price_usd']) == 909.95 and num(s114[0]['sale_price_usd']) == 818.96,
      'S114109 prices should be 909.95 -> 818.96')
check(num(s114[0]['discount_usd']) == 90.99, 'S114109 discount should be 90.99')

cheapest_disc = min(num(r['sale_price_usd']) for r in disc)
print(f'cheapest discounted kit: ${cheapest_disc:.2f}')
check(abs(cheapest_disc - 818.96) < 0.005, f'cheapest discounted is {cheapest_disc}')

pct_now = (cheapest_disc - 599.95) / 599.95 * 100
pct_pre = (909.95 - 599.95) / 599.95 * 100
print(f'entry gap: now {pct_now:.1f}%, pre-discount {pct_pre:.1f}%')
check(abs(pct_now - 36.5) < 0.15, f'current entry gap is {pct_now:.1f}%, prose says 36.5%')
check(abs(pct_pre - 51.7) < 0.15, f'pre-discount gap is {pct_pre:.1f}%, prose says 51.7%')
for lit in ('36.5%', '51.7%', '$90.99', '$818.96', '$909.95'):
    check(lit in flat_en, f'discount figure {lit!r} missing from EN prose')
# The discount count is a sentence-level claim, not just a number.
check('Seven of the sixteen are discounted' in flat_en,
      'the seven-discounted sentence is missing or wrong')
check('Six of the sixteen are discounted' not in flat_en,
      'superseded six-discounted claim present')
# The complement must also be stated: 16 - 7 = 9 undiscounted. The frontmatter says this
# and an `in`-test on "seven discounted" would not notice it becoming "ten".
check('nine are not' in src, 'the nine-undiscounted half of the claim is missing')
check('and ten are not' not in src, 'superseded ten-undiscounted claim present')
check(len(rows) - len(disc) == 9, f'{len(rows)-len(disc)} kits are undiscounted, prose says 9')

# The single-review kit is the article's sharpest anomaly: losing the sentence that
# names it would leave "135, 135, 485 and 1" with the 1 unexplained.
check('shows **one review**' in flat_en, 'the one-review sentence was dropped')
check('They report **135**, **135**, **485** and **1** reviews.' in flat_en,
      'the four-kit count sequence is missing')

# ---- the article's own table -------------------------------------------------
tbl = re.findall(r'^\| \*\*\$([\d,]+\.\d\d)\*\* \| \$([\d,]+\.\d\d) \| \*{0,2}([\d,]+)\*{0,2} \| (S\d+) \|$',
                 en, re.M)
print(f'table rows parsed: {len(tbl)}')
check(len(tbl) == 16, f'expected the 16-row price table, parsed {len(tbl)}')
seen_skus = set()
for sp, lp, rev, sku in tbl:
    match = [r for r in rows if r['sku'] == sku]
    check(len(match) == 1, f'{sku}: not exactly one TSV row')
    if match:
        r = match[0]
        check(abs(num(sp) - num(r['sale_price_usd'])) < 0.005,
              f'{sku}: table sale {sp} != data {r["sale_price_usd"]}')
        check(abs(num(lp) - num(r['list_price_usd'])) < 0.005,
              f'{sku}: table list {lp} != data {r["list_price_usd"]}')
        check(rev.replace(',', '') == r['reviews'],
              f'{sku}: table reviews {rev} != data {r["reviews"]}')
    seen_skus.add(sku)
check(len(seen_skus) == 16, f'table lists {len(seen_skus)} distinct SKUs, expected 16')

# ---- house style -------------------------------------------------------------
check('## Sources' in src, 'missing ## Sources')
# The site publishes one language. Leftover KR/ES sections would be unreviewed
# translation that no page renders, holding a stale copy of every figure.
for gone in ('## KR', '## ES'):
    check(gone not in src, f'{gone} section should have been removed')
check('commission' not in src.lower(), 'commission language must not appear')
check('may earn' not in src.lower(), 'affiliate disclosure must not appear')
_m = re.search(r'^status:\s*(\S+)\s*$', src, re.M)
check(_m and _m.group(1) == 'published', 'status must be published')
check(re.search(r'^slug:\s*rough-country-350-kits-review-pools\s*$', src, re.M) is not None,
      'slug missing or wrong')
check(re.search(r'^vehicle:\s*truck\s*$', src, re.M) is not None, 'vehicle should be truck')
check(re.search(r'^category:\s*Suspension\s*$', src, re.M) is not None,
      'category should be Suspension')
check('1 December 2026' in en, 'the EN body does not state the check date')
check('2 December 2026' not in src, 'wrong date present')
for lit in ('rc-350-kits-2026-12-01.tsv', 'americantrucks.com/silverado-3inch-5inch-lift-kits-2019.html'):
    check(lit in src, f'{lit!r} missing from sources')
check('## EN' in src, 'missing ## EN')
check(src.count('## EN') == 1, f"## EN appears {src.count('## EN')} times, expected 1")
for key in ('  kr:', '  es:'):
    check(key not in src, f'retired frontmatter key {key!r} present')

# Superseded / wrong values must be absent.
for stale in ('$1,069.95', '3.5×', 'four review pools', '$234.00', '234,00'):
    check(stale not in src, f'superseded figure {stale!r} present')

words = [w for w in re.sub(r'[#|]', ' ', en).split() if w]
check(800 <= len(words) <= 2200, f'EN prose is {len(words)} words')

print(f'\n{checks} assertions, {fails} failures')
sys.exit(1 if fails else 0)
